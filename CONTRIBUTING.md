# Contributing

Thank you for helping. Small, clear changes are the easiest to accept.

- **A limit changed?** Edit `shared/platforms.json`, link the page that shows the new number, and update the date.
- **Shared files** live in `shared/`. Change them there, then run `python3 tools/build.py`, which copies them into every skill.
- **Skills** stay short, use plain words, and never point outside their own folder.
- **Python** uses the standard library only and works with Python 3.9.
- Descriptions of all skills together stay under 6,000 characters. Some apps show no more.
- Write your own text. Do not paste from other skill collections.
- No reach promises, no invented numbers, no paid service as a requirement.

- **Changed an instruction?** Try it: `python3 trials/try_skills.py --help`. Add a case when you found a new way to fail.

Before you open a pull request:

```bash
python3 tools/build.py --check
python3 -m unittest discover -s tests
```
