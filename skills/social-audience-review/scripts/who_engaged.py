#!/usr/bin/env python3
"""Count who reacts again and again, from lists the person exported or typed. Offline.

    python3 who_engaged.py post1.csv post2.csv --fit "owner,founder,shop" --not "student,recruiter"

Each file is one post. It needs a name column. A headline, bio or job column is used
for --fit and --not, and a comment column shows who wrote something.
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from read_table import read_table  # noqa: E402

COLUMNS = {"name": ("name", "full name", "user", "author", "username", "handle"),
           # Two people can share a name, so a handle or address decides who is who.
           "key": ("handle", "username", "profile url", "profile link", "profile", "linkedin url", "url", "user"),
           "about": ("headline", "bio", "title", "job", "occupation", "about", "description"),
           "comment": ("comment", "text", "reply", "message")}


def column(headers, kind):
    low = {h.strip().lower(): h for h in headers if h}
    return next((low[c] for c in COLUMNS[kind] if c in low), None)


def words(text):
    return [w.strip().lower() for w in (text or "").split(",") if w.strip()]


def has(text, wanted):
    return [w for w in wanted if re.search(r"(?<!\w)" + re.escape(w) + r"(?!\w)", text.lower())]


def collect(files):
    people = {}
    for f in files:
        _, rows = read_table(f, sum(COLUMNS.values(), ()))
        if not rows:
            continue
        name, key, about, comment = (column(rows[0], k) for k in COLUMNS)
        if not name:
            raise ValueError("{} has no name column. Columns: {}".format(f, ", ".join(h for h in rows[0] if h)))
        for r in rows:
            who = (r.get(name) or "").strip()
            if not who:
                continue
            p = people.setdefault(((r.get(key) or "").strip() if key else "").lower() or who.lower(), {"name": who, "about": "", "posts": set(), "comments": 0})
            p["posts"].add(str(f))
            p["about"] = p["about"] or (r.get(about) or "").strip() if about else p["about"]
            p["comments"] += bool(comment and (r.get(comment) or "").strip())
    return list(people.values())


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Count who reacts again and again.")
    ap.add_argument("files", nargs="+")
    ap.add_argument("--fit", help="words that describe the readers the person wants")
    ap.add_argument("--not", dest="unfit", help="words that rule somebody out")
    ap.add_argument("--top", type=int, default=15)
    a = ap.parse_args(argv)
    try:
        people = collect(a.files)
    except (OSError, UnicodeDecodeError, ValueError) as e:
        print("Not done: {}".format(e), file=sys.stderr)
        return 2
    if not people:
        print("The files hold no names.", file=sys.stderr)
        return 2
    fit, unfit = words(a.fit), words(a.unfit)
    for p in people:
        p["why"] = [] if has(p["about"], unfit) else has(p["about"], fit)
    known = sum(bool(p["about"]) for p in people)
    print("{} people on {} posts, {} wrote a comment, {} came back".format(
        len(people), len(a.files), sum(p["comments"] > 0 for p in people), sum(len(p["posts"]) > 1 for p in people)))
    if fit:
        good = sum(bool(p["why"]) for p in people)
        print("Match the wanted readers: {} of {} with a known headline".format(good, known))
    else:
        print("No description of the wanted readers was given (--fit), so nobody was judged.")
    for p in sorted(people, key=lambda p: (-bool(p["why"]), -len(p["posts"]), -p["comments"], p["name"].lower()))[:a.top]:
        print("  {:<28} {} posts, {} comments{}  {}".format(
            p["name"][:28], len(p["posts"]), p["comments"], "  fits: " + ", ".join(p["why"]) if p["why"] else "", p["about"][:60]).rstrip())
    return 0


if __name__ == "__main__":
    sys.exit(main())
