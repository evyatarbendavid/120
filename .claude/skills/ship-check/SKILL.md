---
name: ship-check
description: "Run every time a project goes live (production deploy, push to the branch Vercel deploys, hand upload), before saying it is done. Two agents review it - one for security, one that uses the live site like a visitor. Triggers: העליתי לאוויר, תעלה לאוויר, דיפלוי, deploy, go live, publish a site or app."
---

# Ship check

The owner's standing request (2026-12-29): every time a project goes live, agents go over it and check that it is
secure and works well. Launching the two subagents below is therefore asked for; no need to ask again.

## When
After anything reaches production, before telling the owner it is done: a production deploy, a merge or push to the
branch Vercel deploys, a hand upload, or the owner saying they uploaded something. A preview link is not live.
On a later upload of the same project the agents focus on what changed, and still open the live site.

## Steps
1. Find what is really live (address and commit): `python3 ~/.claude/skills/site-watch/scripts/check.py`.
   Wait until the new deployment is ready and shows the commit you expect.
2. Launch both agents together, each with the address, the repository path and the live commit:
   - `AI-Generated Code Security Auditor` (or `Application Security Engineer`): read-only review of the code and
     settings at that commit, using the code checklist in `site-watch`. Findings with file and line.
   - `Evidence Collector`: opens the live site in a real browser, phone and desktop size; walks the main flows up to,
     not including, the step that creates a real booking, order, message or payment; console errors, broken links,
     broken layout, right-to-left Hebrew; screenshots.
   Tell both: change nothing, no load tests, no password guessing, no real customers' data, never print a secret.
3. Check each finding yourself before repeating it. Drop what does not hold.
4. Tell the owner, in their language and short: the verdict first (תקין / צריך תיקון), then problems worst first,
   then what was not checked. A site the session's network blocks was not checked: say so.
5. Fix only after the owner says yes, then deploy and check the fixed part again.

Two agents are enough; add more only if the owner asks. With no Agent tool, do both passes yourself and say so.
A client's site: anything beyond an ordinary visit needs the client's written consent (`client-site-security`).
