"""Film shots of a car, as RGBA light frames.  python film_911.py MODEL.glb SOLVE.json OUTDIR SHOT START-END [--car gt3_991] [--look real|clay|wire]
      [--size WxH] [--samples N] [--threads N]
Two kinds of shot: 'plate' (the car drives inside a real photograph, 9:16 window centred at 'cx') and 'macro' (a close-up with a moving camera,
the HDRI of the same place as a soft background). 24 frames a second, .npy half floats (light, not pixels); film_build.py grades, cuts and adds
sound. In plate shots every wheel turns by exactly the distance driven. --car X uses car_911.load_X / look_X / real_X, so a new car is one loader.
"""
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector

arg = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
SRC, SOL, OUT, SHOT, RNG = sys.argv[1:6]
sol = json.load(open(SOL)); os.makedirs(OUT, exist_ok=True)
W, H = (int(v) for v in arg('--size', '720x1280').split('x'))
ease = lambda t: t * t * (3 - 2 * t)
# x to the right, y away from the camera (metres), turn: 0 = nose at the camera, 180 = tail; frames, window centre, lights
SHOTS = {
    'still': dict(n=1, cx=.50, pos=lambda t: (.75, 9.6), turn=lambda t: 37, steer=8, look='real', lights=False),
    'away': dict(n=54, cx=.46, pos=lambda t: (-.15 + 1.3 * t * t, 11.5 + 7.2 * t * t), turn=lambda t: 168, steer=0, look='real', lights=True),
    'sunset': dict(n=66, cx=.52, pos=lambda t: (.9 - 1.0 * ease(t), 15.5 - 7.0 * ease(t)), turn=lambda t: 14 + 10 * ease(t), steer=6, look='real', lights=True),
}
# close-ups: n frames, camera from -> to and the point it looks at (car coordinates: nose is -y, ground z = 0), lens mm, f-stop, wheel turns
MACRO = {
    'wheel': dict(n=40, a=(-2.75, -2.35, .34), b=(-2.60, -1.75, .46), at=(-.90, -1.232, .37), lens=62, f=1.6, spin=1.1, lights=False),
    'lamp': dict(n=36, a=(-1.75, -3.30, .72), b=(-1.35, -3.45, .80), at=(-.62, -1.72, .64), lens=70, f=1.4, spin=0, lights=True),
    'hood': dict(n=40, a=(-.10, -3.75, 1.45), b=(.35, -3.35, 1.62), at=(0, -1.35, .78), lens=40, f=2.0, spin=0, lights=False),
    'tail': dict(n=40, a=(1.55, 3.75, .82), b=(1.05, 3.95, .74), at=(.30, 2.05, .72), lens=58, f=1.6, spin=0, lights=True),
    'wing': dict(n=36, a=(-2.05, 3.35, 1.62), b=(-1.60, 3.60, 1.50), at=(-.30, 1.95, 1.05), lens=52, f=1.8, spin=0, lights=False),
}
macro = SHOT in MACRO
s = MACRO[SHOT] if macro else SHOTS[SHOT]
CAR = arg('--car', 'gt3_991')
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import car_911
parts, hubs = getattr(car_911, 'load_' + CAR)(SRC)
getattr(car_911, 'look_' + CAR)(parts); getattr(car_911, 'real_' + CAR)(parts, lights=s['lights'])
LOOK = arg('--look', 'real')
if LOOK == 'clay':                                                         # the "before" look: one grey material, no lamps
    m = bpy.data.materials.new('clay'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.32, .32, .33, 1); b.inputs['Roughness'].default_value = .8
    for o in bpy.data.objects:
        if o.type == 'MESH':
            o.data.materials.clear(); o.data.materials.append(m)
