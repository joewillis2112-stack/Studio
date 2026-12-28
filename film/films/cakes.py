"""One cake, three requests: the light, the camera and the state of the cake each go where the words send them (the user, 2026-12-28: "this is not about preference, this is about range").
  --take sun      "a cake within a home with sunshine and yellow dim lights and medium quality"
  --take studio   "a cake within a home with near studio lighting and quality"
  --take ds       "an absolutely grotesque cake with terrible lighting and nintendo ds camera level quality"
  --take phone    "a completely normal, not mediocre but not fantastic, cell phone image of the cake"
  --take upload   the grotesque one again, in light that makes people believe it: "even with the eyes, some people might genuinely believe that is real" """
import math
import bpy, bmesh
import numpy as np
from mathutils import Vector, noise
import breakfast as B, four as F

FILM = dict(size=(2400, 1600), fps=24, seconds=1 / 24)
TAKES = dict(sun={}, studio=dict(size=(3000, 2000)), ds=dict(size=(1280, 960)), phone=dict(size=(2268, 3024)), upload=dict(size=(1280, 960)))
TOP, BACK = B.TOP, F.BACK


def window_wall(film, x=-.95, y=(-.52, .10), z=(.46, 1.04)):
    """The wall the sun has to get past: what it lets through is a patch with a bar's shadow in it, and the rest of the room makes do with what bounces."""
    m = film.paint((.62, .60, .55), .9, name='wall'); lo, hi = TOP + z[0], TOP + z[1]; t = .05
    for size, at in (((t, 3, 1.6), (x, 0, lo - .8)), ((t, 3, 1.6), (x, 0, hi + .8)), ((t, 1.4, 4), (x, y[0] - .7, TOP + .7)), ((t, 1.4, 4), (x, y[1] + .7, TOP + .7)), ((t, .035, z[1] - z[0]), (x, y[0] + .38 * (y[1] - y[0]), (lo + hi) / 2))): film.box(size, at, (0, 0, 0), m, bevel=.002, name='wall')


def globe(film, x, y, r=.047, dim=.12, color='bulb'):
    """A small table lamp, turned low."""
    film.lamp((x, y, TOP + .018 + r * .94), color=color, dim=dim, globe=r); B.lathe(film, 'foot', [(0, .019), (.026, .019), (.031, .015), (.036, 0), (0, 0)], film.paint((.35, .22, .11), .45, name='lamp foot'), at=(x, y, TOP + .0002))


def rot(film, o):
    """What a month does: it leans, one side has sunk, the crust has blistered, and it has gone grey-green and wet."""
    P = film._points(o); c = P.mean(0); base = P[:, 2].min(); q = P - [c[0], c[1], base]; h = q[:, 2].max(); a = np.arctan2(q[:, 1], q[:, 0]); r = np.hypot(q[:, 0], q[:, 1]); up = q[:, 2] / h
    sink = np.clip(.5 + .5 * np.cos(a + 1.05), 0, 1) ** 1.6; q[:, 2] *= 1 - .40 * sink * up ** .8; swell = 1 + .17 * np.exp(-(up / .30) ** 2) + .10 * sink; q[:, 0] *= swell; q[:, 1] *= swell; q[:, 0] += .026 * up ** 1.7; q[:, 1] -= .022 * sink * up
    for i, p in enumerate(q): v = Vector(p) * 34; k = .0050 * noise.noise(v * .55) + .0034 * noise.noise(v * 1.7 + Vector((9, 2, 4))); u = np.array([math.cos(a[i]), math.sin(a[i]), .5]); q[i] = p + u * k * min(1, up[i] * 5)
    q[:, 2] = np.maximum(q[:, 2], 0); W = np.c_[q + [c[0], c[1], base], np.ones(len(q))] @ np.linalg.inv(np.array(o.matrix_world)).T; o.data.vertices.foreach_set('co', W[:, :3].ravel()); o.data.update()
    m = o.data.materials[0]; t, b, n, l = B.nodes(m); old = b.inputs['Base Color'].links[0].from_socket; co = n('ShaderNodeNewGeometry')
    def patch(scale, lo, hi, seed): x = n('ShaderNodeTexNoise'); x.inputs['Scale'].default_value, x.inputs['Detail'].default_value = scale, 6; s = n('ShaderNodeVectorMath'); s.inputs[1].default_value = (seed, seed * 2, 1); l(co.outputs['Position'], s.inputs[0]); l(s.outputs[0], x.inputs[0]); r_ = n('ShaderNodeMapRange'); l(x.outputs[0], r_.inputs[0]); r_.inputs[1].default_value, r_.inputs[2].default_value = lo, hi; return r_.outputs[0]
    def over(under, mask, col, mode='MIX'): x = n('ShaderNodeMix'); x.data_type, x.blend_type = 'RGBA', mode; l(mask, x.inputs[0]); l(under, x.inputs[6]); x.inputs[7].default_value = (*col, 1); return x.outputs[2]
    col = over(old, patch(9, .25, .70, 3), (.72, .82, .42), 'MULTIPLY'); col = over(col, patch(17, .55, .60, 11), (.085, .14, .075)); col = over(col, patch(26, .59, .63, 23), (.40, .45, .38)); col = over(col, patch(38, .63, .66, 31), (.006, .007, .005)); l(col, b.inputs['Base Color']); wet = n('ShaderNodeMapRange'); l(patch(13, .4, .6, 5), wet.inputs[0]); wet.inputs[3].default_value, wet.inputs[4].default_value = .16, .7; l(wet.outputs[0], b.inputs['Roughness'])


