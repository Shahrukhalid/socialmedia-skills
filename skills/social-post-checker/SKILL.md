---
name: social-post-checker
description: Check a finished post before it goes out. Counts length, tags and links the way each network does, then checks facts, voice, privacy and labels. Use for 'is this ready' or character counts.
license: MIT
metadata:
  version: "0.2.0"
---

# Social post checker

The last look before publishing. Read `references/house-rules.md`. Do not rewrite the post unless asked: report, and offer the smallest fix.

## 1. Count with the script

```bash
python3 scripts/check_post.py instagram threads social/drafts/post.txt
python3 scripts/check_post.py youtube description.txt --title "Title" --tags "first tag,second"
python3 scripts/check_post.py mastodon post.txt --limit 1000
python3 scripts/check_post.py x post.txt --limit 25000
python3 scripts/check_post.py --list
```

It counts the way each platform counts: links, emoji and line breaks differ. `--limit` is for a Mastodon server with its own number, or for X Premium. `--list` shows every limit with its source and the date it was checked. Limits marked `secondary` come from a publishing tool, because the platform does not publish the number where we could read it. If the date is more than six months old, open the source and check again.

## 2. Compare it with their own writing

```bash
python3 scripts/style_check.py check social/drafts/post.txt --voice social/voice
```

It names differences from the person's own texts, and stock patterns. Pass on only the two or three that a reader would notice. Then check the rules marked "always" in `social/style-rules.md`, if the file exists.

## 3. Read it as four people
- **A customer:** what do I get, and what do I do next?
- **A competitor's lawyer:** which claim would I ask proof for?
- **Somebody who was there:** did it happen like this?
- **A person using a screen reader:** do the picture's alt text and the hashtags make sense when read aloud?

## 4. Go through the list
- [ ] Every number, name, date and price has a source
- [ ] Quotes are word for word, and the speaker agreed
- [ ] Advertising, gifts and affiliate links are named near the start
- [ ] No private data, also not in the corner of a screenshot
- [ ] People in photos agreed, and children's parents did
- [ ] Links open, lead to the right page and carry no private codes
- [ ] The account, the language and the time zone are right
- [ ] Nothing in today's news makes this post look careless

Mark what you could not check yourself. Never tick a box on trust.

## 5. Report

```
Verdict: ready | small fixes | stop
Must fix:  what, where, the exact replacement
Better:    at most three suggestions
Not checked: what the person has to confirm
Counts:    the script's lines
```

"Stop" is for a false claim, private data, a missing advertising label or a broken limit. Taste is never a reason to stop.