elif LOOK == 'wire':
    m = bpy.data.materials.new('wire'); m.use_nodes = True; t = m.node_tree; wi = t.nodes.new('ShaderNodeWireframe'); wi.use_pixel_size = True; wi.inputs[0].default_value = .8
    e1, e2, mx = t.nodes.new('ShaderNodeEmission'), t.nodes.new('ShaderNodeEmission'), t.nodes.new('ShaderNodeMixShader')
    e1.inputs[0].default_value = (.010, .016, .026, 1); e2.inputs[0].default_value = (.10, .55, 1, 1); e2.inputs[1].default_value = 1.6
    t.links.new(wi.outputs[0], mx.inputs[0]); t.links.new(e1.outputs[0], mx.inputs[1]); t.links.new(e2.outputs[0], mx.inputs[2])
    t.links.new(mx.outputs[0], next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL').inputs['Surface'])
    for o in bpy.data.objects:
        if o.type == 'MESH':
            o.data.materials.clear(); o.data.materials.append(m)
root = bpy.data.objects.new('car', None); sc.collection.objects.link(root)
for o in list(sc.objects):
    if o.parent is None and o is not root:
        o.parent = root
for k in ('FL', 'FR'):
    hubs[k].rotation_mode = 'ZXY'                                          # spin first, then steer
    hubs[k].rotation_euler.z = bpy.data.objects['brake_' + k].rotation_euler.z = math.radians(s.get('steer', 0))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree
env = nt.nodes.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(sol['pano'])
mp = nt.nodes.new('ShaderNodeMapping'); tc = nt.nodes.new('ShaderNodeTexCoord'); mp.inputs['Rotation'].default_value[2] = (.5 - sol['yaw'] / 360) * math.tau - math.pi / 2
nt.links.new(tc.outputs['Generated'], mp.inputs[0]); nt.links.new(mp.outputs[0], env.inputs[0]); nt.links.new(env.outputs[0], nt.nodes['Background'].inputs[0])
w.cycles.sampling_method = 'MANUAL'; w.cycles.sample_map_resolution = 4096
g = bpy.data.materials.new('ground'); g.use_nodes = True; b = g.node_tree.nodes['Principled BSDF']
b.inputs['Base Color'].default_value = (.075, .072, .068, 1); b.inputs['Roughness'].default_value = .35 if 'sunset' in SOL else .75
bpy.ops.mesh.primitive_plane_add(size=80 if not macro else 26, location=(0, 0 if macro else 12, 0)); gr = bpy.context.object; gr.data.materials.append(g); gr.is_shadow_catcher = not macro
if macro:                                                                  # close to the road one needs real asphalt under the tyre
    t = g.node_tree; co = t.nodes.new('ShaderNodeTexCoord'); no = t.nodes.new('ShaderNodeTexNoise'); vo = t.nodes.new('ShaderNodeTexVoronoi'); rp = t.nodes.new('ShaderNodeValToRGB'); bu = t.nodes.new('ShaderNodeBump')
    no.inputs['Scale'].default_value = 3; no.inputs['Detail'].default_value = 12; vo.inputs['Scale'].default_value = 120; bu.inputs['Strength'].default_value = .5; bu.inputs['Distance'].default_value = .004
    rp.color_ramp.elements[0].color = (.035, .034, .033, 1); rp.color_ramp.elements[1].color = (.13, .125, .118, 1); rp.color_ramp.elements[0].position, rp.color_ramp.elements[1].position = .3, .75
    for n in (no, vo):
        t.links.new(co.outputs['Object'], n.inputs['Vector'])
    t.links.new(no.outputs[0], rp.inputs[0]); t.links.new(rp.outputs[0], b.inputs['Base Color']); t.links.new(vo.outputs['Distance'], bu.inputs['Height']); t.links.new(bu.outputs[0], b.inputs['Normal'])
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cd = cam.data
if macro:
    cd.sensor_fit, cd.sensor_width, cd.lens = 'HORIZONTAL', 36 * W / H * 1.0, s['lens']
    cd.dof.use_dof = True; cd.dof.aperture_fstop = s['f']; cd.clip_start = .02
else:
    FW = H * 1.5                                                               # width of the whole 3:2 photo when its height is H
    cd.sensor_fit, cd.sensor_width, cd.lens = 'HORIZONTAL', 36 * W / FW, sol['focal']
    cd.shift_x = (s['cx'] - .5) * FW / W; f_px = sol['focal'] * FW / 36
    cam.location = (0, 0, 1.3); cam.rotation_euler = (math.pi / 2 + math.atan((sol['horizon'] - .5) * H / f_px), 0, 0)
r, c = sc.render, sc.cycles
r.engine = 'CYCLES'; r.film_transparent = not macro; r.resolution_x, r.resolution_y = W, H; r.fps = 24; r.use_persistent_data = True
r.use_motion_blur = s['n'] > 1; r.motion_blur_shutter = .5
c.samples = int(arg('--samples', '20')); c.use_denoising = True; c.max_bounces = 8; c.transparent_max_bounces = 12; c.sample_clamp_indirect = 6
c.caustics_reflective = c.caustics_refractive = False; r.threads_mode = 'FIXED'; r.threads = int(arg('--threads', '4'))
r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_mode = 'RGBA'; r.image_settings.color_depth = '16'
n, dist, last = s['n'], 0., None
if macro:                                                                  # slow slide with a little hand movement
    A, B, AT = (Vector(s[k]) for k in ('a', 'b', 'at'))
    for i in range(n + 1):
        t = i / max(n - 1, 1); p = A.lerp(B, t); h = Vector((math.sin(i * .31), math.sin(i * .23 + 1), math.sin(i * .37 + 2))) * .004
        cam.location = p + h; cam.rotation_euler = (AT + h * .5 - cam.location).to_track_quat('-Z', 'Y').to_euler(); cd.dof.focus_distance = (AT - cam.location).length - .06
        cam.keyframe_insert('location', frame=i); cam.keyframe_insert('rotation_euler', frame=i); cd.dof.keyframe_insert('focus_distance', frame=i)
        for h2 in hubs.values():
            h2.rotation_euler.x = s['spin'] * math.tau * (1 - (1 - t) ** 2); h2.keyframe_insert('rotation_euler', index=0, frame=i)
for i in range(0 if macro else n + 1):                                     # keyframes, with the wheels rolling on the road
    t = i / max(n - 1, 1); x, y = s['pos'](t); root.location = (x, y, 0); root.rotation_euler.z = math.radians(s['turn'](t))
    if last:
        dist += math.hypot(x - last[0], y - last[1])
    last = (x, y)
    if n > 1:
        root.keyframe_insert('location', frame=i); root.keyframe_insert('rotation_euler', frame=i)
        for h in hubs.values():
            h.rotation_euler.x = dist / .338; h.keyframe_insert('rotation_euler', index=0, frame=i)
a, b = (int(v) for v in RNG.split('-'))
for i in range(a, min(b, n - 1) + 1):
    f = f'{OUT}/{SHOT}_{LOOK}_{i:03d}'
    if os.path.exists(f + '.npy'):
        continue
    sc.frame_set(i); r.filepath = f + '.exr'; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(f + '.exr'); im.colorspace_settings.name = 'Non-Color'; px = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(px)
    np.save(f + '.npy', px.reshape(H, W, 4)[::-1].astype(np.float16)); bpy.data.images.remove(im); os.remove(f + '.exr'); print('FRAME', SHOT, i, flush=True)
