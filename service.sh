#!/bin/bash
set -euo pipefail

PLIST_NAME="com.taylorarndt.dictate.plist"
PLIST_SRC="$(cd "$(dirname "$0")" && pwd)/$PLIST_NAME"
PLIST_DST="$HOME/Library/LaunchAgents/$PLIST_NAME"
LABEL="com.taylorarndt.dictate"

case "${1:-}" in
  install)
    mkdir -p "$HOME/Library/LaunchAgents"
    launchctl unload "$PLIST_DST" 2>/dev/null || true
    cp "$PLIST_SRC" "$PLIST_DST"
    launchctl load "$PLIST_DST"
    echo "Installed and started. Logs: /tmp/dictate.log"
    ;;
  uninstall)
    launchctl unload "$PLIST_DST" 2>/dev/null || true
    rm -f "$PLIST_DST"
    echo "Uninstalled."
    ;;
  start)
    launchctl start "$LABEL"
    echo "Started."
    ;;
  stop)
    launchctl stop "$LABEL"
    echo "Stopped."
    ;;
  restart)
    launchctl stop "$LABEL" 2>/dev/null || true
    sleep 1
    launchctl start "$LABEL"
    echo "Restarted."
    ;;
  status)
    launchctl list | grep "$LABEL" || echo "Not running."
    ;;
  log)
    tail -f /tmp/dictate.log
    ;;
  *)
    echo "Usage: $0 {install|uninstall|start|stop|restart|status|log}"
    exit 1
    ;;
esac