def swipe(film, o, a0=-88, a1=-34, r=.0695, wide=.0076, deep=.0068):
    """Somebody couldn't wait. One finger through the icing, along the top, from one angle to the other: a groove with the crust showing through, a lip on both sides, and what the finger pushed ahead of it."""
    P0 = film._points(o); c = P0.mean(0); o.modifiers['Subdivision'].levels = 2 if 'Subdivision' in o.modifiers else 0
    for m in o.modifiers:
        if m.type == 'SUBSURF': m.levels = 2
    bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me; q = o.modifiers.new('fine', 'SUBSURF'); q.levels, q.render_levels = 0, 1
    P = film._points(o); t = np.linspace(0, 1, 60); a = np.radians(a0 + (a1 - a0) * t); path = np.c_[c[0] + np.cos(a) * r * (1 + .05 * np.sin(t * 4)), c[1] + np.sin(a) * r * (1 + .05 * np.sin(t * 4))]; near = np.linalg.norm(P[:, None, :2] - path[None], axis=2); k = near.argmin(1); d = near.min(1); u = t[k]; top = P[:, 2] > TOP + .080
    level = np.array([np.median(P[top & (np.linalg.norm(P[:, :2] - p, axis=1) < .006), 2]) for p in path]); level = np.convolve(np.pad(level, 6, 'edge'), np.ones(13) / 13, 'valid')
    into = np.clip(u / .16, 0, 1) ** .7 * np.clip((1 - u) / .05, 0, 1); x = d / wide; dip = np.where(x < 1, -(1 - x ** 2.4), 0) * into; lip = .0026 * np.exp(-((x - 1.16) / .17) ** 2) * into * (1 + .35 * np.sin(u * 31) * np.sin(u * 13 + 1)); e = np.hypot(P[:, 0] - path[-1, 0], P[:, 1] - path[-1, 1]); pile = .0058 * np.exp(-(e / .0072) ** 2.6); flat = np.clip(1.25 - x, 0, 1) * into * top; P[:, 2] += top * (lip + pile); P[:, 2] = P[:, 2] * (1 - flat) + (level[k] + deep * dip + lip + pile) * flat
    W = np.c_[P, np.ones(len(P))] @ np.linalg.inv(np.array(o.matrix_world)).T; me.vertices.foreach_set('co', W[:, :3].ravel()); mark = np.clip(np.clip((1.02 - x) / .22, 0, 1) * into, 0, 1) * top; smooth = np.clip(np.maximum(np.clip(1.5 - x, 0, 1) * np.minimum(into * 1.5, 1), np.exp(-(e / .0085) ** 4)), 0, 1) * top
    lane = (np.hypot(P[:, 0] - c[0], P[:, 1] - c[1]) - r) / wide
    for name, v in (('swiped', mark), ('smoothed', smooth), ('lane', lane), ('along', u)): at = me.attributes.new(name, 'FLOAT', 'POINT'); at.data.foreach_set('value', v.astype(np.float32))
    me.update(); t_, b, n, l = B.nodes(me.materials[0]); old = b.inputs['Base Color'].links[0].from_socket; at = n('ShaderNodeAttribute'); at.attribute_name = 'swiped'; sm = n('ShaderNodeAttribute'); sm.attribute_name = 'smoothed'
    co = n('ShaderNodeCombineXYZ'); x_ = n('ShaderNodeTexNoise'); x_.inputs['Scale'].default_value, x_.inputs['Detail'].default_value = 1, 4
    for k_, (name, by) in enumerate((('lane', 4.2), ('along', 5.5))): g_ = n('ShaderNodeAttribute'); g_.attribute_name = name; z_ = n('ShaderNodeMath'); z_.operation = 'MULTIPLY'; l(g_.outputs['Fac'], z_.inputs[0]); z_.inputs[1].default_value = by; l(z_.outputs[0], co.inputs[k_])
    l(co.outputs[0], x_.inputs[0]); rp = n('ShaderNodeValToRGB'); l(x_.outputs[0], rp.inputs[0]); ev = rp.color_ramp.elements; ev[0].position, ev[1].position = .36, .56; ev[0].color, ev[1].color = (.33, .17, .075, 1), (.68, .58, .42, 1)
    def mix(f, under, over): m = n('ShaderNodeMix'); m.data_type = 'RGBA'; l(f, m.inputs[0]); l(under, m.inputs[6]); (l(over, m.inputs[7]) if hasattr(over, 'links') else setattr(m.inputs[7], 'default_value', (*over, 1))); return m.outputs[2]
    col = mix(sm.outputs['Fac'], old, (.74, .665, .52)); col = mix(at.outputs['Fac'], col, rp.outputs[0]); l(col, b.inputs['Base Color'])
    for node, name, full in ((t_.nodes.get('Displacement'), 'Scale', None), (t_.nodes.get('Normal Map'), 'Strength', None)): full = node.inputs[name].default_value; r_ = n('ShaderNodeMapRange'); l(sm.outputs['Fac'], r_.inputs[0]); r_.inputs[3].default_value, r_.inputs[4].default_value = full, full * .12; l(r_.outputs[0], node.inputs[name])


