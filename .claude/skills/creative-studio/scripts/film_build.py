"""Grade film_911.py frames into pictures:  python film_build.py SOLVE.json OUT.jpg|OUTDIR FRAME.npy... [--cx .5] [--exposure 1] [--size WxH]
A frame with holes (a plate shot) goes into the photo of SOLVE.json, 9:16 window centred at --cx; a full frame (a close-up) is graded alone.
Works in scene light with the camera curve measured from the photo, so close-ups and photo shots match."""
import json
import os
import sys

import cv2
import numpy as np

av = sys.argv[1:]; opt = {}
while any(a.startswith('--') for a in av):
    i = next(i for i, a in enumerate(av) if a.startswith('--')); opt[av[i][2:]] = av[i + 1]; del av[i:i + 2]
sol = json.load(open(av[0])); out, frames = av[1], av[2:]
CX, EXP = float(opt.get('cx', .5)), float(opt.get('exposure', 1)); K = 2.6
FW, IV = {'soft': (lambda s: s / (1 + s), lambda q: q / (1 - q)), 'film': (lambda s: 1 - np.exp(-s), lambda q: -np.log(1 - q)),
          'hard': (lambda s: s / (1 + s ** K) ** (1 / K), lambda q: q / (1 - q ** K) ** (1 / K))}[sol.get('form', 'soft')]
q = {k: list(v) for k, v in sol['curve'].items()}; q['g'][0] = float(q['g'][0] ** .5 * (q['r'][0] * q['b'][0]) ** .25)
SAT = float(sol.get('sat', .72)); _plate = {}


def plate(W, H):
    if (W, H) not in _plate:
        p = cv2.imread(sol['plate']); w = int(round(H * p.shape[1] / p.shape[0])); p = cv2.resize(p, (w, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        x0 = min(max(int(round(CX * w - W / 2)), 0), w - W); p = np.clip(p[:, x0:x0 + W], 0, .992)
        _plate[W, H] = np.stack([IV(p[..., i]) ** (1 / sol['curve'][n][1]) / sol['curve'][n][0] for i, n in enumerate('bgr')], -1)
    return _plate[W, H]


def grade(path, seed=1):
    a = np.load(path).astype(np.float32); H, W = a.shape[:2]; rgb, al = a[..., 2::-1], np.clip(a[..., 3:4], 0, 1)
    lum = rgb.mean(-1, keepdims=True); rgb = lum + (rgb - lum) * np.where(rgb[..., :1] > rgb[..., 2:3], SAT, 1.)
    x = (rgb if al.min() > .99 else plate(W, H) * (1 - al) + rgb) * EXP
    s = np.minimum(np.maximum(rgb * EXP - np.percentile(x, 99.5), 0), 60)
    for sig, k in ((W / 300, .10), (W / 70, .05), (W / 18, .02)):
        x = x + cv2.GaussianBlur(s, (0, 0), sig) * k
    o = np.stack([FW((np.maximum(x[..., i], 1e-7) * q[n][0]) ** q[n][1]) for i, n in enumerate('bgr')], -1)
    yy, xx = np.mgrid[-1:1:H * 1j, -1:1:W * 1j]; o *= (1 - .16 * np.clip(xx ** 2 * .5 + yy ** 2 * .7 - .35, 0, 1))[..., None]     # lens vignette
    o += np.random.default_rng(seed).normal(0, .007, o.shape[:2])[..., None]
    if 'size' in opt:
        o = cv2.resize(o, tuple(int(v) for v in opt['size'].split('x')), interpolation=cv2.INTER_CUBIC)
    return (np.clip(o, 0, 1) * 255 + .5).astype(np.uint8)


if __name__ == '__main__':
    if out.endswith('.jpg'):
        cv2.imwrite(out, grade(frames[0]), [1, 95])
    else:
        os.makedirs(out, exist_ok=True)
        for i, f in enumerate(frames):
            cv2.imwrite(f'{out}/{os.path.basename(f)[:-4]}.png', grade(f, i))
