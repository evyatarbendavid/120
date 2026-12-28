---
name: hebrew-narration
description: 'Add free, natural Hebrew voice-over (קריינות) and a music and effects mix to a finished video, without paid voice services. Runs ZONOS3-Mini and VoxCPM2 (Apache-2.0) on the CPU of the session, records several takes, picks the best by measured pronunciation and naturalness, places lines on the picture. Triggers: קריינות, קול, voiceover, narration, TTS בעברית, דיבוב.'
license: MIT
---

# Hebrew narration, free

Written for this repository (2026-12-27) after a real job: a 40 s Hebrew reel that had no sound at all.
The voice is synthetic and invented from a description, so no real person is imitated.

Never clone a real person's voice without that person's clear consent. Say plainly that the voice is synthetic.

## Start here for an ad or a reel: the human-sounding route (2026-12-28)

The owner liked the narrator's voice but said the reading "does not sound like a person" and that the client's and the website's
voices were awful. What was wrong, and what replaced it:

- **Short snippets, stitched.** Two-word lines recorded one by one never sound like one person talking. Write whole sentences in spoken
  Hebrew ("רגע, אז מי עונה לה?") and record each in one breath.
- **Heavy steadying** took the life out. Do not run `steady.py` on this route.
- **A "phone" or "device" filter on side characters** made them worse. Give each character a clean voice of their own.
- **Engine:** ZONOS3-Mini takes a direction per line and follows it. The chosen takes scored higher on naturalness than the old narration (DNSMOS 3.34 against 3.04).

1. `bash <this skill>/scripts/setup.sh $WORK` (transcriber and judges) and `bash <this skill>/scripts/setup_zonos.sh $WORK` (about 10 minutes, in the
   background; the first line of the script lists what it needs). Then `bash .../setup_zonos.sh $WORK serve`. Stop it with `pkill -f zonos3-server`.
