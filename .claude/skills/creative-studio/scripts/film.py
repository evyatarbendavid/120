"""One shot, eight steps: the race car from boxes to a wet dusk, rendered with Cycles.
    python film.py --assets DIR --out DIR --stage 1..8 --frames 0-47[:step] [--res 540x960] [--samples 14]
Writes linear EXR (color + depth) and cameras.json for film_post.py. Existing frames are skipped, so it can resume.
Assets: Poly Haven, CC0 (fir_tree_01, asphalt_track, sparse_grass, concrete_road_barrier, three *_puresky skies).
"""
import argparse
import json
import math
import os
import random
import runpy
import sys
import time

import bpy
from mathutils import Matrix, Vector

ap = argparse.ArgumentParser()
ap.add_argument('--assets', required=True)
ap.add_argument('--out', required=True)
ap.add_argument('--stage', type=int, required=True)
ap.add_argument('--frames', required=True)
ap.add_argument('--res', default='540x960')
ap.add_argument('--samples', type=int, default=14)
ap.add_argument('--threads', type=int, default=0)
ap.add_argument('--car', help='GLB of the 911 (see car_911.py); without it the car of make_car.py is used')
ap.add_argument('--gt3', action='store_true', help='--car is the 2013 911 GT3 (car_911.load_gt3_991)')
args = ap.parse_args()
STAGE, A = args.stage, args.assets
FPS, SPEED, TOTAL = 24, 9.0, 540          # slow motion: metres per second of film
os.makedirs(args.out, exist_ok=True)

os.environ['NO_EXPORT'] = '1'
car = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'make_car.py'))
sc = bpy.context.scene
if args.car:                                 # swap the code-built car for the scanned-quality 911
    for o in list(sc.objects):
        bpy.data.objects.remove(o)
    here = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, here)
    import car_911
    if args.gt3:
        gt3_parts, _ = car_911.load_gt3_991(args.car)
        car_911.TYRE_R = .338
    else:
        car_911.load(args.car)
rnd = random.Random(11)
CLAY, WET, NIGHT, WORLD = STAGE == 2, STAGE >= 7, STAGE >= 6, STAGE >= 5


# ---------- helpers ----------
def nodes(m):
    m.use_nodes = True
    return m.node_tree.nodes, m.node_tree.links


