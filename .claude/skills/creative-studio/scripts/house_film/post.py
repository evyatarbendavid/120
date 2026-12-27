"""Joins the rendered keys into the finished film: in-between frames from the motion pass, light-line wipes, titles, colour.
python post.py OUT.mp4 | --test t1,t2,... OUT.jpg"""
import os, subprocess, sys, functools, numpy as np, cv2
cv2.setNumThreads(1); HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from exr import load; from develop import develop
W, H, FPS, T = 1080, 1920, 30, 26.2; YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
#      shot, film start, end, shot time at the start, keys per second
CLIPS = [('full', 0, 1.32, 0, 6), ('blocks', .88, 2.42, .88, 6), ('model', 1.98, 3.52, 1.98, 6), ('mats', 3.08, 4.62, 3.08, 6), ('light', 4.18, 5.72, 4.18, 6), ('full', 5.28, 6.60, 5.28, 6),
         ('car', 6.60, 10.20, 0, 10), ('walk', 10.20, 12.25, 0, 10), ('entry', 11.75, 12.80, 1.55, 10), ('inside', 12.80, 20.20, 0, 10), ('pool', 20.20, 23.34, 0, 10), ('dusk', 22.86, 26.2, 0, 6)]
WIPES = [1.1, 2.2, 3.3, 4.4, 5.5, 23.1]; WD = .44
TITLES = [('hook', .0, .92), ('s1', 1.22, 2.06), ('s2', 2.32, 3.16), ('s3', 3.42, 4.26), ('s4', 4.52, 5.36), ('s5', 5.62, 6.50), ('car', 7.1, 9.7), ('enter', 10.45, 11.7), ('kitchen', 14.7, 16.3), ('living', 16.75, 18.5), ('pool', 20.65, 22.6), ('end', 23.75, 26.2)]
@functools.lru_cache(10)
def key(shot, k):
    p = f'{HERE}/frames/{shot}_{k:04d}.exr'
    while not os.path.exists(p): k -= 1; p = f'{HERE}/frames/{shot}_{k:04d}.exr'; assert k >= 0, shot
    x, v = load(p); h, w = x.shape[:2]; s = np.float32(W / w); v = np.nan_to_num(v); up = lambda a: cv2.resize(a, (W, H), interpolation=cv2.INTER_LINEAR)
    return develop(x, shot), np.stack([up(-v[..., 2]) * s, up(v[..., 3]) * s], -1), np.stack([up(v[..., 0]) * s, up(-v[..., 1]) * s], -1)   # picture, move to the next key, move to the one before
def rm(a, x, y, i=cv2.INTER_LINEAR): return cv2.remap(a, x, y, i, borderMode=cv2.BORDER_REPLICATE)
def pull(flow, u):                                                         # where in the key does each output pixel come from
    fx, fy = u * flow[..., 0], u * flow[..., 1]; x, y = XX - fx, YY - fy
    for _ in range(4): f = rm(flow, x, y); x, y = XX - u * f[..., 0], YY - u * f[..., 1]
    f = rm(flow, x, y); res = np.hypot(x + u * f[..., 0] - XX, y + u * f[..., 1] - YY); out = np.maximum(np.maximum(-x, x - W + 1), np.maximum(-y, y - H + 1)); return x, y, np.exp(-res * res * .5) * np.exp(-np.maximum(out, 0) * .5), f
def between(shot, kt):
    k = int(np.floor(kt + 1e-6)); u = kt - k; A, fa, _ = key(shot, k)
    if u < 1e-3: k, u = (k - 1, 1 - 1e-3) if k > 0 and os.path.exists(f'{HERE}/frames/{shot}_{k - 1:04d}.exr') else (k, 0)
    A, fa, _ = key(shot, k); B, _, fb = key(shot, k + 1); h, w = A.shape[:2]; sx, sy = w / W, h / H
    xa, ya, ca, ma = pull(fa, u); xb, yb, cb, mb = pull(fb, 1 - u); L = cv2.INTER_CUBIC
    a = rm(A, (xa + .5) * sx - .5, (ya + .5) * sy - .5, L); b = rm(B, (xb + .5) * sx - .5, (yb + .5) * sy - .5, L)
    agree = np.exp(-((ma[..., 0] + mb[..., 0]) ** 2 + (ma[..., 1] + mb[..., 1]) ** 2) / 18)                                                 # both keys see the same surface here
    near = np.hypot(ma[..., 0], ma[..., 1]) - np.hypot(mb[..., 0], mb[..., 1])                                                               # otherwise the faster (nearer) one wins
    ua = .5 + (.5 - u) * .8; wa = (.01 + ca) * (agree * ua + (1 - agree) * (ua * .3 + .7 / (1 + np.exp(-near * 1.5)))); wb = (.01 + cb) * (agree * (1 - ua) + (1 - agree) * ((1 - ua) * .3 + .7 / (1 + np.exp(near * 1.5))))
    m = cv2.GaussianBlur((wa / (wa + wb)).astype(np.float32), (0, 0), 1.2)[..., None]; return a * m + b * (1 - m), (ma * m - mb * (1 - m)).astype(np.float32)
