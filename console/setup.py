"""Writes ~/.claude/console/config.json (weather place and, if given, the plan file) and the launchd agent."""
import argparse, json, os, plistlib, sys, urllib.parse, urllib.request

a = argparse.ArgumentParser()
a.add_argument("--city")
a.add_argument("--plan")
o = a.parse_args()
home = os.path.expanduser("~")
root = os.path.join(home, ".claude", "console")
cfg_path = os.path.join(root, "config.json")
try:
    with open(cfg_path) as f:
        cfg = json.load(f)
except (OSError, ValueError):
    cfg = {}
city = o.city
if not city and "lat" not in cfg:
    try:
        with open("/dev/tty", "r+") as tty:
            tty.write("City for the weather (Enter for New York): ")
            tty.flush()
            city = tty.readline().strip()
    except OSError:
        pass
if city:
    u = "https://geocoding-api.open-meteo.com/v1/search?count=1&name=" + urllib.parse.quote(city.split(",")[0].strip())
    try:
        with urllib.request.urlopen(u, timeout=20) as r:
            hit = json.load(r)["results"][0]
        cfg.update(place=hit["name"], lat=round(hit["latitude"], 2), lon=round(hit["longitude"], 2))
        print("Weather for %s, %s" % (hit["name"], hit.get("admin1") or hit.get("country", "")))
    except Exception as e:
        print("Couldn't find the city %r (%s); weather stays as before. Rerun with --city." % (city, e))
if o.plan:
    cfg["plan"] = o.plan
os.makedirs(os.path.join(root, "state"), exist_ok=True)
with open(cfg_path, "w") as f:
    json.dump(cfg, f, indent=1)
if sys.platform == "darwin":
    plist = os.path.join(home, "Library", "LaunchAgents", "com.claude.console.plist")
    os.makedirs(os.path.dirname(plist), exist_ok=True)
    log = os.path.join(home, "Library", "Logs", "claude-console.log")
    with open(plist, "wb") as f:
        plistlib.dump({"Label": "com.claude.console", "ProgramArguments": ["/usr/bin/python3", os.path.join(root, "console.py")],
                       "RunAtLoad": True, "KeepAlive": True, "StandardOutPath": log, "StandardErrorPath": log}, f)
