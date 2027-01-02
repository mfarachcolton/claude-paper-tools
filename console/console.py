#!/usr/bin/python3
"""Console: a small local web page at http://localhost:8790/ (this Mac only).

Top row: weather now, rain forecast (Open-Meteo), this Mac's CPU load and memory pressure, Claude plan usage and API
credit. Below: the first table of your publication plan (publication-plan.tex in your Overleaf clone).
Settings: ~/.claude/console/config.json {"place", "lat", "lon", "plan"}. State: ~/.claude/console/state."""
import json, os, re, subprocess, sys, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import apicredit, plan, usage

HOME = os.path.expanduser("~")
PORT = int(os.environ.get("CONSOLE_PORT", "8790"))
CONFIG = os.environ.get("CONSOLE_CONFIG") or os.path.join(HOME, ".claude", "console", "config.json")
try:
    with open(CONFIG) as f:
        CFG = json.load(f)
except (OSError, ValueError):
    CFG = {}
CFG.setdefault("place", "New York")
CFG.setdefault("lat", 40.71)
CFG.setdefault("lon", -74.01)
RAIN_PROB = 40    # an hour counts as rainy at this chance or more
_outdoor = {"temp_f": None}


def rain_forecast(h):
    """Next 36 hours (Open-Meteo hourly) -> the first stretch of hours with a 40 %+ chance: {"start", "end" (local ISO hours), "prob" (max %),
    "inches" (total), "snow"}, or {"none": True, "max": max %} when no hour qualifies (user, 2026-11-25)."""
    ts, pr, mm, code = (h.get(k) or [] for k in ("time", "precipitation_probability", "precipitation", "weather_code"))
    wet = [(pr[i] or 0) >= RAIN_PROB for i in range(len(ts))]   # chance only, no amount test (user, 2026-11-27)
    if True not in wet:
        return {"none": True, "max": max((p or 0) for p in pr) if pr else None, "until": ts[-1] if ts else None}
    a = wet.index(True)
    b = a
    while b + 1 < len(ts) and wet[b + 1]:
        b += 1
    snow = sum(1 for i in range(a, b + 1) if code[i] in (71, 73, 75, 77, 85, 86)) > (b - a + 1) / 2
    return {"start": ts[a], "end": ts[b], "prob": max((pr[i] or 0) for i in range(a, b + 1)),
            "inches": round(sum((mm[i] or 0) for i in range(a, b + 1)), 2), "snow": snow}


def outdoor_loop():
    """Outdoor temperature and humidity from Open-Meteo (the place set at install), every 10 minutes."""
    import urllib.request
    while True:
        try:
            u = ("https://api.open-meteo.com/v1/forecast?latitude=%s&longitude=%s&current=temperature_2m,"
                 "relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m,wind_gusts_10m,precipitation,is_day"
                 "&hourly=precipitation_probability,precipitation,weather_code&forecast_hours=36&timezone=auto"
                 "&temperature_unit=fahrenheit&wind_speed_unit=mph&precipitation_unit=inch" % (CFG["lat"], CFG["lon"]))
            with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "console/1.0"}), timeout=20) as r:
                j = json.load(r)
            c = j["current"]
            _outdoor["rain"] = rain_forecast(j.get("hourly") or {})
            hj = j.get("hourly") or {}
            _outdoor["rain_hours"] = {"time": hj.get("time") or [], "prob": hj.get("precipitation_probability") or []}   # rain hover plot (user, 2026-12-09)
            try:                                    # today's high and low with their hours (user, 2026-11-27)
                # also feels-like and wind by hour, for the temperature tile's hover plots (user, 2026-12-09)
                u2 = ("https://api.open-meteo.com/v1/forecast?latitude=%s&longitude=%s&hourly=temperature_2m,apparent_temperature,"
                      "wind_speed_10m,wind_gusts_10m&forecast_days=1&timezone=auto&temperature_unit=fahrenheit&wind_speed_unit=mph"
                      % (CFG["lat"], CFG["lon"]))
                with urllib.request.urlopen(urllib.request.Request(u2, headers={"User-Agent": "console/1.0"}), timeout=20) as r:
                    hh = json.load(r)["hourly"]
                _outdoor["hours"] = {"time": hh["time"], "temp": hh["temperature_2m"], "feels": hh.get("apparent_temperature") or [],
                                     "wind": hh.get("wind_speed_10m") or [], "gust": hh.get("wind_gusts_10m") or []}
                tt = [(v, t) for v, t in zip(hh["temperature_2m"], hh["time"]) if v is not None]
                hi, lo = max(tt), min(tt)
                _outdoor["today"] = {"hi": hi[0], "hi_t": hi[1], "lo": lo[0], "lo_t": lo[1]}
            except Exception:
                pass
            _outdoor.update(temp_f=c["temperature_2m"], rh=c["relative_humidity_2m"], feels_f=c.get("apparent_temperature"),
                            code=c.get("weather_code"), wind_mph=c.get("wind_speed_10m"), gust_mph=c.get("wind_gusts_10m"),
                            precip_in=c.get("precipitation"), is_day=c.get("is_day"), t=time.time())
        except Exception:
            pass
        time.sleep(600)


