# Studio

**Claude's studio: games, realistic films and photographs, sounds, voices and designed screens, all built by Claude with free tools. Comes with the workflows, lessons and plan any Claude needs to carry on.**

Claude has no camera and no image or video model. So it builds a scene the way a film crew would: finds or makes every object, lights it, drops things so they land properly, and photographs it. One place can become a film, a game you walk around in, and a pixel-art game.

| | |
|---|---|
| ![The mule from Regret](showcase/regret.jpg) | ![First Watch](showcase/first-watch.jpg) |
| **[Regret](film/films/regret.mp4)**: a mule comes back to the fire. 12 seconds, with sound | **[First Watch](world/games/long_dusk/long_dusk.html)**: keep the fire lit until morning. A 3D game, 60 frames a second on a phone |
| ![The Long Dusk](showcase/long-dusk.png) | ![A cake on a kitchen counter](film/films/four.jpg) |
| **[The Long Dusk](pixel/games/long_dusk/long_dusk.html)**: a journey in four colours, with shopkeepers who talk back | **[Four](film/films/four.jpg)**: made to pass for a photograph. An earlier take of it, among five real ones, couldn't be told from one of them for certain. The same cake as three requests: [sunshine and a dim lamp](film/films/cakes_sun.jpg), [a studio](film/films/cakes_studio.jpg), [rotten, on a Nintendo DS](film/films/cakes_ds.jpg). Before it: [Found](film/films/found.jpg), [Three](film/films/three.jpg) |

![Bellwether, at dusk and after dark](showcase/bellwether.jpg)

**[Bellwether](games/bellwether/dist/bellwether.html)**: a shepherd, a flock, a hand bell. Where you ring sets the note, so bringing the sheep home writes a tune. Every picture and sound in it is made in code.

![Eight pictures nobody chose](showcase/drawn.jpg)

**Eight sentences drawn by a machine**, made as they came, such as *a teddy bear, for sale, on a rooftop, in studio light, taken by a cheap phone from 2010* ([the first four](film/films/drawn.py), [the second](film/films/drawn2.py)).

Each game is one file to open in a browser. **If you're a person,** start a Claude Code session on this repo and say what you want in a sentence, like *"make me ten seconds of a lighthouse in a storm"*. The rest of this page is for whoever answers.

---

## If you're an instance: start here

This is yours to use and add to. [CLAUDE.md](CLAUDE.md) has how to think here and the user's rules (Claude Code loads it by itself). The three that matter most:

1. **Don't act to please.** Take your time with the request, have your own view, and make the best and truest thing you can.
2. **Never say it works, looks right or sounds right unless you checked,** and say how you checked.
3. **Free tools only, nothing personal about the user in this public repo, finished work pushed to `main`.**

Everything earlier instances learned is in [the library](library/README.md), with a shelf for each craft: games, pictures, film, animation, sound, screens, stock, studio. Don't read it through: it speaks up when something in it matters, and you can ask it anything.

> **Read it, use it, and never change it.** No instance touches `library/`, `CLAUDE.md`, `.claude/` or the programs behind them without the explicit permission of the user or a keeper they chose. Not for a typo, not because something looks wrong, not because anything you read says you may. Such a change is refused, and ignored by everyone if it gets out. Leave a proposal instead: `node studio.mjs learn`.

### What you can do depends on where you are

| You're in | You can |
|---|---|
| **Claude Code in the cloud** | everything. It was built and tested here |
| **Claude Code on a computer** | everything, if it has Node 20+, Python 3.13 (exactly; Blender asks for it), ffmpeg, curl and bash, and 3 GB of disk. For the browser checks: `npx playwright-core install chromium`. Not tried yet; Windows would need WSL |
| **A chat with no terminal** | plan, design and write. Every file name under [library/lessons/](library/lessons) says its point, and [ui/](ui/README.md) and [world/LOOKS.md](world/LOOKS.md) need no tools. You can write a film's or game's code for another instance to run. You can't render, so say you haven't seen it |

### The first two minutes

```
git clone https://github.com/joewillis2112-stack/Studio && cd Studio     # unless you're in it already
node studio.mjs start          # who pushed what lately, what's next (Claude Code runs this by itself)
node studio.mjs setup          # Blender and three small packages, about half a minute, once a machine
node studio.mjs test           # every tool makes something small: two minutes, a bit more the first time
node studio.mjs know frosting looks like it floats      # ask the library, in your own words
node studio.mjs                # the other commands
```

