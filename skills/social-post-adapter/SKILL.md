---
name: social-post-adapter
description: Turn one article, video, newsletter, release note or post into native posts for several networks, all from the same checked facts. Use for repurposing or cross-posting.
license: MIT
metadata:
  version: "0.3.0"
---

# Social post adapter

One source, several posts that each look written for their place. Read `references/house-rules.md`, `references/human-writing.md` and `references/platform-notes.md` first. From the person's folder read `social/brand.md`, `social/style-rules.md` and `social/facts.md` if they exist.

## Steps

1. **Read the whole source.** If it is a link you cannot open, ask for the text. Do not write from the title.
2. **Make a fact sheet** and show it when the source is long:
   - the main point in one sentence
   - up to seven facts, each with the place in the source where it stands
   - one quote, word for word, with the name of the speaker
   - what the source does not say
3. **Pick platforms with a reason.** Use the accounts in `social/brand.md`, or ask which ones the person has. Leave out a platform that has nothing to gain, and say so.
4. **Give each platform a different fact as its opening**, and a different kind from `references/openings.md`. If two posts could swap places without anyone noticing, rewrite one of them.
5. **Decide on the link for each platform**: tapped in the post, named in words, or left out because the post is complete without it.
6. **Check them all**, one file per platform:

   ```bash
   python3 scripts/check_post.py linkedin social/drafts/launch/linkedin.txt
   python3 scripts/check_post.py youtube social/drafts/launch/youtube.txt --title "The title"
   ```

7. **Compare the set.** Check each text against the source: `python3 scripts/style_check.py facts source.txt linkedin.txt`. Facts that are only left out are fine, new or changed ones are not. Same prices, dates and names everywhere? One wrong number copied six times is six mistakes.

## What to hand over
One block per platform: the text, the picture or clip it needs with its alt text, and the checker's line. Under it, the fact sheet and a suggested order over several days, not everything in the same minute.

Ask for a yes per platform. "Yes to all" counts if the person has seen all of them.

## When the source is thin
Say so. Two good posts beat eight empty ones. Offer the one question whose answer would make a third post possible.
