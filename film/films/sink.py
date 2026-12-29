"""A kitchen sink late in the evening, the dishes still in it: one phone picture. Somebody made pasta, ate, and is not washing up tonight."""
import math
import bpy, bmesh
import numpy as np
from mathutils import Vector, noise
import breakfast as B, cakes as C

FILM = dict(size=(3000, 4000), fps=24, seconds=1 / 24)
W, D, DEEP = .50, .40, .175  # the basin; the counter is z = 0
FLOOR = -DEEP
DRAIN = (.03, .07)


def rrect(w, d, r, n=24):
    out = []
    for cx, cy, a0 in ((w / 2 - r, d / 2 - r, 0), (-w / 2 + r, d / 2 - r, 90), (-w / 2 + r, -d / 2 + r, 180), (w / 2 - r, -d / 2 + r, 270)):
        for a in np.radians(np.linspace(a0, a0 + 90, n)): out.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    P = np.array(out); Q = []
    for i in range(len(P)):  # the straight sides cut fine too
        a, b = P[i], P[(i + 1) % len(P)]; k = max(1, int(np.linalg.norm(b - a) / .012)); Q += [a + (b - a) * t for t in np.linspace(0, 1, k, endpoint=False)]
    return np.array(Q)


def loft(film, name, rings, mat, cap=None):
    n = len(rings[0]); v = [tuple(p) for r in rings for p in r]; f = [(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n) for i in range(len(rings) - 1) for j in range(n)]
    if cap is not None: f.append(tuple((len(rings) - 1) * n + j for j in range(n))[::-1])
    return film.mesh(name, v, f, mat, smooth=True)


def mottled(film, name, colors, rough, metal=0.0, scale=30, stretch=(1, 1, 1), bump=0.0, bscale=400, coat=0.0):
    """One surface, never one even gradient: two tones in patches, and a shine that changes."""
    m = film.paint(colors[0], rough[0], metal, name=name); t, b, n, l = B.nodes(m); geo = n('ShaderNodeNewGeometry'); mp = n('ShaderNodeMapping'); mp.inputs['Scale'].default_value = stretch; l(geo.outputs['Position'], mp.inputs[0])
    def tex(s, det, off):
        a = n('ShaderNodeVectorMath'); a.inputs[1].default_value = (off, off * 2, off * 3); l(mp.outputs[0], a.inputs[0]); x = n('ShaderNodeTexNoise'); x.inputs['Scale'].default_value, x.inputs['Detail'].default_value = s, det; l(a.outputs[0], x.inputs[0]); return x.outputs[0]
    r = n('ShaderNodeMapRange'); l(tex(scale, 7, 1), r.inputs[0]); r.inputs[1].default_value, r.inputs[2].default_value = .4, .62; x = n('ShaderNodeMix'); x.data_type = 'RGBA'; l(r.outputs[0], x.inputs[0]); x.inputs[6].default_value = (*colors[0], 1); x.inputs[7].default_value = (*colors[1], 1); l(x.outputs[2], b.inputs['Base Color'])
    q = n('ShaderNodeMapRange'); l(tex(scale * 2.3, 6, 5), q.inputs[0]); q.inputs[1].default_value, q.inputs[2].default_value = .38, .64; q.inputs[3].default_value, q.inputs[4].default_value = rough; l(q.outputs[0], b.inputs['Roughness'])
    if bump: h = n('ShaderNodeBump'); h.inputs['Strength'].default_value, h.inputs['Distance'].default_value = 1, bump; l(tex(bscale, 3, 9), h.inputs['Height']); l(h.outputs[0], b.inputs['Normal'])
    b.inputs['Coat Weight'].default_value, b.inputs['Coat Roughness'].default_value = coat, .06
    return m


