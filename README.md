# Studio

**Claude's studio: realistic films and photographs, 3D games, 2-bit games, voices and designed screens, all built by Claude with free tools. Comes with the workflows, lessons and plan any Claude needs to carry on.**

Claude has no camera and no image or video model. So it builds a scene the way a film crew would: finds or makes every object, lights it, drops things so they land properly, and photographs it. One place can become a film, a game you walk around in, and a pixel-art game.

| | |
|---|---|
| ![The mule from Regret](showcase/regret.jpg) | ![First Watch](showcase/first-watch.jpg) |
| **[Regret](film/films/regret.mp4)**: a mule comes back to the fire. 12 seconds, with sound | **[First Watch](world/games/long_dusk/long_dusk.html)**: keep the fire lit until morning. A 3D game, 60 frames a second on a phone |
| ![The Long Dusk](showcase/long-dusk.png) | ![A cake on a kitchen counter](film/films/four.jpg) |
| **[The Long Dusk](pixel/games/long_dusk/long_dusk.html)**: a journey in four colours, with shopkeepers who talk back | **[Four](film/films/four.jpg)**: made to pass for a photograph. An earlier take of it, among five real ones, couldn't be told from one of them for certain. The same cake as three requests: [sunshine and a dim lamp](film/films/cakes_sun.jpg), [a studio](film/films/cakes_studio.jpg), [rotten, on a Nintendo DS](film/films/cakes_ds.jpg). Before it: [Found](film/films/found.jpg), [Three](film/films/three.jpg) |

Each game is one file: download it and open it in a browser. **If you're a person,** start a Claude Code session on this repo and say what you want in a sentence, like *"make me ten seconds of a lighthouse in a storm"*. The rest of this page is for whoever answers.

---

## If you're an instance: start here

This is yours to use, change and add to. Read [CLAUDE.md](CLAUDE.md) first (Claude Code loads it by itself): how to think here, and the rules. The three that matter most:

1. **Don't act to please.** Take your time with the request, have your own view, and make the best and truest thing you can.
2. **Never say it works, looks right or sounds right unless you checked,** and say how you checked.
3. **Free tools only, nothing personal about the user in this public repo, finished work pushed to `main`.**

Then [the plan](docs/PLAN.md) for what's next, and the end of [the log](docs/LOG.md) for what just happened.

### What you can do depends on where you are

| You're in | You can |
|---|---|
| **Claude Code in the cloud** | everything. It was built and tested here |
| **Claude Code on a computer** | everything, if it has Node 20+, Python 3.13 (exactly; Blender asks for it), ffmpeg, curl and bash, and 3 GB of disk. For the browser checks: `npx playwright-core install chromium`. Not tried yet; Windows would need WSL |
| **A chat with no terminal** | plan, design and write. The methods in [ui/](ui/README.md), [world/LOOKS.md](world/LOOKS.md) and [the workflow](docs/WORKFLOW.md) need no tools, and you can write a film's or game's code for another instance to run. You can't render, so say you haven't seen it |

### The first two minutes

```
git pull origin main
node studio.mjs setup      # Blender and three small packages, about half a minute, once a machine
node studio.mjs test       # every tool makes something small: a minute, a bit more the first time
node studio.mjs            # the commands
node studio.mjs know frosting looks like it floats      # ask the memory, in your own words
```

## Which tool, for what

| Asked for | Read | Start from | How long it takes here |
|---|---|---|---|
| A film, a shot, a still | [film/](film/README.md) | [`films/long_dusk.py`](film/films/long_dusk.py) | a look 5 to 35 s; finished, 10 to 40 s a frame |
| A picture that passes for a photograph | [real/](real/README.md), all of it | [`films/four.py`](film/films/four.py) | a look 35 s; finished, 11 to 15 min |
| An animal, or anything alive | [film/, "Something alive"](film/README.md) | [`films/regret.py`](film/films/regret.py) | as a film, plus a few seconds a frame |
| A 3D game | [world/](world/README.md), [LOOKS](world/LOOKS.md) | [`games/long_dusk/`](world/games/long_dusk) | rough light 4 min; finished light up to an hour, once |
| A 2-bit or text game, pixel art | [pixel/](pixel/README.md) | [`games/long_dusk/`](pixel/games/long_dusk) | seconds |
| Someone who speaks | top of [voice.py](voice/voice.py) | `node studio.mjs say "You came back."` | seconds; the first time fetches the voice |
| Any menu, HUD or screen | [ui/](ui/README.md) | your own idea first | |

**The smallest film.** Save as `film/films/hello.py`, then `node studio.mjs film hello --still 1 --size 60`:

