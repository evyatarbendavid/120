---
title: open-social-link: faster-whisper transcription crashes with av metadata_errors TypeError
tags: open-social-link, instagram, transcribe, faster-whisper, av, pip
saved: 2026-12-02
---

# open-social-link: faster-whisper transcription crashes with av metadata_errors TypeError

## Problem
open_link.py downloads the reel fine (yt-dlp, grid and audio.wav are created) but --transcribe fails: faster_whisper/audio.py decode_audio -> av.open(...): TypeError: open() got an unexpected keyword argument 'metadata_errors'. Cause: faster-whisper 1.2.1 with av 19.0.x (too new).

## Solution
pip install "av==16.1.0" (pip list should show av 16.1.0), then rerun: python3 ~/.claude/skills/open-social-link/scripts/open_link.py "<URL>" --out <DIR> --transcribe [--lang he]. The audio.wav from the failed run can be reused by rerunning the same command. For many links run them in parallel with xargs -P 4, one output folder per link. If a reel has only music, read the on-screen text from grid.jpg instead of the transcript.

## Tried first (did not work)
Whisper model download itself is fine (small is cached after the first run). Instagram /p/ photo posts return 'No video formats found' plus a login-wall page.txt: not fixable from a cloud session, ask the owner for a screenshot or the single reel link.

## How to check it worked
transcript.txt exists next to info.json and has timestamped lines.

## When this does not apply
Other transcription errors (model download blocked by the network allowlist, missing ffmpeg), or links that need a login.
