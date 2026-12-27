#!/usr/bin/env python3
"""Copy the shared files into every skill, so each skill works when installed alone.

    python3 tools/build.py          copy
    python3 tools/build.py --check  only say whether something is out of date, and check every skill
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RULES = ["house-rules.md"]
NOTES = ["platform-notes.md"]
HUMAN = ["human-writing.md"]
OPENINGS = ["openings.md"]
CHECK = ["check_post.py", "platforms.json"]
STYLE = ["style_check.py", "plain-words.json"]
READ = ["read_public.py"]
TABLE = ["read_table.py"]
RESULTS = ["review_results.py"] + TABLE
SUBTITLES = ["make_subtitles.py"]
NEEDS = {
    "social-audience-review": RULES + READ + TABLE,
    "social-brand-setup": RULES + STYLE,
    "social-campaign-planner": RULES,
    "social-carousel-writer": RULES + NOTES + OPENINGS + CHECK,
    "social-competitor-review": RULES + READ + RESULTS,
    "social-content-calendar": RULES,
    "social-conversation-tracker": RULES + READ + TABLE,
    "social-crisis-helper": RULES,
    "social-hook-lab": RULES + OPENINGS + READ,
    "social-human-editor": RULES + HUMAN + STYLE,
    "social-idea-finder": RULES,
    "social-language-adapter": RULES + CHECK + STYLE,
    "social-local-business": RULES + NOTES + CHECK,
    "social-post-adapter": RULES + NOTES + HUMAN + OPENINGS + CHECK + STYLE,
    "social-post-checker": RULES + CHECK + STYLE,
    "social-post-publisher": RULES + CHECK,
    "social-post-writer": RULES + NOTES + HUMAN + OPENINGS + CHECK + STYLE,
    "social-profile-review": RULES,
    "social-reply-writer": RULES + READ,
    "social-results-review": RULES + RESULTS,
    "social-second-opinion": RULES,
    "social-story-bank": RULES,
    "social-style-learner": RULES + STYLE,
    "social-team-program": RULES,
    "social-video-maker": RULES + SUBTITLES,
    "social-video-script": RULES + NOTES + OPENINGS + CHECK + SUBTITLES,
}


def problems():
    """Check the names, sizes and file references of every skill."""
    bad = []
    folders = sorted(p.name for p in (ROOT / "skills").iterdir() if p.is_dir())
    if folders != sorted(NEEDS):
        bad.append("tools/build.py and skills/ list different skills")
    total = 0
    for name in folders:
        home = ROOT / "skills" / name
        text = (home / "SKILL.md").read_text(encoding="utf-8")
        m = re.match(r"---\n(.*?)\n---\n", text, re.S)
        head = dict(re.findall(r"^(\w+): (.+)$", m.group(1), re.M)) if m else {}
        about = head.get("description", "")
        total += len(about)
        if head.get("name") != name or not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name) or len(name) > 64:
            bad.append(name + ": the name must match the folder")
        if not 1 <= len(about) <= 1024 or ": " in about:
            bad.append(name + ": the description is empty, too long, or holds a colon")
        if text.count("\n") > 500:
            bad.append(name + ": SKILL.md is longer than 500 lines")
        if "../" in text:
            bad.append(name + ": points outside its own folder")
        for ref in set(re.findall(r"\b((?:references|scripts)/[\w.-]+\.\w+)", text)):
            if not (home / ref).is_file():
                bad.append("{}: {} is missing".format(name, ref))
    if total > 6000:
        bad.append("descriptions use {} characters together, keep them under 6000".format(total))
    return bad


def main():
    look_only = "--check" in sys.argv[1:]
    old = []
    for skill, files in NEEDS.items():
        for f in files:
            src = ROOT / "shared" / f
            to = ROOT / "skills" / skill / ("references" if f.endswith(".md") else "scripts") / f
            if to.exists() and to.read_bytes() == src.read_bytes():
                continue
            old.append(str(to.relative_to(ROOT)))
            if not look_only:
                to.parent.mkdir(parents=True, exist_ok=True)
                to.write_bytes(src.read_bytes())
    if look_only and old:
        print("Out of date, run python3 tools/build.py:\n  " + "\n  ".join(old))
    bad = problems()
    for b in bad:
        print("Problem: " + b)
    if not bad and not (look_only and old):
        print("All {} skills are complete.".format(len(NEEDS)))
    return 1 if bad or (look_only and old) else 0


if __name__ == "__main__":
    sys.exit(main())
