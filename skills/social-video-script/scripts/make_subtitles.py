#!/usr/bin/env python3
"""Make a subtitle file (.srt) from the spoken text, without any service.

    python3 make_subtitles.py spoken.txt --seconds 32 -o reel.srt
    python3 make_subtitles.py spoken.txt --speed 2.5 -o reel.srt

--seconds is the length of the finished voice recording. The times are spread by
the length of the words and the pauses at punctuation, so they are close, not exact:
play the video once and correct the lines that are off.
"""
import argparse
import re
import sys
from pathlib import Path


def lines(text, most):
    """Cut the text into short lines, and never across the end of a sentence."""
    out = []
    # "Dr. Khan" and "1. Do this" are not the end of a sentence.
    for sentence in re.split(r"(?<=[.!?\u061f\u06d4\u3002\u0964])(?<!\bDr\.)(?<!\bMr\.)(?<!\bMs\.)(?<!\bMrs\.)(?<!\bRs\.)(?<!^\d\.)(?<!\n\d\.)\s+|\n+", text.strip()):
        cur = ""
        for word in sentence.split():
            if cur and len(cur) + 1 + len(word) > most:
                out.append(cur)
                cur = word
            else:
                cur = cur + " " + word if cur else word
        if cur:
            out.append(cur)
    return out


def weight(line):
    pause = 6 if re.search(r"[.!?\u061f\u06d4\u3002\u0964]$", line) else 3 if re.search(r"[,;:\u060c]$", line) else 0
    return len(line) + pause


def stamp(seconds):
    ms = round(seconds * 1000)
    return "{:02d}:{:02d}:{:02d},{:03d}".format(ms // 3600000, ms // 60000 % 60, ms // 1000 % 60, ms % 1000)


def srt(text, seconds=None, speed=2.5, most=32):
    parts = lines(text, most)
    if not parts:
        raise ValueError("There is no text.")
    total = seconds or len(text.split()) / speed
    whole = sum(map(weight, parts))
    out, done = [], 0
    for i, part in enumerate(parts, 1):
        start = total * done / whole
        done += weight(part)
        out.append("{}\n{} --> {}\n{}\n".format(i, stamp(start), stamp(total * done / whole), part))
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Make an .srt subtitle file from spoken text.")
    ap.add_argument("file")
    ap.add_argument("--seconds", type=float, help="length of the recording")
    ap.add_argument("--speed", type=float, default=2.5, help="words per second when --seconds is not known")
    ap.add_argument("--width", type=int, default=32, help="longest line in characters")
    ap.add_argument("-o", "--out", required=True)
    a = ap.parse_args(argv)
    if (a.seconds is not None and a.seconds <= 0) or a.speed <= 0 or a.width < 8:
        print("Seconds and speed must be above 0, and width at least 8.", file=sys.stderr)
        return 2
    try:
        raw = Path(a.file).read_bytes()
        text = raw.decode("utf-16" if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig")
        made = srt(text, a.seconds, a.speed, a.width)
        Path(a.out).write_bytes(made.encode("utf-8"))
    except (OSError, UnicodeDecodeError, ValueError) as e:
        print("Not made: {}".format(e), file=sys.stderr)
        return 2
    print("Saved {} with {} lines".format(a.out, made.count("-->")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
