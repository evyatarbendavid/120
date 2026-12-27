---
name: claude-seo
description: "Full SEO suite (AgriciDaniel/claude-seo) with 30 sub-skills and its own audit scripts - technical, local, maps, schema, content, GEO, e-commerce. Use for a deep SEO audit or plan for a site the owner built or a client approved. Triggers: SEO, קידום אורגני, גוגל."
---

# Claude SEO, entry point

The reviewed copy of the plugin lives in `~/.claude/vendor-plugins/claude-seo` (copied by the setup script, **without its hooks**).
If it is missing: `cp -r <120 checkout>/plugins/claude-seo ~/.claude/vendor-plugins/`.

1. Read `~/.claude/vendor-plugins/claude-seo/skills/seo/SKILL.md`. It is the hub: it maps the request to one of the `seo-*` folders beside it. Read that one next.
2. Wherever a file says `${CLAUDE_PLUGIN_ROOT}`, use `~/.claude/vendor-plugins/claude-seo`.
3. For a light check the smaller skills `seo`, `seo-audit`, `ai-seo`, `cro` are enough. Use this suite for a full site.

Limits: Search Console, Analytics and DataForSEO steps need the owner's own account or a paid key. Skip them, say so, and never ask for a key in chat.
Do not register the plugin's hooks: the owner has not approved any hook.
