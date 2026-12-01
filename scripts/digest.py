#!/usr/bin/env python3
"""Weekly business digest for a solo founder: code and payments, plus prompts for the rest.

Sections:
  1. Code:     merged and open pull requests, from the GitHub CLI (gh).
  2. Payments: successful charges, refunds and disputes, from the Stripe API.
  3. Support and analytics: checklist prompts you answer in two minutes.
  4. Decisions: a place to write down what you decided this week.

Usage:
  python3 digest.py --repos you/app,you/site [--since 2026-11-24]
  STRIPE_API_KEY=rk_live_... python3 digest.py --repos you/app

Use a RESTRICTED, read-only Stripe key (Charges, Refunds and Disputes: read).
Never commit a key. If STRIPE_API_KEY is not set, the payments section is skipped.
Prints Markdown to stdout. It sends nothing anywhere. Standard library only. Python 3.8+.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone

STRIPE_BASE = os.environ.get("STRIPE_API_BASE", "https://api.stripe.com")  # override only for testing against a mock


def gh_json(args):
    out = subprocess.run(["gh"] + args, capture_output=True, text=True)
    if out.returncode != 0:
        print(f"warning: gh {' '.join(args[:3])} failed: {out.stderr.strip()[:200]}", file=sys.stderr)
        return []
    return json.loads(out.stdout or "[]")


def code_section(repos, since):
    print("## Code\n")
    if not shutil.which("gh"):
        print("- GitHub CLI (`gh`) not found. Install it and run `gh auth login`.\n")
        return
    for repo in repos:
        merged = gh_json(["pr", "list", "--repo", repo, "--state", "merged",
                          "--search", f"merged:>={since}", "--limit", "100",
                          "--json", "title,url,number"])
        opened = gh_json(["pr", "list", "--repo", repo, "--state", "open", "--limit", "100",
                          "--json", "title,url,number,isDraft"])
        print(f"### {repo}\n")
        print(f"Merged since {since}: {len(merged)}")
        for pr in merged[:15]:
            print(f"- {pr['title']} ([#{pr['number']}]({pr['url']}))")
        if len(merged) > 15:
            print(f"- and {len(merged) - 15} more")
        ready = [p for p in opened if not p.get("isDraft")]
        print(f"\nOpen pull requests waiting: {len(ready)}")
        for pr in ready[:10]:
            print(f"- {pr['title']} ([#{pr['number']}]({pr['url']}))")
        print()


def stripe_list(path, key, params):
    items, starting_after = [], None
    while True:
        q = dict(params, limit=100)
        if starting_after:
            q["starting_after"] = starting_after
        url = f"{STRIPE_BASE}{path}?{urllib.parse.urlencode(q)}"
        req = urllib.request.Request(url, headers={"Authorization": f"Bearer {key}"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.load(resp)
        items.extend(data.get("data", []))
        if not data.get("has_more") or not data.get("data"):
            return items
        starting_after = data["data"][-1]["id"]


def money(cents_by_currency):
    return ", ".join(f"{v / 100:,.2f} {c.upper()}" for c, v in sorted(cents_by_currency.items())) or "0"


def payments_section(since_ts):
    print("## Payments (Stripe)\n")
    key = os.environ.get("STRIPE_API_KEY")
    if not key:
        print("- Skipped: set STRIPE_API_KEY to a restricted read-only key to include this section.\n")
        return
    try:
        charges = stripe_list("/v1/charges", key, {"created[gte]": since_ts})
        refunds = stripe_list("/v1/refunds", key, {"created[gte]": since_ts})
        disputes = stripe_list("/v1/disputes", key, {"created[gte]": since_ts})
    except (urllib.error.URLError, urllib.error.HTTPError) as exc:
        print(f"- Stripe request failed: {exc}\n")
        return
    paid = defaultdict(int)
    n_paid = 0
    for c in charges:
        if c.get("paid") and c.get("status") == "succeeded":
            paid[c["currency"]] += c["amount"]
            n_paid += 1
    refunded = defaultdict(int)
    for r in refunds:
        refunded[r["currency"]] += r["amount"]
    print(f"- Successful charges: {n_paid} ({money(paid)})")
    print(f"- Refunds: {len(refunds)} ({money(refunded)})")
    print(f"- Disputes opened: {len(disputes)}")
    failed = sum(1 for c in charges if c.get("status") == "failed")
    print(f"- Failed charges: {failed}\n")


CHECKLIST = """## Support inbox (2 minutes, by hand)

- [ ] How many new conversations this week? How many are still open?
- [ ] Top three themes (bugs, how-to, billing, feature requests):
- [ ] Any customer who sounded close to leaving?
- [ ] Anything I promised and have not done?

## Analytics (2 minutes, by hand)

- [ ] New signups and activations vs last week:
- [ ] The one number I am trying to move this quarter, and where it is:
- [ ] One surprising chart:

## Decisions this week

Log each with the "why" (see the companion repo `solo-founder-business-context-for-ai-agents`).

- 

## Next week: the three things that matter

1. 
2. 
3. 
"""


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--repos", default="", help="comma-separated owner/name list")
    p.add_argument("--since", help="YYYY-MM-DD, default 7 days ago")
    a = p.parse_args()
    since = a.since or (date.today() - timedelta(days=7)).isoformat()
    since_ts = int(datetime.fromisoformat(since).replace(tzinfo=timezone.utc).timestamp())

    print(f"# Weekly business digest, since {since}\n")
    repos = [r.strip() for r in a.repos.split(",") if r.strip()]
    if repos:
        code_section(repos, since)
    payments_section(since_ts)
    print(CHECKLIST)


if __name__ == "__main__":
    main()
