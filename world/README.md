# World

3D games that look like the film kit's renders and run in a browser, phones included. You build a place with the film kit; Blender works out its light with every bounce; the game mixes that light live.

```
studio.mjs world NAME bake --draft     # about four minutes: rough, to check everything; says first what hovers, is sunk or passes through. In the background; `--only set,light` for a part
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

**What was learned:** `node studio.mjs guide world` (light, speed), `guide game` (aiming, starting, bots), `guide phone` (touch, sizes, browsers).
