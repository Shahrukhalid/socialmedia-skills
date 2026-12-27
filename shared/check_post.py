#!/usr/bin/env python3
"""Check a social post against platform limits, the way each platform counts.

    python3 check_post.py linkedin draft.txt
    python3 check_post.py x threads bluesky draft.txt
    python3 check_post.py youtube draft.txt --title "My title" --tags "one,two words"
    python3 check_post.py x draft.txt --split
    python3 check_post.py mastodon draft.txt --limit 1000

Use - instead of a file name to read the text from standard input.
Exit code: 0 fits, 1 a limit is broken, 2 wrong use. Only the Python standard
library is used and nothing is sent anywhere.
"""
import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

DATA = Path(__file__).resolve().parent / "platforms.json"

# Vowel signs and joiners that belong to a letter in Hindi, Urdu, Arabic, Thai and others.
SIGNS = ("\u0300-\u036f\u0591-\u05bd\u05bf\u05c1\u05c2\u05c4\u05c5\u05c7\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06dc\u06df-\u06e4\u06e7\u06e8\u06ea-\u06ed"
         "\u0900-\u0903\u093a-\u094f\u0951-\u0957\u0962\u0963\u0981-\u0983\u09bc-\u09cd\u09d7\u0a01-\u0a03\u0a3c-\u0a51\u0a70\u0a71\u0a81-\u0a83\u0abc-\u0acd"
         "\u0b01-\u0b03\u0b3c-\u0b57\u0b82\u0bbe-\u0bcd\u0bd7\u0c00-\u0c04\u0c3e-\u0c56\u0c81-\u0c83\u0cbc-\u0cd6\u0d00-\u0d03\u0d3e-\u0d4d\u0d57\u0dca-\u0ddf"
         "\u0e31\u0e34-\u0e3a\u0e47-\u0e4e\u102b-\u103e\u17b4-\u17d3")

URL = re.compile(r"https?://[^\s<>\"'\u201c\u201d]+", re.I)
MENTION = re.compile(r"(?<![\w@/.])@([\w.]*\w)")
FULL_HANDLE = re.compile(r"(?<![\w@/.])@(\w[\w.-]*)@([\w-]+(?:\.[\w-]+)+)")
HASHTAG = re.compile(r"(?<![\w&/#])#([\w{0}]*[^\W\d_][\w{0}]*)".format(SIGNS))
# X turns these into links without https:// as well. Only common endings are known here.
BARE = re.compile(r"(?<![\w@./-])(?:[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.)+(?:com|org|net|info|biz|edu|gov|co|io|ai|app|dev|shop|store|online|site|blog|tech|me|tv"
                  r"|news|agency|studio|xyz|uk|pk|in|ae|sa|de|fr|es|it|nl|ca|au|us|eu)(?![\w-]|\.\w)(?:/[^\s<>\"']*)?", re.I)
# Things that are easy to leave in a draft by accident.
PLACEHOLDER = re.compile(
    r"\[(?:[A-Z][A-Z _-]{2,}|(?i:your [^\]]+|insert [^\]]+|link|name|number))\]"
    r"|\{\{[^}]+\}\}|\bTODO\b|\bTBD\b|\bXXX+\b|(?i:lorem ipsum)")
HIDDEN = {
    "\u200b": "zero-width space", "\u2060": "word joiner", "\ufeff": "byte order mark",
    "\u00ad": "soft hyphen", "\u202e": "text direction override", "\u202d": "text direction override",
}

ZWJ, KEYCAP = 0x200D, 0x20E3


def trim_url(url):
    """Drop punctuation that ends the sentence rather than the link."""
    while url and (url[-1] in ".,;:!?\u060c\u061b\u061f\u06d4\u0964\u3001\u3002\uff01\uff1f\u2026\u00bb*" or (url[-1] == ")" and url.count(")") > url.count("("))):
        url = url[:-1]
    return url


def urls(text):
    return [trim_url(m.group()) for m in URL.finditer(text)]


def without_urls(text):
    """Return the text with every link removed, and how many there were."""
    out, last, found = [], 0, 0
    for m in URL.finditer(text):
        link = trim_url(m.group())
        out.append(text[last:m.start()])
        last = m.start() + len(link)
        found += 1
    out.append(text[last:])
    return "".join(out), found


def bare_links(text):
    """Links written without https://, such as example.com."""
    return [trim_url(m.group()) for m in BARE.finditer(without_urls(text)[0])]


