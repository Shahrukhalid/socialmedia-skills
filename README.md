<p>
<picture>
  <source media="(prefers-reduced-motion: reduce) and (max-width: 600px)" srcset="docs/still/hero-phone.svg">
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/still/hero.svg">
  <source media="(max-width: 600px)" srcset="docs/hero-phone.svg">
  <img src="docs/hero.svg" alt="Social Media Skills. A red pencil strikes out an invented sentence, asks whose number it is, and writes the true story instead." width="100%">
</picture>
</p>

[![Tests](https://github.com/Shahrukhalid/socialmedia-skills/actions/workflows/test.yml/badge.svg)](https://github.com/Shahrukhalid/socialmedia-skills/actions/workflows/test.yml)
[![Release](https://img.shields.io/github/v/release/Shahrukhalid/socialmedia-skills?color=FFC629&labelColor=1B1A17)](https://github.com/Shahrukhalid/socialmedia-skills/releases/latest)
[![Licence: MIT](https://img.shields.io/badge/licence-MIT-FFC629?labelColor=1B1A17)](LICENSE)

**Works with: Codex, Antigravity, Claude** and other apps that read the open `SKILL.md` format.

A skill is a short instruction book that your writing app reads by itself. These 26 teach it to write posts with your facts and in your voice, to check them, and to wait for your yes. Free, with no account, no paid service and no tracking.

[Install](#install) | [Use](#use) | [What you get](#what-you-get) | [All 26 skills](#all-26-skills) | [Publishing](#where-it-can-publish) | [Help](#help)

## Install

You need [Python](https://www.python.org/downloads/) 3.9 or newer. It takes three steps.

**1. Download.** Get the [ZIP file](https://github.com/Shahrukhalid/socialmedia-skills/archive/refs/heads/main.zip) and unzip it.

**2. Open a terminal in the unzipped folder** and run the line for your app. On Windows, write `py` instead of `python3`.

| Your app | Run this |
|---|---|
| Codex, Antigravity | `python3 install.py` |
| Claude Code | `python3 install.py --to ~/.claude/skills` |

You should see `Ready, 26 skills`.

**3. Restart your app.** That's it.

<details>
<summary><b>I prefer one command</b></summary>

With Git:

```bash
git clone https://github.com/Shahrukhalid/socialmedia-skills.git
cd socialmedia-skills
python3 install.py
```

With Node.js:

```bash
npx skills add Shahrukhalid/socialmedia-skills -g
```

The second installer is made by others and keeps its own anonymous statistics.

</details>

<details>
<summary><b>Which folder does my app use?</b></summary>

| App | What to run |
|---|---|
| Codex | `python3 install.py` |
| Antigravity app and command line | `python3 install.py` |
| Claude Code | `python3 install.py --to ~/.claude/skills` |
| Antigravity IDE | `python3 install.py --to ~/.gemini/config/skills` |
| Only one project | `python3 install.py --project path/to/project` |
| Another app | `python3 install.py --to path/to/its/skills` |

Without `--to`, the skills go to `~/.agents/skills`, a folder that several apps share.

</details>

## Use

**1. Open an empty folder in your app.** Your brand notes and drafts will be saved there.

**2. Say this once:**

```text
Set up my brand for social media.
```

It asks about your business and your voice. It saves the answers for every later post.

**3. Ask for what you need, in normal words.** The right skill starts by itself.

<p>
<picture>
  <source media="(prefers-reduced-motion: reduce) and (max-width: 600px)" srcset="docs/still/how-it-works-phone.svg">
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/still/how-it-works.svg">
  <source media="(max-width: 600px)" srcset="docs/how-it-works-phone.svg">
  <img src="docs/how-it-works.svg" alt="An example chat. You ask for a LinkedIn post about a bakery website. The skill asks what changed for the owner, writes the post with your answer, checks length, facts and voice, and waits for your yes." width="100%">
</picture>
</p>

### What you can say

| You want | Say |
|---|---|
| A post | "Write a LinkedIn post about the job we finished last week." |
| Something to write about | "I have no ideas. Interview me about my work." |
| One text for every network | "Turn this article into posts for all my networks." |
| Slides | "Make a carousel from these five tips." |
| A video | "Cut the pauses from this recording and add subtitles." |
| A better text | "This sounds stiff. Make it sound like me." |
| A plan | "Plan two posts a week for January." |
| An answer | "Help me reply to this bad review." |

To choose a skill yourself, type `$social-post-writer` in Codex or `/social-post-writer` in Antigravity and Claude Code.

## What you get

<p>
<picture>
  <source media="(prefers-reduced-motion: reduce) and (max-width: 600px)" srcset="docs/still/one-story-phone.svg">
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/still/one-story.svg">
  <source media="(max-width: 600px)" srcset="docs/one-story-phone.svg">
  <img src="docs/one-story.svg" alt="One true story becomes four different posts: a LinkedIn post, a thread for X and Threads, slides for Instagram, and a vertical video with subtitles." width="100%">
</picture>
</p>

| Without the skills | With the skills |
|---|---|
| Sounds like an advert | Sounds like you, because it learned from your own texts |
| Makes up numbers and stories | Uses your facts, and asks when one is missing |
| Guesses the length | Counts as each network does |
| One text pasted everywhere | A different post for each network |
| Text only | Also finished slides, videos, subtitles and reminders |

These slides came out of the kit, made from [a short text file](examples/slides.md):

![Four finished slides, one of them in Urdu and written from right to left](docs/example-slides.png)

## All 26 skills

<details open>
<summary><b>Know the brand</b> (3)</summary>

| Skill | What it does |
|---|---|
| `social-brand-setup` | Learns who you are, how you sound and what you may claim |
| `social-story-bank` | Interviews you and keeps your true stories and numbers |
| `social-style-learner` | Turns your corrections into rules, only after your yes |

</details>

<details>
<summary><b>Plan</b> (4)</summary>

| Skill | What it does |
|---|---|
| `social-idea-finder` | Finds ideas in your own work, not in a generic list |
| `social-content-calendar` | A plan you can keep, with reminders for your phone |
| `social-campaign-planner` | Launches, sales and events from start to end |
| `social-competitor-review` | Shows what nobody in your field covers |

</details>

<details>
<summary><b>Create</b> (8)</summary>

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

</details>

<details>
<summary><b>Improve and check</b> (3)</summary>

| Skill | What it does |
|---|---|
| `social-human-editor` | Makes stiff text sound like you, and compares the facts before and after |
| `social-second-opinion` | A strict review by a judge who did not write it |
| `social-post-checker` | The last look: length, facts, labels, privacy |

</details>

<details>
<summary><b>Publish and answer</b> (4)</summary>

| Skill | What it does |
|---|---|
| `social-post-publisher` | Publishes after your yes, or prepares a copy kit |
| `social-reply-writer` | Replies to comments, reviews and messages |
| `social-conversation-tracker` | Remembers who still waits for an answer |
| `social-crisis-helper` | What to do in the first hour when something goes wrong |

</details>

<details>
<summary><b>Learn and grow</b> (4)</summary>

| Skill | What it does |
|---|---|
| `social-results-review` | What to repeat, change or stop, from your own numbers |
| `social-audience-review` | Whether the right people react |
| `social-profile-review` | A clear bio and business page |
| `social-team-program` | Helps a team post in their own voices |

</details>

## Where it can publish

Nothing goes out before you have seen the final text and said yes.

| Network | How |
|---|---|
| Bluesky, Mastodon, Telegram | Directly, through their own free interface |
| X, Threads | Opens the network with your text filled in, and you press the button |
| LinkedIn, Instagram, Facebook, TikTok, YouTube, Pinterest, Google Business | A kit ready to copy: text, pictures, alt text, order of clicks |

<details>
<summary><b>Why not all of them directly?</b></summary>

X charges for each post sent through its interface. TikTok does not accept tools made only for your own accounts. The others want an app that you register with them, often with a review. Paid services do that for a fee. This kit stays free and tells you so.

</details>

<details>
<summary><b>What makes it careful</b></summary>

- **Your yes is tied to the exact text.** The preview gives a code. Change one letter, the picture, the account or the time, and the code stops working.
- **Never twice.** If the connection breaks while sending, the kit says that the post may be public, and does not send it again.
- **Facts are compared.** After an edit, a tool lists every number, name, link and "not" that disappeared or appeared.
- **Limits with a source.** Every number in [`shared/platforms.json`](shared/platforms.json) names its page, the date it was checked, and whether that page is official.
- **No magic promises.** Nobody can promise reach, or that a text passes a detector. The style tool only shows where a draft differs from your own writing.

</details>

## Help

<details>
<summary><b>My app does not see the skills</b></summary>

Restart it first. In Codex, type `/skills` to see the list. Claude Code and the Antigravity IDE have their own folders: open "Which folder does my app use?" [above](#install).

</details>

<details>
<summary><b>The terminal says that Python was not found</b></summary>

Install it from [python.org](https://www.python.org/downloads/), close the terminal and open it again. On Windows, write `py` instead of `python3`.

</details>

<details>
<summary><b>Do I need anything for slides and videos?</b></summary>

PNG and PDF slides need Chrome, Edge, Brave or Chromium. Videos need [ffmpeg](https://ffmpeg.org), which is free. Without Python, the skills still write, plan and review.

</details>

<details>
<summary><b>How do I update or remove them?</b></summary>

Download the new version, open a terminal in its folder and run `python3 install.py --update`. To take the skills out again, run `python3 install.py --remove`. If you installed with `--to`, add the same `--to` again.

Everything about you is saved in a `social/` folder in your own project, never inside the skills, so an update cannot delete it. If that project is public, add `social/` to its `.gitignore`.

</details>

<details>
<summary><b>Can I use the tools without an app?</b></summary>

Yes, from a terminal:

```bash
python3 shared/check_post.py linkedin x bluesky post.txt     # length, tags, links
python3 shared/check_post.py x post.txt --split              # cut into a thread
python3 shared/style_check.py check post.txt --voice my-texts/
python3 shared/style_check.py facts before.txt after.txt
python3 skills/social-carousel-writer/scripts/make_slides.py examples/slides.md -o slides.html --pdf slides.pdf
python3 skills/social-video-maker/scripts/video_kit.py tighten raw.mp4 -o short.mp4
```

</details>

**Good to know**

- Direct publishing and reading of public posts are tested against stand-ins, not yet with every live network. Start with a test account.
- The list of stock phrases is in English. Everything else works in any language.
- Read every text before it goes out. The words still come from your app.
- Networks change their limits. If you find a wrong one, [open an issue](https://github.com/Shahrukhalid/socialmedia-skills/issues) with a link to the page that shows it.
- Want an app that schedules and publishes for you? See [STARK AI](https://github.com/Shahrukhalid/stark-ai), free and self-hosted.

MIT licence. Made by [Shahrukh Khalid](https://github.com/Shahrukhalid).
