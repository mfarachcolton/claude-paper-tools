#!/bin/sh
# One-line install or update:
#   curl -fsSL https://raw.githubusercontent.com/mfarachcolton/claude-paper-tools/main/install.sh | sh
# Gets (or updates) the tools in ~/ClaudePaperTools, then runs the installer.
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
if [ "$(uname)" = Darwin ]; then
  if (: </dev/tty) 2>/dev/null; then exec zsh "$DIR/Install Paper Tools.command" </dev/tty
  else exec zsh "$DIR/Install Paper Tools.command" --no-prompt; fi
else
  echo
  echo "On Linux, parts of the tools need adapting. Open Claude Code and say:"
  echo "  Install the paper tools in ~/ClaudePaperTools following INSTALL.md there."
fi
