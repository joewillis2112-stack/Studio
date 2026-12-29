"""WHO took this, with what, and what had just happened there? One sentence, before anything else."""
import math
import numpy as np

ASKED = ''                                                    # the request, word for word: every look reads it back
FILM = dict(size=(3000, 4000), fps=24, seconds=1 / 24)      # big enough to zoom into; look with --size 20
TOP = .75                                                     # a table's height; the ground is 0


def build(film):
    film.photo(samples=18, camera='phone')                    # 'compact' 'old' 'studio' 'ds' ...: the lens, blur, grain and softness that go with it. So no lens= or fstop= below, and no sharpen=
    # The light: one main one, called what it is, from a place it could be. The photographed room only fills, held down by cap.
    film.sky('lythwood_room', lux=120, turn=None, cap=4)                # turn=None: it turns itself to agree with the main light
    film.window((-1.4, -.3, TOP + .8), (0, 0, TOP), (.7, .9), color='overcast')      # or film.lamp(at, color='bulb'), film.sun(38, -62, color='low_sun'), film.softbox(...)
    # What things stand on.
    top, feel = film.slab('oak_veneer_01', (1.4, .8), at=(0, 0, TOP), thick=.03, deep=.0003, step=.004)      # deep: its grain in metres (veneer .0003, old planks .003). `feel` is its light twin, for things to land on
    # The things. Scanned ones: film.model(id) (node studio.mjs find WORDS). Your own: film.lathe, film.box, film.tube, film.mesh.
    main = film.box((.09, .09, .11), (0, 0, TOP + .06), (0, 0, 20), film.paint((.5, .5, .5)), name='start_block')
    small = [film.box((.03, .02, .01), (x, y, TOP + .06), (20, 10, t), film.paint((.4, .4, .4)), name='start_block') for x, y, t in ((.13, -.05, 10), (.17, .03, 70), (-.12, -.08, 140))]
    film.drop([main, *small], [feel])                         # everything falls, all together; nobody sets it down
    film.physical([main, *small], [feel])                     # must say 0 wrong
    film.weather([top, main, *small], dust=.15, specks=.2, scuffs=.4, chips=0)                 # how each has lived: new things less, old ones more, metal=1 where metal shows through
    film.camera([(0, (.02, -.42, TOP + .34), (0, 0, TOP + .04))], focus=(0, 0, TOP + .06), roll=1.5)     # a person's height and hand
