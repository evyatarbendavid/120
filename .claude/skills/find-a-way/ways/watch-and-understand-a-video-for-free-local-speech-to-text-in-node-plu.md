---
title: Watch and understand a video for free: local speech-to-text in Node plus frames to the Claude CLI
tags: video, transcribe, whisper, node, claude-cli, images
saved: 2026-12-29
---

# Watch and understand a video for free: local speech-to-text in Node plus frames to the Claude CLI

## Problem
A Node app must understand a video (speech and screen) without a paid transcription API and without Python; claude -p has no flag for attaching images

## Solution
Speech: npm install @huggingface/transformers@4.4.0, pipeline('automatic-speech-recognition','onnx-community/whisper-small',{dtype:'q8',device:'cpu'}); feed 16 kHz mono float32 from ffmpeg (-ac 1 -ar 16000 -f f32le) with chunk_length_s:30, stride_length_s:5, return_timestamps:true. It assumes English unless language is passed, so detect it first: run the model once with decoder_input_ids=[decoder_start_token_id] and take the highest logit among generation_config.lang_to_id. Screen: cut 6-20 JPEG frames with ffmpeg and send them as base64 image blocks in one stream-json user message: claude -p --input-format stream-json --output-format stream-json --verbose --tools ""; read the line with type result.

## Tried first (did not work)
Passing image paths in the prompt needs file tools, which lets text inside a video ask for file access

## How to check it worked
A 48 second reel gave a correct English transcript and on-screen text in about 35 seconds on CPU

## When this does not apply
Hebrew audio was not tested; long videos are slow on CPU
