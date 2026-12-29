# Real

How to make a picture that looks photographed, by whatever camera, in whatever light, of whatever was asked for. **What is true now is here; how we found out is in [docs/VERDICTS.md](../docs/VERDICTS.md)** (`node studio.mjs know three-1`). Copy `film/films/four.py`, the newest; `three.py`, `bench.py` and `breakfast.py` are older and break some of these rules.

```
python film/views.py HDRI_ID                         a photographed room, turned six ways: choose by side light and a background you can read
python film/turn.py MODEL_ID                         a scanned thing from eight sides
python real/gather.py SUBJECT "mug,table" --snap     ordinary snapshots of a thing (149,500; LABELS lists what can be asked for)
python real/gather.py SUBJECT "words"                good photographs (25,000)      --phone: taken on phones      ALL: every subject again on a new machine
python film/render.py film/films/x.py --still 1 --clay --size 50 --samples 16      the light alone, in plain grey, in 20 s
python film/render.py develop raw.exr out.jpg ev=.4      the camera step alone, in seconds
python film/patch.py film/films/x.py 950,555,1290,800    one corner of a finished picture again
python real/measure.py picture.jpg --of lineup           where it sits among 60 snapshots (fetched by `lineup.py look`); ! marks what few of them do
python real/lineup.py look | make | answer               the blind test
```
(`python` here means `node studio.mjs py`.) Not sure where to look first? Lighting, then shadows, then surfaces. [eye bench-5]

## The words set the dials

Realistic is not a look. Read the request for three separate things and put each where it says, however good or bad that is. What it doesn't say, choose from who took it and why. Never steer towards the look of the last picture, and don't ask if they like it: check it's what the words said. [eye range-1]

| Dial | From | To |
|---|---|---|
| **Light:** what's switched on | three `film.softbox()` flashes, or `film.sun()` through a window wall | one tube, `dim=.12`, and somebody standing in it (`somebody()` casts a real person's shadow) |
| **Camera:** `film.photo(camera=)` | `studio`, then `phone`, `compact`, `old` | `ds`: 640 x 480, noise, a shaking hand. Others: `doorbell` (with `stamp='...'` and `film.camera(fisheye=110)`), `bw35`, black and white film |
| **The thing itself** | clean, a few crumbs, set down with care | sunk, mouldy, running (`rot()`, `fuzz()`, `ooze()`) |

Can't think of a hard one? `python3 tools/draw.py 4` draws prompts nobody chose; `film/films/drawn.py` is its first four. `film/films/cakes.py` is one set at five settings: `film/render.py film/films/cakes.py --take sun | studio | phone | ds | upload --still 1`. Two lights in one request must both be seen: a dim lamp only shows where the sun doesn't reach, so give it some shade. [once]

## The rules: before placing anything

- **Who took this, why, and what was already there?** Answer first, and who made the thing, and what they wanted (`docs/KNOWLEDGE.md`, "Personality"). Then leave in something that clashes, something white, and four or five things cut off by the frame or lying on each other. Clear table round every object looks laid out, however ordinary the objects. [eye three-2]
- **Go close.** The subject fills a quarter of the width or more, off centre, a degree or two off level. [seen found, four]
- **Things everybody owns are judged hardest.** Show the side a child would draw. [eye bench-1]
- **Lettering is read first,** and anything odd counts against you even when it's true. Turn it away, or make it the right way up and big enough to read, or too soft to try (`about()` in `found.py` turns a card that landed upside down). Never the clearest thing in the picture. [eye three-1]
- **Quality is what was asked for.** When nobody asked for a bad camera, a worse one is never the answer to "too good". [eye bench-5]

## The rules: light

- **Say what each light is,** and it comes at its true colour and strength: `film.lamp(at, color='bulb')`, `film.window(at, facing, color='shade')`, `film.sun(38, -62, color='sun')`, `film.sky(id, lux=120)`. `dim=.1` is a dimmer; `globe=.045` a bulb you can see. Things then colour each other by themselves. [eye light-1]
- **Never fix a dark picture by turning up a lamp.** The camera sets its own exposure; `ev=` is only the photographer's correction. A dim red bulb is a blush by day and the whole room at night. [test film/test_light.py]
- **Let the camera be wrong about colour.** Leave `warm=` alone: it guesses the light and takes out nine tenths, so a bulb-lit room stays yellow. Half of real snapshots have a `cast` over 5.7, a yellow room about 12. Far to the green is a fault, not a style. [measured: 60 snapshots]
- **One main light, from a place it could be.** A window at arm's length: shadows sharp at a thing's foot, soft at their end, one side of the table brighter. A photographed room (`film.sky`) fills, and stands behind with real windows, mess and corners; as the only light it comes from far away and nothing sits. [eye bench-3]
- **Every light tells the same story.** Photographed rooms have lamps of their own: `sky(id, cap=4)` whenever something else is the main light. `film.agree(at)` must not say they disagree. [eye bench-6]
- **Judge it in clay first.** Paint and rust hide a wrong light; grey doesn't. [seen bench, three]