def smear(film, m, at, r, color, amount=.55, seed=0, rough=.3, ring=0.0):
    """Dried food on a glaze: patches inside a circle, thick at their edges, dragged one way by a fork."""
    t, b, n, l = B.nodes(m); old = b.inputs['Base Color'].links[0].from_socket if b.inputs['Base Color'].links else None; geo = n('ShaderNodeNewGeometry')
    mp = n('ShaderNodeMapping'); mp.inputs['Rotation'].default_value[2] = seed; mp.inputs['Scale'].default_value = (1, 2.6, 1); l(geo.outputs['Position'], mp.inputs[0]); x = n('ShaderNodeTexNoise'); x.inputs['Scale'].default_value, x.inputs['Detail'].default_value, x.inputs['Roughness'].default_value = 38, 9, .68; l(mp.outputs[0], x.inputs[0])
    dist = n('ShaderNodeVectorMath'); dist.operation = 'DISTANCE'; flat = n('ShaderNodeVectorMath'); flat.operation = 'MULTIPLY'; flat.inputs[1].default_value = (1, 1, 0); l(geo.outputs['Position'], flat.inputs[0]); l(flat.outputs[0], dist.inputs[0]); dist.inputs[1].default_value = (at[0], at[1], 0)
    def math_(op, a, c):
        k = n('ShaderNodeMath'); k.operation = op
        for i, v in enumerate((a, c)): (l(v, k.inputs[i]) if hasattr(v, 'links') else setattr(k.inputs[i], 'default_value', v))
        return k.outputs[0]
    inside = math_('MINIMUM', math_('MAXIMUM', math_('MULTIPLY', math_('SUBTRACT', r, dist.outputs['Value']), 1 / (r * .5)), 0), 1)
    v = math_('ADD', x.outputs[0], math_('MULTIPLY', inside, .28)); edge = .78 - .22 * amount
    mask = math_('MINIMUM', math_('MAXIMUM', math_('MULTIPLY', math_('SUBTRACT', v, edge), 22), 0), 1); mask = math_('MULTIPLY', mask, math_('GREATER_THAN', inside, 0))
    thick = math_('MINIMUM', math_('MAXIMUM', math_('MULTIPLY', math_('SUBTRACT', v, edge + .07), 9), 0), 1)
    cm = n('ShaderNodeMix'); cm.data_type = 'RGBA'; l(thick, cm.inputs[0]); cm.inputs[6].default_value = (color[0] * 1.5, color[1] * 2.6, color[2] * 2, 1); cm.inputs[7].default_value = (*color, 1)
    k = n('ShaderNodeMix'); k.data_type = 'RGBA'; l(math_('MULTIPLY', mask, math_('ADD', .55, math_('MULTIPLY', thick, .45))), k.inputs[0])
    if old: l(old, k.inputs[6])
    else: k.inputs[6].default_value = b.inputs['Base Color'].default_value
    l(cm.outputs[2], k.inputs[7]); l(k.outputs[2], b.inputs['Base Color'])


def plate(film, name, at, R, tilt=(0, 0), tone=(.60, .59, .55)):
    m = mottled(film, 'china ' + name, (tone, tuple(c * .96 for c in tone)), (.07, .2), scale=14, coat=.4)
    prof = B.curve([(0, .006), (R * .60, .006), (R * .66, .0065), (R * .80, .016), (R * .97, .022), (R, .0235), (R * .985, .0255), (R * .95, .025), (R * .78, .020), (R * .66, .0115), (R * .58, .0105), (0, .0105)], 8)
    o = B.lathe(film, name, prof, m, 200, at); o.rotation_euler = (math.radians(tilt[0]), math.radians(tilt[1]), 0); return o, m


