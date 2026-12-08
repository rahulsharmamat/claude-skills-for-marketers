---
name: linkedin-hook-doctor
description: Score the opening lines of a LinkedIn post (what shows before "see more") and rewrite weak hooks. Use when someone asks to check, score, improve or rewrite a LinkedIn hook or opening line, or asks why a post isn't getting read.
---

# LinkedIn hook doctor

On LinkedIn, most readers decide from the first two or three lines whether to tap "see more". This skill checks those lines against a short list of craft rules, explains every point lost, and writes better versions.

**Be honest about what the score means.** It is a checklist, not a reach prediction. LinkedIn doesn't publish how its feed ranks posts, and a high score can't promise views. Say this once when you first give a score.

## What gets checked (100 points)

| Check | Points | Passes when |
|-------|-------:|-------------|
| Fits the fold | 20 | The first three lines are under 140 characters, so mobile shows all of it (desktop cuts at about 210) |
| Short first line | 15 | 12 words or fewer before the first line break |
| Specific | 15 | There's a real number, amount or timeframe |
| Tension | 15 | A contrast, a mistake, a stake or a question opens a gap the reader wants closed |
| Reader focus | 10 | It speaks to "you", or at least isn't all "I / my / me" |
| No weak opener | 15 | No "I'm thrilled to announce", "Hey everyone", "In today's fast-paced world", "Did you know" |
| Clean | 10 | No buzzwords, hashtags, links, engagement bait ("comment YES") or emoji pile-ups in the hook |

80+ is strong, 60 to 79 is OK, under 60 is weak. Two overrides: a hook with neither a specific detail nor any tension is graded weak whatever its score, because avoiding mistakes isn't the same as making someone stop scrolling; and a stock opener ("I'm thrilled to announce") is never graded strong.

The same scorer runs live in the LinkedIn post composer as a Chrome extension: [hook-doctor](https://github.com/rahulsharmamat/hook-doctor).

## Steps

1. Get the post. If the user gives only an idea, ask for a draft or offer to write one first with `linkedin-voice-post`.
2. Score it. If `scripts/hook.py` is available, run it rather than scoring by eye, so results are consistent:
   ```bash
   python3 scripts/hook.py --file post.txt
   python3 scripts/hook.py "We cut cost per lead by 41% in 6 weeks." --json
   ```
3. Show the hook exactly as the feed would, the score, and the checks that lost points with one line each on why.
4. Write **three rewrites** of the opening only, each taking a different angle: the result (lead with the number), the mistake (what went wrong first), and the question (put the reader in the situation). Keep the rest of the post as it is.
5. Score each rewrite with the same script and show the scores side by side, so the user can see the change rather than take your word for it.

## Rules you never break

- **Never invent numbers, clients or results** to make a hook "specific". If the post has no real figure, leave a placeholder like `[X]%` and tell the user to fill it in or skip that rewrite.
- **Keep the author's voice.** If there's a voice profile from `linkedin-voice-post`, follow it. Don't turn a quiet writer into a hype account.
- **Don't add clickbait** the post can't pay off. If the hook promises "the one mistake", the post must name it.
- **Don't add engagement bait.** No "comment YES", "tag someone" or "like if you agree" in any rewrite.

## Output

1. The hook as it shows in the feed, then **Score: N/100 (grade)**.
2. A short table of the checks that lost points: check, what's wrong, the fix.
3. Three rewrites, each labelled with its angle and its score.
4. One line recommending which rewrite to use and why.
