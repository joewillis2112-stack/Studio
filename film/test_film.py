"""The smallest film there is: a crate, a lamp, a sky. The self-test draws it."""
FILM = dict(size=(960, 540), fps=24, seconds=1, samples=8, exposure=.3)


def build(film):
    film.sky('belfast_sunset_puresky', '4k', strength=.3, turn=-115); wood = film.material('weathered_planks', 1.5)
    film.box((4, 4, .1), (0, 0, -.05), (0, 0, 0), wood); film.model('wooden_crate_01', (0, 0, 0), turn=25); film.lamp((.9, -.7, .5), 25, (1, .55, .25), .04)
    film.camera([(0, (1.6, -2.6, 1.1), (0, 0, .3)), (1, (1.5, -2.5, 1.1), (0, 0, .3))], lens=40, fstop=4, focus=(0, 0, .3))
