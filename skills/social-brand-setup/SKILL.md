---
name: social-brand-setup
description: Set up a brand for social media. Interviews the owner, reads their website or posts, and saves voice, facts and samples for the other social skills. Use first, or for a tone of voice.
license: MIT
metadata:
  version: "0.3.0"
---

# Social brand setup

Goal: two short files that make every later post sound right and stay true. Aim for ten minutes of the person's time.

Read `references/house-rules.md` first.

## Steps

1. **Look before asking.** If `social/brand.md` exists, read it and offer to update it. If the person gave a website or past posts, read those. Collect what they say, how they say it, and every claim with a number.
2. **Ask only what is still open**, at most five questions in one message, and accept short answers:
   - What do you sell or do, for whom, and where?
   - What does a customer usually ask before buying?
   - Which three posts, messages or emails did you write yourself and still like? (Paste them.)
   - What would you never say or show? Any legal limits in your trade?
   - What should somebody do after reading: call, visit, book, buy, reply?
3. **Learn the voice from the samples**, not from adjectives. Note sentence length, greeting habits, humour, how they address people, mixed languages, favourite words, emoji use. Quote two or three real phrases as evidence. With no sample, say that the voice is a first guess.
4. **Write `social/brand.md`** with the template below. Keep it to one page.
5. **Save their samples** in `social/voice/`, one file per text, exactly as they wrote them. Then `python3 scripts/style_check.py learn social/voice` measures them, and says if there is too little.
6. **Write `social/facts.md`**: one line per claim, with its source and date. Put unproven claims under "Not to be used yet" and say what proof is missing.
7. **Prove it.** Write the same small message twice, once plain and once in their voice. Ask which words are wrong. Correct the file, not only the sample.

## Template for social/brand.md

```markdown
# Brand
Business: what, for whom, where
Reader: one real type of person, and what is on their mind
Subjects: three to five things worth posting about
Ask: the one action we want most
Languages: which, and when each one is used

## Voice
We write like: two or three observations, each with a quoted phrase
We never write: words, tones, subjects, promises
Emoji and hashtags: habits seen in the samples

## Accounts
Platform, address of the account, who presses "publish"

## Limits
Legal or trade rules the owner named
```

## Template for social/facts.md

```markdown
# Facts we may use
- Claim | source | date checked

# Not to be used yet
- Claim | what proof is missing
```

## Done when
- The owner has read both files and corrected them at least once.
- Every fact has a source, and nothing private is in either file.

Next, if they have ten more minutes: social-story-bank collects the material that makes posts worth reading.
