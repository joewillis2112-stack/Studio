"""Round four. Somebody finished icing a cake, put it on a plate where they stood, and took its picture before anyone could cut it. The counter is as the baking left it."""
import math
import bpy
import numpy as np
import breakfast as B

FILM = dict(size=(4000, 2667), fps=24, seconds=1 / 24)
TOP = B.TOP
BACK = .335  # where the tiles are


def tiles(film, wide=.150, high=.150):
    """A tiled wall: every tile set by hand, so each leans its own hair and catches the window differently."""
    g = np.random.default_rng(8); m = film.paint((.70, .70, .665), .13, name='tile'); t, b, n, l = B.nodes(m); c = n('ShaderNodeTexCoord'); x = n('ShaderNodeTexNoise'); x.inputs['Scale'].default_value, x.inputs['Detail'].default_value = 16, 3; l(c.outputs['Object'], x.inputs[0]); p = n('ShaderNodeBump'); p.inputs['Strength'].default_value, p.inputs['Distance'].default_value = .25, .0012; l(x.outputs[0], p.inputs['Height']); l(p.outputs[0], b.inputs['Normal'])
    i = n('ShaderNodeObjectInfo'); r = n('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].color, e[1].color = (.655, .655, .61, 1), (.73, .73, .70, 1); l(i.outputs['Random'], r.inputs[0]); l(r.outputs[0], b.inputs['Base Color'])
    grout = film.paint((.40, .385, .35), .9, name='grout'); t, b, n, l = B.nodes(grout); c = n('ShaderNodeTexCoord'); x = n('ShaderNodeTexNoise'); x.inputs['Scale'].default_value, x.inputs['Detail'].default_value = 5, 7; l(c.outputs['Object'], x.inputs[0]); r = n('ShaderNodeValToRGB'); l(x.outputs[0], r.inputs[0]); e = r.color_ramp.elements; e[0].position, e[1].position = .38, .62; e[0].color, e[1].color = (.27, .245, .20, 1), (.50, .485, .45, 1); l(r.outputs[0], b.inputs['Base Color']); film.box((2.4, .02, 1.2), (0, BACK + .0165, TOP + .5), (0, 0, 0), grout, bevel=0)
    set_ = []
    for a in range(-7, 8):
        for h in range(5): set_.append(film.box((wide - .003, .008, high - .003), (a * wide + .035 + g.normal(0, .0003), BACK + .004, TOP + .012 + high * (h + .5) + g.normal(0, .0003)), tuple(g.normal(0, .16, 3)), m, bevel=.0016, name='tile'))
    film.weather(set_, dust=.04, specks=.14, scuffs=.35, chips=0, soft=0)
    film.tube([(-1.1, BACK - .0005, TOP + .0045), (1.1, BACK - .0005, TOP + .0045)], .0052, film.paint((.62, .61, .57), .35, name='sealant'), sides=12)


def socket(film, x, z):
    """A wall socket with something plugged into it. It was there first."""
    w = film.paint((.74, .73, .69), .32, name='switch plate'); d = film.paint((.02, .02, .02), .6, name='slot'); k = film.paint((.012, .012, .013), .42, name='plug'); y = BACK
    film.box((.072, .0055, .117), (x, y - .0025, z), (0, .5, 0), w, bevel=.0022)
    for s in (-1, 1):
        film.box((.034, .004, .029), (x, y - .0062, z + s * .0195), (0, .5, 0), w, bevel=.0035)
        for q in (-1, 1): film.box((.0016, .002, .0085), (x + q * .0063, y - .0078, z + s * .0195 + .003), (0, .5, 0), d, bevel=0)
    film.box((.0016 * 2.2, .0024, .0016 * 2.2), (x, y - .0055, z), (0, 40, 0), film.paint((.5, .5, .48), .3, 1, name='screw'), bevel=.0003)
    film.box((.026, .030, .022), (x, y - .021, z - .0195), (0, 0, 0), k, bevel=.005); film.tube(B.curve([(x, y - .034, z - .020), (x + .002, y - .052, z - .036), (x + .010, y - .050, z - .085), (x + .035, y - .042, TOP + .012), (x + .085, y - .045, TOP + .0045), (x + .20, y - .060, TOP + .0045), (x + .42, y - .03, TOP + .0045)], 14), .0032, k, sides=12)


def plate(film, at, R=.152):
    m = film.paint((.71, .70, .665), .10, name='china'); t, b, n, l = B.nodes(m); b.inputs['Coat Weight'].default_value, b.inputs['Coat Roughness'].default_value = .4, .03
    c = n('ShaderNodeTexCoord'); z = n('ShaderNodeVectorMath'); z.operation = 'MULTIPLY'; l(c.outputs['Object'], z.inputs[0]); z.inputs[1].default_value = (1, 1, 0); q = n('ShaderNodeVectorMath'); q.operation = 'LENGTH'; l(z.outputs[0], q.inputs[0]); w = n('ShaderNodeTexNoise'); w.inputs['Scale'].default_value = 60; l(c.outputs['Object'], w.inputs[0])
    s = n('ShaderNodeMath'); s.operation = 'MULTIPLY_ADD'; l(w.outputs[0], s.inputs[0]); s.inputs[1].default_value = .0009; l(q.outputs['Value'], s.inputs[2]); r = n('ShaderNodeMapRange'); l(s.outputs[0], r.inputs[0]); r.inputs[1].default_value, r.inputs[2].default_value = R - .0125, R - .0075; f = n('ShaderNodeValToRGB'); l(r.outputs[0], f.inputs[0]); e = f.color_ramp.elements; e[0].color = e[1].color = (.71, .70, .665, 1); e[0].position, e[1].position = 0, 1
    for p, col in ((.10, (.71, .70, .665, 1)), (.16, (.085, .15, .30, 1)), (.72, (.075, .135, .28, 1)), (.80, (.71, .70, .665, 1))): v = e.new(p); v.color = col
    l(f.outputs[0], b.inputs['Base Color']); x = n('ShaderNodeTexNoise'); x.inputs['Scale'].default_value, x.inputs['Detail'].default_value = 25, 6; l(c.outputs['Object'], x.inputs[0]); h = n('ShaderNodeMapRange'); l(x.outputs[0], h.inputs[0]); h.inputs[1].default_value, h.inputs[2].default_value, h.inputs[3].default_value, h.inputs[4].default_value = .4, .75, .07, .26; l(h.outputs[0], b.inputs['Roughness'])
    P = [(0, .0052), (.100, .0052), (.1165, .0056), (.1225, .0082), (.129, .0126), (R - .010, .0172), (R - .003, .0200), (R - .0006, .0204), (R, .0194), (R - .002, .0178), (R - .011, .0146), (.129, .0088), (.121, .0048), (.112, .0022), (.1095, .0002), (.1065, .0002), (.1050, .0022), (0, .0022)]
    o = B.lathe(film, 'plate', B.curve(P, 7), m, 220, at); n_ = len(o.data.vertices); V = np.empty(n_ * 3); o.data.vertices.foreach_get('co', V); V = V.reshape(-1, 3); a = np.arctan2(V[:, 1], V[:, 0]); k = np.hypot(V[:, 0], V[:, 1]) / R; V[:, 2] += .0007 * k ** 2 * np.cos(2 * a + .6) * (k > .68); o.data.vertices.foreach_set('co', V.ravel()); o.data.update(); return o


def dabs(film, spots):
    """Icing that missed."""
    m = film.paint((.76, .685, .535), .42, name='icing'); t, b, n, l = B.nodes(m); b.inputs['Subsurface Weight'].default_value, b.inputs['Subsurface Scale'].default_value = .5, .003; b.inputs['Subsurface Radius'].default_value = (1, .86, .62); g = np.random.default_rng(3); import bmesh; from mathutils import noise, Vector
    for x, y, s, long, turn in spots:
        z = film.under(x, y); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1); q = Vector(g.uniform(0, 50, 3))
        for v in bm.verts: k = 1 + .42 * noise.noise(v.co * 1.4 + q) + .14 * noise.noise(v.co * 4 + q); v.co = Vector((v.co.x * k * long, v.co.y * k, max(v.co.z, -.25) * k * .42))
        me = bpy.data.meshes.new('dab'); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.materials.append(m); o = film.add(bpy.data.objects.new('dab', me)); o.location, o.scale, o.rotation_euler = (x, y, z + s * .05), (s, s, s), (0, 0, math.radians(turn))


