---
name: site-watch
description: Check that the owner's live sites are safe and up, once or on a schedule - Vercel projects, security headers, secret-looking settings, last-hour error logs, leaked keys in code history, vulnerable libraries, and a code checklist. Use for "האתרים שלי בטוחים?", אבטחה, ניטור, daily or weekly site checks.
---

# Site watch

Written for this repository. Read-only. It checks only sites in the owner's own Vercel account.

## Run

Daily (about a minute):

    python3 ~/.claude/skills/site-watch/scripts/check.py

Weekly: first attach every repository the daily run lists (`add_repo`, read access) and clone each to
`/home/user/<name>`, then:

    python3 ~/.claude/skills/site-watch/scripts/check.py --code /home/user

## Weekly code review (the script cannot do this)

Review what changed since the last report, on the commit that is actually live (the script prints it; it is
often not the default branch):

- Every admin action and admin page checks the login itself.
- A customer sign-in proves who the person is. A phone number alone must never open their bookings.
- API routes need a token or a signature; webhooks verify it.
- A public database key (Supabase and the like) means every table needs row level security.
- No secret in `NEXT_PUBLIC_*` / `VITE_*`; sign-ups and login attempts are rate limited.
- A static deployment serves every file in its folder: server code and notes belong in `.vercelignore`.
- Address-bar input never reaches `innerHTML` or an attribute unescaped.

## Rules

- Report in the owner's language, worst first: what it is, what someone could do with it, how to fix it,
  and what was not checked.
- Fix, deploy or change a setting only after the owner says yes. Then check the live commit again.
- Never print a secret, a token or a customer's details. Keep reports in a private place, never in a public repo.
- One ordinary page load per site. No load tests, password guessing, or probing for hidden paths.
  A site that belongs to a client needs their written consent for anything beyond that (`client-site-security`).

## Good to know

- The Vercel connector can show zero projects even though the account has them. The script uses the API token
  saved on the environment instead (network secret for `api.vercel.com`).
- A free (Hobby) plan keeps runtime logs for about one hour, so a daily run sees only the last hour of logs.
- "NOT CHECKED (network)" means the session may not open that host: add it under the environment's allowed hosts.
- Official extras: `/security-review` in a project, and the `claude-security` plugin for a deeper scan.
