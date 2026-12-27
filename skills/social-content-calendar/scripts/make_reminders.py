#!/usr/bin/env python3
"""Turn social/calendar.md into a calendar file (.ics) for any phone or computer.

    python3 make_reminders.py social/calendar.md --zone Asia/Karachi -o social/reminders.ics

Every row with a date and a time becomes a reminder at that moment. Rows marked
"published" or "idea" are left out. Free, offline, and no account needed.
"""
import argparse
import hashlib
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

try:
    from zoneinfo import ZoneInfo
except ImportError:  # Python 3.8
    ZoneInfo = None


def table(text):
    """Read the first Markdown table that has a Date column."""
    head = None
    for raw in text.splitlines():
        line = raw.strip()
        if not line.startswith("|"):
            if head:
                return
            continue
        cells = [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", line.strip("|"))]
        if head is None:
            low = [c.lower() for c in cells]
            if any(c.startswith("date") for c in low):
                head = low
            continue
        if all(re.fullmatch(r":?-+:?", c or "-") for c in cells):
            continue
        yield dict(zip(head, cells))  # noqa: B905


def pick(row, start):
    return next((v for k, v in row.items() if k.startswith(start)), "")


def escape(s):
    return s.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def fold(line):
    """Calendar files allow 75 bytes per line. Longer ones continue after a space."""
    out, cur = [], ""
    for ch in line:
        if len((cur + ch).encode("utf-8")) > 74:
            out.append(cur)
            cur = " "
        cur += ch
    out.append(cur)
    return "\r\n".join(out)


def build(text, zone, minutes, now):
    events, skipped, seen = [], [], {}
    for row in table(text):
        status = pick(row, "status").lower()
        if status.startswith(("published", "idea")):
            continue
        day = re.search(r"\d{4}-\d{2}-\d{2}", pick(row, "date"))
        clock = re.search(r"\b(\d{1,2}):(\d{2})\s*(?:([ap])\.?m\b)?", pick(row, "time") or re.sub(r"\d{4}-\d{2}-\d{2}", " ", pick(row, "date")), re.I)
        name = "{}: {}".format(pick(row, "platform") or pick(row, "network") or "Post", pick(row, "subject") or pick(row, "post") or "no subject")
        try:
            if not (day and clock):
                raise ValueError
            hour = int(clock.group(1))
            if clock.group(3):
                if not 1 <= hour <= 12:
                    raise ValueError
                hour = hour % 12 + (12 if clock.group(3).lower() == "p" else 0)
            at = datetime.strptime(day.group(), "%Y-%m-%d").replace(hour=hour, minute=int(clock.group(2)), tzinfo=zone)
        except ValueError:
            skipped.append(name)
            continue
        start = at.astimezone(timezone.utc)
        need = next((v for k, v in row.items() if k.startswith("material")), "")
        note = "Status: {}\nMaterial: {}".format(status or "not set", need or "none")
        # The same id when the plan is saved again, another one for a second post like it on that day.
        same = "{}|{}".format(day.group(), name)
        seen[same] = seen.get(same, 0) + 1
        uid = hashlib.sha256((same if seen[same] == 1 else "{}|{}".format(same, seen[same])).encode("utf-8")).hexdigest()[:24]
        form = "%Y%m%dT%H%M%SZ"
        events += ["BEGIN:VEVENT", "UID:{}@social-calendar".format(uid), "DTSTAMP:" + now.strftime(form),
                   "DTSTART:" + start.strftime(form), "DTEND:" + (start + timedelta(minutes=15)).strftime(form),
                   "SUMMARY:" + escape(name), "DESCRIPTION:" + escape(note),
                   "BEGIN:VALARM", "ACTION:DISPLAY", "DESCRIPTION:" + escape(name),
                   "TRIGGER:-PT{}M".format(minutes), "END:VALARM", "END:VEVENT"]
    body = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Social calendar//EN"] + events + ["END:VCALENDAR"]
    return "\r\n".join(map(fold, body)) + "\r\n", events.count("BEGIN:VEVENT"), skipped


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Make a calendar file from the posting plan.")
    ap.add_argument("file")
    ap.add_argument("--zone", required=True, help="time zone of the plan, for example Asia/Karachi or +05:00")
    ap.add_argument("--minutes", type=int, default=10, help="remind this many minutes before")
    ap.add_argument("-o", "--out", required=True)
    a = ap.parse_args(argv)
    fixed = re.fullmatch(r"([+-])(\d{2}):(\d{2})", a.zone)
    try:
        if fixed:
            shift = timedelta(hours=int(fixed.group(2)), minutes=int(fixed.group(3)))
            zone = timezone(shift if fixed.group(1) == "+" else -shift)
        elif ZoneInfo:
            zone = ZoneInfo(a.zone)
        else:
            raise ValueError("old Python")
    except Exception:
        print("Time zone {} is not known here. Give it as a shift, for example +05:00.".format(a.zone), file=sys.stderr)
        return 2
    try:
        raw = Path(a.file).read_bytes()
        text = raw.decode("utf-16" if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig")
        made, n, skipped = build(text, zone, max(0, a.minutes), datetime.now(timezone.utc))
    except (OSError, UnicodeDecodeError) as e:
        print("Cannot read the plan: {}".format(e), file=sys.stderr)
        return 2
    for name in skipped:
        print("Left out, no clear date and time: " + name)
    if not n:
        print("Nothing to remind about. Dates must look like 2027-01-31 and times like 18:30.", file=sys.stderr)
        return 1
    try:
        Path(a.out).write_bytes(made.encode("utf-8"))
    except OSError as e:
        print("Cannot save: {}".format(e), file=sys.stderr)
        return 2
    print("Saved {} with {} reminders".format(a.out, n))
    return 0


if __name__ == "__main__":
    sys.exit(main())
