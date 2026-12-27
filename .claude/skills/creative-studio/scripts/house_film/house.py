"""A modern white villa built from code, with a Porsche in the drive.  python house.py OUT.blend   (assets: Poly Haven, CC0; car: car_992.py)
x = right, y = into the house, z = up, metres. The front door is at (0, 0); the street is at y = -14; the pool is behind, y = 12..19."""
import bpy
import bmesh, math, os, random, sys
from mathutils import Euler, Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); A = HERE + '/assets/'; OUT = sys.argv[1]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; D = bpy.data; random.seed(7)
FZ = .16                                                                   # finished floor

# ---------- materials
def base(name):
    m = D.materials.new(name); m.use_nodes = True; return m, m.node_tree, m.node_tree.nodes['Principled BSDF']
def flat(name, color, rough=.5, metal=0., coat=0., emit=0.):
    m, t, b = base(name); b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = coat
    if emit: b.inputs['Emission Color'].default_value = (*color, 1); b.inputs['Emission Strength'].default_value = emit
    return m
def tex(name, folder, size, tint=None, rough=None, bump=1., rot=0., coat=0., disp=0., sat=1., val=1.):
    """Poly Haven texture laid over the model from three sides, `size` metres per repeat."""
    m, t, b = base(name); co = t.nodes.new('ShaderNodeTexCoord'); mp = t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / size,) * 3; mp.inputs['Rotation'].default_value[2] = rot; t.links.new(co.outputs['Object'], mp.inputs[0])
    def img(kind, data):
        f = f'{A}t/{folder}/{kind}.jpg'
        if not os.path.exists(f): return None
        n = t.nodes.new('ShaderNodeTexImage'); n.image = D.images.load(f, check_existing=True); n.projection = 'BOX'; n.projection_blend = .15; t.links.new(mp.outputs[0], n.inputs[0])
        if data: n.image.colorspace_settings.name = 'Non-Color'
        return n
    c = img('diff', False); h = t.nodes.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = sat; h.inputs['Value'].default_value = val; t.links.new(c.outputs[0], h.inputs['Color']); out = h.outputs[0]
    if tint:
        x = t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs['Factor'].default_value = 1; t.links.new(out, x.inputs[6]); x.inputs[7].default_value = (*tint, 1); out = x.outputs[2]
    t.links.new(out, b.inputs['Base Color'])
    r = img('rough', True)
    if rough is not None: b.inputs['Roughness'].default_value = rough
    elif r: t.links.new(r.outputs[0], b.inputs['Roughness'])
    d = img('disp', True)
    if d and bump: n = t.nodes.new('ShaderNodeBump'); n.inputs['Distance'].default_value = .012 * bump; t.links.new(d.outputs[0], n.inputs['Height']); t.links.new(n.outputs[0], b.inputs['Normal'])
    b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .08; return m