def somebody(film, at, tall=1.70):
    """Whoever is holding the camera: never in the picture, but their shadow is. Head, neck, shoulders, and both arms out in front."""
    m = film.paint((.06, .06, .08), .9, name='somebody'); x, y = at; top = tall
    for size, p in (((.077, .097, .118), (0, .02, top - .118)), ((.052, .055, .09), (0, 0, top - .27)), ((.205, .105, .13), (0, -.01, top - .40)), ((.165, .11, .36), (0, -.02, top - .70))): bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(x + p[0], y + p[1], p[2]), segments=40, ring_count=24); o = bpy.context.object; o.scale = size; o.name = 'somebody'; o.data.materials.append(m); o.visible_camera = False
    for s in (-1, 1): o = film.tube(B.curve([(x + s * .19, y, top - .36), (x + s * .235, y + .03, top - .60), (x + s * .13, y + .17, top - .665), (x + s * .055, y + .235, top - .66)], 8), .042, m, sides=16, name='somebody'); o.visible_camera = False


def cupboards(film, low=.52, deep=.33):
    """On the wall above the counter, as in most kitchens: out of the picture, and the reason the tiles go dark towards the top."""
    film.box((2.4, deep, .70), (0, BACK - deep / 2, TOP + low + .35), (0, 0, 0), film.paint((.52, .47, .38), .5, name='cupboard'), bevel=.003)


def surface(o): from mathutils.bvhtree import BVHTree; return BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])


