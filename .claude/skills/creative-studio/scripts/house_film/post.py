"""Joins the rendered keys into the finished film: in-between frames from the motion pass, light-line wipes, titles, colour.
python post.py OUT.mp4 | --test t1,t2,... OUT.jpg"""
import os, subprocess, sys, functools, numpy as np, cv2
cv2.setNumThreads(1); HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from exr import load; from develop import develop, EV
W, H, FPS, T = 1080, 1920, 30, 26.2; YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
#      shot, film start, end, shot time at the start, keys per second
CLIPS = [('full', 0, 1.32, 0, 6), ('blocks', .88, 2.42, .88, 6), ('model', 1.98, 3.52, 1.98, 6), ('mats', 3.08, 4.62, 3.08, 6), ('light', 4.18, 5.72, 4.18, 6), ('full', 5.28, 6.60, 5.28, 6),
         ('car', 6.60, 10.20, 0, 10), ('walk', 10.20, 12.25, 0, 10), ('entry', 11.75, 12.80, 1.55, 10), ('inside', 12.80, 20.20, 0, 10), ('pool', 20.20, 23.34, 0, 10), ('dusk', 22.86, 26.2, 0, 6)]
WIPES = [1.1, 2.2, 3.3, 4.4, 5.5, 23.1]; WD = .44
TITLES = [('hook', .0, .92), ('s1', 1.22, 2.06), ('s2', 2.32, 3.16), ('s3', 3.42, 4.26), ('s4', 4.52, 5.36), ('s5', 5.62, 6.50), ('car', 7.1, 9.7), ('enter', 10.45, 11.7), ('kitchen', 14.7, 16.3), ('living', 16.75, 18.5), ('pool', 20.65, 22.6), ('end', 23.75, 26.2)]
_src = open(f'{HERE}/tour.py').read(); exec(_src[_src.index('FRONT = ['):_src.index("cam = D.objects.new('cam'")])                    # SHOTS and path() of the camera
def camera(shot, k, r):
    v = path({'entry': 'walk', 'dusk': 'dusk'}.get(shot, 'front' if r == 6 else shot), k / r); c, d = v[:3], v[3:6] - v[:3]; d /= np.linalg.norm(d); x = np.cross(d, (0, 0, 1)); x /= np.linalg.norm(x)
    return c, np.stack([x, np.cross(x, d), -d], 1), v[6] / 36 * H
def depth(flow, A, B):                                                     # how far each pixel is, from its move between two known cameras
    (ca, Ra, fa), (cb, Rb, fb) = A, B; d = np.stack([(XX - W / 2) / fa, (H / 2 - YY) / fa, -np.ones_like(XX)], -1) @ (Rb.T @ Ra).T.astype(np.float32); o = Rb.T @ (ca - cb)
    X, Y = (XX + flow[..., 0] - W / 2) / fb, (H / 2 - YY - flow[..., 1]) / fb; n1, d1, n2, d2 = o[0] + X * o[2], d[..., 0] + X * d[..., 2], o[1] + Y * o[2], d[..., 1] + Y * d[..., 2]
    z = -(n1 * d1 + n2 * d2) / np.maximum(d1 * d1 + d2 * d2, 1e-9); return np.where((z > .02) & (z < 300), z, 300).astype(np.float32)
def clean(f):                                                             # outline pixels mix two moves: give them the move of the side they are closest to
    f = np.stack([cv2.medianBlur(f[..., i].astype(np.float32), 3) for i in (0, 1)], -1); k = np.ones((3, 3), np.uint8); sp = np.max(cv2.dilate(f, k) - cv2.erode(f, k), -1); bad = sp > 1.5 + .04 * np.hypot(f[..., 0], f[..., 1])
    best, out = np.full(bad.shape, 1e9, np.float32), f.copy()
    for r in (2, 3):
        for dy, dx in ((-r, 0), (r, 0), (0, -r), (0, r), (-r, -r), (-r, r), (r, -r), (r, r)):
            M = np.float32([[1, 0, dx], [0, 1, dy]]); g = cv2.warpAffine(f, M, bad.shape[::-1], flags=cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE); gb = cv2.warpAffine(bad.astype(np.uint8), M, bad.shape[::-1], flags=cv2.INTER_NEAREST, borderValue=1)
            e = np.hypot(*(g - f).transpose(2, 0, 1)) + 1e6 * gb + (r - 2) * .5; q = bad & (e < best); best[q] = e[q]; out[q] = g[q]
    return out, cv2.dilate(bad.astype(np.uint8), k)
