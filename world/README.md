# World

3D games that look like the film kit's renders and run in a browser, phones included. You build a place with the film kit; Blender works out its light with every bounce; the game mixes that light live.

```
studio.mjs world NAME bake --draft     # about four minutes: rough, to check everything. In the background; `--only set,light` for a part
studio.mjs world NAME pack             # build/world/NAME -> world/games/NAME/assets (small webp + geo.bin)
studio.mjs world NAME look shots.mjs out.png
studio.mjs world NAME bake             # the real one: 40 to 60 minutes on 4 cores, in the background
studio.mjs world NAME build            # one HTML file, and build/world/NAME.page.html to publish as an artifact
studio.mjs world NAME check            # half a minute: no black frames, no broken numbers. Every time before it goes out
```

Before deciding how a game looks: `LOOKS.md`, and `python world/looks.py "Name" ...` to see others.

A game is a folder in `games/`:

| File | What |
|---|---|
| `place.py` | `build(film)`: the set, made with the film kit. `far(film, sky)`: what only the panorama sees. `height(x, y)`, `grass(x, y)`. `SKIES` (two: `dusk` and `dark`), `LAMPS` (groups of lights), `EXPOSURE`, `GAME` (numbers the game needs) |
| `rules.js` | the game as plain logic, nothing drawn, so bots can play it |
| `bots.mjs` | hundreds of whole games in seconds. A bot must only see what a player could |
| `game.js` | `export default async ({ canvas, load, tier, test }) => ({ W, frame, ... })` |
| `game.json` | `title`, `first` (loading screen), `about` |
| `fonts.css` | `python world/fonts.py fonts.css "Family=file.ttf"`; `python ui/type.py "Family, Family"` gets the files |
| `style.css` | this game's own look. `world/style.css` holds only what every game shares. How to design the screens: `../ui/README.md` |

**Light groups are the trick.** Set `film.lights = 'fire'` before adding lamps; each group is baked apart (soft shadows, bounces, glow through canvas) into one plane of one picture. In the game `U.uFire`, `U.uWag` and `U.uSky` turn them up and down for nothing.

`createWorld` gives `W`: `look(x, y, z, turn, tilt)`, `height(x, y)`, `U` (every dial: `uSky uMix uFire uLevel uWag uLan uFog uNight uFeed`), `eyes`, `stick()`, `lantern`, `staff`, `grass(share)`, `pace(ms)` (keeps the frame rate by dropping pixels, then grass), `paint(canvas, { at, turn, half, lo, hi })` (a picture on the set's cloth, lit like the rest), `render(dt)`. Distances are metres; north is +y; up is +z.

`U.uDay` tints the evening sky and its light (warm and bright early, 1 1 1 as baked).

`controls.js` (touch and keyboard), `sound.js` (all sound made on the spot; `createSound({ box })` plays a tune on a music box that stands somewhere and can run down), `style.css` (the basics) are shared.

## Learned: light and surfaces

- **Bake as one object.** One by one, 276 objects never finished; merged, the same step took seconds. Pieces are stacked at the origin in their own space so projected wood grain stays right. [measured: the camp, both ways]
- **Light and directions go in grey planes, not r, g, b.** WebP blurs colour and keeps brightness. Light is stored as its cube root, so the dark end keeps its steps. [fact: how WebP stores colour]
- **Bake everything again after the set changes.** The atlas changes with it; old light on new shapes looks like camouflage. [once]
- **A draft light map is 512 pixels for the whole set.** Stripes and blotches on small things are that, not a bug. [once]
- **Right beside a lamp, roll the light off** (`soft` in `pack.py`), or stones bleach. [once]
- **Scanned materials carry a token "emission"** that isn't light. Read as ember glow, it turned every prop near the fire red. When something looks wrong, draw one layer at a time before deciding why. [measured: one layer at a time]
- **Mist takes the ground's colour, not the night sky's,** or a plain becomes a lake. [once]
- **Orange fire goes pink** under Blender's film curve if green and blue climb with brightness. Keep blue near zero. [once]
- **Zero-size holes break a bevel,** and one broken number empties the whole atlas. `pack.py` drops them; fix the shape. [once]

## Learned: running it

- **What made frames a fifth cheaper:** grass drawn before the ground, mist and slope worked out per corner instead of per pixel, no shine on the ground, only the sky in use, no grass outside the view. Switch one thing off at a time to find the next. [measured: First Watch, each alone]
- **To draw fewer pixels, use `W.scale`,** which shrinks the picture behind the canvas. Never resize the canvas itself. [eye watch-3] [test world/check.mjs]
- **Clamp before `pow`.** A hair under zero is a broken number on some chips, and glow spreads one over the whole screen. [test world/check.mjs]
- **Check that a winning bot isn't just stuck on a crate.** [once]

Aiming, starting in light, phones and touch are in `docs/KNOWLEDGE.md`, "Games" and "Phones and browsers".
