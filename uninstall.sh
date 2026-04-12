#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR=${1:-/opt/telegram-to-alist-bot}
SERVICE_NAME=${SERVICE_NAME:-tg-to-alist-bot}
KEEP_DATA=${KEEP_DATA:-false}

log() {
  printf '%s\n' "$*"
}

stop_system_service() {
  if command -v systemctl >/dev/null 2>&1; then
    if systemctl list-unit-files | grep -q "^${SERVICE_NAME}\.service"; then
      systemctl disable --now "${SERVICE_NAME}.service" || true
      rm -f "/etc/systemd/system/${SERVICE_NAME}.service"
      systemctl daemon-reload || true
      log "已移除 system service: ${SERVICE_NAME}.service"
    fi
  fi
}

stop_user_service() {
  if command -v systemctl >/dev/null 2>&1; then
    if systemctl --user list-unit-files 2>/dev/null | grep -q "^${SERVICE_NAME}\.service"; then
      systemctl --user disable --now "${SERVICE_NAME}.service" || true
      rm -f "$HOME/.config/systemd/user/${SERVICE_NAME}.service"
      systemctl --user daemon-reload || true
      log "已移除 user service: ${SERVICE_NAME}.service"
    fi
  fi
}

remove_project() {
  if [ -d "$PROJECT_DIR" ]; then
    rm -rf "$PROJECT_DIR"
    log "已删除项目目录: $PROJECT_DIR"
  fi
}

remove_saved_videos() {
  if [ "$KEEP_DATA" = "false" ]; then
    SAVE_ROOT=""
    if [ -f "$PROJECT_DIR/.env" ]; then
      SAVE_ROOT=$(grep '^TG_ALIST_SAVE_ROOT=' "$PROJECT_DIR/.env" | head -n1 | cut -d= -f2- || true)
    fi
    if [ -n "$SAVE_ROOT" ] && [ -d "$SAVE_ROOT" ]; then
      rm -rf "$SAVE_ROOT"
      log "已删除视频目录: $SAVE_ROOT"
    fi
  else
    log "保留视频数据（KEEP_DATA=true）"
  fi
}

stop_system_service
stop_user_service
remove_saved_videos
remove_project

log "卸载完成。"
