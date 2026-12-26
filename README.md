# Nexonic Social Media Skills

Eleven free skills that turn your coding app into a careful social media assistant: it learns how you write, plans, writes, makes slides and subtitles, checks every limit, and publishes only after your yes.

**Free means free.** No account with us, no paid posting service, no scraping, no tracking. The tools use only what comes with Python.

![Four slides made by the kit from a short text file, one of them in Urdu](docs/example-slides.png)

## Install

The skills follow the open `SKILL.md` format, so they work in every app that reads it.

With Node.js, one line for any app. The installer is made by others, asks where to install, and keeps its own anonymous install statistics:

```bash
npx skills add Shahrukhalid/socialmedia-skills
```

Without Node.js:

```bash
git clone https://github.com/Shahrukhalid/socialmedia-skills.git
cd socialmedia-skills
python3 install.py
```

That copies the skills to `~/.agents/skills`, a folder many apps share. If yours reads another one, add `--to` and its path. For one project only: `python3 install.py --project path/to/project`.

Then restart the app and say: **"Set up my brand for social media."**

## What you can ask

| Ask | Skill |
|---|---|
| "Set up my brand for social media" | `social-brand-setup` |
| "Write a LinkedIn post about this job we finished" | `social-post-writer` |
| "Turn this article into posts for all my accounts" | `social-post-adapter` |
| "Write a 30-second reel about this" | `social-video-script`, with a subtitle file |
| "Make a carousel from this list" | `social-carousel-writer`, with finished PNG and PDF slides |
| "Plan January, I have three hours a week" | `social-content-calendar`, with reminders for your phone |
| "Answer these comments" | `social-reply-writer` |
| "Is this ready to post?" | `social-post-checker` |
| "Post it" | `social-post-publisher` |
| "Review my profile" | `social-profile-review` |
| "What worked last month?" plus a CSV | `social-results-review` |

Each skill is complete on its own. Install one or all of them.

## Where it can publish

| Network | How |
|---|---|
| Bluesky, Mastodon, Telegram | directly, through their own free API |
| X, Threads | opens the network with your text filled in, you press the button |
| LinkedIn, Instagram, Facebook, TikTok, YouTube, Pinterest, Google Business | a kit ready to copy: text, pictures, alt text, order of clicks |

Why not all of them directly? X charges for each post through its API. TikTok does not accept tools made only for your own accounts. The others want an app that you register with them, often with a review. Paid services do that for a fee. This kit stays free and tells you so.

## What makes it careful

- **Your yes is tied to the exact text.** The preview gives a code. Change one letter, the picture, the account or the time, and the code stops working.
- **Never twice.** If the connection breaks while sending, the kit says that the post may be public, and does not send it again.
- **Limits with a source.** Every number in [`shared/platforms.json`](shared/platforms.json) names the page it comes from, the date it was checked, and whether that page is official.
- **Counted the way each network counts.** A link is 23 characters on X, a family emoji is one character on Bluesky, and YouTube counts bytes, so Urdu or Arabic text fills up sooner.
- **No invented facts and no reach promises.** Missing facts are asked for. Your results are compared with your own median, not with somebody else's average.
- **Any language.** Slides switch to right-to-left by themselves.

## The tools without an app

They also run by themselves, with Python 3.9 or newer:

```bash
python3 shared/check_post.py linkedin x bluesky post.txt
python3 shared/check_post.py x post.txt --split
python3 shared/check_post.py --list
python3 skills/social-carousel-writer/scripts/make_slides.py examples/slides.md -o slides.html --pdf slides.pdf
```

On Windows, write `py` instead of `python3`. PNG and PDF slides need Chrome, Edge, Brave or Chromium on the computer. Without Python the skills still write, plan and review, and count by hand.

## Your files

Everything about you is saved in a `social/` folder in your own project, never inside the skills, so an update cannot delete it. It can hold plans you do not want to share. If the project is public, add `social/` to `.gitignore`.

## Good to know

- Direct publishing is tested against a stand-in server, not yet with every live network. Start with a test account.
- Platforms change their limits. If you find a wrong one, [open an issue](https://github.com/Shahrukhalid/socialmedia-skills/issues) with a link to the page that shows it.
- Want an app that schedules and publishes for you? See [STARK AI](https://github.com/Shahrukhalid/stark-ai), free and self-hosted.

MIT licence. Made by [Shahrukh Khalid](https://github.com/Shahrukhalid), Nexonic Technologies.
