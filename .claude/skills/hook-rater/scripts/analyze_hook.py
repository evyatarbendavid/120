#!/usr/bin/env python3
"""Break down the hook of a short-form video so Claude can review it: frames, transcript, audio.

Usage:
    python analyze_hook.py <video_path> [--seconds 3] [--fps 3] [--transcribe-seconds 8] [--out <dir>]

Produces in <out>:
    frame_00_first.png      the very first frame (scroll-stop / cover frame)
    frame_01.png ...        frames sampled across the hook window
    contact_sheet.png       all hook frames in one grid image, with timestamps
    report.md               video info, audio info, timed transcript

Requires ffmpeg/ffprobe on PATH. Transcription uses faster-whisper (pip install faster-whisper);
if it's missing, everything else still runs.
"""
import argparse
import json
import math
import re
import shutil
import subprocess
import sys
from pathlib import Path


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")


def probe(video):
    r = run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(video)])
    data = json.loads(r.stdout or "{}")
    v = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), {})
    a = next((s for s in data.get("streams", []) if s.get("codec_type") == "audio"), None)
    w, h = v.get("width"), v.get("height")
    rot = 0
    for sd in v.get("side_data_list", []) or []:
        if "rotation" in sd:
            rot = abs(int(sd["rotation"]))
    if rot in (90, 270) and w and h:
        w, h = h, w
    fps = None
    if v.get("avg_frame_rate") and v["avg_frame_rate"] != "0/0":
        n, d = v["avg_frame_rate"].split("/")
        fps = round(float(n) / float(d), 2) if float(d) else None
    return {
        "duration": float(data.get("format", {}).get("duration", 0) or 0),
        "width": w, "height": h, "fps": fps, "has_audio": a is not None,
    }


def audio_stats(video, seconds):
    """Leading silence and loudness over the hook window."""
    r = run(["ffmpeg", "-hide_banner", "-t", str(seconds), "-i", str(video),
             "-af", "silencedetect=noise=-35dB:d=0.2,volumedetect", "-vn", "-f", "null", "-"])
    err = r.stderr
    lead_silence = 0.0
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", err)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", err)]
    if starts and starts[0] < 0.05:
        lead_silence = ends[0] if ends else float(seconds)
    mean = re.search(r"mean_volume: ([-\d.]+) dB", err)
    peak = re.search(r"max_volume: ([-\d.]+) dB", err)
    return {
        "leading_silence_s": round(lead_silence, 2),
        "mean_volume_db": float(mean.group(1)) if mean else None,
        "max_volume_db": float(peak.group(1)) if peak else None,
    }


