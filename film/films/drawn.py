"""Four sentences nobody chose (python3 tools/draw.py 4 --seed 2700726927), made as they came out:
  --take band     a sweatband, hidden badly, on a garage floor, by one candle, taken by a doorbell camera
  --take choker   a choker, covered in dust, in an empty office, under coloured party lights, taken by a museum, for its catalogue
  --take stool    a stool, hidden badly, on a beach, under a streetlight, taken by a museum, for its catalogue
  --take bag      a grocery bag, brand new, still with its tag on, on a desk, with the curtains nearly shut, taken on black and white 35 mm film"""
import math
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector, noise
import breakfast as B

FILM = dict(size=(2400, 1600), fps=24, seconds=1 / 24)
TAKES = dict(band=dict(size=(1920, 1080)), choker=dict(size=(2000, 2500)), stool=dict(size=(3000, 2000)), bag=dict(size=(2400, 1600)))


def meshes(o): return [q for q in [o, *o.children_recursive] if q.type == 'MESH']


def put(film, id, at, turn=0, tilt=(0, 0), res='4k', only=None, wear=None, scale=1):
    q = meshes(film.model(id, at, turn=turn, tilt=tilt, res=res, only=only, scale=scale)); bpy.context.view_layer.update()
    if wear: film.weather(q, seed=len(film.scene.objects), **wear)
    return q


def girth(film, things, z, n=180):
    """The line a taut band takes round something at height z: its outline there, pulled tight."""
    from scipy.spatial import ConvexHull
    pts = []
    for o in things:
        P = film._points(o); o.data.calc_loop_triangles(); T = np.array([t.vertices for t in o.data.loop_triangles]); A = P[T]
        for a, b in ((0, 1), (1, 2), (2, 0)): p, q = A[:, a], A[:, b]; k = (p[:, 2] - z) * (q[:, 2] - z) < 0; t = ((z - p[k, 2]) / (q[k, 2] - p[k, 2]))[:, None]; pts.append((p[k] + (q[k] - p[k]) * t)[:, :2])
    X = np.concatenate(pts); H = X[ConvexHull(X).vertices]; H = np.vstack([H, H[:1]]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(H, axis=0), axis=1))]; u = np.linspace(0, s[-1], n, endpoint=False); return np.c_[np.interp(u, s, H[:, 0]), np.interp(u, s, H[:, 1])], s[-1]


def band(film, things, z, high, thick, mat, bulge=0.0, out=.0006, tilt=0.0, name='band', rows=14):
    """Something stretched round something: a ribbon, a sweatband. Follows the shape it's on at every height."""
    R = []
    for k in np.linspace(0, 1, rows): r, _ = girth(film, things, z + high * (k - .5)); c = r.mean(0); a = np.arctan2(r[:, 1] - c[1], r[:, 0] - c[0]); r = r[np.argsort(a)]; th = np.sort(a); g = np.linspace(-math.pi, math.pi, 240, endpoint=False); d = np.interp(g, th, np.linalg.norm(r - c, axis=1), period=2 * math.pi); d = np.convolve(np.r_[d[-4:], d, d[:4]], np.ones(9) / 9, 'valid'); R.append((c, g, d, k))
    d_ = np.maximum.reduce([d for _, _, d, _ in R]) if bulge else None; V, F, n = [], [], 240; c0 = np.mean([c for c, *_ in R], 0)
    for side in (1, 0):
        for c, g, d, k in (R if side else R[::-1]):
            e = out + (thick + bulge * math.sin(math.pi * k) ** .6 if side else 0); V += [(c[0] + math.cos(t) * (q + e), c[1] + math.sin(t) * (q + e), z + high * (k - .5) + tilt * math.sin(t)) for t, q in zip(g, d)]
    m = 2 * rows; F = [(i * n + j, i * n + (j + 1) % n, ((i + 1) % m) * n + (j + 1) % n, ((i + 1) % m) * n + j) for i in range(m) for j in range(n)]; o = film.mesh(name, V, F, mat, smooth=True); return o


def rest(film, o, top):
    """Lets a thing down onto something flat until its lowest point touches."""
    bpy.context.view_layer.update(); o.location.z += top - float(film._points(o)[:, 2].min()); bpy.context.view_layer.update(); return o


def words(film, text, size, at, rot, mat, align='LEFT', name='words'):
    c = bpy.data.curves.new(name, 'FONT'); c.body, c.size, c.align_x, c.align_y = text, size, align, 'CENTER'; c.materials.append(mat); o = film.add(bpy.data.objects.new(name, c)); o.location = at; o.rotation_euler = tuple(math.radians(v) for v in rot); return o


def ruler(film, at, turn, length=.10, step=.01, wide=.012, lean=0):
    """Every catalogue has one."""
    g = film.group('ruler', at, turn, (lean, 0)); b, w = film.paint((.012, .012, .012), .5), film.paint((.78, .78, .76), .5); n = round(length / step); film.box((length + .012, wide * 2.1, .0014), (0, 0, .0007), (0, 0, 0), w, bevel=.0002, parent=g)
    for i in range(n): film.box((step, wide * .55, .0003), (-length / 2 + step * (i + .5), wide * (.36 if i % 2 else -.20), .0016), (0, 0, 0), b, bevel=0, parent=g)
    return g


