#!/bin/sh
# Installs or updates only the dblp skill and its bridge:
#   curl -fsSL https://raw.githubusercontent.com/mfarachcolton/claude-paper-tools/main/install-dblp.sh | sh
set -e
DIR="$HOME/ClaudePaperTools"
REPO="https://github.com/mfarachcolton/claude-paper-tools"
command -v git >/dev/null 2>&1 || {
  if [ "$(uname)" = Darwin ]; then xcode-select --install >/dev/null 2>&1 || true
    echo "git comes with Apple's command line tools. Finish the installer that opened, then run this again."
  else echo "Please install git first, then run this again."; fi
  exit 1; }
command -v python3 >/dev/null 2>&1 || { echo "Please install Python 3 first, then run this again."; exit 1; }
if [ -d "$DIR/.git" ]; then echo "Updating $DIR"; git -C "$DIR" pull --ff-only -q
else echo "Downloading to $DIR"; git clone -q "$REPO" "$DIR"; fi
S="$DIR/dblp-bridge"
mkdir -p "$HOME/.claude/skills/dblp" "$HOME/ClaudeTools/dblp-bridge"
cp "$S/SKILL.md" "$S/prune_fields.py" "$HOME/.claude/skills/dblp/"
cp "$S/dblp" "$S/dblp-bridge.user.js" "$S/README.md" "$HOME/ClaudeTools/dblp-bridge/"
chmod 755 "$HOME/.claude/skills/dblp/prune_fields.py" "$HOME/ClaudeTools/dblp-bridge/dblp"
echo "Installed the dblp skill (~/.claude/skills/dblp) and the dblp bridge (~/ClaudeTools/dblp-bridge)."
echo
if [ "$(uname)" = Darwin ]; then
  xattr -cr "$HOME/.claude/skills/dblp" "$HOME/ClaudeTools/dblp-bridge" 2>/dev/null || true
  echo "Still to do, once:"
  echo "  1. Install the Tampermonkey extension in Safari (https://www.tampermonkey.net/?browser=safari) and turn it on"
  echo "     in Safari > Settings > Extensions, allowed on dblp.org."
  echo "  2. Run:  ~/ClaudeTools/dblp-bridge/dblp install     (opens the bridge script in Safari: click Install)"
  echo "  3. Test: ~/ClaudeTools/dblp-bridge/dblp search \"strongly history-independent hashing\" -n 3"
  echo "     If Tampermonkey asks to allow a connection to 127.0.0.1, choose Always allow and run the test again."
else
  echo "On Linux the bridge needs a small change (it opens the browser with a Mac command). Open Claude Code and say:"
  echo "  Finish installing the dblp skill following Only dblp in ~/ClaudePaperTools/INSTALL.md."
fi
echo "Then quit and reopen Claude Code so it loads the skill."
