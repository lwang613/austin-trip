"""plan.json -> docs/data.json + docs/ics/<name>.ics, after checking for clashes.

python3 build.py            build the public site (no address, no kids' names)
python3 build.py --private  write full calendars to private/ics (needs private.json; both are git-ignored)
"""
import hashlib, json, os, sys
from datetime import date, datetime, timedelta

PEOPLE = ["Dad", "Mom", "Thomas", "Joanna", "Samuel", "Hyrum", "Ben", "Lucas", "Yu Pei"]
PRIVATE = "--private" in sys.argv
CFG = json.load(open("private.json")) if PRIVATE else {"house": "The house", "A": "A", "E": "E", "VR": "Check in online before you go; the link is in Samuel's inbox."}
STAMP = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")

TZ = """BEGIN:VTIMEZONE
TZID:America/Chicago
BEGIN:STANDARD
DTSTART:19701101T020000
RRULE:FREQ=YEARLY;BYMONTH=11;BYDAY=1SU
TZOFFSETFROM:-0500
TZOFFSETTO:-0600
TZNAME:CST
END:STANDARD
BEGIN:DAYLIGHT
DTSTART:19700308T020000
RRULE:FREQ=YEARLY;BYMONTH=3;BYDAY=2SU
TZOFFSETFROM:-0600
TZOFFSETTO:-0500
TZNAME:CDT
END:DAYLIGHT
END:VTIMEZONE""".split("\n")


def slug(name):
    return name.lower().replace(" ", "-")


def times(e):
    d = date.fromisoformat(e["date"])
    s = datetime.combine(d, datetime.strptime(e["start"], "%H:%M").time())
    t = datetime.combine(d, datetime.strptime(e["end"], "%H:%M").time())
    return s, t + timedelta(days=1) if t <= s else t


def load():
    events = json.load(open("plan.json"))
    for e in events:
        for k in ("title", "notes"):
            e[k] = e[k].replace("{A}", CFG["A"]).replace("{E}", CFG["E"]).replace("{VR}", CFG["VR"])
        for p, job in e.get("jobs", {}).items():
            if p not in e["who"]:
                sys.exit(f'{e["date"]} {e["title"]}: {p} has a job but is not in "who"')
            e["jobs"][p] = job.replace("{A}", CFG["A"]).replace("{E}", CFG["E"]).replace("{VR}", CFG["VR"])
        if e.pop("house", False):
            e["loc"] = CFG["house"]
    return events


def check(events):
    bad = 0
    for p in PEOPLE:
        mine = sorted((*times(e), e["title"]) for e in events if p in e["who"])
        for a, b in zip(mine, mine[1:]):
            if b[0] < a[1]:
                bad += 1
                print(f"CLASH {p} {a[0]:%b %d %H:%M} {a[2]} <> {b[2]}")
    if bad:
        sys.exit(f"{bad} clash(es): fix plan.json")


def esc(s):
    return s.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def fold(line):
    out, b = [], line.encode()
    while len(b) > 73:
        cut = 73
        while b[cut] & 0xC0 == 0x80:
            cut -= 1
        out.append(b[:cut].decode())
        b = b[cut:]
    return "\r\n ".join(out + [b.decode()])


def ics(person, events):
    L = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Austin trip//EN", "CALSCALE:GREGORIAN", "METHOD:PUBLISH",
         f"X-WR-CALNAME:Austin trip - {person}", "X-WR-TIMEZONE:America/Chicago", "REFRESH-INTERVAL;VALUE=DURATION:PT1H", *TZ]
    for e in events:
        # events marked "own" are already on Lucas's calendar
        if person not in e["who"] or e.get("own"):
            continue
        s, t = times(e)
        others = [p for p in e["who"] if p != person]
        jobs = e.get("jobs", {})
        rest = [f"- {p}: {jobs[p]}" for p in others if p in jobs]
        desc = "\n\n".join(x for x in (
            "YOUR JOB: " + jobs[person] if person in jobs else "",
            e["notes"],
            "Everyone else's jobs:\n" + "\n".join(rest) if rest else "",
            "With: " + ", ".join(others) if others else "") if x)
        uid = hashlib.md5(f'{person}{e["date"]}{e["start"]}{e["title"]}'.encode()).hexdigest()
        L += ["BEGIN:VEVENT", f"UID:{uid}@austin-trip", f"DTSTAMP:{STAMP}",
              f"DTSTART;TZID=America/Chicago:{s:%Y%m%dT%H%M%S}", f"DTEND;TZID=America/Chicago:{t:%Y%m%dT%H%M%S}",
              "SUMMARY:" + esc(e["title"])]
        if e["loc"]:
            L.append("LOCATION:" + esc(e["loc"]))
        if desc:
            L.append("DESCRIPTION:" + esc(desc))
        L.append("END:VEVENT")
    return "\r\n".join(map(fold, L + ["END:VCALENDAR"])) + "\r\n"


events = load()
check(events)
out = "private/ics" if PRIVATE else "docs/ics"
os.makedirs(out, exist_ok=True)
for p in PEOPLE:
    with open(f"{out}/{slug(p)}.ics", "w", newline="") as fh:
        fh.write(ics(p, events))
if not PRIVATE:
    with open("docs/data.json", "w") as fh:
        json.dump({"people": PEOPLE, "events": events}, fh, ensure_ascii=False, indent=0)
print(f"{len(events)} events, no clashes -> {out}")
