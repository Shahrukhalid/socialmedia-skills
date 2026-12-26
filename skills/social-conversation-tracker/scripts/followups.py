#!/usr/bin/env python3
"""Keep track of talks under posts and say which ones need an answer. Sends nothing.

    python3 followups.py add --who "Sara K" --where https://... --about "asked for a price" --next 2027-01-08
    python3 followups.py due
    python3 followups.py answered 3
    python3 followups.py close 3

The list is social/conversations.csv, which opens in any spreadsheet. One reminder
per person is the limit: after a second try without an answer the talk is closed.
"""
import argparse
import csv
import sys
from datetime import date, timedelta
from pathlib import Path

FIELDS = ["id", "who", "where", "about", "last", "next", "tries", "state"]


def load(path):
    if not path.exists():
        return []
    with path.open(encoding="utf-8-sig", newline="") as f:
        return [dict({k: "" for k in FIELDS}, **r) for r in csv.DictReader(f)]


def save(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_name(path.name + ".part")
    with part.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    part.replace(path)


def day(text):
    try:
        return date(*map(int, text.split("-")))
    except (ValueError, TypeError):
        raise ValueError("write dates like 2027-01-31, not " + repr(text)) from None


def main(argv=None, today=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    today = today or date.today()
    ap = argparse.ArgumentParser(description="Say which talks need an answer.")
    ap.add_argument("--file", type=Path, default=Path("social/conversations.csv"))
    sub = ap.add_subparsers(dest="do", required=True)
    p = sub.add_parser("add")
    p.add_argument("--who", required=True)
    p.add_argument("--where", required=True)
    p.add_argument("--about", required=True)
    p.add_argument("--next", help="when to look again, default in 2 days")
    sub.add_parser("due")
    for n in ("answered", "close"):
        sub.add_parser(n).add_argument("id")
    a = ap.parse_args(argv)
    try:
        rows = load(a.file)
        if a.do == "add":
            when = day(a.next) if a.next else today + timedelta(days=2)
            if any(r["who"].lower() == a.who.lower() and r["where"] == a.where and r["state"] == "open" for r in rows):
                raise ValueError("this talk is already on the list")
            number = max([int(r["id"]) for r in rows if r["id"].isdigit()] + [0]) + 1
            rows.append(dict(zip(FIELDS, [str(number), a.who, a.where, a.about, today.isoformat(), when.isoformat(), "0", "open"])))
            save(a.file, rows)
            print("Added {}: look again on {}".format(number, when))
        elif a.do == "due":
            waiting = sorted((r for r in rows if r["state"] == "open"), key=lambda r: r["next"])
            now = [r for r in waiting if day(r["next"]) <= today]
            for r in now:
                print("{:>3}  {}  {}\n     {}\n     {}".format(
                    r["id"], r["who"], "second and last try" if r["tries"] == "1" else "first follow-up", r["about"], r["where"]))
            print("{} due, {} waiting".format(len(now), len(waiting) - len(now)))
        else:
            row = next((r for r in rows if r["id"] == a.id), None)
            if not row:
                raise ValueError("there is no talk number " + a.id)
            if row["state"] != "open":
                raise ValueError("talk {} is already closed".format(a.id))
            tries = int(row["tries"] or 0) + 1
            row["last"] = today.isoformat()
            if a.do == "close" or tries >= 2:
                row["state"] = "closed"
            else:
                row["next"] = (today + timedelta(days=5)).isoformat()
            row["tries"] = str(tries if a.do == "answered" else row["tries"])
            save(a.file, rows)
            print("Talk {} is {}".format(a.id, "closed" if row["state"] == "closed" else "open, look again on " + row["next"]))
        return 0
    except (OSError, UnicodeDecodeError, ValueError) as e:
        print("Not done: {}".format(e), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
