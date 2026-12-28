"""Record, choose and sync a performed narration with ZONOS3-Mini (server from setup_zonos.sh). Run from the setup WORKDIR.

  perform.py record lines.json takes --seeds 1,2,3 [--full]     every line in two readings (close to the direction / freer) per seed
  perform.py pick   lines.json takes [--shard 0/2]              transcribe, cut the helper word, score against real speakers -> takes/scores*.json
  perform.py sync   spec.json takes plan.json sel               48 kHz files + a plan for place.py; words can be tied to picture moments

lines.json  {"A": {"text": "...", "secs": 3.1, "ref": "voice.wav", "tone": {"delivery.conversational": 2, "expressive.expressive": 5}, "stress": ["word"]}}
spec.json   [{"take": "A_t2", "at": 0.12, "gain": 0, "tie": {"4": 10.2}}]      tie: word number (from 0) -> second in the film; cuts in the quietest spot before it
"""
import argparse, base64, difflib, glob, json, os, re, sys, time, urllib.error, urllib.request
FILL = ' טוב, ממשיכים.'                                                 # spoken after every line and cut away: without it the last word is often swallowed
E = 'emphasis_nv_nodur.emphasis'
def record(a):
    L = json.load(open(a.lines)); os.makedirs(a.takes, exist_ok=True)
    for s in a.seeds.split(','):
        for kind in a.kinds:
            for k, l in L.items():
                if a.only and k not in a.only.split(','): continue
                o = f'{a.takes}/{k}_{kind}{s}.wav'; t = l['text']; m = .9 if kind == 't' else .7
                if os.path.exists(o): continue
                b = dict(text=t + FILL, stream=False, format='wav', seed=int(s), speaker_mode='embedding', controls={x: round(y * m, 2) for x, y in l.get('tone', {}).items()},
                         speaker_audio_base64=base64.b64encode(open(l['ref'], 'rb').read()).decode(), condition_values={'fmax': 22050})
                if kind == 't': b['controls']['delivery.tempo'] = 1
                else: b['condition_values']['speaking_rate'] = len(t.encode()) / l['secs'] * 1.04
                b['control_spans'] = [dict(start=t.index(w), end=t.index(w) + len(w), controls={E: 3.5 if kind == 't' else 2.5, 'mood.arousal': 1}) for w in l.get('stress', [])]
                if a.full: b['decoder'] = 'full_mr'
                t0 = time.time()
                try: d = urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:1919/v2/generate', json.dumps(b).encode(), {'Content-Type': 'application/json'}), timeout=240).read()
                except urllib.error.HTTPError as e: print(o, e.code, e.read()[:300]); continue
                open(o, 'wb').write(d); print(o, round(time.time() - t0, 1), 's', flush=True)
norm = lambda t: ''.join(re.sub(r'[^א-תa-z0-9]', '', w) for w in t.lower().replace('הכול', 'הכל').replace('10', 'עשר').replace('50', 'חמישים').split())
def loud(y, sr):
    import librosa, numpy as np
    return 20 * np.log10(librosa.feature.rms(y=y, frame_length=int(.02 * sr), hop_length=int(.005 * sr))[0] + 1e-6)
