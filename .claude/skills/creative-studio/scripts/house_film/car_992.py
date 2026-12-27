"""Build a white 911 GT3 (992.2, Weissach look) as car.blend.  python car_992.py TURBO.glb OUT.blend [PREVIEW_PREFIX]
Body shell: "Porsche 911 Turbo S 2020" by zh.200.c (CC BY 4.0), scaled to metres. Everything that makes it a GT3 is built here from photos:
closed rear intakes, black front mask, bonnet slots and stripe, swan-neck wing, centre exhaust, diffuser, side vents, gold wheels, yellow calipers."""
import bpy
import bmesh, math, sys
from mathutils import Matrix, Vector
SRC, OUT = sys.argv[1], sys.argv[2]; PRE = sys.argv[3] if len(sys.argv) > 3 else None
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=SRC)
sc = bpy.context.scene; D = bpy.data; K = 1 / 2.079
M = Matrix.Scale(K, 4) @ Matrix.Translation((-.0205, -.755, -.172))
obs = {}
for o in [o for o in sc.objects if o.type == 'MESH']:
    me = o.data.copy(); me.transform(M @ o.matrix_world); n = D.objects.new('b_' + o.name.replace('Object_', ''), me); n['mat'] = me.materials[0].name if me.materials else ''; obs[int(o.name.split('_')[1])] = n
for o in list(sc.objects):
    D.objects.remove(o)
root = D.objects.new('GT3', None); sc.collection.objects.link(root)
GONE = set(range(149, 250)) | {67, 21, 22, 9, 10, 78, 13, 77, 150, 73, 71, 116, 146, 114, 144}
for k, o in list(obs.items()):
    if k in GONE:
        D.objects.remove(o); del obs[k]
    else:
        sc.collection.objects.link(o); o.parent = root

def mat(name, color=(.5, .5, .5), rough=.5, metal=0., coat=0., emit=0., ecol=None, **kw):
    m = D.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .02
    if emit: b.inputs['Emission Color'].default_value = (*(ecol or color), 1); b.inputs['Emission Strength'].default_value = emit
    return m

class N:                                                                   # maths on shader sockets
    def __init__(s, m): s.t = m.node_tree; s.b = s.t.nodes['Principled BSDF']
    def __call__(s, op, a, b=0., c=0.):
        n = s.t.nodes.new('ShaderNodeMath'); n.operation = op
        for i, v in enumerate((a, b, c)):
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: s.t.links.new(v, n.inputs[i])
        return n.outputs[0]
    def xyz(s):
        c = s.t.nodes.new('ShaderNodeTexCoord'); p = s.t.nodes.new('ShaderNodeSeparateXYZ'); s.t.links.new(c.outputs['Object'], p.inputs[0]); return p.outputs
    def poly(s, u, v, pts):                                                # 1 inside a convex polygon, given clockwise or not
        cx = sum(p[0] for p in pts) / len(pts); cy = sum(p[1] for p in pts) / len(pts); r = None
        for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
            a, b = y1 - y0, x0 - x1; c = -(a * x0 + b * y0)
            if a * cx + b * cy + c < 0: a, b, c = -a, -b, -c
            t = s('GREATER_THAN', s('ADD', s('ADD', s('MULTIPLY', u, a), s('MULTIPLY', v, b)), c), 0.); r = t if r is None else s('MULTIPLY', r, t)
        return r
    def any(s, *f):
        r = f[0]
        for g in f[1:]: r = s('MAXIMUM', r, g)
        return r
    def blend(s, f, a, b, to):                                             # a where f=0, b where f=1
        if isinstance(a, (int, float)):
            s.t.links.new(s('ADD', s('MULTIPLY', f, b), s('MULTIPLY', s('SUBTRACT', 1., f), a)), s.b.inputs[to]); return
        n = s.t.nodes.new('ShaderNodeMix'); n.data_type = 'RGBA'; s.t.links.new(f, n.inputs['Factor']); n.inputs[6].default_value = (*a, 1); n.inputs[7].default_value = (*b, 1); s.t.links.new(n.outputs[2], s.b.inputs[to])
    def bump(s, h, d):
        n = s.t.nodes.new('ShaderNodeBump'); n.inputs['Distance'].default_value = d; s.t.links.new(h, n.inputs['Height']); s.t.links.new(n.outputs[0], s.b.inputs['Normal'])

