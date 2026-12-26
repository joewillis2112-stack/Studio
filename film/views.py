"""What the camera will see behind the table, for several ways of turning a photographed room: python film/views.py HDRI_ID [30,75,120,165,210,255]  ->  build/film/views_ID.jpg
Choose by it before building: a background you can read, with the room's own window on the side your main light will come from. The number on each view is `turn=` for film.sky()."""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import bpy, numpy as np, studio
from PIL import Image, ImageDraw
id = sys.argv[1]; T = [int(x) for x in (sys.argv[2] if len(sys.argv) > 2 else '0,60,120,180,240,300').split(',')]; f = studio._files(id)['hdri']; r = studio._size(f, '4k'); i = bpy.data.images.load(studio._get(f[r]['hdr']['url'], os.path.join(studio.CACHE, id, f'{id}_{r}.hdr'))); w, h = i.size
a = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(a); a = a.reshape(h, w, 4)[::-1, :, :3][::2, ::2]; H_, W = a.shape[:2]; o = Image.new('RGB', (1860, 300 * -(-len(T) // 3))); d = ImageDraw.Draw(o)
for k, t in enumerate(T):
    c = int(((.5 - (90 + t) / 360) % 1) * W); half = int(W * 25 / 360); s = a[int(H_ * .5) - int(H_ * 6 / 180):int(H_ * .5) + int(H_ * 20 / 180)][:, np.arange(c - half, c + half) % W]; s = s / np.median(a) * .18; s = np.clip(s / (1 + s * .45) * 1.3, 0, 1) ** (1 / 2.2); o.paste(Image.fromarray((s * 255).astype(np.uint8)).resize((620, 300)), (k % 3 * 620, k // 3 * 300)); d.text((k % 3 * 620 + 6, k // 3 * 300 + 4), f'turn={t}', fill='yellow')
out = os.path.join(H, '..', 'build', 'film', f'views_{id}.jpg'); os.makedirs(os.path.dirname(out), exist_ok=True); o.save(out, quality=88); print(os.path.normpath(out))