def bowl(film, at, R=.112, H=.094):
    """Steel, scuffed by a hundred bakings, with what the spoon left behind up its sides."""
    m = film.paint((.60, .59, .57), .2, 1, name='steel bowl'); t, b, n, l = B.nodes(m); c = n('ShaderNodeTexCoord'); p = n('ShaderNodeMapping'); p.inputs['Scale'].default_value = (1, 1, 14); l(c.outputs['Object'], p.inputs[0]); x = n('ShaderNodeTexNoise'); x.inputs['Scale'].default_value, x.inputs['Detail'].default_value = 45, 7; l(p.outputs[0], x.inputs[0]); r = n('ShaderNodeMapRange'); l(x.outputs[0], r.inputs[0]); r.inputs[1].default_value, r.inputs[2].default_value, r.inputs[3].default_value, r.inputs[4].default_value = .35, .7, .14, .36; l(r.outputs[0], b.inputs['Roughness'])
    f = lambda k: R * (.46 + .54 * math.sin(k * math.pi / 2) ** .8); side = [(f(k), .003 + (H - .003) * (1 - math.cos(k * math.pi / 2)) ** .9) for k in np.linspace(0, 1, 12)]; rim = [(R + .004, H + .0004), (R + .0068, H - .0014), (R + .0058, H - .0040), (R + .0030, H - .0032)]
    inner = [(r, z) for r, z in side]; outer = [(r + .0008, z - .0008) for r, z in side[::-1]]; B.lathe(film, 'bowl', B.curve([(0, .003), *inner, *rim], 5), m, 200, at); B.lathe(film, 'bowl', B.curve([*outer, (.045, .0002), (0, .0012)], 5), m, 200, at)
    w = film.paint((.76, .685, .535), .45, name='left icing'); t, b, n, l = B.nodes(w); b.inputs['Subsurface Weight'].default_value, b.inputs['Subsurface Scale'].default_value = .4, .003; b.inputs['Subsurface Radius'].default_value = (1, .86, .62); out = next(q for q in t.nodes if q.type == 'OUTPUT_MATERIAL'); c = n('ShaderNodeTexCoord'); p = n('ShaderNodeMapping'); p.inputs['Scale'].default_value = (.55, .55, 3.4); p.inputs['Rotation'].default_value = (.12, .08, 0); l(c.outputs['Object'], p.inputs[0]); x = n('ShaderNodeTexNoise'); x.inputs['Scale'].default_value, x.inputs['Detail'].default_value, x.inputs['Distortion'].default_value = 24, 5, 1.2; l(p.outputs[0], x.inputs[0]); k = n('ShaderNodeMath'); k.operation = 'GREATER_THAN'; k.inputs[1].default_value = .465; l(x.outputs[0], k.inputs[0]); mx = n('ShaderNodeMixShader'); l(k.outputs[0], mx.inputs[0]); tr = n('ShaderNodeBsdfTransparent'); l(tr.outputs[0], mx.inputs[1]); l(b.outputs[0], mx.inputs[2]); l(mx.outputs[0], out.inputs[0]); bp = n('ShaderNodeBump'); bp.inputs['Strength'].default_value, bp.inputs['Distance'].default_value = .9, .004; l(x.outputs[0], bp.inputs['Height']); l(bp.outputs[0], b.inputs['Normal'])
    B.lathe(film, 'left icing', B.curve([(max(r - .0012, .001), z + .0012) for r, z in [(0, .003), *side[:-2]]], 5), w, 200, at)


