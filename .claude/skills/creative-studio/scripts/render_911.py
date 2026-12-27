"""Studio pictures and a web GLB of the 911.   python render_911.py SOURCE.glb OUTDIR [--views a,b] [--size WxH] [--samples N] [--color r,g,b] [--glb]
Models: --gt3-991 "2013 Porsche 911 GT3" by ProDevelo, --gt3 "2018 Porsche 911 GT3 RS Weissach" by 890244234 (both CC BY 4.0).
Default: "(FREE) Porsche 911 Carrera 4S" by karolmiklas, CC BY-SA 4.0. Changes: clear-coat shell, ground, signature and
number plates removed; new materials, lights and cameras.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

arg = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
SRC, OUT = sys.argv[1:3]
COLOR = tuple(float(v) for v in arg('--color', '.50,.006,.008').split(','))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import car_911
GT3 = '--gt3' in sys.argv
G991 = '--gt3-991' in sys.argv                                           # the regular GT3 (2013)
if GT3:
    parts, hubs = car_911.load_gt3(SRC), {}
elif G991:
    parts, hubs = car_911.load_gt3_991(SRC)
else:
    parts, hubs, brakes = car_911.load(SRC, carrera='--4s' not in sys.argv)


def mat(name, color=None, rough=.5, metal=0., coat=0., emit=0., trans=0., alpha=1.):
    m = bpy.data.materials[name]
    b = m.node_tree.nodes['Principled BSDF']
    keep = color is None
    for k, v in (('Base Color', None if keep else (*color, 1)), ('Roughness', rough), ('Metallic', metal), ('Coat Weight', coat), ('Coat Roughness', .02),
                 ('Transmission Weight', trans), ('Alpha', alpha)):
        if v is None:
            continue
        for l in list(b.inputs[k].links):
            m.node_tree.links.remove(l)
        b.inputs[k].default_value = v
    if emit:
        b.inputs['Emission Color'].default_value = (*(color or (1, 1, 1)), 1)
        b.inputs['Emission Strength'].default_value = emit
    return m


def export():
    bpy.ops.export_scene.gltf(filepath=f'{OUT}/car-911-raw.glb', export_apply=True, export_yup=True, export_cameras=False, export_lights=False, export_animations=False)
    print('GLB written')


if G991:
    PAINT = COLOR if '--color' in sys.argv else (.80, .80, .79)
    if '--glb' in sys.argv:
        car_911.look_gt3_991(parts, PAINT, web=True); car_911.split_ends(parts); export()
        sys.exit()
    car_911.look_gt3_991(parts, PAINT)
elif GT3:
    PAINT = COLOR if '--color' in sys.argv else (.10, .50, .012)
    for n in ('material', 'auto_15', 'auto_1'):
        mat(n, PAINT, .32, .25, 1)
    for n, c_, ro, me, co in (('auto_2', (.012, .012, .013), .35, 0, .6), ('auto_12', (.016, .016, .018), .30, 0, 1), ('auto_3', (.008, .008, .008), .6, 0, 0), ('material_30', (.016, .016, .017), .72, 0, 0),
                              ('Color_M07', (.05, .05, .054), .28, .9, .3), ('Color_003', (.6, .6, .62), .3, 1, 0), ('auto_14', (.010, .012, .014), .02, 0, 1), ('auto_17', (.02, .02, .022), .4, 0, .4),
                              ('Calipers1', (.85, .50, 0), .35, 0, 1), ('Brake_Discs1', (.35, .35, .36), .35, 1, 0)):
        mat(n, c_, ro, me, co)
    mat('Translucent_Glass_Gray_2', (.9, .93, .95), 0, 0, 0, 0, 0, .18); mat('auto_22', (.5, .004, .003), .2, 0, 1, 2.5); mat('material_8', (1, .97, .92), .3, 0, 0, 5)
    if '--glb' in sys.argv:
        bpy.data.materials['auto_22'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 1
        bpy.data.materials['material_8'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 1
        bpy.ops.export_scene.gltf(filepath=f'{OUT}/car-911-raw.glb', export_apply=True, export_yup=True, export_cameras=False, export_lights=False, export_animations=False)
        print('GLB written')
else:
    mat('paint', COLOR, .32, .35, 1)
    mat('silver', (.62, .63, .65), .22, 1)
    mat('plastic', (.012, .012, .013), .42)
    mat('full_black', (.006, .006, .006), .6)
    mat('rubber', (.016, .016, .017), .78)
    mat('window', (.010, .012, .014), .02, 0, 1)
    mat('glass', (.9, .93, .95), .0, 0, 0, 0, 0, .16)
    mat('lights', (1, .97, .92), .3, 0, 0, 4)
    mat('Material.001', (.85, .50, .0), .35, 0, 1)
    lamp = bpy.data.materials['tex_shiny']
    b = lamp.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .12

    lamp = bpy.data.materials['tex_shiny'].node_tree.nodes['Principled BSDF']
    lamp.inputs['Coat Weight'].default_value, lamp.inputs['Emission Strength'].default_value = 1, 3
    if '--glb' in sys.argv:
        bpy.data.materials['Material.001'].name = 'caliper'
        lamp.inputs['Emission Strength'].default_value = 1
        bpy.ops.export_scene.gltf(filepath=f'{OUT}/car-911-raw.glb', export_apply=True, export_yup=True, export_cameras=False, export_lights=False, export_animations=False)
        print('GLB written'); lamp.inputs['Emission Strength'].default_value = 3
for k in () if GT3 else ('FL', 'FR'):                                                    # a touch of steering looks alive
    hubs[k].rotation_euler.z = math.radians(-16); bpy.data.objects['brake_' + k].rotation_euler.z = math.radians(-16)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (.010, .011, .013, 1)
GROUND = 0.0
fl = bpy.data.materials.new('floor'); fl.use_nodes = True
b = fl.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.012, .0125, .014, 1); b.inputs['Roughness'].default_value = .13; b.inputs['Specular IOR Level'].default_value = .28
bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, GROUND)); bpy.context.object.data.materials.append(fl)


def soft(loc, tgt, sx, sy, e, c=(1, 1, 1)):
    loc, tgt = Vector(loc) + Vector((0, 0, .63)), Vector(tgt) + Vector((0, 0, .63))
    li = bpy.data.lights.new('a', 'AREA'); li.shape, li.size, li.size_y, li.energy, li.color = 'RECTANGLE', sx, sy, e, c
    o = bpy.data.objects.new('a', li); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.collection.objects.link(o)


soft((0, .1, 3.3), (0, 0, 0), 1.5, 5.6, 230)                              # the long box that draws the roof line
soft((-4.6, 0, 1.5), (0, 0, .1), 6.0, .45, 62, (.80, .89, 1))            # a thin strip on each side for the shoulders
soft((4.6, 0, 1.5), (0, 0, .1), 6.0, .45, 62, (1, .90, .78))
soft((0, -6.2, 1.9), (0, -1.6, .1), 3.2, .45, 50)
soft((0, 6.2, 1.9), (0, 1.6, .1), 3.2, .45, 50)

cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
r, c = sc.render, sc.cycles
r.engine = 'CYCLES'; c.samples = int(arg('--samples', '24')); c.use_denoising = True; c.max_bounces = 6; c.transparent_max_bounces = 8; c.sample_clamp_indirect = 6
r.resolution_x, r.resolution_y = (int(v) for v in arg('--size', '960x540').split('x'))
r.use_persistent_data = True
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .35
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 94
VIEWS = {'front34': ((-4.3, -6.3, .55), (0, -.12, -.09), 62), 'rear34': ((-4.3, 6.4, .85), (0, .10, -.10), 62), 'side': ((-12.5, 0, .10), (0, -.06, -.06), 92),
         'front': ((0, -11, .18), (0, 0, -.05), 110), 'rear': ((0, 11, .35), (0, 0, -.05), 110), 'light': ((-2.05, -3.55, .32), (-.55, -1.70, .0), 85)}
for name in arg('--views', 'front34').split(','):
    loc, tgt, lens = VIEWS[name]
    loc, tgt = Vector(loc) + Vector((0, 0, .63)), Vector(tgt) + Vector((0, 0, .63))
    cam.location, cam.data.lens = loc, lens
    cam.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
    r.filepath = f'{OUT}/{name}.jpg'
    bpy.ops.render.render(write_still=True); print('SHOT', name, flush=True)