def is_emoji(ch):
    c = ord(ch)
    return (0x1F000 <= c <= 0x1FAFF or 0x2600 <= c <= 0x27BF or 0x2B00 <= c <= 0x2BFF
            or 0x2300 <= c <= 0x23FF or c in (0x203C, 0x2049, 0x2122, 0x2139, 0x3030, 0x303D, 0x3297, 0x3299))


def clusters(text):
    """Split text into what a reader sees as single characters.

    Covers combining marks, emoji with skin tones, joined emoji, flags, keycaps
    and joined Hangul. Vowel signs of Indic scripts stay with their letter.
    """
    out = []
    flags = 0
    for ch in text:
        c = ord(ch)
        prev = out[-1] if out else ""
        flag = 0x1F1E6 <= c <= 0x1F1FF
        join = False
        if prev and prev[-1] not in "\r\n":
            cat = unicodedata.category(ch)
            last = ord(prev[-1])
            if cat in ("Mn", "Me", "Mc") or c == ZWJ or 0x1F3FB <= c <= 0x1F3FF or 0xE0020 <= c <= 0xE007F:
                join = True
            elif last == ZWJ and is_emoji(ch):
                join = True
            elif flag and flags % 2 == 1:
                join = True
            elif 0x1160 <= c <= 0x11FF and 0x1100 <= last <= 0x11FF:
                join = True
        elif prev == "\r" and ch == "\n":
            join = True
        flags = flags + 1 if flag else 0
        if join:
            out[-1] += ch
        else:
            out.append(ch)
    return out


def is_emoji_cluster(cl):
    if any(0x1F1E6 <= ord(c) <= 0x1F1FF for c in cl) or chr(KEYCAP) in cl or "\ufe0f" in cl:
        return True
    return any(0x1F000 <= ord(c) <= 0x1FAFF for c in cl) or (
        len(cl) == 1 and unicodedata.category(cl) == "So" and is_emoji(cl))


def x_length(text):
    text = unicodedata.normalize("NFC", text)
    rest, links = without_urls(text)
    for link in bare_links(text):
        rest = rest.replace(link, "", 1)
        links += 1
    total = links * 23
    for cl in clusters(rest):
        if is_emoji_cluster(cl):
            total += 2
            continue
        for ch in cl:
            c = ord(ch)
            light = c <= 0x10FF or 0x2000 <= c <= 0x200D or 0x2010 <= c <= 0x201F or 0x2032 <= c <= 0x2037
            total += 1 if light else 2
    return total


def count(text, how):
    if how == "utf16":
        return len(text.encode("utf-16-le", "surrogatepass")) // 2
    if how == "utf16_newline2":
        return count(text, "utf16") + text.count("\n")
    if how == "utf8_bytes":
        return len(text.encode("utf-8", "surrogatepass"))
    if how == "codepoints":
        return len(text)
    if how == "codepoints_emoji_bytes":
        return sum(len(cl.encode("utf-8")) if is_emoji_cluster(cl) else len(cl) for cl in clusters(text))
    if how == "graphemes":
        return len(clusters(text))
    if how == "x_weighted":
        return x_length(text)
    if how == "mastodon":
        rest, links = without_urls(text)
        rest = FULL_HANDLE.sub(lambda m: "@" + m.group(1), rest)
        return len(clusters(rest)) + links * 23
    raise ValueError("unknown way of counting: " + how)


def youtube_tags_length(tags):
    # Commas between tags count, and a tag with a space counts two quote marks.
    return sum(len(t) + (2 if " " in t else 0) for t in tags) + max(0, len(tags) - 1)


# After these a full stop does not end the sentence.
TITLE = re.compile(r"(?:^\d{1,3}|(?<!\w)(?:Dr|Mr|Mrs|Ms|Prof|Rs|vs|e\.g|i\.e))\.$", re.I)
CLOCK = re.compile(r"(?<!\w)[ap]\.m\.$", re.I)


def goes_on(before, after):
    return bool(TITLE.search(before) or CLOCK.search(before) and after[:1].islower())


def split_sentences(line):
    """Cut one line into sentences. "1. Do this" and "Dr. Khan" stay whole."""
    out = []
    for part in re.split(r"(?<=[.!?\u061f\u06d4\u3002\u0964])\s+", line.strip()):
        if out and goes_on(out[-1], part):
            out[-1] += " " + part
        elif part:
            out.append(part)
    return out