def smear(film, x, y, long, wide, turn, thick, of=None, low=TOP + .003, steep=.004):
    """Icing scraped along something: follows what is under it, thick where it was left and ragged where it was pulled away."""
    from mathutils import noise, Vector
    a = math.radians(turn); n = 170; V, F, at = [], [], {}; m = of or bpy.data.materials['icing']
    for i in range(n + 1):
        for j in range(n + 1):
            u, v = 3.2 * i / n - 1.6, 3.2 * j / n - 1.6; p = Vector((u * long * 90, v * wide * 90, 3.7)); r = math.hypot(u, v) + .30 * noise.noise(p * .7) + .06 * noise.noise(p * 2.4); body = .62 + .34 * noise.noise(Vector((u * 1.3, v * 3.6, 1.3))) + .42 * noise.noise(p * .9) + .12 * noise.noise(p * 2.6); h = thick * math.tanh((1 - r) * 2.2) * (max(.12, body) if r < 1 else 1)
            if h < -.0006: continue  # (it thins out into what it lies on; cut off at the edge it looked like paper)
            q = (x + u * long * math.cos(a) - v * wide * math.sin(a), y + u * long * math.sin(a) + v * wide * math.cos(a)); z = film.under(*q)
            if z < low: continue
            at[i, j] = len(V); V.append((*q, z + h))
    rim = [V[k][2] - film.under(*V[k][:2]) for (i, j), k in at.items() if any((i + a_, j + b_) not in at for a_, b_ in ((1, 0), (-1, 0), (0, 1), (0, -1)))]; print(f'smear: {sum(h > .0003 for h in rim)} of {len(rim)} edge points in the air', flush=True)  # (its edge has to end in what it lies on. The first one was cut off by its own grid while still thick, and the user saw it float)
    F = [(at[i, j], at[i + 1, j], at[i + 1, j + 1], at[i, j + 1]) for i, j in at if (i + 1, j) in at and (i, j + 1) in at and (i + 1, j + 1) in at]; F = [f for f in F if max(V[k][2] for k in f) - min(V[k][2] for k in f) < steep]; return film.mesh('smear', V, F, m, smooth=True)  # (never over an edge)


