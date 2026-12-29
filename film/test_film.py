"""The smallest film there is, built the way one is built now: copy it, then make it yours. Somebody left a lantern burning on a crate, and three apples. The self-test draws it."""
FILM = dict(size=(960, 540), fps=24, seconds=1, samples=10, exposure=.3)


def build(film):
    film.sky('belfast_sunset_puresky', '4k', strength=.15, turn=-115, seen=1.7)              # lights the scene. turn: its bright side behind what matters. seen: how bright the camera sees it
    ground = film.box((4, 4, .1), (0, 0, -.05), material=film.material('weathered_planks', 1.5))    # size, place: metres, Z is up. One tile covers 1.5 m
    crate = film.model('wooden_crate_01', (0, 0, 0), turn=25); top = film.under(0, 0)        # any Poly Haven model, set on its base; `under`: how high the first thing below is
    lantern = film.model('Lantern_01', (0, 0, top), turn=40)
    film.lamp((0, 0, top + .13), 12, 'candle', .03, flicker=.3, skip=[lantern])              # named by what it is, so its colour is true. 12: watts by hand, left out it has its real strength
    apples = [film.model('food_apple_01', (x, y, .2), tilt=(t, 0)) for x, y, t in ((.52, -.42, 20), (.66, -.30, 80), (.30, -.60, 200))]
    film.drop(apples, [ground, crate])                                                       # nothing small is set down by hand
    film.weather([crate, lantern, *apples], dust=.3, chips=0)                                # nothing stays as clean as a download
    film.camera([(0, (1.6, -2.6, 1.1), (0, 0, .4)), (1, (1.5, -2.5, 1.1), (0, 0, .4))], lens=40, fstop=4, focus=(0, 0, .5), shake=.004)     # (second, from, look at); a hand holds it