def split_thread(text, how, limit, extra_ok=lambda part: True):
    """Split a long text into numbered parts at paragraph, sentence or word ends."""
    pieces = []
    for para in re.split(r"\n\s*\n", text.strip()):
        for j, line in enumerate(para.strip().splitlines()):
            for i, sentence in enumerate(split_sentences(line)):
                pieces.append((" " if i else "\n" if j else "\n\n", sentence))

    def fits(part, room):
        return count(part, how) <= room and extra_ok(part)

    def build(room):
        parts, cur = [], ""
        for gap, sentence in pieces:
            trial = cur + gap + sentence if cur else sentence
            if fits(trial, room):
                cur = trial
                continue
            if cur:
                parts.append(cur)
                cur = ""
            if fits(sentence, room):
                cur = sentence
                continue
            for word in sentence.split():
                trial = cur + " " + word if cur else word
                if fits(trial, room):
                    cur = trial
                else:
                    if not cur:
                        raise ValueError("one word is longer than a whole post: " + word[:40])
                    parts.append(cur)
                    cur = word
                    if not fits(cur, room):
                        raise ValueError("one word is longer than a whole post: " + word[:40])
        if cur:
            parts.append(cur)
        return parts

    parts = build(limit)
    if len(parts) == 1:
        return parts
    room = limit
    while True:
        label = " {0}/{0}".format(len(parts))
        room = limit - len(label)
        again = build(room)
        if len(str(len(again))) == len(str(len(parts))):
            return ["{} {}/{}".format(p, i, len(again)) for i, p in enumerate(again, 1)]
        parts = again


def check(key, rule, text, title=None, tags=None, alt=None, limit=None):
    """Return a dictionary with the numbers, the broken limits and the warnings."""
    errors, warnings = [], []
    most = limit or rule["text_max"]
    used = count(text, rule["count"])
    if not text.strip():
        errors.append("The text is empty.")
    if used > most:
        errors.append("Text is {} over: {} of {}.".format(used - most, used, most))
    if rule.get("bytes_max"):
        size = len(text.encode("utf-8", "surrogatepass"))
        if size > rule["bytes_max"]:
            errors.append("Text is {} bytes, the limit is {}.".format(size, rule["bytes_max"]))
    if rule.get("title_required") and not title:
        errors.append("A title is needed: pass --title.")
    if title is not None:
        if rule.get("title_max"):
            n = count(title, rule.get("title_count", rule["count"]))
            if n > rule["title_max"]:
                errors.append("Title is {} over: {} of {}.".format(n - rule["title_max"], n, rule["title_max"]))
        else:
            warnings.append("This platform has no separate title in our data. The title was not checked.")
    for ch in rule.get("forbidden", ""):
        if ch in text or ch in (title or ""):
            errors.append("The character {} is not allowed.".format(ch))
    if tags and rule.get("tags_total_max"):
        n = youtube_tags_length(tags)
        if n > rule["tags_total_max"]:
            errors.append("Tags use {} of {}.".format(n, rule["tags_total_max"]))
    if alt and rule.get("alt_max") and count(alt, rule["count"]) > rule["alt_max"]:
        errors.append("Alt text is longer than {}.".format(rule["alt_max"]))

    bare, links = without_urls(text)
    hashtags, mentions = HASHTAG.findall(bare), MENTION.findall(bare)
    if rule.get("hashtags_max") is not None and len(hashtags) > rule["hashtags_max"]:
        message = "{} hashtags, the limit is {}.".format(len(hashtags), rule["hashtags_max"])
        if key == "threads":
            warnings.append("Only the first hashtag becomes a topic here. Found {}.".format(len(hashtags)))
        else:
            errors.append(message)
    if rule.get("mentions_max") is not None and len(mentions) > rule["mentions_max"]:
        errors.append("{} mentions, the limit is {}.".format(len(mentions), rule["mentions_max"]))
    if rule.get("links_max") is not None and len(set(urls(text))) > rule["links_max"]:
        errors.append("{} different links, the limit is {}.".format(len(set(urls(text))), rule["links_max"]))
    if links and rule.get("links") == "not_clickable":
        warnings.append("Links in the text cannot be tapped here. Say where the link is instead.")
    if rule.get("media") and not alt and rule.get("alt_max"):
        warnings.append("No alt text given. Write one for each picture.")
    if rule.get("media"):
        warnings.append("This post needs {}.".format("a video" if rule["media"] == "video" else "a picture or video"))
    for part in (text, title or ""):
        for m in PLACEHOLDER.finditer(part):
            errors.append("Unfinished placeholder: {}".format(m.group()))
        for ch, name in HIDDEN.items():
            if ch in part:
                warnings.append("Hidden character in the text: {}.".format(name))
    if key == "x" and bare_links(text):
        warnings.append("X makes a link of {}, so it counts as 23.".format(bare_links(text)[0]))
    soft = rule.get("bytes_note")
    if soft and len(text.encode("utf-8", "surrogatepass")) > soft:
        warnings.append("More than {} bytes. If the upload is refused, shorten it: some tools count bytes.".format(soft))
    if rule.get("note"):
        warnings.append(rule["note"])
    return {
        "platform": key, "name": rule["name"], "fits": not errors, "used": used, "limit": most,
        "left": most - used, "hashtags": len(hashtags), "mentions": len(mentions), "links": links,
        "errors": errors, "warnings": warnings, "basis": rule["basis"], "source": rule["source"],
    }