def shot_at(c, t):
    s, t0, t1, o, r = c; img, mv = between(s, (t - t0 + o) * r); step = r / FPS * .5; n = 5                                                    # half-frame shutter along the motion
    d = np.hypot(mv[..., 0], mv[..., 1]) * step
    if np.percentile(d, 95) > 1.2:
        mv = cv2.blur(mv, (9, 9)); acc = np.zeros_like(img)
        for i in range(n): q = (i / (n - 1) - .5) * step; acc += rm(img, XX + mv[..., 0] * q, YY + mv[..., 1] * q)
        img = acc / n
    return img
def ease(u): u = min(max(u, 0), 1); return u * u * (3 - 2 * u)
def wipe(a, b, u, warm):                                                   # a diagonal line of light that leaves the next stage behind it
    c, s = np.cos(.42), np.sin(.42); d = (XX * c + YY * s); lo, hi = -160., W * c + H * s + 160; p = lo + (hi - lo) * ease(u); d = d - p; k = np.clip(.5 - d / 3, 0, 1)[..., None]; x = b * k + a * (1 - k)
    g = np.exp(-(d / 5) ** 2) * 1.0 + np.exp(-np.abs(d) / 26) * .42 + np.exp(-np.abs(d) / 120) * .13; col = np.array([1., .80, .48] if warm else [.86, .95, 1.], np.float32); return x + g[..., None] * (col * .85 + .15)
OV = {}
def title(x, name, t, t0, t1):
    if name not in OV: q = cv2.imread(f'{HERE}/ov/{name}.png', -1).astype(np.float32) / 255; OV[name] = (q[..., 2::-1], q[..., 3:])
    c, a = OV[name]; i, o = min((t - t0) / .22, 1), min((t1 - t) / .16, 1) if t1 < T else 1; i = 1 if name == 'hook' else 1 - (1 - max(i, 0)) ** 3; dy = (1 - i) * 46
    if dy > .3: M = np.float32([[1, 0, 0], [0, 1, dy]]); c, a = cv2.warpAffine(c, M, (W, H)), cv2.warpAffine(a, M, (W, H))[..., None]
    a = a * i * max(o, 0); return x * (1 - a) + c * a
RN = np.random.default_rng(3).normal(size=(H + 64, W + 64)).astype(np.float32); RN = cv2.GaussianBlur(RN, (0, 0), .7); RN /= RN.std(); VG = 1 - .20 * np.clip(np.hypot((XX - W / 2) / W, (YY - H / 2) / H) / .7, 0, 1)[..., None] ** 2.4
def frame(i):
    t = i / FPS; on = [c for c in CLIPS if c[1] - 1e-6 <= t < c[2] - 1e-6]; w = [q for q in WIPES if abs(t - q) < WD / 2]
    if w and len(on) == 2: x = wipe(shot_at(on[0], t), shot_at(on[1], t), (t - w[0]) / WD + .5, w[0] > 20 or w[0] == 5.5)
    elif len(on) == 2 and 'entry' in (on[0][0], on[1][0]): m = ease((t - 11.75) / .5); x = shot_at(on[0], t) * (1 - m) + shot_at(on[1], t) * m
    elif len(on) == 2: x = shot_at(on[0] if t < next(q for q in WIPES if on[1][1] - .1 < q < on[0][2] + .1) else on[1], t)
    else: x = shot_at(on[-1] if on else CLIPS[-1], t)
    x = x.astype(np.float32); x = x + (x - cv2.GaussianBlur(x, (0, 0), 1.6)) * .55; x = x * VG
    j = i * 7919; gx, gy = j % 64, (j // 64) % 64; l = x.mean(2, keepdims=True); x = x + RN[gy:gy + H, gx:gx + W, None] * .011 * (1 - np.abs(np.clip(l, 0, 1) - .45))
    for n, a, b in TITLES:
        if a <= t < b: x = title(x, n, t, a, b)
    return (np.clip(x, 0, 1)[..., ::-1] * 255 + .5).astype(np.uint8)
if __name__ == '__main__':
    if sys.argv[1] == '--test':
        ims = [cv2.resize(frame(int(round(float(q) * FPS))), (405, 720), interpolation=cv2.INTER_AREA) for q in sys.argv[2].split(',')]; n = 6; ims += [ims[0] * 0] * (-len(ims) % n); cv2.imwrite(sys.argv[3], np.vstack([np.hstack(ims[a:a + n]) for a in range(0, len(ims), n)])); sys.exit()
    a, b, OUT = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '8', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', OUT], stdin=subprocess.PIPE)
    for i in range(a, b): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); sys.exit(p.wait())
