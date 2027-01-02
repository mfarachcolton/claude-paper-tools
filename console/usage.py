"""Claude plan usage for the console's "Claude usage" tile (user, 2026-12-30).

The only place a script can read the plan's weekly limit is the rate-limit note Claude attaches to a reply, so every
30 minutes poll() sends a one-word request to Haiku (`claude -p`, no tools) and keeps the note: percent of the weekly
limit used, when the week renews, and any per-model limit. for_page() turns the log into the tile's numbers: the burn
rate, when the limit would run out at that rate, and whether that is before the renewal.
State: usage-log.jsonl in ~/.claude/console/state (one line per reading, 5 weeks kept)."""
import glob, json, os, subprocess, time

HOME = os.path.expanduser("~")
STATE_DIR = os.environ.get("CONSOLE_STATE") or os.path.join(HOME, ".claude", "console", "state")
LOG = os.path.join(STATE_DIR, "usage-log.jsonl")
EVERY = 1800
WEEK = 7 * 86400
KEEP = 35 * 86400
SCOPE_NAMES = {"264d05e766ec": "Fable"}      # per-model weekly limits come with an id only
_err = {"msg": None}


def claude_bin():
    p = os.path.join(HOME, ".local", "bin", "claude")
    if os.path.exists(p):
        return p
    found = glob.glob(os.path.join(HOME, "Library/Application Support/Claude/claude-code/*/*/claude.app/Contents/MacOS/claude"))
    key = lambda s: [int(x) if x.isdigit() else 0 for x in s.split("/claude-code/")[1].split("/")[0].split(".")]
    return max(found, key=key) if found else None


def read_log():
    out = []
    try:
        for line in open(LOG):
            try:
                out.append(json.loads(line))
            except Exception:
                pass
    except FileNotFoundError:
        pass
    return out


def parse(stdout):
    """The newest weekly reading in `claude -p --output-format stream-json` output, or None."""
    rec = None
    for line in stdout.splitlines():
        try:
            d = json.loads(line)
        except Exception:
            continue
        if d.get("type") != "rate_limit_event":
            continue
        info = d.get("rate_limit_info") or {}
        w = (info.get("unifiedWindows") or {}).get("seven_day")
        if not w and info.get("rateLimitType") == "seven_day":
            w = info
        if not w or w.get("utilization") is None or not w.get("resetsAt"):
            continue
        scopes = {}
        for group in (info.get("usageScopes") or {}).values():
            if isinstance(group, dict):
                for k, v in group.items():
                    if isinstance(v, dict) and v.get("utilization") is not None:
                        scopes[k] = round(v["utilization"] * 100, 1)
        rec = {"pct": round(w["utilization"] * 100, 1), "resets_at": int(w["resetsAt"]), "scopes": scopes}
    return rec


def poll():
    c = claude_bin()
    if not c:
        raise RuntimeError("Claude Code isn't installed")
    env = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "ANTHROPIC"))}
    env["PATH"] = os.path.join(HOME, ".local", "bin") + ":/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin"
    r = subprocess.run([c, "-p", "--tools", "", "--strict-mcp-config", "--no-session-persistence", "--model", "haiku",
                        "--output-format", "stream-json", "--verbose"], input="Reply with the single word ok.",
                       cwd=STATE_DIR, env=env, capture_output=True, text=True, timeout=180)
    rec = parse(r.stdout)
    if not rec:
        raise RuntimeError("no weekly limit in Claude's reply" + (": " + r.stderr.strip()[:200] if r.stderr.strip() else ""))
    rec["t"] = int(time.time())
    rows = [x for x in read_log() if x.get("t", 0) > rec["t"] - KEEP] + [rec]
    tmp = LOG + ".tmp"
    with open(tmp, "w") as f:
        f.write("".join(json.dumps(x) + "\n" for x in rows))
    os.replace(tmp, LOG)
    return rec


def loop():
    time.sleep(15)
    while True:
        try:
            rows = read_log()
            if not rows or time.time() - rows[-1].get("t", 0) >= EVERY - 30:
                poll()
            _err["msg"] = None
        except Exception as e:
            _err["msg"] = str(e)[:300]
        time.sleep(EVERY)


def predict(rows, now):
    """rows: this week's readings, oldest first, the last one current. Times in seconds."""
    cur = rows[-1]
    pct, reset = cur["pct"], cur["resets_at"]
    start = reset - WEEK
    out = {"pct": pct, "resets_at": reset * 1000, "start": start * 1000, "t": cur["t"] * 1000}
    recent = [x for x in rows if x["t"] >= now - 86400]
    rate = basis = None
    if len(recent) >= 2 and recent[-1]["t"] - recent[0]["t"] >= 3 * 3600:
        rate = (recent[-1]["pct"] - recent[0]["pct"]) / (recent[-1]["t"] - recent[0]["t"])
        hrs = round((recent[-1]["t"] - recent[0]["t"]) / 3600)
        basis = "the last %d hours" % hrs
    if rate is None:
        rate = pct / max(cur["t"] - start, 3600)
        basis = "this week's average"
    rate = max(rate, 0)
    out["rate_per_day"] = round(rate * 86400, 1)
    out["basis"] = basis
    out["week_avg_per_day"] = round(pct / max(cur["t"] - start, 3600) * 86400, 1)
    if pct >= 100:
        out["out_at"] = cur["t"] * 1000
    elif rate > 0:
        out["out_at"] = int((now + (100 - pct) / rate) * 1000)
    else:
        out["out_at"] = None
    out["at_reset_pct"] = round(min(pct + rate * max(reset - now, 0), 999), 0)
    out["short"] = bool(out["out_at"] and out["out_at"] < reset * 1000)
    return out


def for_page(now=None):
    now = now or time.time()
    rows = read_log()
    if not rows:
        return {"error": _err["msg"] or "No reading yet"}
    cur = rows[-1]
    if cur["resets_at"] <= now:                       # the week renewed since the last reading
        return {"renewed": True, "t": cur["t"] * 1000, "resets_at": cur["resets_at"] * 1000, "error": _err["msg"]}
    week = [x for x in rows if x.get("resets_at") == cur["resets_at"]]
    out = predict(week, now)
    out["pts"] = [[x["t"] * 1000, x["pct"]] for x in week]
    out["scopes"] = [{"name": SCOPE_NAMES.get(k, "Another model limit"), "pct": v} for k, v in (cur.get("scopes") or {}).items()]
    out["error"] = _err["msg"]
    return out


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["poll"]:
        print(poll())
    print(json.dumps(for_page(), indent=1))
