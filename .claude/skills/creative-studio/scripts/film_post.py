"""Turns the linear EXR frames of film.py into finished pictures: depth fog, rain, spray, bloom, film tone, grain.
Everything is placed in world space and tested against the render's depth, so rain passes behind the car.
"""
import math
import os

import cv2
import numpy as np
import OpenEXR

FPS, SPEED, TOTAL, LENS, SENSOR = 24, 9.0, 540, 46.0, 36.0


def load(path):
    color = depth = None
    with OpenEXR.File(path) as f:
        for part in f.parts:
            for name, ch in part.channels.items():
                if name.endswith('.Combined'):
                    color = ch.pixels
                elif 'Depth' in name:
                    depth = ch.pixels
    return np.nan_to_num(color[..., :3].astype(np.float32), posinf=100), np.minimum(np.squeeze(depth).astype(np.float32), 1e4)


def camera_at(frame):  # the same path as film.py
    t = max(0.0, min(1.0, frame / TOTAL))
    e = t * t * (3 - 2 * t)
    az, dist, h = math.radians(36 - 27 * e), 9.6 - 3.5 * e, 1.45 - 0.72 * e
    y = -SPEED * frame / FPS
    s = 0.010
    loc = np.array([math.sin(az) * dist + s * math.sin(frame * .9), y + .7 + math.cos(az) * dist, h + s * math.sin(frame * 1.31 + 1)])
    tgt = np.array([.05, y + .75 + .6 * e, 1.30 - .20 * e])
    f = (tgt - loc) / np.linalg.norm(tgt - loc)
    r = np.cross(f, [0, 0, 1.0]); r /= np.linalg.norm(r)
    return loc, np.stack([r, np.cross(r, f), f])


def project(p, frame, w, h):
    loc, m = camera_at(frame)
    q = (p - loc) @ m.T
    z = np.maximum(q[:, 2], 1e-3)
    k = LENS / SENSOR * max(w, h)
    return np.stack([w / 2 + q[:, 0] / z * k, h / 2 - q[:, 1] / z * k], 1), q[:, 2], k


def blur(img, s):
    return cv2.GaussianBlur(img, (0, 0), s)


