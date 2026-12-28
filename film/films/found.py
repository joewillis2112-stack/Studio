"""Round three's camera again, as somebody came across it: out of a box of old things, among the postcards and an old game pad's cord that came out with it, photographed standing up to show a friend.
Nothing here was put down for the picture. The answer to "it looks like it was perfectly set up" (the user, 2026-12-26)."""
import bpy
import numpy as np
import breakfast as B

FILM = dict(size=(1536, 1024), fps=24, seconds=1 / 24)
TOP = B.TOP


def bend(o, by):
    """Card that has been in a box is never flat: one slow curl along it and a lifted corner."""
    import bmesh
    m = bmesh.new(); m.from_mesh(o.data); bmesh.ops.subdivide_edges(m, edges=m.edges, cuts=7, use_grid_fill=True); m.to_mesh(o.data); m.free(); n = len(o.data.vertices); P = np.empty(n * 3); o.data.vertices.foreach_get('co', P); P = P.reshape(-1, 3); s = P.max(0) - P.min(0); thin = int(s.argmin()); a, b = [k for k in range(3) if k != thin]; u, v = ((P[:, k] - P[:, k].min()) / s[k] * 2 - 1 for k in (a, b)); P[:, thin] += by * (u * u + .35 * u * v + .15 * v); o.data.vertices.foreach_set('co', P.ravel()); o.data.update()


def about(o):
    """Turns what is printed on a card half round, and leaves the card where it fell. (Upside-down words are what people hunting for a fake see first.)"""
    me = o.data; n = len(me.polygons); N = np.empty(n * 3); me.polygons.foreach_get('normal', N); N = N.reshape(-1, 3); k = len(me.loops); U = np.empty(k * 2); me.uv_layers.active.data.foreach_get('uv', U); U = U.reshape(-1, 2); size = np.empty(n, int); me.polygons.foreach_get('loop_total', size); P = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', P); thin = int(np.ptp(P.reshape(-1, 3), axis=0).argmin()); side = np.repeat(N[:, thin], size)
    for on in (side > .5, side < -.5): U[on] = U[on].min(0) + U[on].max(0) - U[on]
    me.uv_layers.active.data.foreach_set('uv', U.ravel()); me.update()


def build(film):
    film.photo(samples=80, ev=-.5, camera='phone', balance=0, speckle=0, meter=0, width=1200, iso=640, warm=-.20, colour=.95, contrast=1.0, halo=1.0, sharpen=1.05, smear=0, soft=.35)  # a good phone, not a bad one: with the phone's usual softness, its fine detail was below every real photograph measured
    film.sky('lythwood_room', '8k', strength=.55, turn=163, seen=.8, cap=4); film.window((-1.05, .50, TOP + .80), (0, 0, TOP), (.60, .85), power=70, color=(.86, .93, 1)); film.lamp((.5, .5, TOP + 1.5), 5, (1, .80, .58), .12); film.agree((0, 0, TOP))
    top, feel = film.slab('oak_veneer_05', (1.7, 1.2), at=(0, .2, TOP), thick=.03, tile=1.0, deep=.0002, step=.002, bump=.15); B.used(film, top.data.materials[0]); film.weather([top], dust=.10, specks=.12, scuffs=.6, chips=0, soft=.4); film.set_down()
    def put(id, x, y, turn, lift=.0002, only=None, tilt=(0, 0), z=None, res='2k', wear=None):
        o = film.model(id, (x, y, (film.under(x, y) if z is None else z) + lift), turn=turn, tilt=tilt, res=res, only=only); bpy.context.view_layer.update(); q = [q for q in o.children_recursive if q.type == 'MESH']
        if wear: film.weather(q, seed=len(film.scene.objects), **wear)
        return q
    box = put('cardboard_box_01', .16, .455, 97, res='4k', wear=dict(dust=.2, scuffs=.3, chips=0, specks=.2))
    cam = put('Camera_01', .0, .0, 112, z=TOP, res='4k', wear=dict(dust=.3, specks=.5, scuffs=.35, chips=0, soft=.4, skip=('_lens',)))
    pad = put('gamepad', -.275, .33, 168, res='4k', wear=dict(dust=.25, specks=.4, scuffs=.6, chips=.1, soft=.5))
    cup = B.mug(film, (.222, -.075, TOP), 215); flat = film.mesh('flat', [(-.8, -.4, TOP), (.8, -.4, TOP), (.8, .8, TOP), (-.8, .8, TOP)], [(0, 1, 2, 3)], None); flat.hide_render = True; cards = []  # (the table is level to a fifth of a millimetre: falling on four corners is as true and ten times faster)
    for i, (k, x, y, turn, back) in enumerate((('05', .158, .092, 72, 0), ('07', .199, .172, -41, 0), ('12', .124, .197, 2, 1), ('03', .265, .100, 63, 0), ('18', .282, .060, 22, 0), ('15', .317, .130, -34, 0))):  # one at a time, as they come out of a box: all at once, the pile pushes the first ones into the strap. These places were found by trying a few dozen against physical()
        q = put('postcard_set_01', x, y, turn, only='postcard_' + k, tilt=((90 if back else -90) + 5 * (-1) ** i, 4), z=TOP + .045 + .004 * i); [bend(o, .0012 + .0009 * (i % 3)) for o in q]; film.drop(q, [flat, *cam, *cards], seconds=1.4); cards += q
        if back: [about(o) for o in q]
    film.physical([*cards, *pad, cup], [flat, *cam, *box])
    bpy.data.objects.remove(flat); film.set_down(); B.crumbs(film, (.0, -.02), 50, np.array([.18, .14]), 5, ((.35, .30, .24), (.75, .72, .66)), .0002, .0014)
    film.camera([(0, (-.01, -.25, TOP + .275), (.035, .022, TOP + .016))], lens=30, fstop=5.6, focus=(0, -.02, TOP + .06), roll=2.6)
