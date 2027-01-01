#!/bin/bash
# Runs one bundled request with headless Claude Code, billed to the Claude API key in the login Keychain.
# Used by the api skill (/api). Nothing here ever prints the key.
#
#   api.sh check                      is the key stored and accepted (free), is Claude Code found
#   api.sh run --bundle FILE [opts]   send the bundle
#
#   --cwd DIR        project folder, read-only (default: the results folder)
#   --add-dir DIR    another folder it may read (repeatable)
#   --write DIR      a folder it may also change (repeatable)
#   --name SLUG      name for the results folder
#   --model ID       default claude-opus-5-6
#   --effort LEVEL   low|medium|high|xhigh|max, default high
#   --budget USD     spending cap for this run, default 3, at most $APISKILL_MAX (25)
#   --run            may run shell commands, in a sandbox that can write only to the results (and --write) folders
#   --no-web         no web search or fetch
#   --dry-run        set up the results folder and print the command, send nothing
set -u
SERVICE=api-skill
MAXBUDGET=${APISKILL_MAX:-25}
RESULTS=${APISKILL_RESULTS:-$HOME/api-runs}
HELPER="/usr/bin/security find-generic-password -s $SERVICE -w"
SETKEY="security add-generic-password -U -a \"\$USER\" -s $SERVICE -w"

die() { echo "api: $1" >&2; exit "${2:-1}"; }

find_claude() {
  local c
  for c in "${APISKILL_CLAUDE:-}" "$(command -v claude 2>/dev/null)" "${CLAUDE_CODE_EXECPATH:-}"; do
    [ -n "$c" ] && [ -x "$c" ] && { echo "$c"; return; }
  done
  # the desktop app's own copy, newest version
  /usr/bin/python3 -I - <<'EOF'
import glob, os, re
base = os.path.expanduser("~/Library/Application Support/Claude/claude-code")
found = glob.glob(base + "/*/claude.app/Contents/MacOS/claude") + glob.glob(base + "/*/*/claude.app/Contents/MacOS/claude")
ver = lambda p: [int(n) for n in re.findall(r"\d+", p[len(base) + 1:].split("/")[0])]
found = [p for p in found if os.access(p, os.X_OK)]
if found:
    print(max(found, key=ver))
EOF
}

have_key() { /usr/bin/security find-generic-password -s "$SERVICE" >/dev/null 2>&1; }

no_key() {
  echo "api: no API key in the Keychain. Run this yourself in Terminal and paste the key at its prompt:" >&2
  echo "  $SETKEY" >&2
  exit 2
}

cmd_check() {
  local c code
  c=$(find_claude)
  [ -n "$c" ] && echo "Claude Code: $c ($("$c" --version 2>/dev/null))" || die "Claude Code not found" 3
  have_key || no_key
  # listing models is free; the key goes to curl on stdin, so it is never on a command line
  code=$(/usr/bin/security find-generic-password -s "$SERVICE" -w |
    /usr/bin/awk '{printf "header = \"x-api-key: %s\"\n", $0}' |
    /usr/bin/curl -sS -m 20 -K - -H "anthropic-version: 2023-06-01" -o /dev/null -w '%{http_code}' https://api.anthropic.com/v1/models)
  case $code in
    200) echo "API key: stored in the Keychain and accepted" ;;
    401|403) die "the stored key was refused (HTTP $code). Store it again: $SETKEY" 2 ;;
    *) die "couldn't check the key (HTTP $code)" 1 ;;
  esac
}

absdir() { (cd "$1" 2>/dev/null && pwd -P) || die "not a folder: $1"; }

