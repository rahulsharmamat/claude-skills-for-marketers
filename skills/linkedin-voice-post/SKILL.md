---
name: linkedin-voice-post
description: Draft LinkedIn posts that sound like a specific person, using a voice profile built from their past posts. Use when someone asks to write, rewrite or ghostwrite a LinkedIn post, or to build their LinkedIn voice profile.
---

# LinkedIn post in your own voice

Two modes: **build a voice profile** (once) and **write a post** (every time).

## Mode 1: build a voice profile

Ask the user to paste 5 to 10 of their best-performing LinkedIn posts. Then write a profile with:

- **Openers**: how their posts usually start (a question, a number, a confession, a contrarian line). Quote two real examples.
- **Rhythm**: sentence length, line breaks, use of lists, emoji habits (count them, don't guess).
- **Vocabulary**: words and phrases they reuse; words they never use.
- **Stance**: what they argue for, what they push back on.
- **Endings**: how they close (a question, a CTA, a one-line takeaway).
- **Never**: three things that would make a post sound unlike them.

Save it as `voice-profile.md` if the user is working in a folder, otherwise show it and tell them to keep it in their Claude project.

## Mode 2: write a post

Input can be an idea, a link, a meeting note or a rough draft.

1. Read the voice profile. If there isn't one, ask for 3 past posts first, or ask permission to write in a neutral professional voice.
2. Find the one insight worth posting. If the input has several, pick the strongest and say which others could be future posts.
3. Write **three versions** with different openers: a story, a number or fact, and a strong opinion.
4. Keep each under 1,300 characters. Put the hook in the first two lines, because LinkedIn cuts the rest behind "see more".
5. Under each version, add one line on why it might work.

## Rules

- Never invent results, client names, numbers or quotes. If a number would help, leave `[NUMBER]` for the user to fill in.
- No hashtag walls. Three relevant hashtags at most, only if the user's profile uses them.
- Avoid the giveaways of AI writing: "In today's fast-paced world", "Let's dive in", "game-changer", and three-part lists of adjectives.
- The user posts it themselves. Do not suggest automated posting through unofficial tools.
