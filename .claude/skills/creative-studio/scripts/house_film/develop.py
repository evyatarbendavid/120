import glob, os, sys, numpy as np, cv2, PyOpenColorIO as O
CFG = os.environ.get('OCIO') or glob.glob(os.path.dirname(os.path.abspath(__file__)) + '/../bpyenv/lib/python3*/site-packages/bpy/*/datafiles/colormanagement/config.ocio')[0]      # Blender's own colour config
_c = O.Config.CreateFromFile(CFG)
def _proc(look):
    g = O.GroupTransform(); L = [l.getName() for l in _c.getLooks()]
    if look and look in L: g.appendTransform(O.LookTransform(src='Linear Rec.709', dst='Linear Rec.709', looks=look))
    g.appendTransform(O.DisplayViewTransform(src='Linear Rec.709', display='sRGB', view='AgX')); return _c.getProcessor(g).getOptimizedCPUProcessor(O.OPTIMIZATION_DEFAULT)
_p = {}
EV = dict(inside=.72, entry=.72, pool=.18, dusk=-1.8, blocks=-.15, model=-.15, mats=0., light=.0, full=.0, car=.05, walk=.05)
def develop(x, shot, look='AgX - Medium High Contrast', ev=None):
    """scene-linear RGB -> display RGB float 0..1, with lens glow and a light grade."""
    x = np.maximum(x, 0) * 2. ** (EV[shot] if ev is None else ev); h, w = x.shape[:2]
    s = cv2.resize(np.minimum(np.maximum(x - 1.1, 0), 14), (w // 4, h // 4), interpolation=cv2.INTER_AREA); g = sum(cv2.GaussianBlur(s, (0, 0), r * w / 1080) * k for r, k in ((3, .30), (11, .16), (34, .07)))
    x = np.ascontiguousarray((x + cv2.resize(g, (w, h)) * (1.35 if shot == 'dusk' else .7)).astype(np.float32))
    if look not in _p: _p[look] = _proc(look)
    _p[look].applyRGB(x); x = np.clip(x, 0, 1)
    l = x @ np.array([.2126, .7152, .0722], np.float32); sat = {'dusk': 1.28, 'inside': 1.10, 'entry': 1.10}.get(shot, 1.14); x = l[..., None] + (x - l[..., None]) * sat
    if shot == 'dusk': sh = (1 - l[..., None]) ** 2; x = x + sh * np.array([-.018, -.004, .020], np.float32) + l[..., None] ** 2 * np.array([.030, .008, -.030], np.float32)
    else: x = x + (l[..., None] - .5) * np.array([.018, .004, -.016], np.float32)
    return np.clip(x, 0, 1)
if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from exr import load
    ims = [develop(load(p)[0], os.path.basename(p).split('_')[0]) for p in sys.argv[2:]]; H = 1000; ims = [cv2.resize(i, (int(i.shape[1] * H / i.shape[0]), H), interpolation=cv2.INTER_AREA) for i in ims]
    cv2.imwrite(sys.argv[1], (np.hstack(ims)[..., ::-1] * 255).astype(np.uint8))