def fuzz(film, o, n=15000, seed=2):
    """Mould has fur."""
    g = np.random.default_rng(seed); o.data.calc_loop_triangles(); V = film._points(o); T = np.array([t.vertices for t in o.data.loop_triangles]); A = V[T]; N = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]); ar = np.linalg.norm(N, axis=1); N /= np.maximum(ar, 1e-12)[:, None]; pick = g.choice(len(T), n * 5, p=ar / ar.sum()); w = g.dirichlet((1, 1, 1), n * 5); P = (A[pick] * w[..., None]).sum(1); N = N[pick]
    keep = [i for i in range(len(P)) if noise.noise(Vector(P[i]) * 21) > .20 and P[i][2] > TOP + .012][:n]; d = bpy.data.curves.new('mould', 'CURVE'); d.dimensions, d.bevel_depth, d.bevel_resolution = '3D', .00009, 0
    for i in keep:
        L = .0022 + .0050 * g.random() ** 2; k = N[i] + g.normal(0, .35, 3); s = d.splines.new('POLY'); s.points.add(3)
        for j in range(4): p = P[i] + k * L * j / 3 + np.array([0, 0, -.25 * L * (j / 3) ** 2]); s.points[j].co = (*p, 1); s.points[j].radius = 1 if j < 3 else 1.9
    m = film.paint((.52, .55, .50), .9, name='mould'); d.materials.append(m); film.add(bpy.data.objects.new('mould', d))


def ooze(film, o, slime):
    """Runs down from the top edge, following what is there, and collects in a bead."""
    tree = surface(o); c = film._points(o).mean(0); g = np.random.default_rng(6)
    for a in (-2.75, -2.3, -1.98, -1.72, -1.5, -1.3, -.95, -.6, -.25, .1):
        pts = []; stop = .098 + .05 * g.random(); swing = g.uniform(-.25, .25)
        for r in np.arange(.052, stop, .0022):
            t = a + swing * (r - .05) / .07 + .03 * math.sin(r * 160 + a * 9); hit = tree.ray_cast(Vector((c[0] + math.cos(t) * r, c[1] + math.sin(t) * r, TOP + .4)), Vector((0, 0, -1)))[0]
            if hit is None or hit.z < TOP + .014: break
            pts.append(tuple(hit + Vector((math.cos(t), math.sin(t), 1)) * .0004))
        if len(pts) < 6: continue
        k = .0016 + .0020 * g.random(); o_ = film.tube(pts, k, slime, sides=16, name='ooze'); P = o_.data.splines[0].points; [setattr(p, 'radius', .75 + .45 * math.sin(i * .5 + a * 3) ** 2 + .9 * max(0, i / len(P) - .75) * 4) for i, p in enumerate(P)]


def eye(film, o, a, z, r, look):
    """A sugar eye, pressed in. One of them has started to go."""
    tree = surface(o); c = film._points(o).mean(0); w = Vector((math.cos(a), math.sin(a), 0)); hit, nor, *_ = tree.ray_cast(Vector((c[0], c[1], TOP + z)) + w * .4, -w); nor = (nor if nor.dot(w) > 0 else -nor).lerp(w, .5).normalized()
    for rad, out, flat, col, rough in ((r, 0, .42, (.66, .60, .36), .25), (r * .52, r * .33, .30, (.008, .008, .008), .1)):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=rad, segments=48, ring_count=24); e = bpy.context.object; e.scale = (1, 1, flat); e.rotation_mode = 'QUATERNION'; e.rotation_quaternion = nor.to_track_quat('Z', 'Y'); side = e.rotation_quaternion @ Vector((look[0] * r * .34, look[1] * r * .34, 0)) if out else Vector(); e.location = hit + nor * (out + .0008) + side; e.data.materials.append(film.paint(col, rough, name='eye')); e.data.polygons.foreach_set('use_smooth', [True] * len(e.data.polygons)); film.weather([e], dust=.3, specks=.9, scuffs=.5, chips=0, dirt=(.30, .05, .02), soft=.3)


