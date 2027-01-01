#!/bin/sh
# Installs or updates only the api skill:
#   curl -fsSL https://raw.githubusercontent.com/mfarachcolton/claude-paper-tools/main/install-api.sh | sh
set -e
DIR="$HOME/ClaudePaperTools"
REPO="https://github.com/mfarachcolton/claude-paper-tools"
command -v git >/dev/null 2>&1 || {
  if [ "$(uname)" = Darwin ]; then xcode-select --install >/dev/null 2>&1 || true
    echo "git comes with Apple's command line tools. Finish the installer that opened, then run this again."
  else echo "Please install git first, then run this again."; fi
  exit 1; }
if [ -d "$DIR/.git" ]; then echo "Updating $DIR"; git -C "$DIR" pull --ff-only -q
else echo "Downloading to $DIR"; git clone -q "$REPO" "$DIR"; fi
mkdir -p "$HOME/.claude/skills/api"
cp "$DIR/api/SKILL.md" "$DIR/api/api.sh" "$HOME/.claude/skills/api/"
chmod 755 "$HOME/.claude/skills/api/api.sh"
echo "Installed the api skill (~/.claude/skills/api)."
echo
if [ "$(uname)" = Darwin ]; then
  xattr -cr "$HOME/.claude/skills/api" 2>/dev/null || true
  echo "Still to do, once: get a Claude API key with credits (https://console.anthropic.com), run this and"
  echo "paste the key at its prompt:"
  echo "  security add-generic-password -U -a \"\$USER\" -s api-skill -w"
else
  echo "On Linux the key storage needs a small change (it uses the Mac Keychain). Open Claude Code and say:"
  echo "  Finish installing the api skill following Only api in ~/ClaudePaperTools/INSTALL.md."
fi
echo "Then quit and reopen Claude Code so it loads the skill."
