# Installing the paper tools (instructions for Claude Code)

You are installing the tools for writing LaTeX papers with Claude Code:

| Folder | What it is | Installed to |
|---|---|---|
| `skim/` | **skim** skill: reads the text selected in the Skim PDF viewer and maps it to the .tex source with SyncTeX; "?" explains or rewrites the selection | `~/.claude/skills/skim/` |
| `proofread/` | **proofread** skill: copy-edits with numbered red/blue suggestions, accepted or rejected with "a 3", "r 5" | `~/.claude/skills/proofread/` |
| `dblp-bridge/` | **dblp** skill plus a bridge that fetches from dblp.org through the user's browser (dblp blocks scripts) | `~/.claude/skills/dblp/` and `~/ClaudeTools/dblp-bridge/` |
| `polish/` | **polish** skill: checks and shortens every proof, removes extra notation, searches the literature, proofreads | `~/.claude/skills/polish/` |
| `updo/` | **updo** skill: writes `research-plan.md`, what to try to prove to move each paper to a stronger venue | `~/.claude/skills/updo/` |
| `reeval/` | **reeval** skill: referees new results, puts them into the papers, reassesses merging, splitting and venues | `~/.claude/skills/reeval/` |
| `arxiv/` | **arxiv** skill: gets arXiv PDFs and metadata (used by polish, updo and reeval) | `~/.claude/skills/arxiv/` |
| `area-style/` | **area-style** skill: restructures a paper in the style of well-written papers in its area | `~/.claude/skills/area-style/` |
| `pods-intro/` | **pods-intro** skill: adapts an introduction to PODS | `~/.claude/skills/pods-intro/` |
| `spaa-intro/` | **spaa-intro** skill: adapts an introduction to SPAA | `~/.claude/skills/spaa-intro/` |
| `overleaf-review/` | **overleaf-review** skill: marks up recent Overleaf changes and fact-checks them | `~/.claude/skills/overleaf-review/` |
| `api/` | **api** skill: sends a task to a separate headless Claude billed to the user's own Claude API credits, with a spending cap | `~/.claude/skills/api/` |
| `overleaf-sync/` | **Overleaf sync**: clones the user's Overleaf projects to `~/Overleaf` and syncs them both ways, with Claude Code hooks | `~/.overleaf-sync/` |

## Only dblp

If the user asked for only the dblp skill, install just that and skip everything else in this file:

1. Run `curl -fsSL https://raw.githubusercontent.com/mfarachcolton/claude-paper-tools/main/install-dblp.sh | sh`.
   It clones (or updates) this repository in `~/ClaudePaperTools` and copies `SKILL.md` and `prune_fields.py` to
   `~/.claude/skills/dblp/` and `dblp`, `dblp-bridge.user.js` and `README.md` to `~/ClaudeTools/dblp-bridge/`.
2. macOS: do step 3 of the macOS section below (Tampermonkey, then `~/ClaudeTools/dblp-bridge/dblp install`, then the
   test search). Linux: do step 4 of the Linux section.
3. Tell the user to quit and reopen Claude Code so it loads the skill. To update later, run step 1 again.

## Only api

If the user asked for only the api skill, install just that and skip everything else in this file:

1. Run `curl -fsSL https://raw.githubusercontent.com/mfarachcolton/claude-paper-tools/main/install-api.sh | sh`.
   It clones (or updates) this repository in `~/ClaudePaperTools` and copies `SKILL.md` and `api.sh` to
   `~/.claude/skills/api/`.
2. macOS: do step 5 of the macOS section below (the user stores their own API key, then `api.sh check`). Linux: do
   step 6 of the Linux section.
3. Tell the user to quit and reopen Claude Code so it loads the skill. To update later, run step 1 again.

## Only console

macOS only. If the user asked for the console:

1. Ask which city the weather should be for, then run
   `git clone https://github.com/mfarachcolton/claude-paper-tools ~/ClaudePaperTools` (or `git -C ~/ClaudePaperTools pull`)
   and `sh ~/ClaudePaperTools/install-console.sh --city "<city>"`.
