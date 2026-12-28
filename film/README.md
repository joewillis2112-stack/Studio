# Film

Realistic stills and video with Blender's Cycles, on a plain CPU, free. A film is `films/NAME.py`: a `FILM` dict and `build(film)`. The smallest one is `test_film.py`.

```python
FILM = dict(size=(1280, 536), fps=24, seconds=6, samples=10, exposure=.3)
def build(film):
    film.sky('belfast_sunset_puresky', '4k', strength=.15, turn=-115, seen=1.7)      # lights the scene; seen: how bright the camera sees it
    wood = film.material('weathered_planks', 1.5, dark=.8)                            # one tile covers 1.5 m
    film.box((2, .1, .3), (0, 0, .5), (0, 0, 10), wood, rough=.004)                   # size, place, turn in degrees; Z is up, metres
    film.model('Lantern_01', (1, 0, 0), turn=30)                                      # any Poly Haven model, set on its base
    film.lamp((1, 0, .3), 20, (1, .5, .2), .03, flicker=.3)                           # watts; a flame's flicker
    film.camera([(0, (0, -8, 1.3), (0, 0, 1)), (6, (0, -7, 1.3), (0, 0, 1))], lens=35, fstop=2.4, focus=(0, 0, 1))
```

| Call | What |
|---|---|
| `sky(id, res, strength, turn, seen, tint)`, `sun(elevation, heading, strength, color, size)` | light |
| `softbox(at, facing, size, dim)`, `window(at, facing, size, color=)`, `flash()` | a photographer's flash behind a cloth; a window with what's really outside it; the little flash on a camera |
| `lamp(at, power, color, radius, flicker, skip=[], only=[], dim=, globe=)` | a small light. `color` for any light: what it is (`'candle'` `'bulb'` `'led'` `'tube'` `'screen'` `'red'` `'green'` `'blue'`, outside `'sun'` `'low_sun'` `'overcast'` `'shade'` `'dusk'` `'moon'`), or kelvin, or (r, g, b) by hand. Leave `power` out and it has its real strength, which is what a realistic picture wants; `skip` the things right beside it, or they bleach |
| `model(id, at, turn, tilt, scale, res, only, parent)`, `load(id, res, lod)` | a scanned model placed; its loose pieces for `scatter` |
| `box`, `tube(points, radius)`, `mesh(name, verts, faces, material, smooth)`, `group(name, at, turn)` | your own shapes; `parent=` a group to move them together |
| `material(id, metres, tint, dark, rough, bump)`, `paint(color, rough, metal, glow=(color, strength))` | surfaces |
| `scatter(ground, pieces, per_m2, scale, sway, wind, mask)`, `grass(height, dry)` | grass, stones, shrubs; `mask` is a vertex group on the ground |
| `fire(at, size, height, res)`, `sparks(at, count, height)` | simulated flames (minutes the first time, then cached), embers |
| `camera(keys, lens, fstop, focus, shake)` | keys: (seconds, from, look at) |

Sound is made too: `--cut --sound "wind=.4 fire=.8 crickets=.3 rain=0 surf=0"`, or `--cut --sound film` when the film has its own cues.

**Meant to pass for a photograph?** [../real/README.md](../real/README.md) is the guide: `film.photo()`, true lights, things that fall (`film.drop`, `film.settle`), wear (`film.weather`) and the checks (`film.physical`, `film.agree`).

One set, several requests: give the film a `TAKES` dict and render with `--take NAME`; `film.take` says which (`films/cakes.py`).

Several shots: call `film.camera(..., cut=6.2)` once each; `cut` is the second that camera takes over. A film can use another's set (`import long_dusk as L`, then `L.wagon(film)`).

## Something alive: `beast.py`

```python
m = beast.Mule(film, path=[(8, 5), (4, 1)], walk=(0, 5.4), height=ground_height, halter=True, fur={'body': 1, 'head': 2.2, 'eyes': 7},
               puffs=[(8.5, 1, .5)], keys=dict(neck=[(0, -13), (6, 7)], look=[(6, 0), (7, 20)], earL=[(6, 6), (6.6, 88)], blink=[...], flare=..., swish=...))
```

- `path`, `walk`: it walks the path from the first second to the second and stops with its feet square. Planted hooves never slide, whatever the path or ground.
- `keys`: `[(second, value), ...]`, eased. Degrees: `neck` up, `look` left, `nose`, `tilt`, `jaw`; ears 0 forward, 90 out and back, below 0 pricked. 0 to 1: `blink`, `flare`, `swish`, `chew`. Left out, it breathes, blinks, flicks and shifts by itself.
- `fur`: 1 with the whole animal in view; `eyes: 7` for a close-up. 470,000 strands add about 5 s a frame.
- `coat=dict(body=(r, g, b), pale=, dark=)` for another mule. `seed` changes its habits.
- `m.steps(end)` lists every hoof fall, so the sound can't miss one.

`gaits.json` is a real walk, measured. Another animal is a new body and its own measured stride; the free models at Objaverse (800,000, on Hugging Face, no login) had both.

**Its sound (`foley.py`).** The film's `sound()` returns beds and cues. Breath and snorts are real mules and horses (free recordings); hooves, grass, rope and the music box are made here. Tie each to the movement: the snort, the head toss, the nostrils and the breath in the air start on the same frame.

**Speech.** A cue can be words: `dict(at=2, say='You came back.', voice='bm_george', speed=.9)`. `voice.line(...)` and `voice.mouth(line, t)` in `../voice/voice.py` give the mouth for the same words: `open, wide, round, shut, bite, tongue`, each 0 to 1, at any second. Try a line first with `studio.mjs say "..." --voice am_onyx`: it prints what a listener hears.

**Is it still working?** `studio.mjs test film` draws a small frame, then proves the checks: boxes left floating and a room lit from the wrong side must fail, and the mended ones pass (`test_physics.py`).

## Learned: craft

- **A weak close-up lacks detail, not light.** Sixteen times the samples looked the same. It needs what is really there: creases, a wet line, fibres, pores, a reflection of the place. Wide shots forgive; close ones don't. [eye regret-1]
- **What an animal is thinking is in its ears.** Keep them in frame, and look at the frames with raised ears and shut eyes: those are the ones that go wrong. [once]
- **An event has its sound, its movement and its breath on the same frame.** [once]
- **A place feels empty until something small in it moves by itself.** [once]
- **A story in twelve seconds: arrive, notice, decide.** [once]
- Look for things that hover, grass taller than the props, white-hot surfaces near a lamp, pale far ground. [seen camp, regret]

## Learned: movement

- **Check it with numbers, then pictures.** Stills hid a hoof slamming to a stop; the worst change of speed between frames showed it, next to the same number from a real walk. [measured: *Regret* against a real walk]
- **A leg's reach forward is measured against the body, and the body is moving.** Mixing the two up is what makes a walk look like skating. [once]
- **A free animal is a body, a walk and hair, each from somewhere else.** The walk is the hard part to invent and the easy part to measure. [once]

## Learned: speed and tools

- **10 samples plus the denoiser looks the same as 18** in a dusk scene, in 19 s instead of 30. [measured: one frame, both ways]
- **Solid blades beat photographed cards:** `grass()` looks better and a frame takes about a fifth less time. [measured: one frame, both ways]
- **Motion blur triples a frame's time** with thousands of scattered things. Off by default. [measured: the wagon camp]
- **Scanned plant files hold a demo object,** a whole ball of grass. `load` drops it; if something looks like repeating balls, print the scattered names. [once]
- **Blender's own fluid solver crashes** in the pip build. `fire.py` makes flames instead. [measured: 5.2.6 and 5.3.1]
