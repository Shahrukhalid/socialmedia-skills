"""Read a CSV file the way people really have it: from Excel, from Windows, with a title line on top."""
import csv
import io
import re
from datetime import datetime
from pathlib import Path


def text_of(path):
    raw = Path(path).read_bytes()
    if raw[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return raw.decode("utf-16")
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return raw.decode("cp1252", "replace")


def is_known(cell, known):
    cell = cell.strip().lower()
    return cell in known or any(re.search(r"\b" + re.escape(k) + r"\b", cell) for k in known) and len(cell) < 40


def read_table(path, known):
    """Return (headers, rows). known: column names that show which line is the header."""
    text = text_of(path)
    best = None
    for mark in ",;\t":
        try:
            lines = [r for r in csv.reader(io.StringIO(text, newline=""), delimiter=mark) if any(c.strip() for c in r)]
        except csv.Error as e:
            raise ValueError("this is not a table: {}".format(e)) from None
        for i, line in enumerate(lines[:10]):
            hits = sum(is_known(c, known) for c in line)
            score = (hits > 0, len(line) if hits else 0, hits, -i)
            if best is None or score > best[0]:
                best = (score, i, lines)
    if best is None:
        return [], []
    score, i, lines = best
    if not score[0]:
        i = 0
    head = [c.strip() for c in lines[i]]
    rows = [dict(zip(head, line + [""] * (len(head) - len(line)))) for line in lines[i + 1:]]
    return head, rows


def numbers(values):
    """Read a whole column of numbers. 1.234 is a thousand in one file and one and a bit in another,
    so the other cells of the column decide."""
    cells = []
    for v in values:
        s = re.sub(r"[\s\u00a0\u202f']", "", str(v or ""))
        m = re.fullmatch(r"([+-]?)[$\u20ac\u00a3\u20b9]?([\d.,]*\d)([kKmM%]?)", s)
        cells.append(m.groups() if m else None)
    plain = [c[1] for c in cells if c]
    # A mark followed by anything but three digits, or used once after a zero, is a decimal mark.
    point = any(re.search(r"\.(?!\d{3}(?:\D|$))", n) or re.match(r"0*\.|0+\.", n) or re.search(r",\d{3}\.", n) for n in plain)
    comma = any(re.search(r",(?!\d{3}(?:\D|$))", n) or re.match(r"0*,|0+,", n) or re.search(r"\.\d{3},", n) for n in plain)
    out = []
    for c in cells:
        if not c:
            out.append(None)
            continue
        sign, n, unit = c
        if comma and not point:
            n = n.replace(".", "").replace(",", ".")
        elif point or unit in "kKmM%" and unit and "." in n:
            n = n.replace(",", "")
        else:
            n = n.replace(",", "").replace(".", "")
        try:
            out.append(float(sign + n) * {"k": 1e3, "m": 1e6}.get(unit.lower(), 1))
        except ValueError:
            out.append(None)
    return out


def dates(values):
    """Read a whole column of dates. Returns (dates, sure): sure is False when 03/04 could be two days."""
    values = [str(v or "").strip() for v in values]
    pairs = [tuple(map(int, m.groups())) for m in (re.match(r"(\d{1,2})[/.](\d{1,2})[/.]\d{2,4}\b", v) for v in values) if m]
    day_first = any(a > 12 for a, _ in pairs)
    month_first = any(b > 12 for _, b in pairs)
    dotted = any(re.match(r"\d{1,2}\.\d{1,2}\.", v) for v in values)
    sure = not pairs or day_first != month_first or dotted and not month_first
    out = []
    for v in values:
        got = None
        m = re.match(r"(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})", v)
        n = re.match(r"(\d{1,2})[/.](\d{1,2})[/.](\d{4}|\d{2})\b", v)
        try:
            if m:
                got = datetime(*map(int, m.groups()))
            elif n and sure:
                a, b, year = map(int, n.groups())
                got = datetime(year + 2000 if year < 100 else year, *((b, a) if day_first or dotted else (a, b)))
            else:
                w = re.match(r"(?:[A-Za-z]{3,9},? )?(?:([A-Za-z]{3})[a-z]*\.? (\d{1,2}),? (\d{4})|(\d{1,2})\.? ([A-Za-z]{3})[a-z]*\.?,? (\d{4}))", v)
                if w:
                    g = w.groups()
                    month, day, year = (g[0], g[1], g[2]) if g[0] else (g[4], g[3], g[5])
                    names = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]
                    got = datetime(int(year), names.index(month.lower()) + 1, int(day))
        except ValueError:
            got = None
        out.append(got)
    return out, sure