def cutlery(film, kind, at, turn, steel, tilt=0.0):
    """A fork or a spoon: a flat handle, a neck, then tines or a bowl."""
    S = np.linspace(0, 1, 44); L = .125; half = np.interp(S, [0, .06, .2, .7, .85, 1], [.0062, .0088, .0080, .0036, .0030, .0042]); th = np.interp(S, [0, .1, .8, 1], [.0022, .0030, .0030, .0020]); lift = np.interp(S, [0, .5, .8, 1], [.001, .004, .009, .006]); k = 16
    v = [(L * s, half[i] * math.cos(a), lift[i] + th[i] / 2 * math.sin(a)) for i, s in enumerate(S) for a in np.linspace(0, 2 * math.pi, k, endpoint=False)]
    f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(43) for j in range(k)] + [tuple(range(k))[::-1], tuple(43 * k + j for j in range(k))]
    g = film.group(kind, at, turn, (0, tilt)); film.mesh(kind + ' handle', v, f, steel, smooth=True, parent=g)
    if kind == 'fork':
        n, m = 30, 33; us = np.linspace(0, 1, n); ws = np.linspace(-1, 1, m); vv, ff = [], []
        for u in us:
            for w in ws: vv.append((L - .002 + .066 * u, w * np.interp(u, [0, .15, .35, 1], [.0042, .0095, .0118, .0105]), .006 - .004 * math.sin(math.pi * min(1, u * 1.15)) + .006 * u * u))
        for i in range(n - 1):
            for j in range(m - 1):
                if us[i] > .42 and (j % 9) in (6, 7, 8): continue
                if us[i] > .93 and (j % 9) in (0, 5): continue
                ff.append((i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1))
        head = film.mesh('tines', vv, ff, steel, smooth=True, parent=g)
    else:
        n, m = 22, 40; vv = [(L + .030 + .034 * (i / (n - 1)) * math.cos(a), .022 * (i / (n - 1)) * math.sin(a), .0015 + .008 * (i / (n - 1)) ** 2) for i in range(n) for a in np.linspace(0, 2 * math.pi, m, endpoint=False)]
        ff = [(i * m + j, (i + 1) * m + j, (i + 1) * m + (j + 1) % m, i * m + (j + 1) % m) for i in range(n - 1) for j in range(m)]; head = film.mesh('spoon bowl', vv, ff, steel, smooth=True, parent=g)
    s = head.modifiers.new('thick', 'SOLIDIFY'); s.thickness, s.offset = .0016, 0
    return g


def glass_mat(film, name, color=(.95, .97, .96), rough=.02, ior=1.5):
    m = film.paint(color, rough, name=name); b = B.nodes(m)[1]; b.inputs['Transmission Weight'].default_value, b.inputs['IOR'].default_value = 1, ior; return m


def drops(film, g, n, mid, spread, kind, z=None, size=.0016):
    for _ in range(n):
        p = np.array(mid) + g.uniform(-1, 1, 2) * spread; s = size * (.25 + g.random() ** 3 * 1.6); h = film.under(*p) if z is None else z
        o = film.add(bpy.data.objects.new('drop', kind)); o.location = (p[0], p[1], h - s * .08); o.scale = (s * g.uniform(.8, 1.5), s, s * .42)


