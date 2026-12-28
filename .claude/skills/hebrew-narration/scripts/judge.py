"""Score takes without ears. Run from the setup WORKDIR.   judge.py lines.json OUTDIR [--json report.json]   |   judge.py --files a.wav b.wav

For every take: are the words right (Hebrew transcriber), naturalness (DNSMOS), pitch movement (flat = robotic), whether it sounds
like a man or a woman (vocal tract), length,
pauses, and the sounds really spoken as phonetic letters, because a Hebrew transcript hides wrong vowels.
Marks the best take per line. A line whose words are wrong in every take is marked REDO."""
import argparse, difflib, glob, json, os, re, warnings; warnings.filterwarnings('ignore')
import librosa, numpy as np, soundfile as sf
p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('lines', nargs='?'); p.add_argument('outdir', nargs='?'); p.add_argument('--files', nargs='*'); p.add_argument('--only'); p.add_argument('--json'); p.add_argument('--threads', type=int, default=4); a = p.parse_args()
from faster_whisper import WhisperModel
from speechmos import dnsmos
W = WhisperModel('wh', device='cpu', compute_type='int8', cpu_threads=a.threads); PH = None
def ipa(z):
    global PH
    import torch
    from transformers import Wav2Vec2FeatureExtractor, Wav2Vec2ForCTC
    if PH is None: torch.set_num_threads(a.threads); PH = ({v: k for k, v in json.load(open('ph/vocab.json')).items()}, Wav2Vec2FeatureExtractor.from_pretrained('ph'), Wav2Vec2ForCTC.from_pretrained('ph').eval())
    V, fe, m = PH
    with torch.no_grad(): l = m(fe(z, sampling_rate=16000, return_tensors='pt').input_values).logits[0].argmax(-1).tolist()
    o, last, gap = [], None, 0
    for t in l:
        if t != last and not V[t].startswith('<'): o.append((' ' if gap > 12 else '') + V[t]); gap = 0
        elif V[t] == '<pad>': gap += 1
        last = t
    return ''.join(o)
# compare the way it sounds: no punctuation or niqqud, and full or short spelling (הכול / הכל) counts as the same word
def body(y, sr):
    """length of the speaker's vocal tract in cm from the vowel resonances: men about 16-18.5, women about 14-15.5"""
    z = librosa.resample(y, orig_sr=sr, target_sr=10000); f0, v, _ = librosa.pyin(z, fmin=60, fmax=400, sr=10000, frame_length=1024, hop_length=100); z = np.append(z[0], z[1:] - .97 * z[:-1]); o = []
    for i in np.flatnonzero(v)[::2]:
        s = z[max(0, i * 100 - 125):i * 100 + 125]
        if len(s) < 250 or np.abs(s).max() < .02: continue
        r = np.roots(librosa.lpc(s * np.hamming(250), order=12)); r = r[np.imag(r) > 0]; f = np.angle(r) * 10000 / 2 / np.pi; f = np.sort(f[(-10000 / np.pi * np.log(np.abs(r)) < 500) & (f > 200)])
        if len(f) >= 4: o.append(f[:4])
    return round(float(np.mean([(2 * k + 1) * 35000 / (4 * np.median(o, 0)[k]) for k in (1, 2, 3)])), 1) if len(o) > 5 else 0
plain = lambda s: [re.sub('(?<=.)[וי]', '', w) for w in re.sub(r'[^א-תa-z0-9 ]', '', re.sub('[֑-ׇ]', '', s.lower()).replace('-', ' ')).split()]
def judge(f, want=None):
    y, sr = sf.read(f, dtype='float32'); y = y if y.ndim == 1 else y.mean(1); z = librosa.resample(y, orig_sr=sr, target_sr=16000); z = z / max(1e-6, np.abs(z).max()) * .9
    w = [x for s in W.transcribe(z, language='he', word_timestamps=True, beam_size=5)[0] for x in s.words]; text = ' '.join(x.word.strip() for x in w)
    m = dnsmos.run(z, 16000); f0, v, _ = librosa.pyin(z, fmin=60, fmax=400, sr=16000, frame_length=1024); f0 = f0[v]; st = 12 * np.log2(f0 / np.median(f0)) if len(f0) else np.zeros(1)
    h = 160; r = np.sqrt((z[:len(z) // h * h].reshape(-1, h) ** 2).mean(1)); q = 20 * np.log10(r / r.max() + 1e-6) < -38; loud = np.flatnonzero(~q); s0, s1 = loud[0] / 100, (loud[-1] + 1) / 100; pauses = []; i = loud[0]
    while i < loud[-1]:
        if q[i]:
            j = i
            while q[j]: j += 1
            if j - i >= 7: pauses.append([i / 100, j / 100])
            i = j
        i += 1
    d = dict(file=f, start=s0, end=s1, speech=round(s1 - s0, 2), text=text, conf=round(float(np.mean([x.probability for x in w])), 2) if w else 0, p808=round(float(m['p808_mos']), 2), sig=round(float(m['sig_mos']), 2), f0=round(float(np.median(f0))) if len(f0) else 0, tract=body(y, sr), move=round(float(np.percentile(st, 95) - np.percentile(st, 5)), 1), pauses=pauses, ipa=ipa(z), words=[[x.word.strip(), round(x.start, 2), round(x.end, 2)] for x in w])
    if want: d['match'] = round(difflib.SequenceMatcher(None, ''.join(plain(want)), ''.join(plain(text)), autojunk=False).ratio(), 2)
    d['score'] = round(d['p808'] + d['sig'] + d['conf'] + min(d['move'], 9) / 6 - 4 * (1 - d.get('match', 1)), 2)
    return d
show = lambda d, star=' ': print(f"{star} {os.path.basename(d['file'])} score {d['score']} words {d.get('match', '-')} conf {d['conf']} p808 {d['p808']} sig {d['sig']} pitch {d['f0']} Hz tract {d['tract']} cm moves {d['move']} st, speech {d['start']}-{d['end']} pauses {' '.join('%.2f-%.2f' % tuple(x) for x in d['pauses'])}\n    {d['text']}\n    {d['ipa']}", flush=True)
if a.files:
    for f in a.files: show(judge(f))
else:
    L = json.load(open(a.lines)); rep = {}
    for k in (a.only.split(',') if a.only else L):
        r = sorted((judge(f, L[k]) for f in sorted(glob.glob(f'{a.outdir}/{k}_*.wav'))), key=lambda d: -d['score']); rep[k] = r
        for i, d in enumerate(r): show(d, '*' if i == 0 and d['match'] >= .97 else ' ')
        if not r or max(d['match'] for d in r) < .97: print(f'  {k} REDO or read the transcript: {L[k]}')
    if a.json: json.dump(rep, open(a.json, 'w'), ensure_ascii=False, indent=1)
