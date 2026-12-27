"""Put the rendered car into the photo:  python photo_grade.py SOLVE.json RENDER.npy OUT.jpg [crop x0,y0,x1,y1 as 0..1] [grain]
Works in scene light: photo -> light (inverse camera curve), add the car and its shadow, -> pixels with the same curve."""
import json
import sys

import cv2
import numpy as np

sol, a = json.load(open(sys.argv[1])), np.load(sys.argv[2])
H, W = a.shape[:2]
p = cv2.imread(sol['plate']); ph = int(round(p.shape[1] * H / W)); y0 = (p.shape[0] - ph) // 2
p = cv2.resize(p[max(y0, 0):y0 + ph], (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
q = sol['curve']; q['g'][0] = float(q['g'][0] ** .5 * (q['r'][0] * q['b'][0]) ** .25)      # keep the photo's warmth, halve its green/magenta error
rgb, al = a[..., 2::-1], np.clip(a[..., 3:4], 0, 1)
SAT = float(sol.get('sat', .72))                                            # the photo's sky fill is calmer than the raw HDRI's
lum = rgb.mean(-1, keepdims=True); rgb = lum + (rgb - lum) * np.where(rgb[..., :1] > rgb[..., 2:3], SAT, 1.)     # only where it is bluish
o = np.empty_like(p); K = 2.6
FWD = {'soft': lambda s: s / (1 + s), 'film': lambda s: 1 - np.exp(-s), 'hard': lambda s: s / (1 + s ** K) ** (1 / K)}[sol.get('form', 'soft')]
INV = {'soft': lambda q: q / (1 - q), 'film': lambda q: -np.log(1 - q), 'hard': lambda q: q / (1 - q ** K) ** (1 / K)}[sol.get('form', 'soft')]
lin = np.empty_like(p)
for i, n in enumerate('bgr'):
    g, c = sol['curve'][n]; q = np.clip(p[..., i], 0, .992); lin[..., i] = INV(q) ** (1 / c) / g
x = lin * (1 - al) + rgb
s = np.maximum(rgb - np.percentile(x, 99.5), 0)                            # light that spills in the lens around very bright points
for sig, k in ((W / 500, .10), (W / 120, .05), (W / 30, .02)):
    x += cv2.GaussianBlur(s, (0, 0), sig) * k
for i, n in enumerate('bgr'):
    g, c = sol['curve'][n]; v = (np.maximum(x[..., i], 1e-7) * g) ** c; o[..., i] = FWD(v)
grain = float(sys.argv[5]) if len(sys.argv) > 5 else .006
o += np.random.default_rng(1).normal(0, grain, o.shape[:2])[..., None] * al
if len(sys.argv) > 4 and sys.argv[4] != '-':
    x0, y0, x1, y1 = (float(v) for v in sys.argv[4].split(',')); o = o[int(y0 * H):int(y1 * H), int(x0 * W):int(x1 * W)]
cv2.imwrite(sys.argv[3], (np.clip(o, 0, 1) * 255 + .5).astype(np.uint8), [1, 95])
