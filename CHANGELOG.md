# Changelog

## 0.3.0

Repaired after a full audit:

- **Fact check:** it missed changed names at the start of a sentence, currencies ($500 and €500), sizes (3K and 3M, million and billion), units (days and weeks) and written-out numbers. Now it shows them all. It also knows "not" in Urdu, Hindi and Arabic.
- **Limits:** Instagram allows 5 hashtags since December 2025, not 30. YouTube counts characters, so Urdu and Hindi descriptions get the full 5,000. X counts example.com as a link, also without https. X Premium: `--limit`.
- **Threads:** a list keeps its lines, and "1." is no longer cut off from its text.
- **Subtitles:** the tool stopped with an error on Python 3.9.
- **Hindi and other scripts with vowel signs:** hashtags on Bluesky were cut off, and words were counted wrongly.
- **Links before ۔ or ؟** in Urdu and Arabic texts no longer swallow the sign.
- **Results:** 0.045 was read as 45. Dates like 12/25/2026, files from Excel and Windows, and files with a title line on top now work.
- **Follow-ups:** a talk was closed after two replies, even when the other person kept answering. Now only silence closes it, with the new command `nudged`.
- **Audience:** two people with the same name are counted as two.
- **Reminders:** "6:30 p.m." became morning, and two equal posts on one day became one reminder.
- **Slides:** the tool refuses to replace your slide text, and names pictures left from an earlier version.
- **Publishing:** will not run from inside a skill folder, where an update could delete the list that prevents double posts. Names on Bluesky can be tapped.

Better after trying the instructions with a real model (see `trials/RESULTS.md`):

- Your own files stay as they are. A translation was once written over the original.
- A hacked account: getting it back comes first, everything else after it.
- Clinics, law and money: no public answer that confirms somebody was a customer.
- Ramadan and Eid get their expected day in a plan, marked "to be confirmed".
- The text to post is always in a block of its own, ready to copy.
- Lists with names are never deleted for you, only pointed out.
- The browser that makes the slides has no network access.

New:

- 27 situations and a small judge to try the instructions again with any app.
- Install directly in Codex, Claude and Antigravity.
- README: every skill explained with a sentence to say, help, and moving pictures. They stand still when your computer asks for less motion.

## 0.2.0

Fifteen new skills, 26 in all:

- **Voice:** human editor, style learner, story bank, second opinion.
- **Ideas:** hook lab, idea finder, competitor review, campaign planner.
- **People:** conversation tracker, audience review, team program, crisis helper.
- **Reach:** language adapter, local business, video maker.

New free tools:

- Style check: compares a draft with your own texts, finds stock patterns, shows facts an edit changed, and shows what you corrected.
- Video kit: cuts pauses, makes a video vertical, evens the sound, burns in subtitles, saves a cover.
- Works with ffmpeg 4 to 9, also with mono recordings, and checks that picture and sound stay together.
- Follow-up list, returning readers, and a reader for public Bluesky and Mastodon posts.

Better:

- The first eleven skills now use your stories, your style rules and 24 kinds of openings.
- Shorter descriptions, so apps with little room still see every skill.
- Reminders explain how to give the time zone on Windows.
- A simpler README.

## 0.1.0

First version.

- Eleven skills: brand setup, post writer, post adapter, video script, carousel writer, content calendar, reply writer, post checker, post publisher, profile review, results review.
- Limit checker for 14 kinds of post, with the source and date of every limit.
- Slide maker (HTML, PNG, PDF), subtitle maker, calendar reminders, results comparison.
- Direct publishing on Bluesky, Mastodon and Telegram after a preview and a code.
