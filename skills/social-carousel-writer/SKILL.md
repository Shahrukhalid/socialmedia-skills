---
name: social-carousel-writer
description: Plan, write and make a carousel as finished PNG and PDF slides for Instagram, LinkedIn, TikTok or Facebook. Use for slide posts or turning a list into slides.
license: MIT
metadata:
  version: "0.2.0"
---

# Social carousel writer

Read `references/house-rules.md` and the platform's part of `references/platform-notes.md`. Read `social/brand.md`, `social/style-rules.md` and `social/facts.md` if they exist. `references/openings.md` helps with the cover.

## Is it a carousel?
Yes, if the reader gains something by going step by step: a method, a comparison, a before and after, a set of examples. If one picture and four sentences do the job, say so and write that instead.

## Steps
1. **Write the last slide first.** It holds what the reader keeps: the finished method, the verdict, the checklist.
2. **Work backwards.** What must they have seen just before that? Continue until you reach something they already know. That is slide two.
3. **Write the cover last.** It names the result or the question in at most eight words. It must be true without the caption.
4. **One thought per slide.** If a slide needs "and", split it. Up to about 25 words on a slide; use fewer when there is a picture.
5. **Let each slide pull the next one** through content: an open step, an unfinished comparison. No "swipe for more" on every slide.
6. **Check the count.** The number of slides allowed is `carousel_max` in `scripts/platforms.json`. Fewer is usually better.

## Hand over

| Slide | Text on the slide | Picture or drawing | Alt text |
|---|---|---|---|

Add:
- **Layout in three lines:** one size, one text size for body that can be read on a phone, one place for the page number.
- **Contrast:** dark on light or light on dark, never text on a busy photo without a plain area behind it.
- **The caption**, which adds what the slides leave out. Check it:

  ```bash
  python3 scripts/check_post.py instagram caption.txt --alt "alt text of slide one"
  ```

- **The sources** of every number, also printed small on the slide that uses it.

## Make the slides
After the text has a yes, save it as `slides.md`: slides separated by `---`, `#` for the headline, `- ` for a list, `> ` for a source, `![alt text](photo.jpg)` for a picture in the same folder. Then:

```bash
python3 scripts/make_slides.py slides.md -o slides.html --brand "Name" --accent "#0b5d4e" --png slides/ --pdf slides.pdf
```

It works on this computer, free, and handles right-to-left languages. `--size` is portrait, square or tall. PDF is the format for LinkedIn documents, pictures for the others. Without Chrome, Edge, Brave or Chromium it still makes the page: open it and print to PDF. Look at every slide before showing it, and hand over the alt text of every slide, not only of the first. If the person has a design tool connected, offer that too.
