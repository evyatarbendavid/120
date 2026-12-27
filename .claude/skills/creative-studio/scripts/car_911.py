"""Loads the 911 GLB into the open Blender scene: ground at z=0, nose to -Y, straight front wheels, four hubs that spin.
Model: "(FREE) Porsche 911 Carrera 4S" by karolmiklas (Sketchfab), CC BY-SA 4.0; clear-coat shell, ground, signature and plates removed.
"""
import math

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from scipy.spatial import cKDTree

WHEELS = {'F': 'Cylinder.001', 'R': 'Cylinder.000'}       # .._0 rim, .._1 inner rim, .._2 tyre, .._3 caliper
TYRE_R = .3285


def smooth(a, b, v):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def to_carrera(parts):
    """The source is the wide four-wheel-drive 4S. The regular Carrera: rear body 44 mm narrower (1808 / 1852 mm),
    no red strip between the rear lamps, no 4S on the badge."""
    tex = next(n.image for n in bpy.data.materials['tex_shiny'].node_tree.nodes if n.type == 'TEX_IMAGE' and n.image.channels == 4 and n.image.name.startswith('Image_6'))
    px = np.empty(1024 * 1024 * 4, np.float32); tex.pixels.foreach_get(px); px = px.reshape(1024, 1024, 4)
    px[1024 - 530:1024 - 470, 632:740, 3] = 0             # rub out "4S" in the badge
    tex.pixels.foreach_set(px.ravel()); tex.update(); tex.pack()
    for o in list(parts):
        name = o.name[2:]
        if name == 'Plane.001_0':                         # the strip between the lamps becomes body colour
            o.data.materials.append(bpy.data.materials['paint']); uv = o.data.uv_layers[0].data
            for f in o.data.polygons:
                v = sum(uv[l].uv[1] for l in f.loop_indices) / len(f.loop_indices)
                if .28 < v < .35:
                    f.material_index = 1
        co = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
        k = smooth(-.10, .95, co[:, 1]) * (1 - smooth(.72, 1.0, co[:, 2]))
        co[:, 0] *= 1 - (1 - 1808 / 1852) * k
        o.data.vertices.foreach_set('co', co.ravel()); o.data.update()


def load(path, extra_remove=(), carrera=True):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    parts = []
    for o in new:
        if o.type != 'MESH':
            continue
        if o.data.materials[0].name.split('.0')[0] in ('coat', 'license') or o.data.materials[0].name == 'Material' or o.name.startswith('Plane.002_0') or o.name in extra_remove:
            continue
        me = o.data.copy(); me.transform(Matrix.Translation((.0145, 0, .6305)) @ o.matrix_world)
        n = bpy.data.objects.new('c_' + o.name, me); bpy.context.scene.collection.objects.link(n); parts.append(n)
    for o in new:
        bpy.data.objects.remove(o)
    if carrera:
        to_carrera(parts)
    by = {o.name[2:]: o for o in parts}
    hubs = {}
    for end, base in WHEELS.items():
        for side, sgn in (('L', -1), ('R', 1)):
            halves = {}
            for i in range(4):
                src = by[f'{base}_{i}']
                me = src.data.copy(); bm = bmesh.new(); bm.from_mesh(me)
                bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().x * sgn < 0], context='FACES'); bm.to_mesh(me); bm.free()
                halves[i] = me
            co = np.array([v.co for v in halves[2].vertices]); c = (co.min(0) + co.max(0)) / 2
            axis = np.linalg.eigh(np.cov((co - co.mean(0)).T))[1][:, 0]            # a tyre is thinnest along its axle
            axis = axis * np.sign(axis[0]); steer = math.atan2(axis[1], axis[0])
            fix = Matrix.Rotation(-steer, 4, 'Z') @ Matrix.Translation(-Vector(c))
            hub = bpy.data.objects.new(f'wheel_{end}{side}', None); hub.location = c; bpy.context.scene.collection.objects.link(hub)
            still = bpy.data.objects.new(f'brake_{end}{side}', None); still.location = c; bpy.context.scene.collection.objects.link(still)
            for i, me in halves.items():
                me.transform(fix); o = bpy.data.objects.new(f'{["rim", "rim_in", "tyre", "caliper"][i]}_{end}{side}', me)
                bpy.context.scene.collection.objects.link(o); o.parent = hub if i != 3 else still
            hubs[end + side] = hub
            print('HUB', end + side, [round(float(v), 3) for v in c], 'steer', round(math.degrees(steer), 1))
        for i in range(4):
            bpy.data.objects.remove(by.pop(f'{base}_{i}'))
    return list(by.values()), hubs, [o for o in bpy.data.objects if o.name.startswith('brake_')]