2. Walk the user through the three Safari steps the installer prints (the API credit tile reads the Console billing
   page in their own Safari). They sign in and change the settings themselves.
3. The table below the tiles is the first table of `publication-plan.tex` in their Overleaf clone
   (`~/Overleaf/<project>`); this needs Overleaf sync (macOS steps 1 and 2 below). If several projects have one, the
   newest is shown; pass `--plan <file>` to choose.
4. If the usage tile still says there is no reading after a few minutes, Claude Code isn't signed in for command-line
   use: the user runs `claude` in Terminal once and signs in with `/login`.

## Getting the files

```
git clone https://github.com/mfarachcolton/claude-paper-tools ~/ClaudePaperTools
```

If `~/ClaudePaperTools` already exists, this is an **update**: run `git -C ~/ClaudePaperTools pull`, then
`zsh ~/ClaudePaperTools/"Install Paper Tools.command" --no-prompt` (macOS) or redo the copy steps (Linux), and
skip the one-time steps (token, cookie, Tampermonkey) unless the installer says something is missing. On Linux,
re-apply the ports to the updated files.

Run the steps below from `~/ClaudePaperTools`.

Keep the user informed in short steps. Never ask the user to paste a token, cookie or password into the chat:
secrets go in through the clipboard commands below, which read and then clear the clipboard.

## macOS

1. Run `zsh "Install Paper Tools.command" --no-prompt` from this folder and show the user its "Still to do" list.
   - If it says Apple's command line tools are missing, tell the user to finish the installer window that opened,
     wait for them, and run it again.
   - Missing Skim or MacTeX: give the user the link it printed. If Homebrew (`brew`) is installed you may offer
     `brew install --cask skim` and `brew install --cask mactex-no-gui` instead (MacTeX is a ~5 GB download).
