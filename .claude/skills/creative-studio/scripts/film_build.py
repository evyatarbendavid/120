"""Edits the reel: hook split, eight steps with wipes, end question. Odd frames are motion-interpolated.
    python film_build.py FRAMES_DIR OVERLAYS_DIR OUT.mp4 [--test N,N,...]
"""
import os
import subprocess
import sys
from functools import lru_cache
from multiprocessing import Pool

import cv2
import numpy as np

import film_post as fp

SRC, OVER, OUT = sys.argv[1:4]
CUTS = [0, 48, 102, 156, 210, 276, 342, 418, 541]        # step k is on screen in [CUTS[k-1], CUTS[k])
HOOK, FPS, W, H = 44, 24, 1080, 1920
N = HOOK + 541
cv2.setNumThreads(1)


@lru_cache(3)
def linear(stage, frame):
    return fp.load(f'{SRC}/s{stage}_{frame:04d}.exr')


def base(stage, frame):
    if frame % 2 == 0:
        return linear(stage, frame)
    (a, da), (b, db) = linear(stage, frame - 1), linear(stage, frame + 1)
    ga, gb = ((fp.agx(x) @ np.array([.3, .6, .1])) * 255 for x in (a, b))
    flow = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    ga, gb = ga.astype(np.uint8), gb.astype(np.uint8)
    fw, bw = flow.calc(ga, gb, None), flow.calc(gb, ga, None)
    y, x = np.mgrid[0:a.shape[0], 0:a.shape[1]].astype(np.float32)
    warp = lambda im, f: cv2.remap(im, x + f[..., 0] * .5, y + f[..., 1] * .5, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    wa, wb = warp(a, bw), warp(b, fw)
    return (wa + wb) / 2, np.minimum(warp(da, bw), warp(db, fw))


def picture(stage, frame):
    return fp.grade(*base(stage, frame), stage, frame, (W, H)).astype(np.float32)


@lru_cache(12)
def overlay(name):
    im = cv2.imread(f'{OVER}/{name}.png', cv2.IMREAD_UNCHANGED).astype(np.float32)
    return im[..., 2::-1], im[..., 3:] / 255


def put(img, name, alpha):
    if alpha <= 0:
        return img
    rgb, a = overlay(name)
    a = a * min(1, alpha)
    return img * (1 - a) + rgb * a


def split(left, right, x, feather=2.0):
    m = np.clip((np.arange(W) - x) / feather + .5, 0, 1)[None, :, None]
    out = left * (1 - m) + right * m
    glow = np.exp(-((np.arange(W) - x) / 5.0) ** 2)[None, :, None]
    return out + (255 - out) * glow * .9 if -5 < x < W + 5 else out


ease = lambda t: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, t)))


def frame(i):
    if i < HOOK:
        f = 400 + i
        x = W * (.5 + .16 * np.sin(i / HOOK * 2 * np.pi))
        return put(split(picture(8, f), picture(1, f), x), 'hook', (i + 6) / 6)
    f = i - HOOK
    k = next(k for k in range(1, 9) if f < CUTS[k])
    img = picture(k, f)
    if k > 1 and f - CUTS[k - 1] < 3:                      # wipe: the old step is rendered 2 frames past the cut
        img = split(img, picture(k - 1, f), W * (1 - ease((f - CUTS[k - 1] + 1) / 4)))
    if f >= 482:
        x = W * (1 - .5 * ease((f - 482) / 14))
        img = split(img, picture(1, f), x)
        return put(img, 'end', (f - 486) / 8)
    img = put(img, f'step{k}', min((f - CUTS[k - 1]) / 5, 1 if k < 8 else (482 - f) / 6))
    return img


def job(i):
    img = np.clip(frame(i), 0, 255).astype(np.uint8)
    path = f'{SRC}/out/{i:05d}.jpg'
    cv2.imwrite(path, img[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 95])
    return i


def sound(path, sr=44100):
    n, rs = int(N / FPS * sr), np.random.RandomState(1)
    t = np.arange(n) / sr
    out = np.zeros(n)
    noise = rs.randn(n)
    lp = lambda x, a: __import__('scipy.signal', fromlist=['lfilter']).lfilter([1 - a], [1, -a], x)
    hits = [0] + [(HOOK + c) / FPS for c in CUTS[:-1]] + [(HOOK + 482) / FPS]
    rise = np.interp(t, [0, 2, 16, 20, N / FPS], [.35, .22, .5, .8, .6])
    for f, a in ((55, .30), (55.4, .22), (82.4, .16), (110, .10), (130.8, .06)):
        out += a * np.sin(2 * np.pi * f * t + np.sin(t * .7) * .6) * rise
    rain0 = (HOOK + CUTS[6]) / FPS
    wet = np.clip((t - rain0) / 1.2, 0, 1) * .85 + (t < HOOK / FPS) * .5
    out += (noise - lp(noise, .75)) * .040 * wet + lp(noise, .985) * 1.1 * wet * .35
    engine = 46 + 7 * np.sin(t * 1.1) + 5 * np.clip(t - 17, 0, 4)
    ph = 2 * np.pi * np.cumsum(engine) / sr
    out += (.10 * np.sin(ph) + .07 * np.sin(2 * ph) + .05 * np.sin(3 * ph + 1)) * np.clip((t - 6) / 8, 0, 1) * (1 + .25 * lp(rs.randn(n), .995) * 8)
    for j, h in enumerate(hits):
        d = t - h
        boom = np.where(d >= 0, np.exp(-d * 5) * np.sin(2 * np.pi * (48 + 60 * np.exp(-d * 18)) * d), 0)
        out += boom * (.9 if j in (0, 7, 8) else .55)
        w = np.where((d > -.45) & (d < .05), np.exp((d - .02) * 9), 0)
        out += (noise - lp(noise, .9)) * w * .16
    d = t - rain0 - .1                                      # thunder
    out += np.where(d > 0, np.exp(-d * 1.3) * (1 - np.exp(-d * 20)), 0) * lp(rs.randn(n), .992) * 9 * .5
    out *= np.clip(t / .05, 0, 1) * np.clip((N / FPS - t) / .5, 0, 1)
    side = lp(rs.randn(n), .97) * .02 * wet
    st = np.tanh(np.stack([out + side, out - side], 1) * .9)
    import wave
    with wave.open(path, 'wb') as f:
        f.setnchannels(2); f.setsampwidth(2); f.setframerate(sr)
        f.writeframes((st / np.abs(st).max() * 32000).astype('<i2').tobytes())


if __name__ == '__main__':
    os.makedirs(f'{SRC}/out', exist_ok=True)
    if '--test' in sys.argv:
        todo = [int(v) for v in sys.argv[sys.argv.index('--test') + 1].split(',')]
        cv2.imwrite(OUT, np.hstack([cv2.resize(np.clip(frame(i), 0, 255).astype(np.uint8)[..., ::-1], (405, 720), interpolation=cv2.INTER_AREA) for i in todo]))
        sys.exit()
    with Pool(4) as pool:
        for n, _ in enumerate(pool.imap(job, range(N), 8)):
            if n % 60 == 0:
                print('post', n, '/', N, flush=True)
    sound(f'{SRC}/sound.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{SRC}/out/%05d.jpg', '-i', f'{SRC}/sound.wav',
                    '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-pix_fmt', 'yuv420p',
                    '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest', '-movflags', '+faststart', OUT], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', OUT, '-vf', 'fps=1/2,scale=300:-1,tile=6x2', '-frames:v', '1', OUT + '.jpg'])
    print('BUILT', OUT)
