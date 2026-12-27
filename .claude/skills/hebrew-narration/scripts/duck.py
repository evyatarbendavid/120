"""Voice over music:  duck.py voice.wav music.wav premix.wav [--voice-lufs -15.6] [--music-lufs -22] [--lift "0:0,7:2,29:-3"]
The music makes room by the voice's own envelope (about 5 dB, more in the speech band) and returns between lines.
--lift moves the music level over time: seconds:dB pairs."""
import argparse, numpy as np, pyloudnorm as pl, soundfile as sf
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import butter, sosfiltfilt
p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
for x in ('voice', 'music', 'out'): p.add_argument(x)
p.add_argument('--voice-lufs', type=float, default=-15.6); p.add_argument('--music-lufs', type=float, default=-22.); p.add_argument('--duck', type=float, default=5.); p.add_argument('--lift', default='0:0'); a = p.parse_args()
v, sr = sf.read(a.voice, always_2d=True); m, sr2 = sf.read(a.music, always_2d=True); assert sr == sr2, 'same sample rate needed'
v, m = (np.repeat(x, 2, 1) if x.shape[1] == 1 else x for x in (v, m)); n = len(v); m = np.pad(m, ((0, max(0, n - len(m))), (0, 0)))[:n]
M = pl.Meter(sr); v = v * 10 ** ((a.voice_lufs - M.integrated_loudness(v)) / 20); T, G = zip(*[tuple(map(float, x.split(':'))) for x in a.lift.split(',')])
m = m * 10 ** (np.interp(np.arange(n) / sr, T, G) / 20)[:, None]; m *= 10 ** ((a.music_lufs - M.integrated_loudness(m)) / 20)
h = sr // 100; e = np.abs(v).max(1)[:n // h * h].reshape(-1, h).max(1); d = maximum_filter1d((e > .02).astype(float), 31); d = uniform_filter1d(uniform_filter1d(d, 23), 17); d = np.interp(np.arange(n), np.arange(len(d)) * h + h / 2, d)
band = sosfiltfilt(butter(1, [900, 4200], 'band', fs=sr, output='sos'), m, axis=0); m = (m - band * (.42 * d)[:, None]) * 10 ** (-a.duck * d / 20)[:, None]
o = v + m; pk = np.abs(o).max(); s = d > .9; r = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
print(f'mix {M.integrated_loudness(o):.1f} LUFS, peak {pk:.2f}; while speaking: voice {r(v[s]):.1f} dB, music {r(m[s]):.1f} dB; music alone {r(m[d < .1]):.1f} dB; speech covers {s.mean():.0%}')
sf.write(a.out, o / max(1, pk / .97), sr, subtype='PCM_24')
