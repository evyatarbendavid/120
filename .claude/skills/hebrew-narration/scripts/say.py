"""Speak Hebrew with VoxCPM2 on a CPU. Run from the setup WORKDIR with its venv python and HF_HOME=$PWD/hf.

  say.py audition OUT.wav --voice "A calm warm Israeli woman in her thirties, native Hebrew speaker, soft confident voice, close microphone, speaks naturally like talking to a friend" [--seed 7]
  say.py lines lines.json OUTDIR --ref OUT.wav [--seeds 1,2,3] [--only 02,05]

audition invents a synthetic voice from the description. lines reads every line ({"01": "text", ...}) in that same
voice, one file per line and seed. A line can also be {"text": "...", "tone": "whispering a secret", "ref": "other.wav"}:
tone changes the delivery and keeps the speaker, ref lets another character speak (OUTDIR/01_1.wav). Files that exist are kept, so a stopped run continues.
About 9-13 seconds of computing per second of speech on 4 cores: run it in the background."""
import argparse, json, os, time
TEXT = "אנחנו כאן גם בלילה. שלוש לפנות בוקר, אתם כבר במיטה, ולקוח כותב לכם."
a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = a.add_subparsers(dest='cmd', required=True)
p = s.add_parser('audition'); p.add_argument('out'); p.add_argument('--voice', required=True); p.add_argument('--text', default=TEXT); p.add_argument('--seed', type=int, default=7)
q = s.add_parser('lines'); q.add_argument('lines'); q.add_argument('outdir'); q.add_argument('--ref', required=True); q.add_argument('--seeds', default='1,2,3'); q.add_argument('--only')
for x in (p, q): x.add_argument('--model', default='vox'); x.add_argument('--steps', type=int, default=10); x.add_argument('--cfg', type=float, default=2.0); x.add_argument('--threads', type=int, default=os.cpu_count())
a = a.parse_args()
import soundfile as sf, torch
from voxcpm import VoxCPM
torch.set_num_threads(a.threads); m = VoxCPM.from_pretrained(a.model, load_denoiser=False, optimize=False); sr = m.tts_model.sample_rate; print('ready', flush=True)
# Hebrew needs about 0.6 audio steps per text token; the 1.5 limit stops a take that never ends (the default lets it run 10x too long)
def run(out, text, seed, **k):
    t = time.time(); torch.manual_seed(seed); w = m.generate(text=text, cfg_value=a.cfg, inference_timesteps=a.steps, retry_badcase_ratio_threshold=1.5, **k); sf.write(out, w, sr); print(out, f'{len(w)/sr:.2f}s speech in {time.time()-t:.0f}s', flush=True)
if a.cmd == 'audition':
    run(a.out, f'({a.voice})' + a.text, a.seed); json.dump({'text': a.text, 'voice': a.voice, 'seed': a.seed}, open(a.out + '.json', 'w'), ensure_ascii=False)
else:
    L = json.load(open(a.lines)); os.makedirs(a.outdir, exist_ok=True); keys = a.only.split(',') if a.only else list(L)
    for sd in a.seeds.split(','):
        for k in keys:
            f = f'{a.outdir}/{k}_{sd}.wav'
            if os.path.exists(f): continue
            e = L[k] if isinstance(L[k], dict) else {'text': L[k]}; r = e.get('ref', a.ref); n = int(sd) * 100 + sum(map(ord, k))
            if e.get('tone'): run(f, f"({e['tone']}){e['text']}", n, reference_wav_path=r)            # same speaker, new delivery
            else: run(f, e['text'], n, prompt_wav_path=r, prompt_text=json.load(open(r + '.json'))['text'], reference_wav_path=r)
print('ALL', flush=True)