def scores(d): return {k: v for f in sorted(glob.glob(f'{d}/scores*.json')) for k, v in json.load(open(f)).items()}
def pick(a):
    import warnings; warnings.filterwarnings('ignore')
    import librosa, numpy as np, parselmouth as pm, soundfile as sf
    from faster_whisper import WhisperModel
    from speechmos import dnsmos
    L = json.load(open(a.lines)); D = scores(a.takes); n, m = map(int, a.shard.split('/')); W = WhisperModel('wh', device='cpu', compute_type='int8', cpu_threads=max(1, 4 // m)); t0 = time.time(); mine = {}
    for i, p in enumerate(sorted(glob.glob(f'{a.takes}/*.wav'))):
        key = os.path.basename(p)[:-4]; k = key.rsplit('_', 1)[0]
        if key in D or k not in L or i % m != n or time.time() - t0 > a.limit: continue
        y, sr = sf.read(p, dtype='float32'); y = y if y.ndim == 1 else y.mean(1); z = librosa.resample(y, orig_sr=sr, target_sr=16000)
        seg = W.transcribe(np.concatenate([np.zeros(6400, 'f4'), z]), language='he', beam_size=2, word_timestamps=True, temperature=0., condition_on_previous_text=False)[0]
        w = [(x.word.strip(), max(0, x.start - .4), max(0, x.end - .4), x.probability) for s in seg for x in s.words]; d = loud(y, sr); f = [j for j, x in enumerate(w) if j and x[0].strip('.,!?') == 'טוב' and j >= len(w) - 3]
        if f:                                                         # cut in the silence before the helper word
            lo, hi = w[f[-1] - 1][1] + .1, w[f[-1]][1] + .1; q = d[int(lo / .005):int(hi / .005)]; quiet = np.where(q <= q.min() + 3)[0]; cut = lo + quiet[len(quiet) // 2] * .005; w = w[:f[-1]]
        else: cut = len(y) / sr
        y = y[:int(cut * sr)]; z = z[:int(cut * 16000)]; d = d[:int(cut / .005)]; on = np.where(d > d.max() - 34)[0]; b, e = on[0] * .005, on[-1] * .005; txt = ' '.join(x[0] for x in w)
        s = pm.Sound(y.astype('f8'), sr); h = s.to_pitch_ac(time_step=.01, pitch_floor=65, pitch_ceiling=420).selected_array['frequency']; v = h > 0; st = 12 * np.log2(h[v] / np.median(h[v]))
        mv = float(np.nanmean(np.abs(np.diff(np.where(v, 12 * np.log2(np.maximum(h, 1) / 100), np.nan)))) * 100); jit = pm.praat.call(pm.praat.call(s, 'To PointProcess (periodic, cc)', 65, 420), 'Get jitter (local)', 0, 0, .0001, .02, 1.3) * 100
        u = np.tile(z / np.abs(z).max() * .9, int(np.ceil(145600 / len(z)))) if len(z) < 145600 else z / np.abs(z).max() * .9; q = dnsmos.run(u, 16000); want = L[k]['secs']; dur = e - b
        r = dict(line=k, txt=txt, match=round(difflib.SequenceMatcher(None, norm(L[k]['text']), norm(txt)).ratio(), 2), cut=round(float(cut), 3), dur=round(float(dur), 2), f0=int(np.median(h[v])), rng=round(float(np.percentile(st, 95) - np.percentile(st, 5)), 1), move=round(mv), jit=round(float(jit), 2), mos=round(float(q['ovrl_mos']), 2), p8=round(float(q['p808_mos']), 2), helper=bool(f), words=[[x[0], round(x[1], 2), round(x[2], 2)] for x in w])
        # people speaking in good reels, in 4 s pieces: pitch range 9-17 st, movement 28-48 st/s, jitter 2.1-2.7 %
        r['score'] = round(float(6 * (r['match'] - 1) + .5 * r['mos'] + .5 * r['p8'] - 1.5 * max(0, dur / want - 1.08) - .4 * max(0, .8 - dur / want) - .02 * abs(mv - 39) - .05 * max(0, 14 - r['rng']) - .25 * abs(jit - 2.3) - (0 if f else 1.5)), 2); mine[key] = r
        json.dump(mine, open(f'{a.takes}/scores_{n}_{m}_{int(t0)}.json', 'w'), ensure_ascii=False)
    D = scores(a.takes); print(len(D), 'of', len(glob.glob(f'{a.takes}/*.wav')), 'takes scored')
    for k in L:
        R = sorted(((r['score'], q, r) for q, r in D.items() if r['line'] == k), key=lambda x: -x[0])[:a.top]; print('--', k, L[k]['text'])
        for s, q, r in R: print(f"  {s:5.2f} {q:10s} words {r['match']} {r['dur']}/{L[k]['secs']}s pitch {r['f0']} range {r['rng']} move {r['move']} jitter {r['jit']} mos {r['mos']}/{r['p8']} {r['txt'] if r['match'] < .97 else ''}")
def sync(a):
    import librosa, numpy as np, soundfile as sf
    D = scores(a.takes); os.makedirs(a.sel, exist_ok=True); plan, rows = [], []
    for n, s in enumerate(json.load(open(a.lines))):
        p = s['take'] if s['take'].endswith('.wav') else f"{a.takes}/{s['take']}.wav"; r = D.get(s['take'], {}); y, sr = sf.read(p, dtype='float32'); y = y if y.ndim == 1 else y.mean(1); y = y[:int(r['cut'] * sr)] if r else y
        y = librosa.resample(y, orig_sr=sr, target_sr=48000); d = loud(y, 48000); on = np.where(d > d.max() - 36)[0]; b, e = max(0, on[0] * .005 - .03), min(len(y) / 48000, on[-1] * .005 + .1); cuts = [(b, s['at'])]; W = r.get('words', [])
        for i, t in sorted((int(k), v) for k, v in s.get('tie', {}).items()):
            lo, hi = (W[i - 1][1] + W[i - 1][2]) / 2, W[i][1] + .16; q = d[int(lo / .005):int(hi / .005)]; c = lo + int(np.argmin(q)) * .005; z = np.where(d[int(c / .005):] > d.max() - 24)[0][0] * .005 + c; cuts.append((c, t - (z - c)))
        parts = [[round(float(c), 3), round(float(cuts[i + 1][0] if i + 1 < len(cuts) else e), 3), round(float(t), 3)] for i, (c, t) in enumerate(cuts)]; f = f'{n:02d}_{os.path.basename(p)[:-4]}'; sf.write(f'{a.sel}/{f}.wav', y, 48000, subtype='PCM_24')
        for x, w in zip(parts, parts[1:]):
            if x[2] + x[1] - x[0] > w[2] + .02: print(f'  ! {f}: a part runs {x[2] + x[1] - x[0] - w[2]:.2f} s into the next one')
        plan.append(dict(f=f, parts=parts, gain=s.get('gain', 0))); rows.append((parts[0][2], parts[-1][2] + parts[-1][1] - parts[-1][0], f, r.get('txt', '')))
    json.dump(plan, open(a.plan, 'w')); rows.sort()
    for i, (b, e, f, t) in enumerate(rows): print(f"{b:6.2f}-{e:6.2f} {'gap %.2f' % (b - rows[i - 1][1]) if i else '':9s} {f:12s} {t}")
p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); q = p.add_subparsers(dest='cmd', required=True)
r = q.add_parser('record'); r.add_argument('lines'); r.add_argument('takes'); r.add_argument('--seeds', default='1,2,3'); r.add_argument('--only'); r.add_argument('--kinds', default='tn', help='t = close to the direction, n = freer; t alone when the end of lines is swallowed'); r.add_argument('--full', action='store_true', help='full-size sound decoder')
r = q.add_parser('pick'); r.add_argument('lines'); r.add_argument('takes'); r.add_argument('--shard', default='0/1'); r.add_argument('--limit', type=float, default=80, help='seconds; run again to go on'); r.add_argument('--top', type=int, default=3)
r = q.add_parser('sync'); r.add_argument('lines'); r.add_argument('takes'); r.add_argument('plan'); r.add_argument('sel')
if __name__ == '__main__': a = p.parse_args(); globals()[a.cmd](a)
