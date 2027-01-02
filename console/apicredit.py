"""API credit for the console's "API credit" tile (user, 2026-12-31).

The balance is shown only on the Claude Console billing page, which needs the user's sign-in. So every 3 hours the console loads that page in a tab of the user's own Safari, kept beside the console's tab, and reads its text
(Safari's automation windows have their own sign-ins, so they can't). Read only; no Claude involved. Since 2027-01 the page
loads only while its tab is in front, so the script brings it forward for a second or two and then puts the previous tab
back. Skipped while someone is using Safari (tried again at the next refresh), or when Safari isn't running; if the page shows the sign-in screen, the tile says so. State: api-credit.json in the console's state folder."""
import json, os, re, time
from datetime import datetime

HOME = os.path.expanduser("~")
STATE = os.path.join(os.environ.get("CONSOLE_STATE") or os.path.join(HOME, ".claude", "console", "state"), "api-credit.json")
URL = "https://platform.claude.com/spending/billing"
MONEY = r"\$([\d,]+(?:\.\d\d)?)"
DATE = r"((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* \d{1,2}, \d{4})(?: at (\d{1,2}:\d\d [AP]M))?"


def num(s):
    return float(s.replace(",", ""))


def when(day, clock):
    """The page gives dates in the browser's time zone (this Mac's own zone). Returns epoch seconds."""
    d = datetime.strptime(day.replace("Sept", "Sep")[:3] + day[day.index(" "):], "%b %d, %Y")
    if clock:
        t = datetime.strptime(clock, "%I:%M %p")
        d = d.replace(hour=t.hour, minute=t.minute)
    else:
        d = d.replace(hour=23, minute=59)
    return int(d.timestamp())


def parse(text):
    """{"purchased": dollars, "grants": [{"name", "left", "of", "expires", "applies"}]} or None if not the billing page."""
    if "Credit balance" not in text or "Billing" not in text:
        return None
    out = {"purchased": None, "grants": []}
    m = re.search(MONEY + r"\s+" + MONEY + r" promotional credit available", text) or \
        re.search(r"Promotional credits may apply[^$]*" + MONEY, text)
    if m:
        out["purchased"] = num(m.group(1))
    body = text.split("Date granted", 1)[1] if "Date granted" in text else ""
    body = re.split(r"Payment details|Invoice history", body)[0]
    for m in re.finditer(r"([^$]*?)\s*" + MONEY + r" of " + MONEY + r"\s*(.*?)\s*" + DATE + r"(?: [A-Z]{2,4})?\s*" + DATE, body):
        out["grants"].append({"name": m.group(1).strip()[-60:], "left": num(m.group(2)), "of": num(m.group(3)),
                              "applies": m.group(4).strip()[:200], "expires": when(m.group(5), m.group(6))})
    return out


def update(log=print):
    """Reads the billing page in the user's own Safari (signed in there): a tab kept beside the console's tab, made if
    missing and reloaded each time (apicredit.applescript). The tab is never closed by script."""
    import subprocess
    if subprocess.run(["pgrep", "-x", "Safari"], capture_output=True).returncode:
        log("api credit: Safari isn't running, skipped")
        return None
    try:
        old = json.load(open(STATE))
    except Exception:
        old = {}
    script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "apicredit.applescript")
    try:
        r = subprocess.run(["/usr/bin/osascript", script], capture_output=True, text=True, timeout=90)
        text = r.stdout
        if r.returncode:
            log("api credit script:", r.stderr.strip()[:200])
    except subprocess.TimeoutExpired:
        text = ""
    text = re.sub(r"\s+", " ", text)
    if text.strip() == "SAFARI IN USE":
        log("api credit: Safari is in use, skipped")
        return old
    got = parse(text) if "Invoice history" in text else None
    now = int(time.time())
    if got is None or not (got["grants"] or got["purchased"] is not None):
        signed_out = "Continue with email" in text or "Continue with Google" in text
        why = "Sign in to the Claude Console in Safari" if signed_out else \
              "No Safari window with the console open" if "NO CONSOLE WINDOW" in text else "Couldn't read the billing page"
        old.update(error=why, tried=now)
        log("api credit: " + why)
    else:
        old = dict(got, t=now, tried=now, error=None)
        log("api credit: $%.2f promotional, $%.2f purchased" % (sum(g["left"] for g in got["grants"]), got["purchased"] or 0))
    tmp = STATE + ".tmp"
    json.dump(old, open(tmp, "w"))
    os.replace(tmp, STATE)
    return old


def for_page():
    try:
        d = json.load(open(STATE))
    except Exception:
        return None                                   # never read: no tile
    now = time.time()
    grants = [g for g in d.get("grants", []) if g["expires"] > now]
    if "t" not in d:
        return {"error": d.get("error"), "url": URL}
    out = {"t": d["t"] * 1000, "error": d.get("error"), "purchased": d.get("purchased"),
           "grants": [dict(g, expires=g["expires"] * 1000) for g in grants], "url": URL}
    if "t" in d:
        out["left"] = round(sum(g["left"] for g in grants) + (d.get("purchased") or 0), 2)
        out["of"] = round(sum(g["of"] for g in grants), 2)
        out["expires"] = min((g["expires"] for g in grants), default=None)
        out["expires"] = out["expires"] and out["expires"] * 1000
    return out


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["update"]:
        update()
    print(json.dumps(for_page(), indent=1))
