---
name: own-first
description: "Use BEFORE building a system or choosing a paid/external tool or service (booking, bot, form, scraper, video, calculator, site parts): search the owner's catalog of things they already built and reuse it; when the owner says \"build it yourself\" and it is built, save it to the catalog so every session knows."
---

# own-first: reuse what the owner already built

The owner's builds are listed in a private catalog (`catalog/INDEX.md` in their private repo `evyatarbendavid/99`),
one line per item: what it does, where it is, what paid or external thing it replaces, tags, date, status.
The goal: spend fewer tokens and no money by taking something that already works, instead of re-building it or
renting a service.

## Before you build or buy
1. Search: `python3 <this skill>/scripts/catalog.py search <2-3 English or Hebrew words>`.
   Try the thing itself and the paid tool it would replace (for example `booking`, `whatsapp bot`, `calculator`).
2. Match found: open the `where` path (clone or read the repo with `gh api repos/<owner>/<repo>/contents/<path>`,
   or `add_repo` it), reuse or adapt it, and tell the owner what you reused. Check `status` first.
3. No match: carry on as usual (skill-router, find-a-way). Prefer free and self-hosted over paid.

## After you build something new
When the owner asked you to build it yourself instead of using an external or paid thing, or you built a reusable
system, add it once it works (not before):

`python3 <this skill>/scripts/catalog.py add --slug short-name --does "what it does" --where "repo/path or live URL" --replaces "the paid or external thing" --tags a,b --status "working"`

Then commit your code in its own repo as usual. One line, no more.

## Rules
- The catalog is private and must stay clean: no secrets, tokens, customer names or data, phone numbers, emails or
  personal details. `add` refuses text that looks like one. Public repo 120 holds only this skill, never the data.
- Never delete or rewrite a catalog line; to correct one, tell the owner.
- Do not install hooks to automate this; the standing instruction in `~/.claude/CLAUDE.md` is enough.
- Writing goes to branch `claude/session-data-management-2aem9s` of the owner's repo `99` through `git push` (the proxy refuses `gh api` writes; `add` finds or clones a checkout itself; if the repo is not attached, `add_repo` it with push access). If git
  is missing or refused, say so and give the owner the line to add.
