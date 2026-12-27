---
name: social-audience-review
description: Look at who reacts to posts and whether they are the readers a business wants, from lists the person exported. Counts returning people and shows gaps. Use for 'who engages with me', audience fit or follower quality.
license: MIT
metadata:
  version: "0.2.0"
---

# Social audience review

Many likes from the wrong people feel good and change nothing. Read `references/house-rules.md`.

## First ask
**"Describe the person you want to reach, in ten words."** Without an answer, count people but judge nobody. Never invent a target group, and never hand over a list of "prospects" that rests on your guess.

## Steps
1. **Get lists.** One table per post with names, and the headline or bio if the export has it. The person exports or types them. A column with the handle or profile address keeps two people with the same name apart. Do not collect lists from networks that forbid it. For public Bluesky and Mastodon replies: `python3 scripts/read_public.py ADDRESS --csv post1.csv`
2. **Count:**

   ```bash
   python3 scripts/who_engaged.py post1.csv post2.csv --fit "owner,founder,shop" --not "student,recruiter"
   ```

   Take the words for `--fit` from the person's own description. Headlines are short and often wrong, so read the result as "seems to", not "is".
3. **Read the comments of people who fit.** What do they ask? Which words do they use for the problem? These words belong in the next posts.
4. **Compare posts, not only people.** Which post brought the readers they want? Was it the one with the most likes?

## Report
```
Who reacts now, in one sentence, with numbers
Who is missing
The post that brought the right people, and what was different
Their questions, word for word
Next two posts to bring more of them
```

## Respect
Work with what people wrote in public under this account's posts. Do not look them up elsewhere, do not guess at sensitive things, and do not build a file about anybody. When the review is done, remind the person that these lists hold names, and suggest deleting them. Do not delete them yourself. Answer people because they wrote something, not because they are on a list.