RATE = {c[0]: c[4] for c in CLIPS}
@functools.lru_cache(10)
def key(shot, k):
    p = f'{HERE}/frames/{shot}_{k:04d}.exr'
    while not os.path.exists(p): k -= 1; p = f'{HERE}/frames/{shot}_{k:04d}.exr'; assert k >= 0, shot
    x, v = load(p); h, w = x.shape[:2]; s = np.float32(W / w); v = np.nan_to_num(v); up = lambda a: cv2.resize(a, (W, H), interpolation=cv2.INTER_NEAREST)
    (f, e1), (g, e2) = clean(np.stack([-v[..., 2], v[..., 3]], -1)), clean(np.stack([v[..., 0], -v[..., 1]], -1)); f, g, e = up(f) * s, up(g) * s, 1 - cv2.resize(np.maximum(e1, e2).astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR); r = RATE[shot]; C = [camera(shot, max(k + i, 0), r) for i in (-1, 0, 1)]
    return (develop(x, shot), e), (f, depth(f, C[1], C[2])), (g, depth(g, C[1], C[0]))                                   # picture, (move, distance) towards the next key and towards the one before
_key = key
def carry(z, A, B):                                                        # exact move of a still scene, from distance and two cameras
    (ca, Ra, fa), (cb, Rb, fb) = A, B; P = np.stack([(XX - W / 2) / fa * z, (H / 2 - YY) / fa * z, -z], -1) @ (Rb.T @ Ra).T.astype(np.float32) + (Rb.T @ (ca - cb)).astype(np.float32); q = np.maximum(-P[..., 2], 1e-3); return np.stack([P[..., 0] / q * fb + W / 2 - XX, H / 2 - P[..., 1] / q * fb - YY], -1).astype(np.float32)
@functools.lru_cache(10)
def key(shot, k):
    q = f'{HERE}/zframes/{shot}_{k:04d}.exr'; p = f'{HERE}/frames/{shot}_{k:04d}.exr'
    if not (os.path.exists(q) and os.path.exists(p)): return _key(shot, k)
    x, _ = load(p); z0 = np.clip(np.nan_to_num(load(q, 'Depth.Z', 'Depth.V'), posinf=300), .02, 300); n = np.ones((3, 3), np.uint8); near = cv2.erode(z0, n); e = cv2.dilate(((cv2.dilate(z0, n) - near) > .06 * near + .05).astype(np.uint8), n)
    z = cv2.resize(z0, (W, H), interpolation=cv2.INTER_NEAREST); e = 1 - cv2.resize(e.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR); r = RATE[shot]; C = [camera(shot, max(k + i, 0), r) for i in (-1, 0, 1)]
    m = np.clip((k / r - 5.6) / 1.8, 0, 1) if shot == 'inside' else 0.; return (develop(x, shot, ev=EV[shot] * (1 - m) + EV['pool'] * m), e), (carry(z, C[1], C[2]), z), (carry(z, C[1], C[0]), z)
def rm(a, x, y, i=cv2.INTER_LINEAR): return cv2.remap(a, x, y, i, borderMode=cv2.BORDER_REPLICATE)
def push(fz, u):                                                           # carry every pixel's move to its place at time u; the nearest surface wins
    f, z = fz; q = np.minimum(np.log2(z + .02) * 2600 + 15000, 65000).astype(np.uint16).ravel(); o = np.argsort(-q.astype(np.int32), kind='stable') if False else np.argsort(65535 - q, kind='stable'); x, y = (XX + u * f[..., 0]).ravel()[o], (YY + u * f[..., 1]).ravel()[o]
    F, Z = np.zeros((H * W, 2), np.float32), np.full(H * W, 1e6, np.float32); fo, zo = f.reshape(-1, 2)[o], z.ravel()[o]
    X0, Y0 = np.floor(x).astype(np.int32), np.floor(y).astype(np.int32); xi = np.stack([X0, X0 + 1, X0, X0 + 1], 1).ravel(); yi = np.stack([Y0, Y0, Y0 + 1, Y0 + 1], 1).ravel(); ok = (xi >= 0) & (xi < W) & (yi >= 0) & (yi < H); j = (yi * W + xi)[ok]; n = np.repeat(np.arange(len(x)), 4)[ok]
    F[j] = fo[n]; Z[j] = zo[n]; F, Z = F.reshape(H, W, 2), Z.reshape(H, W); hole = Z > 9e5
    if hole.any():                                                         # pin holes from stretching are closed, real gaps stay marked
        w = cv2.blur((~hole).astype(np.float32), (5, 5)); small = hole & (w > .45); Ff = cv2.blur(np.where(hole[..., None], 0, F), (5, 5)) / np.maximum(w, 1e-3)[..., None]; Zf = cv2.blur(np.where(hole, 0, Z), (5, 5)) / np.maximum(w, 1e-3); F[small] = Ff[small]; Z[small] = Zf[small]
    return F, Z
