"""Line up a real location photo (backplate) with the HDRI measured at the same place, so a CG car can be lit and graded to match.
python plate_solve.py PLATE.jpg PANO.hdr FOCAL_MM HORIZON(0..1 of height) OUT.json
Finds: which way the photo looks inside the panorama (yaw, by SIFT matches) and the camera's response from light to pixels
(exposure per channel + contrast), by comparing the same view in both. Poly Haven backplates + HDRIs are CC0.
"""
import json
import os
import sys

import cv2
import numpy as np

plate_p, pano_p, foc, hor, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
W, H = 1680, 1120
plate = cv2.resize(cv2.imread(plate_p), (W, H), interpolation=cv2.INTER_AREA)
pano = cv2.imread(pano_p, -1)
ph, pw = pano.shape[:2]
f = foc * W / 36.
grey = cv2.cvtColor(pano, cv2.COLOR_BGR2GRAY)
band = grey[int(ph * .36):int(ph * .60)]
t = band * .18 / np.median(band); t = (np.clip(t / (1 + t), 0, 1) ** .45 * 255).astype(np.uint8)
clahe = cv2.createCLAHE(3, (8, 8)); sift = cv2.SIFT_create(12000, contrastThreshold=.01)
kp, dp = sift.detectAndCompute(clahe.apply(cv2.cvtColor(plate, cv2.COLOR_BGR2GRAY)), None)
kq, dq = sift.detectAndCompute(clahe.apply(t), None)
m = cv2.FlannBasedMatcher(dict(algorithm=1, trees=5), dict(checks=80)).knnMatch(dp, dq, k=2)
d = []
for a, b in m:
    if a.distance < .78 * b.distance:
        x, y = kp[a.queryIdx].pt
        if y < H * (hor + .06):
            d.append(kq[a.trainIdx].pt[0] / pw * 360 - np.degrees(np.arctan((x - W / 2) / f)))
d = np.array(d) % 360
h, e = np.histogram(np.r_[d, d[d < 6] + 360], bins=np.arange(0, 367, 2)); k = int(np.argmax(h[:-1] + h[1:]))
near = d[np.abs((d - e[k] - 2 + 180) % 360 - 180) < 4]; yaw = float(np.median(near))
print('matches', len(d), 'peak', h[k] + h[k + 1], 'typical', np.median(h), 'yaw', round(yaw, 2))
pitch = np.arctan((hor - .5) * H / f)                                      # + = looking up (horizon below the middle)
xx, yy = np.meshgrid(np.arange(W) - W / 2 + .5, np.arange(H) - H / 2 + .5)
v = np.stack([xx, -yy, np.full_like(xx, f)], -1); v /= np.linalg.norm(v, axis=-1, keepdims=True)
y2 = v[..., 1] * np.cos(pitch) + v[..., 2] * np.sin(pitch); z2 = -v[..., 1] * np.sin(pitch) + v[..., 2] * np.cos(pitch)
lon = np.degrees(np.arctan2(v[..., 0], z2)) + yaw; lat = np.degrees(np.arcsin(np.clip(y2, -1, 1)))
view = cv2.remap(pano, ((lon % 360) / 360 * pw).astype(np.float32), ((90 - lat) / 180 * ph).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
q = np.r_[np.linspace(3, 95, 40), np.linspace(95.5, 99.5, 16)]
FORMS = {'soft': lambda x, g, c: (lambda s: s / (1 + s))((np.maximum(x, 1e-6) * g) ** c), 'film': lambda x, g, c: 1 - np.exp(-(np.maximum(x, 1e-6) * g) ** c),
         'hard': lambda x, g, c: (lambda s: s / (1 + s ** 2.6) ** (1 / 2.6))((np.maximum(x, 1e-6) * g) ** c)}
A, B = [np.percentile(view[..., i], q) for i in range(3)], [np.percentile(plate[..., i] / 255., q) for i in range(3)]
best = (9,)                                                                # one contrast for all colours, or bright whites turn purple
for form, fn in FORMS.items():
    for c in np.arange(.4, 1.41, .04):
        er, gs = 0, []
        for i in range(3):
            e = [np.mean((fn(A[i], g, c) - B[i]) ** 2) for g in np.geomspace(.02, 90, 160)]; k = int(np.argmin(e)); er += e[k]; gs.append(float(np.geomspace(.02, 90, 160)[k]))
        if er < best[0]: best = (er, form, float(c), gs)
    print(form, 'best so far', best[1], 'rms %.3f' % (best[0] / 3) ** .5)
form, c, gs = best[1:]; res = {n: [gs[i], c] for i, n in enumerate('bgr')}; curve = FORMS[form]; print('response', form, 'contrast %.2f' % c, 'gains bgr', np.round(gs, 2))
json.dump(dict(plate=os.path.abspath(plate_p), pano=os.path.abspath(pano_p), focal=foc, horizon=hor, yaw=yaw, curve=res, form=form), open(out, 'w'), indent=1)
o = np.stack([curve(view[..., i], *res[n]) for i, n in enumerate('bgr')], -1)
cv2.imwrite(out.replace('.json', '.jpg'), np.hstack([cv2.resize(plate, (840, 560)), cv2.resize((o * 255).clip(0, 255).astype(np.uint8), (840, 560))]))