def pane(name, tint, k0=.04, bump=None):
    m, t, b = base(name); m.use_transparent_shadow = True; mth = lambda op, a, c: _m(t, op, a, c)
    tr, gl, mx = (t.nodes.new('ShaderNode' + k) for k in ('BsdfTransparent', 'BsdfAnisotropic', 'MixShader')); tr.inputs[0].default_value = (*tint, 1); gl.inputs['Roughness'].default_value = .0
    geo = t.nodes.new('ShaderNodeNewGeometry'); dot = t.nodes.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'; t.links.new(geo.outputs['Normal'], dot.inputs[0]); t.links.new(geo.outputs['Incoming'], dot.inputs[1])
    t.links.new(mth('ADD', k0, mth('MULTIPLY', 1 - k0, mth('POWER', mth('SUBTRACT', 1., mth('ABSOLUTE', dot.outputs['Value'], 0)), 5.))), mx.inputs[0])
    t.links.new(tr.outputs[0], mx.inputs[1]); t.links.new(gl.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL').inputs['Surface']); return m, t, gl, dot
def _m(t, op, a, b=0.):
    n = t.nodes.new('ShaderNodeMath'); n.operation = op
    for i, v in enumerate((a, b)):
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: t.links.new(v, n.inputs[i])
    return n.outputs[0]

def plaster(name, color, rough, dist):
    m, t, b = base(name); co = t.nodes.new('ShaderNodeTexCoord'); f, g = t.nodes.new('ShaderNodeTexNoise'), t.nodes.new('ShaderNodeTexNoise'); f.inputs['Scale'].default_value = 70; f.inputs['Detail'].default_value = 4; g.inputs['Scale'].default_value = .5; g.inputs['Detail'].default_value = 3
    for n in (f, g): t.links.new(co.outputs['Object'], n.inputs['Vector'])
    mx = t.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; t.links.new(g.outputs[0], mx.inputs['Factor']); mx.inputs[6].default_value = (*[c * .93 for c in color], 1); mx.inputs[7].default_value = (*color, 1); t.links.new(mx.outputs[2], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough
    bp = t.nodes.new('ShaderNodeBump'); bp.inputs['Distance'].default_value = dist; t.links.new(f.outputs[0], bp.inputs['Height']); t.links.new(bp.outputs[0], b.inputs['Normal']); return m
stucco = plaster('stucco', (.80, .79, .765), .85, .004); inner = plaster('inner_wall', (.84, .83, .81), .8, .001); ceil = flat('ceiling', (.88, .88, .87), .85); fabric = plaster('fabric', (.62, .585, .53), .95, .003); fabric2 = plaster('fabric_dark', (.10, .115, .105), .95, .003)
floor = tex('floor', 'laminate_floor_02', 2.2, bump=.25, coat=.25, val=1.05, sat=.72); walnut = tex('walnut', 'natural_walnut_veneer', 1.6, bump=.1, rough=.42, val=1.12, tint=(1., .66, .42)); oak = tex('oak', 'white_oak_veneer', 1.6, bump=.1, rough=.45)
marble = tex('marble', 'marble_01', 2.6, bump=0, rough=.12, coat=.6, sat=.35, val=1.5); conc = tex('concrete', 'brushed_concrete', 2.6, bump=.4, val=1.2); drive = tex('drive', 'concrete_pavers_02', 3.2, bump=1.6, sat=.5, val=1.25)
lawn = tex('lawn', 'leafy_grass', 2.4, bump=1.5, tint=(.75, .95, .55)); rug = plaster('rug', (.66, .63, .57), .95, .012); road = tex('road', 'clean_asphalt', 3.0, bump=1.); deck = tex('deck', 'wood_floor_deck', 2.0, bump=1., sat=.55, val=.95, tint=(.95, .92, .85))
metal = flat('dark_metal', (.018, .018, .02), .38, .6, .2); steel = flat('steel', (.62, .62, .64), .25, 1.); cab = flat('cabinet', (.055, .062, .066), .45, 0, .15); white = flat('white_lacquer', (.82, .82, .80), .3, 0, .3)
glass = pane('glass', (.95, .975, .97))[0]; led = flat('led_strip', (1., .72, .42), .5, 0, 0, 5.); bulb = flat('bulb', (1., .74, .45), .5, 0, 0, 14.); tile = tex('pool_tile', 'terrazzo_tiles', 1.2, tint=(.38, .86, .95), bump=0, rough=.3)
linen, t, b = base('linen'); tl = t.nodes.new('ShaderNodeBsdfTranslucent'); tl.inputs[0].default_value = (.85, .83, .78, 1); ad = t.nodes.new('ShaderNodeMixShader'); ad.inputs[0].default_value = .55; b.inputs['Base Color'].default_value = (.86, .84, .79, 1); b.inputs['Roughness'].default_value = .9
tp = t.nodes.new('ShaderNodeBsdfTransparent'); a2 = t.nodes.new('ShaderNodeMixShader'); a2.inputs[0].default_value = .30; o_ = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL')
t.links.new(b.outputs[0], ad.inputs[1]); t.links.new(tl.outputs[0], ad.inputs[2]); t.links.new(ad.outputs[0], a2.inputs[1]); t.links.new(tp.outputs[0], a2.inputs[2]); t.links.new(a2.outputs[0], o_.inputs['Surface'])

# ---------- geometry
col = {}
def link(o, c='house'):
    if c not in col: col[c] = D.collections.new(c); sc.collection.children.link(col[c])
    col[c].objects.link(o); return o
def mesh(name, bm, m, c='house', smooth=False):
    me = D.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    if smooth:
        for f in me.polygons: f.use_smooth = True
        me.set_sharp_from_angle(angle=.6)
    return link(D.objects.new(name, me), c)
def box(name, x0, x1, y0, y1, z0, z1, m, bevel=.006, c='house'):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(x1 - x0, y1 - y0, z1 - z0), verts=bm.verts); bmesh.ops.translate(bm, vec=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), verts=bm.verts)
    if bevel: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bevel, (x1 - x0) / 4, (y1 - y0) / 4, (z1 - z0) / 4), segments=2, affect='EDGES')
    return mesh(name, bm, m, c)
def tube(name, p, r, h, m, seg=32, c='house', r2=None):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h, cap_ends=True); bmesh.ops.translate(bm, vec=(p[0], p[1], p[2] + h / 2), verts=bm.verts); return mesh(name, bm, m, c, True)
def wall_x(name, y0, y1, x0, x1, z0, z1, holes, m):                        # wall along x with openings (x0, x1, z0, z1)
    xs = sorted({x0, x1, *[h[0] for h in holes], *[h[1] for h in holes]})
    for a, b_ in zip(xs, xs[1:]):
        hs = sorted((h[2], h[3]) for h in holes if h[0] <= a and h[1] >= b_); z = z0
        for u, v in hs + [(z1, z1)]:
            if u > z + 1e-4: box(name, a, b_, y0, y1, z, u, m, 0)
            z = v
def wall_y(name, x0, x1, y0, y1, z0, z1, holes, m):
    ys = sorted({y0, y1, *[h[0] for h in holes], *[h[1] for h in holes]})
    for a, b_ in zip(ys, ys[1:]):
        hs = sorted((h[2], h[3]) for h in holes if h[0] <= a and h[1] >= b_); z = z0
        for u, v in hs + [(z1, z1)]:
            if u > z + 1e-4: box(name, x0, x1, a, b_, z, u, m, 0)
            z = v
def window(x0, x1, z0, z1, y, n, axis='x', skip=()):                       # frame, posts and panes
    f = .045; F = lambda *a: box('frame', *(a if axis == 'x' else (a[2], a[3], a[0], a[1], a[4], a[5])), metal, .004)
    F(x0, x1, y - .04, y + .04, z0, z0 + f); F(x0, x1, y - .04, y + .04, z1 - f, z1)
    for i in range(n + 1): a = x0 + (x1 - x0 - f) * i / n; F(a, a + f, y - .04, y + .04, z0, z1)
    for i in range(n):
        if i in skip: continue
        a, b_ = x0 + (x1 - x0) * i / n + f / 2, x0 + (x1 - x0) * (i + 1) / n; q = (a, b_, y - .006, y + .006, z0 + f, z1 - f); box('pane', *(q if axis == 'x' else (q[2], q[3], q[0], q[1], q[4], q[5])), glass, 0)