2. Write `lines.json`: text, wanted seconds, `ref` (a voice sample; `voices/young_man.wav` is the owner's narrator), `tone`, `stress`.
3. From `$WORK`: `venv/bin/python .../perform.py record lines.json takes --seeds 1,2,3 --full`, then `perform.py pick lines.json takes`
   (two at once with `--shard 0/2` and `1/2`; again until all are scored), then read the leaders per line.
4. `perform.py sync spec.json takes plan.json sel`: say at which second each line starts and tie words to pictures. Then `place.py plan.json sel voice.wav --length N`
   and steps 7-9 below.

**Directions that worked** (`tone`; add them up, stay under these): `delivery.conversational` 2-3 (talks, does not read), `expressive.expressive` 4-6 (livelier
melody), `mood.arousal` 1-2 (energy), `mood.valence` 1-2 (a smile), `emotions.happy` 2, `emotions.confused` 1.5 (a real "wait, what?"), `delivery.whisper` 0.8,
`texture.authoritative` 1.5. `stress` lifts one word per line. More happiness than 2-2.5 raises the pitch and sounds childish.
All controls: `curl 127.0.0.1:1919/v2/controls`.

**Traps found by measuring**
- The last word was swallowed in most takes. `perform.py` adds a helper sentence after every line and cuts it away in the silence before it.
- A line that opens with "פגישה" was heard as "בגישה", and "האתר עבד" as one word. Rephrase ("הפגישה ביומן", "והאתר שלכם עבד"); do not fight the sound.
- Transcribe the final mix piece by piece as well: a line that is clear alone can lose a word under the music.
- `--full` (full-size decoder) measured about the same as the light one; use it for the final takes only.

**Gender and story (2026-12-28, second round: the owner sent the film back for both)**
- Hebrew spelling hides gender. The narrator said "מי ona" and "האתר שלכם osa" (feminine) and every transcript looked right. Run `phonetic.py` on the chosen takes, and
  avoid words whose written form has two readings (עונה, עושה, רוצה, קונה, בונה). Use one form for the same person all through; the plural ("לקוחות שכותבים") avoids the question.
- **Every line must follow from the one before it.** A customer writes, then "we design" has no link. Order that worked: problem, what the site does about it, result,
  "how does it work?", what we build, the morning after, proof, call to action. If the picture is in another order, move whole scenes at existing hard cuts.
- **Firm and steady** instead of cheerful: `texture.authoritative` 3, `mood.dominance` 3, `mood.arousal` 1.5, `mood.valence` -0.7, `expressive.expressive` 3, `texture.deep` 0.8,
  with `--kinds t` (the freer reading swallowed line ends). Pitch settled at 125-160 Hz on all lines instead of 125-216.
- Keep speech under about 75 % of the film. Above 85 % it sounds rushed, whatever the voice.

**Side characters.** BlueV3 (`scripts/character.py`; native Hebrew, 15 stock voices) gave the most natural short lines ("היי, אפשר הצעת מחיר?"): movement
45 st/s and jitter 1.9 %, inside the range of real people; the old ones had 19 and 0.8. Its voices come from the LibriTTS-R corpus, **CC BY 4.0: the post's caption
needs a credit**, for example `Voices: LibriTTS-R (CC BY 4.0)`. Keep each character's pitch well away from the narrator's (about 120, 170 and 215 Hz here).

**Most human of all:** ask the owner for a voice note of the script, in their own words. Offer it when a synthetic take still is not enough.

**Hook.** What strong reels do in the first two seconds: talk to the viewer, name a loss or a surprising claim, leave a question open. Used here:
"הרגע הפסדתם לקוח. ואתם אפילו לא יודעים." It is answered only in the middle ("האתר. לבד."). Rate options with the `hook-rater` skill.

## What you need (the first route, VoxCPM2)

A cloud session with 4 cores and 15 GB of memory is enough; about 8 GB of disk; `uv`, `ffmpeg`; access to pypi.org and
huggingface.co. No key, no account, no cost. Set up once per session, in the background, while you write the script:

`bash <this skill>/scripts/setup.sh $WORK` (5-10 minutes)

Run every script below from `$WORK` with its own Python: `HF_HOME=$PWD/hf venv/bin/python <this skill>/scripts/X.py`.
For `say.py` add these, they made it about twice as fast (2.5 to 1.2 s per step, measured):
`MALLOC_TRIM_THRESHOLD_=100000000000 MALLOC_MMAP_THRESHOLD_=100000000000 MALLOC_MMAP_MAX_=0 MALLOC_TOP_PAD_=536870912`

## Steps

1. **Look at the picture first.** Note the second at which every title, cut and object appears. Narration is written to
   those times. About 2.2 Hebrew words per second is calm; leave 0.3 s of air between lines.
2. **Write for the ear, not a copy of the titles.** The titles are already on screen: say what they mean. Short
   sentences, one idea each. Numbers as words ("שלוש בלילה"). Add a comma where a person would breathe.
   **An ad is a story, not a list of services.** The owner sent back a clean reading of "we design, we build" as boring. What replaced it:
   a hook about the viewer in the first second ("רגע. מישהו ניסה לשלם לכם הלילה."), a question left open until the middle ("אז מי ענה
   ללקוח?"), a second character who speaks the message on screen, and a sound at 0.0 s (a phone buzzing). Offer 2-3 openings of 8 s first.
   **A tone for every line.** In `lines.json` write `{"text": "...", "tone": "young man, surprised and urgent"}`: whisper, shock, teasing,
   fast and punchy, amazed, cheerful. `"ref"` gives a line to another voice. Tone lines sometimes babble after the last word: trim there.
3. **Audition 2-4 voices** with `say.py audition`. Ask the owner man or woman, young or mature, or follow `OWNER.md`:
   the first job was sent back because it had a woman's voice. Send them the samples as MP3 when they are around. Ask for: native Hebrew speaker, age, mood, close microphone, "speaks
   naturally like talking to a friend". Score them with `judge.py --files`. A pitch that moves 6-12 semitones sounds
   alive; under 4 is flat.
   **Ready voice:** `voices/young_man.wav` (synthetic young man, made here, already steadied) is the voice the owner picked: use it as
   `--ref` with `--steps 16 --cfg 1.7` unless they ask for another. An invented voice often trembles or jumps in pitch between
   phrases (one sample went from 216 to 111 Hz): run `steady.py report` on it, and build the reference from its calmest takes.
4. **Record every line in that voice**, 3 takes: `say.py lines lines.json takes --ref voice.wav --seeds 1,2,3`. Run it
   in the background, nothing heavy next to it, and stop it before `judge.py` (together they can run out of memory).
5. **Choose** with `judge.py lines.json takes --json report.json`. Read the phonetic line under each take: a Hebrew
   transcript looks right even when a vowel is wrong. Words to check every time: עונה, שלכם, לכם, ישנתם, names, and
   "AI" (it should read as ey-ay). To fix one: rephrase with a word that has one reading ("ה-AI מחזיר תשובה" instead of
   "עונה", which came out feminine in 5 of 5 takes), then record again with `--only`. Do not add niqqud: with this model
   it broke the word ("ישנתם" came out as "yoshkinatam"). The phonetic model is trained on other languages: treat it as a hint and compare takes.
   Then **steady the chosen takes**: `steady.py takes steady --home 150` (home = their usual pitch; a woman about 200). It removes tremble
   and roughness without changing who is speaking. For lines with tones use `--lively` instead: `--home` pulls every line to one pitch
   (1.3 semitones between lines instead of 9) and the reading turns monotone. Place the files from `steady/`.
6. **Place** with `place.py plan.json takes voice.wav`: where each line starts, and, for a line whose words must meet
   several pictures, its parts cut at natural pauses. Never stretch the voice. It then does what a sound editor does:
   removes rumble, softens s sounds, evens the level, adds a very small room.
7. **Music under it** (`examples/beat_100bpm.py` is a whole beat made in code; `examples/night_to_sunrise_bed.py` a calm bed): `duck.py voice.wav music.wav premix.wav`. Music drops about 5 dB and makes room in the speech
   band while someone speaks, and returns between lines. Use music you made or that is licensed for business use
   (an Instagram business account cannot use most popular songs).
8. **Effects**: the `sound-design` skill, with `keep_audio: true` and `under_voice: true`.
9. **Check the result**: transcribe the final mix, not the clean voice: every word must still be found. Loudness about
   -14 LUFS, true peak under -1 dBTP, picture stream copied untouched, same length.

## Say this to the owner

Instagram asks for its AI label on realistic-sounding audio made with AI: remind them to turn it on when uploading.

You cannot hear. Report what was measured and ask for one listen, naming the 2-3 moments most worth checking.

## Original music, when you need a bed

`examples/night_to_sunrise_bed.py` is the bed of the first job: 40.4 s at 100 BPM, felt piano, strings and plucks from
real recordings (VSCO 2 Community Edition, CC0), calm at night and opening up at a sunrise. Copy it, change the chords,
the tempo and the bar where things open up. Choose the tempo so that bars fall on the film's main cuts: try tempos in
code and keep the one with the smallest distance. Get the samples with a sparse checkout (about 300 MB), then run
`examples/tune_samples.py` once, because the note names in the files are an octave off and some are slightly out of tune.
`scripts/master.py` adds the effects track and finishes the loudness.
