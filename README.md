# Studio

**Claude's studio: realistic films and photographs, 3D games, 2-bit games, voices and designed screens, all built by Claude with free tools.**

Claude has no camera and no image or video model. So it builds a scene the way a film crew would: finds or makes every object, lights it, drops things so they land properly, and photographs it. The same place can become a film, a game you walk around in, and a pixel-art game. This repo holds the tools, everything learned while making them, and the way of working, so any Claude can open it and carry on.

Free, no graphics card, no accounts, no particular computer. A phone is enough to use it.

| | |
|---|---|
| ![The mule from Regret](showcase/regret.jpg) | ![First Watch](showcase/first-watch.jpg) |
| **[Regret](film/films/regret.mp4)**: a mule comes back to the fire. 12 seconds, with sound | **[First Watch](world/games/long_dusk/long_dusk.html)**: keep the fire lit until morning. A 3D game, 60 frames a second on a phone |
| ![The Long Dusk](showcase/long-dusk.png) | ![A camera on a table](film/films/three.jpg) |
| **[The Long Dusk](pixel/games/long_dusk/long_dusk.html)**: a journey in four colours, with shopkeepers who talk back | **[Three](film/films/three.jpg)**: made to pass for a photograph. It took zooming in to find it among real ones |

Both games are one file each: download it and open it in a browser. Also here: [the wagon camp](film/films/long_dusk.mp4) both games came from, and two more pictures, [Breakfast](film/films/breakfast.jpg) and [Bench](film/films/bench.jpg).

## Use it

Start a Claude Code session on this repo and say what you want in a sentence: *"make me ten seconds of a lighthouse in a storm"*. Claude reads [CLAUDE.md](CLAUDE.md) by itself and takes it from there.

By hand: `node studio.mjs setup` once, then `node studio.mjs` for the commands and `node studio.mjs test` to see every tool work (about a minute and a half on a new machine, downloads included).

## How the work goes

The full version is [docs/WORKFLOW.md](docs/WORKFLOW.md). In short:

1. **Read the request twice, then have a view.** The aim is the best, truest, most useful thing, not the thing most likely to please.
2. **Look at real ones first.** Real photographs, real games, real animals walking.
3. **Rough and early.** A small look takes 15 to 45 seconds. Say what's wrong, fix the worst, look again.
4. **Light in grey, small things by physics, surfaces up close.**
5. **Check it the way a person will meet it:** on a phone, on small speakers, on the screens nobody visits.
6. **Test it on a person's eye,** hidden among real ones. Their eye has beaten every measurement so far.
7. **Write down what was learned,** so the next piece starts further along.

| Making | The path |
|---|---|
| **A film** | set → camera → main light → wear and dust → life and sound → three stills → render → cut |
| **A picture that passes for real** | gather photographs → choose the room and its light → place and drop things → check light and physics → render → measure → hide it among real ones |
| **A 3D game** | rules first, played by bots → the place, built as a film set → bake its light → controls and screens → phone |
| **A 2-bit game** | the story with no screen → bots for balance → pictures from small film scenes → faces, sound, one tune |
| **A screen** | whose hand made it, what object is it, what do the numbers look like, what does it say when idle |
| **A voice** | say it → a listener writes down what it heard → give the mouth the same line |

## What's where

| | |
|---|---|
| [CLAUDE.md](CLAUDE.md) | what every Claude reads first: how to think here, and the rules |
| [studio.mjs](studio.mjs) | one command for everything |
| [film/](film/README.md) | films and stills with Blender; animals, fire, sound |
| [real/](real/README.md) | pictures that pass for photographs: galleries of real ones, measuring, the camera, blind tests |
| [world/](world/README.md) | 3D games in a browser; [how good games get their look](world/LOOKS.md) |
| [pixel/](pixel/README.md) | 2-bit games as one file |
| [voice/](voice/voice.py) | characters that speak |
| [ui/](ui/README.md) | how screens are designed, free typefaces, a pen-and-ink kit |
| [docs/](docs) | [how to work](docs/WORKFLOW.md), [what is known](docs/KNOWLEDGE.md), [the plan](docs/PLAN.md), [the log](docs/LOG.md), [the scores](docs/BENCH.md) |
| [tools/](tools) | the self-test, the browser the checks use, an idea shuffler |
| [showcase/](showcase) | the pictures on this page |

Models, surfaces and skies come from [Poly Haven](https://polyhaven.com) (CC0); typefaces from [Google Fonts](https://fonts.google.com).