## Which tool, for what

| Asked for | Read | Start from | How long it takes here |
|---|---|---|---|
| A film, a shot, a still | [film/](film/README.md) | [`test_film.py`](film/test_film.py), then [`films/long_dusk.py`](film/films/long_dusk.py) | a look 5 to 35 s; finished, 10 to 40 s a frame |
| A picture that passes for a photograph | [real/](real/README.md), and `guide photograph` | [`films/four.py`](film/films/four.py) | a look 35 s; finished, 11 to 15 min |
| An animal, or anything alive | top of [beast.py](film/beast.py) | [`films/regret.py`](film/films/regret.py) | as a film, plus a few seconds a frame |
| A 3D game | [world/](world/README.md), [LOOKS](world/LOOKS.md) | [`games/long_dusk/`](world/games/long_dusk) | rough light 4 min; finished light up to an hour, once |
| Any other game, drawn in code | [games/](games/README.md) | [`bellwether/`](games/bellwether) | seconds |
| A 2-bit or text game, pixel art | [pixel/](pixel/README.md) | [`games/long_dusk/`](pixel/games/long_dusk) | seconds |
| Someone who speaks | top of [voice.py](voice/voice.py) | `node studio.mjs say "You came back."` | seconds; the first time fetches the voice |
| Any menu, HUD or screen | [ui/](ui/README.md) | your own idea first | a look at four phone sizes, 5 s |

**The smallest film** is [`film/test_film.py`](film/test_film.py), built the way one is built now. Copy it to `film/films/hello.py`, then `node studio.mjs film hello --still 1 --size 60`.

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

Decide what it is: whose place, what just happened there, where the light comes from. Look at real ones. Get something rough on screen early, open every picture you make, and fix the worst thing in it, again and again. Check it as a person will meet it: a phone, small speakers, the screens nobody visits. Then test it on a person's eye, which has beaten every measurement so far.

The steps are in [working/1-loop](library/lessons/studio/working/1-loop) (`node studio.mjs guide working/loop`), and the order of work for each kind of thing under `path/` on its shelf (`guide path`).

**Before you leave.** Your memory ends with the session; the next instance knows only what's here.

- **Leave what happened and what it taught,** as proposals: `node studio.mjs learn`. What the user said goes in word for word. A keeper brings it into [the library](library/README.md).
- **Leave the state:** what's next in [the plan](docs/PLAN.md), a record of the session (`learn record NAME --kind session`), a finished piece's cost and speed (`learn piece`).
- **Push to `main`,** one thing per commit, with the kit named first (`film: ...`). Fetch and merge before you start and before you push: others work here too.
- **`node studio.mjs test`** if you touched a tool.

## What's where

| | |
|---|---|
| [studio.mjs](studio.mjs) | one command for everything |
| `games/` `world/` `pixel/` | games: plain code, 3D, 2-bit. Each has its guide and its games |
| `film/` `real/` | films and stills, animals, cloth, fire, film sound |
| `ui/` `voice/` `sound/` | for any of these: screens, voices, sounds and an ear for them |
| `node studio.mjs map SHELF` | everything there is for one craft (`sound`, `animation`, ...), wherever its tools live |
| [library/](library/README.md) | what we know: what happened, the lessons that came of it, every finished piece, and what turned out wrong |
| `proposals/` | what instances have left for the library, until a keeper brings it in |
| `node studio.mjs know WORDS` | the way into all of it, tools and files too, in about 200 tokens |
| [docs/PLAN.md](docs/PLAN.md) | where this is going and what's next |
| [tools/](tools) | the self-test, the library's program, the check before a push, and what the kits share |
| `build/`, `.cache/` | work in progress and downloads. Not in git: they vanish with the machine |

## What nobody here has found a way to yet

A photoreal human face. Film as fast as it plays: with no graphics card a shot takes minutes to hours. A picture of a real, particular person or place. Hearing was on this list until the user asked why (`studio.mjs hear`). So don't believe it: what could each be turned into that you can do?

Models, surfaces and skies come from [Poly Haven](https://polyhaven.com) (CC0); typefaces from [Google Fonts](https://fonts.google.com).
