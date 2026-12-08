# Claude Skills for Marketers

Ready-to-use [Claude skills](https://docs.anthropic.com/en/docs/agents-and-tools/agent-skills/overview) for the work marketing teams do every week: briefs, LinkedIn posts and hooks, content repurposing, SEO briefs, ad compliance checks, UTM link hygiene and a fully automated daily blog.

Built by [Rahul Sharma](https://github.com/rahulsharmamat), founder of [Instant Production](https://instantproduction.in) and co-founder & CMO of [Hireonix AI](https://hireonixai.com). These are the instructions I give Claude so it works like a trained member of my team instead of a blank chatbot.

## What's a skill?

A skill is a folder with a `SKILL.md` file: a short description that tells Claude *when* to use it, and step-by-step instructions that tell it *how*. Once installed, Claude picks the right skill on its own when your request matches. No code, no prompts to copy and paste each time.

## The skills

| Skill | Use it when you want to | What you get |
|-------|-------------------------|--------------|
| [campaign-brief](skills/campaign-brief/SKILL.md) | Plan a campaign from a rough idea | A one-page brief with objective, audience, message, channels and metrics |
| [linkedin-voice-post](skills/linkedin-voice-post/SKILL.md) | Write LinkedIn posts that sound like you | A voice profile from your past posts, then three drafts per idea |
| [content-repurposer](skills/content-repurposer/SKILL.md) | Get a week of content from one blog, video or podcast | LinkedIn, X, carousel, short-video scripts, newsletter and quote cards |
| [seo-content-brief](skills/seo-content-brief/SKILL.md) | Rank for a keyword and get cited by AI assistants | Intent, outline, questions to answer, internal links and schema |
| [daily-blog-autopilot](skills/daily-blog-autopilot/SKILL.md) | Publish a researched, on-brand blog post every day without touching it | A sourced 1,000+ word article and original banner, committed to your site's GitHub repo |
| [linkedin-hook-doctor](skills/linkedin-hook-doctor/SKILL.md) | Find out why a post isn't getting read past the first lines | A 100-point hook score with a reason for every lost point, plus three rewrites scored side by side (includes a tested Python scorer) |
| [utm-governor](skills/utm-governor/SKILL.md) | Build campaign links, or find out why GA4 shows traffic as "Unassigned" | Clean UTM links as a table and CSV, or an audit of existing links with fixes (includes a tested Python helper) |
| [india-ad-compliance-check](skills/india-ad-compliance-check/SKILL.md) | Check ads and influencer posts before they go live in India | A risk table with fixes and a clear verdict |

## How to install

**In the Claude app (claude.ai or desktop)**

1. Download this repo: **Code → Download ZIP**, then unzip it.
2. Zip the single skill folder you want, for example `skills/campaign-brief`.
3. In Claude, go to **Settings → Capabilities → Skills** and upload the zip.

**In Claude Code**

```bash
git clone https://github.com/rahulsharmamat/claude-skills-for-marketers.git
mkdir -p ~/.claude/skills
cp -r claude-skills-for-marketers/skills/* ~/.claude/skills/
```

Then ask Claude something like *"Write me a brief for our Diwali campaign"* and it will use the matching skill.

## Principles behind every skill

- **No invented facts.** Every skill tells Claude never to make up numbers, clients or quotes, and to leave a placeholder instead.
- **Ask once, then work.** Missing details are asked for in one message, not a long back-and-forth.
- **A human signs off.** Skills draft, check and suggest. You publish.
- **Regulated categories get flagged.** Health, finance, real estate and education copy always gets a recommendation for expert review.

## Contributing

Have a marketing skill that works? Open a pull request with a new folder under `skills/`, a `SKILL.md` that follows the same format, and a line in the table above.

## Licence

[MIT](LICENSE). Use them, change them, share them.
