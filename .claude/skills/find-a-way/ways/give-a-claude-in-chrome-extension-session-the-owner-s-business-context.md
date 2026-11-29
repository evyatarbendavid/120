---
title: Give a Claude-in-Chrome extension session the owner's business context
tags: claude-in-chrome, whatsapp, extension, context, prompt
saved: 2026-11-29
---

# Give a Claude-in-Chrome extension session the owner's business context

## Problem
A Claude session running in the Chrome extension side panel cannot read the owner's cloud sessions, repos or brain files, so it does not know the business and cannot answer customers on WhatsApp Web.

## Solution
Build one self-contained prompt from the owner's business notes (offer, current prices, tone, escalation rules, things never to reveal, sample links that returned 200) and give it to the owner in a code block plus a private artifact page with a copy button. The owner pastes it into the extension chat on the open WhatsApp Web tab. The extension then drafts replies and sends only after the owner types an approval word. Keep personal details (name, age, phone, address) out of it. To update, edit the prompt and republish the artifact, or tell the session 'add to knowledge: ...'.

## How to check it worked
The extension session answers 'ready' and lists unread chats without sending anything.

## When this does not apply
Cloud sessions, which cannot drive the owner's browser; linking WhatsApp as a new device from the cloud is refused by WhatsApp and is not attempted.
