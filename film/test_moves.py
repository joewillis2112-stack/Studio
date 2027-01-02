"""Does film/moves.py see what is wrong with a movement, and keep quiet about a good one? The mule's own walk (its measured stride and the solver that plants its hooves, on stand-in legs, so nothing is fetched), then the same walk spoilt; and a small film, right and wrong."""
import math, os, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import bpy, beast, studio, moves
bad = []; FPS = 24; said = lambda P, floor=0., **k: ' / '.join(w for _, w in moves.faults(P, FPS, floor, **k))


def mule(secs=6, walk=(0, 5), hills=lambda x, y: 0.0):
    """Sole and body of the mule, frame by frame."""
    m = beast.Mule.__new__(beast.Mule); m.walk, m.speed, m.period, m.height = walk, 1.05, 1.22, hills; m.stride = m.speed * m.period; m.path = np.array([(0., 0.), (2., 6.)]); m.along = np.r_[0, norm := np.linalg.norm(m.path[1])]; m.length = norm; m.leg = {n: dict(under=.2 if n[0] == 'h' else .14, sole=np.array([x, y, 0.]), toe=y + .06, heel=y - .06) for n, x, y in (('foreL', .12, .5), ('foreR', -.12, .5), ('hindL', .12, -.6), ('hindR', -.12, -.6))}; P = []
    for f in range(int(secs * FPS)):
        t = f / FPS; b = m.beat(t)[0]; c, hd = m.spot(b); Z = beast.turn(beast.Z, hd); now = [np.r_[c, 0] + Z @ np.array(q) for q in ((0, 0, 1.1), (.2, .5, 1.3), (-.2, .5, 1.3), (0, -.7, 1.2), (0, .9, 1.6), (0, .9, 1.7))]
        for n, L in m.leg.items():
            pos, pitch, h, down, _ = m.foot(n, t, b, m.final()); Rz, Rx = beast.turn(beast.Z, h), beast.turn(beast.X, pitch); ends = [(Rx @ np.r_[0, e - L['sole'][1], 0])[2] for e in (L['toe'], L['heel'])]; at = np.r_[pos[:2], hills(*pos[:2]) + max(pos[2], 0) - min(ends + [0])]; now += [at + Rz @ Rx @ np.array(q) for q in ((-.03, .06, 0), (.03, .06, 0), (-.03, -.06, 0), (.03, -.06, 0), (0, 0, .1))]
        P.append(now)
    return np.array(P)


W = mule(); T = np.arange(len(W)) / FPS; on = np.minimum(T, 5)[:, None]; way = np.array([2., 6., 0]) / math.hypot(2, 6); hill = lambda x, y: .15 * np.sin(np.asarray(x) * .9) + .1 * np.asarray(y) * .3; up = mule(hills=lambda x, y: float(hill(x, y)))
def put(P, f, to, by): Q = P.copy(); Q[f:to] += by; return Q
step = mule(8, (0, 60)); a = 48; long = 1.22 * FPS  # one stride, 29 frames, made to fit exactly
spot = np.array([[np.interp(a + k * long / 29, np.arange(len(step)), step[:, i, j] - way[j] * 1.05 * np.arange(len(step)) / FPS) for j in range(3)] for k in range(30) for i in range(step.shape[1])]).reshape(30, -1, 3); spot[29] = spot[0]
ball = np.array([[(0, 0, max(0, abs(math.cos(t * 4)) * .5) + r) for r in (0, .1)] + [(.05, 0, abs(math.cos(t * 4)) * .5 + .05)] for t in T])
for k, s in {'the mule\'s walk': said(W), 'the same over hills': said(up, hill), 'a bouncing ball': said(ball), 'a walk on the spot, looped': said(spot[:29], loop=True).replace(said(spot[:29]), '')}.items():
    if s: bad.append(f'{k} is fine, and it said: {s}')
if not 1.0 < float((said(spot[:29]) + ' at 0 m/s').split(' at ')[1].split(' m/s')[0]) < 1.1: bad.append(f'a walk of 1.05 m/s on the spot, and it said: {said(spot[:29]) or "nothing"}')
for want, what, s in (('a foot slides', 'carried along a sixth too fast', said(W + way * on[..., None] * 1.05 * .16)), ('faster than it is carried', 'carried along a fifth too slowly', said(W - way * on[..., None] * 1.05 * .2)), ('jumps', 'two poses that don\'t meet', said(put(W, 60, 999, np.array([0, 0, .12]) * (W[60:, :, 2:] > .5)))), ('single frame', 'one frame out of place', said(put(W, 70, 71, (.15, 0, 0)))),
                      ('deep in the ground', 'a walk 5 cm too low', said(W - (0, 0, .05))), ('the loop jumps', 'a loop cut too early', said(spot[:22], loop=True)), ('halts for a frame', 'a loop with its first frame twice', said(spot, loop=True)), ('let it breathe', 'an animal that freezes', said(mule(8), alive=True))):
    if want not in s: bad.append(f'{what}: it should have said "{want}" and said "{s or "nothing"}"')
# legs that swing like a pair of scissors under a body carried by a number of its own; the same legs with steps that fit; and when-steps-shrink-they-come-quicker
def legs(v, step, pace, lift=.0, up=0.):
    """Four points under a body 1 m high: each goes to and fro by `step`, `pace` radians a second, while the body goes at v."""
    return np.array([[(0, v * t, 1), (0, v * t, .5)] + [(x, v * t + y + step * math.asin(math.sin(pace * t + e)) * 2 / math.pi, up + lift * max(0, math.cos(pace * t + e))) for x, y, e in ((.1, .3, 0), (-.1, .3, math.pi), (.1, -.3, math.pi), (-.1, -.3, 0))] for t in np.arange(120) / FPS])