def build(film):
    film.photo(samples=40, camera='phone')
    g = np.random.default_rng(7)

    # -- the sink
    steel = mottled(film, 'steel', ((.50, .49, .47), (.45, .44, .42)), (.26, .35), 1, scale=11, stretch=(1, 8, 3), bump=.000025, bscale=900)
    top = mottled(film, 'rim steel', ((.55, .54, .52), (.50, .49, .47)), (.22, .31), 1, scale=16, stretch=(1, 7, 1), bump=.00002, bscale=900)
    R = lambda w, d, r, z, cx=0, cy=0: np.c_[rrect(w, d, r) + [cx, cy], np.full(len(rrect(w, d, r)), z)]
    def ring(t, z):  # every ring the same count: scale one outline
        base = rrect(W, D, .075); k = np.array([1 - t / (W / 2), 1 - t / (D / 2)]); return np.c_[base * k, np.full(len(base), z)]
    wall = [ring(-.016, .0012), ring(-.012, .0045), ring(-.005, .0040), ring(0, -.001), ring(.003, -.010), ring(.006, -.08), ring(.010, -.145), ring(.016, -.163), ring(.027, -.172), ring(.045, -.175)]
    base = wall[-1][:, :2]
    for t in (.8, .6, .4, .25, .12): wall.append(np.c_[np.array(DRAIN) + (base - DRAIN) * t, np.full(len(base), FLOOR - .006 * (1 - t))])
    sink = loft(film, 'basin', wall, steel)
    # drain: a ring, a dark hole, and the strainer's bars
    B.lathe(film, 'drain ring', [(.030, -.0005), (.038, .0022), (.044, .0018), (.046, -.001)], top, 96, (*DRAIN, FLOOR - .0052))
    dark = mottled(film, 'gunk', ((.05, .035, .02), (.015, .012, .01)), (.15, .5), 0, scale=90, bump=.001)
    B.lathe(film, 'hole', [(.031, -.001), (.001, -.0015)], dark, 64, (*DRAIN, FLOOR - .0050))
    for a in range(4): film.tube([(DRAIN[0] - .030 * math.cos(a * .785), DRAIN[1] - .030 * math.sin(a * .785), FLOOR - .0048), (DRAIN[0] + .030 * math.cos(a * .785), DRAIN[1] + .030 * math.sin(a * .785), FLOOR - .0048)], .0022, top)
    # the deck round the basin, and the counter round that
    deck = film.paint((.5, .5, .5), .3); outer = lambda w, d, z, cy: np.c_[rrect(W, D, .075) * [w / W, d / D] + [0, cy], np.full(len(rrect(W, D, .075)), z)]
    loft(film, 'deck', [outer(W + .030, D + .024, .0012, 0), outer(W + .09, D + .07, .0030, .018), outer(W + .12, D + .12, .0035, .032), outer(W + .132, D + .132, .0002, .034)], top)
    lam = mottled(film, 'counter', ((.11, .085, .062), (.20, .165, .12)), (.24, .42), scale=130, bump=.00012, bscale=300)
    for size, at in (((.8, 1.2, .04), (-.714, 0, -.0205)), ((.8, 1.2, .04), (.714, 0, -.0205)), ((.63, .40, .04), (0, -.43, -.0205)), ((.63, .30, .04), (0, .41, -.0205))): film.box(size, at, (0, 0, 0), lam, bevel=.002)
    # tiles
    tile = mottled(film, 'tile', ((.62, .60, .53), (.57, .55, .48)), (.06, .2), scale=9, bump=.00035, bscale=28, coat=.3); grout = film.paint((.30, .27, .22), .85)
    BACK = .315; film.box((2.2, .02, 1.2), (0, BACK + .014, .55), (0, 0, 0), grout)
    for j in range(5):
        for i in range(-7, 8): film.box((.148, .008, .073), (i * .151 + (.0755 if j % 2 else 0), BACK, .040 + j * .076 + g.uniform(-.0005, .0005)), (g.uniform(-.3, .3), g.uniform(-.25, .25), g.uniform(-.2, .2)), tile, bevel=.0025)
    silicone = mottled(film, 'silicone', ((.50, .47, .38), (.16, .12, .07)), (.3, .5), scale=55); film.tube([(x, BACK - .006, .0016 + .0006 * noise.noise((x * 30, 0, 0))) for x in np.linspace(-.9, .9, 160)], .0038, silicone)
    # the tap: a swan neck turned a bit to one side, and its lever
    chrome = mottled(film, 'chrome', ((.62, .62, .62), (.52, .52, .50)), (.05, .2), 1, scale=40)
    tx, ty = .015, .255; B.lathe(film, 'tap foot', [(.029, 0), (.028, .006), (.021, .012), (.019, .075), (.017, .09), (0, .092)], chrome, 96, (tx, ty, .003))
    film.tube(B.curve([(tx, ty, .08), (tx, ty, .20), (tx - .012, ty - .025, .252), (tx - .040, ty - .085, .258), (tx - .058, ty - .125, .228), (tx - .061, ty - .132, .196)], 14), .0125, chrome, sides=24)
    film.tube([(tx - .061, ty - .132, .197), (tx - .062, ty - .134, .180)], .0142, chrome, sides=24)
    film.tube(B.curve([(tx + .012, ty, .068), (tx + .045, ty - .004, .078), (tx + .098, ty - .016, .100)], 8), .0062, chrome, sides=16)

    # -- what was eaten from
    steel_c = mottled(film, 'cutlery steel', ((.58, .565, .54), (.45, .43, .40)), (.12, .34), 1, scale=60, stretch=(1, 4, 1))
    sauce = (.30, .075, .008)
    p1, m1 = plate(film, 'plate under', (-.108, -.060, FLOOR + .002), .112, (0, 0)); smear(film, m1, (-.19, -.09), .05, sauce, .4, 1)
    p2, m2 = plate(film, 'plate top', (-.092, -.046, FLOOR + .0165), .108, (1.5, -2.5)); smear(film, m2, (-.092, -.046), .085, sauce, .55, 2); smear(film, m2, (-.07, -.08), .038, (.17, .045, .006), 1.0, 4)
    # a cereal or salad bowl, leaning on the wall
    bm_ = mottled(film, 'bowl glaze', ((.045, .10, .16), (.030, .070, .12)), (.06, .2), scale=25, coat=.5); inner = mottled(film, 'bowl inside', ((.55, .53, .46), (.50, .48, .41)), (.08, .22), scale=20, coat=.4)
    bowl = B.lathe(film, 'bowl', B.curve([(0, .006), (.030, .006), (.034, 0), (.042, .002), (.064, .022), (.076, .048), (.078, .062), (.0755, .0635)], 10), bm_, 160, (.152, .100, FLOOR + .016))
    bi = B.lathe(film, 'bowl in', B.curve([(.0755, .0635), (.073, .061), (.071, .046), (.058, .023), (.035, .011), (0, .0095)], 10), inner, 160, (0, 0, 0)); bi.parent = bowl; bowl.rotation_euler = (math.radians(-6), math.radians(-13), 0); smear(film, inner, (.14, .09), .07, (.30, .09, .010), .5, 6)
    # the pan, filled and left to soak, its handle up on the rim
    black = mottled(film, 'nonstick', ((.018, .017, .016), (.050, .045, .040)), (.24, .46), 0, scale=24, bump=.00008, bscale=700); outside = mottled(film, 'pan outside', ((.030, .022, .018), (.10, .055, .025)), (.2, .45), .4, scale=35)
    px, py, pz = .128, -.086, FLOOR + .006
    B.lathe(film, 'pan', B.curve([(0, .004), (.080, .004), (.092, .008), (.105, .046), (.107, .048)], 10), black, 180, (px, py, pz)); B.lathe(film, 'pan under', B.curve([(.107, .048), (.1085, .046), (.096, .006), (.085, 0), (0, 0)], 10), outside, 180, (px, py, pz))
    hd = np.array([-.42, .91]); H0 = np.array([px, py]) + hd * .103
    bk = film.paint((.012, .011, .011), .38); film.tube([(H0[0], H0[1], pz + .040), (H0[0] + hd[0] * .045, H0[1] + hd[1] * .045, pz + .062)], .0065, steel_c, sides=16)
    film.tube(B.curve([(*(H0 + hd * .040), pz + .060), (*(H0 + hd * .11), pz + .074), (*(H0 + hd * .185), pz + .088)], 10), .0115, bk, sides=20)
    water = film.paint((.55, .36, .20), .012, name='dishwater'); wb = B.nodes(water)[1]; wb.inputs['Transmission Weight'].default_value, wb.inputs['IOR'].default_value = .86, 1.33
    B.lathe(film, 'water', [(.1000, .0325), (.098, .0335), (.05, .0335), (.001, .0335)], water, 180, (px, py, pz))
    oil = film.paint((.80, .36, .04), .05, name='oil'); B.nodes(oil)[1].inputs['Transmission Weight'].default_value = .8
    for _ in range(28):
        a, r = g.uniform(0, 6.3), .088 * math.sqrt(g.random()); s = .0006 + .0034 * g.random() ** 4
        B.lathe(film, 'fat', [(s, 0), (s * .7, .0002), (0, .0003)], oil, 16, (px - .01 + r * math.cos(a), py + r * math.sin(a) * .9, pz + .0336))
    film.weather([film.model('wooden_spoon', (.126, -.062, pz + .024), turn=128, tilt=(0, -15), scale=.74, res='2k')], dust=0, specks=.6, scuffs=.7, chips=.2, under=(.25, .14, .06))
    # pasta that stayed behind
    pasta = mottled(film, 'pasta', ((.66, .42, .11), (.55, .24, .045)), (.14, .32), scale=60); b_ = B.nodes(pasta)[1]; b_.inputs['Subsurface Weight'].default_value, b_.inputs['Subsurface Scale'].default_value = .3, .002
    def strand(x, y, z, L, seed):
        r = np.random.default_rng(seed); a = r.uniform(0, 6.3); pts = [(x, y, z)]
        for i in range(14): a += r.normal(0, .42); pts.append((pts[-1][0] + L / 14 * math.cos(a), pts[-1][1] + L / 14 * math.sin(a), z + r.normal(0, .0005)))
        film.tube(B.curve(pts, 4), .0017, pasta, sides=10)
    for i, (x, y, L) in enumerate(((-.07, -.03, .09), (-.11, -.08, .07), (-.06, -.075, .05))): strand(x, y, FLOOR + .0290, L, i + 3)
    for i in range(7): strand(DRAIN[0] + g.normal(0, .016), DRAIN[1] + g.normal(0, .016), FLOOR - .0018, g.uniform(.012, .05), 20 + i)
    strand(-.185, .085, FLOOR + .0015, .07, 41)
    # fork on the plate, a spoon and another fork by the drain: each let go a little above, to land as it will
    cuts = [cutlery(film, 'fork', (-.165, -.105, FLOOR + .040), 34, steel_c), cutlery(film, 'spoon', (-.085, .125, FLOOR + .016), -28, steel_c), cutlery(film, 'fork', (-.205, .040, FLOOR + .040), 12, steel_c)]
    # (thin shells let things through: they land on solid stand-ins of the sink's floor and the top plate's well, taken away again)
    floor = film.box((.45, .35, .04), (0, 0, FLOOR - .0207), (0, 0, 0), steel, bevel=.001, name='floor stand-in')
    well = B.lathe(film, 'plate stand-in', [(0, 0), (.070, 0), (.070, .0293), (0, .0293)], steel, 64, (-.092, -.046, FLOOR))
    bpy.context.view_layer.update(); film.drop(cuts, onto=[floor, well]); film.physical(cuts, [floor, well])
    bpy.data.objects.remove(floor); bpy.data.objects.remove(well)
    # a tumbler standing, with the last of something in it, and a mug on its side
    glass = glass_mat(film, 'glass'); gx, gy = -.150, .098
    B.lathe(film, 'tumbler', B.curve([(0, .008), (.027, .008), (.030, .011), (.0365, .118), (.0372, .1205), (.0385, .118), (.033, .003), (.030, 0), (0, 0)], 6), glass, 128, (gx, gy, FLOOR))
    juice = film.paint((.93, .84, .66), .03, name='juice'); jb = B.nodes(juice)[1]; jb.inputs['Transmission Weight'].default_value, jb.inputs['IOR'].default_value = 1.0, 1.34
    B.lathe(film, 'dregs', [(0, .0085), (.0272, .0085), (.0274, .0102), (.026, .0101), (0, .0101)], juice, 96, (gx, gy, FLOOR))
    before = set(film.scene.objects); mug = B.mug(film, (0, 0, 0), 0)
    for o in set(film.scene.objects) - before - {mug}: bpy.data.objects.remove(o)
    mug.location, mug.rotation_euler = (.055, .142, FLOOR + .040), (math.radians(96), 0, math.radians(58))

    # -- the counter's share
    foam = mottled(film, 'sponge', ((.72, .45, .025), (.60, .34, .02)), (.7, .9), scale=200, bump=.0022, bscale=330); scour = mottled(film, 'scourer', ((.025, .12, .055), (.07, .17, .07)), (.7, .9), scale=300, bump=.0018, bscale=600)
    s = film.group('sponge', (-.228, .248, .004), 17); film.box((.105, .068, .027), (0, 0, .0135), (0, 0, 0), foam, bevel=.008, parent=s, rough=.0012); film.box((.104, .067, .010), (0, 0, .0315), (0, 0, 0), scour, bevel=.003, parent=s, rough=.0012)
    soap = film.paint((.42, .62, .22), .09, name='soap'); sb = B.nodes(soap)[1]; sb.inputs['Transmission Weight'].default_value, sb.inputs['IOR'].default_value = .85, 1.4
    bot = B.lathe(film, 'soap bottle', B.curve([(0, .004), (.033, 0), (.037, .008), (.037, .11), (.031, .14), (.014, .165), (.012, .178), (0, .178)], 8), soap, 128, (.195, .258, .004)); bot.scale = (1, .66, 1); bot.rotation_euler = (0, 0, math.radians(-14))
    B.lathe(film, 'cap', [(.0135, .176), (.0135, .196), (.008, .199), (.006, .212), (0, .212)], film.paint((.66, .65, .61), .35), 48, (.195, .258, .004))
    cloth = mottled(film, 'cloth', ((.33, .06, .045), (.45, .40, .33)), (.85, .95), scale=38, stretch=(1, 7, 1), bump=.0012, bscale=420)
    n = 70; vv = []
    for j in range(n + 1):
        for i in range(n + 1):
            x, y = .15 * (i / n - .5), .24 * (j / n - .5); vv.append((x + .012 * noise.noise((x * 20, y * 20, 2)), y + .012 * noise.noise((x * 20, y * 20, 7)), .008 + .009 * noise.noise((x * 26 + y * 9, y * 14, 0)) + .003 * noise.noise((x * 80, y * 70, 1))))
    c = film.mesh('tea towel', vv, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)], cloth, smooth=True); c.location, c.rotation_euler = (.385, -.02, .004), (0, 0, math.radians(-12)); so = c.modifiers.new('thick', 'SOLIDIFY'); so.thickness = .004

    for o in [o for o in film.scene.objects if o.name.startswith(('tumbler', 'dregs', 'water', 'soap bottle'))]:
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    # -- water, crumbs
    bpy.context.view_layer.update(); film.set_down()
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1); ball = bpy.data.meshes.new('drop'); bm.to_mesh(ball); bm.free(); ball.materials.append(glass_mat(film, 'water drop', (1, 1, 1), 0, 1.33)); ball.polygons.foreach_set('use_smooth', [True] * len(ball.polygons))
    drops(film, g, 260, (0, .02), (.22, .17), ball, size=.0013)
    drops(film, g, 260, (.0, .235), (.26, .030), ball, size=.0022)
    B.crumbs(film, (.02, .05), 240, np.array([.09, .07]), 3, tones=((.20, .025, .006), (.62, .42, .14)))
    B.crumbs(film, (-.29, -.10), 110, np.array([.02, .07]), 5)

    # -- the room, and the one light that is on: overhead, behind whoever is holding the phone
    paint = film.paint((.62, .55, .43), .8, name='wall')
    for size, at in (((.05, 3.4, 2.6), (-1.7, -1.0, .4)), ((.05, 3.4, 2.6), (1.7, -1.0, .4)), ((3.4, .05, 2.6), (0, -2.6, .4)), ((3.4, 3.4, .05), (0, -1.0, 1.65))): film.box(size, at, (0, 0, 0), paint)
    film.box((1.0, .04, 1.1), (-.9, -2.55, .5), (0, 0, 0), film.paint((.008, .012, .022), .04, name='night window'))
    film.box((3.4, 3.4, .05), (0, -1.0, -.93), (0, 0, 0), film.paint((.16, .10, .06), .5, name='floor'))
    film.box((.55, .33, .7), (-.62, .14, .83), (0, 0, 0), film.paint((.45, .38, .27), .45, name='cupboard'))
    film.lamp((-.42, -.30, 1.42), color='bulb', radius=.13)
    film.lamp((1.1, -1.9, 1.3), color='bulb', radius=.15, dim=.45)
    C.somebody(film, (.10, -.56), tall=.78)
    film.box((.078, .012, .038), (.10, -.33, .60), (-35, 0, 0), film.paint((.02, .02, .02), .5), name='the phone').visible_camera = False
    # scum where the water meets the pan
    froth = film.paint((.80, .66, .48), .12, name='froth'); B.nodes(froth)[1].inputs['Transmission Weight'].default_value = .8
    foam_ball = ball.copy(); foam_ball.materials.clear(); foam_ball.materials.append(froth)
    for k in range(170):
        a = g.normal(2.4, .35) if k % 4 else g.uniform(0, 6.3); rr = .0975 - abs(g.normal(0, .004)); sz = .00035 + .0014 * g.random() ** 3
        o = film.add(bpy.data.objects.new('bubble', foam_ball)); o.location = (px + rr * math.cos(a), py + rr * math.sin(a), pz + .0336); o.scale = (sz, sz, sz * .6)

    cam = (.035, -.335, .535); at = (-.005, .045, -.085)
    film.camera([(0, cam, at)], focus=(-.02, -.02, -.14), roll=-2.3)
