#!/bin/bash
# Native macOS LaunchAgent setup for JobHunter AI (Runs at 9:00 AM daily)

PLIST_DIR="$HOME/Library/LaunchAgents"
PLIST_FILE="$PLIST_DIR/com.priyanshu.jobhunter.plist"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON_EXEC="$(which python3)"

mkdir -p "$PLIST_DIR"
mkdir -p "$SCRIPT_DIR/data"

cat << EOF > "$PLIST_FILE"
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.priyanshu.jobhunter</string>
    <key>ProgramArguments</key>
    <array>
        <string>$PYTHON_EXEC</string>
        <string>$SCRIPT_DIR/run.py</string>
        <string>--send</string>
        <string>--count</string>
        <string>45</string>
    </array>
    <key>WorkingDirectory</key>
    <string>$SCRIPT_DIR</string>
    <key>StartCalendarInterval</key>
    <dict>
        <key>Hour</key>
        <integer>9</integer>
        <key>Minute</key>
        <integer>0</integer>
    </dict>
    <key>StandardOutPath</key>
    <string>$SCRIPT_DIR/data/scheduler.log</string>
    <key>StandardErrorPath</key>
    <string>$SCRIPT_DIR/data/scheduler_error.log</string>
</dict>
</plist>
EOF

# Unload previous version if exists, then load new plist
launchctl unload "$PLIST_FILE" 2>/dev/null
launchctl load "$PLIST_FILE"

echo "✅ macOS LaunchAgent successfully installed!"
echo "📍 Plist path: $PLIST_FILE"
echo "⏰ Scheduled to run daily at 9:00 AM"
echo "📄 Logs will be written to: $SCRIPT_DIR/data/scheduler.log"
