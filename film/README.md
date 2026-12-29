# Film

Realistic stills and video with Blender's Cycles, on a plain CPU, free. A film is `films/NAME.py`: a `FILM` dict and `build(film)`. This is the smallest one, and how one is built now (`test_film.py`): copy it, then make it yours.

```python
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
```

| Call | What |
|---|---|
| `sky(id, res, strength, turn, seen, tint)`, `sun(elevation, heading, strength, color, size)` | light |
| `softbox(at, facing, size, dim)`, `window(at, facing, size, color=)`, `flash()` | a photographer's flash behind a cloth; a window with what's really outside it; the little flash on a camera |
| `lamp(at, power, color, radius, flicker, skip=[], only=[], dim=, globe=)` | a small light. `color` for any light: what it is (`'candle'` `'bulb'` `'led'` `'tube'` `'screen'` `'red'` `'green'` `'blue'`, outside `'sun'` `'low_sun'` `'overcast'` `'shade'` `'dusk'` `'moon'`), or kelvin, or (r, g, b) by hand. Leave `power` out and it has its real strength, which is what a realistic picture wants; `skip` the things right beside it, or they bleach |
| `model(id, at, turn, tilt, scale, res, only, parent)`, `load(id, res, lod)` | a scanned model placed; its loose pieces for `scatter` |
| `outside(id, at, turn, size)` | one of 46,000 things people have uploaded, for what Poly Haven hasn't got: `python film/objaverse.py teddy bear` draws a sheet to choose from. Writes the maker into `film/CREDITS.md` by itself |
| `box`, `tube(points, radius)`, `lathe(name, profile, material, at)`, `mesh(name, verts, faces, material, smooth)`, `group(name, at, turn)` | your own shapes. `lathe`: anything turned on a wheel, mugs to bottles, from (radius, height) points; `studio.curve(points)` smooths them. `parent=` a group to move them together |
| `material(id, metres, tint, dark, rough, bump)`, `paint(color, rough, metal, glow=(color, strength))` | surfaces |
| `drop(things, onto)`, `settle(cloth, on=)`, `under(x, y)`, `weather(things, dust, specks, scuffs, chips, metal)` | things fall and come to rest, cloth lands, how high the first thing below is, what years do to a surface. All take what `model` gives back |
| `scatter(ground, pieces, per_m2, scale, sway, wind, mask)`, `grass(height, dry)` | grass, stones, shrubs; `mask` is a vertex group on the ground |
| `fire(at, size, height, res)`, `sparks(at, count, height)` | simulated flames (minutes the first time, then cached), embers |
| `camera(keys, lens, fstop, focus, shake)` | keys: (seconds, from, look at) |

**Every look looks things over by itself.** `--still` prints `look over:` and what a sharp eye would catch: things that hover, are sunk into something or pass through each other, a download that is several things, lights that tell two stories, scanned things nobody has worn. It has been right so far, but the picture decides.

Sound is made too: `--cut --sound "wind=.4 fire=.8 crickets=.3 rain=0 surf=0"`, or `--cut --sound film` when the film has its own cues.

**Meant to pass for a photograph?** [../real/README.md](../real/README.md) is the guide: `film.photo()`, true lights, things that fall (`film.drop`, `film.settle`), wear (`film.weather`) and the checks (`film.physical`, `film.agree`).

One set, several requests: give the film a `TAKES` dict and render with `--take NAME`; `film.take` says which (`films/cakes.py`).

Several shots: call `film.camera(..., cut=6.2)` once each; `cut` is the second that camera takes over. A film can use another's set (`import long_dusk as L`, then `L.wagon(film)`).

**Something alive?** `beast.py` has a mule in real fur that walks, breathes, listens and grumbles; its manual is at the top of the file. Another animal is a new body and its own measured stride.

**Its own sound.** The film's `sound()` returns beds and cues (`foley.py`; `films/regret.py` shows how). Breath and snorts are free recordings, hooves, grass, rope and the music box are made there. Tie each to the movement: the snort, the head toss and the breath in the air start on the same frame. A cue can be words: `dict(at=2, say='You came back.', voice='bm_george', speed=.9)`; `voice.line(...)` and `voice.mouth(line, t)` in `../voice/voice.py` give the mouth for them. Try a line first with `studio.mjs say "..." --voice am_onyx`: it prints what a listener hears.

**Is it still working?** `studio.mjs test film` draws a small frame, then proves the checks: boxes left floating and a room lit from the wrong side must fail, and the mended ones pass (`test_physics.py`).

**What was learned making films** (craft, movement, speed): `node studio.mjs guide film`.
