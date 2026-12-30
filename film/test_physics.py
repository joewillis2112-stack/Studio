"""The checks that keep pictures honest, checked: each must fail on something wrong before it may pass on something right."""
import contextlib, io, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np, studio
f = studio.Film('test', size=(100, 100), fps=24, seconds=1 / 24); top = f.box((1, 1, .02), (0, 0, -.01), (0, 0, 0), None, bevel=0); g = np.random.default_rng(1); fail = []
B = [f.box((.04, .03, .02), (g.normal() * .05, g.normal() * .05, .05 + .05 * k), tuple(g.uniform(0, 360, 3)), None, bevel=0, name=f'b{k}') for k in range(8)]; bpy.context.view_layer.update()
if not f.physical(B, [top], say=False): fail.append('floating boxes were passed')
B = f.drop(B, [top], seconds=2.0)
if f.physical(B, [top]): fail.append('settled boxes were not passed')
a = f.box((.04, .04, .04), (.4, .4, .02), (0, 0, 0), None, bevel=0, name='a'); b = f.box((.04, .04, .04), (.42, .41, .02), (0, 0, 0), None, bevel=0, name='b'); bpy.context.view_layer.update()
if not any(x[1] == 'passes through' for x in f.physical([a, b], [top], say=False)): fail.append('two boxes in one place were passed')
f.sky('small_workshop', '8k', strength=.42, turn=-207); f.window((1.05, .8, .62), (0, 0, 0), (.8, 1.0), power=62)
if f.agree(): fail.append('a room lit from the wrong side was passed')
f.sky('small_workshop', '8k', strength=1.2, turn=-207, seen=.35, cap=4)
if not f.agree(): fail.append('a room with one light was not passed')
# what falls past the thing it was meant for is said
g = studio.Film('edge', size=(100, 100), fps=24, seconds=1 / 24); tray = g.box((.2, .2, .02), (0, 0, .5), (0, 0, 0), None, bevel=0, name='tray'); pair = [g.box((.03, .03, .03), (x, 0, .6), (0, 0, 0), None, bevel=0, name=n) for x, n in ((0, 'stays'), (.4, 'misses'))]
with contextlib.redirect_stdout(io.StringIO()) as said: left = g.drop(pair, [tray], seconds=1.2)
if [o.name for o in left] != ['stays'] or 'misses fell off' not in said.getvalue(): fail.append('something fell past its table and nobody was told')
# landing on a triangle past number 2,097,152 (2 to the 21st) is not the end of the program
g = studio.Film('street', size=(100, 100), fps=24, seconds=1 / 24); m = bpy.data.meshes.new('street'); n = 1130; xy = np.linspace(-5, 5, n); V = np.stack([*np.meshgrid(xy, xy), np.zeros((n, n))], -1).reshape(-1, 3); q = (np.arange(n - 1)[:, None] * n + np.arange(n - 1)).ravel(); m.vertices.add(n * n); m.vertices.foreach_set('co', V.ravel()); Q = np.c_[q, q + 1, q + n + 1, q + n]; m.loops.add(Q.size); m.loops.foreach_set('vertex_index', Q.ravel()); m.polygons.add(len(Q)); m.polygons.foreach_set('loop_start', np.arange(0, Q.size, 4)); m.update()
street = bpy.data.objects.new('street', m); g.scene.collection.objects.link(street); cup = g.box((.05, .05, .1), (1, 4.5, .4), (20, 30, 0), None, bevel=0, name='cup'); bpy.context.view_layer.update(); import random; cup.location.x += random.random() / 1000; bpy.context.view_layer.update()  # (moved a hair each time, or it comes out of the cache)
if [o.name for o in g.drop([cup], [street], seconds=1.0)] != ['cup'] or not -.002 < g._points(cup)[:, 2].min() < .004: fail.append('a cup did not come to rest on a finely made street')
# a glass faces outwards whichever way round it is drawn, or it renders like polished metal
g = studio.Film('glass', size=(100, 100), fps=24, seconds=1 / 24); P = [(0, .006), (.03, .008), (.034, .095), (.037, .095), (.032, 0), (0, 0)]
for way, prof in (('inside first', P), ('outside first', P[::-1])):
    o = g.lathe('glass', prof); V = g._points(o); out = np.mean([float(np.dot(np.array(f.normal)[:2], V[list(f.vertices)].mean(0)[:2])) > 0 for f in o.data.polygons if abs(f.normal.z) < .5 and np.linalg.norm(V[list(f.vertices)].mean(0)[:2]) > .0335])
    if out < .95: fail.append(f'a glass drawn {way} faces inwards')
# what every look says by itself: a crate that hovers, one sunk in the ground, one standing right, one hanging on a rope, two in one place, and shapes made here
def scene(*crates, extra=None):
    g = studio.Film('look', size=(100, 100), fps=24, seconds=1 / 24); g.box((6, 6, .1), (0, 0, -.05), (0, 0, 0), None, bevel=0, name='ground'); r = [g.model('wooden_crate_01', at, turn=20) for at in crates]; extra and extra(g, r); g.camera([(0, (0, -4, 1.5), (0, 0, .2))]); return ' / '.join(g.look_over())
def rope(g, r): r[0].location.z = .8; bpy.context.view_layer.update(); P = g._points(r[0]); top = P[P[:, 2].argmax()]; g.tube([tuple(top), (top[0], top[1], 3)], .01)
def table(g, r): [g.box((.04, .04, .4), (x, y, .2), (0, 0, 0), None, name='leg') for x in (1, 1.6) for y in (0, .5)]; g.box((.7, .6, .03), (1.3, .25, .415), (0, 0, 0), None, name='board'); g.box((.1, .1, .1), (1.3, .25, .50), (0, 0, 0), None, name='cup')
for want, said in (('hovers', scene((0, 0, .05))), ('deep in ground', scene((0, 0, -.12))), ('', scene((0, 0, 0))), ('', scene((0, 0, 0), extra=rope)), ('passes through', scene((0, 0, 0), (.1, .05, 0))), ('cup hovers', scene(extra=table)),
                   ('', scene((0, 0, .4), extra=lambda g, r: g.drop(r, [g.scene.objects['ground']], seconds=1.5)))):
    if (want not in said) if want else said: fail.append(f'the look-over should have said "{want or "nothing"}" and said "{said}"')
print('all well' if not fail else 'WRONG: ' + '; '.join(fail)); sys.exit(bool(fail))
