"""One dim red bulb, never touched, in sunlight, in a room by day and in the dark: python film/test_light.py [percent of 1200x800] -> build/film/light.jpg
The user's own test (2026-12-28): by day "that color should still resonate ... at a realistic amount but the lighting wont be caused by this bulb. In a pitch black room this same bulb would be the main source of light and show even more color."
Fails if the bulb's own light isn't the same in all three, or if its colour doesn't grow as the room gets darker."""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, 'films'), os.path.join(H, '..', 'real')]
import bpy, studio, numpy as np
import develop
from PIL import Image
OUT = os.path.join(H, '..', 'build', 'film'); os.makedirs(OUT, exist_ok=True); size = int(sys.argv[1]) if len(sys.argv) > 1 else 25


def shot(when, on=True, percent=size, samples=20):
    import breakfast as B, four as F
    TOP = B.TOP; film = studio.Film('light', size=(1200, 800), fps=24, seconds=1 / 24); film.photo(samples=samples, camera='phone', width=1200)
    if when == 'sun': film.sky('lythwood_room', '4k', lux=9000, turn=163, cap=4); film.sun(38, -62, color='sun')
    if when == 'day': film.sky('lythwood_room', '4k', lux=120, turn=163, cap=4); film.window((-1.45, -.35, TOP + .75), (0, 0, TOP), (.7, .9), color='overcast')
    film.slab('laminate_floor', (2.2, .80), at=(0, F.BACK - .40, TOP), thick=.03, tile=1.1, deep=.0002, step=.01, bump=.15); F.tiles(film); F.bowl(film, (-.235, .12, TOP + .0002))
    film.lamp((0, .06, TOP + .062), color='red', dim=.1 if on else 0, globe=.045); B.lathe(film, 'foot', [(0, .018), (.026, .018), (.030, .014), (.034, 0), (0, 0)], film.paint((.7, .69, .66), .4, name='foot'), at=(0, .06, TOP + .0002))
    cup = film.paint((.71, .70, .66), .18, name='cup'); B.lathe(film, 'cup', B.curve([(0, .004), (.030, .003), (.036, .012), (.040, .05), (.041, .092), (.0395, .0945), (.038, .092), (.037, .05), (.033, .012), (0, .008)], 6), cup, 96, (.135, .035, TOP + .0002))
    film.camera([(0, (.0, -.46, TOP + .27), (.0, .07, TOP + .055))], focus=(0, .02, TOP + .06), roll=1.2)
    s = film.scene; s.render.resolution_percentage = percent; s.frame_set(1); s.render.filepath = os.path.join(OUT, f'light_{when}{"" if on else "_off"}.exr'); bpy.ops.render.render(write_still=True)
    i = bpy.data.images.load(s.render.filepath, check_existing=False); i.colorspace_settings.name = 'Non-Color'; w, h = i.size; a = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(a); a = a.reshape(h, w, 4)[::-1, :, :3].copy(); pic = develop.camera('phone', a, jpeg=0); Image.fromarray(pic).save(s.render.filepath[:-4] + '.jpg', quality=94)
    from bpy_extras.object_utils import world_to_camera_view as see; from mathutils import Vector
    p = see(s, s.camera, Vector((.1005, .022, TOP + .055))); x, y = int(p.x * w), int((1 - p.y) * h); r = max(2, w // 90); return a[y - r:y + r, x - r:x + r].reshape(-1, 3).mean(0), pic[y - r:y + r, x - r:x + r].reshape(-1, 3).mean(0)


if __name__ == '__main__':
    raw, seen = {}, {}
    for when in ('sun', 'day', 'dark'): raw[when], seen[when] = shot(when); print(f'{when:5} the cup beside the bulb: light {raw[when].round(3)}  in the picture {seen[when].round(0)}  red over green {seen[when][0] / max(1, seen[when][1]):.2f}', flush=True)
    s = Image.new('RGB', (sum(Image.open(os.path.join(OUT, f'light_{k}.jpg')).width + 8 for k in raw) - 8, Image.open(os.path.join(OUT, 'light_sun.jpg')).height), 'white'); x = 0
    for k in raw: i = Image.open(os.path.join(OUT, f'light_{k}.jpg')); s.paste(i, (x, 0)); x += i.width + 8
    s.save(os.path.join(OUT, 'light.jpg'), quality=94); q = [seen[k][0] / max(1, seen[k][1]) for k in raw]; ok = q[0] < q[1] < q[2] and q[2] > 2.5 and raw['dark'][0] > .001; print('light: a dim red bulb is', ' then '.join(f'{v:.2f}' for v in q), 'as red as green: ' + ('ok' if ok else 'WRONG')); sys.exit(0 if ok else 1)
