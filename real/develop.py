"""Turns a render's raw light into what a camera would have written: develop(light, ...) -> 8-bit picture. Order matters, and is the order in a camera:
lens (soft, a little glare, colours a hair apart at the edges, darker corners) -> sensor (photon grain, clipping) -> the camera's own cooking (colour noise smeared away, sharpening, tone curve) -> JPEG.
light: height x width x 3, linear, from an EXR. width: the size it will be SEEN at; always give it, so the grain survives. meter: 1 and the camera finds its own exposure and iso, as phones do (2: a simple one, that looks at the middle and lets the rest burn); ev is then only a correction. ev: stops brighter. iso: grain (100 clean, 800 a dim room, 3200 a phone at night). room: how bright the light can get before it clips, where .18 is middle grey (2.2 is about 3.6 stops over; white china should land near 200, not 245). balance: how much of the light's own colour the camera takes out (0 none, 1 all; a phone about .9). card: kelvin; the photographer set the colour from a grey card under that light. wells: how much light a pixel holds (24000 a phone, 80000 a big sensor, 11000 a toy). slow: the least light it can work with, f-number squared over the longest exposure. shake: a hand's movement. mono, silver: black and white, and how coarse its grain. stamp: words a security camera writes in the corner. frame, caption: an instant picture's white card, and what somebody wrote on it. speckle: false colour in the grain (0 for a good camera in good light, about .7 for a phone). Every number is per 1000 pixels of width, so sizes match."""
import io
import numpy as np
from scipy.ndimage import gaussian_filter, zoom


# The colour of a glowing thing, green = 1, from 11000 K to 1900 K, by its mired (a million over the kelvin): the line every bulb, sun and sky lies near
MIRED = np.array([1e6 / k for k in (11000, 9000, 7500, 6500, 5500, 4800, 4000, 3500, 3000, 2700, 2300, 1900)])
LIGHT = np.array([(0.852, 1, 1.512), (0.911, 1, 1.351), (0.984, 1, 1.188), (1.06, 1, 1.052), (1.177, 1, 0.888), (1.303, 1, 0.754), (1.531, 1, 0.578), (1.752, 1, 0.454), (2.089, 1, 0.322), (2.396, 1, 0.24), (3.048, 1, 0.124), (4.314, 1, 0.02)])


def _blur(a, s): return gaussian_filter(a, (s, s, 0))


def _spread(a, k):  # scales one colour about the middle by a hair
    h, w = a.shape; y, x = np.mgrid[0:h, 0:w].astype(float); y, x = (y - h / 2) * k + h / 2, (x - w / 2) * k + w / 2; from scipy.ndimage import map_coordinates; return map_coordinates(a, [y, x], order=1, mode='nearest')


