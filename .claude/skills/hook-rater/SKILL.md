---
name: hook-rater
description: Rate and improve the hook (first 1-3 seconds) of short-form videos for Instagram Reels, TikTok, YouTube Shorts, LinkedIn, X, or any vertical-video platform. Use whenever the user shares a hook, script opening, caption/on-screen text, video file, frames, or a reel/TikTok idea and asks to rate, score, critique, review, compare, or rewrite it — or asks "will this hook work?", "is this a good opener?", "which hook is better?".
---

# Hook Rater

Score a short-form video hook on a 0–100 scale using a fixed, weighted rubric, explain exactly what is helping and hurting it, and return stronger rewrites.

The "hook" is everything the viewer gets in the first ~3 seconds: the **first frame**, the **spoken line**, the **on-screen text**, and the **motion/audio**. These work together, so rate them together.

## Step 1 — Collect the hook

Work with whatever the user gives. Ideal inputs, in priority order:

1. **Spoken line** (first sentence of the voiceover/talking head)
2. **On-screen text** in the first frame
3. **Visual** — what's on screen in frame 1 and what moves in the first 3s
4. **Topic / payoff** — what the rest of the video actually delivers
5. **Platform** and **target audience** / niche
6. **Goal** — reach, follows, saves, sales, comments

If only a text line is given, rate it as a spoken/text hook and state the assumptions you made about visuals. Ask a follow-up question **only** if you can't tell what the video is about at all; otherwise rate first and note what extra info would sharpen the score.

**If the user provides a video file** (a path, or a file dragged into the chat), analyze the real hook — don't ask them to describe it:

1. Run the analyzer from this skill's folder (Windows: use `py`; if that fails try `python`, then `%LOCALAPPDATA%\Programs\Python\Python312\python.exe`):
   ```
   py "<skill_dir>/scripts/analyze_hook.py" "<video_path>"
   ```
   It needs ffmpeg + faster-whisper. The first run downloads a ~460 MB speech model, so allow a few minutes. Options: `--seconds 5` for a longer visual window, `--no-transcribe` to skip audio.
2. Read the printed report: aspect ratio, leading silence, **timestamp of the first spoken word**, and the word-by-word transcript per second.
3. Read `contact_sheet.png` (all hook frames with timestamps) and `frame_00_first.png` (the cover/scroll-stop frame). Open individual frames if you need to read small on-screen text.
4. Rate using what's **actually** there: the real first frame, on-screen text and when it appears, cuts/motion between frames, how many seconds pass before the point is made, and whether text and voice reinforce each other. Quote the transcript with timings in your critique (e.g. "nothing meaningful is said until 1.8s").
5. Audio limits: the transcript captures speech only — music, sound effects and tone of voice aren't evaluated. Say so if they matter, and ask what the audio is only if it's music/no-speech and it affects the score.
6. Rewrites should fit the footage they already shot where possible (e.g. "open on frame at 0:02 instead", "move the text up — it's in the caption zone").

**If the user provides a link:** you usually can't fetch reel content from Instagram/TikTok. Ask them to paste the hook text or upload the file/screenshots.

## Step 2 — Score with the rubric

Read `references/rubric.md` and score each of the 7 criteria from 0–10, then compute the weighted total out of 100. Be calibrated — most hooks are mediocre. Use the anchors in the rubric; don't inflate.

| # | Criterion | Weight |
|---|---|---|
| 1 | Scroll-stop power (pattern interrupt) | 20 |
| 2 | Curiosity gap / open loop | 20 |
| 3 | Clarity & speed | 15 |
| 4 | Audience relevance | 15 |
| 5 | Stakes / value promise | 15 |
| 6 | Payoff integrity | 10 |
| 7 | Platform & format fit | 5 |

Weighted score = Σ (criterion score × weight) / 10.

Grade bands: **90–100** S (elite, ship it) · **75–89** A (strong) · **60–74** B (decent, fixable) · **40–59** C (weak, will leak viewers) · **<40** D (rewrite).

Apply the **hard caps** in the rubric (e.g. a hook that takes >3s to reach its point cannot exceed 60).

## Step 3 — Diagnose

Identify the hook's pattern using `references/hook-patterns.md` (e.g. Negative/Warning, Contrarian, Result-first, Curiosity, Callout, Story-in-motion). Note which pattern it *is* and which pattern it *should* be for this topic and goal.

Name concrete problems, not vague ones. Bad: "could be more engaging." Good: "The first 1.5s is 'Hey guys, so today I wanted to…' — zero information before most viewers swipe."

## Step 4 — Rewrite

Write **3 rewritten hooks**, each using a different pattern. For each, give the spoken line, on-screen text, and a one-line first-frame/visual direction. Keep spoken hooks under ~12 words where possible. Rewrites must stay honest to what the video actually delivers (no bait the payoff can't cash).

## Output format

Use this structure exactly:

```
## Hook Score: XX/100 — Grade X

**Hook:** "<the hook as given>"
**Platform:** <platform> · **Pattern detected:** <pattern> · **Assumptions:** <any>

| Criterion | Score | Why |
|---|---|---|
| Scroll-stop power (20) | x/10 | ... |
| Curiosity gap (20) | x/10 | ... |
| Clarity & speed (15) | x/10 | ... |
| Audience relevance (15) | x/10 | ... |
| Stakes / value (15) | x/10 | ... |
| Payoff integrity (10) | x/10 | ... |
| Platform fit (5) | x/10 | ... |

### What's working
- ...

### What's killing it
- ... (most damaging first)

### Rewrites
1. **<Pattern>** — 🗣 "<spoken>" · 📝 "<on-screen text>" · 🎬 <visual>
2. ...
3. ...

### Quick fix
<The single highest-leverage change if they only change one thing.>
```

## Comparing multiple hooks

If the user gives 2+ hooks for the same video, score each (a compact table is fine — one row per hook with the 7 scores and total), declare a winner, explain the deciding factor, and offer one hybrid that combines the best elements.

## Principles

- Rate the hook, not the creator. Be direct and specific; flattery is useless here.
- The first **frame** and first **spoken word** matter most. Filler openers ("Hey guys", "So", "In this video", "Wait for it") are heavy penalties.
- Curiosity without relevance is clickbait; relevance without curiosity is a lecture. Strong hooks have both.
- Never promise anything the payoff doesn't deliver — it tanks retention and trust.
- Scores are a judgment aid, not a performance prediction. Don't claim a hook "will go viral" or quote invented retention stats.
