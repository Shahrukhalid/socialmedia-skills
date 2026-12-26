#!/usr/bin/env python3
"""Compare an account's posts with its own median. Reads a CSV, sends nothing.

    python3 review_results.py export.csv
    python3 review_results.py export.csv --metric clicks --by weekday
"""
import argparse
import csv
import io
import re
import statistics
import sys
from datetime import datetime
from pathlib import Path

METRICS = ["views", "impressions", "reach", "plays", "engagements", "interactions", "likes", "clicks"]
LABELS = ["text", "caption", "title", "post", "description", "message", "permalink", "url", "link"]
DATES = ["date", "published", "publish time", "created", "posted", "time"]
ENOUGH = 5


def number(value):
    """Read 1,234 / 1.234 / 12.5 / 3.4K / 5% as a number, or None."""
    s = (value or "").strip().replace("\u00a0", "").replace(" ", "")
    m = re.fullmatch(r"([+-]?[\d.,]+)([kKmM%]?)", s)
    if not m or not re.search(r"\d", m.group(1)):
        return None
    n, unit = m.groups()
    if re.fullmatch(r"[+-]?\d{1,3}(,\d{3})+(\.\d+)?", n):
        n = n.replace(",", "")
    elif re.fullmatch(r"[+-]?\d{1,3}(\.\d{3})+(,\d+)?", n) and not unit:
        n = n.replace(".", "").replace(",", ".")
    else:
        n = n.replace(",", ".")
    try:
        return float(n) * {"k": 1e3, "m": 1e6}.get(unit.lower(), 1)
    except ValueError:
        return None


def find(headers, wanted):
    low = {h.strip().lower(): h for h in headers if h}
    for w in wanted:
        if w in low:
            return low[w]
    for w in wanted:
        for k, h in low.items():
            if re.search(r"\b" + re.escape(w) + r"\b", k):
                return h
    return None


def weekday(value):
    v = (value or "").strip()
    for size, form in ((10, "%Y-%m-%d"), (10, "%Y/%m/%d")):
        try:
            return datetime.strptime(v[:size], form).strftime("%A")
        except ValueError:
            pass
    return None


def show(n):
    return "{:,.0f}".format(n) if abs(n) >= 100 or n == int(n) else "{:,.1f}".format(n)


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Compare posts with the account's own median.")
    ap.add_argument("file")
    ap.add_argument("--metric", help="column to compare")
    ap.add_argument("--by", help="column to group by, or: weekday")
    a = ap.parse_args(argv)
    try:
        text = Path(a.file).read_bytes().decode("utf-8-sig")
    except (OSError, UnicodeDecodeError) as e:
        print("Cannot read the file: {}".format(e), file=sys.stderr)
        return 2
    try:
        dialect = csv.Sniffer().sniff(text[:5000], delimiters=",;\t")
    except csv.Error:
        dialect = csv.excel
    rows = list(csv.DictReader(io.StringIO(text), dialect=dialect))
    headers = list(rows[0]) if rows else []
    if not rows:
        print("The file has no rows.", file=sys.stderr)
        return 2
    metric = find(headers, [a.metric.lower()]) if a.metric else find(headers, METRICS)
    if not metric:
        print("No column to compare. Name one with --metric. Columns: " + ", ".join(h for h in headers if h), file=sys.stderr)
        return 2
    label, date = find(headers, LABELS), find(headers, DATES)
    data = [(r, number(r.get(metric))) for r in rows]
    good = [(r, n) for r, n in data if n is not None]
    if not good:
        print("Column {} holds no numbers.".format(metric), file=sys.stderr)
        return 2
    mid = statistics.median(n for _, n in good)
    print("Posts: {}   Compared by: {}   Median: {}".format(len(good), metric, show(mid)))
    if len(good) < len(rows):
        print("Left out: {} rows without a number".format(len(rows) - len(good)))
    if len(good) < ENOUGH * 2:
        print("Too few posts for firm conclusions. Treat everything below as a hint.")

    def line(r, n):
        what = re.sub(r"\s+", " ", (r.get(label) or "").strip())[:60] if label else ""
        times = "{:.1f}x the median".format(n / mid) if mid else "median is 0"
        return "  {:>9}  {:<18} {} {}".format(show(n), times, (r.get(date) or "")[:10] if date else "", what).rstrip()

    ranked = sorted(good, key=lambda x: -x[1])
    k = min(3, len(ranked) // 2)
    if k:
        print("\nBest")
        for r, n in ranked[:k]:
            print(line(r, n))
        print("\nWeakest")
        for r, n in ranked[-k:]:
            print(line(r, n))
    if a.by:
        day = a.by.lower() == "weekday"
        col = date if day else find(headers, [a.by.lower()])
        if not col:
            print("No column for --by {}. Columns: {}".format(a.by, ", ".join(h for h in headers if h)), file=sys.stderr)
            return 2
        groups = {}
        for r, n in good:
            groups.setdefault((weekday(r.get(col)) if day else (r.get(col) or "").strip()) or "unknown", []).append(n)
        print("\nMedian by " + a.by)
        for name, ns in sorted(groups.items(), key=lambda x: -statistics.median(x[1])):
            print("  {:>9}  {:<18} {} posts{}".format(show(statistics.median(ns)), name[:18], len(ns), "" if len(ns) >= ENOUGH else "  (too few to tell)"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
