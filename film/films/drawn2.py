"""The second four sentences nobody chose (python3 tools/draw.py 4 --seed 741260206), made as they came out:
  --take bear       a teddy bear, for sale, on a rooftop, in studio light, taken by a cheap phone from 2010
  --take aircon     an air conditioner, wet, on a bus seat, in the rain, taken by a museum, for its catalogue
  --take ladybug    a ladybug, frozen, on a restaurant table, in the blue light of a screen, taken by an instant camera
  --take flamingo   a flamingo, half unpacked, in a field, in the blue light of a screen, taken by a good modern phone"""
import math, os
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix, noise
import breakfast as B
from drawn import put, meshes, words, ruler, noisy

FILM = dict(size=(2400, 1600), fps=24, seconds=1 / 24)
TAKES = dict(bear=dict(size=(2048, 1536)), aircon=dict(size=(3000, 2250)), ladybug=dict(size=(2000, 2000)), flamingo=dict(size=(3024, 2268)))
FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '.cache', 'fonts')


def hand(o, name='Caveat', bold=.0):
    """Puts words() into somebody's handwriting (python ui/type.py "Caveat" fetches it)."""
    p = os.path.join(FONTS, name + '.ttf')
    if os.path.exists(p): o.data.font = bpy.data.fonts.load(p, check_existing=True)
    else: print('no', name, 'here: python ui/type.py', repr(name), flush=True)
    o.data.offset = bold; return o


def image(name, a, metres, rough=.8, bump=None):
    """A surface from numbers: a (h, w, 3) picture, 0 to 1, one tile `metres` wide, laid on from each side."""
    h, w = a.shape[:2]; i = bpy.data.images.new(name, w, h); i.pixels.foreach_set(np.dstack([np.power(np.clip(a, 0, 1), 1 / 2.2), np.ones((h, w))]).astype(np.float32).ravel()); i.pack(); import bpy as _; m = bpy.data.materials.new(name); m.use_nodes = True; t, b, n, l = B.nodes(m); c = n('ShaderNodeTexCoord'); p = n('ShaderNodeMapping'); p.inputs['Scale'].default_value = (1 / metres,) * 3; l(c.outputs['Object'], p.inputs[0]); x = n('ShaderNodeTexImage'); x.image, x.projection, x.projection_blend = i, 'BOX', .2; l(p.outputs[0], x.inputs[0]); l(x.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; return m


def drops(film, things, n, size=(.0008, .0040), seed=1, lean=.35, every=0.0):
    """Water that has landed and stayed: flattened beads, a few big and very many small, on whatever faces up, and some that hang on the sides."""
    g = np.random.default_rng(seed); water = film.paint((1, 1, 1), .02, name='water'); b = B.nodes(water)[1]; b.inputs['Transmission Weight'].default_value, b.inputs['IOR'].default_value = 1, 1.333; kinds = []
    for k in range(6):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1); q = Vector(g.uniform(0, 40, 3)); V = []
        for v in bm.verts: f = 1 + .22 * noise.noise(v.co * 1.1 + q); V.append((v.co.x * f, v.co.y * f, max(v.co.z, -.12) * .55))
        kinds.append((np.array(V), np.array([[v.index for v in f.verts] for f in bm.faces]))); bm.free()
    T = []
    for o in things: o.data.calc_loop_triangles(); T.append(film._points(o)[np.array([t.vertices for t in o.data.loop_triangles])])
    T = np.concatenate(T); c = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ar = np.linalg.norm(c, axis=1); N = c / np.maximum(ar, 1e-12)[:, None]; p = ar * (np.clip(N[:, 2], 0, 1) + lean * (np.abs(N[:, 2]) < .5) + every); pick = g.choice(len(T), n, p=p / p.sum()); w = g.dirichlet((1, 1, 1), n); P = (T[pick] * w[..., None]).sum(1); lo, hi = size
    VV, FF, at = [], [], 0  # (one mesh of them all: as separate things, a few thousand drops take minutes to set down)
    for q, nn in zip(P, N[pick]):
        s = lo + (hi - lo) * g.random() ** 5; R = np.array(Vector(nn).to_track_quat('Z', 'Y').to_matrix()); V, F = kinds[g.integers(6)]; V = (V * [s, s * (1.35 if abs(nn[2]) < .5 else 1), s]) @ R.T + q; VV.append(V); FF.append(F + at); at += len(V)
    V, F = np.concatenate(VV), np.concatenate(FF); me = bpy.data.meshes.new('drops'); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 3)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.materials.append(water); return film.add(bpy.data.objects.new('drops', me))


