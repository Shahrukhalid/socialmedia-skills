---
name: social-style-learner
description: Learn how a person writes and keep it as short rules they approve. Reads their own posts, or compares a draft with what they really published. Use for 'learn my style', 'remember this' or 'you keep getting my tone wrong'.
license: MIT
metadata:
  version: "0.3.0"
---

# Social style learner

The person's corrections are the best information there is. This skill turns them into a few rules that the writing skills read. Read `references/house-rules.md`.

Rules live in `social/style-rules.md`. **Nothing is added, changed or removed there without a yes to that exact rule.**

## Way 1: from their own texts
1. Collect at least three texts written without help, 200 words together, one file each in `social/voice/`.
2. Measure: `python3 scripts/style_check.py learn social/voice`
3. Read them for what numbers cannot show: how they greet, how they argue, what they joke about, which words return, what they leave out, when they change language.
4. Suggest at most five rules.

## Way 2: from a correction
1. Get both texts: the draft, and what they really published.
2. Compare: `python3 scripts/style_check.py edits draft.txt published.txt`
3. Sort every change: a **fact** was wrong (goes to `social/facts.md`), the **moment** was special (no rule), or it is a **habit** (a possible rule).
4. A habit needs to be seen twice. The first time, write it under "Seen once". The second time, suggest the rule.

## How to write a rule
- Something you can check, not a mood. "Friendly" is a mood. "Uses the customer's first name once" is a rule.
- With evidence: the sentence it comes from.
- With a weight: **always** (a draft that breaks it goes back) or **prefer**.

Show suggestions like this, and separate what you saw from what you think it means:

```
1. Seen: you removed "excited to share" in both posts.
   Suggested rule: Start with the news itself. (always)
   Add it? yes / no / other words
```

## The file

```markdown
# Style rules
## Always
- Rule | from: evidence | date
## Prefer
- Rule | from: evidence | date
## Seen once
- Habit | date
```

Keep it under twenty rules. When a new one contradicts an old one, show both and ask which wins. Every few months, offer to go through the list and drop what no longer fits.

After a post is published, offer to save the final text in `social/voice/`. Keep the newest twenty: people change.
