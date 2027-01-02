#!/bin/sh
# Installs or updates only the console (http://localhost:8790/), macOS:
#   curl -fsSL https://raw.githubusercontent.com/mfarachcolton/claude-paper-tools/main/install-console.sh | sh
# Options, when run from a clone: sh install-console.sh --city "Boston" --plan ~/Overleaf/X/publication-plan.tex
set -e
DIR="$HOME/ClaudePaperTools"
REPO="https://github.com/mfarachcolton/claude-paper-tools"
[ "$(uname)" = Darwin ] || { echo "The console is for macOS."; exit 1; }
command -v git >/dev/null 2>&1 && /usr/bin/python3 -c '' >/dev/null 2>&1 || {
  xcode-select --install >/dev/null 2>&1 || true
  echo "Apple's command line tools are needed. Finish the installer that opened, then run this again."; exit 1; }
if [ -d "$DIR/.git" ]; then echo "Updating $DIR"; git -C "$DIR" pull --ff-only -q
else echo "Downloading to $DIR"; git clone -q "$REPO" "$DIR"; fi
APP="$HOME/.claude/console"
mkdir -p "$APP"
cp "$DIR"/console/*.py "$DIR"/console/index.html "$DIR"/console/apicredit.applescript "$APP/"
xattr -cr "$APP" 2>/dev/null || true
/usr/bin/python3 "$APP/setup.py" "$@"
PLIST="$HOME/Library/LaunchAgents/com.claude.console.plist"
launchctl bootout "gui/$(id -u)/com.claude.console" 2>/dev/null || true
sleep 1
if lsof -nP -iTCP:8790 -sTCP:LISTEN >/dev/null 2>&1; then
  echo "Something else is already using port 8790, so the console was not started."; exit 1; fi
launchctl bootstrap "gui/$(id -u)" "$PLIST"
sleep 2
open -a Safari http://localhost:8790/
echo
echo "The console is at http://localhost:8790/ and starts by itself after a restart."
echo "Once, for the API credit tile:"
echo "  1. Sign in at https://platform.claude.com in Safari."
echo "  2. Safari > Settings > Advanced: turn on 'Show features for web developers'; then"
echo "     Safari > Settings > Developer: turn on 'Allow JavaScript from Apple Events'."
echo "  3. Keep the console open in a Safari tab, and click Allow if macOS asks to let python3 control Safari."
echo "For the usage tile, Claude Code must be signed in on this Mac."