def dusk_sign(film, lines, at, rot, size=(.42, .30), card=(.42, .29, .17)):
    k = film.group('sign', at, 0, (0, 0)); k.rotation_euler = tuple(math.radians(v) for v in rot); m = noisy(film.paint(card, .85, name='cardboard'), .0006, 180, 4); film.box((*size, .004), (0, 0, 0), (0, 0, 0), m, bevel=.0008, parent=k); ink = film.paint((.010, .010, .014), .5, name='marker')
    for t, sz, x, y, a in lines: w = hand(words(film, t, sz, (0, 0, 0), (0, 0, 0), ink, 'CENTER'), bold=.0009); w.parent = k; w.location, w.rotation_euler = (x, y, .00206), (0, 0, math.radians(a))
    return k


# ---------------------------------------------------------------- 1. he borrowed the lights, but not the camera
def bear(film):
    film.photo(samples=40, camera='cheap'); film.sky('rooftop_night', '8k', lux=8, turn=150, seen=1.2, cap=4)
    roof, _ = film.slab('tarred_gravel', (9, 9), at=(0, 2.0, 0), thick=.1, tile=1.6, deep=.010, step=.018, bump=1.0); film.weather([roof], dust=.2, specks=.4, scuffs=.2, chips=0); wall = film.material('plastered_wall_04', 1.8, '4k', dark=.8); film.box((9, .22, .62), (0, 3.1, .31), (0, 0, 0), wall, bevel=.01); film.box((9, .30, .05), (0, 3.1, .645), (0, 0, 0), film.paint((.42, .42, .40), .6), bevel=.006); film.set_down()
    a = put(film, 'exterior_aircon_unit', (1.55, 2.45, -.004), turn=-10, res='2k', wear=dict(dust=.5, specks=.6, scuffs=.5, chips=.2)); film.set_down()
    t = film.outside('6d523d60eaf14b4097bcc953db69f8d2', (0, .35, film.under(0, .35) - .004), turn=262, size=.86); film.weather(t, dust=.12, specks=.2, scuffs=.1, chips=0, soft=.5); film.set_down()
    dusk_sign(film, (('TEDDY', .125, -.01, .070, 3), ('£4 ono', .105, .015, -.022, 1), ('(chair not incl.)', .062, .0, -.100, -1)), (.47, -.16, film.under(.47, -.16) + .140), (72, 3, -9))
    metal, cloth = film.paint((.03, .03, .032), .35, .8, name='stand'), film.paint((.012, .012, .013), .8, name='softbox')
    def box(at, aim, w, h, dim):
        at, aim = Vector(at), Vector(aim); film.softbox(at, aim, (w, h), dim=dim, color='led'); q = (aim - at).to_track_quat('-Z', 'Y'); k = film.group('box', at); k.rotation_mode = 'QUATERNION'; k.rotation_quaternion = q; back = .34; V = [(sx * w / 2, sy * h / 2, .012) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [(sx * .07, sy * .07, back) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; film.mesh('softbox', V, [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)] + [(7, 6, 5, 4)], cloth, parent=k); film.mesh('face', [(sx * w / 2, sy * h / 2, .006) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)], film.paint((.8, .8, .8), .6, glow=((1, .62, .34), 8 * dim / (math.pi * w * h) * 1.6), name='face'), parent=k).visible_diffuse = False
        p = at + q @ Vector((0, 0, back - .06)); film.tube([(p.x, p.y, 0), tuple(p)], .014, metal, sides=16); [film.tube([(p.x, p.y, .42), (p.x + .46 * math.cos(c), p.y + .46 * math.sin(c), .012)], .009, metal, sides=12) for c in (.4, 2.5, 4.6)]
    box((-1.15, .05, 1.25), (0, .35, .45), .62, .82, 3.2); box((1.42, .75, 1.30), (0, .35, .45), .42, .56, 1.1)
    film.tube(B.curve([(-1.2, .3, .006), (-.7, .9, .006), (-.2, 1.5, .006), (.6, 1.7, .006), (1.2, 1.1, .006), (1.45, 1.0, .006)], 12), .0045, cloth, sides=10)
    film.camera([(0, (.16, -1.72, 1.02), (.10, .55, .56))], focus=(0, .3, .5), roll=-3.4)


