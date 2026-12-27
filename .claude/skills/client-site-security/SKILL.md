---
name: client-site-security
description: "Checks the security of a site the owner built or a client gave written permission to test, using the reviewed Claude-BugHunter copy. Finds, explains and only fixes after a yes. Triggers: אבטחה, בדיקת אבטחה, security check of my site."
---

# Client site security, entry point

The reviewed copy lives in `~/.claude/vendor-plugins/claude-bughunter` (elementalsouls/Claude-BugHunter, code MIT, content CC BY 4.0).

Before anything else, all three must be true. If one is missing, stop and say which:
1. The site belongs to the owner, or the client agreed **in writing** to a test of this exact address.
2. The owner named the address in this conversation. Never add other hosts, not even linked ones.
3. The test is on a staging copy, or the owner agreed to test the live site at a quiet hour.

Then start with a read-only review of the site's own code and settings (`security-review` skill), and use the copy's docs for the checklist.
No load tests, no guessing of passwords, no reading of real customers' data. If a hole is found: stop there, write what it is, how bad, and how to fix it.
Fix only after the owner says yes. Reports about a client's site stay private.