def decode(raw):
    """Read UTF-8, and the UTF-16 that some Windows programs save."""
    return raw.decode("utf-16" if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig")


def main(argv=None):
    data = json.loads(DATA.read_text(encoding="utf-8"))
    known = data["platforms"]
    ap = argparse.ArgumentParser(description="Check a social post against platform limits.",
                                 epilog="Platforms: " + ", ".join(known))
    ap.add_argument("items", nargs="*", metavar="platform ... file", help="one or more platforms, then the text file or -")
    ap.add_argument("--title")
    ap.add_argument("--tags", help="comma-separated tags (YouTube)")
    ap.add_argument("--alt", help="alt text of the picture")
    ap.add_argument("--limit", type=int, help="your own limit: a Mastodon server, or X Premium")
    ap.add_argument("--split", action="store_true", help="split into a numbered thread")
    ap.add_argument("--json", action="store_true", help="print the result as JSON")
    ap.add_argument("--list", action="store_true", help="list platforms, limits and sources")
    args = ap.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")

    if args.list:
        for key, r in known.items():
            print("{:<16} {:>5}  {:<9} {}".format(key, r["text_max"], r["basis"], r["source"]))
        print("Checked: " + data["checked"])
        return 0
    if len(args.items) < 2:
        ap.print_usage(sys.stderr)
        print("Give at least one platform and a file.", file=sys.stderr)
        return 2
    *names, path = args.items
    wrong = [n for n in names if n not in known]
    if wrong:
        print("Unknown platform: {}. Known: {}".format(", ".join(wrong), ", ".join(known)), file=sys.stderr)
        return 2
    if args.limit is not None and (args.limit < 1 or names not in (["mastodon"], ["x"])):
        print("--limit is only for mastodon or x, one at a time, and must be 1 or more.", file=sys.stderr)
        return 2
    try:
        raw = sys.stdin.buffer.read() if path == "-" else Path(path).read_bytes()
        text = decode(raw).replace("\r\n", "\n").strip("\n")
    except (OSError, UnicodeDecodeError) as e:
        print("Cannot read the text: {}".format(e), file=sys.stderr)
        return 2

    tags = [t.strip() for t in (args.tags or "").split(",") if t.strip()]
    results = []
    for name in names:
        rule = known[name]
        if args.split:
            if not rule.get("thread"):
                print("{} has no threads. Shorten the text instead.".format(rule["name"]), file=sys.stderr)
                return 2
            size = rule.get("bytes_max")
            try:
                parts = split_thread(text, rule["count"], args.limit or rule["text_max"],
                                     lambda p, size=size: not size or len(p.encode("utf-8")) <= size - 16)
            except ValueError as e:
                print(str(e), file=sys.stderr)
                return 1
            results.append({"platform": name, "parts": parts})
            continue
        results.append(check(name, rule, text, args.title, tags, args.alt, args.limit))

    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    elif args.split:
        for r in results:
            print("== {} ({} posts)".format(known[r["platform"]]["name"], len(r["parts"])))
            print("\n---\n".join(r["parts"]))
    else:
        for r in results:
            print("{}  {}: {} of {} used, {} left".format("OK  " if r["fits"] else "FIX ", r["name"], r["used"], r["limit"], r["left"]))
            for e in r["errors"]:
                print("      fix:  " + e)
            for w in r["warnings"]:
                print("      note: " + w)
    return 0 if all(r.get("fits", True) for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
