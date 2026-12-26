# Social Media Skills

**Teach the writing app you already use to do your social media properly.**

Apps that write for you know a lot, but they don't know *you*. They invent facts, sound like everybody else and guess the length. These 26 skills fix that. A skill is a short instruction book your app reads by itself, so you just ask in normal words:

> "Write a LinkedIn post about the shop we finished last week."

| Without the skills | With the skills |
|---|---|
| Sounds like an advert | Sounds like you, because it learned from your own texts |
| Makes up numbers and stories | Uses your facts and stories, and asks when one is missing |
| Guesses the length | Counts exactly as each network does |
| One text pasted everywhere | A different post for each network |
| Gives you text only | Also gives you finished slides, videos, subtitles and reminders |

**Free means free.** No account, no paid service, no scraping, no tracking.

![Four slides made by the kit from a short text file, one of them in Urdu](docs/example-slides.png)

## Start in three steps

**1. Install.** The skills use the open `SKILL.md` format and work in every app that reads it.

```bash
git clone https://github.com/Shahrukhalid/socialmedia-skills.git
cd socialmedia-skills
python3 install.py
```

This puts them in `~/.agents/skills`, a folder many apps share. For another folder, add `--to` and its path. With Node.js you can also use `npx skills add Shahrukhalid/socialmedia-skills`. That installer is made by others and keeps its own anonymous statistics.

**2. Restart your app and open an empty folder.** Your brand notes and drafts will be saved there.

**3. Say:** "Set up my brand for social media."

## The 26 skills

**Know the brand**

| Skill | What it does |
|---|---|
| `social-brand-setup` | Learns who you are, how you sound and what you may claim |
| `social-story-bank` | Interviews you and keeps your true stories and numbers |
| `social-style-learner` | Turns your corrections into rules, only after your yes |

**Plan**

| Skill | What it does |
|---|---|
| `social-idea-finder` | Finds ideas in your own work, not in a generic list |
| `social-content-calendar` | A plan you can keep, with reminders for your phone |
| `social-campaign-planner` | Launches, sales and events from start to end |
| `social-competitor-review` | Shows what nobody in your field covers |

**Create**

| Skill | What it does |
|---|---|
| `social-post-writer` | One post for one network |
| `social-post-adapter` | One article or video becomes posts for all networks |
| `social-hook-lab` | Better first lines, and why a post worked |
| `social-carousel-writer` | Finished slides as PNG and PDF |
| `social-video-script` | Reels, Shorts and TikTok scripts with subtitles |
| `social-video-maker` | Cuts pauses, makes the video vertical, burns in subtitles |
| `social-language-adapter` | Other languages, including Urdu, Roman Urdu and Arabic |
| `social-local-business` | Posts, reviews and Google updates for shops and clinics |

**Improve and check**

| Skill | What it does |
|---|---|
| `social-human-editor` | Makes stiff text sound like you, and compares the facts before and after |
| `social-second-opinion` | A strict review by a judge who did not write it |
| `social-post-checker` | The last look: length, facts, labels, privacy |

**Publish and answer**

| Skill | What it does |
|---|---|
| `social-post-publisher` | Publishes after your yes, or prepares a copy kit |
| `social-reply-writer` | Replies to comments, reviews and messages |
| `social-conversation-tracker` | Remembers who still waits for an answer |
| `social-crisis-helper` | What to do in the first hour when something goes wrong |

**Learn and grow**

| Skill | What it does |
|---|---|
| `social-results-review` | What to repeat, change or stop, from your own numbers |
| `social-audience-review` | Whether the right people react |
| `social-profile-review` | A clear bio and business page |
| `social-team-program` | Helps a team post in their own voices |

Each skill is complete on its own. Install one or all of them.

## Where it can publish

| Network | How |
|---|---|
| Bluesky, Mastodon, Telegram | directly, through their own free interface |
| X, Threads | opens the network with your text filled in, you press the button |
| LinkedIn, Instagram, Facebook, TikTok, YouTube, Pinterest, Google Business | a kit ready to copy: text, pictures, alt text, order of clicks |

Why not all of them directly? X charges for each post sent through its interface. TikTok does not accept tools made only for your own accounts. The others want an app that you register with them, often with a review. Paid services do that for a fee. This kit stays free and tells you so.

## What makes it careful

- **Your yes is tied to the exact text.** The preview gives a code. Change one letter, the picture, the account or the time, and the code stops working.
- **Never twice.** If the connection breaks while sending, the kit says that the post may be public, and does not send it again.
- **Facts are compared.** After an edit, a tool lists every number, name, link and "not" that disappeared or appeared.
- **Limits with a source.** Every number in [`shared/platforms.json`](shared/platforms.json) names its page, the date it was checked, and whether that page is official.
- **No magic promises.** Nobody can promise reach, or that a text passes a detector. The style tool only shows where a draft differs from your own writing.

## The tools by themselves

They run without an app too, with Python 3.9 or newer. On Windows, write `py` instead of `python3`.

```bash
python3 shared/check_post.py linkedin x bluesky post.txt     # length, tags, links
python3 shared/check_post.py x post.txt --split              # cut into a thread
python3 shared/style_check.py check post.txt --voice my-texts/
python3 shared/style_check.py facts before.txt after.txt
python3 skills/social-carousel-writer/scripts/make_slides.py examples/slides.md -o slides.html --pdf slides.pdf
python3 skills/social-video-maker/scripts/video_kit.py tighten raw.mp4 -o short.mp4
```

PNG and PDF slides need Chrome, Edge, Brave or Chromium. Videos need [ffmpeg](https://ffmpeg.org), which is free. Without Python, the skills still write, plan and review.

## Your files

Everything about you is saved in a `social/` folder in your own project, never inside the skills, so an update cannot delete it. If that project is public, add `social/` to its `.gitignore`.

Update later with `git pull` and `python3 install.py --update`.

## Good to know

- Direct publishing and reading of public posts are tested against stand-ins, not yet with every live network. Start with a test account.
- The list of stock phrases is in English. Everything else works in any language.
- Read every text before it goes out. The words still come from your app.
- Platforms change their limits. If you find a wrong one, [open an issue](https://github.com/Shahrukhalid/socialmedia-skills/issues) with a link to the page that shows it.
- Want an app that schedules and publishes for you? See [STARK AI](https://github.com/Shahrukhalid/stark-ai), free and self-hosted.

MIT licence. Made by [Shahrukh Khalid](https://github.com/Shahrukhalid).
