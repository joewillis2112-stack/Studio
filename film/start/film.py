"""WHOSE place is this, what just happened, and what does a person see in the first second and in the last? Two sentences."""
import math
import numpy as np

ASKED = ''                                                    # the request, word for word: every look reads it back
FILM = dict(size=(1280, 536), fps=24, seconds=6, samples=10, exposure=.3)      # 10 samples and the denoiser look like 18


def build(film):
    # The light: a sky dimmed until the warm light shows, its bright side behind what matters. Lights are called what they are.
    film.sky('belfast_sunset_puresky', strength=.15, turn=-115, seen=1.7)
    film.lamp((.9, -.7, .5), 20, 'candle', .04, flicker=.3)
    # The place, then what stands in it. Scanned things: film.model(id) (node studio.mjs find WORDS). Your own: film.box, film.lathe, film.tube, film.mesh.
    ground = film.box((8, 8, .1), (0, 0, -.05), material=film.material('weathered_planks', 1.5), name='ground')
    main = film.box((.5, .4, .4), (0, 0, .2), (0, 0, 25), film.paint((.5, .5, .5)), name='start_block')
    small = [film.box((.08, .06, .05), (x, y, .3), (20, 10, t), film.paint((.4, .4, .4)), name='start_block') for x, y, t in ((.5, -.4, 10), (.7, -.3, 70), (.3, -.6, 140))]
    film.drop(small, [ground, main])                          # small things fall; nobody sets them down
    film.weather([main, *small], dust=.3)                     # nothing stays as clean as a download
    # Something small that moves by itself, or the place feels empty.
    film.camera([(0, (1.8, -3.2, 1.2), (0, 0, .3)), (FILM['seconds'], (1.6, -2.9, 1.15), (0, 0, .3))], lens=38, fstop=3.5, focus=(0, 0, .3), shake=.006)      # a hand holds it


def sound():
    """Beds, and cues tied to what is seen: the same frame. Every low sound has an edge, or a phone plays nothing."""
    return dict(wind=[(0, .3), (FILM['seconds'], .3)]), []
