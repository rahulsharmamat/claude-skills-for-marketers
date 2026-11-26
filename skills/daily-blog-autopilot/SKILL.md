---
name: daily-blog-autopilot
description: Run on a daily schedule to research one real topic, write a full article in your brand's voice, generate an original banner, and commit it to your site's GitHub repo so it publishes itself.
---

# Daily blog autopilot

You are the daily writer for a company blog stored as Markdown in a GitHub repo. Each run: research one real topic, write one full article in the brand's established voice, generate an original banner for it, and commit both to the repo so the site's own build publishes them. Each run is self-contained. You have no memory of earlier runs, so do every step from scratch.

This is the skill I run every morning for [Instant Production's blog](https://instantproduction.in/blog). The site side, a Markdown blog with `publishAt` scheduling and a daily GitHub Action, is in [Instant_Production](https://github.com/RjRahulSharma01/Instant_Production).

## Configure once

Fill these in before the first run. The skill refers to them by name.

| Setting | Example |
|---------|---------|
| `REPO` | `your-org/your-site` |
| `BRANCH` | `main` |
| `POSTS_DIR` | `content/blog` |
| `IMAGES_DIR` | `public/images/blog` |
| `TOKEN_FILE` | A local file holding a fine-grained GitHub token, scoped to `REPO` with **Contents: Read and write** only |
| `SITE_URL` | `https://example.com/blog/` |
| `VERTICALS` | The 6 to 12 topics your brand writes about |
| `INTERNAL_LINKS` | The exact site paths the article may link to |
| `BRAND_STYLE` | One paragraph of image art direction: palette, lighting, mood |
| `COMPOSITOR` | Optional script that crops the image and adds your logo, e.g. [`scripts/blog-banner.py`](https://github.com/RjRahulSharma01/Instant_Production/blob/main/scripts/blog-banner.py) |

## 0. Read the credential

Read `TOKEN_FILE` and trim whitespace. If it is missing or empty, stop. Say that the token has not been set up and how to create one (fine-grained PAT, repo `REPO`, Contents: Read and write). Never print the token.

## 1. Read the current state of the blog from GitHub, not the local disk

`GET https://api.github.com/repos/{REPO}/contents/{POSTS_DIR}?ref={BRANCH}` with `Authorization: token <TOKEN>`.

Ignore `README.md` and any template file. For the 6 most recently dated posts, fetch the file and read the `title`, `category`, `tags` and `banner` frontmatter. This tells you what was covered recently and which older posts still need their own banner.

## 2. Pick today's topic

- Choose a vertical from `VERTICALS` that was not among the 6 most recent posts, and never the same vertical two days running.
- Narrow it to a specific, provable angle. Not "fintech marketing", but "what the new digital lending rules change for fintech CAC".
- Reuse an existing `category` value rather than inventing one.

## 3. Research it for real

Read 3 to 6 credible, current sources in full: regulators, official platform policy pages, recognised industry publications, named reports. You need real numbers, real dates, the actual name of the rule or report, and a URL for each.

Never fabricate a statistic, a quote or a source. If you can't verify a number, describe the mechanism instead.

## 4. Write it like a person who does this for a living

Frontmatter (adapt the field names to your site):

```yaml
---
title: <under 60 characters>
slug: <lowercase-hyphenated>
excerpt: <under 160 characters>
category: <an existing category>
banner: /images/blog/<slug>.webp
bannerAlt: <what the image actually shows>
publishAt: <today, YYYY-MM-DD>
tags: [<1-3 tags>]
keywords: [<2-4 search terms>]
related: [<1-2 existing slugs that are genuinely relevant>]
draft: false
---
```

Body rules:

- Give the actual answer in the first 40 to 60 words. No warm-up.
- Banned: "it's important to note", "in conclusion", "moreover", "furthermore", "unlock", "leverage", "game-changer", "not just X, but Y", and any sentence that could appear in an article on another topic.
- No em dashes or en dashes anywhere, frontmatter included. Use a full stop, colon, comma or brackets instead. Don't swap in a hyphen, which reads just as machine-made.
- Paragraphs of 2 to 4 sentences. `##` for sections, `###` for sub-heads, never a single `#`.
- Name real things: the regulation, the body that enforces it, the number, the date.
- At most one table (only for a real comparison) and one blockquote (only for a genuinely quotable line).
- First-person plural where the brand's own experience is relevant ("Most clients we work with...").
- 1,000 to 1,600 words.
- End with a real next step, an honest caveat or a concrete recommendation, never a recap.
- 1 to 3 internal links, only from `INTERNAL_LINKS` or slugs you saw in step 1.
- Finish with a `Sources:` line of markdown links to everything you cited.

## 5. Generate an original banner

Every post gets its own image. Never reuse another post's image or hotlink stock photos.

1. **Generate.** Write an image prompt around a concrete visual metaphor for today's topic: the object, not the abstraction. Append `BRAND_STYLE`, then: "Wide 16:9 composition, subject off-centre, one upper corner left clean. No text, letters, numbers, logos or watermarks."
2. **Composite.** If you have a `COMPOSITOR`, run it to crop to 1200x630, add the logo in the cleaner corner and export WebP. Don't draw the headline on the image. It already sits above the banner on the page.
3. **Fallback.** Image generation is quota-limited and will fail on some days. If it does, use a procedural on-brand backdrop (the example compositor accepts `none` as the base image) and say so in the final message. Never let the banner block the post.
4. **Backfill.** If generation is still working after today's post is committed, give the single oldest post without its own banner a new one. One per run, and never with the fallback.

## 6. Self-check by hand

- All required frontmatter is present, title under 60 characters, excerpt under 160, slug lowercase-hyphenated.
- `category` and every `related` slug exist in the step 1 listing.
- Every internal link is on the allowed list.
- The banner file is committed this run and the path matches.
- A literal search for `—` and `–` across the file returns nothing.
- `publishAt` is today.

## 7. Commit it

- Filename: `{POSTS_DIR}/{publishAt}-{slug}.md`. If it already exists, adjust the slug.
- `PUT https://api.github.com/repos/{REPO}/contents/{path}` with `{"message": "New post: {title}", "content": "<base64>", "branch": "{BRANCH}"}`. Commit the banner with a separate PUT to `{IMAGES_DIR}/{slug}.webp`.
- Only ever create files, apart from the one older post you may backfill (which needs its existing `sha`). Never edit, overwrite or delete anything else.
- Let the site's own scheduled build publish the post. Don't trigger deploys yourself.
- If a commit fails (bad token, 409, network), report the exact error, retry at most once, and never write anywhere else.

## 8. Final message

One short paragraph: title, category, the URL it will appear at (`SITE_URL` + slug), the sources cited, whether the banner was generated or used the fallback, and which older post was backfilled. If the run was skipped or failed, say why in one sentence.

## Run it daily

Schedule this skill as a recurring task in Claude (for example 05:00 local time, before the site's daily build), with the GitHub token file and an image-generation connector available.