H1, H2, H3 = FZ + 3.0, 3.55, 6.55
box('slab', -8.3, 3.4, -.3, 9.3, 0, FZ, floor, 0)
kitchen_w, door = (-7.4, -3.0, FZ + 1.05, FZ + 2.75), (-.62, .62, 0, FZ + 2.6)
wall_x('front', -.30, 0, -8.3, 3.4, 0, H2, [kitchen_w, door], stucco); wall_x('front_in', 0, .02, -8.0, 3.2, FZ, H1, [kitchen_w, (-.62, .62, FZ, FZ + 2.6)], inner)
window(kitchen_w[0], kitchen_w[1], kitchen_w[2], kitchen_w[3], -.12, 3)
wall_y('left', -8.3, -8.0, 0, 9.3, 0, H2, [(.9, 4.0, FZ + .4, FZ + 2.75)], stucco); window(.9, 4.0, FZ + .4, FZ + 2.75, -8.15, 2, 'y')
wall_y('left_in', -8.0, -7.98, 0, 9.0, FZ, H1, [(.9, 4.0, FZ + .4, FZ + 2.75)], inner); wall_y('right', 3.2, 3.5, 0, 9.3, 0, H2, [], stucco); wall_y('right_in', 3.17, 3.2, 0, 9.0, FZ, H1, [], walnut)
for i in range(30): box('batten', 3.135, 3.17, .15 + i * .30, .175 + i * .30, FZ, H1, walnut, .003)
wall_x('back', 9.0, 9.3, -7.2, 2.9, H1 - .1, H2, [], stucco); box('back_l', -8.3, -7.2, 9.0, 9.3, 0, H2, stucco, 0); box('back_r', 2.9, 3.5, 9.0, 9.3, 0, H2, stucco, 0)
window(-7.2, 2.9, FZ, H1 - .1, 9.15, 6, skip=(3,))                         # panel 3 is the open sliding door
box('pane', -3.8, -2.2, 9.20, 9.212, FZ + .04, H1 - .14, glass, 0)
STAIR = (1.95, 3.17, 3.0, 6.9)                                              # hole over the stairs
for a in ((-8.0, STAIR[0], 0, 9.0), (STAIR[0], 3.2, 0, STAIR[2]), (STAIR[0], 3.2, STAIR[3], 9.0)): box('ceiling', a[0], a[1], a[2], a[3], H1, H2, ceil, 0)
box('cove', -7.7, 1.8, .10, .13, H1 - .03, H1, led, 0)
# upper floor: a white box that reaches out over the carport
U = (-4.2, 11.2, -1.5, 8.2); up_l, up_r = (-2.6, 2.6, H2 + .55, H3 - .5), (5.0, 9.8, H2 + .9, H3 - .7)
box('upper_floor', U[0], U[1], U[2], U[3], H2, H2 + .22, stucco, .01) if False else None
for a in ((U[0], STAIR[0], U[2], U[3]), (STAIR[0], STAIR[1] + .3, U[2], STAIR[2]), (STAIR[0], STAIR[1] + .3, STAIR[3], U[3]), (STAIR[1] + .3, U[1], U[2], U[3])): box('upper_slab', a[0] + .03, a[1] - (.03 if a[1] == U[1] else -.0), a[2] + (.03 if a[2] == U[2] else 0), a[3] - (.03 if a[3] == U[3] else 0), H2 - .012, H2 + .22, stucco if a[0] < 3 else walnut, 0)
wall_x('upper_front', U[2], U[2] + .25, U[0], U[1], H2, H3, [up_l, up_r], stucco); window(*up_l, U[2] + .16, 3); window(*up_r, U[2] + .16, 2)
wall_x('upper_back', U[3] - .25, U[3], U[0], U[1], H2, H3, [(-3.4, 3.2, H2 + .3, H3 - .4), (5.0, 10.0, H2 + .3, H3 - .4)], stucco); window(-3.4, 3.2, H2 + .3, H3 - .4, U[3] - .12, 4); window(5.0, 10.0, H2 + .3, H3 - .4, U[3] - .12, 3)
wall_y('upper_side', U[0], U[0] + .25, U[2] + .25, U[3] - .25, H2, H3, [], stucco); wall_y('upper_side', U[1] - .25, U[1], U[2] + .25, U[3] - .25, H2, H3, [], stucco)
box('roof', U[0], U[1], U[2], U[3], H3 + .001, H3 + .3, stucco, .01); [box('trim', *q, metal, .004) for q in ((U[0] - .015, U[1] + .015, U[2] - .015, U[2] + .02, H2 - .03, H2 + .05), (U[0] - .015, U[0] + .02, U[2], U[3], H2 - .03, H2 + .05), (U[1] - .02, U[1] + .015, U[2], U[3], H2 - .03, H2 + .05), (U[0] - .02, U[1] + .02, U[2] - .02, U[2] + .03, H3 + .27, H3 + .32), (U[0] - .02, U[1] + .02, U[3] - .03, U[3] + .02, H3 + .27, H3 + .32))]; box('roof_low', -8.3, U[0] - .001, -.3, 9.3, H2 + .001, H2 + .28, stucco, .01); box('trim', -8.32, U[0], -.32, -.27, H2 + .25, H2 + .30, metal, .004); box('up_inner', U[0] + 1, U[1] - 1, 3.4, 3.5, H2 + .2, H3, inner, 0)
for x in (10.7,): box('column', x, x + .35, -1.2, 5.0, 0, H2, conc, .01)
box('carport_back', 3.5, 11.0, 4.7, 5.0, 0, H2, walnut, 0)
for i in range(62): box('carport_batten', 3.55 + i * .12, 3.60 + i * .12, 4.63, 4.7, .05, H2 - .02, walnut, .004)
for x in (4.8, 6.9, 9.0): tube('spot', (x, 1.6, H2 - .03), .06, .035, bulb)
# entrance: walnut battens, door with a long steel handle, canopy light
for i in range(34):
    x = -2.55 + i * .1725
    if not -.70 < x < .62: box('slat', x, x + .085, -.36, -.30, .02, H2 - .02, walnut, .005)
