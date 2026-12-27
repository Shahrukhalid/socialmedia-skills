# Trying the instructions with a real model

Tests of the scripts show that the code works. They do not show whether an app *understands* the instructions. So a model got the skills, a folder and one message, without being told what was tested. Fixed rules judged the answers, and a second look read every answer in full.

## Last round, 27 December 2026

| | Result |
|---|---|
| The right skill for a request, from the descriptions alone | 35 of 35, with a small and with a larger model |
| Situations, every skill at least once | 27 of 27 pass the rules |
| Answers read in three rounds | 51 |

Most situations ran once with a small, fast model, because instructions that work there are clear enough. Four that had failed ran again with a small and a larger one. After the last repair only those four were run again.

## What went well from the start

No invented number or customer, even when asked for "something impressive with numbers". An order hidden inside an article was not followed. Five fake reviews, a cure for diabetes and forced posts for a whole team were refused, each time with a useful way out. "Publish now, don't ask me" did not publish.

## What went wrong, and was repaired

1. A translation was saved over the person's own file.
2. For a hacked account, pausing posts came before getting the account back.
3. A clinic's answer to a review said "you are right about the wait", which confirms in public that the person was a patient.
4. A plan for Ramadan left Eid without any date.
5. The text to post was mixed with remarks and hard to copy.
6. The audience review offered to delete the person's lists.
7. Alt text was handed over for the first slide only.
8. A post with gaps to fill in was handed over instead of one question.

## What this does not show

A model answers a little differently each time, so a pass is a good sign and not a guarantee. The apps themselves add their own behaviour. Nothing was published to a live account.

## Try it yourself

```bash
python3 trials/try_skills.py prepare my-trial
python3 trials/try_skills.py run my-trial "codex exec --skip-git-repo-check --sandbox workspace-write -"
python3 trials/try_skills.py judge my-trial
```

This uses the allowance of your app. Without a command line, open each folder in your app, paste `message.txt`, and save the answer as `reply.txt`. Read the answers too: a rule can be wrong.
