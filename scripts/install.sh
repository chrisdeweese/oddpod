#!/bin/sh
# Install (or reinstall) the Oddpod launch agent.
# Uninstall: ./scripts/install.sh --uninstall
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PLIST="$HOME/Library/LaunchAgents/com.oddpod.watch.plist"

launchctl bootout "gui/$(id -u)/com.oddpod.watch" 2>/dev/null || true

if [ "$1" = "--uninstall" ]; then
    rm -f "$PLIST" "$HOME/.oddpod.json"
    echo "Oddpod removed."
    exit 0
fi

# /usr/bin/python3 is a stub on a clean Mac — it prompts for Command Line Tools,
# and launchd can't answer that prompt. Fail here instead of silently never firing.
if ! /usr/bin/python3 -c '' 2>/dev/null; then
    echo "python3 is unavailable. Run: xcode-select --install" >&2
    exit 1
fi

mkdir -p "$HOME/Library/LaunchAgents"
sed "s|__DIR__|$ROOT|" "$ROOT/scripts/com.oddpod.watch.plist" > "$PLIST"
launchctl bootstrap "gui/$(id -u)" "$PLIST"
echo "Oddpod is watching. Checks every 2 minutes."