WHITE, BLACK, CARBON = (.74, .74, .73), (.006, .006, .007), (.0075, .012, .012)
black = mat('black', (.012, .012, .013), .42); gloss = mat('gloss_black', (.008, .008, .009), .12, coat=1.); rubber = mat('rubber', (.014, .014, .015), .7)
glass = mat('window', (.012, .014, .015), .02, coat=1.); chrome = mat('chrome', (.75, .76, .78), .12, 1.); dark = mat('dark', (.004, .004, .004), .8)
red = mat('tail', (.35, .004, .006), .2, coat=1., emit=2.2, ecol=(1, .012, .012)); refl = mat('reflector', (.30, .004, .006), .25, coat=1.)
gold = mat('gold', (.52, .36, .17), .30, .85, coat=.3); yellow = mat('caliper', (.86, .52, .008), .35, coat=.6); disc = mat('disc', (.20, .20, .21), .38, .7)
led = mat('led', (.9, .93, 1.), .3, emit=1.2, ecol=(.9, .95, 1.)); letter = mat('letter', (.16, .16, .165), .35, .6)

def pane(name, tint, k0=.045):                                             # see-through pane: Schlick reflection from |cos|
    m = mat(name); t = m.node_tree; q = N(m); m.use_transparent_shadow = True; tr, gl, mx = (t.nodes.new('ShaderNode' + k) for k in ('BsdfTransparent', 'BsdfAnisotropic', 'MixShader'))
    tr.inputs[0].default_value = (*tint, 1); gl.inputs['Roughness'].default_value = 0; geo = t.nodes.new('ShaderNodeNewGeometry'); dot = t.nodes.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'
    t.links.new(geo.outputs['Normal'], dot.inputs[0]); t.links.new(geo.outputs['Incoming'], dot.inputs[1])
    t.links.new(q('ADD', k0, q('MULTIPLY', 1 - k0, q('POWER', q('SUBTRACT', 1., q('ABSOLUTE', dot.outputs['Value'])), 5.))), mx.inputs[0])
    t.links.new(tr.outputs[0], mx.inputs[1]); t.links.new(gl.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL').inputs['Surface']); return m
clear = pane('clear', (.93, .94, .95))

def flakes(m):                                                             # clear coat over paint with very fine flakes
    b = m.node_tree.nodes['Principled BSDF']; b.inputs['Coat Weight'].default_value = 1.; b.inputs['Coat Roughness'].default_value = .012; b.inputs['Coat IOR'].default_value = 1.52
paint = mat('paint', WHITE, .36); flakes(paint)
q = N(paint); x, y, z = q.xyz(); ax = q('ABSOLUTE', x)
roof = q('MULTIPLY', q('LESS_THAN', ax, .165), q('GREATER_THAN', z, 1.12))
q.blend(roof, WHITE, CARBON, 'Base Color')
hood = mat('paint_hood', WHITE, .36); flakes(hood); q = N(hood); x, y, z = q.xyz(); ax = q('ABSOLUTE', x)
YF = min(v.co.y for v in obs[4].data.vertices)
SLOT = [(.205, YF + .150), (.205, YF + .205), (.470, YF + .262), (.500, YF + .245), (.480, YF + .205)]
slot = q.poly(ax, y, SLOT); stripe = q('LESS_THAN', ax, .185)
q.blend(q.any(stripe, slot), WHITE, CARBON, 'Base Color'); q.blend(slot, 1., .0, 'Coat Weight'); q.blend(slot, .36, .8, 'Roughness')
front = mat('paint_front', WHITE, .36); flakes(front); q = N(front); x, y, z = q.xyz(); ax = q('ABSOLUTE', x)
mask = q.any(q.poly(ax, z, [(-.1, .05), (-.1, .392), (.52, .392), (.60, .05)]), q.poly(ax, z, [(.50, .05), (.50, .392), (.62, .462), (.80, .448), (.845, .40), (.80, .20), (.80, .05)]), q('LESS_THAN', z, .165))
mask = q('MULTIPLY', mask, q('LESS_THAN', y, -1.62))
q.blend(mask, WHITE, BLACK, 'Base Color'); q.blend(mask, 1., .15, 'Coat Weight'); q.blend(mask, .36, .5, 'Roughness')
cell = q('MINIMUM', q('PINGPONG', q('DIVIDE', x, .012), .5), q('PINGPONG', q('DIVIDE', z, .012), .5)); q.bump(q('MULTIPLY', mask, q('MINIMUM', cell, .16)), .012)
rear = mat('paint_rear', WHITE, .36); flakes(rear); q = N(rear); x, y, z = q.xyz(); ax = q('ABSOLUTE', x)
low = q.any(q.poly(ax, z, [(-.1, .0), (-.1, .405), (.40, .405), (.60, .315), (1.2, .285), (1.2, .0)]))
vent = q('MULTIPLY', q.poly(ax, z, [(.800, .595), (.905, .600), (.885, .330), (.840, .300)]), q('GREATER_THAN', y, 1.70))
q.blend(q.any(low, vent), WHITE, BLACK, 'Base Color'); q.blend(q.any(low, vent), 1., .1, 'Coat Weight'); q.blend(q.any(low, vent), .36, .5, 'Roughness')
q.bump(q('MULTIPLY', vent, q('PINGPONG', q('DIVIDE', z, .035), .5)), .02)

NAME = {'Material.024': paint, 'Material.009': black, 'Material.006': black, 'Material.027': black, 'Material.026': glass, 'Material.028': gloss, 'Material.019': clear, 'Material': red, 'Material.001': clear, 'Material.022': clear, 'Material.002': gloss, 'Material.003': gloss, 'Material.020': chrome, 'Material.014': gloss, 'Material.010': gloss, 'Material.005': led,
        'Material.029': gloss, 'Material.011': gloss, 'Material.012': chrome, 'Material.023': dark, 'Material.016': chrome, 'Material.015': gloss, 'Material.017': gloss, 'Material.021': gloss,
        'Material.018': black, 'Material.007': red, 'Material.013': red, 'Material.038': chrome}
for k, o in obs.items():
    m = NAME.get(o['mat'])
    if m: o.data.materials.clear(); o.data.materials.append(m)
    for f in o.data.polygons: f.use_smooth = True
for k in (119, 120, 118, 124, 133, 134, 138, 140, 142):                     # the source's right lamp is inside out: use a mirrored copy of the left one
    if k in obs: D.objects.remove(obs.pop(k))
for k in (89, 90, 88, 94, 103, 104, 108, 110, 112):
    if k in obs:
        me = obs[k].data.copy(); me.transform(Matrix.Scale(-1, 4, (1, 0, 0))); me.flip_normals(); n = D.objects.new(f'b_{k}m', me); sc.collection.objects.link(n); n.parent = root; obs[1000 + k] = n
def use(k, m):
    if k in obs: obs[k].data.materials.clear(); obs[k].data.materials.append(m)
use(4, hood); use(12, front); use(75, front); use(24, rear); use(82, gloss); use(84, gloss); use(42, letter)

# bonnet slots pressed in as real recesses
bm = bmesh.new(); bm.from_mesh(obs[4].data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.verts[0].co.y < YF + .36 and abs(e.verts[0].co.x) < .56], cuts=9, use_grid_fill=True)
def inside(u, v, pts):
    d = 9; cx = sum(p[0] for p in pts) / len(pts); cy = sum(p[1] for p in pts) / len(pts)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        a, b = y1 - y0, x0 - x1; L = math.hypot(a, b); c = -(a * x0 + b * y0); s = 1 if a * cx + b * cy + c > 0 else -1; d = min(d, s * (a * u + b * v + c) / L)
    return d
