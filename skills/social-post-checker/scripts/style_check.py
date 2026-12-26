#!/usr/bin/env python3
"""Compare a draft with the way a person really writes. Offline, standard library only.

    python3 style_check.py learn social/voice/              measure their own texts
    python3 style_check.py check draft.txt                  compare a draft with them
    python3 style_check.py facts before.txt after.txt       did an edit change a fact?
    python3 style_check.py edits draft.txt published.txt    what did the person correct?

It does not say whether a text was written by a machine. Nobody can do that reliably.
It shows where a draft differs from this person, and where it uses stock patterns.
"""
import argparse
import difflib
import json
import re
import statistics
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORD = re.compile(r"[^\W\d_]+(?:['\u2019][^\W\d_]+)*")
ENDS = ".!?\u061f\u06d4\u3002\u0964"
LINK = re.compile(r"https?://\S+")
MARKS = {
    "sentence": "words per sentence", "variety": "difference between sentence lengths", "long": "% long sentences",
    "paragraph": "sentences per paragraph", "questions": "questions per 100 words", "shouts": "exclamation marks per 100 words",
    "emoji": "emoji per 100 words", "dashes": "long dashes per 100 words", "hashtags": "hashtags per text", "lists": "% list lines",
}
# How far outside their own range a draft may go before it is worth a remark.
ROOM = {"sentence": 3, "variety": .15, "long": 12, "paragraph": 1, "questions": 1, "shouts": .7, "emoji": .7, "dashes": .6, "hashtags": 1, "lists": 20}


def paragraphs(text):
    return [p.strip() for p in re.split(r"\n\s*\n", text.strip()) if p.strip()]


def is_list(line):
    return bool(re.match(r"\s*(?:[-*\u2022\u2013]|\d+[.)])\s+", line)) or starts_with_emoji(line)


def starts_with_emoji(line):
    line = line.strip()
    return bool(line) and unicodedata.category(line[0]) == "So"


def sentences(text):
    out = []
    for line in LINK.sub("link", text).splitlines():
        for s in re.split(r"(?<=[" + ENDS + r"])[\"'\u201d\u2019)]*\s+", line.strip()):
            if WORD.search(s):
                out.append(s.strip())
    return out


def emoji(text):
    return sum(1 for c in text if unicodedata.category(c) == "So" and ord(c) > 0x2000)


def measure(text):
    words = len(WORD.findall(LINK.sub("", text)))
    if not words:
        raise ValueError("there is no text")
    lengths = [len(WORD.findall(s)) for s in sentences(text)]
    lines = [x for x in text.splitlines() if x.strip()]
    per = 100 / max(words, 50)
    mean = statistics.mean(lengths)
    return {
        "sentence": statistics.median(lengths),
        "variety": round(statistics.pstdev(lengths) / mean, 2) if mean else 0,
        "long": round(100 * sum(n >= 25 for n in lengths) / len(lengths)),
        "paragraph": statistics.median(len(sentences(p)) or 1 for p in paragraphs(text)),
        "questions": round(per * len(re.findall(r"[?\u061f]", LINK.sub("", text))), 1),
        "shouts": round(per * text.count("!"), 1),
        "emoji": round(per * emoji(text), 1),
        "dashes": round(per * len(re.findall(r"\u2014|\s\u2013\s|\s--\s", text)), 1),
        "hashtags": len(re.findall(r"(?<!\w)#\w*[^\W\d_]", text)),
        "lists": round(100 * sum(map(is_list, lines)) / len(lines)),
    }, words


def read(path):
    return Path(path).read_bytes().decode("utf-8-sig").replace("\r\n", "\n").strip()


def samples(folder):
    files = [p for p in sorted(Path(folder).iterdir()) if p.suffix.lower() in (".txt", ".md") and p.name.lower() != "readme.md"]
    return [(p.name, read(p)) for p in files if p.stat().st_size]


def learn(folder):
    texts = [(n, t) for n, t in samples(folder) if WORD.search(t)]
    if not texts:
        raise ValueError("no .txt or .md texts in " + str(folder))
    found = [measure(t) for _, t in texts]
    return {
        "texts": len(texts), "words": sum(w for _, w in found),
        "range": {k: [min(m[k] for m, _ in found), max(m[k] for m, _ in found)] for k in MARKS},
    }


