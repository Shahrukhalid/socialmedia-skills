---
name: social-post-publisher
description: Publish an approved post for free. Bluesky, Mastodon and Telegram directly, X and Threads with the text filled in, a copy kit for all others. Only after the person has seen the final text.
license: MIT
metadata:
  version: "0.2.0"
---

# Social post publisher

No paid posting service is needed. Read `references/house-rules.md`: nothing goes out without a clear yes.

## Which way

| Network | How | What it needs |
|---|---|---|
| Bluesky, Mastodon, Telegram | the script publishes | a key the owner sets in their own terminal |
| X, Threads | the script prints a link that opens the network with the text filled in | being signed in |
| All others | a kit to copy and paste | nothing |

If the person has another posting tool connected to this app, use that when they ask for it, with the same rules.

## Publish with the script

1. **Preview.** This sends nothing:

   ```bash
   python3 scripts/publish_post.py bluesky social/drafts/post.txt --image photo.jpg --alt "What the photo shows"
   ```

2. **Show the preview to the person**: text, picture, account, time. Ask for a yes.
3. **Publish with the code** from the preview:

   ```bash
   python3 scripts/publish_post.py bluesky social/drafts/post.txt --image photo.jpg --alt "What the photo shows" --send CODE
   ```

   Never run the preview and the sending in one go. The code changes when the text, picture, account or time changes: then show the new preview and ask again.
4. **Report** the address it prints. Published posts are listed in `social/results/published.jsonl`.

The script publishes one post at a time. For a thread, publish the first part, then let the person add the others as replies. On Bluesky, links, hashtags and full names like @name.example can be tapped.

Mastodon can publish later by itself: `--at 2027-01-31T18:30:00+05:00`.

## When it goes wrong
- **"Not connected"**: name the missing settings and where to get them: an app password in the Bluesky settings, an access token under Development in the Mastodon settings, a bot from @BotFather in Telegram that is an admin of the channel. The owner sets them in their terminal. Never ask for them in the chat.
- **"Not published"**: the network refused. Nothing is public. Fix the reason and start again with the preview.
- **"Unclear"**: the connection broke while sending. The post may be public. Do not try again. Ask the owner to look at the account.

## The kit for the other networks
Make `social/drafts/<name>/` with one text file per network, the pictures or video, the alt text, and a `README.md` with the order of clicks: open, paste, add the picture, set the advertising or generated-content switch if needed, publish. Offer reminders for the planned times with social-content-calendar.
