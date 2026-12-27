"""Builds the open-wheel race car in Blender and exports models/car.glb.
Run with Blender's Python module:  python make_car.py   (pip install bpy, Python 3.11)
Nose points to Blender -Y, which becomes +Z in glTF / three.js.
"""
import math
import os
import bpy
from mathutils import Vector

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'models', 'car.glb')

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def material(name, color, metal, rough):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Metallic'].default_value = metal
    b.inputs['Roughness'].default_value = rough
    return m


PAINT = material('paint', (0.015, 0.05, 0.35), 0.55, 0.28)
ACCENT = material('accent', (0.85, 0.18, 0.02), 0.45, 0.30)
CARBON = material('carbon', (0.015, 0.015, 0.018), 0.35, 0.42)
RUBBER = material('rubber', (0.012, 0.012, 0.012), 0.0, 0.92)
METAL = material('metal', (0.55, 0.55, 0.58), 1.0, 0.25)
WHITE = material('white', (0.8, 0.8, 0.8), 0.2, 0.4)
LIGHT = material('rainlight', (1.0, 0.02, 0.01), 0.0, 0.5)


def mesh_object(name, verts, faces, mat, smooth=True, parent=None, location=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    ob = bpy.data.objects.new(name, me)
    scene.collection.objects.link(ob)
    me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = smooth
    ob.location = location
    if parent:
        ob.parent = parent
    return ob


def bevel(ob, width, segments=2):
    m = ob.modifiers.new('bevel', 'BEVEL')
    m.width = width
    m.segments = segments
    m.limit_method = 'ANGLE'
    return ob


def loft(name, stations, mat, sides=28, power=2.6, x_offset=0.0):
    """stations: (y, half_width, z_bottom, z_top). Each ring is a superellipse."""
    verts, faces = [], []
    for y, hw, z0, z1 in stations:
        cz, hz = (z0 + z1) / 2, (z1 - z0) / 2
        for i in range(sides):
            a = 2 * math.pi * i / sides
            c, s = math.cos(a), math.sin(a)
            x = math.copysign(abs(c) ** (2 / power), c) * hw
            z = math.copysign(abs(s) ** (2 / power), s) * hz
            verts.append((x + x_offset, y, cz + z))
    for r in range(len(stations) - 1):
        for i in range(sides):
            a = r * sides + i
            b = r * sides + (i + 1) % sides
            faces.append((a, b, b + sides, a + sides))
    faces.append(tuple(range(sides - 1, -1, -1)))
    last = (len(stations) - 1) * sides
    faces.append(tuple(range(last, last + sides)))
    return mesh_object(name, verts, faces, mat)


def box(name, size, pos, mat, round_=0.02, rot=(0, 0, 0)):
    sx, sy, sz = (s / 2 for s in size)
    v = [(-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz),
         (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    ob = mesh_object(name, v, f, mat, smooth=False, location=pos)
    ob.rotation_euler = rot
    if round_:
        bevel(ob, round_)
    return ob


def rod(name, a, b, radius, mat, sides=8):
    a, b = Vector(a), Vector(b)
    d = b - a
    q = Vector((0, 0, 1)).rotation_difference(d.normalized())
    verts, faces = [], []
    for k, c in enumerate((a, b)):
        for i in range(sides):
            t = 2 * math.pi * i / sides
            verts.append(c + q @ Vector((math.cos(t) * radius, math.sin(t) * radius, 0)))
    for i in range(sides):
        j = (i + 1) % sides
        faces.append((i, j, j + sides, i + sides))
    faces.append(tuple(range(sides - 1, -1, -1)))
    faces.append(tuple(range(sides, 2 * sides)))
    return mesh_object(name, verts, faces, mat)


def lathe(name, profile, mat, parent, sides=36):
    """profile: list of (x_along_axle, radius). The axle is the X axis."""
    verts, faces = [], []
    n = len(profile)
    for i in range(sides):
        t = 2 * math.pi * i / sides
        for x, r in profile:
            verts.append((x, math.cos(t) * r, math.sin(t) * r))
    for i in range(sides):
        j = (i + 1) % sides
        for k in range(n - 1):
            faces.append((i * n + k, j * n + k, j * n + k + 1, i * n + k + 1))
    return mesh_object(name, verts, faces, mat, parent=parent)


def foil(name, half_span, chord, pos, mat, angle, dip=0.0, camber=0.10, thick=0.10, spans=12):
    """A real wing section swept along X. dip lowers the middle (spoon shape); positive angle lifts the trailing edge (+Y)."""
    n, prof = 14, []
    for i in range(n + 1):  # upper side, leading to trailing edge
        t = 0.5 - 0.5 * math.cos(math.pi * i / n)
        yt = 5 * thick * (0.2969 * t ** .5 - 0.126 * t - 0.3516 * t * t + 0.2843 * t ** 3 - 0.1036 * t ** 4)
        prof.append((t, -4 * camber * t * (1 - t) + yt))
    for i in range(n - 1, 0, -1):
        t = 0.5 - 0.5 * math.cos(math.pi * i / n)
        yt = 5 * thick * (0.2969 * t ** .5 - 0.126 * t - 0.3516 * t * t + 0.2843 * t ** 3 - 0.1036 * t ** 4)
        prof.append((t, -4 * camber * t * (1 - t) - yt))
    ca, sa, m = math.cos(angle), math.sin(angle), len(prof)
    verts, faces = [], []
    for j in range(spans + 1):
        u = 2 * j / spans - 1
        z0 = -dip * (1 - u * u)
        for t, z in prof:
            verts.append((u * half_span, (t * ca - z * sa) * chord, (t * sa + z * ca) * chord + z0))
    for j in range(spans):
        for i in range(m):
            a, b = j * m + i, j * m + (i + 1) % m
            faces.append((a, a + m, b + m, b))
    faces.append(tuple(range(m)))
    faces.append(tuple(range(spans * m + m - 1, spans * m - 1, -1)))
    return mesh_object(name, verts, faces, mat, location=pos)


def wheel(name, x, y, radius, width):
    hub = bpy.data.objects.new(name, None)
    scene.collection.objects.link(hub)
    hub.location = (x, y, radius)
    w, r = width / 2, radius
    tyre = [(-w * 0.82, r * 0.62), (-w, r * 0.72), (-w, r * 0.92), (-w * 0.82, r), (w * 0.82, r),
            (w, r * 0.92), (w, r * 0.72), (w * 0.82, r * 0.62)]
    lathe(name + '_tyre', tyre, RUBBER, hub)
    out = 1 if x > 0 else -1
    rim = [(out * w * 0.80, r * 0.63), (out * w * 0.88, r * 0.60), (out * w * 0.55, r * 0.56),
           (out * w * 0.45, r * 0.20), (out * w * 0.95, r * 0.10), (out * w * 0.95, 0.001)]
    lathe(name + '_rim', rim, CARBON, hub)
    # coloured ring on the tyre wall and spokes, so the spin is visible
    ring = [(out * w * 1.012, r * 0.80), (out * w * 1.012, r * 0.86)]
    lathe(name + '_ring', ring, ACCENT, hub)
    drum = [(-out * w * 0.95, 0.001), (-out * w * 0.95, r * 0.50), (-out * w * 0.2, r * 0.54), (out * w * 0.3, r * 0.54)]
    lathe(name + '_drum', drum, CARBON, hub)
    nut = [(out * w * 0.90, r * 0.11), (out * w * 1.0, r * 0.10), (out * w * 1.0, 0.001)]
    lathe(name + '_nut', nut, ACCENT, hub, 12)
    for i in range(7):
        t = 2 * math.pi * i / 7
        s = rod(name + '_spoke%d' % i, (out * w * 0.90, 0, 0),
                (out * w * 0.90, math.cos(t) * r * 0.58, math.sin(t) * r * 0.58), 0.022, METAL, 6)
        s.parent = hub


# main body: nose tip to gearbox
loft('nose', [(-2.75, 0.07, 0.26, 0.36), (-2.35, 0.13, 0.26, 0.45), (-1.70, 0.21, 0.24, 0.58),
              (-1.00, 0.33, 0.14, 0.70), (-0.45, 0.40, 0.11, 0.73)], PAINT)
loft('tub', [(-0.45, 0.40, 0.11, 0.73), (0.15, 0.42, 0.11, 0.66), (0.55, 0.40, 0.11, 0.92),
             (1.10, 0.28, 0.14, 0.86), (1.70, 0.17, 0.20, 0.60), (2.20, 0.12, 0.26, 0.48)], PAINT)
loft('nose_stripe', [(-2.72, 0.035, 0.34, 0.375), (-1.70, 0.07, 0.56, 0.595), (-0.55, 0.10, 0.715, 0.745)],
     ACCENT, sides=12)
for side in (-1, 1):
    loft('sidepod%d' % side, [(-0.42, 0.20, 0.20, 0.52), (-0.20, 0.27, 0.14, 0.60), (0.55, 0.26, 0.14, 0.52),
                              (1.35, 0.15, 0.16, 0.36)], PAINT, x_offset=side * 0.55, power=3.4)
    loft('pod_flash%d' % side, [(-0.18, 0.20, 0.585, 0.62), (0.55, 0.19, 0.505, 0.545),
                                (1.30, 0.09, 0.35, 0.375)], ACCENT, sides=12, x_offset=side * 0.57)
    box('inlet%d' % side, (0.34, 0.04, 0.24), (side * 0.55, -0.44, 0.37), CARBON)
    box('mirror%d' % side, (0.19, 0.07, 0.09), (side * 0.62, -0.52, 0.80), PAINT)
    rod('mirror_stalk%d' % side, (side * 0.36, -0.45, 0.66), (side * 0.56, -0.52, 0.78), 0.015, CARBON)

box('floor', (1.55, 3.10, 0.05), (0, 0.35, 0.10), CARBON, 0.015)
def ramp(name, x0, x1, y0, z0, y1, z1, t, mat):
    """a thin sloped plate, used for the diffuser roof and its curved floor"""
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z1), (x0, y1, z1), (x0, y0, z0 + t), (x1, y0, z0 + t), (x1, y1, z1 + t), (x0, y1, z1 + t)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return bevel(mesh_object(name, v, f, mat, smooth=False), 0.006)


ramp('diffuser_a', -0.52, 0.52, 1.80, 0.10, 2.12, 0.18, 0.02, CARBON)
ramp('diffuser_b', -0.52, 0.52, 2.12, 0.18, 2.36, 0.31, 0.02, CARBON)
for side in (-1, 1):
    box('diffuser_wall%d' % side, (0.02, 0.62, 0.24), (side * 0.53, 2.08, 0.19), CARBON, 0.008)
for i in range(-3, 4):  # strakes follow the ramp, so they stay under it
    x = i * 0.145
    v = [(x - .006, 1.86, .07), (x - .006, 2.34, .10), (x - .006, 2.34, .30), (x - .006, 2.12, .185), (x - .006, 1.86, .12)]
    v += [(q[0] + .012, q[1], q[2]) for q in v]
    mesh_object('strake%d' % i, v, [(4, 3, 2, 1, 0), (5, 6, 7, 8, 9)] + [(k, (k + 1) % 5, (k + 1) % 5 + 5, k + 5) for k in range(5)], CARBON, smooth=False)

# airbox, engine fin, halo, driver
loft('airbox', [(0.35, 0.13, 0.80, 1.08), (0.75, 0.15, 0.70, 1.10), (1.25, 0.05, 0.60, 0.90)], PAINT, sides=18)
box('airbox_mouth', (0.17, 0.03, 0.15), (0, 0.33, 0.95), CARBON, 0.03)
box('fin', (0.025, 0.95, 0.30), (0, 1.42, 0.82), ACCENT, 0.008)
box('camera', (0.34, 0.06, 0.04), (0, 0.62, 1.14), ACCENT, 0.01)

halo = bpy.data.curves.new('halo', 'CURVE')
halo.dimensions = '3D'
halo.bevel_depth = 0.038
halo.bevel_resolution = 3
sp = halo.splines.new('BEZIER')
pts = [(-0.34, 0.36, 0.80), (-0.30, -0.22, 0.93), (0, -0.40, 0.95), (0.30, -0.22, 0.93), (0.34, 0.36, 0.80)]
sp.bezier_points.add(len(pts) - 1)
for p, co in zip(sp.bezier_points, pts):
    p.co = co
    p.handle_left_type = p.handle_right_type = 'AUTO'
halo_ob = bpy.data.objects.new('halo', halo)
scene.collection.objects.link(halo_ob)
halo.materials.append(CARBON)
rod('halo_post', (0, -0.40, 0.95), (0, -0.55, 0.68), 0.032, CARBON)

bpy.ops.mesh.primitive_uv_sphere_add(radius=0.17, location=(0, 0.05, 0.78), segments=24, ring_count=16)
helmet = bpy.context.object
helmet.name = 'helmet'
helmet.data.materials.append(WHITE)
bpy.ops.object.shade_smooth()
box('visor', (0.24, 0.05, 0.07), (0, -0.115, 0.80), CARBON, 0.02)

# front wing: stacked, swept elements and end plates
for k, (yy, zz, w, ch) in enumerate([(-2.82, 0.13, 1.98, 0.30), (-2.62, 0.19, 1.90, 0.20), (-2.47, 0.26, 1.78, 0.16)]):
    for side in (-1, 1):
        box('fwing%d_%d' % (k, side), (w / 2 - 0.08, ch, 0.025), (side * (w / 4 + 0.04), yy + 0.05, zz),
            CARBON if k == 0 else (ACCENT if k == 2 else PAINT), 0.008,
            rot=(math.radians(8 + k * 8), 0, side * math.radians(7)))
for side in (-1, 1):
    box('fendplate%d' % side, (0.035, 0.55, 0.24), (side * 0.99, -2.62, 0.22), PAINT, 0.012)
    rod('pylon%d' % side, (side * 0.07, -2.55, 0.32), (side * 0.10, -2.72, 0.15), 0.022, CARBON)

# rear wing: two real wing sections, a beam wing, swan-neck supports and the flap actuator
foil('rwing_main', 0.53, 0.36, (0, 2.16, 0.95), PAINT, math.radians(9), dip=0.05, camber=0.09)
foil('rwing_flap', 0.53, 0.20, (0, 2.47, 1.035), ACCENT, math.radians(34), dip=0.02, camber=0.06)
foil('beam_wing', 0.50, 0.17, (0, 2.24, 0.50), CARBON, math.radians(16), camber=0.10)
foil('beam_wing2', 0.50, 0.11, (0, 2.38, 0.575), CARBON, math.radians(30), camber=0.08)
for side in (-1, 1):
    pl = [(2.10, .92), (2.18, 1.16), (2.72, 1.20), (2.74, .86), (2.62, .60), (2.58, .30), (2.42, .28), (2.34, .52), (2.18, .70)]
    x0 = side * 0.545
    v = [(x0 - .012, y, z) for y, z in pl] + [(x0 + .012, y, z) for y, z in pl]
    n = len(pl)
    bevel(mesh_object('rendplate%d' % side, v, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] +
          [(k, k + n, (k + 1) % n + n, (k + 1) % n) for k in range(n)], CARBON, smooth=False), 0.006)
    box('endplate_strip%d' % side, (0.006, 0.40, 0.035), (side * 0.561, 2.46, 1.135), ACCENT, 0)
    for a_, b_ in (((side * .10, 2.02, .46), (side * .10, 2.20, .80)), ((side * .10, 2.20, .80), (side * .10, 2.24, 1.03)),
                   ((side * .10, 2.24, 1.03), (side * .10, 2.33, .99))):
        rod('rpylon', a_, b_, 0.020, CARBON)
loft('actuator', [(2.26, .012, 1.03, 1.05), (2.34, .035, 1.03, 1.095), (2.50, .028, 1.075, 1.13), (2.58, .008, 1.12, 1.14)], CARBON, sides=12)
loft('crash', [(1.95, .13, .24, .50), (2.30, .085, .30, .47), (2.52, .055, .33, .45)], CARBON, sides=16)
box('rainlight_box', (0.105, 0.05, 0.155), (0, 2.53, 0.385), CARBON, 0.008)
for r_ in range(5):  # LED rows
    for c_ in range(3):
        box('led%d_%d' % (r_, c_), (0.022, 0.012, 0.020), ((c_ - 1) * 0.029, 2.558, 0.330 + r_ * 0.0275), LIGHT, 0)
lathe('exhaust', [(0, .062), (.30, .070), (.30, .058), (0, .050)], METAL, None, 28)
ex = bpy.data.objects['exhaust']; ex.rotation_euler = (0, 0, math.radians(90)); ex.location = (0, 2.10, .60)
for side in (-1, 1):
    rod('wastegate%d' % side, (side * 0.085, 2.0, 0.545), (side * 0.085, 2.34, 0.555), 0.024, METAL, 14)

# wheels and suspension
FRONT_Y, REAR_Y = -1.72, 1.62
for side, s in ((-1, 'L'), (1, 'R')):
    wheel('wheel_F' + s, side * 0.84, FRONT_Y, 0.34, 0.34)
    wheel('wheel_R' + s, side * 0.82, REAR_Y, 0.36, 0.42)
    for yy, hw, z in ((FRONT_Y, 0.20, 0.34), (REAR_Y, 0.20, 0.36)):
        for dz, dy in ((0.14, -0.28), (0.14, 0.22), (-0.10, -0.24), (-0.10, 0.20)):
            rod('arm', (side * hw, yy + dy, z + dz * 0.9), (side * 0.68, yy, z + dz * 0.6), 0.018, CARBON, 6)

# merge everything that does not spin, so the game draws few meshes
def bake(objects, name, parent=None):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.object.convert(target='MESH')
    if len(objects) > 1:
        bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.name = name
    return ob


bpy.ops.object.select_all(action='DESELECT')
hubs = [o for o in scene.collection.objects if o.type == 'EMPTY']
for hub in hubs:
    bake([c for c in hub.children], hub.name + '_mesh')
body = [o for o in scene.collection.objects if o.type in {'MESH', 'CURVE'} and o.parent is None]
bake(body, 'body')

if not os.environ.get('NO_EXPORT'):
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_yup=True, export_apply=True)
    print('wrote', OUT, os.path.getsize(OUT), 'bytes')
