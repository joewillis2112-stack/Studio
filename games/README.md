# Games made in plain code

For a game that needs no kit: seen from above or from the side, drawn with code on a canvas, sound made with Web Audio, one HTML file. [Gloamreach](gloamreach/README.md) stands here too: a 3D world grown from a word, with real physics, on its own libraries. A place to walk around in is [world/](../world/README.md); pixels, text and menus are [pixel/](../pixel/README.md). The order of work for any game: `node studio.mjs know path/a-game`.

Start from how [Bellwether](bellwether/README.md) is built, never from how it looks or plays:

| File | What it holds | Why it is apart |
|---|---|---|
| `src/rules.js` | the whole game: `step(state, input, dt)`, no drawing, no clock, no `Math.random()` it wasn't handed | bots play a thousand evenings in seconds, and the same start gives the same game |
| `tests/bots.mjs` | players who see only what a person could | whoever does nothing has to lose; whoever plays the way people do has to win |
| `src/draw.js` | the state, drawn | what never moves is painted once and kept; only what moves is drawn each frame |
| `src/sound.js` | every sound, from what the rules say happened; what has a name already comes from `sound/palette.js` (`studio.mjs sounds`) | measured offline: is it there, does it clip, is it lost on a phone. Then `studio.mjs hear`: is it what you meant? |
| `src/game.js` | input, screens, the loop | |
| `tests/play.mjs` | start to finish in a real browser, as a phone and as a PC | with `tools/browser.mjs` |
| `build.mjs` | one file in `dist/` | |

What held up:

- **One world for every screen.** The area stays the same and its sides follow the screen; every place is a share across and a share up. Bots play it wide, tall and square.
- **A whole scene costs nothing if it is painted ahead.** Paint it at a few hours of the day and fade between them.
- **One action that does two jobs** gives a small game its shape. In Bellwether the ring that calls the sheep also writes the tune.
- **Whoever walks can be checked:** `tools/track.mjs` hands a canvas figure or a three.js one to `film/moves.py`, which says how far its feet slide.
- **On an iPhone** Web Audio is silent with the side switch on, unless `navigator.audioSession.type = 'playback'` is set first. From the documentation: not heard on a real one yet.

A bot can't say whether it is fun, nor the ear whether it is lovely. Ask, and write down what they say: that is what the game was for.
