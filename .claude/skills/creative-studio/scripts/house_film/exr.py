import numpy as np, OpenEXR
def load(p, *one):
    """RGB (scene linear) and the vector pass: xy = where this pixel's surface was one frame earlier, zw = later (pixels, y up)."""
    with OpenEXR.File(p, separate_channels=True) as f:
        ch = {k: v.pixels for q in f.parts for k, v in q.channels.items()}
    if one: return next(v for k, v in ch.items() for s in one if k.endswith(s)).astype(np.float32)
    g = lambda s: next(v for k, v in ch.items() if k.endswith(s)).astype(np.float32)
    rgb = np.stack([g('Combined.' + c) for c in 'RGB'], -1); vec = np.stack([g('Vector.' + c) for c in 'XYZW'], -1); return rgb, vec