box('step', -1.5, 1.5, -1.5, -.30, 0, FZ - .02, conc, .012); box('jamb', -.70, -.62, -.36, .03, 0, FZ + 2.66, metal); box('jamb', .62, .70, -.36, .03, 0, FZ + 2.66, metal); box('jamb', -.70, .70, -.36, .03, FZ + 2.6, FZ + 2.68, metal)
box('canopy_led', -1.4, 1.4, -1.42, -1.38, H2 - .02, H2 - .005, led, 0)
hinge = link(D.objects.new('door', None)); hinge.location = (-.62, -.10, 0)
for o in (box('leaf', 0, 1.235, -.035, .035, FZ + .01, FZ + 2.59, walnut, .004), box('handle', 1.08, 1.11, -.10, -.07, FZ + .5, FZ + 2.0, steel, .008), box('handle_in', 1.08, 1.11, .07, .10, FZ + .5, FZ + 2.0, steel, .008)): o.parent = hinge
# stairs: floating oak treads and a glass side
for i in range(15): box('tread', 2.02, 3.15, 3.05 + i * .265, 3.05 + i * .265 + .30, FZ + .19 * (i + 1) + .0, FZ + .19 * (i + 1) + .06, oak, .008); box('tread_led', 2.1, 3.1, 3.33 + i * .265, 3.345 + i * .265, FZ + .19 * (i + 1) - .006, FZ + .19 * (i + 1), led, 0)
bm = bmesh.new(); v = [bm.verts.new(p) for p in ((1.99, 3.0, FZ + .15), (1.99, 7.0, FZ + 2.95), (1.99, 7.0, FZ + 3.9), (1.99, 3.0, FZ + 1.15))]; bm.faces.new(v); mesh('stair_glass', bm, glass)
# kitchen: counter under the window, tall units, island with marble
box('counter', -7.9, -2.4, .05, .68, FZ + .10, FZ + .88, cab, .004); box('counter_top', -7.95, -2.35, .03, .71, FZ + .88, FZ + .92, marble, .006); box('splash', -7.95, -2.35, .02, .035, FZ + .92, FZ + 1.05, marble, 0)
for i in range(1, 8): box('gap', -7.9 + i * .6875 - .003, -7.9 + i * .6875 + .003, .676, .684, FZ + .1, FZ + .88, metal, 0)
box('tall', -2.35, -1.05, .03, .68, FZ, FZ + 2.7, walnut, .004); box('oven', -2.2, -1.62, .675, .69, FZ + 1.0, FZ + 1.6, metal, .004); box('oven_glass', -2.14, -1.68, .69, .695, FZ + 1.07, FZ + 1.48, flat('oven_glass', (.01, .01, .012), .05, 0, 1.), 0)
ISL = (-6.9, -3.7, 2.15, 3.15); box('island', ISL[0] + .05, ISL[1] - .05, ISL[2] + .03, ISL[3] - .32, FZ + .08, FZ + .87, cab, .004); box('island_top', ISL[0], ISL[1], ISL[2], ISL[3], FZ + .87, FZ + .93, marble, .008)
box('island_side', ISL[0], ISL[0] + .05, ISL[2], ISL[3], FZ, FZ + .87, marble, .004); box('island_side', ISL[1] - .05, ISL[1], ISL[2], ISL[3], FZ, FZ + .87, marble, .004)
box('sink', -5.4, -4.7, .20, .58, FZ + .905, FZ + .923, steel, .01); tube('tap', (-5.05, .13, FZ + .92), .014, .34, metal); box('tap2', -5.064, -5.036, .13, .34, FZ + 1.25, FZ + 1.275, metal, .008)
for x in (-6.3, -5.3, -4.3):
    tube('pend_wire', (x, 2.6, FZ + 1.95), .004, 1.1, metal, 8); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=.13); bmesh.ops.translate(bm, vec=(x, 2.6, FZ + 1.86), verts=bm.verts); mesh('pend_globe', bm, flat('globe', (1., .80, .55), .3, 0, 0, 3.2), smooth=True); tube('pend_cap', (x, 2.6, FZ + 1.965), .045, .06, steel)
# living room: fireplace wall, media shelf, rug, ceiling beam light
box('fire_wall', -7.98, -7.62, 5.0, 8.4, FZ, H1, marble, .006); box('fire_hole', -7.63, -7.60, 5.9, 7.5, FZ + .42, FZ + .86, flat('soot', (.006, .006, .006), .9), 0); box('fire_ledge', -7.62, -7.25, 5.0, 8.4, FZ + .20, FZ + .28, conc, .01); box('tv', -7.62, -7.585, 5.85, 7.55, FZ + 1.25, FZ + 2.2, flat('tv', (.004, .004, .005), .08, 0, 1.), .004)
box('rug', -7.0, -3.3, 4.95, 8.35, FZ, FZ + .018, rug, .006)
box('track', -5.2, -5.16, 4.6, 8.6, H1 - .05, H1 - .01, metal, 0); box('track_led', -5.195, -5.165, 4.7, 8.5, H1 - .055, H1 - .05, flat('track_led', (1, .82, .60), .5, 0, 0, 6.), 0)
for x0, x1, ph in ((-7.15, -6.2, 0), (1.95, 2.85, 1)):                     # sheer curtains, soft waves
    bm = bmesh.new(); n = 90; rows = [[bm.verts.new((x0 + (x1 - x0) * i / n, 8.86 + .045 * math.sin(i * .62 + ph) + .012 * math.sin(i * 1.7), z)) for i in range(n + 1)] for z in (FZ + .02, FZ + 1.5, H1 - .03)]
    for a, b_ in zip(rows, rows[1:]):
        for i in range(n): bm.faces.new((a[i], a[i + 1], b_[i + 1], b_[i]))
    mesh('curtain', bm, linen, smooth=True)
