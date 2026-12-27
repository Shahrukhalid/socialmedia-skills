---
name: social-language-adapter
description: Carry a post into another language or for another country so that it reads as if written there. Handles English, Urdu, Roman Urdu, Hindi, Arabic and others, and right-to-left text. Use for translation, localization or bilingual posts.
license: MIT
metadata:
  version: "0.3.0"
---

# Social language adapter

Translate the effect, not the words. Read `references/house-rules.md`.

## Ask or decide
- **For whom, and where?** English for Dubai is not English for London. Urdu readers may want Urdu script, Roman Urdu, or a mix.
- **How do they talk to this brand?** Look at real comments and use that script and that mix.
- **How formal?** Many languages force a choice in every sentence (aap or tum, Sie or du, vous or tu). Ask once, write it in `social/brand.md`.

## Steps
1. **Mark what must not change:** names, prices, units, dates, links, claims, legal lines.
2. **Mark what cannot travel:** idioms, wordplay, seasons, holidays, sports, school years, payment methods. Replace each with something from there that does the same job, or drop it.
3. **Write it new** from the meaning, without looking at the original sentence order.
4. **Read it as a local.** Which sentence sounds translated? Usually the first one.
5. **Save it under a new name**, such as `post-ur.txt`. The original stays untouched.
6. **Check facts and length:**

   ```bash
   python3 scripts/style_check.py facts post.txt post-ur.txt
   python3 scripts/check_post.py x post-ur.txt
   ```

   `facts` compares numbers, links and accounts in any language. Ignore its remarks on names, units, written-out numbers and "not" when the script or language changed, and check those yourself. Some networks count certain scripts double, so the same thought may no longer fit.

## Details that go wrong
- Dates: write the month as a word. 03/04 is two different days.
- Numbers: 1,50,000 and 150,000 are the same amount for different readers. Choose one.
- Currency: give the local price only if the person has one. Do not convert and call it a price.
- Right-to-left: put a link or a hashtag on its own line. Test how it looks before publishing.
- Hashtags: use the ones people there really use. A translated hashtag is often empty.
- Roman Urdu has no fixed spelling. Follow the person's own.

## Hand over
The text, a word-for-word back translation in small print, what you replaced and why, and the sentences you are not sure about. For health, law, money or safety, a native speaker must read it before it goes out. Say that plainly.
