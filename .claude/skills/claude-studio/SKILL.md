---
name: claude-studio
description: Make games of any kind that run as one file in a phone or PC browser (2D drawn in code, realistic 3D, 2-bit pixel, mashups), and realistic video or stills (rendered with Blender, free, no GPU), with Claude Studio in this repo. Use whenever someone asks for a game, a video, film shot, render, photo-like picture, product shot, scene, 3D or first-person game, pixel art, retro or text-adventure game, a mashup of games, or game art and there is no paid generator to call. Covers rules and bots, finding CC0 assets, building the scene, looking at it, rendering, sound, and testing.
---

# Claude Studio

One command, run from the repo root: `node studio.mjs` prints its usage. First time on a machine: `setup`, then `test` (two minutes; every kit makes something small).

| Asked for | Kit | How to use it | Copy the shape of |
|---|---|---|---|
| A game drawn in code, seen from above or the side, and any game that fits nothing below | none needed | `games/README.md` | `games/bellwether/` |
| Realistic video, a still, a product or place shot | film | `film/README.md` | `node studio.mjs new film NAME "their words"` hands you a start; a whole landscape: `films/long_dusk.py`; an animal: `regret.py` |
| A picture or shot meant to pass for a real photograph, by any camera from a studio's to a Nintendo DS's | film, with `film.photo()` | `real/README.md` | `new photo NAME "their words"` hands you a start; then `film/films/cakes.py`, `four.py` |
| 3D game, first person, high-end look, on a phone or PC | world | `world/README.md`; how others get their look: `world/LOOKS.md` | `world/games/long_dusk/` |
| 2-bit game, pixel art, a text or menu game | pixel | `pixel/README.md` | `pixel/games/long_dusk/` |
| Someone who speaks, in any of these | voice: `studio.mjs say "..."` | the top of `voice/voice.py` | the shopkeepers in `pixel/games/long_dusk/` |
| Any screen, menu, HUD or label | your own idea first, then the ink kit if it suits | `ui/README.md`; look with `studio.mjs screen FILE.html` | nobody's: answer its four questions |

The library has a shelf for each craft. `node studio.mjs map sound` shows all there is for one, tools too: look before you make anything. It lights up what matters as you go. It is read-only for everyone but its bookkeeper; what you learn goes in as a proposal, and `node studio.mjs gate` says at once whether it passes.

Read the kit's guide, not its source. Copy how an example is built, never how it looks: that comes from the request.

**The way through, for each kind of thing:** `node studio.mjs guide path`, or one of them: `know path/a-film-or-still`, `a-picture-that-passes-for-a-photograph`, `a-game`, `a-3d-game`, `a-2-bit-game`, `a-mashup`, `a-screen`, `a-voice`, `from-a-complaint-to-a-cure`. Each step names its tools and the lessons that matter there.

Whatever the kind:

1. List every separate part of the request first, and tick each one off before you show anything.
2. Look early, look small, open every picture you make, and name the worst thing in it before changing anything.
3. Before showing it, write down what you expect them to find: `node studio.mjs learn piece NAME weak="..."`.
4. Afterwards, their words go in as they said them (`learn verdict`), then what you made of them (`learn lesson`).
