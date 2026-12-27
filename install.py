#!/usr/bin/env python3
"""Copy the 26 skills to a folder your app reads.

    python3 install.py                       all projects:  ~/.agents/skills
    python3 install.py --project .           one project:   ./.agents/skills
    python3 install.py --to ~/other/skills   any other folder
    python3 install.py --update              replace an older copy
    python3 install.py --remove              take them out again
"""
import argparse
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent / "skills"


def files(folder):
    return {str(p.relative_to(folder)): p.read_bytes() for p in folder.rglob("*") if p.is_file() and "__pycache__" not in p.parts}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Install the social media skills.")
    where = ap.add_mutually_exclusive_group()
    where.add_argument("--project", type=Path, help="install for one project")
    where.add_argument("--to", type=Path, help="install to this folder")
    what = ap.add_mutually_exclusive_group()
    what.add_argument("--update", action="store_true", help="replace copies that differ")
    what.add_argument("--remove", action="store_true", help="remove the skills")
    a = ap.parse_args(argv)
    target = a.to or ((a.project or Path.home()) / ".agents" / "skills")
    target = target.expanduser().resolve()
    if target == HERE:
        print("That is the folder of this kit itself.", file=sys.stderr)
        return 2
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    done, kept = [], []
    for src in sorted(p for p in HERE.iterdir() if p.is_dir()):
        to = target / src.name
        there = to.exists() or to.is_symlink()
        if a.remove or a.update:
            if to.is_symlink():
                to.unlink()
            elif there and (a.remove or files(to) != files(src)):
                shutil.rmtree(to)
            if a.remove:
                done += [src.name] if there else []
                continue
        elif there and files(to) != files(src):
            kept.append(src.name)
            continue
        if not to.exists():
            shutil.copytree(src, to, ignore=shutil.ignore_patterns("__pycache__"))
        done.append(src.name)
    print("{} {} skills: {}".format("Removed" if a.remove else "Ready,", len(done), target))
    if kept:
        print("Left alone, a different copy is there: {}\nUse --update to replace them.".format(", ".join(kept)))
        return 1
    if not a.remove:
        print('Restart your app and ask: "Set up my brand for social media."')
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except OSError as e:
        print("Not finished: {}. Close programs that use the folder, or choose another one with --to.".format(e), file=sys.stderr)
        sys.exit(1)