## The rules: things

- **Nothing small is set down by hand.** `film.drop(things, onto)` lets it fall; `film.physical(things, onto)` must print `0 wrong`. A pile of flat things falls one at a time. Don't drop onto a finely modelled thing: leave it out and check it after. [eye bench-2]
- **A soft thing thins out into what it lies on.** Frosting that ended while still thick looked afloat. Look again at the same close-up after every fix. [eye four-2]
- **Scans arrive clean and frozen.** Straps and cords hang in mid-air: lay your own, or let something fall across them. A strap is a loop resting on its edge (`webbing()` in `bench.py`). Cloth is bent, never squeezed: a sheet that is only curved, dropped by `film.settle(mesh, on=[...])`, bending stiffness about 4. [seen bench, found]
- **Set things on what is really there:** `film.under(x, y)`, with `film.set_down()` after the big things, or thousands of crumbs take a minute instead of a second. [seen breakfast, bench]
- **Someone was here.** Crumbs in every size, few big and very many tiny, where the eating was; a cup's ring; wipe marks, in the shine more than the colour. [once]

## The rules: surfaces

- **No real surface is one even gradient.** `film.weather(things, dust=, specks=, scuffs=, chips=, under=, metal=)` on every scanned thing. Old painted metal: chips .75, metal 1. Plastic from a pocket: scuffs .8. [eye bench-5]
- **One even shine is a scan's giveaway.** Skin and fruit are waxy: rougher, less reflective (the bananas in `four.py`). [eye four-3]
- **Cracks are cut, not painted:** `film.slab(id, size, deep=.0055)`. [seen bench, three]
- **Nothing is flat, round or straight:** half a millimetre out, with noise in the shape, the bump and the shine, each at its own size. [once]
- **Thin things let light through:** shavings, leaves, paper, ears. Half `Translucent`, under .1 mm thick (`pine()` in `bench.py`). [once]

## The rules: the camera

- **One picture, one camera.** `film.photo(samples=18, camera='phone')`, then leave `lens` and `fstop` out of `film.camera()`: lens, blur, grain and sharpening come as a set, and mixing two is seen by anyone. `studio`, `compact`, `old` and `ds` work the same way. [eye four-1]
- **Render 4000 wide,** or tiny things close up when somebody zooms. 18 samples is enough at that size: about 11 minutes. Keep the picture at full size too; `width=` is only for the size it's shown at. [eye found-1]
- **Then let it be as soft as the camera is.** A real phone loses detail when you zoom. Crisper than most snapshots is a warning, never a goal: don't add `sharpen=`. [eye four-4]
- **Grain comes last, at the size it's seen.** Give `width=` and it's added after shrinking. [eye bench-4]

## The rules: checking

- **Measure against the crowd it has to hide in:** `--of lineup`, ordinary snapshots. Good photographs passed faults that snapshots showed. Outside the range is a reason to look; inside it proves nothing. [measured: our four pictures beside 60 snapshots]
- **Put crops of ours beside crops of real ones.** It shows in one look what whole pictures hide. [seen bench, found]
- **Write down what you expect them to find before they look** (the table in VERDICTS). So far a maker names one fault in seven. [measured: 7 pieces, 14 faults]

## Noticed in real pictures

- Snapshots: one colour of light spills over everything and nobody corrected it. Windows are pure white. Half the frame isn't the subject. [measured: the gallery, by looking]
- Used cups have a brown drip under the lip and a tide line inside. Old wood has chips and filled cracks. Pastry shines only where the glaze pooled. [measured: the gallery, by looking]
- White china isn't white: 90 to 200 of 255, tinted by the room, with only the highlight near 255, in the window's shape. [measured: six pieces of china]
- People already take good renders for photographs: one "real" kitchen among Google's snapshots carries a rendering program's watermark. [measured: the gallery, by looking]
- Glass is drawn by its dark edges, not its shine. Water climbs where it meets the glass. [measured: the gallery, by looking]
- The darkest tone is about 16 of 255, not 0. One place loud in colour, the rest quiet. [measured: 163 photographs]

## The blind test

Six pictures, one ours, the same subject, framing and size (the odd one out is found by its style first): `python real/lineup.py look "cake"`, then `make`, then `answer`. Name the makers of the other five. **Say nothing about the picture while making it,** not in messages and not in the names of steps. Then ask what gave it away: that answer is worth more than the score.

| Round | Picture | How it went |
|---|---|---|
| 1 | `breakfast.jpg` | spoiled: I described it while making it |
| 2 | `bench.jpg`, first version | found at once |
| 3 | `three.jpg` | found, but only by zooming in |
| 4 | `four.jpg`, as it was at c61245d | **not settled:** down to two, and the other was real |

Next: a new subject on an ordinary evening. Then surfaces close up (cloth, skin, wet things; the mule's eye is the test), daylight outdoors, the same quality moving, a person.
