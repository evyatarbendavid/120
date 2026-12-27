"""Original music and effects for the house film. 109.09 BPM, so every wipe and cut falls on a beat. python music.py OUT.wav"""
import glob, os, subprocess, sys, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
SR, T, B = 48000, 26.2, .55; N = int(SR * T); R = np.random.default_rng(5); t = np.arange(N) / SR; mix = np.zeros((N + SR * 4, 2))
def flt(x, f, kind='low', o=2): return sosfilt(butter(o, f, kind, fs=SR, output='sos'), x, axis=0)
def add(x, at, g=1., pan=0.):
    i = int(at * SR); x = x if x.ndim == 2 else np.stack([x * np.sqrt((1 - pan) / 2) * 1.414, x * np.sqrt((1 + pan) / 2) * 1.414], 1)
    if i < 0: x = x[-i:]; i = 0
    n = min(len(x), len(bus) - i); bus[i:i + n] += x[:n] * g
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def keys(m, d, v=1.):                                                      # soft electric piano
    k = np.arange(int(SR * (d + 1.2))) / SR; f = hz(m); e = np.exp(-k * 1.5) * np.minimum(k / .004, 1) * np.where(k > d, np.exp(-(k - d) * 7), 1)
    return v * e * (np.sin(2 * np.pi * f * k + 1.3 * v * np.exp(-k * 4) * np.sin(2 * np.pi * 2 * f * k)) + .18 * np.exp(-k * 9) * np.sin(2 * np.pi * 7 * f * k))
def pad(ms, d):
    k = np.arange(int(SR * (d + .8))) / SR; out = np.zeros((len(k), 2))
    for m in ms:
        for c, dt in ((0, -.06), (1, .07), (0, .03), (1, -.035)): ph = R.random() * 7; f = hz(m + dt); out[:, c] += sum(np.sin(2 * np.pi * f * h * k + ph * h) / h ** 1.6 for h in range(1, 7))
    return flt(out, 1500) * (np.minimum(k / .5, 1) * np.clip((d + .8 - k) / .8, 0, 1))[:, None]
CH = [(53, 60, 64, 67, 72), (57, 60, 64, 67, 71), (50, 57, 60, 65, 69), (55, 59, 62, 65, 69)]; RT = [41, 45, 38, 43]                       # Fmaj9 Am9 Dm9 G9
start = lambda b: b * 4 * B - 2 * B                                        # bar b starts here; bar 1 = 1.10 s, bar 3 = 5.50 s (full picture)
bus = np.zeros((N + SR * 4, 2)); music = bus
for b in range(0, 13):
    s, c = start(b), CH[b % 4]; full = b >= 3 and b < 11
    add(pad(c, 4 * B), s, .020 if full else .026)
    for i, (st, idx) in enumerate(((0, 0), (0, 2), (0, 3), (1.5, 1), (1.5, 4), (2.5, 2), (3.0, 3), (3.5, 4))):
        if b >= 1 or st >= 2: add(keys(c[idx] + 12 * (idx == 0), .5, .7 + .3 * R.random()), s + st * B + R.normal(0, .004), .055, (-.5, .4, -.2, .5, .2)[idx])
    if b >= 2:                                                             # answering melody
        for st, m in (((.5, 79), (1.25, 76), (2.75, 74), (3.25, 76)), ((.75, 81), (1.5, 79), (3.0, 76)), ((.5, 77), (1.25, 81), (2.5, 79), (3.5, 74)), ((.75, 74), (2.0, 79), (2.75, 83)))[b % 4]: add(keys(m, .3, .6), s + st * B, .040, .3 * np.sin(m))
# room and echo for the soft instruments
ir = np.stack([R.normal(size=int(SR * 1.8)) * np.exp(-np.arange(int(SR * 1.8)) / SR * 3.6) for _ in range(2)], 1); ir = flt(flt(ir, 5200), 260, 'high'); ir /= np.sqrt((ir ** 2).sum(0))
wet = np.stack([fftconvolve(music[:, i], ir[:, i])[:len(music)] for i in range(2)], 1); dl = np.zeros_like(music); d_ = int(.75 * B * SR); dl[d_:, 0] = music[:-d_, 1] * .28; dl[2 * d_:, 1] += music[:-2 * d_, 0] * .18; soft = music + wet * .55 + dl
f0 = int(5.5 * SR); intro = flt(soft, 900); xf = np.clip((np.arange(len(soft)) / SR - 3.3) / 2.2, 0, 1)[:, None]; soft = intro * (1 - xf) * .80 + soft * xf    # opens up towards the full picture
# drums and bass
bus = np.zeros_like(music); drums = bus; duck = np.ones(len(bus))
k = np.arange(int(.42 * SR)) / SR; kick = np.sin(2 * np.pi * (47 * k + 5.2 * (1 - np.exp(-k * 32)))) * np.exp(-k * 8.5) + .25 * np.exp(-k * 300) * R.normal(size=len(k)); kick = np.tanh(kick * 1.6)
c_ = np.arange(int(.22 * SR)) / SR; clap = flt(R.normal(size=len(c_)), [900, 5200], 'band') * (np.exp(-c_ * 26) + .8 * np.exp(-np.abs(c_ - .012) * 240))
h_ = np.arange(int(.09 * SR)) / SR; hat = flt(R.normal(size=len(h_)), 7200, 'high') * np.exp(-h_ * 60); op = flt(R.normal(size=int(.25 * SR)), 6500, 'high') * np.exp(-np.arange(int(.25 * SR)) / SR * 15)
for b in range(1, 11):
    s = start(b)
    for q in range(4):
        if b >= 3 and not (b == 10 and q > 2): add(kick, s + q * B, .30); i = int((s + q * B) * SR); n = int(.30 * SR); duck[i:i + n] = np.minimum(duck[i:i + n], .45 + .55 * (np.arange(n) / n) ** .8)
        if b >= 3 and q in (1, 3): add(clap, s + q * B, .085, .05)
        if b >= 2: add(op if b >= 3 else hat, s + (q + .5) * B, .045, -.2)
        if b >= 3:
            for e in (0, .25, .5, .75): add(hat, s + (q + e) * B + (.012 if e in (.25, .75) else 0), .030 * (.6 + .6 * R.random()), .25)
