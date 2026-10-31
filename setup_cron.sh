#!/bin/bash
# Script to install daily cron job on macOS
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON_EXEC="$(which python3)"
CRON_TIME="0 9 * * *" # Runs every day at 9:00 AM

JOB_CMD="cd $SCRIPT_DIR && $PYTHON_EXEC run.py --send --count 45 >> $SCRIPT_DIR/data/cron.log 2>&1"

echo "Setting up daily automated job radar at 9:00 AM..."
(crontab -l 2>/dev/null | grep -v "job-hunter-ai"; echo "$CRON_TIME $JOB_CMD") | crontab -

echo "✅ Crontab successfully installed!"
echo "Current crontab entries:"
crontab -l