def load_gt3(path):
    """2018 911 GT3 RS by "890244234" (Sketchfab), CC BY 4.0. The file is in inches; loose edge lines are dropped."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new, parts = [o for o in bpy.data.objects if o not in before], []
    for o in new:
        if o.type == 'MESH' and len(o.data.polygons):
            me = o.data.copy(); me.transform(o.matrix_world); parts.append(bpy.data.objects.new('g_' + o.name, me))
    for o in new:
        bpy.data.objects.remove(o)
    co = np.concatenate([np.array([v.co for v in o.data.vertices]) for o in parts]); lo, hi = co.min(0), co.max(0)
    fix = Matrix.Scale(.0254, 4) @ Matrix.Translation((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]))
    for o in parts:
        o.data.transform(fix); bpy.context.scene.collection.objects.link(o)
    # every panel exists twice, the twin facing inwards with another material: keep the one that looks out of the car
    C = np.concatenate([np.array([f.center for f in o.data.polygons]) for o in parts])
    N = np.concatenate([np.array([f.normal for f in o.data.polygons]) for o in parts])
    start = np.cumsum([0] + [len(o.data.polygons) for o in parts])
    verts, polys = [], []
    for o in parts:
        k = len(verts); verts += [v.co[:] for v in o.data.vertices]; polys += [[i + k for i in f.vertices] for f in o.data.polygons]
    bvh = BVHTree.FromPolygons(verts, polys)
    pairs = cKDTree(C).query_pairs(3e-4, output_type='ndarray')
    pairs = pairs[(N[pairs[:, 0]] * N[pairs[:, 1]]).sum(1) < -.9]
    drop = np.zeros(len(C), bool)

    def free(c, n):                                                       # how far one sees from this side of the panel
        hit = bvh.ray_cast(Vector(c) + Vector(n) * .003, Vector(n), 8)
        return hit[3] if hit[3] is not None else 9.
    for i, j in pairs:
        if not (drop[i] or drop[j]):
            drop[j if free(C[i], N[i]) >= free(C[j], N[j]) else i] = True
    for o, k0, k1 in zip(parts, start[:-1], start[1:]):
        gone = np.flatnonzero(drop[k0:k1])
        bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[bm.faces[i] for i in gone], context='FACES'); bm.to_mesh(o.data); bm.free()
    print('TWINS removed', int(drop.sum()), 'of', len(C))
    print('GT3 SIZE', [round(float(v) * .0254, 3) for v in hi - lo])
    return parts


def load_gt3_991(path, wheel_y=(-1.232, 1.225), ground=-.108):
    """2013 911 GT3 (991.1) by ProDevelo (Sketchfab), CC BY 4.0. The file holds the wheels at the origin: put them on the car.
    Returns (parts, hubs): hubs[k] turns with the wheel, front hubs also steer."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    mesh = {}
    for o in new:
        if o.type == 'MESH':
            me = o.data.copy(); me.transform(o.matrix_world); mesh[o.name.split('.')[0]] = me
    for o in new:
        bpy.data.objects.remove(o)
    lift, col = Matrix.Translation((0, 0, -ground)), bpy.context.scene.collection
    parts, hubs = [], {}
    loose = {f'Object_{i}' for i in (7, 8, 13, 14, 15, 16, 24, 25)}
    mesh.pop('Object_2')                                                  # blank number plate
    for n, me in mesh.items():
        if n not in loose:
            me.transform(lift); o = bpy.data.objects.new('t_' + n, me); col.objects.link(o); parts.append(o)

    def put(name, src, parent, scale=(1, 1, 1), at=(0, 0, 0), flip=False):
        me = mesh[src].copy(); me.transform(Matrix.Translation(at) @ Matrix.Diagonal((*scale, 1)))
        if flip:
            me.transform(Matrix.Rotation(math.pi, 4, 'Z'))
        o = bpy.data.objects.new(name, me); o.parent = parent; col.objects.link(o); parts.append(o)
    R = .338
    for k, sx, y, w, tw in (('FL', -1, wheel_y[0], .80, .76), ('FR', 1, wheel_y[0], .80, .76), ('RL', -1, wheel_y[1], .775, .92), ('RR', 1, wheel_y[1], .775, .92)):
        hub = bpy.data.objects.new('wheel_' + k, None); hub.location = (sx * w, y, R); col.objects.link(hub); hubs[k] = hub
        still = bpy.data.objects.new('brake_' + k, None); still.location = hub.location; col.objects.link(still)
        front = k[0] == 'F'
        put('tyre_' + k, 'Object_7', hub, (tw, 1, 1), flip=sx < 0)
        put('rim_' + k, 'Object_14' if front else 'Object_13', hub, flip=(sx < 0) != front)
        put('disc_' + k, 'Object_24', hub, flip=sx < 0)
        put('caliper_' + k, 'Object_25', still, flip=sx < 0)               # the file has two on every disc; the car has one, behind the axle
        o = parts[-1]; bm = bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().y < 0], context='FACES'); bm.to_mesh(o.data); bm.free()
    badge = bpy.data.objects['t_Object_29']                              # plain squares where the letters go: write real letters instead
    bm = bmesh.new(); bm.from_mesh(badge.data)
    sq = [f for f in bm.faces if f.calc_center_median().y > 1.5]
    row = [f.calc_center_median() for f in sq if abs(f.calc_center_median().x) < .5]
    print('BADGE', len(sq), [tuple(round(c, 2) for c in v) for v in row][:12])
    bmesh.ops.delete(bm, geom=sq, context='FACES'); bm.to_mesh(badge.data); bm.free()
    skin = [o for o in parts if o.data.materials and o.data.materials[0].name in ('Material_0036', 'Material_0042')]
    dep = bpy.context.evaluated_depsgraph_get(); bpy.context.view_layer.update()
    for text, z, step, size in (('PORSCHE', .730, .062, .046), ('GT3', .678, .040, .046)):
        for i, ch in enumerate(text):
            x = -(i - (len(text) - 1) / 2) * step                         # read from behind the car
            hits = [o.ray_cast(Vector((x, 3.2, z)), Vector((0, -1, 0))) for o in skin]
            hits = [h for h in hits if h[0]]
            if not hits:
                continue
            loc, nor = max(((h[1], h[2]) for h in hits), key=lambda h: h[0].y)
            cu = bpy.data.curves.new('L', 'FONT'); cu.body, cu.size, cu.align_x, cu.align_y, cu.extrude = ch, size, 'CENTER', 'CENTER', .0016
            t = bpy.data.objects.new('L', cu); col.objects.link(t)
            me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(t)
            nor = nor if nor.y > 0 else -nor
            up = (Vector((0, 0, 1)) - nor * nor.z).normalized(); right = up.cross(nor)
            me.transform(Matrix((right * 1.25, up, nor)).transposed().to_4x4()); me.transform(Matrix.Translation(loc + nor * .001))
            me.materials.clear(); me.materials.append(bpy.data.materials['Material_0092'])
            o = bpy.data.objects.new(f'letter_{text}_{i}', me); col.objects.link(o); parts.append(o)
    print('GT3 991 parts', len(parts))
    return parts, hubs


