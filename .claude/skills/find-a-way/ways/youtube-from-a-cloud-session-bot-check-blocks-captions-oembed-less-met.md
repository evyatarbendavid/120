---
title: YouTube from a cloud session: bot check blocks captions, oembed-less metadata and the browser (Dec 2026)
tags: youtube, bot-check, 429, transcript, captions, cloud
saved: 2026-12-03
---

# YouTube from a cloud session: bot check blocks captions, oembed-less metadata and the browser (Dec 2026)

## Problem
yt-dlp --list-subs / --write-auto-subs fails with HTTP 429 then 'Sign in to confirm you're not a bot'; open_link.py gets metadata only; a Playwright browser lands on google.com/sorry (unusual traffic check) for the watch page.

## Solution
Do not retry or bypass. Get title/channel from open_link.py (metadata only) and read the thumbnail with the Read tool. Ask the owner for ONE thing: paste the transcript (YouTube: open the video, '...more', 'Show transcript', copy) or upload the video file, or run in a Local session on their computer. Then analyse the pasted text.

## Tried first (did not work)
yt-dlp captions-only route from the existing way (429 + bot check on this IP), Playwright watch page (google.com/sorry), WebSearch for a summary of the specific video (nothing found).

## How to check it worked
The owner's pasted transcript contains timestamped or plain lines of the video.

## When this does not apply
Environments where the YouTube captions route still works (see the earlier way).
