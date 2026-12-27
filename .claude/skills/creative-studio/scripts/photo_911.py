"""The 911 GT3 inside a real photograph.  python photo_911.py MODEL.glb SOLVE.json OUT.jpg [--dist M] [--side DEG] [--turn DEG] [--height M]
      [--size WxH] [--samples N] [--lights] [--steer DEG] [--crop x0,y0,x1,y1] [--exr-only]
SOLVE.json comes from plate_solve.py (photo + HDRI from the same spot). The HDRI lights and is reflected in the car, a shadow catcher puts its
shadow on the real asphalt, and the camera's own response curve grades it. --turn 0 = nose towards the camera, 180 = tail. Car width is 1.98 m.
"""
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector

arg = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
SRC, SOL, OUT = sys.argv[1:4]
sol = json.load(open(SOL))
W, H = (int(v) for v in arg('--size', '1920x1280').split('x'))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import car_911
parts, hubs = car_911.load_gt3_991(SRC)
car_911.look_gt3_991(parts); car_911.real_gt3_991(parts, lights='--lights' in sys.argv, plate=arg('--plate', '911 GT3'))
steer = math.radians(float(arg('--steer', '0')))
for k in ('FL', 'FR'):
    hubs[k].rotation_euler.z = steer; bpy.data.objects['brake_' + k].rotation_euler.z = steer
root = bpy.data.objects.new('car', None); sc.collection.objects.link(root)
for o in list(sc.objects):
    if o.parent is None and o is not root:
        o.parent = root
dist, side = float(arg('--dist', '7')), math.radians(float(arg('--side', '0')))
root.location = (dist * math.sin(side), dist * math.cos(side), 0)          # camera at the origin, looks along +y; the car's nose is -y
root.rotation_euler.z = math.radians(float(arg('--turn', '35')))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree
env = nt.nodes.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(os.path.abspath(sol['pano']))
mp = nt.nodes.new('ShaderNodeMapping'); tc = nt.nodes.new('ShaderNodeTexCoord')
mp.inputs['Rotation'].default_value[2] = (.5 - sol['yaw'] / 360) * math.tau - math.pi / 2
nt.links.new(tc.outputs['Generated'], mp.inputs[0]); nt.links.new(mp.outputs[0], env.inputs[0]); nt.links.new(env.outputs[0], nt.nodes['Background'].inputs[0])
w.cycles.sampling_method = 'MANUAL'; w.cycles.sample_map_resolution = 4096
g = bpy.data.materials.new('ground'); g.use_nodes = True; b = g.node_tree.nodes['Principled BSDF']
b.inputs['Base Color'].default_value = (.075, .072, .068, 1); b.inputs['Roughness'].default_value = float(arg('--ground-rough', '.75'))
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, dist, 0)); gr = bpy.context.object; gr.data.materials.append(g); gr.is_shadow_catcher = True
f_px = sol['focal'] * W / 36
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
FULL_H = W / 1.5                                                           # the photo is 3:2
cam.data.sensor_width, cam.data.lens = 36, sol['focal']; cam.location = (0, 0, float(arg('--height', '1.3')))
cam.rotation_euler = (math.pi / 2 + math.atan((sol['horizon'] - .5) * FULL_H / f_px), 0, 0)
cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = float(arg('--fstop', '8')); cam.data.dof.focus_distance = max(dist - 1.6, 1)
r, c = sc.render, sc.cycles
r.engine = 'CYCLES'; r.film_transparent = True; r.resolution_x, r.resolution_y = W, H
c.samples = int(arg('--samples', '64')); c.use_denoising = True; c.denoising_prefilter = 'ACCURATE'; c.max_bounces = 10; c.transparent_max_bounces = 16
c.sample_clamp_indirect = 8; c.caustics_reflective = c.caustics_refractive = False; c.filter_width = 1.3; c.film_transparent_glass = True
r.threads_mode = 'FIXED'; r.threads = int(arg('--threads', '4'))
r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_mode = 'RGBA'; r.image_settings.color_depth = '16'
exr = os.path.splitext(os.path.abspath(OUT))[0] + '.exr'; r.filepath = exr
bpy.ops.render.render(write_still=True)
im = bpy.data.images.load(exr); im.colorspace_settings.name = 'Non-Color'
a = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(a); np.save(exr.replace('.exr', '.npy'), a.reshape(H, W, 4)[::-1])
print('SHOT', OUT, flush=True)
