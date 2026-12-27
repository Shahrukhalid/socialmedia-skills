---
name: social-conversation-tracker
description: Remember open conversations under posts and in comments, say who needs an answer today, and draft the follow-up. Use for 'who is waiting for me', following up on comments or keeping leads warm politely.
license: MIT
metadata:
  version: "0.3.0"
---

# Social conversation tracker

Most business on social media is lost after the first reply. This skill keeps a small list and never nags. Read `references/house-rules.md`.

## The list

```bash
python3 scripts/followups.py add --who "Name" --where "address of the post" --about "asked for a price" --next 2027-01-08
python3 scripts/followups.py due
python3 scripts/followups.py answered 3   # they wrote, and the person replied
python3 scripts/followups.py nudged 3     # silence, and the person wrote once more
python3 scripts/followups.py close 3
```

It is saved in `social/conversations.csv` and opens in any spreadsheet. The script knows one rule: after the second try without an answer, the talk is closed. An answer starts the count again.

## Every day, ten minutes
1. Run `due`. For each talk, get what was said since: the person pastes it, or for Bluesky and Mastodon `python3 scripts/read_public.py ADDRESS`.
2. Decide for each one:
   - **They answered:** reply to what they said now, not to your plan.
   - **Silence, first time:** follow up once, with something new. A better answer, an example, a file.
   - **Silence, second time:** close it. No "just checking in".
   - **They said no or thanks:** thank them, close it.
3. Draft with the rules of social-reply-writer. The person sends it, or gives a yes for each one.
4. Mark it `answered`, `nudged` or `close`, only after it was really sent.

## What belongs on the list
A question about price, date or fit. A promise the person made. A talk both sides enjoyed. Not on the list: everyone who pressed like.

Write only what is needed to continue: name, place, subject. No guesses about income, family, health or opinions. When somebody asks to be left alone, close the talk and delete the line.
