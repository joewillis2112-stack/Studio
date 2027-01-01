"""The far look and the close look, before anybody else takes them.
  python real/close.py --glance a.jpg b.jpg                   first: small as on a phone. Say what each is a picture of. If that isn't the thing that was asked for, no detail will save it
The close look: cuts a finished picture's busiest places out at full size, on one sheet, with the whole beside them.
  python real/close.py film/films/four.jpg                    eight places, numbered on the whole
  python real/close.py film/films/four.jpg --at .4,.5         the first place is there, from the left and the top, 0 to 1: say where the subject is, a dark or smooth one isn't busy
  python real/close.py film/films/four.jpg --beside lineup    and a row of places from real photographs, for comparison (a subject from real/gather.py)
Name what is wrong in each numbered place before saying the picture is finished. The sheet: build/close/NAME.jpg"""
import glob, os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, uniform_filter

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
W, H = 620, 420


def places(im, n, w=W, h=H, at=()):
    """The n busiest places of w by h, none over another, each with something in it. The corners and edges count as much as the middle."""
    a = np.asarray(im.convert('L'), np.float32); b = a - gaussian_filter(a, 12); s = np.log1p(uniform_filter(b * b, (h, w), mode='constant')); ih, iw = a.shape
    w, h = min(w, iw), min(h, ih); s = s[h // 2:ih - h // 2 + 1:8, w // 2:iw - w // 2 + 1:8].copy(); out = []
    for i in range(n):
        if not np.isfinite(s).any(): break
        y, x = np.unravel_index(np.argmax(s), s.shape) if i >= len(at) else (int(np.clip((at[i][1] * ih - h / 2) / 8, 0, s.shape[0] - 1)), int(np.clip((at[i][0] * iw - w / 2) / 8, 0, s.shape[1] - 1))); out.append((x * 8, y * 8, x * 8 + w, y * 8 + h)); Y, X = np.ogrid[:s.shape[0], :s.shape[1]]
        s[(np.abs(Y - y) * 8 < h * .7) & (np.abs(X - x) * 8 < w * .7)] = -np.inf
    return out


def sheet(path, beside=None, at=()):
    im = Image.open(path).convert('RGB'); P = places(im, 8, at=at); real = []
    if beside:
        R = sorted(f for f in glob.glob(os.path.join(ROOT, '.cache', 'real', beside, '**', '*.jpg'), recursive=True)); R = R[::max(1, len(R) // 3)][:3]
        for f in R: q = Image.open(f).convert('RGB'); b = places(q, 1); real += [q.crop(b[0])] if b else []
        if not real: print('no photographs of', beside, 'here: python real/gather.py', beside, '...')
    own = 1 + len(P) // 3; rows = own + bool(real); S = Image.new('RGB', (3 * W + 20, rows * H + 10 * (rows - 1)), 'white'); d = ImageDraw.Draw(S); k = min(W / im.width, H / im.height); S.paste(im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS), (0, 0))
    for i, b in enumerate(P, 1):
        x, y = i % 3 * (W + 10), i // 3 * (H + 10); S.paste(im.crop(b), (x, y)); d.rectangle([v * k for v in b], outline=(255, 0, 90), width=2)
        for q in ((b[0] * k + 4, b[1] * k + 3), (x + 5, y + 4)): d.rectangle([q[0] - 2, q[1] - 1, q[0] + 10, q[1] + 11], fill='white'); d.text(q, str(i), fill=(200, 0, 70))
    for i, q in enumerate(real): S.paste(q, (i * (W + 10), own * (H + 10))); d.text((i * (W + 10) + 6, own * (H + 10) + 4), 'REAL', fill=(0, 190, 60))
    os.makedirs(os.path.join(ROOT, 'build', 'close'), exist_ok=True); n = os.path.basename(path); n = os.path.basename(os.path.dirname(os.path.abspath(path))) + '.jpg' if n.startswith('still_') else n; out = os.path.join(ROOT, 'build', 'close', n); S.save(out, quality=92); return out, P



def glance(paths, side=172):
    """Every picture as small as it is first met."""
    n = min(7, len(paths)); S = Image.new('RGB', (n * (side + 8), -(-len(paths) // n) * (side + 8)), 'white')
    for i, p in enumerate(paths): q = Image.open(p).convert('RGB'); q.thumbnail((side, side), Image.LANCZOS); S.paste(q, (i % n * (side + 8), i // n * (side + 8)))
    os.makedirs(os.path.join(ROOT, 'build', 'close'), exist_ok=True); out = os.path.join(ROOT, 'build', 'close', 'glance.png'); S.save(out); return out


if __name__ == '__main__':
    A = sys.argv[1:]; b = A.pop(A.index('--beside') + 1) if '--beside' in A else None; at = []
    while '--at' in A: i = A.index('--at'); at.append(tuple(float(v) for v in A[i + 1].split(','))); del A[i:i + 2]
    A = [x for x in A if x != '--beside']
    if '--glance' in A: A.remove('--glance'); print(os.path.relpath(glance(A), ROOT) + ': what is each a picture of? Say it, then read the request again'); sys.exit()
    if not A: sys.exit(__doc__)
    for f in A: out, P = sheet(f, b, at); print(f'{os.path.relpath(out, ROOT)}: {len(P)} places at full size')