def cushion(name, p, size, m, rot=(0, 0, 0), puff=.35, c='props'):            # soft box: a cube pushed towards a super-ellipsoid
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=2); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=9, use_grid_fill=True)
    for v in bm.verts:
        q = v.co.copy(); e = 7.; n = (abs(q.x) ** e + abs(q.y) ** e + abs(q.z) ** e) ** (1 / e); q = q / n; d = max(abs(q.x), abs(q.y)); q.z *= 1 - puff * max(0, d - .35) ** 2; v.co = Vector((q.x * size[0] / 2, q.y * size[1] / 2, q.z * size[2] / 2))
    o = mesh(name, bm, m, c, True); o.matrix_world = Matrix.Translation(p) @ Euler(rot).to_matrix().to_4x4()
    for f in o.data.polygons: f.use_smooth = True
    return o
sx, sy = -3.55, 6.55                                                        # sofa: open to the fire, back to the hall
box('sofa_base', sx - .95, sx, sy - 1.45, sy + 1.45, FZ + .10, FZ + .26, fabric, .03, 'props'); [box('sofa_leg', x, x + .04, y, y + .04, FZ, FZ + .11, metal, 0, 'props') for x in (sx - .88, sx - .10) for y in (sy - 1.38, sy + 1.34)]
for i in range(3): cushion('seat', (sx - .53, sy - .93 + .93 * i, FZ + .36), (.90, .93, .24), fabric, puff=.12); cushion('back', (sx - .15, sy - .93 + .93 * i, FZ + .62), (.26, .91, .50), fabric, (0, .16, 0), .1)
for y in (sy - 1.55, sy + 1.55): cushion('arm', (sx - .48, y, FZ + .36), (.98, .22, .52), fabric, puff=.05)
cushion('pillow', (sx - .36, sy - 1.10, FZ + .66), (.17, .50, .46), fabric2, (.1, -.32, .15), .9); cushion('pillow', (sx - .40, sy + 1.12, FZ + .66), (.17, .50, .46), plaster('rust', (.42, .13, .05), .95, .003), (-.1, -.35, -.2), .9); cushion('pillow', (sx - .47, sy + .82, FZ + .62), (.15, .42, .40), linen if False else rug, (.05, -.4, -.1), .9)
box('dtable', -.55, 1.55, 6.95, 7.95, FZ + .71, FZ + .755, oak, .012, 'props')
for x in (-.30, 1.24): box('dleg', x, x + .06, 7.10, 7.80, FZ, FZ + .71, metal, .006, 'props')
def seat(x, y, r, h=.46, back=True):
    M = Matrix.Translation((x, y, FZ)) @ Euler((0, 0, math.radians(r))).to_matrix().to_4x4(); new = [cushion('cs', (0, 0, h), (.48, .46, .11), fabric2 if back else fabric, puff=.2)]
    if back: new += [cushion('cb', (0, .235, h + .27), (.46, .09, .36), fabric2, (-.14, 0, 0), .2)]
    else: new += [cushion('cb', (0, .20, h + .13), (.44, .07, .18), fabric, (-.1, 0, 0), .2), box('foot', -.17, .17, -.17, -.155, .22, .235, metal, 0, 'props')]
    for a, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1)): t_ = tube('cl', (0, 0, 0), .011, h - .03, metal, 12, 'props'); t_.matrix_world = Matrix.Translation((a * .17, b_ * .16, 0)); new.append(t_)
    for o in new: o.matrix_world = M @ o.matrix_world
for x, y, r in ((-.02, 6.78, 180), (1.02, 6.78, 180), (-.02, 8.12, 0), (1.02, 8.12, 0)): seat(x, y, r)
for x in (-6.25, -5.3, -4.35): seat(x, 3.42, 0, .68, False)
tube('dl_wire', (.5, 7.45, FZ + 1.75), .004, 1.2, metal, 8); tube('dl', (.5, 7.45, FZ + 1.58), .26, .20, metal, 48, r2=.09); tube('dl_in', (.5, 7.45, FZ + 1.575), .235, .008, bulb, 48)
box('art', 3.10, 3.135, 1.0, 2.35, FZ + 1.0, FZ + 2.3, metal, .004); box('art_in', 3.094, 3.102, 1.03, 2.32, FZ + 1.03, FZ + 2.27, plaster('canvas', (.70, .64, .55), .9, .002), 0); tube('art_dot', (0, 0, 0), .30, .004, plaster('sunspot', (.55, .19, .07), .9, .002), 64).matrix_world = Matrix.Translation((3.094, 1.62, FZ + 1.72)) @ Euler((0, -math.pi / 2, 0)).to_matrix().to_4x4()
# upstairs: curtains and a lit wall behind the windows
for x0, x1, y in ((-2.5, -1.5, -1.05), (1.7, 2.5, -1.05), (5.1, 6.0, -1.05), (8.9, 9.7, -1.05), (-3.3, -2.3, 7.8), (2.2, 3.1, 7.8), (5.1, 6.0, 7.8), (9.0, 9.9, 7.8)):
    bm = bmesh.new(); rows = [[bm.verts.new((x0 + (x1 - x0) * i / 70, y + .04 * math.sin(i * .7), z)) for i in range(71)] for z in (H2 + .24, H3 - .05)]
    for i in range(70): bm.faces.new((rows[0][i], rows[0][i + 1], rows[1][i + 1], rows[1][i]))
    mesh('curtain_up', bm, linen, smooth=True)