def one(film, g):
    """A group made of pieces, as a single thing: so it can fall, and be checked."""
    bpy.context.view_layer.update(); K = [o for o in g.children_recursive if o.type == 'MESH']; dg = bpy.context.evaluated_depsgraph_get(); V, F, I, M, at = [], [], [], [], 0
    for o in K:
        me = o.evaluated_get(dg).to_mesh(); V += [tuple(o.matrix_world @ v.co) for v in me.vertices]
        if o.data.materials[0] not in M: M.append(o.data.materials[0])
        F += [tuple(i + at for i in p.vertices) for p in me.polygons]; I += [M.index(o.data.materials[0])] * len(me.polygons); at = len(V)
    q = film.mesh(g.name, V, F, None); [q.data.materials.append(m) for m in M]; q.data.polygons.foreach_set('material_index', I); [bpy.data.objects.remove(o) for o in K]; bpy.context.view_layer.update(); return q


def lower(film, o, onto, press=-.0001):
    """Lets a flat thing down until it touches: leaning as what's under it leans: for a ruler or a card, too thin for film.drop (they slip through what they land on)."""
    from mathutils.bvhtree import BVHTree; T = []
    for q in onto: q.data.calc_loop_triangles(); T.append(BVHTree.FromPolygons(film._points(q).tolist(), [tuple(t.vertices) for t in q.data.loop_triangles]))
    P = film._points(o); top = float(P[:, 2].max()) + .001; Z = np.array([max((h.z for t in T if (h := t.ray_cast(Vector((p[0], p[1], top)), Vector((0, 0, -1)))[0])), default=np.nan) for p in P]); ok = ~np.isnan(Z)
    if ok.sum() < 8: return None
    A = np.c_[P[ok, :2], np.ones(ok.sum())]; a, b, _ = np.linalg.lstsq(A, Z[ok], rcond=None)[0]; lie = P[:, 2] + a * (P[:, 0] - P[:, 0].mean()) + b * (P[:, 1] - P[:, 1].mean()); gap = float((lie - Z)[ok].min()); o.data.vertices.foreach_set('co', np.c_[P[:, :2], lie - gap - press].ravel()); o.data.update(); return gap


def tent(film, text, size, wide, high, at, turn, paper, ink):
    """A number card, folded so that it stands by itself. at: where it stands."""
    g = film.group('card', at, turn); a = 14; r = math.radians(a); half = high * math.sin(r) / 2
    for s in (-1, 1): film.box((wide, .0007, high), (0, s * half, high * math.cos(r) / 2 + .0002), (s * a, 0, 0), paper, bevel=.0001, parent=g)
    w = words(film, text, size, (0, -half - .00055, high * math.cos(r) / 2), (90 - a, 0, 0), ink, 'CENTER'); w.parent = g; return g


def noisy(m, bump=.001, scale=800, detail=2, strength=1.0):
    t, b, n, l = B.nodes(m); c = n('ShaderNodeTexCoord'); x = n('ShaderNodeTexNoise'); x.inputs['Scale'].default_value, x.inputs['Detail'].default_value = scale, detail; l(c.outputs['Object'], x.inputs[0]); p = n('ShaderNodeBump'); p.inputs['Strength'].default_value, p.inputs['Distance'].default_value = strength, bump; l(x.outputs[0], p.inputs['Height']); l(p.outputs[0], b.inputs['Normal']); return m


def lint(film, things, n, seed=3, longest=.0045, cling=0.0, fine=.00003):
    """Real dust, once it's deep enough to see: grey fluff and short hairs, lying on whatever faces up."""
    g = np.random.default_rng(seed); d = bpy.data.curves.new('lint', 'CURVE'); d.dimensions, d.bevel_depth, d.bevel_resolution = '3D', fine, 0; m = film.paint((.46, .44, .41), .95, name='lint'); d.materials.append(m); A = []; Nn = []
    for o in things: o.data.calc_loop_triangles(); V = film._points(o); T = V[np.array([t.vertices for t in o.data.loop_triangles])]; A.append(T)
    T = np.concatenate(A); c = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ar = np.linalg.norm(c, axis=1); up = np.clip(c[:, 2] / np.maximum(ar, 1e-12), 0, 1) ** 1.5 + cling; p = ar * up; pick = g.choice(len(T), n, p=p / p.sum()); w = g.dirichlet((1, 1, 1), n); P = (T[pick] * w[..., None]).sum(1); N = c[pick] / ar[pick][:, None]
    for q, nn in zip(P, N):
        L = longest * (.08 + .92 * g.random() ** 3); a = g.normal(size=3); a -= nn * (a @ nn); a /= np.linalg.norm(a); b = np.cross(nn, a); k = g.normal(0, 1.4); s = d.splines.new('POLY'); s.points.add(4)
        for j in range(5): t = j / 4; s.points[j].co = (*(q + a * L * (t - .5) + b * L * .35 * math.sin(k * t * 2) + nn * (.0002 + L * .10 * math.sin(math.pi * t))), 1); s.points[j].radius = .7 + .8 * g.random()
    return film.add(bpy.data.objects.new('lint', d))


