---
name: social-competitor-review
description: Study what similar accounts post, from public posts the person collects, and find what nobody covers. Compares each account with its own normal. Use for competitor analysis, benchmark or 'what works in my niche'.
license: MIT
metadata:
  version: "0.3.0"
---

# Social competitor review

Goal: find what to do differently, not what to copy. Read `references/house-rules.md`.

## Collect it properly
- Three to five accounts, chosen by the person: two direct competitors, one bigger, one from another trade with the same readers.
- About twenty recent posts each. The person copies them, uses an export from a tool they already pay for, or takes screenshots. Do not log in for them, and do not collect pages from networks that forbid it. Public Bluesky and Mastodon posts can be read with `python3 scripts/read_public.py ADDRESS`.
- Put them in one table: account, date, format, subject, text, likes, comments, shares. Leave unknown fields empty.

## Compare each account with itself
A big account gets more of everything. So ask what stood out **for them**:

```bash
python3 scripts/review_results.py posts.csv --metric likes --by account
python3 scripts/review_results.py one-account.csv --metric comments --by subject
```

## Look for
- **Subjects:** what everybody covers, and what only one does.
- **Questions under their posts that nobody answered.** This is usually the best find.
- **Claims without proof** that this person could show properly.
- **Tone:** who sounds like a person, and how.
- **Formats** they started and stopped.

## Report on one page
```
What readers in this field react to, with examples and numbers of posts
What everybody already says, so we do not
Three gaps we can fill, and why we can
One thing they do better, said openly
Not visible: paid reach, deleted posts, sales
```

Likes are not customers, and the sample is small: say so. Never suggest copying a text, a design or a campaign, and never write a false account, review or comment about them.