def patterns(text):
    """Find shapes that show up in ready-made texts. Returns (what, where) pairs."""
    hits = []
    flat = text.replace("\u2019", "'")
    low = flat.lower()
    for phrase, instead in json.loads((HERE / "plain-words.json").read_text(encoding="utf-8"))["phrases"].items():
        n = len(re.findall(r"(?<!\w)" + re.escape(phrase) + r"(?!\w)", low))
        if n:
            hits.append(('stock wording "{}"{}'.format(phrase, " x{}".format(n) if n > 1 else ""), instead))
    for m in re.finditer(r"\b(?:it's|this is|that's|it is|you're|we're)\s+not\s+(?:just|only|about)\b[^.!?\n]*|\b(?:isn't|aren't|wasn't) (?:just|only|about)\b[^.!?\n]*", flat, re.I):
        hits.append(("says what it is not first", m.group().strip()[:70]))
    for m in re.finditer(r"\b(?:here's (?:the (?:thing|truth|kicker|catch|twist|secret)|why|what)|the (?:best|worst|craziest) part\?|the result\?|but wait)\b[^.!?\n]*", flat, re.I):
        hits.append(("announces the point instead of making it", m.group().strip()[:70]))
    sents = sentences(flat)
    size = [len(WORD.findall(s)) for s in sents]
    for i in range(len(sents) - 1):
        if sents[i].endswith("?") and size[i] <= 3 and size[i + 1] <= 8:
            hits.append(("tiny question answered at once", sents[i] + " " + sents[i + 1]))
    run = 0
    for i, n in enumerate(size + [99]):
        run = run + 1 if n <= 4 else 0
        if run == 3:
            hits.append(("three clipped sentences in a row", " ".join(sents[i - 2:i + 1])))
    triads = re.findall(r"\b[\w'-]+(?: [\w'-]+)?, [\w'-]+(?: [\w'-]+)?,? and [\w'-]+", flat)
    if len(triads) >= 2:
        hits.append(("everything comes in threes", "; ".join(triads[:3])))
    if len(size) >= 6 and statistics.mean(size) > 5 and statistics.pstdev(size) / statistics.mean(size) < .28:
        hits.append(("all sentences have nearly the same length", "about {} words each".format(round(statistics.mean(size)))))
    paras = [p for p in paragraphs(flat) if not is_list(p)]
    if len(paras) >= 7 and sum(len(sentences(p)) <= 1 for p in paras) / len(paras) > .85:
        hits.append(("every sentence is its own paragraph", "{} paragraphs".format(len(paras))))
    starts = [WORD.findall(s)[0].lower() for s in sents]
    for i in range(len(starts) - 2):
        if starts[i] == starts[i + 1] == starts[i + 2] and (i == 0 or starts[i - 1] != starts[i]):
            hits.append(("three sentences in a row start alike", sents[i][:50]))
    if sum(starts_with_emoji(x) for x in flat.splitlines()) >= 3:
        hits.append(("emoji used as list marks", ""))
    last = [x for x in sents if not x.startswith("#")][-1:]
    if last and re.fullmatch(r"(?:so,? )?(?:thoughts|agree|what do you think|who's with me|am i wrong|agree or disagree)\s*\?", last[0], re.I):
        hits.append(("closing question that fits any post", last[0]))
    return hits


NEGATIVE = re.compile(r"\b(?:not|no|never|none|without|cannot)\b|n't\b", re.I)


def fact_list(text):
    text = text.replace("\u2019", "'").replace("\u201c", '"').replace("\u201d", '"')
    links = [x.rstrip(".,;:!?)") for x in LINK.findall(text)]
    bare = LINK.sub(" ", text)
    names = set()
    for s in sentences(bare):
        words = re.findall(r"[^\W_][\w'&-]*", s)
        names |= {re.sub(r"'s$", "", w) for w in words[1:] if w[0].isupper() and w != "I" and not w.startswith("I'")}
    numbers = [re.sub(r"(?<=\d),(?=\d{3})", "", n).rstrip(".,") for n in re.findall(r"\d[\d.,:/]*%?", bare)]
    return {
        "number": numbers, "link": links, "account": re.findall(r"(?<!\w)@[\w.]*\w", bare),
        "quote": re.findall(r'"([^"\n]{4,})"', bare), "name": sorted(names),
        "word for no": [m.lower() for m in NEGATIVE.findall(bare)],
    }