def rain(img, depth, frame, amount):
    """streaks: each drop projected at shutter open and close, additive, hidden behind nearer objects"""
    h, w = depth.shape
    rs = np.random.RandomState(5)
    n = int(9000 * amount)
    loc, m = camera_at(frame)
    box = np.array([11.0, 26.0, 9.0])
    seed, v = rs.rand(n, 3), np.array([0.6, 1.5, -8.8]) * (0.85 + 0.3 * rs.rand(n, 1))
    t = frame / FPS
    origin = np.array([loc[0] - box[0] / 2, loc[1] - box[1] + 1.0, -0.2])
    p = np.mod(seed * box + v * t - origin, box) + origin
    a, za, _ = project(p, frame, w, h)
    b, zb, _ = project(p + v / FPS * 0.55, frame + 0.55, w, h)
    layer = np.zeros((h, w), np.float32)
    ok = (za > 0.7) & (zb > 0.7)
    lum = blur(cv2.resize(img.mean(2), (w // 8, h // 8), interpolation=cv2.INTER_AREA), 5)
    lum = cv2.resize(lum, (w, h))
    for (x0, y0), (x1, y1), z in zip(a[ok], b[ok], za[ok]):
        xi, yi = int((x0 + x1) / 2), int((y0 + y1) / 2)
        if not (0 <= xi < w and 0 <= yi < h) or depth[yi, xi] < z:
            continue
        one = min(0.6, 1.2 / z) * (0.07 + 1.5 * min(lum[yi, xi], 0.9))
        tmp_t = 1 if z > 1.6 else 2
        cv2.line(layer, (int(x0 * 8), int(y0 * 8)), (int(x1 * 8), int(y1 * 8)), float(one), tmp_t, cv2.LINE_AA, 3)
    return img + blur(layer, 0.6)[..., None] * np.array([0.80, 0.90, 1.0], np.float32) * 0.75


_puffs = None


def puffs():
    global _puffs
    if _puffs is None:
        rs = np.random.RandomState(3)
        _puffs = []
        yy, xx = np.mgrid[-1:1:96j, -1:1:96j]
        fall = np.clip(1 - (xx ** 2 + yy ** 2), 0, 1) ** 1.6
        for _ in range(8):
            n = sum(cv2.resize(rs.rand(c, c).astype(np.float32), (96, 96), interpolation=cv2.INTER_CUBIC) / 2 ** i for i, c in enumerate((4, 8, 16)))
            _puffs.append((fall * np.clip(n - 0.35, 0, 1.3)).astype(np.float32))
    return _puffs


def spray(img, depth, frame, amount):
    """soft water mist thrown up by the tyres; it hangs in the air while the car drives on"""
    h, w = depth.shape
    lit = cv2.resize(blur(cv2.resize(img, (w // 8, h // 8), interpolation=cv2.INTER_AREA), 9), (w, h))
    items = []
    for wheel, (wx, wy) in enumerate(((-.82, 1.62), (.82, 1.62), (-.84, -1.72), (.84, -1.72))):
        for age in range(0, 26):
            for k in range(3 if wheel < 2 else 1):
                rs = np.random.RandomState(((int(frame) - age) * 13 + wheel) * 7 + k)
                a = (age + frame % 1) / FPS
                born = -SPEED * (frame - age) / FPS
                g = rs.rand(6)
                # carried along with the car at first, then left behind
                drag = SPEED * 0.60 * (1 - math.exp(-a * 2.2)) / 2.2
                p = [wx + np.sign(wx) * (0.05 + a * (0.25 + g[0] * 0.9)), born + wy + 0.34 - drag + (g[1] - .5) * .4,
                     0.12 + a * (0.5 + 1.5 * g[2]) * (1 - 0.35 * a)]
                items.append((p, 0.16 + a * (0.75 + 0.5 * g[3]), math.exp(-a * 2.4) * min(1, a * 9) * (0.6 + .6 * g[4]), int(g[5] * 8)))
    pos, z, k = project(np.array([i[0] for i in items]), frame, w, h)
    for j in np.argsort(-z):
        if z[j] < 1.2:
            continue
        rad = int(items[j][1] * k / z[j])
        x, y = int(pos[j, 0]), int(pos[j, 1])
        x0, x1, y0, y1 = max(0, x - rad), min(w, x + rad), max(0, y - rad), min(h, y + rad)
        if x1 - x0 < 2 or y1 - y0 < 2 or rad < 2:
            continue
        s = cv2.resize(puffs()[items[j][3]], (2 * rad, 2 * rad))[y0 - y + rad:y1 - y + rad, x0 - x + rad:x1 - x + rad]
        soft = np.clip((depth[y0:y1, x0:x1] - z[j]) / 0.5 + 0.5, 0, 1)
        al = (np.clip(s * soft * items[j][2] * 0.22 * amount, 0, 1))[..., None]
        c = lit[y0:y1, x0:x1] * 1.25 + np.array([0.018, 0.022, 0.030], np.float32)
        img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - al) + c * al
    return img


def fog(img, depth, color, density, start=6.0):
    # leaves and blurred edges have noisy depth: smooth it, and treat the sky like the far trees
    d = blur(cv2.medianBlur(np.minimum(depth, 150), 5), 1.5)
    f = 1 - np.exp(-np.maximum(d - start, 0) * density)
    f = np.minimum(f, 0.93)[..., None]
    return img * (1 - f) + np.array(color, np.float32) * f


def bloom(img, amount):
    h, w = img.shape[:2]
    hot = np.maximum(img - 0.9, 0)
    hot = hot / (1 + hot.max(2, keepdims=True) / 14)
    out = np.zeros_like(img)
    for s, k in ((2, .5), (6, .30), (16, .22), (44, .16)):
        d = 1 if s < 6 else 4
        small = cv2.resize(hot, (w // d, h // d), interpolation=cv2.INTER_AREA) if d > 1 else hot
        out += k * cv2.resize(blur(small, s * h / 960 / d), (w, h))
    return img + out * amount


_IN = np.array([[.842479062253094, .0423282422610123, .0423756549057051], [.0784335999999992, .878468636469772, .0784336],
                [.0792237451477643, .0791661274605434, .879142973793104]], np.float32)
_OUT = np.array([[1.19687900512017, -.0528968517574562, -.0529716355144438], [-.0980208811401368, 1.15190312990417, -.0980434501171241],
                 [-.0990297440797205, -.0989611768448433, 1.15107367264116]], np.float32)


def agx(x, sat=1.18, power=1.12):
    """Blender-like filmic response (the public AgX approximation), returns display sRGB"""
    v = np.maximum(x @ _IN, 1e-10)
    v = np.clip((np.log2(v) + 12.47393) / (4.026069 + 12.47393), 0, 1)
    v2, v4 = v * v, (v * v) ** 2
    v = 15.5 * v4 * v2 - 40.14 * v4 * v + 31.96 * v4 - 6.868 * v2 * v + .4298 * v2 + .1191 * v - .00232
    v = np.maximum(v, 0) ** power
    lum = v @ np.array([.2126, .7152, .0722], np.float32)
    v = lum[..., None] + sat * (v - lum[..., None])
    return np.clip(v @ _OUT, 0, 1)


LOOK = {  # stage: exposure, fog colour+density, bloom, vignette, grain
    1: (1.0, None, 0, 0, 0), 2: (1.0, None, 0, 0, 0), 3: (1.0, None, 0, 0, 0), 4: (1.05, None, 0, 0, 0),
    5: (1.05, ((.50, .60, .74), .0030), 0, 0, 0),
    6: (1.25, ((.050, .050, .085), .0065), .35, .15, 0),
    7: (1.85, ((.030, .038, .056), .0085), .45, .25, .4),
    8: (2.05, ((.034, .042, .062), .0115), 1.0, .55, .8),
}


def finish(path, stage, frame, size=(1080, 1920)):
    return grade(*load(path), stage, frame, size)


def grade(img, depth, stage, frame, size=(1080, 1920)):
    exposure, haze, glow, vig, grain = LOOK[stage]
    if haze:
        img = fog(img, depth, *haze)
    if stage >= 7:
        img = spray(img, depth, frame, 1.0)
        img = rain(img, depth, frame, 1.0)
    img = img * exposure
    if glow:
        img = bloom(img, glow)
    img = np.minimum(img, 6)
    img = cv2.resize(img, size, interpolation=cv2.INTER_LINEAR)
    img = np.maximum(img, 0)
    h, w = img.shape[:2]
    if vig:
        yy, xx = np.mgrid[-1:1:h * 1j, -1:1:w * 1j].astype(np.float32)
        img *= (1 - vig * 0.55 * np.clip(xx ** 2 * .6 + yy ** 2 * .7 - .25, 0, 1))[..., None]
    out = agx(img, *((1.30, 1.34) if stage >= 7 else (1.22, 1.20) if stage == 6 else (1.18, 1.12)))
    sharp = out + 0.45 * (out - blur(out, 1.6))
    if grain:
        g = np.random.RandomState(int(frame)).randn(h // 2, w // 2).astype(np.float32)
        sharp += cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC)[..., None] * 0.014 * grain
    return (np.clip(sharp, 0, 1) * 255 + .5).astype(np.uint8)


if __name__ == '__main__':  # contact check: film_post.py out.jpg frame.exr ...
    import re
    import sys
    tiles = []
    for p in sys.argv[2:]:
        st, fr = map(int, re.search(r's(\d)_(\d+)', os.path.basename(p)).groups())
        tiles.append(finish(p, st, fr, (540, 960)))
    cv2.imwrite(sys.argv[1], np.hstack(tiles)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 92])