def mac_status():
    """This Mac's CPU load and memory pressure, for the top row (user, 2026-12-09: the Mac swapped to a crawl)."""
    def sc(name):
        return subprocess.run(["sysctl", "-n", name], capture_output=True, text=True, timeout=5).stdout.strip()
    l1, l5, l15 = os.getloadavg()
    out = {"load": [round(l1, 1), round(l5, 1), round(l15, 1)], "cpus": int(sc("hw.ncpu") or 0)}
    try:
        out["pressure"] = {1: "normal", 2: "warning", 4: "critical"}.get(int(sc("kern.memorystatus_vm_pressure_level")), "unknown")
        out["free_pct"] = int(sc("kern.memorystatus_level"))
        m = re.search(r"used = ([\d.]+)M", sc("vm.swapusage"))
        out["swap_gb"] = round(float(m.group(1)) / 1024, 1) if m else None
    except Exception as e:
        out["error"] = str(e)
    out.update(_top_procs())
    return out


_TOP = {"t": 0, "v": {}}
_NICE = [("com.apple.WebKit", "Safari web page"), ("language_server", "Antigravity"), ("Antigravity", "Antigravity"),
         ("Claude", "Claude"), ("Dropbox", "Dropbox"), ("bztransmit", "Backblaze"), ("bzserv", "Backblaze"),
         ("fileproviderd", "File syncing (fileproviderd)"), ("WindowServer", "WindowServer (draws the screen)"),
         ("corespotlightd", "Spotlight indexing"), ("mds", "Spotlight indexing"), ("Google Chrome", "Chrome"),
         ("kernel_task", "macOS kernel"), ("Safari", "Safari")]


def _nice(name):
    name = name.strip().rsplit("/", 1)[-1]
    for k, v in _NICE:
        if name.startswith(k):
            return v
    return name


def _top_procs():
    """Biggest memory and CPU users, for the tiles' hover explanations; cached 60 s (top takes ~2 s)."""
    if time.time() - _TOP["t"] < 60:
        return _TOP["v"]
    v = {}
    try:
        txt = subprocess.run(["top", "-l", "1", "-o", "mem", "-n", "6", "-stats", "command,mem"],
                             capture_output=True, text=True, timeout=10).stdout.splitlines()
        mem = []
        for line in txt[-6:]:
            m = re.match(r"(.+?)\s+(\d+(?:\.\d+)?)([KMG])\+?\s*$", line)
            if m:
                gb = float(m.group(2)) / {"K": 2**20, "M": 1024, "G": 1}[m.group(3)]
                mem.append({"name": _nice(m.group(1)), "gb": round(gb, 1)})
        v["mem_top"] = mem[:5]
        txt = subprocess.run(["ps", "-Ao", "pcpu=,comm=", "-r"], capture_output=True, text=True, timeout=10).stdout.splitlines()
        cpu = []
        for line in txt[:5]:
            pc, _, name = line.strip().partition(" ")
            cpu.append({"name": _nice(name), "pct": round(float(pc))})
        v["cpu_top"] = cpu
    except Exception as e:
        v["top_error"] = str(e)
    _TOP.update(t=time.time(), v=v)
    return v


def credit_loop():
    """The Console billing page, read in Safari every 3 hours (apicredit.py)."""
    time.sleep(30)
    while True:
        try:
            apicredit.update(lambda *a: print(*a, file=sys.stderr, flush=True))
        except Exception as e:
            print("api credit:", e, file=sys.stderr, flush=True)
        time.sleep(3 * 3600)


def part(fn):
    try:
        return fn()
    except Exception as e:
        return {"error": str(e)}


def build():
    return {"now": int(time.time() * 1000), "place": CFG["place"], "outdoor": dict(_outdoor), "mac": part(mac_status),
            "usage": part(usage.for_page), "apicredit": part(apicredit.for_page),
            "plan": part(lambda: plan.first_table(CFG.get("plan")))}


class H(BaseHTTPRequestHandler):
    def send(self, code, body, ctype="application/json"):
        b = body if isinstance(body, bytes) else body.encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        p = self.path.split("?")[0]
        if p in ("/", "/index.html"):
            with open(os.path.join(HERE, "index.html"), "rb") as f:
                return self.send(200, f.read(), "text/html")
        if p == "/api/data":
            return self.send(200, json.dumps(build()))
        self.send(404, "not found", "text/plain")

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    os.makedirs(usage.STATE_DIR, exist_ok=True)
    threading.Thread(target=outdoor_loop, daemon=True).start()
    if not os.environ.get("CONSOLE_DEMO"):       # demo: show what is in the state folder, ask nothing
        threading.Thread(target=usage.loop, daemon=True).start()
        threading.Thread(target=credit_loop, daemon=True).start()
    ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
