---
name: social-content-calendar
description: Plan a week or a month of social media posts that the person can really produce. Sets subjects, platforms, formats, dates and the raw material each post needs, and writes social/calendar.md. Use for a content plan, posting schedule, editorial calendar, campaign or launch plan on social media.
license: MIT
metadata:
  version: "0.1.0"
---

# Social content calendar

A plan fails when it asks for more than the person has: time, photos or news. So start from those. Read `references/house-rules.md`, and `social/brand.md` and `social/results/` if they exist.

## Steps
1. **Ask for the budget:** hours per week, who films or takes photos, which accounts are alive, and dates that cannot move.
2. **Collect what already exists:** articles, finished jobs, questions from customers, photos on the phone, events. Each item is worth one to three posts. Write down who owns it.
3. **Set the pace.** Count the posts their hours allow, then take away a fifth for replies and surprises. One account done well beats four neglected ones.
4. **Balance the reasons to post.** Every post has one job: help, show, ask, tell news, or sell. Keep selling to the minority, and never put two selling posts next to each other.
5. **Place the fixed dates first**, then fill in. Check weekdays and public holidays in the person's country. Do not guess religious dates that depend on the moon. Mark them "to be confirmed".
6. **Choose times from their own numbers** in `social/results/`. With none, pick times when the owner can answer comments, say that this is the reason, and review after about twenty posts.
7. **Leave gaps.** One open place a week for something that happens.

## Write social/calendar.md

| Date | Time and zone | Platform | Subject | Job | Material needed, and from whom | Status |
|---|---|---|---|---|---|---|

Status is one of: idea, waiting for material, draft, approved, published.

Under the table:
- the three posts that depend on something the person must send, with the date they must send it
- what gets dropped first if a week goes wrong

## Reminders on the phone
Offer this once the plan has a yes. It makes a calendar file that opens on any phone or computer, free and without an account:

```bash
python3 scripts/make_reminders.py social/calendar.md --zone Asia/Karachi -o social/reminders.ics
```

Write dates like 2027-01-31 and times like 18:30. Rows without both are named and left out. Windows often does not know zone names: give the shift instead, `--zone +05:00`. A shift does not follow summer time, so in countries that change their clocks make one file for each period.

## For a launch or campaign
Work back from the day. Before: the problem and who it hurts. On the day: what it is, what it costs, where to get it. After: first questions answered, first honest results. Keep one message through all of it.

Offer to write the first two posts with social-post-writer. Do not write the whole month unasked.