def compare_facts(old, new):
    """Return what disappeared and what appeared, by kind."""
    a, b = fact_list(old), fact_list(new)
    lost, added = [], []
    everywhere = new.lower().replace("\u2019", "'")
    before = old.lower().replace("\u2019", "'")
    for kind in a:
        for x in sorted(set(a[kind]) | set(b[kind])):
            d = b[kind].count(x) - a[kind].count(x)
            if kind == "name":
                # A name may only have moved to the start of a sentence.
                if d < 0 and x.lower() in everywhere or d > 0 and x.lower() in before:
                    continue
            if d < 0:
                lost.append((kind, x))
            elif d > 0:
                added.append((kind, x))
    return lost, added


def edits(draft, final):
    a, b = sentences(draft), sentences(final)
    out = {"cut": [], "added": [], "changed": [], "kept": 0}
    for op, i, j, k, m in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == "equal":
            out["kept"] += j - i
            continue
        old, new = a[i:j], b[k:m]
        for s in list(old):
            near = max(new, key=lambda n: difflib.SequenceMatcher(None, s, n).ratio(), default=None)
            if near and difflib.SequenceMatcher(None, s, near).ratio() > .5:
                out["changed"].append((s, near))
                old.remove(s)
                new.remove(near)
        out["cut"] += old
        out["added"] += new
    return out


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Compare a draft with the way a person really writes.")
    sub = ap.add_subparsers(dest="do", required=True)
    p = sub.add_parser("learn", help="measure a folder of the person's own texts")
    p.add_argument("folder")
    p = sub.add_parser("check", help="compare a draft")
    p.add_argument("file")
    p.add_argument("--voice", default="social/voice", help="folder with their own texts")
    p = sub.add_parser("facts", help="find facts an edit lost or added")
    p.add_argument("before")
    p.add_argument("after")
    p = sub.add_parser("edits", help="show what the person corrected")
    p.add_argument("draft")
    p.add_argument("final")
    a = ap.parse_args(argv)
    try:
        if a.do == "learn":
            got = learn(a.folder)
            print("Measured {} texts, {} words".format(got["texts"], got["words"]))
            for k, (lo, hi) in got["range"].items():
                print("  {:<38} {}".format(MARKS[k], lo if lo == hi else "{} to {}".format(lo, hi)))
            if got["texts"] < 3 or got["words"] < 200:
                print("That is little. Add texts until there are at least 3, with 200 words together.")
            return 0
        if a.do == "check":
            text = read(a.file)
            mine, words = measure(text)
            notes = 0
            if Path(a.voice).is_dir() and samples(a.voice):
                got = learn(a.voice)
                print("Compared with {} of their own texts".format(got["texts"]))
                for k, (lo, hi) in got["range"].items():
                    if words >= 30 and not lo - ROOM[k] <= mine[k] <= hi + ROOM[k]:
                        notes += 1
                        print("  differs: {}: draft {}, theirs {}".format(MARKS[k], mine[k], lo if lo == hi else "{} to {}".format(lo, hi)))
            else:
                print("No texts of their own in {}. Only general patterns were checked.".format(a.voice))
            hits = patterns(text)
            for what, where in hits:
                print("  pattern: {}{}".format(what, " -> " + where if where else ""))
            print("{} differences, {} patterns. Each one is a question, not a mistake.".format(notes, len(hits)))
            return 0
        if a.do == "facts":
            lost, added = compare_facts(read(a.before), read(a.after))
            for kind, x in lost:
                print("  gone:  {} {}".format(kind, x))
            for kind, x in added:
                print("  new:   {} {}".format(kind, x))
            print("Facts look the same. Still read both once." if not lost + added else "Check every line above against the source.")
            return 1 if lost + added else 0
        got = edits(read(a.draft), read(a.final))
        print("Kept {} sentences, changed {}, cut {}, added {}".format(got["kept"], len(got["changed"]), len(got["cut"]), len(got["added"])))
        for old, new in got["changed"]:
            print("  was:   {}\n  now:   {}".format(old, new))
        for kind in ("cut", "added"):
            for s in got[kind]:
                print("  {:<6} {}".format(kind + ":", s))
        before, after = measure(read(a.draft))[0], measure(read(a.final))[0]
        for k in MARKS:
            if abs(before[k] - after[k]) > ROOM[k] / 2:
                print("  {}: {} -> {}".format(MARKS[k], before[k], after[k]))
        return 0
    except (OSError, UnicodeDecodeError, ValueError) as e:
        print("Not done: {}".format(e), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
