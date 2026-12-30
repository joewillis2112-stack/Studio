"""One 3D picture drawn in a browser alone, then two: before, one after the other; after, side by side. Worth it if two take less than 1.6 times as long as one. (Whole browser tests, 2026-12-29: 33 s for one, 34 s for two at once, and both passed. Blender's renders use every core already and gain less: four in 19 s against 30.)"""
import os, subprocess, sys, tempfile, time
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); T = tempfile.mkdtemp(); shots = os.path.join(T, 's.mjs')
open(shots, 'w').write("export default async ({ boot, view, shot }) => { await boot(false); await view(-6, -9, 20, -4); await shot(''); };")
job = lambda n: subprocess.Popen(['node', 'world/look.mjs', 'long_dusk', shots, os.path.join(T, f'{n}.png'), '--size', '480x270'], cwd=R, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
def took(f): t = time.time(); f(); return time.time() - t
def turns(): assert job(1).wait() == 0; assert job(2).wait() == 0
def both(): a, b = job(1), job(2); assert a.wait() == 0 and b.wait() == 0
one = min(took(lambda: job(0).wait()) for _ in range(2)); two = took(dict(before=turns, after=both)[sys.argv[1]])
print(f'one 3D picture {one:.0f} s, two {two:.0f} s: {two / one:.1f} times as long'); sys.exit(two / one > 1.6)
