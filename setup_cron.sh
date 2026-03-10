#!/bin/bash
# 安装每日 9:00 AM 的 cron 定时任务

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PYTHON_PATH="$(which python3)"

if [ -z "$PYTHON_PATH" ]; then
    echo "Error: python3 not found in PATH"
    exit 1
fi

CRON_CMD="0 9 * * * cd $SCRIPT_DIR && $PYTHON_PATH main.py >> /tmp/video_digest.log 2>&1"

# 检查是否已存在
if crontab -l 2>/dev/null | grep -q "video_digest"; then
    echo "Cron job already exists. Replacing..."
    crontab -l 2>/dev/null | grep -v "video_digest" | crontab -
fi

(crontab -l 2>/dev/null; echo "$CRON_CMD") | crontab -

echo "Cron job installed:"
echo "  $CRON_CMD"
echo ""
echo "Check logs: tail -f /tmp/video_digest.log"
echo "View crontab: crontab -l"
echo "Remove: crontab -l | grep -v video_digest | crontab -"
