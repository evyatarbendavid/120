"""Loads the 911 GLB into the open Blender scene: ground at z=0, nose to -Y, straight front wheels, four hubs that spin.
Model: "(FREE) Porsche 911 Carrera 4S" by karolmiklas (Sketchfab), CC BY-SA 4.0; clear-coat shell, ground, signature and plates removed.
"""
import math
import os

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


def letter_mesh(text, size, font=None, depth=.001, bold=0.):
    cu = bpy.data.curves.new('L', 'FONT'); cu.body, cu.size, cu.align_x, cu.align_y, cu.extrude = text, size, 'CENTER', 'CENTER', depth; cu.bevel_depth, cu.bevel_resolution, cu.resolution_u = bold, 1, 6
    if font:
        cu.font = font
    t = bpy.data.objects.new('L', cu); bpy.context.scene.collection.objects.link(t)
    me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(t)
    return me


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
    fnt = bpy.data.fonts.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts', 'Michroma-Regular.ttf'))
    # sizes measured on photos of the real car: PORSCHE is .60 m wide, 3 cm high; GT3 sits 5.8 cm lower and leans
    for text, z, step, size, lean, wide in (('PORSCHE', .730, .0885, .040, 0, 1.85), ('GT3', .671, .0400, .047, .40, 1.45)):
        for i, ch in enumerate(text):
            x = -(i - (len(text) - 1) / 2) * step                         # read from behind the car
            hits = [o.ray_cast(Vector((x, 3.2, z)), Vector((0, -1, 0))) for o in skin]
            hits = [h for h in hits if h[0]]
            if not hits:
                continue
            loc, nor = max(((h[1], h[2]) for h in hits), key=lambda h: h[0].y)
            me = letter_mesh(ch, size, fnt, .0006, .0013)
            nor = nor if nor.y > 0 else -nor
            up = (Vector((0, 0, 1)) - nor * nor.z).normalized(); right = up.cross(nor)
            me.transform(Matrix((right * wide, up + right * lean, nor)).transposed().to_4x4()); me.transform(Matrix.Translation(loc + nor * .001))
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


