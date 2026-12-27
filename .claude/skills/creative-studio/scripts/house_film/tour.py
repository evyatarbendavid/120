"""Cameras, light and rendering for the house film.  python tour.py house.blend OUTDIR SHOT KEYS [--size WxH] [--spp N] [--exr]
KEYS: '0,5,9' or 'a:b:step' (key index, 12 per second). SHOT: blocks model mats light full car walk inside pool dusk"""
import bpy
import math, os, sys, time
import numpy as np
from mathutils import Euler, Matrix, Vector
a = sys.argv; BL, OUT, SHOT, KEYS = a[1:5]; opt = lambda k, d: a[a.index(k) + 1] if k in a else d
W, H = map(int, opt('--size', '720x1280').split('x')); SPP = int(opt('--spp', 24)); EXR = '--exr' in a; FPS = {'front': 6}.get(a[3], 6 if a[3] in ('blocks', 'model', 'mats', 'light', 'full', 'dusk') else 10)
bpy.ops.wm.open_mainfile(filepath=BL); sc = bpy.context.scene; D = bpy.data; HERE = os.path.dirname(os.path.abspath(__file__))
FZ = .16

# seconds, camera, look-at, lens (mm on a 36 mm tall frame)
FRONT = [(0, (11.0, -15.6, 1.15), (3.9, -.6, 2.45), 22), (7.0, (9.9, -14.0, 1.05), (4.1, -.6, 2.30), 22)]
SHOTS = {
    'front': FRONT, 'dusk': [(0, (9.9, -14.0, 1.05), (4.1, -.6, 2.30), 22), (3.4, (11.0, -15.6, 1.15), (3.9, -.6, 2.45), 22)],
    'car': [(0, (9.6, -11.5, .60), (6.4, -7.3, .92), 29), (1.3, (6.7, -12.6, .66), (6.4, -7.0, .98), 28), (2.6, (2.8, -10.4, .95), (5.6, -6.2, .98), 27), (3.6, (.9, -7.2, 1.35), (2.6, -1.0, 1.35), 25)],
    'walk': [(0, (.9, -7.2, 1.35), (2.6, -1.0, 1.35), 25), (.85, (.15, -5.0, 1.55), (.1, 0, 1.55), 22), (1.85, (0, -1.7, 1.62), (-.2, 4, 1.5), 20), (2.6, (-.05, .5, 1.62), (-1.0, 6, 1.42), 19)],
    'inside': [(0, (-.05, .5, 1.62), (-1.0, 6, 1.42), 19), (1.3, (-.65, 2.3, 1.62), (-4.6, 5.2, 1.25), 18), (2.6, (-1.5, 3.7, 1.60), (-6.4, 3.0, 1.15), 18), (4.0, (-1.35, 4.6, 1.60), (-6.2, 7.2, 1.10), 18), (5.3, (-1.05, 5.6, 1.60), (-3.4, 9.6, 1.25), 18), (6.5, (-1.30, 7.6, 1.60), (-1.6, 14, 1.10), 18), (7.4, (-1.30, 9.6, 1.60), (-2.0, 16, .75), 19)],
    'pool': [(0, (-1.30, 9.6, 1.60), (-2.0, 16, .75), 19), (1.0, (-.6, 11.6, 1.45), (-3.4, 17, .45), 20), (2.2, (4.0, 13.6, 1.25), (-3.0, 11.2, 1.15), 20), (3.4, (4.6, 17.2, 1.2), (-2.2, 8.4, 2.1), 21)]}
for k in ('blocks', 'model', 'mats', 'light', 'full'): SHOTS[k] = FRONT
def path(name, t):                                                         # smooth curve through the keys
    K = SHOTS[name]; V = [np.array([*p, *q, l], float) for _, p, q, l in K]; T = [k[0] for k in K]; t = min(max(t, T[0]), T[-1]); i = max(j for j in range(len(T) - 1) if T[j] <= t) if t < T[-1] else len(T) - 2
    def tan(j):
        if name == 'front' or len(T) == 2: return (V[1] - V[0]) / (T[1] - T[0])
        if j == 0: return END.get((name, 0), (V[1] - V[0]) / (T[1] - T[0]))
        if j == len(T) - 1: return END.get((name, 1), (V[-1] - V[-2]) / (T[-1] - T[-2]))
        return (V[j + 1] - V[j - 1]) / (T[j + 1] - T[j - 1])
    h = T[i + 1] - T[i]; u = (t - T[i]) / h; a_, b_ = tan(i), tan(i + 1)
    return (2*u**3 - 3*u*u + 1) * V[i] + (u**3 - 2*u*u + u) * h * a_ + (-2*u**3 + 3*u*u) * V[i + 1] + (u**3 - u*u) * h * b_
