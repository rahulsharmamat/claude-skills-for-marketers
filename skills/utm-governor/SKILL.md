---
name: utm-governor
description: Build campaign links with clean, consistent UTM parameters, or audit an existing list of tracked links for the mistakes that break GA4 reporting. Use when someone asks for UTM links, tracking links, campaign URLs, or why their traffic shows up as "(not set)" or "Unassigned".
---

# UTM governor

Messy UTMs are the most common reason marketing reports don't add up. `Facebook`, `facebook` and `fb` show up as three different sources. A medium of `Social` lands in GA4's "Unassigned" channel, and a UTM on an internal link wipes out where the visitor really came from. This skill builds links that follow one convention and catches the mistakes before they reach a report.

## Two modes

**Build**: the user gives a landing page plus the campaign details, and you return ready-to-use links.
**Audit**: the user pastes or uploads existing tracked links, and you return each problem with its fix.

## The convention

Apply these to every value unless the user's team already has a written convention. If they do, follow theirs.

1. **Lowercase everything.** GA4 treats `Email` and `email` as different values.
2. **Hyphens, not spaces or underscores.** Write `diwali-sale-2026`, never `Diwali Sale 2026` or `diwali_sale_2026`.
3. **`utm_source`** is *where* the click came from: `google`, `facebook`, `instagram`, `linkedin`, `newsletter`, `partner-name`. Use one spelling per platform.
4. **`utm_medium`** is *what kind* of traffic it is. Use values GA4's default channel grouping recognises, so traffic lands in the right channel instead of "Unassigned":
   - `cpc` for paid search and paid social clicks
   - `email` for email
   - `social` for organic social posts
   - `display` for banners
   - `affiliate` for affiliate links
   - `referral` for partner sites
   Check GA4's [default channel group rules](https://support.google.com/analytics/answer/9756891) before inventing any other medium.
5. **`utm_campaign`** names the initiative and is shared by every link in it: `{initiative}-{yyyy-mm}`, for example `diwali-sale-2026-10`.
6. **`utm_content`** tells creatives or placements apart: `carousel-v2`, `header-cta`, `video-15s`.
7. **`utm_term`** holds the paid keyword or audience, if any.
8. **`utm_id`** is optional: add it when the user has an ad-platform campaign ID to join cost data in GA4.

## Rules you never break

- **Never add UTMs to internal links** (one page of the user's own site to another). They overwrite the visitor's real source and make internal clicks look like new campaigns.
- **Don't overwrite existing query parameters.** Keep what's already in the URL and append the UTMs, and keep any `#fragment` at the end.
- **Don't put personal data in UTMs** (names, emails, phone numbers). URLs end up in analytics tools, logs and screenshots.
- **Paid platforms with auto-tagging** (Google Ads `gclid`, Microsoft Ads `msclkid`) usually don't need manual UTMs. Say so, rather than silently adding them.

## Build output

1. A table with one row per link: placement, source, medium, campaign, content, and the final URL.
2. The same rows as CSV, so they can go straight into a sheet.
3. One line naming the convention used, so the team can reuse it.

If `scripts/utm.py` is available, use it to build and validate the links instead of assembling them by hand:

```bash
python3 scripts/utm.py build "https://example.com/offer?ref=x" --source linkedin --medium social --campaign diwali-sale-2026-10 --content carousel-v2
python3 scripts/utm.py audit links.txt
```

## Audit output

A table with one row per problem: the link, what's wrong, why it matters for reporting, and the corrected link. Then a short summary: how many links were checked, how many are clean, and the three most common mistakes. Group duplicates instead of repeating the same finding.

Problems to look for: uppercase or spaces in values, a missing source, medium or campaign, a medium GA4 won't recognise, several spellings of the same source, UTMs on internal links, personal data in values, broken or doubled `?`, and UTMs placed after a `#`.
