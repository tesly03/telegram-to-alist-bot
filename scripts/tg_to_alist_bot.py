#!/usr/bin/env python3
import asyncio
import json
import mimetypes
import os
import time
from datetime import datetime
from pathlib import Path

from telethon import TelegramClient, events

BOT_TOKEN = os.environ.get("TG_ALIST_BOT_TOKEN", "").strip()
API_ID = int(os.environ.get("TG_ALIST_API_ID", "0") or 0)
API_HASH = os.environ.get("TG_ALIST_API_HASH", "").strip()
SAVE_ROOT = Path(os.environ.get("TG_ALIST_SAVE_ROOT", "/opt/alist/data/temp/tg-videos")).resolve()
ALIST_MOUNT_PATH = os.environ.get("TG_ALIST_MOUNT_PATH", "/本地/tg-videos").rstrip("/")
BOT_SESSION = os.environ.get("TG_ALIST_BOT_SESSION", "/root/.local/share/tg-alist-bot/telethon-bot")
USER_SESSION = os.environ.get("TG_ALIST_USER_SESSION", "/root/.local/share/tg-alist-userbot/session")
VIDEO_EXTS = {".mp4", ".mkv", ".mov", ".webm", ".avi", ".m4v", ".ts"}

if not BOT_TOKEN:
    raise SystemExit("TG_ALIST_BOT_TOKEN is required")
if not API_ID or not API_HASH:
    raise SystemExit("TG_ALIST_API_ID and TG_ALIST_API_HASH are required")

SAVE_ROOT.mkdir(parents=True, exist_ok=True)
Path(BOT_SESSION).parent.mkdir(parents=True, exist_ok=True)
Path(USER_SESSION).parent.mkdir(parents=True, exist_ok=True)

bot = TelegramClient(BOT_SESSION, API_ID, API_HASH)
user = TelegramClient(USER_SESSION, API_ID, API_HASH)
_download_lock = asyncio.Lock()


def sanitize_name(name: str) -> str:
    return (name or "video.bin").replace("/", "_").replace("\\", "_").strip() or "video.bin"


def unique_path(base_dir: Path, filename: str) -> Path:
    candidate = base_dir / filename
    if not candidate.exists():
        return candidate
    stem = candidate.stem
    suffix = candidate.suffix
    i = 1
    while True:
        nxt = base_dir / f"{stem}_{i}{suffix}"
        if not nxt.exists():
            return nxt
        i += 1


def looks_like_video(file_name: str, mime_type: str) -> bool:
    ext = Path((file_name or "").lower()).suffix.lower()
    mime = (mime_type or "").lower()
    return mime.startswith("video/") or ext in VIDEO_EXTS


def extract_filename(message) -> str:
    if getattr(message.file, "name", None):
        return sanitize_name(message.file.name)
    if getattr(message.video, "id", None):
        return f"video_{message.video.id}.mp4"
    if getattr(message.document, "id", None):
        ext = mimetypes.guess_extension(getattr(message.file, "mime_type", "") or "") or ".bin"
        return f"document_{message.document.id}{ext}"
    return "file.bin"


def human_size(num_bytes: float) -> str:
    units = ["B", "KB", "MB", "GB", "TB"]
    size = float(num_bytes)
    for unit in units:
        if size < 1024 or unit == units[-1]:
            if unit == "B":
                return f"{int(size)} {unit}"
            return f"{size:.1f} {unit}"
        size /= 1024


async def download_via_backend(event, target: Path, status_msg):
    # Use MTProto via Telethon instead of the official HTTP Bot API file endpoint.
    # This avoids the previous getFile/file-bot HTTP 400 path.
    total = getattr(event.file, 'size', None) or 0
    started = time.time()
    progress = {"last_edit": 0.0, "last_text": ""}

    async def progress_callback(current, total_bytes):
        now = time.time()
        if now - progress["last_edit"] < 3 and current < total_bytes:
            return
        elapsed = max(now - started, 0.001)
        speed = current / elapsed
        percent = (current / total_bytes * 100) if total_bytes else 0
        text = (
            f"下载中 ⏬\n"
            f"文件：{target.name}\n"
            f"进度：{human_size(current)} / {human_size(total_bytes or total)} ({percent:.1f}%)\n"
            f"速率：{human_size(speed)}/s"
        )
        if text != progress["last_text"]:
            try:
                await status_msg.edit(text)
                progress["last_edit"] = now
                progress["last_text"] = text
            except Exception:
                pass

    await bot.download_media(event.message, file=str(target), progress_callback=progress_callback)


@bot.on(events.NewMessage)
async def handler(event):
    if not event.is_private:
        return

    text = (event.raw_text or "").strip()
    if text in {"/start", "/help"}:
        await event.reply(
            "把视频或视频文件直接发给我，我会用用户号下载后放进 Alist：\n"
            f"{ALIST_MOUNT_PATH}/YYYY-MM-DD/文件名\n\n"
            "支持：video、mp4/mkv/mov/webm/avi 等视频文件。"
        )
        return

    if not event.media:
        return

    file_name = extract_filename(event.message)
    mime_type = getattr(event.file, "mime_type", "") or ""
    if not looks_like_video(file_name, mime_type):
        return

    async with _download_lock:
        day_dir = SAVE_ROOT / datetime.now().strftime("%Y-%m-%d")
        day_dir.mkdir(parents=True, exist_ok=True)
        target = unique_path(day_dir, file_name)
        rel = target.relative_to(SAVE_ROOT)
        alist_path = f"{ALIST_MOUNT_PATH}/{rel.as_posix()}"

        status = await event.reply(f"开始下载：{target.name}")
        try:
            await download_via_backend(event, target, status)
            if not target.exists() or target.stat().st_size == 0:
                raise RuntimeError("download produced empty file")
            size_mb = round(target.stat().st_size / 1024 / 1024, 2)
            await status.edit(f"已入库 ✅\n文件：{target.name}\n大小：{size_mb} MB\nAlist 路径：{alist_path}")
        except Exception as e:
            if target.exists():
                try:
                    target.unlink()
                except Exception:
                    pass
            await status.edit(f"下载失败 ❌\n{e}")


async def main():
    await user.start()
    if not await user.is_user_authorized():
        raise RuntimeError("user session is not authorized")
    await bot.start(bot_token=BOT_TOKEN)
    bot_me = await bot.get_me()
    user_me = await user.get_me()
    print(json.dumps({
        "bot_id": bot_me.id,
        "bot_username": bot_me.username,
        "user_id": user_me.id,
        "user_phone": user_me.phone,
        "save_root": str(SAVE_ROOT),
        "alist_mount": ALIST_MOUNT_PATH,
    }, ensure_ascii=False))
    await bot.run_until_disconnected()


if __name__ == "__main__":
    asyncio.run(main())