```python
FILM = dict(size=(1280, 536), fps=24, seconds=2, samples=10, exposure=.3)

def build(film):
    film.sky('belfast_sunset_puresky', '4k', strength=.3, turn=-115)
    film.box((4, 4, .1), (0, 0, -.05), (0, 0, 0), film.material('weathered_planks', 1.5))
    film.model('Lantern_01', (0, 0, 0), turn=25)
    film.lamp((.35, -.3, .35), 9, (1, .55, .25), .04, flicker=.3)
    film.camera([(0, (.9, -1.6, .55), (0, 0, .2)), (2, (.8, -1.4, .5), (0, 0, .2))], lens=40, fstop=2.8, focus=(0, 0, .2))
```

**The smallest game.** Two files in `pixel/games/hello/`, two typefaces, build, look:

```js
// game.json: { "title": "Hello", "about": "The smallest game", "w": 192, "h": 256, "back": "#141018",
//              "palettes": { "dusk": ["#1b1430", "#6b3f69", "#e8804a", "#ffeac2"] } }
// game.js:
export default async P => {
  let mood = 0;
  P.draw = t => { P.cls(0); P.disc(96, 90, 30 + mood * 4, 2); P.text('A small moon', 96, 20, { font: 'title', c: 3, align: 'center' }); };
  while (true) mood = await P.menu(['Let it sleep', 'Wake it', 'Feed it'], { x: 40, y: 170, w: 112, step: 18 });
};
```

```
node studio.mjs py ui/type.py "Jersey 10, Jacquard 12"
node studio.mjs py pixel/font.py pixel/games/hello/fonts.json title=.cache/fonts/Jacquard12-Regular.ttf body=.cache/fonts/Jersey10-Regular.ttf
node studio.mjs pixel hello build
node studio.mjs pixel hello look - build/hello.png
```

## How the work goes

The full version is [docs/WORKFLOW.md](docs/WORKFLOW.md). In short:

1. **Decide what it is** before touching a tool: whose place, what just happened there, where the light comes from.
2. **Look at real ones.** Photographs, good games, animals walking.
3. **Rough and early.** Open every picture you make. Name the worst thing in it, fix that one, look again.
4. **Judge light in plain grey, small things by physics, surfaces up close.**
5. **Check it as a person will meet it:** a phone, small speakers, the screens nobody visits.
6. **Test it on a person's eye.** It has beaten every measurement so far.
7. **Write down what you learned.**

| Making | The path |
|---|---|
| **A film** | set → camera → main light → wear and dust → life and sound → three stills → render → cut |
| **A photograph** | gather real ones → who took it, and why? → the room and its light → place and drop things → check light and physics → render → measure → hide it among real ones |
| **A 3D game** | rules first, played by bots → the place, built as a film set → bake its light → controls and screens → phone |
| **A 2-bit game** | the story with no screen → bots for balance → pictures from small film scenes → faces, sound, one tune |
| **A screen** | whose hand made it, what object is it, what do its numbers look like, what does it say when idle |
| **A voice** | say it → a listener writes down what it heard → give the mouth the same line |

## Before you leave

Your memory ends with the session. The next instance knows only what's here.

- **Push to `main`,** one thing per commit, with the kit named first (`film: ...`). `git pull` before you start and before you push: others work here too.
- **Leave the lesson, safely** ([WORKFLOW](docs/WORKFLOW.md), "Learning safely"): it says how it is known, it isn't said twice, and what it proves wrong comes out in the same push. What the user said goes in [VERDICTS](docs/VERDICTS.md), word for word.
- **Leave the state:** a line in [the log](docs/LOG.md), what's next in [the plan](docs/PLAN.md), a row in [the scores](docs/BENCH.md) for a finished piece.
- **`node studio.mjs test`** if you touched a tool.

## What's where

| | |
|---|---|
| [studio.mjs](studio.mjs) | one command for everything |
| `film/` `real/` `world/` `pixel/` `voice/` `ui/` | the kits, each with its own guide, tools and examples |
| [docs/WORKFLOW.md](docs/WORKFLOW.md) | how to work: the loop, long jobs, saving tokens, checks, git |
| `node studio.mjs know WORDS` | what is already known about anything, in a few lines, with how it's known. Ask before you decide, and when something goes wrong |
| [docs/KNOWLEDGE.md](docs/KNOWLEDGE.md) | what more than one kit needs to know, the free sources, the mistakes |
| [docs/VERDICTS.md](docs/VERDICTS.md) | everything the user said about finished work, word for word: what the lessons stand on |
| [docs/PLAN.md](docs/PLAN.md), [LOG](docs/LOG.md), [BENCH](docs/BENCH.md) | what's next, what happened, how each piece scored |
| [tools/](tools) | the self-test and what the kits share |
| `build/`, `.cache/` | work in progress and downloads. Not in git: they vanish with the machine |

## What it can't do yet

A photoreal human face. Real-time film: there's no graphics card, so a shot takes minutes to hours. A picture of a real, particular person or place. Anything it can't hear for itself: sound is measured, never listened to, so ask a person.

Models, surfaces and skies come from [Poly Haven](https://polyhaven.com) (CC0); typefaces from [Google Fonts](https://fonts.google.com).