for v in bm.verts:
    d = inside(abs(v.co.x), v.co.y, SLOT)
    if d > 0: v.co.z -= .030 * min(d / .010, 1)
bm.to_mesh(obs[4].data); bm.free()
for f in obs[4].data.polygons: f.use_smooth = True

# close the Turbo's intakes behind the doors
bm = bmesh.new(); bm.from_mesh(obs[6].data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
edge = {e for e in bm.edges if e.is_boundary}; loops = []
while edge:
    st = [edge.pop()]; loop = set(st)
    while st:
        e = st.pop()
        for v in e.verts:
            for g in v.link_edges:
                if g in edge: edge.discard(g); loop.add(g); st.append(g)
    c = sum(((e.verts[0].co + e.verts[1].co) / 2 for e in loop), Vector()) / len(loop); loops.append((c, loop))
for c, l in loops:
    if len(l) == 48 and abs(c.x) > .8:                                     # skin over the hole and relax it to the shape of the fender
        r = bmesh.ops.triangle_fill(bm, use_beauty=True, edges=list(l)); fs = [f for f in r['geom'] if isinstance(f, bmesh.types.BMFace)]
        for it in range(3):
            es = list({e for f in fs for e in f.edges if e not in l}); rim = {v for e in l for v in e.verts}
            r = bmesh.ops.subdivide_edges(bm, edges=es, cuts=1); fs = list({f for f in bm.faces if any(v in {x for x in r['geom_inner'] if isinstance(x, bmesh.types.BMVert)} for v in f.verts)} | {f for f in fs if f.is_valid})
        vs = list({v for f in fs for v in f.verts} - rim)
        for it in range(60): bmesh.ops.smooth_vert(bm, verts=vs, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
        s_ = 1 if c.x > 0 else -1
        for v in vs: v.co.x += s_ * .004
        bmesh.ops.recalc_face_normals(bm, faces=fs)
bm.to_mesh(obs[6].data); bm.free()
for f in obs[6].data.polygons: f.use_smooth = True

def add(name, bm, m, parent=None, smooth=True, bevel=0.):
    if bevel: bmesh.ops.bevel(bm, geom=[e for e in bm.edges if e.calc_face_angle(0) > .5], offset=bevel, segments=2, affect='EDGES')
    me = D.meshes.new(name); bm.to_mesh(me); bm.free(); o = D.objects.new(name, me); sc.collection.objects.link(o); o.parent = parent or root
    for x_ in (m if isinstance(m, (list, tuple)) else [m]): me.materials.append(x_)
    for f in me.polygons: f.use_smooth = smooth
    if smooth and hasattr(me, 'set_sharp_from_angle'): me.set_sharp_from_angle(angle=.6)
    return o
def box(c, size, rot=(0, 0, 0)):
    from mathutils import Euler
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=size, verts=bm.verts); bmesh.ops.transform(bm, matrix=Matrix.Translation(c) @ Euler(rot).to_matrix().to_4x4(), verts=bm.verts); return bm
def prism(pts, x0, x1):                                                    # outline in (y, z) pulled along x
    bm = bmesh.new(); A = [bm.verts.new((x0, y_, z_)) for y_, z_ in pts]; B = [bm.verts.new((x1, y_, z_)) for y_, z_ in pts]; n_ = len(pts); bm.faces.new(A); bm.faces.new(B[::-1])
    for i in range(n_): bm.faces.new((A[i], A[(i + 1) % n_], B[(i + 1) % n_], B[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return bm
def lathe(prof, seg=96):                                                   # profile (x, r) turned around the x axis
    bm = bmesh.new(); R = [[bm.verts.new((x_, r_ * math.cos(a), r_ * math.sin(a))) for x_, r_ in prof] for a in (i / seg * math.tau for i in range(seg))]
    for i in range(seg):
        for j in range(len(prof) - 1): bm.faces.new((R[i][j], R[i][j + 1], R[(i + 1) % seg][j + 1], R[(i + 1) % seg][j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return bm
def text(t, size, depth=.0015, shear=0., gap=1., bold=0.):
    c = D.curves.new('t', 'FONT'); c.body = t; c.size = size; c.extrude = depth; c.shear = shear; c.space_character = gap; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.offset = bold; c.font = FONT
    o = D.objects.new('t', c); sc.collection.objects.link(o); bpy.context.view_layer.update(); me = D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); D.objects.remove(o); return me
FONT = D.fonts.load(__import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/../fonts/Michroma-Regular.ttf')
def put(name, me, m, at, nor, up=(0, 0, 1)):
    nor = Vector(nor).normalized(); up = (Vector(up) - nor * Vector(up).dot(nor)).normalized(); o = D.objects.new(name, me); me.materials.clear(); me.materials.append(m); sc.collection.objects.link(o); o.parent = root
    o.matrix_local = Matrix.Translation(at) @ Matrix((up.cross(nor), up, nor)).transposed().to_4x4(); return o

# wheels: gold five-double-spoke, centre lock, big yellow calipers, ceramic discs
for k, x0, y0, wd in (('FL', -.795, -1.241, .255), ('FR', .795, -1.241, .255), ('RL', -.782, 1.212, .315), ('RR', .782, 1.212, .315)):
    sd = 1 if x0 > 0 else -1; hub = D.objects.new('hub_' + k, None); hub.location = (x0, y0, .336); sc.collection.objects.link(hub); hub.parent = root; h = wd / 2; RT, RR = .336, .258
    tyre = [(-h + .012, RR - .004), (-h - .004, RR + .03), (-h, RT - .022), (-h + .016, RT - .005)]
    for g_ in (-.62, -.22, .22, .62): tyre += [(g_ * h - .005, RT), (g_ * h - .004, RT - .007), (g_ * h + .004, RT - .007), (g_ * h + .005, RT)]
    tyre += [(h - .016, RT - .005), (h, RT - .022), (h + .004, RR + .03), (h - .012, RR - .004)]; add('tyre_' + k, lathe(tyre), rubber, hub)
    add('barrel_' + k, lathe([(-h * .9, RR), (-h * .86, RR - .018), (h * .60, RR - .030), (h * .80, RR - .016), (h * .93, RR - .010), (h * .97, RR), (h * .93, RR + .006), (h * .80, RR)]) if sd > 0 else lathe([(-x_, r_) for x_, r_ in [(-h * .9, RR), (-h * .86, RR - .018), (h * .60, RR - .030), (h * .80, RR - .016), (h * .93, RR - .010), (h * .97, RR), (h * .93, RR + .006), (h * .80, RR)]]), gold, hub)
    bm = bmesh.new(); xo, xi = sd * h * .82, sd * h * .48
    for i in range(5):
        for s2 in (-1, 1):
            a0, a1 = math.tau * i / 5 + s2 * .17, math.tau * i / 5 + s2 * .335; ring = []
            for t, w_, xx, th in ((0, .030, xi, .040), (.35, .021, xi + (xo - xi) * .55, .034), (.8, .017, xo, .028), (1., .021, xo + sd * .006, .026)):
                a = a0 + (a1 - a0) * t; rr = .050 + (.246 - .050) * t; c = Vector((0, math.cos(a), math.sin(a))) * rr; tn = Vector((0, -math.sin(a), math.cos(a)))
                ring.append([bm.verts.new(c + tn * u * w_ / 2 + Vector((xx - sd * v * th, 0, 0))) for u, v in ((-.7, 0), (.7, 0), (1, .35), (.8, 1), (-.8, 1), (-1, .35))])
            for A, B in zip(ring, ring[1:]):
                for j in range(6): bm.faces.new((A[j], A[(j + 1) % 6], B[(j + 1) % 6], B[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); add('spokes_' + k, bm, gold, hub)
    add('hubcap_' + k, lathe([(sd * h * .30, .066), (sd * h * .50, .062), (sd * h * .56, .044), (sd * h * .62, .040), (sd * h * .74, .036), (sd * h * .76, .028), (sd * h * .68, .022), (sd * h * .68, .001)], 48), [gloss], hub)
    add('disc_' + k, lathe([(sd * .012, .10), (sd * .012, .204), (sd * -.020, .204), (sd * -.020, .10)], 96), disc, hub); add('bell_' + k, lathe([(sd * .02, .02), (sd * .035, .095), (sd * .008, .11)], 48), gloss, hub)
    still = D.objects.new('brake_' + k, None); still.location = hub.location; sc.collection.objects.link(still); still.parent = root; bm = bmesh.new(); mid = 0. if k[0] == 'R' else math.pi; span = .52; P_ = []
    mid = math.pi if k[0] == 'R' else 0.                                    # calipers sit towards the middle of the car
    for i in range(13):
        a = mid - span + 2 * span * i / 12; e = 1 - .25 * abs(i - 6) / 6
        P_.append([bm.verts.new((sd * xx, rr * math.cos(a), rr * math.sin(a))) for xx, rr in ((.045 * e + .012, .128), (.058 * e + .012, .150), (.058 * e + .012, .200), (.040 * e + .010, .226), (-.045, .226), (-.045, .128))])
    for A, B in zip(P_, P_[1:]):
        for j in range(6): bm.faces.new((A[j], A[(j + 1) % 6], B[(j + 1) % 6], B[j]))
    bm.faces.new(P_[0]); bm.faces.new(P_[-1][::-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); add('caliper_' + k, bm, yellow, still)

# swan-neck wing with end plates, dark centre
wing = mat('paint_wing', WHITE, .36); flakes(wing); q = N(wing); x, y, z = q.xyz(); q.blend(q('LESS_THAN', q('ABSOLUTE', x), .165), WHITE, CARBON, 'Base Color')
bm = bmesh.new(); rows = []
for i in range(41):
    u = -1 + i / 20; xx = u * .80; dip = -.018 * (1 - u * u) * 0 + .030 * (1 - abs(u) ** 2.2); foil = []
    for t in [j / 9 for j in range(10)]: foil.append((t, .030 * (1 - t) ** .6 * (t + .06) ** .5 * 1.6))
    pr = [(t, h_) for t, h_ in foil] + [(t, -h_ * .55 - .004) for t, h_ in foil[::-1]]; ch = .285; rows.append([bm.verts.new((xx, 2.030 + ch * t, 1.185 + dip + h_ + .050 * t * t)) for t, h_ in pr])
for A, B in zip(rows, rows[1:]):
    for j in range(len(A)): bm.faces.new((A[j], A[(j + 1) % len(A)], B[(j + 1) % len(A)], B[j]))
bm.faces.new(rows[0]); bm.faces.new(rows[-1][::-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); add('wing', bm, wing)
for s_ in (-1, 1):
    add('endplate', prism([(2.015, 1.165), (2.015, 1.215), (2.20, 1.255), (2.335, 1.265), (2.335, 1.215), (2.24, 1.125), (2.12, 1.115)], s_ * .800, s_ * .812), gloss, bevel=.003)
    add('neck', prism([(1.70, .93), (1.80, 1.10), (1.93, 1.250), (2.08, 1.285), (2.18, 1.275), (2.18, 1.235), (2.08, 1.240), (1.97, 1.205), (1.88, 1.07), (1.84, .93)], s_ * .420 - .009, s_ * .420 + .009), gloss, bevel=.003)

# rear: diffuser with fins, twin centre exhaust, plate, letters; front: splitter, plate
bm = prism([(1.80, .120), (2.12, .200), (2.215, .300), (2.205, .400), (1.75, .420)], -.72, .72); add('diffuser', bm, black, bevel=.01)
for x_ in (-.62, -.42, -.23, .23, .42, .62): add('fin', prism([(1.82, .085), (2.16, .165), (2.262, .270), (2.21, .330), (1.90, .22)], x_ - .005, x_ + .005), black)
add('exhaust_box', box((0, 2.20, .315), (.36, .10, .165)), gloss, bevel=.03)
for x_ in (-.073, .073):
    for prof, m in (([(2.10, .046), (2.300, .054), (2.304, .050), (2.10, .044)], mat('pipe', (.10, .10, .105), .25, 1.)), ([(2.10, .043), (2.12, .001)], dark)):
        bm = lathe(prof, 48); bmesh.ops.transform(bm, matrix=Matrix.Translation((x_, 0, .318)) @ Matrix(((0, 1, 0, 0), (1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))), verts=bm.verts); add('pipe', bm, m)
bm = prism([(-2.300, .108), (-2.300, .122), (-1.70, .150), (-1.70, .105)], -.80, .80)
for v in bm.verts: v.co.y += .30 * abs(v.co.x / .80) ** 3 * (v.co.y < -2.)
add('splitter', bm, black, bevel=.004)
tree = [o for k, o in obs.items() if k in (24, 6, 36, 34, 12, 75)]
def hit(x_, z_, d):                                                        # where the skin is, looking along y
    best = None
    for o in tree:
        ok, loc, nor, _ = o.ray_cast(Vector((x_, -4 * d, z_)), Vector((0, d, 0)))
        if ok and (best is None or loc.y * d < best[0].y * d): best = (loc, nor if nor.y * d < 0 else -nor)
    return best
def plate(z_, d, w_, h_, t, tilt=None):
    p, n = hit(0, z_, d); n = Vector((0, -d, 0)) if tilt is None else Vector((0, -d, tilt)).normalized(); p = p + n * .016
    for nm, bm, m in (('plate_frame', box((0, 0, 0), (w_ + .014, h_ + .014, .010)), gloss), ('plate', box((0, 0, .004), (w_, h_, .008)), mat('plate_white', (.80, .80, .78), .35)), ('plate_blue', box((-w_ / 2 + .020, 0, .0045), (.040, h_, .0085)), mat('plate_blue', (.01, .05, .42), .35))):
        me = D.meshes.new(nm); bm.to_mesh(me); bm.free(); put(nm, me, m, p, n)
    put('plate_text', text(t, h_ * .66, .0006, gap=1.0, bold=.0012), mat('plate_ink', (.012, .012, .014), .5), p + n * .0092 + Vector((.02 * -d, 0, 0)) * -1, n)
plate(.335, 1, .46, .100, '911 GT3', .12); plate(.545, -1, .46, .100, '911 GT3', .10)
p, n = hit(0, .690, -1); put('gt3', text('GT3', .062, .0025, .45, .92, .0014), mat('badge', (.01, .01, .011), .3), p + n * .002, n)
for s_ in (-1, 1):                                                         # GT3 on the doors
    for o in [obs[k] for k in (63, 6) if k in obs]:
        ok, loc, nor, _ = o.ray_cast(Vector((s_ * 3, -.62, .275)), Vector((-s_, 0, 0)))
        if ok: nor = nor if nor.x * s_ > 0 else -nor; put('gt3_side', text('GT3', .085, .0008, .45, .92, .0016), mat('badge2', (.01, .01, .011), .3), loc + nor * .002, nor); break
    p, n = hit(s_ * .66, .600, -1); r_ = box((0, 0, 0), (.20, .036, .012)); me = D.meshes.new('refl'); r_.to_mesh(me); r_.free(); put('reflector', me, refl, p + n * .002, n)
add('floor', box((0, 0, .16), (1.55, 3.9, .03)), dark)
bpy.ops.wm.save_as_mainfile(filepath=OUT)

if PRE:
    w = D.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.45, .52, .6, 1)
    s = D.objects.new('s', D.lights.new('s', 'SUN')); s.data.energy = 3; s.data.angle = .02; s.rotation_euler = (.7, .3, -.5); sc.collection.objects.link(s)
    bpy.ops.mesh.primitive_plane_add(size=40); g = mat('g', (.25, .25, .25), .8); bpy.context.object.data.materials.append(g)
    cam = D.objects.new('c', D.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 60
    r = sc.render; r.engine = 'CYCLES'; sc.cycles.samples = 12; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5; r.resolution_x, r.resolution_y = 900, 540; sc.view_settings.view_transform = 'AgX'
    V = {'f': ((3.6, -5.2, 1.5), (0, -.2, .55)), 'r': ((-3.4, 5.4, 1.4), (0, .2, .6)), 's': ((-7.2, 0, 1.0), (0, 0, .6)), 'n': ((.3, -6.4, 1.3), (0, 0, .5))}
    for k in (sys.argv[4] if len(sys.argv) > 4 else 'frsn'):
        a, t = (Vector(v) for v in V[k]); cam.location = a; cam.rotation_euler = (t - a).to_track_quat('-Z', 'Y').to_euler(); r.filepath = f'{PRE}_{k}.png'; bpy.ops.render.render(write_still=True)
