# Telegram 视频转存 Alist Bot

一个轻量的 Telegram Bot：

- 你把视频或视频文件直接发给 Bot
- Bot 自动下载到本机目录
- 目录由 Alist 挂载
- 之后可以直接在 Alist 中在线播放

## 功能特性

- 支持 Telegram 私聊中接收视频
- 支持常见视频文件格式：`mp4`、`mkv`、`mov`、`webm`、`avi`、`m4v`、`ts`
- 自动按日期归档到本地目录
- 自动返回 Alist 路径
- 下载时支持进度更新：
  - 已下载大小
  - 总大小
  - 百分比
  - 平均速率
- 适合把 Telegram 当“投递入口”，把 Alist 当“播放层”

## 工作原理

1. 用户把视频发给 Telegram Bot
2. Bot 通过 Telethon / MTProto 下载媒体文件
3. 文件保存到本机目录，例如：`/opt/alist/data/temp/tg-videos`
4. Alist 挂载该目录，例如：`/本地/tg-videos`
5. 用户在 Alist 中直接在线播放，不再依赖 Telegram 播放链路

## 目录结构示例

```text
/opt/alist/data/temp/tg-videos/
└── 2026-04-08/
    └── example.mp4
```

Alist 中对应路径：

```text
/本地/tg-videos/2026-04-08/example.mp4
```

## 环境要求

- Python 3.10+
- 一个可用的 Telegram Bot Token
- Telegram `api_id` / `api_hash`
- 已安装并可用的 Alist（或 OpenList）
- Linux（推荐使用 systemd 托管）

## 安装步骤

### 1. 安装依赖

建议使用虚拟环境：

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. 配置环境变量

复制示例文件：

```bash
cp .env.example .env
```

按需修改：

- `TG_ALIST_BOT_TOKEN`
- `TG_ALIST_API_ID`
- `TG_ALIST_API_HASH`
- `TG_ALIST_SAVE_ROOT`
- `TG_ALIST_MOUNT_PATH`

### 3. 运行 Bot

```bash
source .venv/bin/activate
export $(grep -v '^#' .env | xargs)
python scripts/tg_to_alist_bot.py
```

### 4. 配置 Alist

在 Alist 中添加一个本地存储，指向：

```text
TG_ALIST_SAVE_ROOT
```

例如：

```text
/opt/alist/data/temp/tg-videos
```

并将其挂载为：

```text
/本地/tg-videos
```

## systemd 部署示例

见：

```text
systemd/tg-to-alist-bot.service.example
```

## 支持的消息类型

- `video`
- `document` 中的常见视频文件

## 说明

- 本项目主要解决“Telegram 作为视频投递入口，Alist 作为播放与管理层”的场景。
- 如果你遇到速度瓶颈，优先检查：
  - 服务器到 Telegram 的网络质量
  - 机房出口质量
  - 是否需要代理
- 本项目默认不包含任何真实凭据，也不会提交任何 session 文件。

## 安全建议

- 不要把 `bot token`、`api_hash`、手机号、session 文件提交到 GitHub
- 公开仓库时，请使用 `.env` 存放真实配置
- 建议为 Bot 增加白名单控制，仅允许自己的账号使用

## 后续可扩展方向

- 仅允许指定用户上传
- 自动生成 Alist 外链
- 自动抽取视频封面
- 自动转码为更适合网页播放的格式
- 下载完成后发送 Webhook / Telegram 通知

## 许可证

MIT
