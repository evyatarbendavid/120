---
title: Natural Hebrew voice-over (TTS) for free inside a cloud session, no paid voice service
tags: tts, hebrew, narration, voiceover, voxcpm, torch, video
saved: 2026-12-27
---

# Natural Hebrew voice-over (TTS) for free inside a cloud session, no paid voice service

## Problem
Need human-sounding Hebrew narration for a video without ElevenLabs or credits. api.elevenlabs.io, speech.platform.bing.com and download.pytorch.org answer 403 (allowlist). voxcpm with the newest torch fails: AttributeError module torch.jit has no attribute script

## Solution
Use the hebrew-narration skill. It runs VoxCPM2 (Apache-2.0, from huggingface.co) on the CPU: bash setup.sh WORKDIR, then say.py audition, say.py lines, judge.py, place.py, duck.py, master.py. Pins that work: voxcpm 2.0.3, torch 2.8.0, torchaudio 2.8.0, torchcodec 0.7.0 from PyPI. Setting MALLOC_MMAP_MAX_=0 with large MALLOC_TRIM_THRESHOLD_ and MALLOC_TOP_PAD_ halved the time per step (2.5 to 1.2 s). retry_badcase_ratio_threshold=1.5 stops takes that never end. Niqqud breaks words in this model: rephrase instead.

## Tried first (did not work)
PyTorch CPU wheel index (403), latest torch (torch.jit.script removed), Microsoft Edge voices (403), Chatterbox Multilingual v3 (works, but Hebrew needs a 1.2 GB niqqud model first)

## How to check it worked
judge.py prints words 1.0 for every chosen take; transcribe the finished mix and find every word in it

## When this does not apply
Cloning a real person without consent; machines with under about 12 GB of memory