def flame(film, at, s=1.0):
    film.lamp((at[0], at[1], at[2] + .012), color='candle', radius=.006); v = B.lathe(film, 'flame', [(0, 0), (.0035 * s, .003 * s), (.0052 * s, .009 * s), (.0042 * s, .017 * s), (.0018 * s, .026 * s), (0, .032 * s)], film.paint((1, .6, .2), .5, glow=((1, .52, .16), 45), name='flame'), 32, at); v.visible_shadow = v.visible_diffuse = False


# ---------------------------------------------------------------- 1. somebody hid a sweatband on the gnome, and the gnome behind a tyre
def sweatband(film):
    film.photo(samples=48, camera='doorbell', speckle=.08, stamp='GARAGE   MOTION   27/12/2026  03:12:41'); film.sky('small_empty_room_3', '4k', lux=.10, turn=0, seen=0)
    floor, _ = film.slab('garage_floor', (5, 5), at=(0, .4, 0), thick=.05, tile=2.0, deep=.002, step=.012, bump=.6); wall = film.material('plastered_wall_04', 2.0, '4k'); film.box((5, .1, 2.6), (0, 1.02, 1.3), (0, 0, 0), wall, bevel=.002); film.box((.1, 5, 2.6), (1.75, 0, 1.3), (0, 0, 0), wall, bevel=.002); film.set_down()
    old = dict(dust=.5, specks=.5, scuffs=.6, chips=.2); gx, gy = .37, .62; gnome = put(film, 'garden_gnome', (gx, gy, .002), turn=-16, wear=old); put(film, 'old_tyre', (-.06, .58, .0), turn=4, tilt=(-7, 0), wear=old); put(film, 'metal_tool_chest', (-.95, .62, .002), turn=14, wear=old); put(film, 'plastic_broom', (.90, .80, .0), turn=70, tilt=(0, 0), res='2k', wear=old); put(film, 'cardboard_box_01', (1.28, .34, .002), turn=62, wear=old)
    def terry(c): m = noisy(film.paint(c, .95, name='terry'), .0024, 700, 2, 1.0); B.nodes(m)[1].inputs['Sheen Weight'].default_value = .6; return m
    w_, r_, b_ = terry((.74, .73, .70)), terry((.55, .03, .03)), terry((.03, .08, .42)); o = band(film, gnome, .3695, .043, .0085, w_, bulge=.0055, tilt=-.007, rows=33, name='sweatband'); K = [w_] * 9 + [r_] * 5 + [w_] * 4 + [b_] * 5 + [w_] * 10; [o.data.materials.append(q) for q in (r_, b_)]; o.data.polygons.foreach_set('material_index', [[w_, r_, b_].index(K[min(i, 65 - i, 32)]) for i in range(66) for _ in range(240)])  # somebody hid it on the gnome. It's too big for him
    stick = put(film, 'wooden_candlestick', (.63, .30, .002), turn=40, wear=old); top = max(film._points(q)[:, 2].max() for q in stick); flame(film, (.63, .30, top - .004), 1.15)
    film.camera([(0, (.42, -.36, .52), (.36, .56, .19))], fisheye=96, focus=(gx, gy - .1, .05), roll=.8)