END = {}
for p, n in (('car', 'walk'), ('walk', 'inside'), ('inside', 'pool')):    # one unbroken move from shot to shot
    A_, B_ = SHOTS[p], SHOTS[n]; f = lambda k: np.array([*k[1], *k[2], k[3]], float); v = (f(B_[1]) - f(A_[-2])) / (B_[1][0] - B_[0][0] + A_[-1][0] - A_[-2][0]); END[p, 1] = END[n, 0] = v

cam = D.objects.new('cam', D.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.sensor_width = 36; cam.data.sensor_fit = 'AUTO'; cam.data.clip_start = .03; cam.data.clip_end = 500
def set_cam(name, t, frame=None):
    v = path(name, t); p, q = Vector(v[:3]), Vector(v[3:6]); cam.location = p; cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = (q - p).to_track_quat('-Z', 'Y'); cam.data.lens = v[6]
    if frame is not None:
        cam.keyframe_insert('location', frame=frame); cam.keyframe_insert('rotation_quaternion', frame=frame); cam.data.keyframe_insert('lens', frame=frame)

# light: sky, its sun, lamps in the house
w = sc.world.node_tree; bg = w.nodes['Background']; env = w.nodes['sky']; smap = w.nodes['sky_map']
def sky(name, sun_az, strength, grey=False):
    if grey:
        for l in list(bg.inputs[0].links): w.links.remove(l)
        bg.inputs[0].default_value = (.80, .82, .85, 1); bg.inputs[1].default_value = .9; return Vector((0, 0, 1))
    im = D.images.load(f'{HERE}/assets/h/{name}.hdr', check_existing=True); env.image = im; n = np.empty(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(n); L = n.reshape(im.size[1], im.size[0], 4)[..., :3].sum(2)
    y, x = np.unravel_index(L.argmax(), L.shape); az = -(x / im.size[0] - .5) * math.tau; el = (y / im.size[1] - .5) * math.pi; smap.inputs['Rotation'].default_value[2] = az - math.radians(sun_az); bg.inputs[1].default_value = strength
    A_ = math.radians(sun_az); print('SUN', name, 'elevation', round(math.degrees(el), 1)); return Vector((math.cos(A_) * math.cos(el), math.sin(A_) * math.cos(el), math.sin(el)))
def lamp(p, size, watt, color=(1, .70, .43), rot=(0, 0, 0), sy=None):
    l = D.lights.new('fill', 'AREA'); l.energy = watt; l.color = color; l.size = size; l.shape = 'RECTANGLE'; l.size_y = sy or size; o = D.objects.new('fill', l); o.location = p; o.rotation_euler = rot; o.visible_camera = False; o.visible_glossy = False; sc.collection.objects.link(o); return o
hide = lambda c, v=True: setattr(D.collections[c], 'hide_render', v)
clay = D.materials.new('clay'); clay.use_nodes = True; clay.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.42, .43, .45, 1); clay.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .8
vs = sc.view_settings; vs.view_transform = 'AgX'; vs.look = 'AgX - Medium High Contrast'; vs.exposure = .0
E = lambda name, s: setattr(D.materials[name].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'], 'default_value', s)
for o in D.objects:                                                        # sheets that only cost time
    if o.name.startswith(('grass', 'i_grass')): o.visible_shadow = True
sun = None
if SHOT in ('blocks', 'model', 'mats'):
    sky('', 0, 1, True); hide('props'); s = D.objects.new('key', D.lights.new('key', 'SUN')); s.data.energy = 1.6; s.data.angle = .15; s.rotation_euler = (.75, .15, .55); sc.collection.objects.link(s)
    if SHOT != 'mats': bpy.context.view_layer.material_override = clay
    if SHOT == 'blocks':
        hide('car')
        for o in D.objects:
            if o.name.startswith(('frame', 'slat', 'carport_batten', 'batten', 'pane', 'fence', 'spot', 'kerb', 'jamb', 'handle', 'canopy')): o.hide_render = True
        import bmesh
        for x0, x1, y0, y1, z0, z1 in ((-.93, .93, -2.27, 2.27, .2, .72), (-.72, .72, -.9, 1.5, .72, 1.25), (-.95, -.7, -1.6, -.9, 0, .66), (.7, .95, -1.6, -.9, 0, .66), (-.95, -.7, .88, 1.56, 0, .66), (.7, .95, .88, 1.56, 0, .66)):
            bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); me = D.meshes.new('b'); bm.to_mesh(me); bm.free(); o = D.objects.new('boxcar', me); o.matrix_world = Matrix.Translation(D.objects['GT3'].location) @ Euler((0, 0, D.objects['GT3'].rotation_euler.z)).to_matrix().to_4x4() @ Matrix.LocRotScale(Vector(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)), None, Vector((x1 - x0, y1 - y0, z1 - z0))); sc.collection.objects.link(o)