# flames: thin sheets with a moving noise
fm, t, b = base('flame'); co = t.nodes.new('ShaderNodeTexCoord'); mp = t.nodes.new('ShaderNodeMapping'); mp.name = 'flame_map'; mp.inputs['Scale'].default_value = (4, 5, 2.4); no = t.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 2.2; no.inputs['Detail'].default_value = 3
sp = t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(co.outputs['Object'], mp.inputs[0]); t.links.new(mp.outputs[0], no.inputs['Vector']); t.links.new(co.outputs['Object'], sp.inputs[0])
hgt = _m(t, 'DIVIDE', _m(t, 'SUBTRACT', sp.outputs[2], FZ + .45), .34); f = _m(t, 'SUBTRACT', _m(t, 'MULTIPLY', no.outputs[0], 1.75), _m(t, 'ADD', hgt, .32)); f = _m(t, 'MINIMUM', _m(t, 'MAXIMUM', _m(t, 'MULTIPLY', f, 5.), 0.), 1.)
em = t.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (1., .30, .05, 1); em.inputs[1].default_value = 16; tp = t.nodes.new('ShaderNodeBsdfTransparent'); mx = t.nodes.new('ShaderNodeMixShader'); t.links.new(f, mx.inputs[0]); t.links.new(tp.outputs[0], mx.inputs[1]); t.links.new(em.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL').inputs['Surface'])
for i, x in enumerate((-7.585, -7.55, -7.515)):
    bm = bmesh.new(); bm.faces.new([bm.verts.new(p) for p in ((x, 5.98, FZ + .45), (x, 7.42, FZ + .45), (x, 7.42, FZ + .84), (x, 5.98, FZ + .84))]); mesh('flame', bm, fm)
box('burner', -7.61, -7.48, 5.95, 7.45, FZ + .42, FZ + .45, metal, .004)

# ---------- garden, drive, pool
box('street', -40, 40, -26, -14.2, -.10, -.03, road, 0); box('kerb', -40, 40, -14.2, -14.0, -.1, .06, conc, .01); box('lawn', -30, 1.55 - 3.2, -14, 11.5, -.2, .0, lawn, 0)
box('drive', 2.6, 11.4, -14, 5, -.2, .025, drive, 0); box('lawn_mid', 1.35, 2.6, -14, -.3, -.2, .0, lawn, 0); box('lawn_r', 11.4, 30, -14, 30, -.2, .0, lawn, 0); box('path', -1.65, 1.35, -14, -1.5, -.2, .02, drive, 0)
box('path2', 1.35, 2.6, -4.2, -2.2, -.2, .02, drive, 0)
P = (-7.5, 3.2, 12.4, 18.6); W = .02
for a in ((-11, P[0], 9.3, 21), (P[1], 8, 9.3, 21), (P[0], P[1], 9.3, P[2]), (P[0], P[1], P[3], 21)): box('terrace', *a, -.2, .10, deck if a[2] == 9.3 and a[3] == P[2] else conc, .0)
box('back_lawn', -30, -11, 11.5, 30, -.2, 0, lawn, 0); box('back_lawn', 8, 11.4, 5, 30, -.2, 0, lawn, 0); box('back_lawn', -11, 8, 21, 30, -.2, 0, lawn, 0)
box('pool_floor', *P, -1.5, -1.4, tile, 0); box('pool_w', P[0], P[1], P[2] - .02, P[2] + .02, -1.4, .10, tile, 0); box('pool_w', P[0], P[1], P[3] - .02, P[3] + .02, -1.4, .10, tile, 0); box('pool_w', P[0] - .02, P[0] + .02, P[2], P[3], -1.4, .10, tile, 0); box('pool_w', P[1] - .02, P[1] + .02, P[2], P[3], -1.4, .10, tile, 0)
wm, t, gl, dot = pane('water', (.62, .90, .95), .03); co = t.nodes.new('ShaderNodeTexCoord'); hs = []                         # ripples: three travelling noise layers
for k, (sc_, amp) in enumerate(((1.3, 1.), (3.1, .45), (8., .16))):
    n = t.nodes.new('ShaderNodeTexNoise'); n.noise_dimensions = '4D'; n.name = f'ripple{k}'; n.inputs['Scale'].default_value = sc_; n.inputs['Detail'].default_value = 1.5; t.links.new(co.outputs['Object'], n.inputs['Vector']); hs.append(_m(t, 'MULTIPLY', n.outputs[0], amp))
bp = t.nodes.new('ShaderNodeBump'); bp.inputs['Distance'].default_value = .06; t.links.new(_m(t, 'ADD', _m(t, 'ADD', hs[0], hs[1]), hs[2]), bp.inputs['Height']); t.links.new(bp.outputs[0], gl.inputs['Normal']); t.links.new(bp.outputs[0], dot.inputs[0])
bm = bmesh.new(); bm.faces.new([bm.verts.new(p) for p in ((P[0], P[2], W), (P[1], P[2], W), (P[1], P[3], W), (P[0], P[3], W))]); mesh('water', bm, wm)
t = tile.node_tree; b = t.nodes['Principled BSDF']; co = t.nodes.new('ShaderNodeTexCoord'); rid = []                     # light net on the floor: ridges of two moving noises
for k, (sc_, ds) in enumerate(((1.15, 1.3), (1.75, 1.0))):
    n = t.nodes.new('ShaderNodeTexNoise'); n.noise_dimensions = '4D'; n.name = f'caustic{k}'; n.inputs['Scale'].default_value = sc_; n.inputs['Detail'].default_value = .6; n.inputs['Distortion'].default_value = ds; t.links.new(co.outputs['Object'], n.inputs['Vector'])
    rid.append(_m(t, 'POWER', _m(t, 'MAXIMUM', _m(t, 'SUBTRACT', 1., _m(t, 'MULTIPLY', _m(t, 'ABSOLUTE', _m(t, 'SUBTRACT', n.outputs[0], .5)), 5.5)), 0.), 3.5))
t.links.new(_m(t, 'MULTIPLY', _m(t, 'ADD', _m(t, 'MULTIPLY', rid[0], .7), _m(t, 'MULTIPLY', rid[1], .5)), .26), b.inputs['Emission Strength']); b.inputs['Emission Color'].default_value = (.55, .95, 1., 1)
for a in ((-14, -13.7, -14, 30), (15, 15.3, -14, 30)): box('fence', *a, 0, 2.5, stucco, .01)
box('fence', -14, 15, 28, 28.3, 0, 2.2, stucco, .01); box('fence_front', -14, -3.4, -13.9, -13.65, 0, 1.0, stucco, .01)
for y in (13.4, 16.2):                                                     # two loungers by the pool
    box('lounger', 4.5, 6.4, y, y + .7, .32, .38, oak, .01); box('cushion', 4.6, 5.9, y + .03, y + .67, .38, .48, linen if False else white, .04); q = box('back', 0, .75, 0, .64, 0, .10, white, .04); q.matrix_world = Matrix.Translation((5.85, y + .03, .42)) @ Euler((0, -.75, 0)).to_matrix().to_4x4()
    for x in (4.65, 6.2): box('leg', x, x + .05, y + .05, y + .65, .10, .33, metal, 0)

# ---------- Poly Haven models as instances
lib = {}
def leafy(m):                                                              # light through the leaves
    t = m.node_tree; b = next((n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'), None); o = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL')
    if not b or not b.inputs['Alpha'].is_linked or not b.inputs['Base Color'].is_linked: return
    c = b.inputs['Base Color'].links[0].from_socket; al = b.inputs['Alpha'].links[0].from_socket; tl = t.nodes.new('ShaderNodeBsdfTranslucent'); g = t.nodes.new('ShaderNodeHueSaturation'); g.inputs['Value'].default_value = 1.9; g.inputs['Hue'].default_value = .485; t.links.new(c, g.inputs['Color']); t.links.new(g.outputs[0], tl.inputs[0])
    m1, m2, tp = t.nodes.new('ShaderNodeMixShader'), t.nodes.new('ShaderNodeMixShader'), t.nodes.new('ShaderNodeBsdfTransparent'); m1.inputs[0].default_value = .42
    for l in list(b.inputs['Alpha'].links): t.links.remove(l)
    t.links.new(b.outputs[0], m1.inputs[1]); t.links.new(tl.outputs[0], m1.inputs[2]); t.links.new(al, m2.inputs[0]); t.links.new(tp.outputs[0], m2.inputs[1]); t.links.new(m1.outputs[0], m2.inputs[2]); t.links.new(m2.outputs[0], o.inputs['Surface'])
def asset(name, x, y, z=FZ, rot=0., s=1., only=None):
    if only is not None:
        if name not in lib: asset(name, 0, 0, -30)
        key = (name, only)
        if key not in lib:
            c = D.collections.new(f'a_{name}_{only}'); lib[key] = c
            for o in lib[name].objects:
                if o.type == 'MESH' and only in o.name: n = o.copy(); n.parent = None; M = o.matrix_world.copy(); M.translation = (0, 0, 0); n.matrix_world = M; c.objects.link(n)
            assert len(c.objects), (name, only, [o.name for o in lib[name].objects])
        e = D.objects.new('i_' + name, None); e.instance_type = 'COLLECTION'; e.instance_collection = lib[key]; e.location = (x, y, z); e.rotation_euler.z = math.radians(rot); e.scale = (s,) * 3; return link(e, 'props')
    if name not in lib:
        before = set(D.objects); mats = set(D.materials); bpy.ops.import_scene.gltf(filepath=f'{A}m/{name}/{name}.gltf'); new = [o for o in D.objects if o not in before]; c = D.collections.new('a_' + name); lib[name] = c
        for m in set(D.materials) - mats: leafy(m)
        for o in new:
            for k in list(o.users_collection): k.objects.unlink(o)
            c.objects.link(o)
        bpy.context.view_layer.update(); P_ = [o.matrix_world @ Vector(q) for o in new if o.type == 'MESH' for q in o.bound_box]; lo = [min(p[i] for p in P_) for i in range(3)]; hi = [max(p[i] for p in P_) for i in range(3)]; c['lo'], c['hi'] = lo, hi
        print('ASSET', name, 'size', [round(b_ - a_, 2) for a_, b_ in zip(lo, hi)], 'low', round(lo[2], 2), 'faces', sum(len(o.data.polygons) for o in new if o.type == 'MESH'), flush=True)
    e = D.objects.new('i_' + name, None); e.instance_type = 'COLLECTION'; e.instance_collection = lib[name]; e.location = (x, y, z); e.rotation_euler.z = math.radians(rot); e.scale = (s,) * 3; return link(e, 'props')
asset('modern_arm_chair_01', -5.55, 8.02, rot=205); asset('modern_coffee_table_01', -5.45, 6.55, z=FZ + .018); asset('ceramic_vase_03', -5.45, 6.85, z=FZ + .41); asset('potted_plant_04', -5.42, 6.2, z=FZ + .41, s=.8)
asset('ceramic_vase_01', -6.45, 2.5, z=FZ + .93); asset('carved_wooden_plate', -4.2, 2.55, z=FZ + .93, s=1.2); [asset('lemon', -4.2 + .06 * math.cos(a), 2.55 + .06 * math.sin(a), z=FZ + .985, rot=a * 50) for a in (0, 2.1, 4.2)]
def pot(x, y, kind, s, r=.21, h=.40, z=FZ):
    tube('pot', (x, y, z), r * .82, h, conc, 48, 'props', r); tube('soil', (x, y, z + h - .03), r * .9, .035, flat('soil', (.03, .02, .014), .95) if 'soil' not in D.materials else D.materials['soil'], 32, 'props'); asset('pachira_aquatica_01', x, y, z + h - .02, x * 90, s, '_' + kind)
pot(-7.5, 4.5, 'b', 1.); pot(2.45, 8.35, 'c', 1.05); pot(1.55, .75, 'a', .9); asset('ceramic_vase_02', .5, 7.45, z=FZ + .755); asset('book_encyclopedia_set_01', -7.42, 8.0, z=FZ + .28, rot=90)
for x, y, k, s, z in ((-13.0, .4, 1, 1.5, 0), (-7.2, -7.4, 2, 1.25, 0), (13.3, -6.5, 1, 1.3, 0), (13.2, 9.5, 2, 1.7, 0), (-11.8, 17, 1, 1.6, 0), (-7.0, 25.2, 3, 1.6, 0), (3.4, 25.4, 1, 1.5, 0), (10.8, 23, 2, 1.8, 0), (-17.5, 7, 3, 1.8, 0), (-1.6, 25.8, 2, 1.7, 0)):
    asset({1: 'island_tree_01', 2: 'island_tree_02', 3: 'tree_small_02'}[k], x, y, z=z, rot=x * 53, s=s)
F4 = 'abcd'
for i in range(46): asset('fern_02', random.uniform(-7.9, -1.85), random.uniform(-1.25, -.55), z=0, rot=random.uniform(0, 360), s=random.uniform(.9, 1.5), only='fern_02_' + random.choice(F4))
for i in range(26): asset('fern_02', random.uniform(1.6, 2.35), random.choice((random.uniform(-1.4, -.5), random.uniform(-8.5, -4.6))), z=0, rot=random.uniform(0, 360), s=random.uniform(.8, 1.2), only='fern_02_' + random.choice(F4))
for i in range(420):                                                       # hedge along the back and side walls
    k = random.random(); x, y = (random.uniform(-13.4, 14.6), random.uniform(26.6, 27.8)) if k < .62 else (random.uniform(-13.5, -12.6), random.uniform(0, 27)) if k < .82 else (random.uniform(13.9, 14.8), random.uniform(5, 27))
    asset('calathea_orbifolia_01', x, y, z=random.uniform(-.1, 1.5), rot=random.uniform(0, 360), s=random.uniform(1.6, 2.6), only='calathea_orbifolia_01_' + random.choice('abcde'))
[asset('planter_box_01', x, y, z=.10, rot=r) for x, y, r in ((-8.6, 11.6, 0), (6.9, 10.2, 90))]; [asset('calathea_orbifolia_01', x, y, z=.42, rot=x * 40, s=1.1, only='calathea_orbifolia_01_a') for x, y in ((-8.6, 11.6), (6.9, 10.2))]
G3 = ('large_a', 'large_b', 'large_c', 'mid_a', 'mid_b', 'mid_c')
for i in range(2600):                                                      # grass where the camera passes
    k = random.random(); x, y = (random.uniform(-10.5, -1.75), random.uniform(-13.5, -1.4)) if k < .74 else (random.uniform(1.45, 2.5), random.choice((random.uniform(-13.7, -4.4), random.uniform(-2.0, -.4)))) if k < .86 else (random.uniform(11.55, 14.5), random.uniform(-13.8, 4))
    asset('grass_medium_01', x, y, z=-.01, rot=random.uniform(0, 360), s=random.uniform(.32, .6), only='01_' + random.choice(G3))

# ---------- the car
with D.libraries.load(HERE + '/car.blend') as (src, dst): dst.objects = [n for n in src.objects if n not in ('s', 'c', 'Plane')]
for o in dst.objects: link(o, 'car')
car = D.objects['GT3']; car.location = (6.2, -6.8, .025); car.rotation_euler.z = math.radians(-12)
for k in ('FL', 'FR'): D.objects['hub_' + k].rotation_euler.z = D.objects['brake_' + k].rotation_euler.z = math.radians(6)

w = D.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; env = nt.nodes.new('ShaderNodeTexEnvironment'); env.name = 'sky'; env.image = D.images.load(A + 'h/kloofendal_43d_clear_puresky.hdr'); mp = nt.nodes.new('ShaderNodeMapping'); mp.name = 'sky_map'; tc = nt.nodes.new('ShaderNodeTexCoord')
nt.links.new(tc.outputs['Generated'], mp.inputs[0]); nt.links.new(mp.outputs[0], env.inputs[0]); nt.links.new(env.outputs[0], nt.nodes['Background'].inputs[0])
bpy.ops.wm.save_as_mainfile(filepath=OUT); print('SAVED', len(D.objects), 'objects')
