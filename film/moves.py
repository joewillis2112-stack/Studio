"""Watches movement for somebody who only sees stills: what is wrong, when, and by how much.
  node studio.mjs moves film/films/x.py            everything in a film that moves, its camera too
  node studio.mjs moves walk.glb [--loop]          a model's own walk. In place? It says how fast to carry it, so that its feet hold
  node studio.mjs moves track.json [--loop]        from a game: tools/track.mjs writes it, from three.js or a canvas
From Python: `faults(P, fps, floor, loop)`, P an array (frames, points, 3), floor a height or a function of (x, y) arrays: [(second, what)].
It finds feet that slide, jumps, loops that don't meet, what sinks into the ground, and a living thing that stops living. It wants 24 frames a second or more, and misses slides under a hundredth of its size and jumps under a fiftieth. Whether a walk has character is for whoever looks."""
import importlib.util, json, os, sys
import numpy as np
JUMP = .006  # of its own size: what shows as a jump
norm = lambda a: np.linalg.norm(a, axis=-1)
runs = lambda m: np.flatnonzero(np.diff(np.r_[0, np.asarray(m, int), 0])).reshape(-1, 2)  # [(from, to), ...] where it is true


def faults(P, fps=24, floor=None, loop=False, alive=False, name='it', unit='m'):
    big, u, pace = (1, 'px', 'px/s') if unit == 'px' else (100, 'cm', 'm/s'); eps = .5 if unit == 'px' else .001; P = np.asarray(P, float); T, N = P.shape[:2]; F = []; tall = max(np.ptp(P[0], axis=0).max(), 5 * eps); D = np.diff(P, axis=0); v = norm(D); still = v.max(1) < 1e-6 * tall
    if T < 4: return F
    # a jump: one step far longer than the one before and the one after. (What hits something changes its speed at once, but not its place)
    a, b, c = v[:-2], v[1:-1], v[2:]; r = np.pad(norm(D[1:-1] - (D[:-2] + D[2:]) / 2), ((2, 2), (0, 0))); jump = (r[2:-2] > 1.6 * np.maximum(r[1:-3], r[3:-1])) & (r[2:-2] > 3 * np.maximum(r[:-4], r[4:]) + JUMP * tall); off = norm(P[1:-1] - (P[:-2] + P[2:]) / 2)
    times = lambda q: f'. So it does {len(q)} times: at {", ".join(f"{(t + 1) / fps:.2f}" for t in q[:8])}{" ..." if len(q) > 8 else ""} s' if len(q) > 1 else ''
    jump &= norm(D[:-2] - D[2:]) < .6 * r[2:-2]  # (as it went before, it goes on after: what bounces doesn't)
    jump &= (jump.mean(1, keepdims=True) > .5) | (b > 2.8 * np.maximum(a, c)) & (r[2:-2] > 2 * JUMP * tall)  # (all of it at once shows sooner than one foot, which is quick by nature)
    Q = np.flatnonzero(jump.mean(1) > .03)
    if len(Q): t = max(Q, key=lambda t: np.median(b[t][jump[t]])); part = '' if jump[t].mean() > .6 else f'part of {name}, near ({", ".join(f"{x:.2f}" for x in P[t + 1][jump[t]].mean(0))}),' if name != 'it' else 'part of it'; F.append(((t + 1) / fps, f'{part or name} jumps {big * np.median(b[t][jump[t]]):.1f} {u} between two frames, where it goes {big * np.median(np.maximum(a, c)[t][jump[t]]):.1f} before and after' + times(Q)))
    back = np.minimum(v[:-1], v[1:]); gone = np.zeros_like(off, bool); gone[1:-1] = (back[1:-1] > 4 * np.maximum(v[:-3], v[3:]) + JUMP * tall) & (off[1:-1] > .8 * back[1:-1])
    Q = np.flatnonzero(gone.mean(1) > .03)
    if len(Q): t = max(Q, key=lambda t: np.median(off[t][gone[t]])); F.append(((t + 1) / fps, f'{name} is {big * np.median(off[t][gone[t]]):.1f} {u} somewhere else for a single frame' + times(Q)))
    # feet: points that come down, carry, and leave again. What they travel while they carry is a slide
    if floor is not None:
        h = P[..., 2] - (floor(P[..., 0], P[..., 1]) if callable(floor) else floor); lo = h.min(1); low = max(eps, .012 * tall); down = (h[:-1] < low) & (h[1:] < low) & (np.abs(np.diff(h, axis=0)) < .25 * low); some = down.mean(0); feet = np.flatnonzero((some > .08) & (some < .97)); flat = D[..., :2]
        steps = [(k, s, e) for k in feet for s, e in runs(down[:, k]) if e - s >= 3]; gone_by = norm(P[-1, :, :2].mean(0) - P[0, :, :2].mean(0)); way = {q: flat[q[1]:q[2], q[0]].sum(0) for q in steps}; carry = sum(e - s for _, s, e in steps)
        if steps:
            back = sum(way.values()) / carry * fps; own = np.array([norm(way[q] / (q[2] - q[1]) * fps - back) for q in steps]); trip = P[:, :, :2].mean(1)
            if gone_by < .25 * norm(back) * T / fps and norm(back) > .1 * tall and np.median(own) < .25 * norm(back):  # it walks on the spot
                F.append((None, f'{name} walks on the spot. Carry it along at {norm(back):.2f} {pace} and its feet hold' + (f'; {big * np.percentile(own, 90) / fps:.1f} {u} a frame of slide stays, for they don\'t all go back alike' if np.percentile(own, 90) > .12 * norm(back) else '')))
            else:
                S = {}
                for q in steps:
                    if norm(way[q]) > max(3 * eps, .012 * tall): S.setdefault(q[1] * 4 // fps, []).append(q)  # (a quarter of a second is one footfall. People notice 2 cm under somebody their own size: Prazak and others, SCA 2011)
                if S: q = max((q for x in S.values() for q in x), key=lambda q: norm(way[q])); F.append((q[1] / fps, f'{name}: a foot slides {big * norm(way[q]):.1f} {u} while it is down, near ({P[q[1], q[0], 0]:.2f}, {P[q[1], q[0], 1]:.2f})' + (f', and {len(S) - 1} more do{"es" if len(S) == 2 else ""}' if len(S) > 1 else '') + f'. {norm(way[q]) / (q[2] - q[1]) * fps:.2f} {pace}: {"it is carried along faster than it walks" if way[q] @ (trip[q[2]] - trip[q[1]]) > 0 else "it walks faster than it is carried along"}'))
        # walking, something always stands. What has legs that go to and fro, and never one that stays, glides
        body = P[:, :, :2].mean(1, keepdims=True); close = h[:-1] < max(2 * eps, .035 * tall); own = P[..., :2] - body; ahead = own @ (lambda d: d / (norm(d) + 1e-9))(body[-1, 0] - body[0, 0]); far = norm(P - P.mean(1, keepdims=True)); legs = close.any(0) & (np.ptp(ahead, axis=0) > .08 * tall) & (np.ptp(far, axis=0) > .02 * tall); close &= legs; t = np.flatnonzero(close.any(1)); go = norm(np.diff(body[:, 0], axis=0)).mean()
        if not F and len(t) > .08 * T and go > .002 * tall and (least := np.median(np.where(close, norm(flat), np.inf)[t].min(1))) > .25 * go: F.append((None, f'{name} glides: no foot of it ever stands still. At their slowest they go over the ground at {least * fps:.2f} {pace}, and it moves at {go * fps:.2f}. A foot that is down has to stay where it is, and the one that swings has to leave the ground'))
        elif not F and not len(t) and lo.min() < .3 * tall and go > .01 * tall and ((np.ptp(ahead, axis=0) > .08 * tall) & (np.ptp(far, axis=0) > .02 * tall))[h.min(0) < lo.min() + .03 * tall].any(): F.append((None, f'{name} runs on air: what should be its feet never comes nearer to the ground than {big * lo.min():.1f} {u}'))
        deep = lo < -max(1.5 * eps, .02 * tall)
        if deep.any() and deep.mean() < .97 or deep.any() and steps: t = int(lo.argmin()); F.append((t / fps, f'{name} is {-big * lo[t]:.1f} {u} deep in the ground' + (f', and in it for {deep.sum()} of {T} frames' if deep.sum() > 1 else '')))
    if loop:
        g = norm(P[0] - P[-1]); usual = np.maximum(v[-1], v[0]); bad = g > 2.5 * usual + .008 * tall; moving = usual > .002 * tall
        if bad.mean() > .03: F.append((T / fps, f'the loop jumps {big * np.median(g[bad]):.1f} {u} where it starts again'))
        elif moving.any() and np.median(g[moving] / usual[moving]) < .1: F.append((T / fps, 'the loop\'s last frame is its first again, so it halts for a frame each time round: leave the last one out'))
        else:
            turn = norm((P[0] - P[-1]) - (D[-1] + D[0]) / 2); own = norm(np.diff(D, axis=0)); kink = turn > 3 * own.max(0) + .008 * tall
            if kink.mean() > .03: F.append((T / fps, 'the loop meets, but changes its speed at once where it starts again'))
    if alive:
        for s, e in runs(still):
            if e - s > .4 * fps: F.append((s / fps, f'{name} is stone still for {(e - s) / fps:.1f} s. If it lives, let it breathe'))
    return F


def scene(sc, things, frames, most=1500, cuts=()):
    """Every thing among `things` that moves, over these frames: [(second, what)]. A thing is all that hangs from one parent."""
    import bpy
    from mathutils import Vector
    np.seterr(all='ignore')  # (Blender leaves its own alarms set, and numpy takes them for its own)
    R = {}; root = lambda o: root(o.parent) if o.parent else o
    for o in things: R.setdefault(root(o).name, []).append(o)
    pick, soft, was, fps = {}, set(), {}, sc.render.fps; G = np.random.default_rng(1)
    def points(objects, dg, all_=False):
        out = []
        for o in objects:
            e = o.evaluated_get(dg); m = e.to_mesh(); p = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get('co', p); M = np.array(e.matrix_world); q = was.setdefault(o.name, p) if all_ else p
            if len(q) == len(p) and len(p) and np.abs(q - p).max() > 1e-4: soft.add(o.name)  # (it changes its own shape: not only carried about)
            p = p.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; e.to_mesh_clear(); out.append(p if all_ or o.name not in pick else p[np.minimum(pick[o.name], len(p) - 1)] if len(p) else p)
        return np.concatenate(out)
    look = {}; probe = sorted({frames[0], *[int(x) for x in np.linspace(frames[0], frames[-1], 7)]})
    for f in probe:
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        for n, O in R.items(): look.setdefault(n, []).append(points(O, dg, True))
    F, movers = [], {}
    for n, Q in look.items():
        if len({len(q) for q in Q}) > 1: F.append((None, f'{n} changes its number of points as it goes (cloth cut up, fire, water): not looked at')); continue
        if max(np.abs(q - Q[0]).max() for q in Q) < 1e-4: continue
        movers[n] = R[n]; at = 0; low = np.argsort(np.min([q[:, 2] - q[:, 2].min() for q in Q], 0))[:most // 2]; keep = np.unique(np.r_[low, G.permutation(len(Q[0]))[:most - len(low)]])  # (all that ever touches down, and some of the rest)
        for o in R[n]: k = len(o.evaluated_get(dg).data.vertices); pick[o.name] = keep[(keep >= at) & (keep < at + k)] - at; at += k
    P, cam = {n: [] for n in movers}, []
    for f in frames:
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        for n, O in movers.items(): P[n].append(points(O, dg))
        if sc.camera: M = sc.camera.matrix_world; cam.append([M @ Vector(q) for q in ((0, 0, 0), (0, 0, -4), (2, 0, -4), (0, 2, -4))])
    hide = {o: o.hide_viewport for O in movers.values() for o in O}
    for o in hide: o.hide_viewport = True
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); seen = {}
    def ground(top):
        def one(x, y):
            k = (round(float(x), 2), round(float(y), 2))
            if k not in seen: ok, at, *_ = sc.ray_cast(dg, (*k, top), (0, 0, -1)); seen[k] = at.z if ok else -1e3
            return seen[k]
        return np.vectorize(one, otypes=[float])
    for n, q in P.items(): q = np.array(q); F += faults(q, fps, ground(float(np.median(q[..., 2].max(1))) + .02), alive=any(o.name in soft for o in movers[n]), name=n)
    for o, h in hide.items(): o.hide_viewport = h
    c = sorted({0, *[int(np.ceil(t * fps - 1e-6)) - (frames[0] - 1) for t in cuts if 0 < t * fps - (frames[0] - 1) < len(cam)], len(cam)})
    for a, b in zip(c, c[1:]):
        if b - a > 3: F += [(None if t is None else t + a / fps, w) for t, w in faults(np.array(cam[a:b], float), fps, name='the camera')]
    return F, list(movers)


if __name__ == '__main__':
    A = [a for a in sys.argv[1:] if not a.startswith('--')]; loop = '--loop' in sys.argv; H = os.path.dirname(os.path.abspath(__file__))
    if not A: sys.exit(__doc__)
    f = A[0]; who = []
    if f.endswith('.json'): d = json.load(open(f)); who = [d.get('name', 'it')]; F = faults(d['points'], d.get('fps', 60), d.get('floor'), loop, name=who[0], unit=d.get('unit', 'm'))
    else:
        sys.path[:0] = [H, os.path.join(H, 'films')]; import bpy
        if f.endswith('.py'):
            import studio
            s = importlib.util.spec_from_file_location('scene', f); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); k = studio.Film('moves', **getattr(m, 'FILM', {})); k.take = ''; m.build(k); F, who = scene(k.scene, [o for o in k.scene.objects if o.type == 'MESH' and not o.hide_render], range(1, k.frames + 1), cuts=[t for t, _ in getattr(k, 'cuts', [])])
        else:
            bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.abspath(f)); sc = bpy.context.scene; T = [int(round(x)) for a in bpy.data.actions for x in a.frame_range] or [1, 1]; O = [o for o in sc.objects if o.type == 'MESH' and not o.hide_viewport]; P = []
            for t in range(min(T), max(T) + (not loop)):
                sc.frame_set(t); dg = bpy.context.evaluated_depsgraph_get(); q = []
                for o in O: e = o.evaluated_get(dg); me = e.to_mesh(); v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); M = np.array(e.matrix_world); q.append(v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]); e.to_mesh_clear()
                P.append(np.concatenate(q))
            P = np.array(P); who = [os.path.basename(f)]; F = faults(P, sc.render.fps, float(np.percentile(P[..., 2].min(1), 20)), loop)
    tip = [x for x in F if 'on the spot. Carry' in x[1]]; bad = [x for x in F if x not in tip]  # (how fast to carry it is an answer, not a fault)
    print(f'moves: {len(who)} thing{"s" * (len(who) != 1)} moving{": " + ", ".join(who[:6]) if who else ""}. ' + ('look at:' if bad else 'nothing wrong'))
    for t, w in tip + sorted(bad, key=lambda x: x[0] or 0): print(f'  {"" if t is None else f"{t:.2f} s  "}{w}')
