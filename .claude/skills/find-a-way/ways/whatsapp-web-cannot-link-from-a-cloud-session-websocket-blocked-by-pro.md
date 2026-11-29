---
title: WhatsApp Web cannot link from a cloud session (WebSocket blocked by proxy)
tags: whatsapp, websocket, proxy, network, cloud, playwright
saved: 2026-11-29
---

# WhatsApp Web cannot link from a cloud session (WebSocket blocked by proxy)

## Problem
WhatsApp Web opens in cloud Playwright after allowing web.whatsapp.com, static.whatsapp.net, mmg.whatsapp.net, pps.whatsapp.net, but linking the device from the phone fails with 'Could not link device. Something went wrong'. Proxy status shows web.whatsapp.com:5222 ws_closed_mid_exchange (code 1006). /root/.ccr/README.md says WebSocket upgrades and non-443 ports are not supported through the proxy.

## Solution
Do not use the cloud browser for WhatsApp. Routes that avoid WebSockets: (1) owner exports the chat with media from the phone (WhatsApp > chat menu > More > Export chat > Include media) to Google Drive, then read it with the Google Drive connector and analyze videos with the watch skill; (2) run a LOCAL Claude Code session on the owner's computer with WhatsApp Web signed in in Chrome (Claude in Chrome extension); the owner scans the QR or enters the pairing code themselves.

## Tried first (did not work)
Cloud Playwright + QR (expires in about a minute, and cannot scan on the same phone); phone-number pairing code (accepted by page, phone link fails); no WhatsApp connector exists in the registry for personal chats; list_computer_folders was empty. Tunnels or relays to bypass the proxy are closed routes.

## How to check it worked
Proxy status recentRelayFailures lists ws_closed_mid_exchange for web.whatsapp.com.

## When this does not apply
Sending WhatsApp messages to customers through business APIs (Bird, Sent, Inkbox connectors).
