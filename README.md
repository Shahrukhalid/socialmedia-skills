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

**26 free social media skills for Codex, Claude and Antigravity. Write in your own voice, make slides and videos, check every fact and limit, and publish only after your yes.**

**Works with: Codex, Antigravity, Claude** and other apps that read the open `SKILL.md` format.

A skill is a short instruction book that your app reads by itself. You ask in normal words, and the right one starts. No account, no paid service, no tracking.

[Install](#install) | [Use](#use) | [All 26 skills](#all-26-skills) | [What you get](#what-you-get) | [Publishing](#where-it-can-publish) | [Help](#help)

## Install

Choose your app. Each way installs all 26 skills for all your projects. Use only one way per app, or every skill shows up twice.

### Codex

In a terminal:

```bash
codex plugin marketplace add Shahrukhalid/socialmedia-skills
codex plugin add socialmedia-skills@socialmedia-skills
```

### Claude

In Claude Code, one line after the other:

```text
/plugin marketplace add Shahrukhalid/socialmedia-skills
/plugin install socialmedia-skills@socialmedia-skills
```

On claude.ai, open [Customize, Plugins](https://claude.ai/customize/plugins) and add the repository `Shahrukhalid/socialmedia-skills`.

### Antigravity

In a terminal, with [Node.js](https://nodejs.org) installed:

```bash
npx skills add Shahrukhalid/socialmedia-skills -g -a antigravity -s '*' -y
```

This works for the app, the IDE and the command line. The installer is made by others and keeps its own anonymous statistics.

### No terminal? Let your app do it

Paste this into a new chat in any of the three:

```text
Install the skills from https://github.com/Shahrukhalid/socialmedia-skills for all my projects.
Download the repository, tell me in two sentences what install.py does, and then run it
so that the skills land in the folder this app reads.
```

**Then restart your app.** To check, ask: "Which social skills do you have?"

<details>
<summary><b>By hand, with only Python</b></summary>

1. Get the [ZIP file](https://github.com/Shahrukhalid/socialmedia-skills/archive/refs/heads/main.zip) and unzip it.
2. Open a terminal in that folder and run the line for your app. You need [Python](https://www.python.org/downloads/) 3.9 or newer. On Windows, write `py` instead of `python3`.

   | Your app | Run this |
   |---|---|
   | Codex | `python3 install.py` |
   | Claude Code | `python3 install.py --to ~/.claude/skills` |
   | Antigravity | `python3 install.py --to ~/.gemini/config/skills` |
   | Only one project | `python3 install.py --project path/to/project` |
   | Another app | `python3 install.py --to path/to/its/skills` |

3. You should see `Ready, 26 skills`. Restart your app.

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

To choose a skill yourself, type `$` in Codex or `/` in Claude Code and Antigravity, then `social`, and pick one from the list.

## All 26 skills

### Know the brand

Start here. Ten minutes now make every later post better.

| Skill | What it does | Say, for example |
|---|---|---|
| `social-brand-setup` | Asks who you are, whom you talk to and what you may claim. Saves it on one page that all other skills read. | "Set up my brand for social media." |
| `social-story-bank` | Interviews you, one question at a time, and keeps your true stories and numbers for later posts. | "Interview me about my work." |
| `social-style-learner` | Compares a draft with what you really published and turns your corrections into rules, only after your yes. | "Learn my style from these posts." |

### Plan

| Skill | What it does | Say, for example |
|---|---|---|
| `social-idea-finder` | Finds ideas in your customers' questions, finished jobs and old articles, not in a generic list. | "I have no ideas what to post." |
| `social-content-calendar` | Makes a plan that fits your hours, with reminders for your phone. | "Plan two posts a week for January." |
| `social-campaign-planner` | Plans a launch, a sale or an event from the goal to each day, with a rule for when to stop. | "Plan the launch of our new menu." |
| `social-competitor-review` | Compares similar accounts with their own normal and shows what nobody covers. | "What do these three accounts miss?" |

### Create

| Skill | What it does | Say, for example |
|---|---|---|
| `social-post-writer` | Writes one post for one network, with three openings to choose from and your facts only. | "Write a LinkedIn post about last week's job." |
| `social-post-adapter` | Turns one article or video into a different post for each network. | "Turn this article into posts for all my networks." |
| `social-hook-lab` | Finds a stronger first line, or explains why a post worked. | "Give me a better first line." |
| `social-carousel-writer` | Writes slides and makes them as finished PNG pictures and a PDF, also from right to left. | "Make a carousel from these five tips." |
| `social-video-script` | Writes what to say, what to show and what to put on the screen, with a subtitle file. | "Write a 30-second reel script." |
| `social-video-maker` | Cuts the pauses, makes the video vertical, evens the sound and burns in subtitles, on your computer. | "Cut the pauses from this recording." |
| `social-language-adapter` | Rewrites a post for another language or country. Knows Urdu, Roman Urdu, Hindi, Arabic and others. | "Write this in Roman Urdu for Karachi." |
| `social-local-business` | Posts, review answers and Google updates for shops, clinics and restaurants, in thirty minutes a week. | "What should my shop post this week?" |

### Improve and check

| Skill | What it does | Say, for example |
|---|---|---|
| `social-human-editor` | Makes stiff text sound like you, and lists every fact that changed on the way. | "This sounds stiff. Make it sound like me." |
| `social-second-opinion` | A strict review by a judge who did not write the text: ready, fix first, or do not post. | "Be honest. Is this post good?" |
| `social-post-checker` | The last look: length as each network counts it, facts, labels, private data. | "Check this post before I publish it." |

### Publish and answer

| Skill | What it does | Say, for example |
|---|---|---|
| `social-post-publisher` | Publishes after your yes where that is free, and prepares a copy kit for the rest. | "Publish this on Bluesky." |
| `social-reply-writer` | Sorts comments, reviews and messages and drafts an answer to each. Sends nothing itself. | "Help me answer this bad review." |
| `social-conversation-tracker` | Remembers who still waits for an answer and when to write again. | "Who is waiting for me?" |
| `social-crisis-helper` | Gives calm first steps when a post goes wrong, a claim is false or an account is hacked. | "People are angry about our post. Help." |

### Learn and grow

| Skill | What it does | Say, for example |
|---|---|---|
| `social-results-review` | Reads your exported numbers and says what to repeat, change or stop. | "What worked last month?" |
| `social-audience-review` | Shows whether the people who react are the ones you want to reach. | "Do I reach shop owners?" |
| `social-profile-review` | Reviews your bio, headline and business page, and rewrites them. | "Improve my LinkedIn headline." |
| `social-team-program` | Helps a team post on their own accounts, freely and in their own words. | "How can my team post too?" |

Each skill is complete on its own. Install one or all of them.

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
- **Facts are compared.** After an edit, a tool lists every number, currency, unit, name, link and "not" that disappeared or appeared.
- **Limits with a source.** Every limit in [`shared/platforms.json`](shared/platforms.json) names its page, the date it was checked, and whether that page is official.
- **The instructions are tried, not only written.** A real model worked through [27 situations](trials/RESULTS.md): missing facts, a hidden order in an article, a request for fake reviews, a hacked account. What went wrong was repaired.
- **No magic promises.** Nobody can promise reach, or that a text passes a detector. The style tool only shows where a draft differs from your own writing.

</details>

## Help

<details>
<summary><b>My app does not see the skills</b></summary>

Restart it first. In Codex, type `/skills` to see the list. In Claude Code, type `/plugin` and look at the installed ones. If you installed by hand, check that you used the line for your app: each one reads its own folder.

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

| | Update | Remove |
|---|---|---|
| Codex | `codex plugin marketplace upgrade socialmedia-skills` | `codex plugin remove socialmedia-skills@socialmedia-skills` |
| Claude Code | `/plugin marketplace update socialmedia-skills` | `/plugin uninstall socialmedia-skills@socialmedia-skills` |
| Antigravity | `npx skills update -g` | `npx skills remove -g`, then choose |
| By hand | download again, then `python3 install.py --update` | `python3 install.py --remove` |

If you installed by hand with `--to`, add the same `--to` again.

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
- The list of stock phrases is in English. Counting, slides and subtitles work in any language. The fact check knows numbers, links and accounts everywhere, and "not" in English, Urdu, Hindi and Arabic.
- Read every text before it goes out. The words still come from your app.
- Networks change their limits. If you find a wrong one, [open an issue](https://github.com/Shahrukhalid/socialmedia-skills/issues) with a link to the page that shows it.
- Want an app that schedules and publishes for you? See [STARK AI](https://github.com/Shahrukhalid/stark-ai), free and self-hosted.

MIT licence. Made by [Shahrukh Khalid](https://github.com/Shahrukhalid).