def new_mat(name, color, rough=0.6, metal=0.0, emit=None, strength=0.0):
    m = bpy.data.materials.new(name)
    n, _ = nodes(m)
    b = n['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1)
        b.inputs['Emission Strength'].default_value = strength
    return m


def image(path, data=False):
    im = bpy.data.images.load(path, check_existing=True)
    if data:
        im.colorspace_settings.name = 'Non-Color'
    return im


def obj(name, verts, faces, mat, smooth=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = smooth
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    return o


def strip(name, x0, x1, z, mat, y0=-330, y1=70, seg=1):
    v, f = [], []
    for i in range(seg + 1):
        y = y0 + (y1 - y0) * i / seg
        v += [(x0, y, z), (x1, y, z)]
        if i < seg:
            a = 2 * i
            f.append((a, a + 1, a + 3, a + 2))
    return obj(name, v, f, mat)


def cube(name, size, pos, mat):
    x, y, z = (s / 2 for s in size)
    v = [(sx * x, sy * y, sz * z) for sz in (-1, 1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    o = obj(name, v, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat)
    o.location = pos
    return o


def append(asset, res='1k'):
    path = os.path.join(A, asset, f'{asset}_{res}.blend')
    with bpy.data.libraries.load(path) as (src, dst):
        dst.objects = src.objects
    return [o for o in dst.objects if o and o.type == 'MESH']


# ---------- the rig that travels down the straight ----------
rig = bpy.data.objects.new('rig', None)
sc.collection.objects.link(rig)
parts = [o for o in sc.collection.objects if o is not rig and o.parent is None]
car_parts = list(parts)
for o in parts:
    o.parent = rig
rig.animation_data_clear()


def linear(o, path, index, v0, v1, f0=0, f1=TOTAL):
    o.keyframe_insert(path, index=index, frame=f0) if False else None
    for f, v in ((f0, v0), (f1, v1)):
        if index is None:
            setattr(o, path, v)
            o.keyframe_insert(path, frame=f)
        else:
            getattr(o, path)[index] = v
            o.keyframe_insert(path, index=index, frame=f)


def make_linear(o):
    act = o.animation_data.action
    curves = act.fcurves if hasattr(act, 'fcurves') else act.layers[0].strips[0].channelbags[0].fcurves
    for c in curves:
        c.extrapolation = 'LINEAR'
        for k in c.keyframe_points:
            k.interpolation = 'LINEAR'


linear(rig, 'location', 1, 0.0, -SPEED * TOTAL / FPS)
make_linear(rig)
for name in ('wheel_FL', 'wheel_FR', 'wheel_RL', 'wheel_RR'):
    hub = bpy.data.objects[name]
    hub.rotation_mode = 'XYZ'
    linear(hub, 'rotation_euler', 0, 0.0, SPEED * TOTAL / FPS / (car_911.TYRE_R if args.car else 0.35))   # rolls towards -Y
    make_linear(hub)

# ---------- car materials ----------
def paint(m, color, flake):
    n, l = nodes(m)
    b = n['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Metallic'].default_value = 0.55
    b.inputs['Roughness'].default_value = 0.30
    b.inputs['Coat Weight'].default_value = 1.0
    b.inputs['Coat Roughness'].default_value = 0.04
    if WET:  # beads of water on the lacquer
        co, vo, ra, bu = (n.new(t) for t in ('ShaderNodeTexCoord', 'ShaderNodeTexVoronoi', 'ShaderNodeValToRGB', 'ShaderNodeBump'))
        vo.inputs['Scale'].default_value = 70
        ra.color_ramp.elements[0].position, ra.color_ramp.elements[1].position = 0.10, 0.30
        ra.color_ramp.elements[0].color, ra.color_ramp.elements[1].color = (1, 1, 1, 1), (0, 0, 0, 1)
        bu.inputs['Strength'].default_value = 0.35
        bu.inputs['Distance'].default_value = 0.004
        l.new(co.outputs['Object'], vo.inputs['Vector'])
        l.new(vo.outputs['Distance'], ra.inputs[0])
        l.new(ra.outputs[0], bu.inputs['Height'])
        l.new(bu.outputs[0], b.inputs['Coat Normal'])


def carbon(m):
    n, l = nodes(m)
    b = n['Principled BSDF']
    b.inputs['Metallic'].default_value = 0.0
    b.inputs['Roughness'].default_value = 0.35
    b.inputs['Coat Weight'].default_value = 0.8
    b.inputs['Coat Roughness'].default_value = 0.06
    co, ch = n.new('ShaderNodeTexCoord'), n.new('ShaderNodeTexChecker')
    ch.inputs['Scale'].default_value = 130
    ch.inputs['Color1'].default_value = (0.010, 0.010, 0.012, 1)
    ch.inputs['Color2'].default_value = (0.034, 0.035, 0.040, 1)
    l.new(co.outputs['Object'], ch.inputs['Vector'])
    l.new(ch.outputs['Color'], b.inputs['Base Color'])


def rubber(m):
    n, l = nodes(m)
    b = n['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.016, 0.016, 0.017, 1)
    b.inputs['Roughness'].default_value = 0.42 if WET else 0.78
    co, wa, no, mx, bu = (n.new(t) for t in ('ShaderNodeTexCoord', 'ShaderNodeTexWave', 'ShaderNodeTexNoise', 'ShaderNodeMath', 'ShaderNodeBump'))
    wa.wave_type, wa.bands_direction, wa.wave_profile = 'BANDS', 'X', 'SIN'   # rain grooves around the tyre
    wa.inputs['Scale'].default_value = 5.2
    wa.inputs['Distortion'].default_value = 1.2
    no.inputs['Scale'].default_value = 60
    mx.operation = 'ADD'
    bu.inputs['Strength'].default_value = 0.55
    bu.inputs['Distance'].default_value = 0.012
    l.new(co.outputs['Object'], wa.inputs['Vector'])
    l.new(co.outputs['Object'], no.inputs['Vector'])
    l.new(wa.outputs['Fac'], mx.inputs[0])
    l.new(no.outputs[0], mx.inputs[1])
    l.new(mx.outputs[0], bu.inputs['Height'])
    l.new(bu.outputs[0], b.inputs['Normal'])


if args.gt3 and STAGE >= 3:
    color = tuple(float(v) for v in os.environ.get('CAR_COLOR', '.78,.78,.77').split(','))
    car_911.look_gt3_991(gt3_parts, color, night=NIGHT)
    paint(bpy.data.materials['paint'], color, True); paint(bpy.data.materials['paint_bumper'], color, True)
    for m in ('paint', 'paint_bumper'):
        bpy.data.materials[m].node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = .1
    rubber(bpy.data.materials['rubber'])
elif args.car and STAGE >= 3:
    paint(bpy.data.objects['c_boot.008_0'].data.materials[0], tuple(float(v) for v in os.environ.get('CAR_COLOR', '.60,.008,.010').split(',')), True)
    rubber(bpy.data.objects['tyre_RL'].data.materials[0])
    for name, color, rough, metal, coat in (('silver', (.55, .56, .58), .24, 1, 0), ('plastic', (.012, .012, .013), .42, 0, 0), ('full_black', (.006, .006, .006), .6, 0, 0),
                                            ('window', (.010, .012, .014), .03, 0, 1), ('Material.001', (.03, .03, .032), .35, .3, 1)):
        b = bpy.data.materials[name].node_tree.nodes['Principled BSDF']
        for k, v in (('Base Color', (*color, 1)), ('Roughness', rough), ('Metallic', metal), ('Coat Weight', coat), ('Alpha', 1)):
            for li in list(b.inputs[k].links):
                bpy.data.materials[name].node_tree.links.remove(li)
            b.inputs[k].default_value = v
    lamp = bpy.data.objects['c_Plane.001_0'].data.materials[0].copy()
    bpy.data.objects['c_Plane.001_0'].data.materials[0] = lamp
    b = lamp.node_tree.nodes['Principled BSDF']
    b.inputs['Coat Weight'].default_value = 1
    b.inputs['Emission Strength'].default_value = 14 if NIGHT else .4     # the lamp picture says which parts glow
M = {k: bpy.data.materials.get(k) for k in ('paint', 'accent', 'carbon', 'rubber', 'metal', 'white', 'rainlight')}
if STAGE >= 3 and not args.car:
    paint(M['paint'], (0.010, 0.050, 0.42), True)
    paint(M['accent'], (0.95, 0.17, 0.012), True)
    carbon(M['carbon'])
    rubber(M['rubber'])
    bb = M['rainlight'].node_tree.nodes['Principled BSDF']
    bb.inputs['Base Color'].default_value = (0.25, 0.0, 0.0, 1)
    if NIGHT:
        bb.inputs['Emission Color'].default_value = (1.0, 0.025, 0.010, 1)
        bb.inputs['Emission Strength'].default_value = 26

# race number on the wing flap and the engine cover (invented team)
if STAGE >= 3 and not args.car:
    font_mat = new_mat('decal', (0.86, 0.86, 0.84), 0.35)
    for text, size, loc, rot in (
            ('ERGO', 0.135, (0, 2.640, 1.065), (math.radians(56), 0, math.radians(180))),
            ('10', 0.30, (0.029, 1.42, 0.83), (math.radians(90), 0, math.radians(90))),
            ('10', 0.30, (-0.029, 1.42, 0.83), (math.radians(90), 0, math.radians(-90)))):
        cu = bpy.data.curves.new('t' + text, 'FONT')
        cu.body, cu.size, cu.align_x, cu.align_y = text, size, 'CENTER', 'CENTER'
        cu.offset = 0.004
        cu.extrude = 0.0008
        o = bpy.data.objects.new('t' + text, cu)
        cu.materials.append(font_mat)
        o.location, o.rotation_euler, o.parent = loc, rot, rig
        sc.collection.objects.link(o)

# ---------- the road ----------
HALF = 6.2
if STAGE >= 4:
    road_m = bpy.data.materials.new('road')
    n, l = nodes(road_m)
    b = n['Principled BSDF']
    geo, mp = n.new('ShaderNodeNewGeometry'), n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1 / 3.6,) * 3
    l.new(geo.outputs['Position'], mp.inputs[0])
    tex = {}
    for key, file, data in (('diff', 'asphalt_track_diff_2k.jpg', False), ('rough', 'asphalt_track_rough_2k.exr', True),
                            ('nor', 'asphalt_track_nor_gl_2k.exr', True)):
        t = n.new('ShaderNodeTexImage')
        t.image = image(os.path.join(A, 'asphalt_track', 'textures', file), data)
        l.new(mp.outputs[0], t.inputs[0])
        tex[key] = t
    nm = n.new('ShaderNodeNormalMap')
    nm.inputs['Strength'].default_value = 0.35 if WET else 0.9
    l.new(tex['nor'].outputs[0], nm.inputs['Color'])
    hsv = n.new('ShaderNodeHueSaturation')
    hsv.inputs['Value'].default_value = 0.30 if WET else 0.62
    hsv.inputs['Saturation'].default_value = 0.6
    l.new(tex['diff'].outputs[0], hsv.inputs['Color'])
    l.new(hsv.outputs[0], b.inputs['Base Color'])
    if WET:
        # standing water: a noise mask, stretched along the track, drives roughness and flattens the normals
        m2, no, ra, mr = n.new('ShaderNodeMapping'), n.new('ShaderNodeTexNoise'), n.new('ShaderNodeValToRGB'), n.new('ShaderNodeMix')
        m2.inputs['Scale'].default_value = (0.55, 0.16, 1)
        no.inputs['Detail'].default_value = 5
        l.new(geo.outputs['Position'], m2.inputs[0])
        l.new(m2.outputs[0], no.inputs['Vector'])
        l.new(no.outputs[0], ra.inputs[0])
        ra.color_ramp.elements[0].position, ra.color_ramp.elements[1].position = 0.42, 0.60
        ra.color_ramp.elements[0].color = (0.035, 0.035, 0.035, 1)
        ra.color_ramp.elements[1].color = (0.24, 0.24, 0.24, 1)
        l.new(ra.outputs[0], b.inputs['Roughness'])
        # rain rings in the water
        vo, mu, si, bu = n.new('ShaderNodeTexVoronoi'), n.new('ShaderNodeMath'), n.new('ShaderNodeMath'), n.new('ShaderNodeBump')
        vo.voronoi_dimensions = '4D'
        vo.inputs['Scale'].default_value = 5.5
        l.new(geo.outputs['Position'], vo.inputs['Vector'])
        vo.inputs['W'].default_value = 0
        vo.inputs['W'].keyframe_insert('default_value', frame=0)
        vo.inputs['W'].default_value = 60
        vo.inputs['W'].keyframe_insert('default_value', frame=TOTAL)
        make_linear(road_m.node_tree)
        mu.operation, mu.inputs[1].default_value = 'MULTIPLY', 42
        si.operation = 'SINE'
        l.new(vo.outputs['Distance'], mu.inputs[0])
        l.new(mu.outputs[0], si.inputs[0])
        bu.inputs['Strength'].default_value = 0.10
        bu.inputs['Distance'].default_value = 0.004
        l.new(si.outputs[0], bu.inputs['Height'])
        l.new(nm.outputs[0], bu.inputs['Normal'])
        l.new(bu.outputs[0], b.inputs['Normal'])
        b.inputs['Specular IOR Level'].default_value = 0.65
    else:
        l.new(tex['rough'].outputs[0], b.inputs['Roughness'])
        l.new(nm.outputs[0], b.inputs['Normal'])
else:
    road_m = new_mat('road', (0.16, 0.16, 0.17) if STAGE != 1 else (0.10, 0.10, 0.11), 0.7)

line_m = new_mat('line', (0.72, 0.72, 0.70), 0.25 if WET else 0.5)
red_m = new_mat('red', (0.62, 0.015, 0.012), 0.16 if WET else 0.45)
white_m = new_mat('kerbwhite', (0.74, 0.74, 0.72), 0.16 if WET else 0.45)
if STAGE >= 4:
    grass_m = bpy.data.materials.new('grass')
    n, l = nodes(grass_m)
    b = n['Principled BSDF']
    geo, mp = n.new('ShaderNodeNewGeometry'), n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (0.4,) * 3
    l.new(geo.outputs['Position'], mp.inputs[0])
    t, hs = n.new('ShaderNodeTexImage'), n.new('ShaderNodeHueSaturation')
    t.image = image(os.path.join(A, 'sparse_grass', 'textures', 'sparse_grass_diff_2k.jpg'))
    hs.inputs['Value'].default_value = 0.55
    l.new(mp.outputs[0], t.inputs[0])
    l.new(t.outputs[0], hs.inputs['Color'])
    l.new(hs.outputs[0], b.inputs['Base Color'])
    t2, nm2 = n.new('ShaderNodeTexImage'), n.new('ShaderNodeNormalMap')
    t2.image = image(os.path.join(A, 'sparse_grass', 'textures', 'sparse_grass_nor_gl_2k.exr'), True)
    l.new(mp.outputs[0], t2.inputs[0])
    l.new(t2.outputs[0], nm2.inputs['Color'])
    l.new(nm2.outputs[0], b.inputs['Normal'])
    b.inputs['Roughness'].default_value = 0.55 if WET else 0.9
else:
    grass_m = new_mat('grass', (0.10, 0.36, 0.05) if STAGE == 1 else (0.10, 0.11, 0.09), 1)

strip('road', -HALF, HALF, 0.0, road_m)
strip('grassL', -160, -HALF - 0.9, -0.03, grass_m)
strip('grassR', HALF + 0.9, 160, -0.03, grass_m)
for s in (-1, 1):
    a, c = sorted((s * (HALF - 0.45), s * (HALF - 0.30)))
    strip('line', a, c, 0.004, line_m)
    # kerb: raised, alternating blocks
    for k, mat in enumerate((red_m, white_m)):
        v, f = [], []
        for i in range(k, 330, 2):
            y0, y1 = 60 - i * 1.2, 60 - (i + 1) * 1.2
            q = len(v)
            xi, xo = s * HALF, s * (HALF + 0.9)
            v += [(xi, y0, .004), (xo, y0, .075), (xo, y1, .075), (xi, y1, .004), (xo, y0, -.05), (xo, y1, -.05)]
            f += [(q, q + 1, q + 2, q + 3), (q + 1, q + 4, q + 5, q + 2)]
        obj('kerb', v, f, mat)

# ---------- barriers, boards, floodlights ----------
steel = new_mat('steel', (0.42, 0.43, 0.45), 0.32, 0.9)
dark = new_mat('dark', (0.03, 0.032, 0.036), 0.5, 0.3)
RAIL = 9.6
if STAGE == 1:
    toy = [new_mat('toy%d' % i, c, 0.8) for i, c in enumerate([(0.05, 0.10, 0.75), (0.85, 0.42, 0.02), (0.7, 0.7, 0.7), (0.03, 0.42, 0.08)])]
    for s in (-1, 1):
        for i in range(60):
            cube('b', (0.5, 2.4, 0.9), (s * RAIL, 50 - i * 5, 0.45), toy[2])
        for i in range(70):
            cube('t', (3.2, 3.2, 6 + rnd.random() * 4), (s * (17 + rnd.random() * 26), 55 - i * 5.4, 4), toy[3])
        for i in range(9):
            cube('p', (0.5, 0.5, 11), (s * 11.4, 20 - i * 36, 5.5), toy[1])
elif STAGE >= 2:
    if not CLAY:
        block = append('concrete_road_barrier')[0]
    else:
        block = append('concrete_road_barrier')[0]
    d = block.dimensions
    along_x = d.x > d.y
    length = max(d.x, d.y)
    for s in (-1, 1):
        for i in range(int(360 / length)):
            o = bpy.data.objects.new('block', block.data)
            o.location = (s * RAIL, 60 - i * length, 0)
            o.scale = block.scale
            if along_x:
                o.rotation_euler = (0, 0, math.pi / 2)
            sc.collection.objects.link(o)
        # catch fence: posts and cables
        for i in range(90):
            p = car['rod']('post', (s * (RAIL + 0.35), 58 - i * 4, 0), (s * (RAIL + 0.35), 58 - i * 4, 3.3), 0.045, steel, 8)
        for z in (1.2, 1.6, 2.0, 2.4, 2.8, 3.2):
            car['rod']('cable', (s * (RAIL + 0.35), 60, z), (s * (RAIL + 0.35), -320, z), 0.012, steel, 5)
        # floodlight masts
        for i in range(9):
            y = 14 - i * 34
            car['rod']('mast', (s * 11.6, y, 0), (s * 11.6, y, 11.5), 0.13, steel, 12)
            cube('head', (0.35, 2.6, 0.8), (s * 11.45, y, 11.5), dark)
            if NIGHT:
                glow = bpy.data.materials.get('lamp') or new_mat('lamp', (1, 1, 1), 0.5, 0, (1.0, 0.86, 0.66), 40)
                glow.cycles.emission_sampling = 'NONE'
                for k in range(4):
                    cube('lamp', (0.05, 0.46, 0.5), (s * 11.25, y - 0.93 + k * 0.62, 11.45), glow)
                li = bpy.data.lights.new('flood', 'SPOT')
                li.energy, li.color, li.spot_size, li.spot_blend = 11000, (1.0, 0.83, 0.62), math.radians(105), 0.5
                li.shadow_soft_size = 0.5
                lo = bpy.data.objects.new('flood', li)
                lo.location = (s * 11.1, y, 11.3)
                lo.rotation_euler = (Vector((s * 1.0, y - 5, 0)) - lo.location).to_track_quat('-Z', 'Y').to_euler()
                sc.collection.objects.link(lo)
if WORLD:
    boards = [('VOLTARA', (0.010, 0.035, 0.16), (1.0, 0.65, 0.05)), ('KESHET OIL', (0.012, 0.012, 0.014), (1.0, 0.20, 0.02)),
              ('ZAVA TYRES', (0.45, 0.012, 0.015), (0.9, 0.9, 0.88)), ('NOVAPAY', (0.07, 0.012, 0.16), (0.9, 0.9, 0.95))]
    for s in (-1, 1):
        for i in range(22):
            name, bg, fg = boards[(i + (s > 0) * 2) % 4]
            y = 46 - i * 15
            bm = bpy.data.materials.get('bd' + name) or new_mat('bd' + name, bg, 0.35)
            fm = bpy.data.materials.get('fd' + name) or new_mat('fd' + name, fg, 0.4, 0, fg, 0.6 if NIGHT else 0)
            cube('board', (0.08, 8.4, 0.95), (s * (RAIL - 0.36), y, 0.56), bm)
            cu = bpy.data.curves.new('bt', 'FONT')
            cu.body, cu.size, cu.align_x, cu.align_y = name, 0.95, 'CENTER', 'CENTER'
            cu.materials.append(fm)
            o = bpy.data.objects.new('bt', cu)
            o.location = (s * (RAIL - 0.405), y, 0.56)
            o.rotation_euler = (math.pi / 2, 0, -s * math.pi / 2)
            sc.collection.objects.link(o)

    # ---------- the forest: instances of scanned firs ----------
    trees = [o for o in append('fir_tree_01') if 'LOD1' in o.name and o.dimensions.z > 5]
    print('TREES', [(o.name, round(o.dimensions.z, 1), len(o.data.polygons)) for o in trees])
    for s in (-1, 1):
        for i in range(150):
            row = rnd.random() ** 1.5
            src = trees[i % len(trees)]
            o = bpy.data.objects.new('fir', src.data)
            k = (12 + rnd.random() * 7) / max(src.dimensions.z, 0.1)
            o.scale = (k * src.scale.x, k * src.scale.y, k * src.scale.z)
            o.rotation_euler = (0, 0, rnd.random() * 6.3)
            o.location = (s * (15.5 + row * 26), 30 - i * 2.2 + (rnd.random() - .5) * 5, -0.1)
            sc.collection.objects.link(o)

# ---------- step 1 replaces the car with boxes ----------
if STAGE == 1:
    for o in list(sc.collection.objects):
        if o in car_parts or (o.parent and o.parent.name.startswith('wheel_')):
            o.hide_render = True
    blue, orange, black = (new_mat('box%d' % i, c, 0.8) for i, c in enumerate([(0.02, 0.09, 0.80), (0.95, 0.22, 0.01), (0.02, 0.02, 0.02)]))
    yellow = new_mat('box9', (0.75, 0.03, 0.02), 0.8)
    for size, pos, mat in (((1.80, 4.35, 0.50), (0, -0.06, 0.47), yellow), ((1.35, 2.1, 0.48), (0, 0.25, 0.96), black),
                           *(((0.28, 0.66, 0.66), (x, y, 0.33), black) for x in (-.80, .80) for y in (-1.274, 1.167))) if args.car else (((0.85, 4.4, 0.45), (0, -0.2, 0.42), blue), ((1.9, 0.5, 0.12), (0, -2.6, 0.2), orange),
                           ((1.1, 0.4, 0.12), (0, 2.35, 1.0), orange), ((0.12, 0.3, 0.6), (0, 2.2, 0.72), black),
                           ((0.4, 0.8, 0.4), (0, 0.6, 0.85), blue), ((1.5, 1.6, 0.3), (0, 0.3, 0.35), blue),
                           ((0.35, 0.7, 0.7), (0.84, -1.72, 0.35), black), ((0.35, 0.7, 0.7), (-0.84, -1.72, 0.35), black),
                           ((0.42, 0.74, 0.74), (0.84, 1.62, 0.37), black), ((0.42, 0.74, 0.74), (-0.84, 1.62, 0.37), black)):
        cube('boxcar', size, pos, mat).parent = rig

# ---------- light ----------
w = bpy.data.worlds.new('w')
sc.world = w
w.use_nodes = True
wn, wl = w.node_tree.nodes, w.node_tree.links
bg = wn['Background']
sky = {4: ('kloofendal_48d_partly_cloudy_puresky', 0.75, (1, 1, 1), 160), 5: ('kloofendal_48d_partly_cloudy_puresky', 0.75, (1, 1, 1), 160)}.get(STAGE)
if NIGHT:
    sky = ('qwantani_dusk_2_puresky', 0.55, (0.80, 0.90, 1.12), 95) if STAGE == 6 else ('kloofendal_overcast_puresky', 0.13, (0.62, 0.80, 1.25), 0)
if sky:
    name, power, tint, turn = sky
    e, mp, co, mul = wn.new('ShaderNodeTexEnvironment'), wn.new('ShaderNodeMapping'), wn.new('ShaderNodeTexCoord'), wn.new('ShaderNodeMix')
    e.image = image(os.path.join(A, name, name + '.hdr'))
    mp.inputs['Rotation'].default_value = (0, 0, math.radians(turn))
    mul.data_type, mul.blend_type = 'RGBA', 'MULTIPLY'
    mul.inputs[0].default_value = 1
    mul.inputs[7].default_value = (*tint, 1)
    wl.new(co.outputs['Generated'], mp.inputs[0])
    wl.new(mp.outputs[0], e.inputs[0])
    wl.new(e.outputs[0], mul.inputs[6])
    wl.new(mul.outputs[2], bg.inputs[0])
    bg.inputs[1].default_value = power
else:
    bg.inputs[0].default_value = {1: (0.22, 0.52, 0.95, 1), 2: (0.72, 0.74, 0.78, 1), 3: (0.62, 0.66, 0.72, 1)}[STAGE]
    bg.inputs[1].default_value = {1: 0.9, 2: 0.75, 3: 0.8}[STAGE]
if STAGE <= 3:
    li = bpy.data.lights.new('sun', 'SUN')
    li.energy, li.angle = (3.2, 0.01) if STAGE == 1 else (2.0, 0.25)
    lo = bpy.data.objects.new('sun', li)
    lo.rotation_euler = (math.radians(48), 0, math.radians(130))
    sc.collection.objects.link(lo)
if NIGHT:  # the rain light really lights the road, and a soft rim follows the car
    for kind, energy, color, loc, tgt, size in (('AREA', 7 if WET else 12, (1.0, 0.03, 0.012), (0, 2.32, 0.62) if args.car else (0, 2.62, 0.39), (0, 6.5, 0), 0.9 if args.car else 0.12),
                                                ('AREA', 260, (0.55, 0.72, 1.0), (-4.2, -3.5, 3.4), (0, 0.6, 0.5), 2.2)):
        li = bpy.data.lights.new('l', kind)
        li.energy, li.color, li.size = energy, color, size
        lo = bpy.data.objects.new('l', li)
        lo.location, lo.parent = loc, rig
        lo.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        lo.visible_glossy = energy < 100 and not args.car
        lo.visible_camera = False
        sc.collection.objects.link(lo)
if CLAY:
    clay = new_mat('clay', (0.62, 0.61, 0.60), 0.75)
    bpy.context.view_layer.material_override = clay

# ---------- one continuous camera ----------
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.lens = 46
cam.data.dof.use_dof = STAGE >= 5
cam.data.dof.aperture_fstop = 2.8


def camera_at(frame):
    t = max(0.0, min(1.0, frame / TOTAL))
    e = t * t * (3 - 2 * t)
    az, dist, h = math.radians(36 - 27 * e), 8.6 - 3.1 * e, 1.42 - 0.66 * e
    y = -SPEED * frame / FPS
    shake = 0.010
    loc = Vector((math.sin(az) * dist + shake * math.sin(frame * 0.9), y + 0.7 + math.cos(az) * dist, h + shake * math.sin(frame * 1.31 + 1)))
    tgt = Vector((0.05, y + 0.75 + 0.6 * e, 1.30 - 0.20 * e))
    return loc, tgt


# ---------- render settings ----------
r = sc.render
W, H = map(int, args.res.split('x'))
r.engine = 'CYCLES'
c = sc.cycles
c.device = 'CPU'
c.samples = args.samples if STAGE >= 3 else min(args.samples, 8)
c.use_adaptive_sampling, c.adaptive_threshold = True, 0.06
c.use_denoising, c.denoiser = True, 'OPENIMAGEDENOISE'
c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transparent_max_bounces = 3, 1, 2, 6
c.sample_clamp_indirect = 4
c.caustics_reflective = c.caustics_refractive = False
r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, 100
r.use_persistent_data = True
r.use_motion_blur, r.motion_blur_shutter = STAGE >= 3, 0.5
if args.threads:
    r.threads_mode, r.threads = 'FIXED', args.threads
sc.view_layers[0].use_pass_z = True
im = r.image_settings
if hasattr(im, 'media_type'):
    im.media_type = 'MULTI_LAYER_IMAGE'
im.file_format, im.color_depth, im.exr_codec = 'OPEN_EXR_MULTILAYER', '16', 'ZIP'

span, _, step = args.frames.partition(':')
f0, f1 = (int(v) for v in (span.split('-') if '-' in span else (span, span)))
cams = {}
for f in range(f0, f1 + 1, int(step or 1)):
    path = os.path.join(args.out, f's{STAGE}_{f:04d}.exr')
    if os.path.exists(path) and os.path.getsize(path) > 10000:
        continue
    for k in (f - 1, f, f + 1):  # keys around the frame, so the camera has true motion blur
        loc, tgt = camera_at(k)
        cam.location = loc
        cam.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
        cam.data.dof.focus_distance = (Vector((0, tgt.y + 1.2, 0.6)) - loc).length
        cam.keyframe_insert('location', frame=k)
        cam.keyframe_insert('rotation_euler', frame=k)
        cam.data.dof.keyframe_insert('focus_distance', frame=k)
    make_linear(cam)
    sc.frame_set(f)
    r.filepath = path
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print(f'FRAME s{STAGE} {f} {time.time() - t:.1f}s', flush=True)
json.dump({'lens': cam.data.lens, 'speed': SPEED, 'fps': FPS, 'total': TOTAL}, open(os.path.join(args.out, 'film.json'), 'w'))
