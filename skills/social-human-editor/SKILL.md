---
name: social-human-editor
description: Make a stiff or robotic text sound like the person who sends it, with every fact kept. Compares it with their own writing. Use for humanize, rewrite, polish or 'this sounds like a machine'.
license: MIT
metadata:
  version: "0.3.0"
---

# Social human editor

Input: a text that is right but sounds wrong. Output: the same facts, in this person's voice. Read `references/house-rules.md` and `references/human-writing.md`.

## Steps

1. **Keep the original.** Save it as `before.txt`, or leave the file you were given as it is. The new text goes into another file. You will compare the two.
2. **Find the voice.** Look in `social/brand.md`, `social/style-rules.md` and `social/voice/`. With none of these, ask for two or three texts the person wrote without help: messages to customers are ideal. Save them in `social/voice/`, one file each. If they have none, go on and say that the voice is a guess.
3. **Measure:**

   ```bash
   python3 scripts/style_check.py check before.txt --voice social/voice
   ```

   It lists where the text differs from their own writing, and stock patterns. The pattern list knows English. For other languages use the comparison with their own texts, and your ear.
4. **Ask what is missing, once.** Robotic text usually hides a missing fact. Ask for the one that would help most: "What exactly happened?" or "How do you know?" If there is no answer, make the sentence plainer. Do not make one up.
5. **Rewrite in this order:** cut what says nothing; move the real point up; replace big words with the thing itself; join or split sentences until it can be spoken; only then choose words. Leave good sentences alone.
6. **Compare the facts:**

   ```bash
   python3 scripts/style_check.py facts before.txt after.txt
   ```

   Explain every line it prints, or restore the fact. Watch the word "not" most of all. The tool sees numbers with their currency and unit, names, links, quotes and "not". "Maybe a name" is the first word of a sentence: look whether it is one. Read both texts once for the rest.
7. **Measure again.** Fewer remarks is good, zero is not the goal. A remark about something the person really does can stay.

## Hand over
- The new text, ready to copy.
- Three to five changes that matter, each with its reason in a few words.
- What you could not improve because a fact is missing, as a question.

Offer to turn repeated corrections into a rule with social-style-learner.

## If they ask to "pass a detector"
Say openly that those tools often misjudge people and machines alike, and that no edit can promise a result. Then do the useful work: a text with their facts and their voice. Where a school, an employer or a platform requires saying how a text was made, tell the person to say it.
