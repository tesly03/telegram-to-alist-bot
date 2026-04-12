# Telegram 视频转存 Alist Bot

一个可以直接拿来部署的轻量 Telegram Bot：

- 你把视频或视频文件发给 Bot
- Bot 自动下载到本机目录
- 目录由 Alist / OpenList 挂载
- 之后直接在 Alist 中在线播放

> 适合把 Telegram 当“投递入口”，把 Alist 当“播放层”。

---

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
- 支持白名单限制，只允许指定 Telegram 用户使用
- 支持单任务串行下载，避免多任务抢占带宽
- 通过 Telethon / MTProto 下载，绕开简单的 Bot API 文件下载限制路径

---

## 工作原理

1. 用户把视频发给 Telegram Bot
2. Bot 通过 Telethon / MTProto 下载媒体文件
3. 文件保存到本机目录，例如：`/opt/alist/data/temp/tg-videos`
4. Alist 挂载该目录，例如：`/本地/tg-videos`
5. 用户在 Alist 中直接在线播放，不再依赖 Telegram 播放链路

---

## 效果示例

本地保存结构：

```text
/opt/alist/data/temp/tg-videos/
└── 2026-04-08/
    └── example.mp4
```

Alist 中对应路径：

```text
/本地/tg-videos/2026-04-08/example.mp4
```

Bot 下载中会显示类似：

```text
下载中 ⏬
文件：example.mp4
进度：235.0 MB / 1.2 GB (19.4%)
速率：6.8 MB/s
```

---

## 环境要求

- Python 3.10+
- 一个可用的 Telegram Bot Token
- Telegram `api_id` / `api_hash`
- 已安装并可用的 Alist 或 OpenList
- Linux（推荐 systemd）

---

## 快速开始

### 1. 克隆仓库

```bash
git clone https://github.com/tesly03/telegram-to-alist-bot.git
cd telegram-to-alist-bot
```

### 2. 安装依赖

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

或者直接用安装脚本：

```bash
bash install.sh
```

### 2.5 一键卸载

仓库内已提供卸载脚本：

```bash
bash uninstall.sh
```

默认会：
- 停止并删除 systemd service
- 删除项目目录
- 删除 Bot 下载的视频目录

如果你只想卸载程序，**保留已下载视频**：

```bash
KEEP_DATA=true bash uninstall.sh
```

### 3. 配置环境变量

复制示例文件：

```bash
cp .env.example .env
```

编辑 `.env`：

```env
TG_ALIST_BOT_TOKEN=your_bot_token_here
TG_ALIST_API_ID=123456
TG_ALIST_API_HASH=your_api_hash_here
TG_ALIST_SAVE_ROOT=/opt/alist/data/temp/tg-videos
TG_ALIST_MOUNT_PATH=/本地/tg-videos
TG_ALIST_BOT_SESSION=./data/telethon-bot
TG_ALIST_ALLOWED_CHAT_IDS=123456789
TG_ALIST_SINGLE_TASK=true
```

### 4. 启动 Bot

```bash
source .venv/bin/activate
export $(grep -v '^#' .env | xargs)
python scripts/tg_to_alist_bot.py
```

---

## Alist 配置

在 Alist / OpenList 中添加一个**本地存储**，指向：

```text
TG_ALIST_SAVE_ROOT
```

例如：

```text
/opt/alist/data/temp/tg-videos
```

并挂载为：

```text
/本地/tg-videos
```

这样 Bot 下载完成后，文件就能直接在 Alist 中看到并在线播放。

---

## systemd 部署

仓库内已提供示例：

```text
systemd/tg-to-alist-bot.service.example
```

推荐部署方式：

```bash
sudo cp systemd/tg-to-alist-bot.service.example /etc/systemd/system/tg-to-alist-bot.service
sudo systemctl daemon-reload
sudo systemctl enable --now tg-to-alist-bot
```

查看日志：

```bash
journalctl -u tg-to-alist-bot -f
```

---

## 配置项说明

### 必填配置

- `TG_ALIST_BOT_TOKEN`：Telegram Bot Token
- `TG_ALIST_API_ID`：Telegram API ID
- `TG_ALIST_API_HASH`：Telegram API Hash
- `TG_ALIST_SAVE_ROOT`：本地保存目录
- `TG_ALIST_MOUNT_PATH`：Alist 中的展示路径

### 可选配置

- `TG_ALIST_BOT_SESSION`：Telethon Bot 会话文件路径
- `TG_ALIST_ALLOWED_CHAT_IDS`：允许使用 Bot 的 Telegram 用户 ID，多个用逗号分隔
- `TG_ALIST_SINGLE_TASK`：是否串行下载，默认 `true`

---

## 支持的消息类型

- `video`
- `document` 中的常见视频文件

---

## 安全建议

- **不要把真实 token、api_hash、session 文件提交到 GitHub**
- 建议开启白名单：`TG_ALIST_ALLOWED_CHAT_IDS`
- 公开部署时建议只允许自己的账号使用

---

## 常见问题

### 1. 为什么不直接用 Telegram Bot API 下载？

因为在大文件场景下，官方 HTTP Bot API 下载链路容易遇到限制或兼容问题。这个项目默认走 **Telethon / MTProto** 下载，更适合视频入库场景。

### 2. 为什么不用 Telegram 直接在线播放？

因为 Telegram 本身可能有限速，尤其是大视频。这个项目的思路是：

- Telegram 只负责“投递”
- 文件真正落到你的服务器
- 播放走 Alist / OpenList

这样后续在线看就不再依赖 Telegram 下载链路。

### 3. 可以加代理吗？

可以，后续可以在 Telethon 层增加 SOCKS5 / MTProto 代理支持。

---

## 后续可扩展方向

- 自动生成 Alist 外链
- 自动抽取视频封面
- 自动转码为更适合网页播放的格式
- 下载完成后发送 Webhook / Telegram 通知
- 增加代理支持
- 多目录分类归档

---

## 许可证

MIT