def crumbs(film, mid, n, spread, seed, most=.0042, size=.0005):
    """Soft cake breaks into lumps, not flakes: every size, a few big and very many tiny."""
    import bmesh; from mathutils import noise, Vector
    g = np.random.default_rng(seed); m = film.paint((.3, .14, .05), .8, name='cake crumb'); t, b, nn, l = B.nodes(m); b.inputs['Subsurface Weight'].default_value, b.inputs['Subsurface Scale'].default_value = .3, .001; i = nn('ShaderNodeObjectInfo'); r = nn('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].color, e[1].color = (.15, .058, .022, 1), (.40, .20, .085, 1); l(i.outputs['Random'], r.inputs[0]); l(r.outputs[0], b.inputs['Base Color']); kinds = []
    for k in range(9):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1); q = Vector(g.uniform(0, 50, 3)); f = g.uniform(.55, 1, 3)
        for v in bm.verts: h = 1 + .55 * noise.noise(v.co * 1.3 + q) + .34 * noise.noise(v.co * 3.1 + q) + .16 * noise.noise(v.co * 8 + q); v.co = Vector((v.co.x * f[0], v.co.y * f[1], v.co.z * f[2] * .85)) * h
        me = bpy.data.meshes.new('crumb'); bm.to_mesh(me); bm.free(); me.materials.append(m); kinds.append(me)
    bpy.context.view_layer.update()
    for _ in range(n): s = min(most, size * (1 - g.random()) ** -.66) / 2; p = np.array(mid) + g.normal(0, 1, 2) * spread * (1.3 if s < .0005 else 1); z = film.under(*p); o = film.add(bpy.data.objects.new('crumb', kinds[g.integers(9)])); o.location, o.scale, o.rotation_euler = (*p, z + s * .5), (s, s, s), tuple(g.uniform(0, 6.3, 3))


