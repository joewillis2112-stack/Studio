---
name: claude-studio
description: Make realistic video or stills (rendered with Blender, free, no GPU), realistic 3D games that run in a phone or PC browser, and 2-bit pixel games that run as one HTML file, with Claude Studio in this repo. Use whenever someone asks for a video, film shot, render, photo-like picture, product shot, scene, 3D game, first-person game, pixel art, retro or text-adventure game, or game art and there is no paid generator to call. Covers finding CC0 assets, building the scene, looking at it, rendering, sound, and testing.
---

# Claude Studio

One command, run from the repo root: `node studio.mjs` prints its usage. First time on a machine: `setup`, then `test` (a minute; every kit makes something small).

| Asked for | Kit | How to use it | Copy the shape of |
|---|---|---|---|
| Realistic video, a still, a product or place shot | film | `film/README.md` | `film/films/long_dusk.py`; an animal: `regret.py` |
| A picture or shot meant to pass for a real photograph, by any camera from a studio's to a Nintendo DS's | film, with `film.photo()` | `real/README.md` | `film/films/cakes.py`, `four.py` |
| 3D game, first person, high-end look, on a phone or PC | world | `world/README.md`; how others get their look: `world/LOOKS.md` | `world/games/long_dusk/` |
| 2-bit game, pixel art, a text or menu game | pixel | `pixel/README.md` | `pixel/games/long_dusk/` |
| Someone who speaks, in any of these | voice: `studio.mjs say "..."` | the top of `voice/voice.py` | the shopkeepers in `pixel/games/long_dusk/` |
| Any screen, menu, HUD or label | your own idea first, then the ink kit if it suits | `ui/README.md` | nobody's: answer its four questions |

Read the kit's guide, not its source. Copy how an example is built, never how it looks: that comes from the request.

**The way through, for each kind:** `node studio.mjs guide path` (what to do in which order). **How to work:** `guide working/loop`. **What people notice in a picture:** `guide photograph`. A whole guide costs one to three thousand tokens, one question to `know` about two hundred: read the guide for the kind of thing you're making once, and ask for the rest.

Whatever the kind:

1. Look early, look small, open every picture you make, and name the worst thing in it before changing anything.
2. Before showing it, write down what you expect them to find: `node studio.mjs learn piece NAME weak="..."`.
3. Afterwards, their words go in as they said them (`learn verdict`), then what you made of them (`learn lesson`).