def real_gt3_991(parts, lights=False, plate='911 GT3', paint=(.80, .80, .785), rim=(.17, .17, .175)):
    """Photo-level materials and small parts for load_gt3_991 + look_gt3_991 (stills and film, not for the web file).
    Every choice was checked against photos of the real car: see-through glass with the cabin behind it, unlit lamps in
    daylight, dark red tail glass, wire mesh in the intakes, tyre grooves and side text, drilled discs, crest, number plate."""
    D, col = bpy.data, bpy.context.scene.collection
    fnt = next((f for f in D.fonts if 'ichroma' in f.name), None)

    class N:                                                              # tiny helper: maths on shader sockets
        def __init__(self, m):
            self.t = m.node_tree; self.b = self.t.nodes['Principled BSDF']; self.out = next(n for n in self.t.nodes if n.type == 'OUTPUT_MATERIAL')
        def __call__(self, op, a, b=0., c=0.):
            n = self.t.nodes.new('ShaderNodeMath'); n.operation = op
            for i, v in enumerate((a, b, c)):
                if isinstance(v, (int, float)):
                    n.inputs[i].default_value = v
                else:
                    self.t.links.new(v, n.inputs[i])
            return n.outputs[0]
        def xyz(self):
            c = self.t.nodes.new('ShaderNodeTexCoord'); s = self.t.nodes.new('ShaderNodeSeparateXYZ'); self.t.links.new(c.outputs['Object'], s.inputs[0]); return s.outputs
        def noise(self, scale, detail=2.):
            c = self.t.nodes.new('ShaderNodeTexCoord'); n = self.t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail
            self.t.links.new(c.outputs['Object'], n.inputs['Vector']); return n.outputs[0]
        def mix(self, f, a, b, to):
            n = self.t.nodes.new('ShaderNodeMix'); n.data_type = 'RGBA'; self.t.links.new(f, n.inputs['Factor'])
            for s_, v in ((n.inputs[6], a), (n.inputs[7], b)):
                if isinstance(v, tuple):
                    s_.default_value = (*v, 1)
                else:
                    self.t.links.new(v, s_)
            if to:
                self.t.links.new(n.outputs[2], self.b.inputs[to])
            return n.outputs[2]
        def bump(self, h, dist, to='Normal', strength=1.):
            n = self.t.nodes.new('ShaderNodeBump'); n.inputs['Distance'].default_value = dist; n.inputs['Strength'].default_value = strength
            self.t.links.new(h, n.inputs['Height']); self.t.links.new(n.outputs[0], self.b.inputs[to])
        def set(self, **k):
            for a, v in k.items():
                self.b.inputs[a.replace('_', ' ')].default_value = (*v, 1) if isinstance(v, tuple) else v

    for n in ('paint', 'paint_bumper'):
        q = N(D.materials[n]); q.set(Base_Color=paint, Metallic=0., Roughness=.38, Coat_Weight=1., Coat_Roughness=.012, Coat_IOR=1.52)
    for n, tint in (('window', (.80, .86, .84)), ('lens', (.97, .98, .98))):
        q = N(D.materials[n]); t = q.t; D.materials[n].use_transparent_shadow = True; D.materials[n].surface_render_method = 'BLENDED'
        tr, gl, mx = (t.nodes.new('ShaderNode' + k) for k in ('BsdfTransparent', 'BsdfAnisotropic', 'MixShader'))
        tr.inputs[0].default_value = (*tint, 1); gl.inputs['Roughness'].default_value = 0
        geo = t.nodes.new('ShaderNodeNewGeometry')
        dot = t.nodes.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'; t.links.new(geo.outputs['Normal'], dot.inputs[0]); t.links.new(geo.outputs['Incoming'], dot.inputs[1])
        # Schlick's reflection from |cos|: the panes are two thin sheets, and Blender's Fresnel node turns the inner one into a mirror
        t.links.new(q('ADD', .045, q('MULTIPLY', .955, q('POWER', q('SUBTRACT', 1., q('ABSOLUTE', dot.outputs['Value'])), 5.))), mx.inputs[0])
        t.links.new(tr.outputs[0], mx.inputs[1]); t.links.new(gl.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], q.out.inputs['Surface'])
    N(D.materials['lamp_chrome']).set(Base_Color=(.80, .81, .83), Metallic=1., Roughness=.10)
    N(D.materials['led_white']).set(Base_Color=(.80, .82, .84), Roughness=.22, Coat_Weight=1., Emission_Strength=0.)
    lamp = D.objects['t_Object_28']; ring = [f for f in lamp.data.polygons if f.center.y < 0 and f.center.z > .6]
    lamp.data.materials.append(D.materials['lamp_chrome'])                # this car has a chrome rim there; its day light is the strip in the bumper
    for f in ring:
        f.material_index = len(lamp.data.materials) - 1
    strip = D.objects['t_Object_26']; drl = D.materials['lamp_chrome'].copy(); drl.name = 'drl'; strip.data.materials.append(drl)
    N(drl).set(Base_Color=(.85, .87, .9), Metallic=.6, Roughness=.25, Emission_Color=(1., .97, .92))
    if lights:                                                             # a row of separate LEDs, not one glowing bar
        q = N(drl); x, y, z = q.xyz(); q.t.links.new(q('ADD', .9, q('MULTIPLY', 26., q('GREATER_THAN', q('PINGPONG', q('DIVIDE', x, .024), .5), .30))), q.b.inputs['Emission Strength'])
    for f in strip.data.polygons:
        if f.center.y < -1.6 and f.center.z < .60:
            f.material_index = len(strip.data.materials) - 1
    glass = D.objects['t_Object_32']
    for sx in (-1, 1):                                                     # the projector: a glass ball in a chrome cup, lit when the lights are on
        vs = [lamp.data.vertices[i].co for f in ring if f.center.x * sx > 0 for i in f.vertices]; c = sum(vs, Vector()) / len(vs)
        ok, loc, nor, _ = glass.ray_cast(Vector((c.x, -3, c.z)), Vector((0, 1, 0)))
        nor = nor if nor.y < 0 else -nor; base = (loc if ok else c) - nor * .040
        for rad, name, col_, me_, ro, em in ((.030, 'projector', (.55, .60, .66), 0., .03, 60. if lights else 0.), (.041, 'projector_cup', (.75, .76, .78), 1., .12, 0.)):
            bm = bmesh.new()
            if name == 'projector':
                bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=20, radius=rad)
            else:
                bmesh.ops.create_cone(bm, segments=40, radius1=rad * .8, radius2=rad, depth=.030, cap_ends=False)
            me = D.meshes.new(name); bm.to_mesh(me); bm.free()
            for f in me.polygons:
                f.use_smooth = True
            mt = D.materials.get(name) or D.materials['lamp_chrome'].copy(); mt.name = name
            N(mt).set(Base_Color=col_, Metallic=me_, Roughness=ro, Coat_Weight=1., Emission_Color=(1., .95, .86), Emission_Strength=em); me.materials.append(mt)
            o = D.objects.new(name + str(sx), me); o.matrix_world = Matrix.Translation(base) @ nor.to_track_quat('Z', 'Y').to_matrix().to_4x4(); col.objects.link(o); parts.append(o)
    N(D.materials['led_red']).set(Base_Color=(.62, .012, .012), Roughness=.25, Coat_Weight=1., Emission_Color=(1., .02, .01), Emission_Strength=9. if lights else 0.)
    q = N(D.materials['tail']); q.set(Base_Color=(.26, .003, .005), Roughness=.16, Coat_Weight=1., Emission_Color=(1., .01, .006), Emission_Strength=1.2 if lights else 0.)
    x, y, z = q.xyz(); q.bump(q('PINGPONG', x, .004), .0012)
    q = N(D.materials['mesh']); x, y, z = q.xyz()                          # diamond wire mesh in every opening
    v = q('ADD', q('MULTIPLY', z, 1.5), y); cell = .013
    a, b = (q('PINGPONG', q('DIVIDE', q(op, x, v), cell), .5) for op in ('ADD', 'SUBTRACT'))
    d = q('MINIMUM', a, b); wire = q('LESS_THAN', d, .13)
    q.mix(wire, (.0012, .0012, .0013), (.055, .055, .057), 'Base Color'); q.set(Metallic=0., Roughness=.42); q.bump(q('SUBTRACT', .5, d), .003)
    q = N(D.materials['rubber']); x, y, z = q.xyz(); r = q('SQRT', q('ADD', q('MULTIPLY', y, y), q('MULTIPLY', z, z)))
    ax = q('ABSOLUTE', x); th = q('ARCTAN2', z, y); tread = q('GREATER_THAN', r, .327)
    g = q('MAXIMUM', q('LESS_THAN', q('ABSOLUTE', q('SUBTRACT', ax, .030)), .005), q('LESS_THAN', q('ABSOLUTE', q('SUBTRACT', ax, .068)), .004))
    sip = q('MULTIPLY', q('GREATER_THAN', ax, .075), q('LESS_THAN', q('PINGPONG', q('ADD', q('MULTIPLY', th, 9.), q('MULTIPLY', x, 14.)), .5), .035))
    groove = q('MULTIPLY', tread, q('MAXIMUM', g, sip))
    rings = q('MULTIPLY', q('SUBTRACT', 1., tread), q('MAXIMUM', q('LESS_THAN', q('ABSOLUTE', q('SUBTRACT', r, .287)), .0018), q('LESS_THAN', q('ABSOLUTE', q('SUBTRACT', r, .318)), .0014)))
    dust = q('MULTIPLY', q.noise(14., 5.), q('ADD', .25, q('MULTIPLY', tread, .75)))
    c1 = q.mix(dust, (.012, .012, .0125), (.060, .057, .052), None); q.mix(groove, c1, (.002, .002, .002), 'Base Color'); q.set(Roughness=.62, Specular_IOR_Level=.35)
    q.bump(q('ADD', q('SUBTRACT', rings, q('MULTIPLY', groove, 4.)), q('MULTIPLY', q.noise(420., 2.), .12)), .0014)
    q = N(D.materials['disc']); x, y, z = q.xyz(); r = q('SQRT', q('ADD', q('MULTIPLY', y, y), q('MULTIPLY', z, z)))
    th = q('MULTIPLY', q('ARCTAN2', z, y), 36 / math.tau * 1.); row = q('DIVIDE', q('SUBTRACT', r, .118), .017)
    u = q('MULTIPLY', q('SUBTRACT', q('FRACT', q('ADD', th, q('MULTIPLY', q('FLOOR', row), .31))), .5), .030); w = q('MULTIPLY', q('SUBTRACT', q('FRACT', row), .5), .017)
    hole = q('MULTIPLY', q('LESS_THAN', q('ADD', q('MULTIPLY', u, u), q('MULTIPLY', w, w)), .0034 ** 2), q('GREATER_THAN', r, .118))
    q.mix(hole, (.42, .42, .43), (.01, .01, .01), 'Base Color'); q.set(Metallic=1., Roughness=.30)
    N(D.materials['rim']).set(Base_Color=rim, Metallic=.85, Roughness=.30, Coat_Weight=.35, Coat_Roughness=.08)
    N(D.materials['caliper']).set(Base_Color=(.52, .004, .005), Roughness=.35)
    N(D.materials['cabin']).set(Base_Color=(.045, .045, .047), Roughness=.6)
    q = N(D.materials['plastic']); q.set(Base_Color=(.018, .018, .019), Roughness=.48); q.bump(q.noise(900., 1.), .0002)
    N(D.materials['badge']).set(Base_Color=(.010, .010, .011), Metallic=0., Roughness=.38, Specular_IOR_Level=.3)      # satin black, as on the car
    # the crest on the bonnet: gold shield, red and black bars in two quarters
    badge = D.objects['t_Object_29']; crest = D.materials['badge'].copy(); crest.name = 'crest'; badge.data.materials.append(crest); j = len(badge.data.materials) - 1
    fs = [f for f in badge.data.polygons if f.center.y < -1.6 and abs(f.center.x) < .08]
    if fs:
        vs = [badge.data.vertices[i].co for f in fs for i in f.vertices]; cx = sum(v.x for v in vs) / len(vs); ys = [v.y for v in vs]; cy = (min(ys) + max(ys)) / 2
        for f in fs:
            f.material_index = j
        q = N(crest); x, y, z = q.xyz(); dx, dy = q('SUBTRACT', x, cx), q('SUBTRACT', y, cy)
        quarter = q('GREATER_THAN', q('MULTIPLY', dx, dy), 0.); centre = q('LESS_THAN', q('ADD', q('MULTIPLY', dx, dx), q('MULTIPLY', dy, dy)), .010 ** 2)
        bars = q('GREATER_THAN', q('FRACT', q('MULTIPLY', dy, 110.)), .5)
        c1 = q.mix(bars, (.45, .01, .012), (.01, .01, .01), None); c2 = q.mix(q('MULTIPLY', quarter, q('SUBTRACT', 1., centre)), (.80, .53, .16), c1, 'Base Color')
        q.set(Metallic=.55, Roughness=.25, Coat_Weight=1.)
        print('CREST', len(fs), round(cx, 3), round(cy, 3), 'size', round(max(ys) - min(ys), 3))
    # raised size markings around both faces of every tyre
    white = D.materials['badge'].copy(); white.name = 'tyre_text'; N(white).set(Base_Color=(.045, .045, .046), Metallic=0., Roughness=.6)
    for k in ('FL', 'FR', 'RL', 'RR'):
        ty = D.objects['tyre_' + k]; hub = ty.parent; side = -1 if k[1] == 'L' else 1; text = ('245/35 ZR 20' if k[0] == 'F' else '305/30 ZR 20') + '      ' + 'SPORT  N0' + '      '
        for rep in range(2):
            for i, ch in enumerate(text):
                if ch == ' ':
                    continue
                an = math.pi / 2 - side * (rep * math.pi + i * .098)
                p = Vector((0, math.cos(an), math.sin(an))) * .303
                ok, loc, nor, _ = ty.ray_cast(Vector((side * .3, p.y, p.z)), Vector((-side, 0, 0)))
                if not ok:
                    continue
                nor = nor if nor.x * side > 0 else -nor
                up = (p.normalized() - nor * p.normalized().dot(nor)).normalized(); right = up.cross(nor)
                me = letter_mesh(ch, .024, fnt, .0006); me.transform(Matrix((right * .9, up, nor)).transposed().to_4x4()); me.transform(Matrix.Translation(loc)); me.materials.append(white)
                o = D.objects.new('tt', me); o.parent = hub; col.objects.link(o); parts.append(o)
    if plate:                                                             # show plate, set in the recess of the rear bumper
        solid = [o for o in parts if o.type == 'MESH' and o.name in ('t_Object_22', 't_Object_11', 't_Object_9', 't_Object_12', 't_Object_3')]
        def back(z_):
            h = [o.ray_cast(Vector((.02, 3.2, z_)), Vector((0, -1, 0))) for o in solid]; return max((a[1].y for a in h if a[0]), default=2.1)
        z0, z1 = .450, .525; y0, y1 = back(z0), back(z1); nor = Vector((0, z1 - z0, y0 - y1)).normalized(); mid = Vector((0, max(y0, y1), (z0 + z1) / 2)) + nor * .016
        up = (Vector((0, 0, 1)) - nor * nor.z).normalized(); M = Matrix((up.cross(nor), up, nor)).transposed().to_4x4()
        def panel(w, h, d, off, color, name):
            bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(w, h, d), verts=bm.verts); bmesh.ops.translate(bm, vec=(0, 0, off), verts=bm.verts)
            bmesh.ops.bevel(bm, geom=[e for e in bm.edges], offset=min(d * .3, .002), segments=2); me = D.meshes.new(name); bm.to_mesh(me); bm.free()
            m = D.materials['badge'].copy(); m.name = name; N(m).set(Base_Color=color, Metallic=0., Roughness=.35); me.materials.append(m); return me
        for me, off in ((panel(.318, .164, .008, -.003, (.012, .012, .012), 'plate_frame'), 0), (panel(.304, .150, .004, .002, (.78, .78, .77), 'plate_white'), 0)):
            me.transform(M); me.transform(Matrix.Translation(mid)); o = D.objects.new(me.name, me); col.objects.link(o); parts.append(o)
        me = letter_mesh(plate, .062, fnt, .0002, .0014); me.transform(M @ Matrix.Diagonal((.86, 1.45, 1, 1))); me.transform(Matrix.Translation(mid + nor * .0045)); me.materials.append(D.materials['plate_frame'])
        o = D.objects.new('plate_text', me); col.objects.link(o); parts.append(o)
        print('PLATE', tuple(round(v, 3) for v in mid), 'normal', tuple(round(v, 2) for v in nor))
