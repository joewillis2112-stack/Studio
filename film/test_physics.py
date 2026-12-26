"""The checks that keep pictures honest, checked: each must fail on something wrong before it may pass on something right."""
import os, sys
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
print('all well' if not fail else 'WRONG: ' + '; '.join(fail)); sys.exit(bool(fail))
