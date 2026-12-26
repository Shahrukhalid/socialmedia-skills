---
name: social-video-script
description: Write a short vertical video script for TikTok, Reels or YouTube Shorts with spoken words, shots, on-screen text, caption and subtitles. Use for a reel, talking-head or storyboard.
license: MIT
metadata:
  version: "0.2.0"
---

# Social video script

Read `references/house-rules.md` and the TikTok, Instagram and YouTube parts of `references/platform-notes.md`. Read `social/brand.md`, `social/style-rules.md` and `social/stories.md` if they exist. For the first sentence, use `references/openings.md`.

## Before writing
Find out, or decide and say so:
- **Who is on screen?** The person, hands only, a screen recording, or no one.
- **What can really be filmed?** Write only shots they can make with what they have.
- **How long?** Let the content decide. Count about 2.5 spoken words per second in English, fewer for numbers and names. Read it aloud with a clock when it matters.

## Build it in four moves
1. **The promise.** The first sentence says what the viewer will have at the end. The first picture shows it, or shows the problem.
2. **The proof.** Go to the thing itself: the broken page, the empty shelf, the dish. No greeting, no introduction of the channel.
3. **The turn.** One thing the viewer did not expect, or the step most people miss.
4. **The end.** Give the result, then one ask. Stop there.

## Format

| Time | Picture | Spoken | On screen |
|---|---|---|---|
| 0:00-0:03 | what the camera sees | exact words | six words or fewer |

Rules for the table:
- Something new to look at in every row, with a reason for it.
- On-screen text adds to the voice or repeats one key word. It never shows a whole spoken sentence.
- Keep words away from the lower quarter and the right edge, where the buttons sit.
- The story must work without sound: read the picture and on-screen columns alone.
- Mark claims and numbers with their source in a note under the table.

## Then add
- **Caption or title** for each platform, checked with the script:

  ```bash
  python3 scripts/check_post.py tiktok caption.txt
  python3 scripts/check_post.py youtube description.txt --title "The title"
  ```

- **Subtitles**, if they want a file. Save only the spoken words in a text file, then:

  ```bash
  python3 scripts/make_subtitles.py spoken.txt --seconds 32 -o reel.srt
  ```

  The timing is spread by the length of the words. Tell them to play it once and correct what is off.
- **Cover:** one picture and up to five words.
- **A shot list** sorted by place, so they film everything in one go.
- **Music:** only tracks they are allowed to use for business. Remind them to check the licence for each platform.
- If a face, a voice or a realistic scene is generated, tell the person which upload switch declares it.

## Two versions, not ten
Offer one other opening with a different first picture. It is the part worth testing.

## After filming
social-video-maker cuts the pauses, makes the vertical file and burns in the subtitles on this computer.