# ---------------------------------------------------------------- 2. nobody asked how it got on the bus
def aircon(film):
    film.photo(samples=36, camera='studio', card=6200, ev=.35); film.sky('urban_street_03', '8k', lux=520, turn=95, seen=1.0)
    g = np.random.default_rng(4); n = 1024; Y, X = np.mgrid[0:n, 0:n]; A = np.zeros((n, n, 3)) + [.012, .030, .115]
    for c, k in (((.55, .045, .03), 98), ((.70, .42, .03), 78), ((.05, .30, .42), 90)):
        for _ in range(k):
            x, y, L, a, w = g.uniform(0, n), g.uniform(0, n), g.uniform(19, 45), g.uniform(0, 3.14), g.uniform(3, 5.6)
            for ox in (-n, 0, n) if min(x, n - x) < 70 else (0,):
                for oy in (-n, 0, n) if min(y, n - y) < 70 else (0,): u, v = (X - x - ox) * math.cos(a) + (Y - y - oy) * math.sin(a), -(X - x - ox) * math.sin(a) + (Y - y - oy) * math.cos(a); A[(np.abs(u) < L / 2) & (np.abs(v) < w * (1 - .8 * np.abs(u) / L))] = c
    pile = 1 - .22 * g.random((n, n)); cloth = image('moquette', A * pile[..., None], .62, .92); t, b, n_, l = B.nodes(cloth); b.inputs['Sheen Weight'].default_value = .18; x = n_('ShaderNodeTexNoise'); x.inputs['Scale'].default_value = 1100; c = n_('ShaderNodeTexCoord'); l(c.outputs['Object'], x.inputs[0]); p = n_('ShaderNodeBump'); p.inputs['Strength'].default_value, p.inputs['Distance'].default_value = .7, .001; l(x.outputs[0], p.inputs['Height']); l(p.outputs[0], b.inputs['Normal'])
    grey, dark, yellow, wall = noisy(film.paint((.20, .21, .22), .5, name='shell'), .0003, 700), film.paint((.03, .032, .035), .55, name='rubber'), film.paint((.78, .50, .02), .28, name='rail'), noisy(film.paint((.52, .52, .50), .45, name='panel'), .0003, 500)
    def cushion(size, at, rot, puff):
        o = film.box(size, at, rot, cloth, bevel=.035, name='cushion'); m = o.modifiers.new('fine', 'SUBSURF'); m.subdivision_type = 'SIMPLE'; m.levels = m.render_levels = 4; bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me
        for v in me.vertices: a, b_ = v.co.x / size[0] * 2, v.co.y / size[1] * 2; v.co.z += (puff * max(0, 1 - a * a) ** .5 * max(0, 1 - b_ * b_) ** .5 + .004 * noise.noise(v.co * 6)) * (1 if v.co.z > 0 else 0)
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); return o
    S = [cushion((.94, .46, .11), (0, 0, .43), (3, 0, 0), .018), cushion((.94, .10, .62), (0, .265, .80), (-9, 0, 0), 0)]; film.box((1.0, .035, .78), (0, .345, .80), (-9, 0, 0), grey, bevel=.012); film.box((.98, .48, .05), (0, .0, .355), (3, 0, 0), grey, bevel=.012); [film.box((.045, .40, .33), (x, .05, .165), (0, 0, 0), dark, bevel=.01) for x in (-.36, .36)]
    film.tube(B.curve([(-.50, .38, .55), (-.505, .39, .95), (-.505, .385, 1.21), (-.47, .385, 1.255), (.47, .385, 1.255), (.505, .385, 1.21), (.505, .39, .95), (.50, .38, .55)], 14), .0165, yellow, sides=28); film.tube([(-.62, -.42, 0), (-.62, -.42, 2.3)], .0175, yellow, sides=28)
    film.box((3.4, 2.4, .02), (0, -.2, -.01), (0, 0, 0), noisy(film.paint((.075, .08, .085), .45, name='floor'), .0008, 260), bevel=0); film.box((3.4, .05, .92), (0, .66, .46), (0, 0, 0), wall, bevel=.004); film.box((3.4, .05, .7), (0, .66, 2.05), (0, 0, 0), wall, bevel=.004); film.box((.10, .06, .90), (-1.22, .655, 1.31), (0, 0, 0), dark, bevel=.01); film.box((.10, .06, .90), (1.22, .655, 1.31), (0, 0, 0), dark, bevel=.01); [film.box((2.36, .04, .03), (0, .65, z), (0, 0, 0), dark, bevel=.006) for z in (.925, 1.695)]
    pane = film.paint((1, 1, 1), .0, name='pane'); B.nodes(pane)[1].inputs['Transmission Weight'].default_value = 1; B.nodes(pane)[1].inputs['IOR'].default_value = 1.02; gl = film.mesh('pane', [(-1.2, .648, .94), (1.2, .648, .94), (1.2, .648, 1.68), (-1.2, .648, 1.68)], [(0, 1, 2, 3)], pane); film.set_down(); drops(film, [gl], 5200, (.0009, .0052), 3, 0, 1.0)
    w = film.paint((1, 1, 1), .02, name='run'); B.nodes(w)[1].inputs['Transmission Weight'].default_value, B.nodes(w)[1].inputs['IOR'].default_value = 1, 1.333
    for _ in range(46): x, z, L = g.uniform(-1.15, 1.15), g.uniform(1.15, 1.67), g.uniform(.05, .42); k = 18; o = film.tube([(x + .006 * noise.noise(Vector((x * 9, z - L * i / k, 0)) * 14), .646, max(.95, z - L * i / k)) for i in range(k + 1)], .0021, w, sides=10, name='run')
    unit = put(film, 'exterior_aircon_unit', (0, 0, 0), turn=3, res='4k', only='unit_rusted', wear=dict(dust=.15, specks=.5, scuffs=.6, chips=.2))
    for q in unit:  # its pipe stayed behind on the wall
        H_ = film._points(q); lo_, wide_ = H_[:, 2].min(), np.ptp(H_[:, 0]); bm = bmesh.new(); bm.from_mesh(q.data); bm.verts.ensure_lookup_table(); left = set(bm.verts); gone = []
        while left:
            todo = [left.pop()]; part = list(todo)
            while todo:
                for e in todo.pop().link_edges:
                    for v in e.verts:
                        if v in left: left.discard(v); todo.append(v); part.append(v)
            W_ = H_[[v.index for v in part]]
            if W_[:, 2].min() < lo_ + .30 and np.ptp(W_[:, 0]) < .25 * wide_: gone += part
        bmesh.ops.delete(bm, geom=gone, context='VERTS'); bm.to_mesh(q.data); bm.free()
    P = np.concatenate([film._points(q) for q in unit]); r = unit[0]
    while r.parent: r = r.parent
    r.location = (.0, -.01, film.under(0, -.05) - P[:, 2].min() - .006); bpy.context.view_layer.update(); film.set_down()
    for q in unit:  # wet metal shines, and water that has come down it leaves tracks
        for m in q.data.materials: r_ = B.nodes(m)[1].inputs['Roughness']; k = B.nodes(m)[2]('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.inputs[0].default_value, k.inputs[1].default_value = r_.default_value, .38; [B.nodes(m)[3](x_.from_socket, k.inputs[0]) for x_ in r_.links]; B.nodes(m)[3](k.outputs[0], r_)
    drops(film, unit, 7000, (.0010, .0062), 5, .8); U = np.concatenate([film._points(q) for q in unit]); face = float(np.percentile(U[:, 1], 1.5))
    for _ in range(38): x, z = g.uniform(U[:, 0].min() + .02, U[:, 0].max() - .02), g.uniform(U[:, 2].min() + .30, U[:, 2].max() - .02); L = g.uniform(.08, .40); film.tube([(x + .005 * noise.noise(Vector((x * 11, z - L * i / 16, 0)) * 16), face - .0005, max(U[:, 2].min() + .10, z - L * i / 16)) for i in range(17)], .0019, w, sides=10, name='track')
    for x in np.linspace(U[:, 0].min() + .05, U[:, 0].max() - .05, 9): o = film.tube([(x + g.normal(0, .02), face + .012, U[:, 2].min() + .098 - q_) for q_ in (0, .004, .0085)], .0024, w, sides=12, name='drip')
    t, b, n_, l = B.nodes(cloth); wet = n_('ShaderNodeNewGeometry'); v_ = n_('ShaderNodeVectorMath'); v_.operation = 'MULTIPLY'; v_.inputs[1].default_value = (1, 1.5, 1.2); l(wet.outputs['Position'], v_.inputs[0]); d_ = n_('ShaderNodeVectorMath'); d_.operation = 'DISTANCE'; l(v_.outputs[0], d_.inputs[0]); d_.inputs[1].default_value = (.02, -.09, .56); ns = n_('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value, ns.inputs['Detail'].default_value = 9, 5; l(wet.outputs['Position'], ns.inputs[0]); ad = n_('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; l(ns.outputs[0], ad.inputs[0]); ad.inputs[1].default_value = .34; l(d_.outputs['Value'], ad.inputs[2]); mr = n_('ShaderNodeMapRange'); l(ad.outputs[0], mr.inputs[0]); mr.inputs[1].default_value, mr.inputs[2].default_value, mr.inputs[3].default_value, mr.inputs[4].default_value = .555, .60, 1, 0
    old = b.inputs['Base Color'].links[0].from_socket; mx = n_('ShaderNodeMix'); mx.data_type, mx.blend_type = 'RGBA', 'MULTIPLY'; l(mr.outputs[0], mx.inputs[0]); l(old, mx.inputs[6]); mx.inputs[7].default_value = (.30, .30, .34, 1); l(mx.outputs[2], b.inputs['Base Color']); rr = n_('ShaderNodeMapRange'); l(mr.outputs[0], rr.inputs[0]); rr.inputs[3].default_value, rr.inputs[4].default_value = .92, .42; l(rr.outputs[0], b.inputs['Roughness']); drops(film, [S[0]], 700, (.0010, .0040), 7, .1)
    pool = film.paint((.8, .85, .9), .02, name='pool'); b = B.nodes(pool)[1]; b.inputs['Transmission Weight'].default_value, b.inputs['IOR'].default_value = 1, 1.333; import four as F; film.set_down(); F.smear(film, .10, -.35, .28, .10, 4, .0022, pool, -1, .02); F.smear(film, -.30, -.52, .12, .06, 40, .0020, pool, -1, .02)
    ruler(film, (.27, -.205, film.under(.27, -.205) + .003), 4, .20, .02, .016); ink, paper = film.paint((.012, .012, .012), .6), film.paint((.76, .76, .74), .6); film.box((.095, .0016, .046), (-.31, -.20, film.under(-.31, -.20) + .024), (-16, 0, -4), paper, bevel=.0002); words(film, '2026.12.5', .0195, (-.31, -.2022, film.under(-.31, -.20) + .0245), (74, 0, -4), ink, 'CENTER')
    film.lamp((-.6, -1.0, 2.2), power=9, color='tube', radius=.45); film.lamp((.9, -1.0, 2.2), power=9, color='tube', radius=.45); film.agree((0, 0, .6)); film.camera([(0, (.10, -2.75, 1.22), (.0, .10, .76))], lens=58, focus=(0, -.12, .62), roll=0)


# ---------------------------------------------------------------- 3. course four of eleven
def ladybug(film):
    TOP = .75; film.photo(samples=60, camera='instant', ev=.35, caption='course 4 of 11'); film.sky('warm_restaurant_night', '8k', lux=2.0, turn=40, seen=1.0, cap=4)
    top, _ = film.slab('wood_table_worn', (1.2, .95), at=(0, .1, TOP), thick=.03, tile=1.0, deep=.0004, step=.003, bump=.2); film.weather([top], dust=.05, specks=.15, scuffs=.6, chips=0, soft=.4); film.set_down(); white = film.paint((.74, .735, .71), .09, name='china'); dish = B.lathe(film, 'dish', B.curve([(0, .0060), (.030, .0056), (.052, .0062), (.060, .0098), (.066, .0142), (.100, .0172), (.138, .0215), (.1420, .0222), (.1428, .0208), (.138, .0186), (.100, .0142), (.066, .0106), (.058, .0040), (.054, .0004), (.050, .0004), (.048, .0024), (0, .0024)], 8), white, 220, (0, 0, TOP + .0003)); film.set_down()
    s, z = .031, film.under(0, 0); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.bevel(bm, geom=bm.edges[:], offset=.12, segments=4, affect='EDGES'); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=5, use_grid_fill=True)
    for v in bm.verts: q = v.co.copy(); v.co = Vector((q.x * (1 - .10 * (q.z + .5)), q.y * (1 - .10 * (q.z + .5)), q.z * .92)) * (1 + .055 * noise.noise(q * 2.6 + Vector((3, 1, 7))) + .012 * noise.noise(q * 9))
    me = bpy.data.meshes.new('ice'); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); ice = film.paint((.985, .995, 1), .035, name='ice'); t, b, n, l = B.nodes(ice); b.inputs['Transmission Weight'].default_value, b.inputs['IOR'].default_value = 1, 1.31; c = n('ShaderNodeTexCoord'); x = n('ShaderNodeTexNoise'); x.inputs['Scale'].default_value, x.inputs['Detail'].default_value = 7, 4; l(c.outputs['Object'], x.inputs[0]); r = n('ShaderNodeMapRange'); l(x.outputs[0], r.inputs[0]); r.inputs[1].default_value, r.inputs[2].default_value, r.inputs[3].default_value, r.inputs[4].default_value = .5, .72, .015, .22; l(r.outputs[0], b.inputs['Roughness']); me.materials.append(ice); o = film.add(bpy.data.objects.new('ice', me)); o.scale = (s, s, s); o.rotation_euler = (0, 0, .5); o.location = (0, 0, z + s * .455)
    lady = film.outside('9b46e54611c543f3aeeacd2580994c34', (0, 0, 0), turn=205, tilt=(24, -10), size=.0165); lady[0].parent.location = (.0004, -.0016, z + s * .27); air = film.paint((1, 1, 1), .0, name='air'); B.nodes(air)[1].inputs['Transmission Weight'].default_value, B.nodes(air)[1].inputs['IOR'].default_value = 1, 1 / 1.31; g = np.random.default_rng(2); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1); bub = bpy.data.meshes.new('bubble'); bm.to_mesh(bub); bm.free(); bub.materials.append(air); bub.polygons.foreach_set('use_smooth', [True] * len(bub.polygons))
    for i in range(170): p = g.normal(0, 1, 3) * [.0052, .0052, .0056] if i < 60 else np.array([g.normal(0, .0016), g.normal(.004, .0016), g.uniform(-.010, .009)]); q = film.add(bpy.data.objects.new('bubble', bub)); k = .00010 + .00042 * g.random() ** 3; q.scale = (k, k, k * (1 if i < 60 else 2.6)); q.location = (p[0], p[1], z + s * .46 + float(np.clip(p[2], -.011, .011)))
    water = film.paint((1, 1, 1), .01, name='melt'); b = B.nodes(water)[1]; b.inputs['Transmission Weight'].default_value, b.inputs['IOR'].default_value = 1, 1.333; import four as F; film.set_down(); F.smear(film, .002, -.004, .026, .021, 30, .0011, water, -1, .02); drops(film, [dish], 26, (.0005, .0019), 4, 0)
    sauce = film.paint((.16, .004, .012), .12, name='beetroot'); film.set_down()
    for i in range(7): a = -2.5 + .27 * i; k = .0050 - .00055 * i; F.smear(film, .043 * math.cos(a), .043 * math.sin(a), k, k * .92, 20 * i, .0016, sauce, -1, .02)
    leaf = film.paint((.05, .20, .02), .45, name='cress'); t, b, n, l = B.nodes(leaf); b.inputs['Subsurface Weight'].default_value, b.inputs['Subsurface Scale'].default_value = .4, .001
    stem = B.curve([(.020, .010, z + .0008), (.023, .013, z + .006), (.024, .011, z + .013), (.022, .007, z + .019)], 10); film.tube(stem, .00055, leaf, sides=10)
    for a, sz in ((.4, .0042), (3.3, .0038)): V = [(.022 + math.cos(a) * u * sz * 1.5 - math.sin(a) * v * sz * .7 * math.sin(math.pi * min(.97, u) ** .8), .007 + math.sin(a) * u * sz * 1.5 + math.cos(a) * v * sz * .7 * math.sin(math.pi * min(.97, u) ** .8), z + .019 + sz * (.5 * u - .7 * u * u) + .0006 * v * v) for u in np.linspace(0, 1, 14) for v in np.linspace(-1, 1, 9)]; film.mesh('leaf', V, [(i * 9 + j, i * 9 + j + 1, (i + 1) * 9 + j + 1, (i + 1) * 9 + j) for i in range(13) for j in range(8)], leaf, smooth=True)
    k = film.group('phone', (-.20, .045, TOP + .0042), 24); film.box((.074, .152, .0078), (0, 0, 0), (0, 0, 0), film.paint((.012, .012, .014), .15, name='phone'), bevel=.0034, parent=k); sc = film.box((.068, .144, .0002), (0, 0, .0040), (0, 0, 0), film.paint((.0, .0, .0), .05, glow=((.10, .34, 1), 4.2), name='screen'), bevel=0, parent=k); film.box((.050, .030, .0002), (0, .038, .0042), (0, 0, 0), film.paint((0, 0, 0), .05, glow=((.55, .75, 1), 5), name='bubble1'), bevel=0, parent=k); film.box((.050, .012, .0002), (0, .006, .0042), (0, 0, 0), film.paint((0, 0, 0), .05, glow=((.55, .75, 1), 5), name='bubble2'), bevel=0, parent=k)
    k2 = film.group('held', (.16, -.17, TOP + .145)); k2.rotation_mode = 'QUATERNION'; k2.rotation_quaternion = (Vector((0, 0, z + .01)) - Vector((.16, -.17, TOP + .145))).to_track_quat('Z', 'Y'); d = bpy.data.lights.new('screen', 'AREA'); d.shape, d.size, d.size_y, d.energy, d.color = 'RECTANGLE', .068, .144, .55, (.16, .40, 1); q = film.add(bpy.data.objects.new('screen', d), k2); q.rotation_euler = (math.pi, 0, 0); q.visible_camera = False
    glass = film.paint((1, 1, 1), .0, name='glass'); B.nodes(glass)[1].inputs['Transmission Weight'].default_value = 1; B.nodes(glass)[1].inputs['IOR'].default_value = 1.5; B.lathe(film, 'glass', B.curve([(0, .0008), (.034, .0010), (.036, .0026), (.010, .006), (.0042, .014), (.0040, .075), (.010, .086), (.030, .104), (.040, .132), (.037, .175), (.0345, .195), (.0338, .1951), (.0360, .175), (.0388, .132), (.029, .1055), (.009, .0885), (0, .087)], 8), glass, 120, (.155, .19, TOP + .0003))
    film.camera([(0, (.020, -.150, TOP + .085), (.004, .010, TOP + .017))], focus=(0, -.012, z + .013), lens=48, fstop=9, roll=2)