# Cameras people really own. Pass camera='phone' and so on; anything given by hand wins.
CAMERAS = dict(
    studio=dict(card=5600, meter=1, iso=64, wells=80000, soft=.16, sharpen=.35, halo=.7, glare=.012, fringe=.05, corners=.05, black=.004, room=3.2, contrast=1.04, jpeg=97),                  # the best there is, on a stand, its colour set from a grey card under the flashes
    ds=dict(soft=2.0, sharpen=1.5, halo=1.7, smear=.5, speckle=.8, balance=.55, meter=1, wells=11000, slow=60, shake=3.5, room=.75, contrast=1.12, colour=.80, fringe=2.2, corners=.8, glare=.10, black=.05, jpeg=52, width=640),
    doorbell=dict(soft=1.0, sharpen=1.7, halo=1.9, smear=.75, speckle=.25, balance=.6, meter=1, wells=26000, slow=40, room=1.05, contrast=1.05, colour=.75, fringe=1.4, corners=.6, glare=.07, black=.035, jpeg=34, width=1280),      # sharpened by a machine that has never seen a photograph, then squeezed down a phone line; stamp='...' writes across it
    cheap=dict(soft=1.5, sharpen=1.7, halo=2.0, smear=.7, speckle=.9, balance=.45, meter=2, wells=7000, slow=118, shake=1.6, room=.85, contrast=1.15, colour=.92, fringe=1.6, corners=.75, glare=.09, black=.03, jpeg=60, width=1600),      # a cheap phone of about 2010: whites burn, darks smear, and the colour of the light is anybody's guess
    instant=dict(soft=1.25, sharpen=0, silver=.012, balance=0, meter=1, wells=40000, slow=640, room=1.5, contrast=1.18, colour=.80, fringe=.8, corners=.7, glare=.11, black=.075, jpeg=93, fade=(.045, .030, .060), frame=1, width=1100),      # film that develops in the hand: soft, milky in the darks, its colours a little tired
    bw35=dict(mono=1, silver=.034, meter=1, soft=.42, sharpen=0, glare=.045, fringe=0, corners=.45, black=.035, room=3.4, contrast=1.16, jpeg=95),      # black and white film: grain that is the picture itself, and bright things that bleed
         # a Nintendo DSi: 640 x 480, a pinhead of a sensor, no flash
    slr=dict(),                                                                                                       # a good camera in careful hands: the look that gave round two away
    phone=dict(soft=.75, sharpen=1.0, halo=1.2, smear=.55, speckle=.7, balance=.9, meter=1, room=1.35, contrast=1.08, colour=1.08, corners=.25, black=.02, jpeg=84),        # small sensor: noise, then software that wipes it into smears and sharpens the edges back
    compact=dict(soft=.7, sharpen=.8, halo=1.2, smear=.25, speckle=.7, balance=.75, meter=1, room=1.15, contrast=1.15, colour=1.05, fringe=.8, corners=.55, black=.015, jpeg=86),      # a pocket camera: clips early, coloured edges
    old=dict(soft=.85, sharpen=.9, halo=1.2, smear=.1, speckle=.7, balance=.65, meter=1, room=1.05, contrast=1.1, colour=.95, fringe=1.0, corners=.6, black=.03, jpeg=78))


def camera(kind, light, **own): return develop(light, **{**CAMERAS[kind], **own})