# ---------------------------------------------------------------- 2. the museum came for the bust after the office party
def choker(film):
    film.photo(samples=40, camera='studio', card=4300, ev=.25); film.sky('unfinished_office_night', '8k', lux=4, turn=240, cap=6, seen=1.6)
    film.box((9, 9, .02), (0, 3, -.012), (0, 0, 0), film.material('dirty_carpet', 1.2, '2k'), bevel=0, name='floor'); [put(film, 'metal_office_desk', (x, y, 0), turn=t, res='2k') for x, y, t in ((-1.25, 2.3, 8), (1.75, 3.1, -5), (-2.3, 4.4, 3))]; [put(film, 'SchoolChair_01', (x, y, h), turn=t, tilt=k, res='2k') for x, y, h, t, k in ((.72, 2.25, 0, 205, (0, 0)), (-1.0, 2.35, .79, 30, (0, 0)))]
    film.set_down(); top_ = lambda x, y: film.under(x, y)
    for x, y, z_, r_, c_ in ((-.62, 1.75, .93, .125, (.55, .02, .05)), (-.40, 2.0, .90, .105, (.04, .12, .55)), (1.35, 2.75, .92, .13, (.70, .45, .02))): m_ = film.paint(c_, .22, name='balloon'); B.nodes(m_)[1].inputs['Transmission Weight'].default_value = .35; b_ = B.lathe(film, 'balloon', [(r_ * max(.045, math.sin(t) ** .94), -math.cos(t) * r_ * (1.24 if t < math.pi / 2 else 1)) for t in np.linspace(.04, math.pi - .0005, 70)], m_, 96, (x, y, z_)); b_.rotation_euler = (1.9, .4, x * 3); rest(film, b_, top_(x, y))
    put(film, 'metal_office_desk', (0, 0, 0), turn=0, wear=dict(dust=.9, specks=.8, scuffs=.5, chips=.1)); film.set_down(); z = film.under(0, -.1); bust = put(film, 'marble_bust_01', (.0, -.05, z), turn=-16, wear=dict(dust=1, specks=.8, scuffs=.2, chips=0, dirt=(.40, .37, .33)))
    H = np.linspace(z + .20, z + .34, 29); g = [girth(film, bust, h)[1] for h in H]; neck = float(H[int(np.argmin(g))]); print('neck', round(neck - z, 3), 'round', round(min(g), 3), flush=True)
    velvet = noisy(film.paint((.010, .008, .012), .9, name='velvet'), .0006, 2600, 2); t, b, n, l = B.nodes(velvet); b.inputs['Sheen Weight'].default_value, b.inputs['Sheen Roughness'].default_value = .7, .35; rib = band(film, bust, neck, .019, .0016, velvet, out=.0004); film.weather([rib], dust=1, specks=1, scuffs=0, chips=0, dirt=(.36, .34, .31), soft=.2)
    P = film._points(rib); q = P[np.argmin(P[:, 1])]; gold = film.paint((.83, .56, .22), .22, 1, name='gold'); film.weather([film.box((.001, .001, .001), (9, 9, 9), (0, 0, 0), gold)], dust=.6, specks=.7, scuffs=.5, chips=0)
    n_ = q.copy(); front = n_[1]; film.tube(B.curve([(q[0], front + .0012, neck + .0108), (q[0], front - .0010, neck + .0106), (q[0], front - .0012, neck), (q[0], front - .0010, neck - .0106), (q[0], front + .0012, neck - .0108)], 8), .0013, gold, sides=12, name='bail')  # (a gold wire over the ribbon, and the ring goes through its foot)
    ring = [(q[0], front - .0024 + .0034 * math.sin(a), neck - .0136 + .0034 * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 40)]; film.tube(ring, .00055, gold, sides=12, name='ring'); a = np.linspace(0, 2 * math.pi, 90); hx, hz = 16 * np.sin(a) ** 3, 13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a); c = [(q[0] + x * .00072, front - .0034, neck - .0205 + y * .00072 + .0004) for x, y in zip(hx, hz)]; film.tube(c, .0011, gold, sides=12, name='heart')
    lint(film, [*bust, rib], 30000, longest=.006); lint(film, [rib], 9000, seed=8, longest=.004, cling=.5)
    film.lamp((-1.15, -.75, z + .75), power=9, color=(1, .05, .42), radius=.07); film.lamp((1.2, -.55, z + .60), power=7, color=(.03, .55, 1), radius=.07); film.lamp((.55, .85, z + .95), power=9, color=(1, .50, .03), radius=.07); film.lamp((-.7, .9, z + .9), power=4, color=(.10, 1, .25), radius=.07)
    paper = film.paint((.75, .75, .73), .6, name='card'); ink = film.paint((.012, .012, .012), .6, name='ink'); y = -.262; film.set_down(); desk = [film.box((.6, .6, .02), (0, -.1, z - .01), (0, 0, 0), None, bevel=0, name='under')]; desk[0].hide_render = True; rule = one(film, ruler(film, (.105, y, z + .02), 4)); lower(film, rule, desk); film.physical([rule], desk); bpy.data.objects.remove(desk[0])
    k = film.group('colours', (-.115, y + .012, z + .001), -8); film.box((.108, .076, .0016), (0, 0, .0008), (0, 0, 0), ink, bevel=.0004, parent=k); C = ((.17, .08, .05), (.55, .30, .22), (.12, .19, .33), (.10, .15, .05), (.23, .21, .42), (.13, .51, .41), (.70, .20, .03), (.07, .10, .38), (.54, .08, .12), (.11, .04, .14), (.34, .50, .05), (.76, .37, .02), (.03, .05, .28), (.06, .30, .06), (.44, .03, .04), (.84, .57, .01), (.51, .09, .30), (.0, .24, .38), (.88, .88, .87), (.58, .58, .58), (.36, .36, .36), (.19, .19, .19), (.09, .09, .09), (.03, .03, .03))
    for i, c_ in enumerate(C): film.box((.0145, .0145, .0004), (-.0425 + .017 * (i % 6), .0265 - .0177 * (i // 6), .0018), (0, 0, 0), film.paint(c_, .6), bevel=0, parent=k)
    film.camera([(0, (.03, -1.50, z + .36), (.0, -.05, z + .245))], lens=80, focus=(0, -.13, neck), roll=0)


# ---------------------------------------------------------------- 3. Find 1: stool, upside down, under some twigs
def noisy_sand(film):
    """Wind ripples, and grains: dry above, dark and shining where the sea has just been."""
    m = film.material('aerial_beach_01', 2.4, '4k', bump=1.0); t, b, n, l = B.nodes(m); old = b.inputs['Base Color'].links[0].from_socket; g = n('ShaderNodeNewGeometry'); s = n('ShaderNodeSeparateXYZ'); l(g.outputs['Position'], s.inputs[0]); x = n('ShaderNodeTexNoise'); x.inputs['Scale'].default_value, x.inputs['Detail'].default_value = 520, 3; l(g.outputs['Position'], x.inputs[0]); r = n('ShaderNodeMapRange'); l(x.outputs[0], r.inputs[0]); r.inputs[1].default_value, r.inputs[2].default_value, r.inputs[3].default_value, r.inputs[4].default_value = .3, .7, .62, 1.30
    e = n('ShaderNodeTexNoise'); e.inputs['Scale'].default_value = .7; l(g.outputs['Position'], e.inputs[0]); w = n('ShaderNodeMath'); w.operation = 'MULTIPLY_ADD'; l(e.outputs[0], w.inputs[0]); w.inputs[1].default_value = 1.6; l(s.outputs[1], w.inputs[2]); d = n('ShaderNodeMapRange'); l(w.outputs[0], d.inputs[0]); d.inputs[1].default_value, d.inputs[2].default_value, d.inputs[3].default_value, d.inputs[4].default_value = 6.9, 7.5, 1, .30
    k = n('ShaderNodeMath'); k.operation = 'MULTIPLY'; l(r.outputs[0], k.inputs[0]); l(d.outputs[0], k.inputs[1]); h = n('ShaderNodeHueSaturation'); l(old, h.inputs['Color']); l(k.outputs[0], h.inputs['Value']); l(h.outputs[0], b.inputs['Base Color']); q = n('ShaderNodeMapRange'); l(d.outputs[0], q.inputs[0]); q.inputs[1].default_value, q.inputs[2].default_value, q.inputs[3].default_value, q.inputs[4].default_value = .30, 1, .16, .92; l(q.outputs[0], b.inputs['Roughness']); return m


def stool(film):
    film.photo(samples=30, camera='studio', card=3700, ev=.1, colour=.62); film.sky('ivy_beach_moonrise', '8k', lux=.9, turn=200, seen=.08)
    xs_ = np.r_[np.linspace(-14, -3.2, 40)[:-1], np.linspace(-3.2, 5, 470), np.linspace(5, 14, 36)[1:]]; ys_ = np.r_[np.linspace(-3, 7.2, 540), np.linspace(7.2, 11, 40)[1:]]; n, n2 = len(xs_), len(ys_); X, Y = np.meshgrid(xs_, ys_); g = np.random.default_rng(5); Zs = np.array([noise.fractal(Vector((x * .55, y * .55, 2)), 1, 2, 5) * .035 + noise.noise(Vector((x * 3.1, y * 5.2, 7))) * .007 for x, y in zip(X.ravel(), Y.ravel())]).reshape(X.shape); r = np.hypot(X / .52, (Y - .02) / .46); lump = np.array([noise.fractal(Vector((x * 6, y * 6, 1)), 1, 2, 4) for x, y in zip(X.ravel(), Y.ravel())]).reshape(X.shape); Zs -= .30 * np.clip((Y - 5.6) / 3.4, 0, 1) ** 1.4; Zs += np.exp(-r ** 2.4) * (.175 + .05 * lump) - .05 * np.exp(-((np.hypot(X - .02, Y + .02) - .80) / .13) ** 2) * (.6 + .5 * np.sin(np.arctan2(Y, X) * 5 + lump * 2))
    def step(x, y, a, deep=.030): u, v = (X - x) * math.cos(a) + (Y - y) * math.sin(a), -(X - x) * math.sin(a) + (Y - y) * math.cos(a); d = (u / .135) ** 2 + (v / (.048 + .012 * np.tanh(u * 18))) ** 2; return -deep * np.exp(-d ** 1.6) + .010 * np.exp(-((np.sqrt(d) - 1.32) / .22) ** 2)
    for i in range(11): Zs += step(.55 + .30 * i + g.normal(0, .02), 1.0 + .52 * i + g.normal(0, .02), 1.05 + g.normal(0, .08) , .032) if i % 2 else step(.40 + .30 * i, 1.12 + .52 * i, 1.05 + g.normal(0, .08), .032)
    for x, y, a in ((-.62, -.35, .4), (.70, -.42, 2.4), (-.45, .62, -.7), (.62, .45, 2.2), (-.86, .10, .1)): Zs += step(x, y, a, .036)
    for x, y, a, b in ((-.32, -.62, .30, .07), (.90, -.60, .20, .10)): k = np.exp(-(np.maximum(np.abs(X - x) / a, np.abs(Y - y) / b)) ** 6); Zs = Zs * (1 - k) + k * float(Zs[(np.abs(X - x) < a) & (np.abs(Y - y) < b)].mean())  # (levelled by hand for the board and the scale)
    V = np.c_[X.ravel(), Y.ravel(), Zs.ravel()]; F = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(n2 - 1) for i in range(n - 1)]; sand = film.mesh('sand', V.tolist(), F, noisy_sand(film), smooth=True); film.set_down()
    s = put(film, 'painted_wooden_stool', (0, 0, 0), turn=24, tilt=(173, 5), wear=dict(dust=.25, specks=.5, scuffs=.5, chips=.3)); lo = min(film._points(q)[:, 2].min() for q in s); root = s[0]; 
    while root.parent: root = root.parent
    root.location.z += -.05 - lo; bpy.context.view_layer.update(); film.set_down()
    from scipy.interpolate import RegularGridInterpolator; from mathutils.bvhtree import BVHTree; ground = RegularGridInterpolator((ys_, xs_), Zs, bounds_error=False, fill_value=0); tree = lambda o, P=None: BVHTree.FromPolygons((film._points(o) if P is None else P).tolist(), [tuple(q.vertices) for q in o.data.polygons]); there = [tree(q) for q in s]; g = np.random.default_rng(12)
    for piece, frm, pitch in (('a', 205, 34), ('b', 335, 30), ('c', 268, 38), ('a', 25, 40), ('b', 150, 36), ('c', 300, 22)):  # leaned against it one by one, by somebody in a hurry: each slides in until it touches
        o = put(film, 'dry_branches_medium_01', (0, 0, 0), res='2k', only='dry_branches_medium_01_' + piece, scale=.8, wear=dict(dust=.3, specks=.3, scuffs=.2, chips=0))[0]; P = film._points(o); P = P - P.mean(0); ax = np.linalg.svd(P, full_matrices=False)[2][0]; ax = ax * (1 if np.ptp((P - np.outer(P @ ax, ax))[P @ ax < 0], 0).sum() < np.ptp((P - np.outer(P @ ax, ax))[P @ ax > 0], 0).sum() else -1); d = Vector((-math.cos(math.radians(frm)), -math.sin(math.radians(frm)), math.tan(math.radians(pitch)))).normalized(); R = np.array((Matrix.Rotation(g.uniform(0, 6.28), 3, d) @ Vector(ax.tolist()).rotation_difference(d).to_matrix())); P = P @ R.T; last = None
        for far in np.arange(1.1, .02, -.012):
            Q = P + np.array([math.cos(math.radians(frm)) * far, math.sin(math.radians(frm)) * far, 0]); Q[:, 2] += float((ground(Q[:, [1, 0]]) - Q[:, 2]).max()) - .010; t_ = tree(o, Q)
            if any(t_.overlap(k) for k in there): break
            last = Q
        print('twig', piece, 'stops', round(far, 2), flush=True); M = np.array(o.matrix_world.inverted()); o.data = o.data.copy(); o.data.vertices.foreach_set('co', (np.c_[last, np.ones(len(last))] @ M.T)[:, :3].ravel()); o.data.update(); there.append(tree(o, last))
    red, white, black = film.paint((.60, .03, .02), .45), film.paint((.76, .75, .72), .45), film.paint((.012, .012, .013), .6)
    for i in range(5): film.tube([(-1.16 + .004 * i, .42, film.under(-1.16, .42) - .04 + .2 * i), (-1.156 + .004 * i, .421, film.under(-1.16, .42) - .04 + .2 * i + .2)], .0135, red if i % 2 == 0 else white, sides=24, name='rod')
    k = film.group('board', (.90, -.60, film.under(.90, -.60) - .008), -9, (68, 0)); film.box((.30, .19, .008), (0, .095, 0), (0, 0, 0), black, bevel=.002, parent=k)
    for t, sz, y in (('SITE  BCH-26', .026, .150), ('FIND  1', .046, .098), ('STOOL (?)', .030, .044)): w = words(film, t, sz, (0, y, .0046), (0, 0, 0), white, 'CENTER'); w.parent = k
    ruler(film, (-.32, -.62, film.under(-.32, -.62) - .001), 3, .50, .05, .028)
    sea = noisy(film.paint((.010, .013, .016), .07, name='sea'), .05, 1.3, 6); nx, ny = 420, 260; Xs, Ys = np.linspace(-26, 26, nx), 7.0 + 60 * np.linspace(0, 1, ny) ** 2.2; VV = [(x, y, -.155 + min(1, max(0, (y - 7.6) / 5)) * (.055 * math.sin(y * 1.9 + 2.2 * noise.noise(Vector((x * .16, y * .10, 3)))) + .05 * noise.noise(Vector((x * .5, y * .9, 6))))) for y in Ys for x in Xs]; film.mesh('sea', VV, [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)], sea, smooth=True)
    foam = film.paint((.62, .62, .60), .9, name='foam'); t, b, n, l = B.nodes(foam); g_ = n('ShaderNodeNewGeometry'); bub = n('ShaderNodeTexVoronoi'); bub.inputs['Scale'].default_value = 9; bub.feature = 'DISTANCE_TO_EDGE'; l(g_.outputs['Position'], bub.inputs[0]); big = n('ShaderNodeTexNoise'); big.inputs['Scale'].default_value, big.inputs['Detail'].default_value = 1.7, 5; l(g_.outputs['Position'], big.inputs[0]); m_ = n('ShaderNodeMath'); m_.operation = 'SUBTRACT'; l(big.outputs[0], m_.inputs[0]); l(bub.outputs[0], m_.inputs[1]); r_ = n('ShaderNodeMapRange'); l(m_.outputs[0], r_.inputs[0]); r_.inputs[1].default_value, r_.inputs[2].default_value = .30, .52; l(r_.outputs[0], b.inputs['Alpha'])
    for y0, wd, wob in ((7.55, .42, .55), (9.1, .30, .7), (13.5, .5, 1.2)): xs = np.linspace(-14, 14, 420); mid = np.array([y0 + wob * noise.noise(Vector((x * .32, y0, 0))) + .12 * noise.noise(Vector((x * 1.9, y0, 1))) for x in xs]); w_ = np.array([wd * max(.02, .5 + noise.noise(Vector((x * .8, y0, 5))) * 1.7) for x in xs]); V2 = [(x, m, -.118 if y0 < 8 else -.08) for x, m in zip(xs, mid)] + [(x, m + w, -.118 if y0 < 8 else -.08) for x, m, w in zip(xs, mid, w_)]; film.mesh('foam', V2, [(i, i + 1, 421 + i, 420 + i) for i in range(419)], foam)
    pole = film.paint((.10, .11, .11), .5, .6, name='pole'); film.tube([(-2.35, 3.4, -.1), (-2.35, 3.4, 4.9), (-2.25, 3.35, 5.15), (-1.7, 3.0, 5.25)], .055, pole, sides=24); film.lamp((-1.55, 2.9, 5.12), color='sodium', radius=.10)
    film.camera([(0, (.22, -3.05, 1.42), (-.06, .10, .17))], lens=42, fstop=8, focus=(0, -.1, .2), roll=0)


# ---------------------------------------------------------------- 4. the most beautiful grocery bag in the world
def bag(film):
    TOP = .75; film.photo(samples=60, camera='bw35', ev=1.5); film.sky('hotel_room', '4k', lux=70, turn=90, cap=3, seen=0)
    top, _ = film.slab('wood_table_worn', (1.7, .85), at=(0, .05, TOP), thick=.035, tile=1.3, deep=.0004, step=.003, bump=.2); film.weather([top], dust=.25, specks=.3, scuffs=.6, chips=0, soft=.35); film.set_down()
    W, D, H = .305, .172, .425; nz = 120; Z = np.linspace(0, H, nz); per = []
    for a, b, m in (((-W / 2, -D / 2), (W / 2, -D / 2), 60), ((W / 2, -D / 2), (W / 2, D / 2), 44), ((W / 2, D / 2), (-W / 2, D / 2), 60), ((-W / 2, D / 2), (-W / 2, -D / 2), 44)): per += [(np.array(a) + (np.array(b) - a) * t, (m == 44) * (1 if a[0] > 0 else -1), t) for t in np.linspace(0, 1, m, endpoint=False)]
    V, N = [], len(per)
    for k, z in enumerate(Z):
        up = z / H; pinch = .030 * max(0, (up - .30) / .70) ** 1.3
        for i, (p, side, t) in enumerate(per):
            q = np.array([*p, z]); fold = 1 - abs(2 * t - 1) if side else 0
            if side: q[0] -= side * pinch * (1.6 * fold ** .85)
            else: q[1] *= 1 - .16 * up ** 2 * math.sin(math.pi * t) * (1 if p[1] < 0 else .6)
            c = Vector((q[0] * 7, q[1] * 7, z * 7 + 3)); q[:2] += np.array([math.copysign(1, q[0]) * (.0016 if side else 0), 0 if side else math.copysign(1, q[1]) * .0016]) * (noise.noise(c) * 2.2 + abs(noise.noise(c * 2.3)) * 2.6)
            for z0, amp in ((.108, .0050), (.262, .0036)): e = z - z0 - .004 * math.sin(i * .05); q[:2] *= 1 + amp / .1 * .5 * math.exp(-abs(e) / .010)
            if k == nz - 1: q[2] -= .0032 * (i % 2)
            V.append(tuple(q))
    F = [(k * N + i, k * N + (i + 1) % N, (k + 1) * N + (i + 1) % N, (k + 1) * N + i) for k in range(nz - 1) for i in range(N)] + [tuple(range(N))[::-1]]; kraft = noisy(film.paint((.40, .265, .15), .72, name='kraft'), .0004, 240, 6, .8); t, b, n, l = B.nodes(kraft); out = next(q for q in t.nodes if q.type == 'OUTPUT_MATERIAL'); tr = n('ShaderNodeBsdfTranslucent'); tr.inputs[0].default_value = (.46, .25, .10, 1); mx = n('ShaderNodeMixShader'); mx.inputs[0].default_value = .30; l(b.outputs[0], mx.inputs[1]); l(tr.outputs[0], mx.inputs[2]); l(mx.outputs[0], out.inputs[0])
    c = n('ShaderNodeTexCoord'); mpp = n('ShaderNodeMapping'); mpp.inputs['Scale'].default_value = (60, 60, 900); l(c.outputs['Object'], mpp.inputs[0]); x = n('ShaderNodeTexNoise'); x.inputs['Detail'].default_value = 5; l(mpp.outputs[0], x.inputs[0]); r = n('ShaderNodeMapRange'); l(x.outputs[0], r.inputs[0]); r.inputs[3].default_value, r.inputs[4].default_value = .86, 1.1; h = n('ShaderNodeHueSaturation'); h.inputs['Color'].default_value = (.40, .265, .15, 1); l(r.outputs[0], h.inputs['Value']); l(h.outputs[0], b.inputs['Base Color'])
    o = film.mesh('bag', V, F, kraft, smooth=False); o.location, o.rotation_euler = (.015, .02, TOP + .0006), (0, 0, math.radians(11)); bpy.context.view_layer.update(); P = film._points(o)
    lip = P[-N:]; hang = lip[np.argmin(np.abs(lip[:, 0] - (lip[:, 0].min() + .36 * np.ptp(lip[:, 0]))) + 10 * (lip[:, 1] > lip[:, 1].mean()))]; card = film.paint((.74, .73, .69), .55, name='tag'); ink = film.paint((.012, .012, .012), .6); x0, y0, z0 = hang[0], hang[1] - .006, hang[2]
    film.tube(B.curve([(x0, y0 + .010, z0 - .020), (x0, y0 + .006, z0 + .0015), (x0 + .001, y0 - .002, z0 - .008), (x0 + .003, y0 - .004, z0 - .040), (x0 + .004, y0 - .0045, z0 - .064)], 10), .0006, card, sides=8, name='string'); k = film.group('tag', (x0 + .004, y0 - .0062, z0 - .098), 11, (90, 0)); film.box((.046, .078, .0007), (0, 0, 0), (0, 0, 7), card, bevel=.0002, parent=k)
    for s, z_, y in (('BAG', .0150, .008), ('paper, brown', .0058, -.008), ('0.10', .0092, -.024)): w = words(film, s, z_, (0, 0, 0), (0, 0, 7), ink, 'CENTER'); w.parent = k; a = math.radians(7); w.location = (-math.sin(a) * y, math.cos(a) * y, .0006)
    wall = film.material('painted_plaster_wall', 2.0, '4k', tint=(.8, .8, .8)); Yw = 1.0; gap = -.235; z1, z2 = .60, 2.35
    for size, at in (((3, .12, 2.7), (-2.1, Yw + .16, 1.3)), ((3, .12, 2.7), (2.0, Yw + .16, 1.3)), ((6, .12, .62), (0, Yw + .16, .30)), ((6, .12, .6), (0, Yw + .16, 2.65))): film.box(size, at, (0, 0, 0), wall, bevel=.002, name='wall')
    cloth = noisy(film.paint((.17, .15, .13), .95, name='curtain'), .0008, 700, 3); t, b, n, l = B.nodes(cloth); out = next(q for q in t.nodes if q.type == 'OUTPUT_MATERIAL'); tr = n('ShaderNodeBsdfTranslucent'); tr.inputs[0].default_value = (.20, .17, .13, 1); mx = n('ShaderNodeMixShader'); mx.inputs[0].default_value = .004; l(b.outputs[0], mx.inputs[1]); l(tr.outputs[0], mx.inputs[2]); l(mx.outputs[0], out.inputs[0])
    for s in (-1, 1):
        m, q = 420, 40; V = []
        for j in range(q):
            v = j / (q - 1)
            for i in range(m): u = i / (m - 1); f = u * 26 + 1.3 * noise.noise(Vector((u * 5, s * 3, 0))) ; w = .024 + .018 * v; V.append((gap + s * (.036 + .013 * math.sin(v * 5 + s) + u * .95 + .008 * math.sin(f * 2)), Yw + w * math.sin(f) + .010 * noise.noise(Vector((u * 9, v * 4, s))), 2.42 - v * 1.98))
        film.mesh('curtain', V, [(j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i) for j in range(q - 1) for i in range(m - 1)], cloth, smooth=True)
    day = film.box((1.9, .004, 1.8), (-.1, Yw + .40, 1.5), (0, 0, 0), film.paint((.8, .8, .8), .5, glow=((1, 1, 1), 22), name='day'), bevel=0); day.visible_shadow = False; film.sun(29, 191, strength=90, color='sun', size=.55)
    book = put(film, 'binder_notebook', (.56, .16, film.under(.56, .16) + .01), turn=-24, res='2k', only='binder_notebook_closed', wear=dict(dust=.3, specks=.3, scuffs=.5, chips=.2)); film.drop(book, [top], seconds=1.5); film.physical(book, [top])
    film.camera([(0, (-.32, -1.14, TOP + .34), (.0, .06, TOP + .215))], lens=42, focus=(.05, -.08, TOP + .25), roll=-.7)


def build(film): dict(band=sweatband, choker=choker, stool=stool, bag=bag)[film.take or 'bag'](film); print('take', film.take, flush=True)