# ---------------------------------------------------------------- 4. the instructions said two minutes
def flamingo(film):
    film.photo(samples=30, camera='phone', ev=-.85, balance=.45, speckle=.4); film.sky('satara_night_no_lamps', '8k', lux=.05, turn=100, seen=.35, cap=4)
    n = 90; X, Y = np.meshgrid(np.linspace(-7, 7, n), np.linspace(-3, 14, n)); Z = np.array([noise.noise(Vector((x * .35, y * .35, 1))) * .10 + noise.noise(Vector((x * 1.4, y * 1.4, 4))) * .025 for x, y in zip(X.ravel(), Y.ravel())]); r = np.hypot(X.ravel(), Y.ravel()); Z *= np.clip((r - .5) / 1.2, 0, 1); ground = film.mesh('ground', np.c_[X.ravel(), Y.ravel(), Z].tolist(), [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(n - 1) for i in range(n - 1)], film.material('forrest_ground_01', 2.0, '2k', dark=.6), smooth=True); film.set_down()
    f = film.outside('86da408f5b9c4b209310856c7d5ded77', (0, 0, 0), turn=0, size=.98); o = f[0]; P = film._points(o); hi = P[:, 2].max(); front = P[P[:, 2] > hi * .9].mean(0); d = front[:2] / np.linalg.norm(front[:2]); along = P[:, :2] @ d
    h = np.clip((P[:, 2] - .30 * hi) / (.70 * hi), 0, 1); neck = h * (along > .05 * hi); a = 1.55 * neck ** 1.15; base = np.array([d[0] * .34 * hi, d[1] * .34 * hi, .30 * hi]); q = P - base; u = q[:, :2] @ d; v = q[:, 2]; s = -d[1] * q[:, 0] + d[0] * q[:, 1]; u2, v2 = u * np.cos(a) + v * np.sin(a), -u * np.sin(a) + v * np.cos(a); s2 = s + .10 * neck ** 2; P2 = P.copy(); P2[:, 0], P2[:, 1], P2[:, 2] = base[0] + d[0] * u2 - d[1] * s2, base[1] + d[1] * u2 + d[0] * s2, base[2] + v2
    c = P2[:, :2] * 0; soft = np.array([noise.noise(Vector(p) * 5.2) * .022 + abs(noise.noise(Vector(p) * 13)) * -.016 for p in P2]); N = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('normal', N); R = np.array(o.matrix_world)[:3, :3]; N = N.reshape(-1, 3) @ R.T; P2 += N * soft[:, None]; body = 1 - np.clip(neck * 3, 0, 1); P2[:, 2] = np.where(P2[:, 2] > 0, P2[:, 2] * (1 - .34 * body), P2[:, 2]); P2[:, 2] = np.maximum(P2[:, 2], .004); W = np.c_[P2, np.ones(len(P2))] @ np.linalg.inv(np.array(o.matrix_world)).T; o.data.vertices.foreach_set('co', W[:, :3].ravel()); o.data.update()
    for m in o.data.materials: B.nodes(m)[1].inputs['Roughness'].default_value = .28
    root = o.parent; root.rotation_euler = (math.radians(-6), 0, math.radians(152)); root.location = (.02, .15, .150); bpy.context.view_layer.update(); film.weather(f, dust=.12, specks=.35, scuffs=.2, chips=0, soft=.4)
    kraft = noisy(film.paint((.40, .27, .155), .85, name='carton'), .0006, 160, 5); ink = film.paint((.02, .018, .016), .7, name='print'); bw, bd, bh = 1.10, 1.02, .27; k = film.group('carton', (.02, .20, .02), 12); g = np.random.default_rng(3)
    for size, at in (((bw, .006, bh), (0, -bd / 2, bh / 2)), ((bw, .006, bh), (0, bd / 2, bh / 2)), ((.006, bd, bh), (-bw / 2, 0, bh / 2)), ((.006, bd, bh), (bw / 2, 0, bh / 2)), ((bw, bd, .006), (0, 0, .003))): film.box(size, at, tuple(g.normal(0, .6, 3)), kraft, bevel=.0015, parent=k, rough=.004, name='carton')
    for size, at, rot in (((bw * .985, .40, .006), (.62, -bd / 2 - .42, .030), (3, 2, 24)), ((bw * .985, .40, .006), (0, bd / 2 + .17, bh - .06), (-22, 0, -1)), ((.36, bd * .97, .006), (-bw / 2 - .15, 0, bh - .10), (0, -36, 1)), ((.36, bd * .97, .006), (bw / 2 + .165, .01, bh - .045), (0, 18, -2))): film.box(size, at, rot, kraft, bevel=.0015, parent=k, rough=.005, name='flap')
    film.weather([q for q in k.children], dust=.08, specks=.25, scuffs=.35, chips=0)
    for t_, sz, z_ in (('GIANT FLAMINGO', .078, .122), ('inflates in 2 minutes', .046, .050)): q = words(film, t_, sz, (.16, -bd / 2 - .0052, z_), (90, 0, 0), ink, 'CENTER'); q.parent = k
    pump = put(film, 'tire_pump', (-.98, .10, .0), turn=30, tilt=(0, 0), res='2k', wear=dict(dust=.2, specks=.3, scuffs=.4, chips=.1))
    black = film.paint((.012, .012, .013), .5, name='hose'); film.tube(B.curve([(-.96, .08, .06), (-.90, -.20, .025), (-.74, -.36, .022), (-.60, -.26, .20), (-.50, -.10, .40), (-.40, .05, .33)], 14), .007, black, sides=14)
    paper = noisy(film.paint((.74, .73, .70), .7, name='leaflet'), .0004, 60, 4); V = [(x, y, .035 + .018 * abs(math.sin((x + .15) * 21)) + .008 * noise.noise(Vector((x * 9, y * 9, 0)))) for y in np.linspace(-.15, .15, 30) for x in np.linspace(-.21, .21, 60)]; k = film.mesh('leaflet', V, [(j * 60 + i, j * 60 + i + 1, (j + 1) * 60 + i + 1, (j + 1) * 60 + i) for j in range(29) for i in range(59)], paper, smooth=True); k.location, k.rotation_euler = (.20, -.98, film.under(.20, -.98) - .028), (0, 0, .5)
    lap = put(film, 'classic_laptop', (-.66, -.80, .006), turn=142, res='2k', wear=dict(dust=.2, specks=.3, scuffs=.4, chips=.1), scale=.72); L = np.concatenate([film._points(q) for q in lap]); print('laptop', L.min(0).round(2), L.max(0).round(2), flush=True); film.set_down()
    s = film.group('glow', (-.56, -.70, .30)); s.rotation_mode = 'QUATERNION'; s.rotation_quaternion = (Vector((.0, .05, .56)) - Vector((-.56, -.70, .30))).to_track_quat('Z', 'Y'); e = bpy.data.lights.new('screen', 'AREA'); e.shape, e.size, e.size_y, e.energy, e.color = 'RECTANGLE', .34, .21, 1.0, (.07, .25, 1); q = film.add(bpy.data.objects.new('screen', e), s); q.rotation_euler = (math.pi, 0, 0); q.visible_camera = False
    for name, f_ in (('tall', lambda r_: np.clip((r_ - 1.15) / .55, 0, 1)), ('trodden', lambda r_: np.clip((1.9 - r_) / .5, 0, 1))):  # they've been walking round it for an hour
        vg = ground.vertex_groups.new(name=name); [vg.add([int(i)], float(w_), 'REPLACE') for i, w_ in enumerate(f_(np.hypot(X.ravel() + .1, Y.ravel() + .25)))]
    film.scatter(ground, film.grass(height=.16, blades=30, dry=.35), 52, scale=(.6, 1.35), mask='tall'); film.scatter(ground, film.grass(height=.035, blades=22, dry=.5, seed=4), 130, scale=(.5, 1.2), mask='trodden', seed=2)
    film.camera([(0, (.10, -2.30, 1.12), (.0, .12, .28))], focus=(0, -.2, .35), roll=1.8)


def build(film): dict(bear=bear, aircon=aircon, ladybug=ladybug, flamingo=flamingo)[film.take or 'bear'](film); print('take', film.take, flush=True)