cmd_run() {
  local bundle="" cwd="" name=research model=claude-opus-5-6 effort=high budget=3 run=0 web=1 dry=0 reads="" writes=""
  while [ $# -gt 0 ]; do
    case $1 in
      --run) run=1; shift; continue ;;
      --no-web) web=0; shift; continue ;;
      --dry-run) dry=1; shift; continue ;;
    esac
    [ $# -ge 2 ] || die "$1 needs a value"
    case $1 in
      --bundle) bundle=$2 ;;
      --cwd) cwd=$(absdir "$2") || exit 1 ;;
      --add-dir) [ -d "$2" ] || die "not a folder: $2"; reads="$reads$(absdir "$2")"$'\n' ;;
      --write) [ -d "$2" ] || die "not a folder: $2"; writes="$writes$(absdir "$2")"$'\n' ;;
      --name) name=$2 ;;
      --model) model=$2 ;;
      --effort) effort=$2 ;;
      --budget) budget=$2 ;;
      *) die "unknown option $1" ;;
    esac
    shift 2
  done
  [ -n "$bundle" ] && [ -s "$bundle" ] || die "--bundle FILE is required and must not be empty"
  /usr/bin/awk -v b="$budget" -v m="$MAXBUDGET" 'BEGIN{exit !(b ~ /^[0-9]+(\.[0-9]+)?$/ && b+0 > 0 && b+0 <= m+0)}' ||
    die "--budget must be a number above 0 and at most $MAXBUDGET"
  local claude; claude=$(find_claude); [ -n "$claude" ] || die "Claude Code not found" 3
  [ $dry = 1 ] || have_key || no_key

  name=$(printf '%s' "$name" | /usr/bin/tr -cs 'A-Za-z0-9' '-' | /usr/bin/cut -c1-50 | /usr/bin/sed 's/^-//;s/-$//')
  mkdir -p "$RESULTS" || die "can't make $RESULTS"
  local out; out=$(mktemp -d "$RESULTS/$(date +%Y-%m-%d-%H%M)-${name:-research}-XXXX") || die "can't make a results folder"
  out=$(absdir "$out")
  mkdir "$out/files"
  cp "$bundle" "$out/request.md"
  [ -n "$cwd" ] || cwd="$out/files"

  # permissions and key helper, as a settings file for this run only
  READS="$reads" WRITES="$writes" CWD="$cwd" OUT="$out/files" RUN=$run WEB=$web HELPER="$HELPER" \
  /usr/bin/python3 -I - >"$out/settings.json" <<'EOF' || die "couldn't write the run's settings"
import json, os
e = os.environ
lines = lambda s: [x for x in s.split("\n") if x]
writes = [e["OUT"]] + lines(e["WRITES"])
reads = [e["CWD"]] + lines(e["READS"])
allow = ["Edit(/%s/**)" % d for d in writes]      # "//abs/path" is the rule syntax for an absolute path
if e["WEB"] == "1":
    allow += ["WebSearch", "WebFetch"]
s = {"apiKeyHelper": e["HELPER"],
     "permissions": {"allow": allow, "blockReadsOutsideWorkingDirectories": True}}
if e["RUN"] == "1":
    sim = "/private/tmp/simrun-%d" % os.getuid()
    os.makedirs(sim, mode=0o700, exist_ok=True)
    s["sandbox"] = {"enabled": True, "failIfUnavailable": True, "autoAllowBashIfSandboxed": True,
                    "allowUnsandboxedCommands": False,
                    "filesystem": {"allowWrite": writes + [sim],
                                   "denyWrite": [d for d in reads if d not in writes],
                                   "denyRead": ["~/.ssh", "~/Library/Keychains"]}}
