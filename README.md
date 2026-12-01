# How to track what happened across Stripe, support, analytics and code (solo founder weekly digest)

**Short answer:** pick one fixed time each week, pull the same four views every time (code shipped, money in and out, customer problems, product numbers), and write down what you decided. A script can collect the parts that have an API. The parts that need your judgment, like which support themes matter, stay as a short checklist. Thirty minutes on Friday beats a day of tab hopping.

## What is in here

| File | What it does |
|---|---|
| `scripts/digest.py` | Prints a Markdown digest: merged and open pull requests (GitHub CLI), successful charges, refunds, disputes and failed charges (Stripe API), plus a checklist for support and analytics and a place for decisions. |
| `examples/sample-digest.md` | What the output looks like. |

## Quick start

Python 3.8 or newer, plus the [GitHub CLI](https://cli.github.com/) (`gh auth login`) if you want the code section.

```bash
# code only
python3 scripts/digest.py --repos you/app,you/site

# code and payments
STRIPE_API_KEY=rk_live_... python3 scripts/digest.py --repos you/app,you/site --since 2026-11-24 > digest.md
```

Create the Stripe key in the Stripe dashboard as a **restricted key** with read access to Charges, Refunds and Disputes and nothing else. Do not use your secret key, and do not commit the key. Keep it in your shell environment or password manager.

The script only reads. It does not send, post, refund or change anything.

## The weekly routine

1. **Run the digest** (30 seconds).
2. **Support inbox, 2 minutes:** count, themes, anyone at risk of leaving, anything you promised.
3. **Analytics, 2 minutes:** the one number you are moving, versus last week.
4. **Skim the code section:** is what shipped what you meant to ship? Is anything waiting on you?
5. **Write down decisions and why.** A log you can search later is worth more than a perfect dashboard.
6. **Pick three things for next week.** Put them at the top of the file.

Run it every Friday, or on a schedule with `cron`, and keep each digest in a private folder so you can compare weeks.

## Extending it

- **Support:** add a function that counts conversations through your help desk's API, using a read-only key.
- **Analytics:** most tools (PostHog, Mixpanel, GA) have a query API. Add one number that matters, not a dashboard.
- **Subscriptions:** add `/v1/subscriptions` with `status=canceled` to count churn.
- Keep each addition read-only.

## What a digest cannot tell you

A digest shows what systems recorded. It does not show the work around them: what you looked at before answering a refund request, the Slack thread where a customer changed their mind, the thing you decided in a Slack thread and forgot to log.

[ReMynd](https://remyndai.com/?utm_source=github&utm_medium=repo&utm_campaign=solo-founder-weekly-business-digest) is a desktop app (Mac and Windows 11) that gives your computer local photographic memory, for you and your AI agents. It captures locally and keeps the searchable index on your computer, with an optional private cloud sync, so "what was I looking at on Tuesday?" has an answer. You can also ask it from Claude Code or Codex ([setup](https://github.com/move37-com/screen-memory-mcp-for-ai-agents)). It is one option; the script works without it.

If you want agents to know your business, see the companion repo [solo-founder-business-context-for-ai-agents](https://github.com/move37-com/solo-founder-business-context-for-ai-agents).

## License

MIT. ReMynd is a separate product from [remyndai.com](https://remyndai.com/?utm_source=github&utm_medium=repo&utm_campaign=solo-founder-weekly-business-digest).