def counter(film):
    top, feel = film.slab('laminate_floor', (2.2, .80), at=(0, BACK - .40, TOP), thick=.03, tile=1.1, deep=.0002, step=.002, bump=.15); film.weather([top], dust=.06, specks=.10, scuffs=.7, chips=0, soft=.4); tiles(film); socket(film, .17, TOP + .245); film.set_down()
    return top, feel


def cake(film, at=(0, 0)):
    """On its plate. Returns the plate and the cake's meshes."""
    dish = plate(film, (*at, TOP + .0002)); film.set_down(); cake = film.model('carrot_cake', (at[0] + .006, at[1] + .004, TOP + .0055), turn=200, res='8k'); bpy.context.view_layer.update(); C = [q for q in cake.children_recursive if q.type == 'MESH']; t = C[0].data.materials[0].node_tree.nodes; t['Hue Saturation Value.001'].inputs['Hue'].default_value, t['Hue Saturation Value.001'].inputs['Saturation'].default_value, t['Hue Saturation Value.002'].inputs['Hue'].default_value = .5, .72, .535  # (the scan's own settings push its icing towards green)
    return dish, C


def build(film):
    film.photo(samples=18, camera='phone', width=1000)
    film.sky('lythwood_room', '8k', strength=.0167, turn=163, seen=1, cap=4); film.window((-1.05, -.30, TOP + .62), (0, .02, TOP + .04), (.70, .90), power=1.83, color='shade'); film.lamp((.48, -.42, TOP + 1.30), 20, 'bulb', .05); film.agree((0, 0, TOP + .05))
    counter(film); dish, C = cake(film)
    flat = film.mesh('flat', [(-.9, -.6, TOP), (.9, -.6, TOP), (.9, BACK, TOP), (-.9, BACK, TOP)], [(0, 1, 2, 3)], None); flat.hide_render = True
    bowl(film, (-.262, .150, TOP + .0002)); loose = []
    for id, only, x, y, turn, lift, tilt in (('wooden_spoon', None, .262, -.128, 236, .02, (4, 3)), ('bananas', 'bananas_bunch', .140, .322, 200, .02, (0, 0))):
        o = film.model(id, (x, y, TOP + lift), turn=turn, tilt=tilt, res='4k', only=only); bpy.context.view_layer.update(); q = [q for q in o.children_recursive if q.type == 'MESH']; film.drop(q, [flat], seconds=2.5); loose += q
    for m in loose[1].data.materials:  # skin is waxy, not varnished
        t, b, n, l = B.nodes(m); rough = b.inputs['Roughness']; k = n('ShaderNodeMath'); k.operation = 'ADD'; k.inputs[1].default_value = .17; k.inputs[0].default_value = rough.default_value; [l(x.from_socket, k.inputs[0]) for x in rough.links]; l(k.outputs[0], rough); b.inputs['Specular IOR Level'].default_value = .32
    film.weather(loose[1:], dust=.10, specks=.15, scuffs=.35, chips=0, soft=.6)
    film.physical([*loose, dish, *C], [flat]); print('at', [(q.name, film._points(q).min(0).round(3), film._points(q).max(0).round(3)) for q in loose], flush=True); bpy.data.objects.remove(flat)
    film.set_down(); dabs(film, ((.101, -.099, .0056, 1.7, 35), (-.131, -.047, .0030, 1.3, 80)))
    P = film._points(loose[0]); head = P[P[:, 0] < P[:, 0].min() + .055].mean(0);
    film.set_down(); smear(film, head[0] + .014, head[1] + .002, .027, .0165, 214, .0060)
    film.set_down(); crumbs(film, (.03, -.128), 190, np.array([.055, .016]), 4); crumbs(film, (.09, -.18), 90, np.array([.11, .035]), 6, 3.4e-3, 4e-4); crumbs(film, (-.16, .06), 40, np.array([.03, .06]), 9, 3e-3, 4e-4)
    film.camera([(0, (.0314, -.2800, TOP + .2102), (.024, -.004, TOP + .043))], focus=(.0, -.09, TOP + .07), roll=-2.3)