2. **Overleaf.** The user needs an Overleaf plan with Git integration (Account Settings shows a "Git Integration"
   section; https://www.overleaf.com/learn/how-to/Git_integration). Walk them through, one at a time:
   - **Git token:** overleaf.com > Account Settings > Git Integration > Generate token; they copy it (starts with
     `olp_`) and tell you. Then run `~/.overleaf-sync/bin/overleaf-sync set-token --clipboard`.
   - **Session cookie** (lets it discover projects): Safari > Settings > Advanced > "Show features for web developers";
     log in to overleaf.com; Develop > Show Web Inspector > Storage > Cookies > www.overleaf.com; copy the Value of
     `overleaf_session2` (in Chrome: Developer Tools > Application > Cookies). Then run
     `~/.overleaf-sync/bin/overleaf-sync set-cookie --clipboard`.
   - Once both are saved it clones every project edited in the last 90 days into `~/Overleaf`. Show
     `~/.overleaf-sync/bin/overleaf-sync status` and summarize it.
3. **dblp.** The user installs the Tampermonkey extension for Safari (https://www.tampermonkey.net/?browser=safari)
   and turns it on in Safari > Settings > Extensions, allowed on dblp.org. Then run
   `~/ClaudeTools/dblp-bridge/dblp install`, which opens the bridge script in Safari: they click Install. Test with
   `~/ClaudeTools/dblp-bridge/dblp search "strongly history-independent hashing" -n 3`. If Tampermonkey asks to
   allow a connection to 127.0.0.1, they choose "Always allow"; run the test again.
   If the user prefers Chrome or Firefox, Tampermonkey exists there too (https://www.tampermonkey.net/): set
   `DBLP_BROWSER` to that browser's app name (e.g. `export DBLP_BROWSER="Google Chrome"` in `~/.zshrc`).
4. **Skim:** tell the user to select text with the Text tool (Tools > Text Tool).
5. **api (optional).** It needs a Claude API key with credits (https://console.anthropic.com). The user runs this
   **in their own Terminal** and pastes the key at its prompt, never into the chat:
   `security add-generic-password -U -a "$USER" -s api-skill -w`. Then run `~/.claude/skills/api/api.sh check`.
6. Tell the user to quit and reopen Claude Code so it loads the skills, then to open a session in one of the
   folders in `~/Overleaf`.

## Linux

Skim and parts of the other tools are Mac-only (AppleScript, launchd, pbpaste, macOS notifications, Safari).
Port them, keeping every command and output format the same, then install.

1. **Needs:** Python 3, git, TeX Live with latexmk (https://tug.org/texlive/), and a PDF viewer with SyncTeX and
   D-Bus: Zathura (https://pwmt.org/projects/zathura/), or Okular (https://okular.kde.org) if the user prefers.
   For reading the selected text: xclip on X11 (https://github.com/astrand/xclip) or wl-clipboard on Wayland
   (https://github.com/bugaevc/wl-clipboard). Install with the distribution's package manager, asking the user first.
2. **area-style, pods-intro, spaa-intro, overleaf-review:** work as is; copy each folder to `~/.claude/skills/`
   (overleaf-review needs latexdiff, part of TeX Live).

   **proofread:** works as is. Copy `SKILL.md`, `style.md`, `proofread.py` to `~/.claude/skills/proofread/`;
   `chmod +x proofread.py`. Also as is: copy `arxiv/`, `polish/`, `updo/` and `reeval/` to `~/.claude/skills/`.
3. **skim → Zathura:** copy `skim/` to `~/.claude/skills/skim/` and rewrite `skim.py` for Zathura. Keep the same
   commands and exactly the same output of `where` (lines `PDF: …`, `TEXT: …`, `PAGE n: file.tex:a-b`, `NOTE: …`),
   because `proofread.py` parses it.
   - `where`: get the open PDF and current page from Zathura over D-Bus (`org.pwmt.zathura`); read the selected
     text from the primary selection (`xclip -o -selection primary` or `wl-paste --primary`); find it on the page
     with `pdftotext -bbox` to get coordinates; map them to file:line with `synctex edit`.
   - `line`: `zathura --synctex-forward`. `page`: Zathura's D-Bus `GotoPage`. `reload`: no-op (Zathura reloads).
   - `select`: Zathura can't set a selection by script, so scroll to and highlight the match with a search, and
     say so in its output.
   - Update `SKILL.md`: Zathura instead of Skim, no Text tool step. Test on a paper built with
     `latexmk -pdf -synctex=1`.
4. **dblp:** copy files as the macOS installer does (`SKILL.md`, `prune_fields.py` → `~/.claude/skills/dblp/`;
   `dblp`, `dblp-bridge.user.js`, `README.md` → `~/ClaudeTools/dblp-bridge/`). In `dblp`, replace
   `open -a <browser> <url>` with `xdg-open <url>` (or the browser named in `DBLP_BROWSER`). The user installs
   Tampermonkey in Firefox or Chrome (https://www.tampermonkey.net/), then do macOS step 3 there. Edit the skill's
   mentions of Safari.
5. **Overleaf sync:** port `overleaf-sync/overleaf-sync` (zsh): a systemd user timer instead of the launchd agent,
   `notify-send` instead of osascript notifications, `xclip`/`wl-paste` instead of `pbpaste`/`pbcopy`, settings and
   secrets in `~/.overleaf-sync` only (no iCloud Drive), and Python instead of its JavaScript-for-Automation helper.
   Keep the Claude Code hooks it installs. Install it and do macOS step 2 (the cookie comes from the browser's
   developer tools). If the user would rather not, they can clone projects by hand: `git clone
   https://git.overleaf.com/<project id>` with username `git` and the token as password.
6. **api:** copy `api/` to `~/.claude/skills/api/` and port `api.sh`: it keeps the key in the macOS Keychain
   (`security`), so use `secret-tool` (libsecret) or a file with mode 600 instead, both for `check` and for the
   `apiKeyHelper` command. Never ask for the key in the chat.
7. Restart Claude Code, as on macOS.