def flies(film, spots):
    m, w = film.paint((.008, .009, .012), .3, name='fly'), film.paint((.35, .35, .36), .2, name='wing')
    for x, y, a in spots:
        z = film.under(x, y); u = Vector((math.cos(a), math.sin(a), 0)); s = Vector((-u.y, u.x, 0))
        for p, rad, sc, mat in ((u * 0, .0026, (1.5, .9, .8), m), (u * .0042, .0016, (1, 1, 1), m), (s * .0022 - u * .002 + Vector((0, 0, .0016)), .0032, (1.2, .45, .04), w), (-s * .0022 - u * .002 + Vector((0, 0, .0016)), .0032, (1.2, .45, .04), w)): bpy.ops.mesh.primitive_uv_sphere_add(radius=rad, location=Vector((x, y, z + .0024)) + p, segments=16, ring_count=8); o = bpy.context.object; o.scale = sc; o.rotation_euler = (0, 0, a); o.data.materials.append(mat)


def build(film):
    take = film.take or 'sun'; print('take', take, flush=True)
    if take == 'sun':  # half past four: the sun has come round to the kitchen window, and somebody already has the lamps on, low
        film.photo(samples=24, camera='compact', width=1200); film.sky('lythwood_room', '8k', lux=110, turn=163, cap=4); window_wall(film, y=(-.52, -.02)); film.sun(33, -75, strength=130, color=4300, size=.9); film.window((-.90, -.21, TOP + .75), (.1, 0, TOP), (.58, .54), color='shade')
        F.counter(film); dish, C = F.cake(film); F.bowl(film, (.300, .165, TOP + .0002)); globe(film, -.262, .225, dim=.25); film.lamp((.9, -1.1, TOP + 1.35), color='bulb', dim=.6, radius=.05); [film.lamp((x, .27, TOP + .40), color='bulb', dim=.16, radius=.02) for x in (-.42, -.12, .18)]
        film.set_down(); F.dabs(film, ((.101, -.099, .0056, 1.7, 35), (-.131, -.047, .0030, 1.3, 80))); film.set_down(); F.crumbs(film, (.03, -.128), 160, np.array([.055, .016]), 4); F.crumbs(film, (.09, -.18), 80, np.array([.11, .035]), 6, 3.4e-3, 4e-4)
        film.physical([dish, *C]); film.camera([(0, (.075, -.440, TOP + .262), (.030, .010, TOP + .048))], focus=(0, -.08, TOP + .06), roll=1.4)
    if take == 'studio':  # the same counter an hour after somebody carried three lights in
        film.photo(samples=24, camera='studio', ev=.75); film.sky('lythwood_room', '8k', lux=60, turn=163, cap=4); at = (0, 0, TOP + .06)
        film.softbox((-.95, .10, TOP + .85), at, (.8, 1.1)); film.softbox((1.15, -1.0, TOP + .75), at, (1.3, 1.3), dim=.20); film.softbox((.62, .24, TOP + .80), at, (.25, .7), dim=.22)
        F.counter(film); dish, C = F.cake(film); jug = film.model('jug_01', (.235, .225, TOP + .0002), turn=205, res='4k'); film.set_down(); F.crumbs(film, (.05, -.122), 14, np.array([.05, .008]), 4)
        film.physical([dish, *C]); film.camera([(0, (.095, -.90, TOP + .335), (.034, .0, TOP + .062))], fstop=5, focus=(.0, -.085, TOP + .062), roll=0)
    if take in ('ds', 'upload'):
        if take == 'ds':  # three in the morning, one old tube, and whoever found it standing in its light
            film.photo(samples=48, camera='ds', ev=-.55, balance=.35); film.sky('lythwood_room', '4k', lux=1.5, turn=163, cap=4); film.lamp((.25, -1.15, TOP + 1.05), color='tube', dim=.12, radius=.035); film.box((.34, .16, 1.1), (.325, -.70, TOP + .38), (0, 0, 12), film.paint((.05, .05, .06), .9), bevel=.05, name='whoever')
        else:  # the same cake at eleven at night under an ordinary ceiling bulb, with a real person's shadow: what it takes to be believed
            film.photo(samples=48, camera='ds', ev=-.55, balance=.35); film.sky('lythwood_room', '4k', lux=9, turn=163, cap=4); film.lamp((.16, -.98, TOP + 1.58), color='bulb', radius=.055); somebody(film, (.13, -.565)); cupboards(film)
        F.counter(film); dish, C = F.cake(film); film.weather([dish], dust=.6, specks=.8, scuffs=.8, chips=.2, dirt=(.16, .14, .07)); o = C[0]; rot(film, o)
        slime = film.paint((.055, .075, .018), .07, name='slime'); t, b, n, l = B.nodes(slime); b.inputs['Subsurface Weight'].default_value, b.inputs['Subsurface Scale'].default_value = .5, .006; b.inputs['Subsurface Radius'].default_value = (.8, 1, .25)
        ooze(film, o, slime); fuzz(film, o)
        film.set_down(); F.smear(film, .040, -.122, .062, .017, 8, .0060, slime, TOP - 1, .012); F.smear(film, -.128, -.045, .040, .015, 110, .005, slime, TOP - 1, .012); F.smear(film, .085, -.205, .050, .022, 165, .0045, slime, TOP - 1, .012)
        for a in (-1.35, -1.22, -.98): film.tube([(math.cos(a) * r, math.sin(a) * r, TOP + z) for r, z in ((.128, .0145), (.143, .0195), (.1515, .0215), (.1545, .0195), (.1550, .013), (.1552, .0045), (.160, .0022), *(((.170, .0018), (.186 + .02 * math.sin(a * 40), .0012)) if take == 'ds' else ((.1625, .0012),)))], .0026, slime, sides=16, name='drip')
        eye(film, o, -1.90, .056, .0170, (.3, -.6)); eye(film, o, -1.12, .040, .0215, (-.5, -.8)); film.set_down(); F.crumbs(film, (.0, -.16), 160, np.array([.13, .04]), 4, 9e-3, 1.1e-3); film.set_down(); flies(film, ((-.03, -.03, .4), (.06, .03, 2.1), (.13, -.06, 1.2), (-.10, -.15, 3.6), (.19, -.13, 5)))
        film.camera([(0, (.055, -.375, TOP + .205), (.020, .0, TOP + .038))], focus=(0, -.1, TOP + .05), roll=-5.5)
    if take == 'phone':  # an ordinary afternoon. It isn't finished being cleaned up after, and it has already been tasted
        film.photo(samples=18, camera='phone'); film.sky('lythwood_room', '8k', lux=140, turn=163, cap=4); film.window((-1.60, -.55, TOP + .85), (0, 0, TOP + .05), (1.0, 1.1), color='overcast'); film.lamp((.35, -.85, TOP + 1.45), power=15, color='led', radius=.09); film.agree((0, 0, TOP + .06))
        F.counter(film); dish, C = F.cake(film); swipe(film, C[0]); F.bowl(film, (-.245, .185, TOP + .0002))
        flat = film.mesh('flat', [(-.9, -.6, TOP), (.9, -.6, TOP), (.9, BACK, TOP), (-.9, BACK, TOP)], [(0, 1, 2, 3)], None); flat.hide_render = True; o = film.model('wooden_spoon', (.262, -.128, TOP + .02), turn=236, tilt=(4, 3), res='4k'); bpy.context.view_layer.update(); spoon = [q for q in o.children_recursive if q.type == 'MESH']; film.drop(spoon, [flat], seconds=2.5); film.physical([*spoon, dish, *C], [flat]); bpy.data.objects.remove(flat)
        film.set_down(); F.dabs(film, ((.101, -.099, .0056, 1.7, 35), (-.131, -.047, .0030, 1.3, 80))); P = film._points(spoon[0]); head = P[P[:, 0] < P[:, 0].min() + .055].mean(0); film.set_down(); F.smear(film, head[0] + .014, head[1] + .002, .027, .0165, 214, .0060)
        film.set_down(); F.crumbs(film, (.03, -.128), 150, np.array([.055, .016]), 4); F.crumbs(film, (.09, -.18), 80, np.array([.11, .035]), 6, 3.4e-3, 4e-4)
        film.camera([(0, (.046, -.262, TOP + .362), (.018, -.010, TOP + .032))], focus=(0, -.06, TOP + .09), roll=2.1)
