#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR=${1:-/opt/telegram-to-alist-bot}
PYTHON_BIN=${PYTHON_BIN:-python3}

mkdir -p "$PROJECT_DIR"
cp -r . "$PROJECT_DIR/"
cd "$PROJECT_DIR"

$PYTHON_BIN -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

mkdir -p data
mkdir -p "$(dirname "${TG_ALIST_SAVE_ROOT:-/opt/alist/data/temp/tg-videos}")"

if [ ! -f .env ]; then
  cp .env.example .env
  echo "已生成 .env，请先填写真实配置后再启动。"
fi

echo "安装完成。"
echo "下一步："
echo "1. 编辑 $PROJECT_DIR/.env"
echo "2. 配置 Alist 挂载目录"
echo "3. 参考 systemd/tg-to-alist-bot.service.example 部署服务"
