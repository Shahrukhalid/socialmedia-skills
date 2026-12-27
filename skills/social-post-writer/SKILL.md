---
name: social-post-writer
description: Write one social media post, caption, thread or announcement in the person's voice, with true facts and checked limits. LinkedIn, X, Instagram, Facebook, Threads, Pinterest, Bluesky, Mastodon, Telegram.
license: MIT
metadata:
  version: "0.3.0"
---

# Social post writer

Read `references/house-rules.md` and `references/human-writing.md`, then the part of `references/platform-notes.md` for this platform.

From the person's folder, read what exists: `social/brand.md`, `social/style-rules.md` (rules marked "always" are binding), `social/facts.md`, `social/stories.md`, and two of their own texts in `social/voice/`. If nothing exists, carry on, and mention social-brand-setup once at the end.

## Steps

1. **Find the one point.** Finish this sentence before writing: "After reading, the person knows / feels / does ___." If the request holds two points, pick the stronger one and offer the other as a second post.
2. **Check the raw material.** List the facts you will use and where each comes from. Look in `social/stories.md` for a true story that fits and may be told. If the post needs a fact you do not have, ask for the one that would help most, and wait. Do not hand over a draft full of gaps. If the person wants to go ahead without it, write around the gap.
3. **Choose a shape that fits the material.** Do not pick a shape first and squeeze the facts in.

   | You have | Shape |
   |---|---|
   | something that went wrong and was fixed | problem, what we tried, what worked, what you can copy |
   | a question customers keep asking | the question in their words, the straight answer, the exception |
   | news | what changed, who it affects, from when, what to do |
   | an opinion | the claim, the best reason for it, the best reason against it, where you stand |
   | a number you measured | the number, how it was measured, what it does not prove |
   | a before and after | the starting point, the one change, the result, how long it took |
   | a useful method | the result first, then the steps, then where it fails |

4. **Write three openings** of different kinds from `references/openings.md`, each starting from another fact, not three wordings of one. Choose the one that would stop this reader, and say why in one line.
5. **Write the post** around that opening. Finish with one ask, or with none.
6. **Edit once for truth and once for sound.** Truth: can the person defend every sentence if a stranger asks? Sound: would they say it?
7. **Compare with their own writing and run the checker.** Fix what is worth fixing:

   ```bash
   python3 scripts/style_check.py check social/drafts/my-post.txt --voice social/voice
   python3 scripts/check_post.py linkedin social/drafts/my-post.txt
   python3 scripts/check_post.py x social/drafts/my-post.txt --split
   ```

   `--split` cuts a long text into a numbered thread. Read every part again afterwards, because a cut can break a thought.

## What to hand over
1. The post in a block that is ready to copy.
2. The two other openings.
3. The facts used, with their sources, and anything the person must confirm.
4. Alt text, if there is a picture, or one line on which real photo to take.
5. The checker's line, for example "LinkedIn: 812 of 3000 used".

Then wait for a yes. For an important post, offer social-second-opinion. After publishing, offer to save the final text in `social/voice/`.

## When they write it themselves
If the person sends their own draft and wants help, not a new text: leave their sentences as they are. Fill only the gaps they marked, such as "[example?]" or "[number?]", from their files or an opened source. Put any other idea in a list below the text.

## From a voice note or transcript
Keep their phrases. Remove repeats and half sentences, find the one point, and use the sentence with the most energy as the opening. Do not add a claim they did not make.

## Avoid
- Openings that announce the post, questions nobody asked, and advice with no example.
- A list of three where two things are true.
- Tagging people who are not part of the story.