def between(shot, kt):
    k = int(np.floor(kt + 1e-6)); u = kt - k
    if u < 1e-3 and k > 0 and os.path.exists(f'{HERE}/frames/{shot}_{k - 1:04d}.exr'): k, u = k - 1, 1.
    (A, ea), fa, _ = key(shot, k); (B, eb), _, fb = key(shot, k + 1); h, w = A.shape[:2]; sx, sy = w / W, h / H; L = cv2.INTER_CUBIC; Fa, Za = push(fa, u); Fb, Zb = push(fb, 1 - u)
    ga, gb = Za > 9e5, Zb > 9e5; both = ~ga & ~gb; same = both & (np.abs(Za - Zb) < .06 * np.minimum(Za, Zb) + .03) | both & (np.hypot(Fa[..., 0] + Fb[..., 0], Fa[..., 1] + Fb[..., 1]) < 3)
    Fa = np.where(ga[..., None], -Fb, Fa); Fb = np.where(gb[..., None], -Fa, Fb)
    a = rm(A, (XX - u * Fa[..., 0] + .5) * sx - .5, (YY - u * Fa[..., 1] + .5) * sy - .5, L); b = rm(B, (XX - (1 - u) * Fb[..., 0] + .5) * sx - .5, (YY - (1 - u) * Fb[..., 1] + .5) * sy - .5, L)
    ea, eb = rm(ea, XX - u * Fa[..., 0], YY - u * Fa[..., 1]) + .02, rm(eb, XX - (1 - u) * Fb[..., 0], YY - (1 - u) * Fb[..., 1]) + .02      # outline pixels carry a trace of the other surface: trust the key where this spot is not on an outline
    ua = .5 + (.5 - u) * .9; ua = ua * ea / (ua * ea + (1 - ua) * eb); m = np.where(same, ua, np.where(ga & ~gb, 0., np.where(gb & ~ga, 1., np.where(both, (Za < Zb).astype(np.float32), ua)))).astype(np.float32)
    outa = (XX - u * Fa[..., 0] < 0) | (XX - u * Fa[..., 0] > W - 1) | (YY - u * Fa[..., 1] < 0) | (YY - u * Fa[..., 1] > H - 1); outb = (XX - (1 - u) * Fb[..., 0] < 0) | (XX - (1 - u) * Fb[..., 0] > W - 1) | (YY - (1 - u) * Fb[..., 1] < 0) | (YY - (1 - u) * Fb[..., 1] > H - 1)
    m = np.where(outa & ~outb, 0, np.where(outb & ~outa, 1, m)).astype(np.float32); m = cv2.GaussianBlur(m, (0, 0), 1.3)[..., None]; return a * m + b * (1 - m), (Fa * m - Fb * (1 - m)).astype(np.float32)
def shot_at(c, t):
    s, t0, t1, o, r = c; img, mv = between(s, (t - t0 + o) * r); step = r / FPS * .36                                                      # shutter: a bit over a third of the frame
    d = np.percentile(np.hypot(mv[..., 0], mv[..., 1])[::4, ::4], 97) * step
    if d > 1.2:
        n = int(np.clip(np.ceil(d / 2.5), 3, 17)); mv = cv2.blur(mv, (7, 7)); acc = np.zeros_like(img)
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
