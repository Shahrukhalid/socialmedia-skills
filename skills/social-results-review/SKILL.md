---
name: social-results-review
description: Read exported social media numbers and say what to repeat, change or stop. Compares each post with the account's own median, by platform, format or weekday, and warns when there are too few posts to tell. Use for analytics, a monthly report, "why did this post do badly", or a CSV export from any social platform or scheduler.
license: MIT
metadata:
  version: "0.1.0"
---

# Social results review

Read `references/house-rules.md`. Compare the account with itself. Averages from the internet come from other accounts and prove nothing here.

## Steps
1. **Get the export.** A CSV with one row per post. Useful columns: date, platform, format, text, views or reach, likes, comments, shares, saves, clicks. Missing columns are fine.
2. **Run the script** on it:

   ```bash
   python3 scripts/review_results.py export.csv
   python3 scripts/review_results.py export.csv --metric clicks --by format
   ```

   It prints the median, the posts far above and below it, and the medians per group. It says "too few" when a group has fewer than five posts. If it cannot find a column, name it with `--metric`.
3. **Choose the number that matters** for the goal in `social/brand.md`. Views are not customers. If they want calls, ask how many calls came, even if the platform cannot say.
4. **Read the outliers.** Open the best three and the worst three posts. What did the best share that the worst did not: subject, opening, format, day, a share by somebody big?
5. **Offer reasons as guesses.** The numbers show that something happened, not why. For each guess, name the next post that would test it.
6. **Check what could fool you:** paid promotion, a holiday, a post that is only two days old, one post that lifts the whole average.

## Report
Keep it to one page in `social/results/`, named by month:

```
The answer in two sentences
Repeat:  what, with the posts that support it
Change:  what, and how we will know
Stop:    what
Unsure:  what needs more posts
Next:    two tests for the next weeks
```

Give the number of posts behind every statement. "Three of our four best posts" is honest. "Video works 75% better" from four posts is not.