bass = np.zeros_like(drums); bus = bass
for b in range(3, 11):
    for st, l, o in ((0, .9, 0), (1.5, .45, 0), (2.25, .5, 12), (3, .7, 0)): k = np.arange(int(l * B * SR)) / SR; f = hz(RT[b % 4] + o); add(np.tanh(1.5 * np.sin(2 * np.pi * f * k) + .35 * np.sin(4 * np.pi * f * k)) * np.minimum(k / .006, 1) * np.clip((l * B - k) / .04, 0, 1), start(b) + st * B, .13)
M = (soft * (.55 + .45 * duck[:, None]) * 1.0 + drums + bass * duck[:, None])[:N]
# ---------- real sounds (EditAtlas library), each placed by its loudest point
import json; C = os.path.expanduser('~/.cache/editatlas-sfx/'); IDX = {q['id']: q['path'] for q in next(v for v in json.load(open(C + 'index.json')).values() if isinstance(v, list))}; bus = np.zeros_like(music); FX = bus
def sfx(i):
    p = C + 'files/' + IDX['sfx-' + i]; return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
def hit(i, at, peak_db, peak_at=None, cut=None, off=0., fade=(.004, .05), tone=None):
    x = sfx(i)[int(off * SR):]; x = x[:int(cut * SR)] if cut else x; x = x * np.minimum(np.arange(len(x)) / SR / fade[0], 1)[:, None] * np.clip((len(x) - np.arange(len(x))) / SR / fade[1], 0, 1)[:, None]
    if tone: x = flt(x, tone)
    x = x / np.abs(x).max() * 10 ** (peak_db / 20); add(x, at - (np.abs(x).max(1).argmax() / SR if peak_at is None else peak_at))
hit('6a077b3cb5', .08, -9)
for i, (c, w) in enumerate(zip((1.1, 2.2, 3.3, 4.4, 5.5), ('9bc4a199d0', '988dafbd36', '3091d8c0a7', 'e396381b0f', 'e02ba5f6c5'))): hit(w, c, -13); hit('154983e9ae', c + .16, -20)
hit('e772ccb923', 5.5, -15); hit('49af997cc1', 5.5, -8); hit('b834614cee', 5.52, -20, 0.)
hit('63e417a80a', 6.6, -12); hit('mi538160', 6.7, -10, 0., 3.9, 2.6, (.25, 1.3), 5200)
hit('fs398750', 11.0, -12); hit('988dafbd36', 12.35, -20)
hit('mi386937', 20.7, -24, 0., 3.0, .3, (.6, 1.2), 4500)
hit('9bc4a199d0', 23.1, -12); hit('6a077b3cb5', 23.12, -9); hit('fs257958', 23.55, -17, 0., .35, 4.02)
for i, s, e, g in (('fs481080', 4.4, 12.3, -29), ('fs481080', 20.0, 23.3, -28), ('fs379925', 22.9, T, -30)): hit(i, s, g, 0., e - s, 1.0, (.5, .6))
OUT = M * .92 + FX[:N]; OUT *= np.minimum(t / .01, 1)[:, None] * np.clip((T - t) / .35, 0, 1)[:, None]; OUT = np.tanh(OUT / np.abs(OUT).max() * 1.15) / np.tanh(1.15) * .92
import wave
with wave.open(sys.argv[1], 'wb') as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((OUT * 32000).astype('<i2').tobytes())
r = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); print('seconds', T, 'music', round(r(M), 1), 'fx', round(r(FX[:N]), 1), [round(r(OUT[int(a * SR):int(b * SR)]), 1) for a, b in ((0, 1.1), (1.1, 5.5), (5.5, 10), (12, 20), (20, 23), (23, 26))])
