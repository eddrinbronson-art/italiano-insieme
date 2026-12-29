"""Read public Duolingo profiles and record Italian progress in public/data.json."""
import json, sys, urllib.parse, urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo

def record(data, user, profile, now):
    day = now.date().isoformat()
    xp = sum(c.get("xp", 0) for c in profile.get("courses", []) if c.get("title") == "Italian")
    p = data.setdefault(user, {"days": {}})
    p.update(name=profile.get("username", user), streak=profile.get("streak", 0), italianXp=xp,
             checked=now.isoformat(timespec="minutes"))
    p["days"][day] = xp  # running Italian total at the last check of that day

def fetch(user):
    q = urllib.parse.urlencode({"username": user})
    req = urllib.request.Request("https://www.duolingo.com/2017-06-30/users?" + q,
                                 headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        users = json.load(r)["users"]
    if not users:
        raise ValueError("profile not found: " + user)
    return users[0]

if __name__ == "__main__":
    data = json.load(open("public/data.json"))
    failed = False
    for user in json.load(open("people.json")):
        try:
            record(data, user, fetch(user), datetime.now(ZoneInfo("America/New_York")))
        except Exception as e:  # keep the last good reading
            print(user, e); failed = True
    json.dump(data, open("public/data.json", "w"), indent=1)
    sys.exit(1 if failed else 0)
