"""Round three's camera again, as somebody came across it: out of a box of old things, among postcards, a phone charger and a cold cup, photographed standing up to show a friend.
Nothing here was put down for the picture. The answer to "it looks like it was perfectly set up" (the user, 2026-12-26)."""
import bpy
import numpy as np
import breakfast as B

FILM = dict(size=(1536, 1024), fps=24, seconds=1 / 24)
TOP = B.TOP


def build(film):
    film.photo(samples=80, ev=-.85, camera='phone', width=1200, iso=640, warm=-.32, colour=.90, contrast=1.0, halo=1.0, sharpen=.85, smear=.25)  # a good phone, not a bad one
    film.sky('lythwood_room', '8k', strength=1.0, turn=163, seen=.8, cap=4); film.window((-1.15, -.75, TOP + 1.05), (0, 0, TOP), (.95, 1.2), power=95); film.lamp((.5, .5, TOP + 1.5), 9, (1, .80, .58), .12); film.agree((0, 0, TOP))
    top, _ = film.slab('oak_veneer_05', (1.7, 1.2), at=(0, .2, TOP), thick=.03, tile=1.0, deep=.0002, step=.002, bump=.15); film.weather([top], dust=.10, specks=.12, scuffs=.6, chips=0, soft=.4); film.set_down(); got = []
    def put(id, x, y, turn, lift=.0002, only=None, tilt=(0, 0), wear=True, **kw):
        o = film.model(id, (x, y, film.under(x, y) + lift), turn=turn, tilt=tilt, res='4k' if id == 'Camera_01' else '2k', only=only); bpy.context.view_layer.update(); q = [q for q in o.children_recursive if q.type == 'MESH']; got.extend(q)
        if wear: film.weather(q, seed=len(got), **kw)
        return q
    put('cardboard_box_01', .30, .50, 104, dust=.2, scuffs=.3, chips=0, specks=.2)
    for k, x, y, turn, back in (('07', .30, .10, -14, 0), ('12', .235, .055, 21, 1), ('03', .33, -.06, 63, 0), ('15', .19, -.13, -31, 0), ('18', .305, -.175, 8, 0), ('09', -.09, .30, 40, 1)):
        put('postcard_set_01', x, y, turn, lift=.0008 * len(got), only='postcard_' + k, tilt=(90 if back else -90, 0), wear=False)
    put('Camera_01', -.03, -.03, 303, dust=.3, specks=.5, scuffs=.35, chips=0, soft=.4, skip=('_lens',))
    B.mug(film, (-.335, .20, TOP), 140); put('stationery_supplies', .06, -.235, 24, only='pen_bl', wear=False)
    white = film.paint((.78, .78, .75), .42, name='cable'); film.tube(B.curve([(-.75, .47, TOP + .002), (-.40, .40, TOP + .002), (-.21, .44, TOP + .002), (-.15, .32, TOP + .002), (-.27, .29, TOP + .0045), (-.29, .40, TOP + .006), (-.12, .47, TOP + .002), (.02, .36, TOP + .002), (.05, .27, TOP + .002)], 10), .0017, white, sides=12)
    plug = film.box((.0085, .024, .0052), (.056, .247, TOP + .0032), (0, 0, 14), white, bevel=.0014); film.box((.0070, .0068, .0022), (.0600, .2315, TOP + .0032), (0, 0, 14), film.paint((.6, .6, .62), .25, metal=1), bevel=.0004)
    film.set_down(); B.crumbs(film, (-.18, .02), 40, np.array([.16, .12]), 5, ((.35, .30, .24), (.75, .72, .66)), .0002, .0016)
    film.camera([(0, (-.01, -.47, TOP + .50), (.045, .03, TOP + .015))], lens=33, fstop=11, focus=(-.03, -.03, TOP + .05), roll=3.2)