elif SHOT == 'dusk':
    sun = sky(opt('--sky', 'qwantani_dusk_2_puresky'), float(opt('--az', 112)), 1.0); vs.exposure = float(opt('--ev', -.9))
    lamp((-5, 2.5, 3.05), 4, 420); lamp((0, 1.5, 6.4), 4, 420); lamp((7.4, 1.5, 6.4), 4, 420); lamp((7.2, 2, 3.4), 4, 260); lamp((0, -.9, 3.4), 2.2, 70, sy=.5)
    for sx in (-1, 1):                                                     # head lamps of the car
        l = D.lights.new('head', 'SPOT'); l.energy = 1600; l.color = (1, .95, .88); l.spot_size = math.radians(58); l.spot_blend = .8; l.shadow_soft_size = .05; o = D.objects.new('head', l); o.parent = D.objects['GT3']; o.location = (sx * .70, -2.02, .60); o.rotation_euler = (math.radians(82), 0, 0); sc.collection.objects.link(o)
    E('led', 40.); E('tail', 5.)
else:
    lamp((7.2, 1.8, 3.35), 5, 70, sy=3); [lamp((x, 1.5, 6.3), 3, 60, (1, .85, .68)) for x in (0., 7.4)]
    inside = SHOT in ('entry', 'inside', 'pool'); sun = sky('kloofendal_48d_partly_cloudy_puresky' if not inside else 'kloofendal_43d_clear_puresky', 128 if inside else -62, 1.0); vs.exposure = {'inside': .45, 'entry': .45, 'pool': .05}.get(SHOT, .0)
    if SHOT == 'light': hide('props')
    if inside: lamp((-3.2, 4.6, 1.3), 6, 95, (.93, .96, 1.), (math.pi, 0, 0), 5); lamp((0, 1.2, 1.2), 1.6, 14, (.93, .96, 1.), (math.pi, 0, 0)); lamp((-3.4, 4.6, 3.10), 6.5, 170, (1, .93, .84), sy=6); lamp((0, 1.4, 3.10), 1.8, 26, (1, .9, .78)); [lamp((x, 2.6, 1.85), .12, 9, (1, .72, .45)) for x in (-6.3, -5.3, -4.3)]
    if inside and sun:                                                     # god rays: thin glowing sheets that follow the sun through the glazing
        m = D.materials.new('ray'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o_ = t.nodes.new('ShaderNodeOutputMaterial'); ad = t.nodes.new('ShaderNodeAddShader'); tr = t.nodes.new('ShaderNodeBsdfTransparent'); em = t.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (1, .93, .80, 1); uv = t.nodes.new('ShaderNodeAttribute'); uv.attribute_name = 'fade'
        ml = t.nodes.new('ShaderNodeMath'); ml.operation = 'MULTIPLY'; ml.inputs[1].default_value = .030; t.links.new(uv.outputs['Fac'], ml.inputs[0]); t.links.new(ml.outputs[0], em.inputs[1]); t.links.new(tr.outputs[0], ad.inputs[0]); t.links.new(em.outputs[0], ad.inputs[1]); t.links.new(ad.outputs[0], o_.inputs[0])
        d = -sun; n = 6; V_, F_, C_ = [], [], []
        for i in range(n):
            x0, x1 = -7.2 + 10.1 * i / n + .06, -7.2 + 10.1 * (i + 1) / n - .02
            for z in np.linspace(FZ + .5, 3.0, 6):
                k = min((z - FZ) / -d.z, 6.); A0, B0 = Vector((x0, 9.0, z)), Vector((x1, 9.0, z)); j = len(V_); V_ += [A0, B0, B0 + d * k, A0 + d * k]; F_.append((j, j + 1, j + 2, j + 3)); C_ += [1, 1, .12, .12]
        me = D.meshes.new('rays'); me.from_pydata(V_, [], F_); at = me.attributes.new('fade', 'FLOAT', 'POINT'); at.data.foreach_set('value', C_); me.materials.append(m); o = D.objects.new('rays', me); sc.collection.objects.link(o); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False

r = sc.render; r.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.samples = SPP; c.use_adaptive_sampling = True; c.adaptive_threshold = float(opt('--thr', .06)); c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_prefilter = opt('--pre', 'FAST'); c.denoising_quality = opt('--dq', 'HIGH'); c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
c.max_bounces = 5; c.diffuse_bounces = 2; c.glossy_bounces = 3; c.transmission_bounces = 4; c.transparent_max_bounces = 40; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4; c.use_light_tree = True; c.use_fast_gi = True; c.fast_gi_method = 'REPLACE'; c.ao_bounces_render = 2; sc.world.light_settings.distance = 6; sc.world.light_settings.ao_factor = .35
r.use_persistent_data = True; r.resolution_x, r.resolution_y = W, H; r.resolution_percentage = 100; r.threads_mode = 'FIXED'; r.threads = 4; r.use_motion_blur = False
CAMSHOT = 'front' if SHOT in ('blocks', 'model', 'mats', 'light', 'full') else 'walk' if SHOT == 'entry' else SHOT
def animate(k):                                                            # things that move, set for key k with neighbours for the vector pass
    for f in (k - 1, k, k + 1):
        t = f / FPS; set_cam(CAMSHOT, t, f)
        if SHOT in ('walk', 'entry'):
            u = min(max((t - .70) / 1.05, 0), 1); u = u * u * (3 - 2 * u); D.objects['door'].rotation_euler.z = math.radians(100) * u; D.objects['door'].keyframe_insert('rotation_euler', frame=f)
        if SHOT == 'inside': D.objects['door'].rotation_euler.z = math.radians(100)
    t = k / FPS; G = {'inside': 2.6, 'pool': 10.0}.get(SHOT, 0) + t
    for i, s in enumerate((.35, .55, .9)): D.materials['water'].node_tree.nodes[f'ripple{i}'].inputs['W'].default_value = G * s
    [setattr(D.materials['pool_tile'].node_tree.nodes[f'caustic{i}'].inputs['W'], 'default_value', G * s_) for i, s_ in enumerate((.28, .4))]; D.materials['flame'].node_tree.nodes['flame_map'].inputs['Location'].default_value = (0, 0, -G * 2.6)
    sc.frame_set(k)
keys = list(range(*map(int, KEYS.split(':'))) if ':' in KEYS else map(int, KEYS.split(',')))
os.makedirs(OUT, exist_ok=True)
if EXR:
    vl = bpy.context.view_layer; vl.use_pass_vector = True; vl.pass_alpha_threshold = .5
    r.image_settings.media_type = 'MULTI_LAYER_IMAGE' if hasattr(r.image_settings, 'media_type') else 'IMAGE'
    r.image_settings.file_format = 'OPEN_EXR_MULTILAYER'; r.image_settings.color_depth = '16'; r.image_settings.exr_codec = 'DWAA'
if '--bench' in a:
    animate(keys[0]); r.filepath = f'{OUT}/b.png'
    for lab, fn in (('warm', lambda: None), ('base', lambda: None), ('nodenoise', lambda: setattr(c, 'use_denoising', False)), ('notransparentlimit', lambda: setattr(c, 'transparent_max_bounces', 12)), ('norays', lambda: 'rays' in D.objects and setattr(D.objects['rays'], 'hide_render', True)), ('bounce3', lambda: (setattr(c, 'max_bounces', 3), setattr(c, 'diffuse_bounces', 1))), ('nolighttree', lambda: setattr(c, 'use_light_tree', False))):
        fn(); t0 = time.time(); bpy.ops.render.render(); print('BENCH', lab, round(time.time() - t0, 1), flush=True)
    sys.exit()
if '--depth' in a:                                                         # a quick pass with only the distance of every pixel: exact moves for the in-between step
    c.samples = 1; c.use_denoising = False; c.max_bounces = 0; c.transparent_max_bounces = 64; bpy.context.view_layer.use_pass_vector = False; bpy.context.view_layer.use_pass_z = True; r.image_settings.color_depth = '32'; r.image_settings.exr_codec = 'ZIP'
    if 'rays' in D.objects: D.objects['rays'].hide_render = True
    for o in D.objects:
        if o.name.startswith('flame'): o.hide_render = True
for k in keys:
    f = f'{OUT}/{SHOT}_{k:04d}.' + ('exr' if EXR else 'png')
    if os.path.exists(f): continue
    animate(k); r.filepath = f; t0 = time.time(); bpy.ops.render.render(write_still=True); print('FRAME', SHOT, k, round(time.time() - t0, 1), 's', flush=True)