print(json.dumps(s, indent=1))
EOF

  local tools="Read,Glob,Grep,Write,Edit"
  [ $web = 1 ] && tools="$tools,WebSearch,WebFetch"
  [ $run = 1 ] && tools="$tools,Bash"

  local system="This is an unattended run: nobody can answer questions, and anything not permitted is denied. Do not retry a denied action; say what you could not do. Your final message is saved as the answer, so make it complete and self-contained, and say what you checked and what you did not. Put every file you create in $out/files unless the request names another folder you may change. The project folder is $cwd. Your spending is capped at \$$budget, so read what you need, not everything, and give the main findings before the cap cuts you off."
  local simrun="$HOME/.claude/bin/simrun"   # optional CPU-slot wrapper, used if you have one
  [ $run = 1 ] && [ -x "$simrun" ] && system="$system Never overload this Mac: start every command expected to run more than about 10 seconds with $out/files/.simrun (.simrun -j N for N threads), keep each under about 2 GB of memory, and give any agent the same rule."

  # the sandbox can't read ~/.claude, so the run gets its own copy of the CPU-slot wrapper
  if [ $run = 1 ] && [ -x "$simrun" ]; then
    cp "$simrun" "$out/files/.simrun" && chmod +x "$out/files/.simrun" || die "couldn't copy $simrun"
  fi

  # --add-dir list: everything readable or writable besides the folder it starts in
  local args d start="$cwd"
  args=(-p --safe-mode --setting-sources "" --settings "$out/settings.json" --strict-mcp-config
        --permission-mode dontAsk --tools "$tools" --model "$model" --effort "$effort"
        --max-budget-usd "$budget" --no-session-persistence --output-format stream-json --verbose
        --append-system-prompt "$system")
  if [ $run = 1 ]; then start="$out/files"; else args[${#args[@]}]=--add-dir; args[${#args[@]}]="$out/files"; fi
  while IFS= read -r d; do
    [ -n "$d" ] && [ "$d" != "$start" ] && { args[${#args[@]}]=--add-dir; args[${#args[@]}]="$d"; }
  done <<EOF
$cwd
$reads$writes
EOF

  echo "results: $out"
  echo "model $model, effort $effort, cap \$$budget, commands $([ $run = 1 ] && echo sandboxed || echo no), web $([ $web = 1 ] && echo yes || echo no)"
  if [ $dry = 1 ]; then
    printf 'cd %q &&' "$start"; printf ' %q' "$claude" "${args[@]}"; echo
    return 0
  fi

  # a clean environment: no other sign-in, base URL or session variables leak in, so the Keychain key is what pays
  (cd "$start" && exec /usr/bin/env -i HOME="$HOME" USER="${USER:-$(id -un)}" LOGNAME="${USER:-$(id -un)}" \
      TMPDIR="${TMPDIR:-/tmp}" LANG="${LANG:-en_US.UTF-8}" SHELL=/bin/bash DISABLE_AUTOUPDATER=1 \
      PATH="$HOME/.claude/bin:/opt/homebrew/bin:/usr/local/bin:/Library/TeX/texbin:/usr/bin:/bin:/usr/sbin:/sbin" \
      "$claude" "${args[@]}" <"$out/request.md" >"$out/log.jsonl" 2>"$out/stderr.txt")
  local rc=$?

  OUT="$out" RC=$rc /usr/bin/python3 -I - <<'EOF'
import json, os, sys
out, rc = os.environ["OUT"], int(os.environ["RC"])
texts, init, res = [], {}, {}
for line in open(out + "/log.jsonl", errors="replace"):
    try:
        m = json.loads(line)
    except ValueError:
        continue
    if m.get("type") == "system" and m.get("subtype") == "init":
        init = m
    elif m.get("type") == "assistant":
        texts += [b["text"] for b in m["message"].get("content", []) if b.get("type") == "text"]
    elif m.get("type") == "result":
        res = m
err = open(out + "/stderr.txt", errors="replace").read().strip()
bad = rc != 0 or not res or res.get("is_error") or res.get("subtype") != "success"
answer = res.get("result") or "\n\n".join(texts)
open(out + "/answer.md", "w").write((answer or "(no answer)") + "\n")
sub = res.get("subtype", "no result")
print("status:", "ok" if not bad else "failed" if sub == "success" else sub)
if "total_cost_usd" in res:
    print("cost: $%.4f, %s turns" % (res["total_cost_usd"], res.get("num_turns", "?")))
print("billed by:", init.get("apiKeySource", "unknown"))
denied = sorted({d.get("tool_name", "?") + " " + str(d.get("tool_input", {}).get("file_path")
                 or d.get("tool_input", {}).get("command") or d.get("tool_input", {}).get("url") or "")
                 for d in res.get("permission_denials", [])})
for d in denied[:10]:
    print("denied:", d[:200])
for e in res.get("errors", []) or []:
    print("error:", str(e)[:500])
if bad and sub == "success":
    print("error:", str(res.get("result"))[:500])
if bad and err:
    print("stderr:", err[-800:])
made = [os.path.relpath(os.path.join(a, f), out) for a, _, fs in os.walk(out + "/files") for f in fs if f != ".simrun"]
for f in made[:20]:
    print("file:", out + "/" + f)
print("answer:", out + "/answer.md")
sys.exit(1 if bad else 0)
EOF
}

case ${1:-} in
  check) cmd_check ;;
  run) shift; cmd_run "$@" ;;
  *) /usr/bin/sed -n '2,19p' "$0"; exit 1 ;;
esac
