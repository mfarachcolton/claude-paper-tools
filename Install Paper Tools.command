#!/bin/zsh
# Installs the Claude Code paper tools on this Mac: the skim, proofread, dblp, arxiv, polish, updo, reeval,
# api, pods-intro, spaa-intro, area-style, overleaf-review skills, the dblp bridge, and Overleaf sync. Safe to run again (it updates what is there).
#   Double-click it, or run:  zsh "Install Paper Tools.command"
#   --no-prompt   don't stop to ask for the Overleaf token and cookie (Claude uses this; it walks you through them)
src=${0:A:h}
prompt=1; [[ $1 == --no-prompt || ! -t 0 ]] && prompt=0
ok()   { print "  ✓ $*"; }
todo() { print "  ✗ ${1%%[:(]*}"; todos+=("$*"); }
todos=()

print "\n== Checking what's needed"
if ! xcode-select -p >/dev/null 2>&1; then
  xcode-select --install >/dev/null 2>&1
  print "Apple's command line tools (git, Python 3) aren't installed. An installer window has opened:"
  print "finish it, then run this again.  (More: https://developer.apple.com/xcode/resources/)"
  exit 1
fi
ok "Apple command line tools"
if [[ -d /Applications/Skim.app || -d ~/Applications/Skim.app ]]; then ok "Skim"
else todo "Install Skim (the PDF viewer): https://skim-app.sourceforge.io"; fi
if command -v latexmk >/dev/null 2>&1 || [[ -x /Library/TeX/texbin/latexmk ]]; then ok "LaTeX (latexmk)"
else todo "Install MacTeX (LaTeX with latexmk): https://tug.org/mactex/"; fi

print "\n== Installing the Claude skills"
for d in api skim proofread dblp-bridge arxiv polish updo reeval pods-intro spaa-intro area-style overleaf-review; do
  [[ -d $src/$d ]] || { print "Missing folder $src/$d"; exit 1; }
done
mkdir -p ~/.claude/skills/{skim,proofread,dblp,arxiv,polish,updo,reeval} ~/ClaudeTools/dblp-bridge
cp "$src"/skim/{SKILL.md,skim.py} ~/.claude/skills/skim/
cp "$src"/proofread/{SKILL.md,style.md,proofread.py} ~/.claude/skills/proofread/
cp "$src"/dblp-bridge/{SKILL.md,prune_fields.py} ~/.claude/skills/dblp/
cp "$src"/polish/{SKILL.md,polish.py} ~/.claude/skills/polish/
for d in arxiv updo reeval pods-intro spaa-intro; do mkdir -p ~/.claude/skills/$d; cp "$src/$d/SKILL.md" ~/.claude/skills/$d/; done
mkdir -p ~/.claude/skills/{area-style,overleaf-review,api}
cp "$src"/api/{SKILL.md,api.sh} ~/.claude/skills/api/
chmod 755 ~/.claude/skills/api/api.sh
cp "$src"/area-style/{SKILL.md,measure.py,econ.md,automata.md} ~/.claude/skills/area-style/
cp "$src"/overleaf-review/{SKILL.md,review.py} ~/.claude/skills/overleaf-review/
chmod 755 ~/.claude/skills/overleaf-review/review.py
cp "$src"/dblp-bridge/{dblp,dblp-bridge.user.js,README.md} ~/ClaudeTools/dblp-bridge/
chmod 755 ~/.claude/skills/skim/skim.py ~/.claude/skills/proofread/proofread.py \
          ~/.claude/skills/dblp/prune_fields.py ~/.claude/skills/polish/polish.py ~/ClaudeTools/dblp-bridge/dblp
xattr -cr ~/.claude/skills/{skim,proofread,dblp,arxiv,polish,updo,reeval,pods-intro,spaa-intro,area-style,overleaf-review,api} ~/ClaudeTools/dblp-bridge 2>/dev/null
ok "skim, proofread, dblp, arxiv, polish, updo, reeval, pods-intro, spaa-intro, area-style, overleaf-review, api skills (in ~/.claude/skills)"
ok "dblp bridge (in ~/ClaudeTools/dblp-bridge)"
defaults write -app Skim SKAutoReloadFileUpdate -bool true 2>/dev/null && ok "Skim set to reload the PDF after each build"

print "\n== Installing Overleaf sync"
OS=~/.overleaf-sync/bin/overleaf-sync
if [[ -z $CPT_SKIP_OVERLEAF ]]; then
  zsh "$src/overleaf-sync/overleaf-sync" install | sed 's/^/  /'
  need_token=0; need_cookie=0
  grep -q "^OVERLEAF_GIT_TOKEN='\\?[^'\"]"  ~/.overleaf-sync/secrets.env 2>/dev/null || need_token=1
  grep -q "^OVERLEAF_SESSION='\\?[^'\"]"  ~/.overleaf-sync/secrets.env 2>/dev/null || need_cookie=1
  if (( need_token && prompt )); then
    print "\n  Overleaf Git token: on overleaf.com open Account Settings > Git Integration > Generate token,"
    print "  copy the token (it starts with olp_), come back here and press Return."
    read -r "?  "; "$OS" set-token --clipboard | sed 's/^/  /' && need_token=0
  fi
  if (( need_cookie && prompt )); then
    print "\n  Overleaf session cookie (lets it find your projects): in Safari turn on Settings > Advanced >"
    print "  \"Show features for web developers\", log in to overleaf.com, open Develop > Show Web Inspector >"
    print "  Storage > Cookies > www.overleaf.com, copy the Value of overleaf_session2, come back and press Return."
    read -r "?  "; "$OS" set-cookie --clipboard | sed 's/^/  /' && need_cookie=0
  fi
  (( need_token ))  && todo "Overleaf Git token, then:  $OS set-token --clipboard"
  (( need_cookie )) && todo "Overleaf session cookie, then:  $OS set-cookie --clipboard"
fi

print "\n== api skill"
if security find-generic-password -s api-skill >/dev/null 2>&1; then ok "Claude API key in the Keychain"
else todo "Optional, for /api: a Claude API key (console.anthropic.com), stored by running this in Terminal:  security add-generic-password -U -a \"\$USER\" -s api-skill -w"; fi

print "\n== dblp lookups"
print "  dblp.org blocks scripts, so lookups go through a dblp.org tab in your Safari, using the Tampermonkey"
print "  extension (https://www.tampermonkey.net/?browser=safari)."
if (( prompt )); then
  print "  Install Tampermonkey and turn it on in Safari > Settings > Extensions, then press Return to open the"
  print "  bridge script in Safari and click Install there."
  read -r "?  "; ~/ClaudeTools/dblp-bridge/dblp install | sed 's/^/  /'
  print "  The first lookup asks to let the script connect to 127.0.0.1: choose Always allow."
else
  todo "Tampermonkey in Safari (https://www.tampermonkey.net/?browser=safari), then: ~/ClaudeTools/dblp-bridge/dblp install"
fi

print "\n== Done"
if (( ${#todos} )); then print "Still to do:"; for t in $todos; print "  • $t"; fi
print "Quit and reopen Claude Code so it loads the new skills."