def transcribe(video, seconds):
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        return None, "faster-whisper not installed (pip install faster-whisper)"
    try:
        import numpy as np
        # Decode with ffmpeg (more robust than PyAV) to 16 kHz mono float32.
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-t", str(seconds), "-i", str(video),
                              "-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                             capture_output=True).stdout
        audio = np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0
        if audio.size == 0:
            return {"language": None, "words": []}, None
        model = WhisperModel("small", device="cpu", compute_type="int8")
        segments, info = model.transcribe(audio, word_timestamps=True, vad_filter=False)
        words = []
        for seg in segments:
            for w in seg.words or []:
                if w.start <= seconds:
                    words.append((round(w.start, 2), round(w.end, 2), w.word.strip()))
        return {"language": info.language, "words": words}, None
    except Exception as e:  # noqa: BLE001
        return None, f"transcription failed: {e}"


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("video", type=Path)
    p.add_argument("--seconds", type=float, default=3.0, help="Hook window for frames (default 3)")
    p.add_argument("--fps", type=float, default=3.0, help="Frames per second sampled (default 3)")
    p.add_argument("--transcribe-seconds", type=float, default=8.0,
                   help="How much audio to transcribe (default 8, so you hear where the hook lands)")
    p.add_argument("--no-transcribe", action="store_true")
    p.add_argument("--out", type=Path, default=None, help="Output dir (default: <video>_hook)")
    args = p.parse_args()

    for tool in ("ffmpeg", "ffprobe"):
        if shutil.which(tool) is None:
            print(f"ERROR: {tool} not found on PATH (install ffmpeg: `winget install ffmpeg` / `brew install ffmpeg`).",
                  file=sys.stderr)
            return 1
    if not args.video.is_file():
        print(f"ERROR: video not found: {args.video}", file=sys.stderr)
        return 1

    out = args.out or args.video.with_name(args.video.stem + "_hook")
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("*.png"):
        old.unlink()

    info = probe(args.video)
    window = min(args.seconds, info["duration"]) if info["duration"] else args.seconds

    # First frame + sampled frames, each stamped with its timestamp.
    font = next((f for f in ("C:/Windows/Fonts/arial.ttf", "/System/Library/Fonts/Supplemental/Arial.ttf",
                             "/Library/Fonts/Arial.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
                 if Path(f).is_file()), None)
    fontopt = f"fontfile='{font.replace(':', chr(92) + ':')}':" if font else ""
    stamp = (f"drawtext={fontopt}text='%{{pts\\:hms}}':x=12:y=12:fontsize=36:"
             "fontcolor=white:box=1:boxcolor=black@0.6")
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(args.video), "-frames:v", "1",
         "-vf", "scale=720:-2", str(out / "frame_00_first.png")])
    run(["ffmpeg", "-y", "-loglevel", "error", "-t", str(window), "-i", str(args.video),
         "-vf", f"fps={args.fps},scale=720:-2", str(out / "frame_%02d.png")])

    # Contact sheet: every sampled frame in one image.
    n = max(1, math.ceil(window * args.fps))
    cols = min(n, 5)
    rows = math.ceil(n / cols)
    sheet = run(["ffmpeg", "-y", "-loglevel", "error", "-t", str(window), "-i", str(args.video),
                 "-vf", f"fps={args.fps},scale=360:-2,{stamp.replace('36', '24')},tile={cols}x{rows}:padding=6",
                 "-frames:v", "1", str(out / "contact_sheet.png")])
    if sheet.returncode != 0:  # drawtext may be unavailable (no font) — retry without timestamps
        run(["ffmpeg", "-y", "-loglevel", "error", "-t", str(window), "-i", str(args.video),
             "-vf", f"fps={args.fps},scale=360:-2,tile={cols}x{rows}:padding=6",
             "-frames:v", "1", str(out / "contact_sheet.png")])

    audio = audio_stats(args.video, args.transcribe_seconds) if info["has_audio"] else None
    tx, tx_err = (None, "skipped")
    if info["has_audio"] and not args.no_transcribe:
        tx, tx_err = transcribe(args.video, args.transcribe_seconds)

    # Report
    w, h = info["width"], info["height"]
    aspect = f"{w}x{h}" + (" (vertical 9:16)" if w and h and abs(h / w - 16 / 9) < 0.05 else
                           " (vertical)" if w and h and h > w else " (NOT vertical)" if w and h else "")
    lines = ["# Hook breakdown", "", f"**File:** {args.video}", "",
             "## Video", f"- Duration: {info['duration']:.1f}s", f"- Resolution: {aspect}",
             f"- FPS: {info['fps']}", f"- Frames sampled: first {window:.1f}s at {args.fps} fps", ""]
    lines.append("## Audio")
    if not info["has_audio"]:
        lines.append("- **No audio track** (silent video — relies fully on visuals/text).")
    else:
        lines += [f"- Leading silence: {audio['leading_silence_s']}s",
                  f"- Mean volume (first {args.transcribe_seconds:.0f}s): {audio['mean_volume_db']} dB",
                  f"- Peak volume: {audio['max_volume_db']} dB"]
    lines.append("")
    lines.append(f"## Transcript (first {args.transcribe_seconds:.0f}s)")
    if tx and tx["words"]:
        first = tx["words"][0][0]
        lines.append(f"- Language: {tx['language']} | First word at **{first}s**")
        lines.append("")
        lines.append("Full text: \"" + " ".join(wd for _, _, wd in tx["words"]) + "\"")
        lines.append("")
        lines.append("Timed (per second):")
        buckets = {}
        for s, _, wd in tx["words"]:
            buckets.setdefault(int(s), []).append(wd)
        for sec in sorted(buckets):
            lines.append(f"- {sec}-{sec + 1}s: {' '.join(buckets[sec])}")
    elif tx:
        lines.append("- No speech detected (music/sound only, or silent).")
    else:
        lines.append(f"- Not transcribed: {tx_err}")
    lines.append("")
    lines.append("## Files")
    for f in sorted(out.glob("*.png")):
        lines.append(f"- {f}")

    (out / "report.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print(f"\nReport saved: {out / 'report.md'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