def develop(light, width=0, halo=.9, smear=0.0, ev=0.0, iso=0, warm=0.0, soft=.45, glare=.035, fringe=.35, corners=.35, black=.012, contrast=1.0, colour=1.0, sharpen=.55, room=2.2, seed=0, jpeg=90, speckle=0.0, balance=0.0, meter=0, card=0, wells=24000, slow=97.2, shake=0.0, mono=0, silver=0.0, stamp='', fade=None, frame=0, caption=''):
    if meter:  # the camera sets its own exposure, as they all do, so lights can keep their real strength from noon to one dim bulb. ev is then the photographer's correction
        y = np.nan_to_num(np.asarray(light, float)[::3, ::3, :3], posinf=6e4) @ [.2126, .7152, .0722]; h, w = y.shape; v, u = np.mgrid[-1:1:h * 1j, -1:1:w * 1j]; k = 1 / (1 + (1.5 if meter == 1 else 9) * (u * u + v * v)); y = np.maximum(y, 1e-7); m = float(np.exp((np.log(y) * k).sum() / k.sum())); m = (m * float((np.minimum(y, 12 * m) * k).sum() / k.sum())) ** .5
        key = .22 * float(np.clip((m * 100 / 2) ** .22, .12, 1)); gain = min(key / m, 2.6 * room / float(np.percentile(y, 98.5))) if m * 100 > .5 and meter == 1 else key / m; ev += np.log2(gain); iso = iso or float(np.clip(12.5 * slow * gain / .18 / 100, 50, 6400))  # (dark places stay darker; the darker it is, the more grain)
    iso = iso or 400; a = np.minimum(np.maximum(np.nan_to_num(np.asarray(light, float)[..., :3], posinf=6e4), 0) * 2 ** ev, 400); h, w = a.shape[:2]; u = w / 1000; g = np.random.default_rng(seed)
    if width and width < w:  # shrink the light, not the picture: grain added first and shrunk after is averaged away, and the smooth parts come out like glass (the user saw it at once)
        from PIL import Image; H = round(h * width / w); a = np.stack([np.asarray(Image.fromarray(a[..., c].astype(np.float32)).resize((int(width), H), Image.BOX if w % width == 0 else Image.LANCZOS), float) for c in range(3)], 2); a = np.maximum(a, 0); h, w = a.shape[:2]; u = w / 1000
    wb = np.ones(3)
    if card: c = np.array([np.interp(1e6 / card, MIRED, LIGHT[:, k]) for k in range(3)]); wb = (c @ [.2126, .7152, .0722]) / c
    if balance:  # the camera guesses the colour of the light from the brightest things it sees and takes out part of it. Never all: that is why a room lit by a bulb stays yellow, and a window beside it goes blue
        q = a[::4, ::4].reshape(-1, 3); q = q[(q.max(1) < 1.2) & (q.max(1) > .02)]; e = (q ** 6).mean(0) ** (1 / 6) if len(q) > 50 else wb; r = np.log(np.maximum(e / e[1], .02))
        K = np.arange(1e6 / 11000, 1e6 / 2300, 4.0); T = np.stack([np.interp(K, MIRED, np.log(LIGHT[:, k])) for k in range(3)], 1); k = int(((T - r) ** 2 @ [1, 0, .5]).argmin())  # the nearest real light (by its place between blue and orange), so a brown table doesn't turn the room green
        c = np.exp(T[k]); c /= c @ [.2126, .7152, .0722]; wb = np.clip(c ** -balance, .3, 5)
    a *= np.array([2 ** (warm * .25), 1, 2 ** (-warm * .35)]) * wb
    # the lens
    a = a * (1 - glare) + glare * (.6 * _blur(np.minimum(a, 40), 9 * u) + .4 * _blur(np.minimum(a, 40), 60 * u)); a = _blur(a, soft * u)
    if shake:  # a hand that moved while the shutter was open
        n = max(2, int(np.ceil(shake * u * 2))); t = np.linspace(-.5, .5, n) * shake * u; from scipy.ndimage import shift as move; a = sum(move(a, (d * .55 + .18 * shake * u * np.sin(d * 2), d, 0), order=1, mode='nearest') for d in t) / n
    if fringe: a[..., 0], a[..., 2] = _spread(a[..., 0], 1 - fringe / 1000), _spread(a[..., 2], 1 + fringe / 1000)
    y, x = np.mgrid[-1:1:h * 1j, -1:1:w * 1j]; r2 = (x * x + (y * h / w) ** 2) / (1 + (h / w) ** 2); a *= (2 ** (-corners * r2 * (1 + .5 * r2)))[..., None]
    if mono: a = np.repeat((a @ [.34, .48, .18])[..., None], 3, 2)
    # the sensor: light comes in lumps (grain grows with the root of the light), plus a floor of its own; blue is the noisiest once white is balanced
    full = wells * 100 / iso; gain = np.array([1.25, 1.0, 1.55]) * wb; e = np.minimum(a, room) * full / gain; e = e + np.sqrt(np.maximum(e, 0)) * g.normal(size=a.shape) + (2.2 + .004 * iso ** .8) * g.normal(size=a.shape); n = np.minimum(e * gain / full, room); stray = n - np.minimum(a, room)
    # neighbours share what they saw (each pixel has one colour of its own), and the camera wipes colour noise harder than grain
    n = _blur(n, .45 * max(1, u * .8)); l = n @ [.25, .6, .15]; c = n - l[..., None]; c = _blur(c, 1.1 * u)
    if speckle: s = max(.9, 1.1 * u); q = _blur(stray - (stray @ [.25, .6, .15])[..., None], s); c = c + speckle * 1 / float(wb.max()) * 2 * np.sqrt(np.pi) * s * q  # blotches of false colour, a pixel or two wide (wiped harder when a yellow room has made it push the blue): every small camera leaves some, and all four of our first pictures had less than nine in ten real snapshots
    if smear:  # noise reduction: where there is little going on, detail and noise go together
        q = gaussian_filter(l, 1.3 * u); act = np.sqrt(np.maximum(gaussian_filter((l - q) ** 2, 2.5 * u), 0)) / (q + .02); k = smear / (1 + (act / .07) ** 2); l = l * (1 - k) + q * k
    l = l + sharpen * np.clip(l - gaussian_filter(l, halo * u), -.12, .12); n = np.maximum(l[..., None] + c, 0)
    # tone: middle grey stays put, bright parts roll off a little and then clip, darks sink but never to nothing
    t = np.log2(np.maximum(n, 1e-5) / .18); s = 1 / (1 + np.exp(-(t * .80 * contrast + .02))); lo, hi = (1 / (1 + np.exp(-(np.log2(v / .18) * .80 * contrast + .02))) for v in (.0012, room)); s = np.clip((s - lo) / (hi - lo), 0, 1); mid = (1 / (1 + np.exp(-.02)) - lo) / (hi - lo); s = s ** (np.log(.46) / np.log(mid)); s = black + (1 - black) * s
    if fade: s = np.array(fade) + s * (1 - np.array(fade) * [1.4, 1.5, 2.6])
    if silver: k = max(.6, .62 * u); q = _blur(g.normal(size=(*s.shape[:2], 1)), k) * k * 3.545 * .7 + _blur(g.normal(size=(*s.shape[:2], 1)), 2.2 * k) * 2.2 * k * 3.545 * .3; s = np.clip(s + silver * q * (.35 + 2.6 * s * (1 - s)), 0, 1)  # clumps of silver, thickest in the greys
    if stamp:
        from PIL import Image, ImageDraw, ImageFont; import glob; h_, w_ = s.shape[:2]; im = Image.new('L', (w_, h_)); f = ImageFont.load_default(size=int(w_ * .021)); ImageDraw.Draw(im).text((w_ * .02, h_ * .025), stamp, fill=235, font=f, stroke_width=0); k = np.asarray(im, float)[..., None] / 255; dark = np.asarray(im.transform(im.size, Image.AFFINE, (1, 0, -1.5, 0, 1, -1.5)), float)[..., None] / 255; s = s * (1 - .7 * dark) * (1 - k) + k
    m = s @ [.3, .59, .11]; s = m[..., None] + (s - m[..., None]) * colour * (1 - .35 * np.clip((m - .8) / .2, 0, 1))[..., None]; p = (np.clip(s, 0, 1) * 255 + g.random(s.shape) * .9).astype(np.uint8)
    if frame:  # the white card an instant picture comes in, and whatever somebody wrote on it (caption=)
        from PIL import Image, ImageDraw, ImageFont; import glob, os; h_, w_ = p.shape[:2]; e = round(w_ * .062); im = Image.new('RGB', (w_ + 2 * e, h_ + e + round(w_ * .235)), (236, 234, 227)); im.paste(Image.fromarray(p), (e, e))
        if caption: f = glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '.cache', 'fonts', 'NothingYouCouldDo*.ttf')); f = ImageFont.truetype(f[0], round(w_ * .062)) if f else ImageFont.load_default(size=round(w_ * .06)); t = Image.new('L', im.size); ImageDraw.Draw(t).text((im.width * .5, h_ + e + w_ * .125), caption, fill=225, font=f, anchor='mm'); t = t.rotate(1.3, center=(im.width / 2, h_), resample=Image.BICUBIC); im.paste((28, 30, 52), mask=t)
        p = np.clip(np.asarray(im, float) + g.normal(0, 1.1, (*im.size[::-1], 1)), 0, 255).astype(np.uint8)
    if not jpeg: return p
    from PIL import Image; b = io.BytesIO(); Image.fromarray(p).save(b, 'JPEG', quality=jpeg, subsampling=2); return np.asarray(Image.open(b))
