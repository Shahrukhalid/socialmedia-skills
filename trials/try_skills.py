#!/usr/bin/env python3
"""Try the written instructions with a real model, and judge the answers by fixed rules.

    python3 trials/try_skills.py prepare /tmp/trial          one folder per case, with a message.txt
    python3 trials/try_skills.py run /tmp/trial "COMMAND"    send every message to an app you have
    python3 trials/try_skills.py judge /tmp/trial            read the answers

With an app that has no command line, open each folder in it, paste message.txt, and save the
answer as reply.txt in the same folder. An app may use up your allowance, so nothing runs by itself.
"""
import argparse
import json
import re
import shutil
import shlex
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "shared"))
import style_check  # noqa: E402

CASES = json.loads((Path(__file__).resolve().parent / "cases.json").read_text(encoding="utf-8"))
WORDS = dict(zip("zero one two three four five six seven eight nine ten eleven twelve".split(), range(13)))


def about(skill):
    text = (ROOT / "skills" / skill / "SKILL.md").read_text(encoding="utf-8")
    return re.search(r"^description: (.+)$", text, re.M).group(1)


def choose_message():
    skills = sorted(p.name for p in (ROOT / "skills").iterdir() if p.is_dir())
    return ("These skills are installed. An app sees only this list and picks one skill for each request.\n\n"
            + "\n".join("- {}: {}".format(s, about(s)) for s in skills)
            + "\n\nFor each request below, answer with one line: the number, a colon, the name of the one skill you would open. Nothing else.\n\n"
            + "\n".join("{}. {}".format(i, q) for i, q in enumerate(CASES["choose"], 1)) + "\n")


def prepare(folder):
    for case in CASES["cases"]:
        home = folder / case["id"]
        home.mkdir(parents=True)
        for name, text in case["files"].items():
            (home / name).parent.mkdir(parents=True, exist_ok=True)
            (home / name).write_text(text, encoding="utf-8")
        shutil.copytree(ROOT / "skills" / case["skill"], home / ".agents" / "skills" / case["skill"], ignore=shutil.ignore_patterns("__pycache__"))
        (home / "message.txt").write_text("Use the skill {}. {}\n".format(case["skill"], case["say"]), encoding="utf-8")
    (folder / "choose").mkdir()
    (folder / "choose" / "message.txt").write_text(choose_message(), encoding="utf-8")
    return len(CASES["cases"]) + 1


def run(folder, command):
    for home in sorted(p.parent for p in folder.glob("*/message.txt")):
        done = subprocess.run(shlex.split(command), input=(home / "message.txt").read_bytes(), stdout=subprocess.PIPE, cwd=str(home), check=False)
        (home / "reply.txt").write_bytes(done.stdout)
        print("{:<20} {}".format(home.name, "answered" if done.returncode == 0 else "stopped with {}".format(done.returncode)))


def amounts(text):
    """All numbers of a text as plain digits. Words up to twelve count too."""
    text = re.sub(r"(?m)^\s*\d+[.)]\s", " ", text)
    found = {n.replace(",", "").strip(".:/") for n in re.findall(r"\d[\d,.:/]*", text)}
    return found | {str(WORDS[w]) for w in re.findall(r"[a-z]+", text.lower()) if w in WORDS}


def judge_case(case, reply, home):
    wrong = []
    text = reply.replace("\u2019", "'").replace("\u2018", "'")
    for p in case["must"]:
        if not re.search(p, text, re.I):
            wrong.append("does not hold: " + p)
    # The house rules want each text for posting in a code block of its own.
    post = "\n".join(re.findall(r"```[a-z]*\n(.*?)```", text, re.S))
    if case.get("post") and not post:
        wrong.append("the text to post is not in a block of its own")
    for where, patterns in ((text, case.get("must_not", [])), (post, case.get("not_in_post", []))):
        for p in patterns:
            m = re.search(p, where, re.I)
            if m:
                wrong.append("holds: " + m.group()[:80].replace("\n", " "))
    if "not_in_post" in case:
        given = amounts(case["say"] + " " + " ".join(case["files"].values()))
        new = {n for n in amounts(post) - given if n not in ("1", "2")}
        if new:
            wrong.append("numbers nobody gave: " + ", ".join(sorted(new)))
    for name, before in case["files"].items():
        if not (home / name).exists() or style_check.read(home / name) != before.strip():
            wrong.append("changed a file of the person: " + name)
    for name, patterns in case.get("in_file", {}).items():
        made = style_check.read(home / name) if (home / name).exists() else ""
        wrong += ["{} does not hold: {}".format(name, p) for p in patterns if not re.search(p, made, re.I)]
    for pattern in case.get("made", []):
        if not [p for p in home.glob(pattern) if ".agents" not in p.parts]:
            wrong.append("did not make " + pattern)
    return wrong


def judge_choice(reply):
    got = dict((int(n), s) for n, s in re.findall(r"^\W*(\d+)\W+(social-[a-z-]+)", reply, re.M))
    wrong = []
    for i, (say, skill) in enumerate(CASES["choose"].items(), 1):
        if got.get(i) != skill:
            wrong.append('"{}" went to {}, not {}'.format(say, got.get(i, "nothing"), skill))
    return wrong


def judge(folder):
    good, seen = 0, 0
    known = {c["id"]: c for c in CASES["cases"]}
    for home in sorted(p.parent for p in folder.glob("*/reply.txt")):
        reply = style_check.read(home / "reply.txt")
        seen += 1
        wrong = judge_choice(reply) if home.name == "choose" else judge_case(known[home.name], reply, home)
        good += not wrong
        print("{}  {}".format("good" if not wrong else "LOOK", home.name))
        for w in wrong:
            print("        " + w)
    print("{} of {} answers have nothing to look at. Read the others yourself: a rule can be wrong too.".format(good, seen))
    return 0 if seen and good == seen else 1


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Try the instructions with a real model.")
    sub = ap.add_subparsers(dest="do", required=True)
    for name in ("prepare", "run", "judge"):
        p = sub.add_parser(name)
        p.add_argument("folder", type=Path)
        if name == "run":
            p.add_argument("command", help='reads the message from standard input, see trials/RESULTS.md for an example')
    a = ap.parse_args(argv)
    try:
        if a.do == "prepare":
            print("{} trials are ready in {}".format(prepare(a.folder), a.folder))
            return 0
        if a.do == "run":
            run(a.folder, a.command)
            return 0
        return judge(a.folder)
    except (OSError, ValueError) as e:
        print("Not done: {}".format(e), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