def look_gt3_991(parts, paint=(.80, .80, .79), rim=(.30, .30, .31), caliper=(.60, .006, .006), night=False, web=False):
    """materials for load_gt3_991; the file's own are plain grey. Front of the car is -y."""
    M = lambda n: bpy.data.materials['Material_' + n]

    def new(name, like):
        m = M(like).copy(); m.name = name; return m
    lens, red = new('lens', '0122'), new('led_red', '0047')
    for o in parts:
        for i, sl in enumerate(list(o.material_slots)):
            n = sl.material.name if sl.material else ''
            if n in ('Material_0122', 'Material_0047'):
                extra = lens if n == 'Material_0122' else red
                o.data.materials.append(extra); j = len(o.data.materials) - 1
                for f in o.data.polygons:
                    if f.material_index == i and (f.center.z < .92 and abs(f.center.y) > 1.3 if extra is lens else f.center.y > 0):
                        f.material_index = j

    def mat(m, color, rough, metal=0., coat=0., emit=0., alpha=1., name=None):
        b = m.node_tree.nodes['Principled BSDF']
        for k, v in (('Base Color', (*color, 1)), ('Roughness', rough), ('Metallic', metal), ('Coat Weight', coat), ('Coat Roughness', .02), ('Alpha', alpha),
                     ('Emission Color', (*color, 1)), ('Emission Strength', min(emit, 1) if web else emit)):
            for l in list(b.inputs[k].links):
                m.node_tree.links.remove(l)
            b.inputs[k].default_value = v
        if name:
            m.name = name
    n = 2.2 if night else 1
    mat(M('0036'), paint, .30, .1, 1, name='paint'); mat(M('0042'), paint, .30, .1, 1, name='paint_bumper')
    mat(M('0037'), (.014, .014, .015), .75, name='rubber'); mat(M('0038'), (.012, .012, .013), .42, name='plastic')
    mat(M('0039'), rim, .28, .8, .5, name='rim'); mat(M('0040'), (.014, .014, .015), .7, name='cabin')
    mat(M('0041'), (.008, .008, .009), .12, 0, 1, name='trim'); mat(M('0043'), (.38, .38, .39), .32, 1, name='disc')
    mat(M('0044'), caliper, .32, 0, 1, name='caliper'); mat(M('0046'), (.55, .56, .58), .16, .9, name='lamp_chrome')
    mat(M('0047'), (1, .97, .92), .3, 0, 0, 7 * n, name='led_white'); mat(red, (1, .004, .002), .3, 0, 0, 3 * n)
    mat(M('0091'), (.007, .007, .007), .7, name='underbody'); mat(M('0092'), (.05, .05, .052), .2, .9, name='badge')
    mat(M('0121'), (.30, .002, .002), .12, 0, 1, .55 * n, name='tail'); mat(M('0122'), (.012, .014, .016), .02, 0, 1, 0, .62, name='window')
    mat(lens, (.9, .93, .95), 0, 0, 0, 0, .13); mat(M('0123'), (.010, .010, .011), .5, .4, name='mesh')


def split_ends(parts):
    """for the exploded view on the web page: cut the merged bumper and lamp meshes into front, middle and rear pieces"""
    out = []
    for o in parts:
        name = o.data.materials[0].name if o.data.materials else ''
        if o.parent or name in ('cabin', 'underbody', 'paint', 'window', 'trim', 'plastic'):
            out.append(o); continue
        for tag, test in (('front', lambda y: y < -1.35), ('mid', lambda y: -1.35 <= y <= 1.3), ('rear', lambda y: y > 1.3)):
            bm = bmesh.new(); bm.from_mesh(o.data)
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if not test(f.calc_center_median().y)], context='FACES')
            if len(bm.faces):
                me = o.data.copy(); bm.to_mesh(me); n = bpy.data.objects.new(f'{o.name}_{tag}', me)
                bpy.context.scene.collection.objects.link(n); out.append(n)
            bm.free()
        bpy.data.objects.remove(o)
    return out