fit = lambda v, step: math.pi / 2 * v / step  # the pace at which a foot goes back as fast as the body goes forward
for want, what, s in (('glides', 'legs that swing at a pace of their own', said(legs(2.4, .2, 4))), ('on air', 'feet that never come down', said(legs(1.2, .2, fit(1.2, .2), .06, .12))), ('', 'the same legs at the pace that fits', said(legs(1.2, .2, fit(1.2, .2), .06)))):
    if (want not in s) if want else s: bad.append(f'{what}: it should have said "{want or "nothing"}" and said "{s or "nothing"}"')
for v in (.3, .6, 1.2):  # at a quarter, half and full speed: steps alone made shorter, then shorter and quicker by the root of it
    k = v / 1.2; short, root = said(legs(v, .2 * k, fit(1.2, .2) * k, .06)), said(legs(v, .2 * k ** .5, fit(1.2, .2) * k ** .5, .06))
    if root or not short and k < 1: bad.append(f'at {v} m/s: shorter steps alone said "{short or "nothing"}", shorter and quicker ones "{root or "nothing"}"')
# what has no legs, though it turns or winds along the ground; the mule at a game's rate; and a jump of 3 cm
S = np.arange(72) / FPS; top = np.array([[beast.turn(beast.Z, 700 * t) @ np.array(q) + [.2 * t, 0, 0] for q in ((-.2, -.2, 0), (.2, -.2, 0), (.2, .2, 0), (-.2, .2, .4))] for t in S]); snake = np.array([[(.15 * math.sin(5 * t - y * 6), y + .5 * t, 0) for y in np.linspace(0, 1.5, 20)] for t in S])
for k, s in (('a spinning top', said(top)), ('a snake', said(snake))): s and bad.append(f'{k} is fine, and it said: {s}')
if 'jumps' not in said(put(W, 60, 999, (0, 0, .03))): bad.append('a jump of 3 cm goes by')
FPS = 60; s = said(mule()); FPS = 24
if s: bad.append(f'the mule at 60 frames a second is fine, and it said: {s}')
# a game's own, through tools/track.mjs: a canvas and three.js
import subprocess
JS = '''import { watch, pen, pointsOf } from './tools/track.mjs'; const p = pen();
const ewe = k => ({ unit: 'px', say: false, seconds: 2, frame: t => { p.clear(); p.save(); p.translate(40 + 30 * t, 0); p.scale(2, 2); for (const e of [0, Math.PI]) { const u = t * 6 + e; p.moveTo(0, -12); p.lineTo(Math.asin(Math.sin(u)) * k, -Math.max(0, Math.cos(u)) * 2); } p.restore(); return p.points; } });
const T = await import('three'), g = new T.Group(), b = new T.Mesh(new T.BoxGeometry(.4, .4, .4)); b.position.y = .2; g.add(b); const box = wrong => ({ say: false, seconds: 1, frame: t => { g.position.set(t, wrong && t > .5 ? .3 : 0, 0); return pointsOf(g); } });
console.log(JSON.stringify([await watch('ewe', ewe(2.5)), await watch('ewe', ewe(1)), await watch('box', box(false)), await watch('box', box(true))]));'''
if os.path.exists(os.path.join(H, '..', 'node_modules', 'three')):
    import json; r = subprocess.run(['node', '--input-type=module', '-e', JS], cwd=os.path.join(H, '..'), capture_output=True, text=True); G = json.loads(r.stdout) if r.returncode == 0 else [r.stderr[-300:]] * 4
    for want, s in zip(('', 'ewe', '', 'box jumps'), G):
        if (want not in s) if want else s: bad.append(f'a game: it should have said "{want or "nothing"}" and said "{s or "nothing"}"')
# a film: something falls, something is carried by keys, a hand holds the camera, and there is a cut; then the same with a box that jumps and a camera that does
def film(wrong):
    f = studio.Film('t', size=(100, 100), fps=24, seconds=2); f.box((6, 6, .1), (0, 0, -.05), name='ground', bevel=0); b = f.box((.3, .3, .3), (0, 0, .6), name='box', bevel=0)
    for k in range(1, 50): t = (k - 1) / 24; b.location = (.5 * t, 0, .6 + .1 * math.sin(3 * t) + (.2 if wrong and k > 30 else 0)); b.keyframe_insert('location', frame=k)
    f.camera([(0, (0, -4, 1), (0, 0, .5)), (1, (.4, -4, 1), (0, 0, .5))], shake=.006, cut=0); c = f.camera([(1, (3, -2, 1), (0, 0, .5)), (2, (3, -2.4, 1), (0, 0, .5))], shake=.006, cut=1)
    if wrong:
        for k in range(36, 50): f.scene.frame_set(k); c.location = c.location + studio.Vector((.3, 0, 0)); c.keyframe_insert('location', frame=k)
    F, who = moves.scene(f.scene, [o for o in f.scene.objects if o.type == 'MESH'], range(1, 49), cuts=[t for t, _ in f.cuts]); return ' / '.join(w for _, w in F), who
s, who = film(False)
if s or who != ['box']: bad.append(f'the film is fine and only its box moves; it named {who} and said: {s}')
s, _ = film(True)
for want in ('box jumps', 'the camera jumps'):
    if want not in s: bad.append(f'the spoilt film: it should have said "{want}" and said "{s or "nothing"}"')
print('\n'.join(['WRONG:', *bad]) if bad else 'movement is seen: quiet about 14 good ones, and it named what was wrong with all 17 spoilt ones'); sys.exit(bool(bad))
