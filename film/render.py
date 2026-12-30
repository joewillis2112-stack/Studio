"""Renders a film.  .cache/film/venv/bin/python film/render.py film/films/x.py [options]
  --still 40        one frame (or several: 1,40,80)
  --size 50         percent of the film's size
  --samples 16      fewer is faster and rougher
  --frames 1-48     a part of the film; frames already rendered are kept, so a stopped render carries on
  --take NAME       one of the film's TAKES: the same set, another light and camera (films/cakes.py)
  --out dir         default: build/film/<name>
Prints the time each frame took. film/cut.sh turns the frames into a video."""
import argparse, importlib.util, os, sys, time
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), 'films')]  # (a film can use another film's set)
import bpy
import studio

def develop_exr(exr, out, **camera):
    import numpy as np
    from PIL import Image
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'real'))
    import develop
    i = bpy.data.images.load(exr); i.colorspace_settings.name = 'Non-Color'; w, h = i.size; a = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(a); bpy.data.images.remove(i); a = a.reshape(h, w, 4)[::-1, :, :3]
    kind = camera.pop('camera', 'slr'); Image.fromarray(develop.camera(kind, a, **camera)).save(out, quality=95, subsampling=0)


if sys.argv[1] == 'develop':  # python film/render.py develop raw.exr out.jpg ev=.3 iso=800
    develop_exr(sys.argv[2], sys.argv[3], **{k: float(v) if k != 'camera' else v for k, v in (x.split('=') for x in sys.argv[4:])}); sys.exit()
a = argparse.ArgumentParser()
a.add_argument('film'); a.add_argument('--still'); a.add_argument('--size', type=int, default=100); a.add_argument('--samples', type=int)
a.add_argument('--frames'); a.add_argument('--out'); a.add_argument('--save'); a.add_argument('--again', action='store_true'); a.add_argument('--clay', action='store_true'); a.add_argument('--take', default='')
a = a.parse_args()
name = os.path.splitext(os.path.basename(a.film))[0]
spec = importlib.util.spec_from_file_location(name, a.film)
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
t = time.time()
film = studio.Film(name, **{**getattr(mod, 'FILM', {}), **getattr(mod, 'TAKES', {}).get(a.take, {})}); film.take = a.take
if a.take: name += '_' + a.take
mod.build(film)
was, now = film.lighten()
if now < was: print(f'{was / 1e6:.0f} million faces are more than this machine can draw: leaves and needles thinned, down to {now / 1e6:.0f}')
s = film.scene
if a.samples: s.cycles.samples = a.samples
heavy = sum(i.size[0] * i.size[1] * 4 * (4 if i.is_float else 1) for i in bpy.data.images if i.users) / 2 ** 30  # what the pictures on things take in memory once they are open
if heavy > 5: s.render.use_simplify = True; s.cycles.texture_limit_render = '1024'; print(f'the pictures on things would take {heavy:.0f} GB: drawn from at 1024 pixels each, or the machine runs out of memory')
if a.clay: s.view_layers[0].material_override = film.paint((.18, .18, .18), .75)  # (as dark as things really are, or the table throws up light it never would) everything plain grey: only the light is left to look at. Do this before judging any scene's light by eye
s.render.resolution_percentage = a.size
out = os.path.abspath(a.out or os.path.join(os.path.dirname(__file__), '..', 'build', 'film', name))
os.makedirs(out, exist_ok=True)
if a.save: bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.save))
print(f'built in {time.time() - t:.0f}s: {len(s.objects)} objects', flush=True)
if a.still: frames, kind = [int(x) for x in a.still.split(',')], 'still'
else:
    lo, hi = (int(x) for x in a.frames.split('-')) if a.frames else (1, film.frames)
    frames, kind = range(lo, hi + 1), 'frame'
if a.still and getattr(mod, 'ASKED', ''): print(f'asked for: {mod.ASKED}\n  (each thing in it: can somebody who was not told see it?)', flush=True)
if a.still: s.frame_set(frames[0]); film.look_over()  # (what a sharp eye would catch, without being asked)
for f in frames:
    path = os.path.join(out, f'{kind}_{f:04d}.png')
    if kind == 'frame' and os.path.exists(path) and not a.again: continue
    t = time.time()
    s.frame_set(f)
    if getattr(film, 'camera_faults', None) is not None:  # a photograph: keep the raw light beside it, so the camera's settings can be tried again without rendering (real/develop.py)
        s.render.filepath = path[:-4] + '.exr'
        bpy.ops.render.render(write_still=True)
        develop_exr(path[:-4] + '.exr', path[:-4] + '.jpg', **film.camera_faults)
        print(f"{kind} {f}: {time.time() - t:.1f}s  {path[:-4]}.jpg", flush=True)
        continue
    s.render.filepath = path + '.part.png'
    bpy.ops.render.render(write_still=True)
    os.replace(path + '.part.png', path)
    print(f'{kind} {f}: {time.time() - t:.1f}s  {path}', flush=True)
