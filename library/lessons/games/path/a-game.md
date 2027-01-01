---
claim: The way to a game
known: noticed bellwether by frank
beside: a-2-bit-game, a-3d-game, a-mashup
asks: which kind of game to make, small browser game, 2d game, arcade game, puzzle game, game drawn in code, steps, order
cue: I want to make a small game that isn't 3D or pixel art, where do I begin
cue: steps to build a little browser game from nothing
proof: way
since: 2026-12-31 frank
---
Skip what the request doesn't need. A place to walk around in: path/a-3d-game. Pixels, text or menus: path/a-2-bit-game. Two games in one: path/a-mashup. Anything else: this, with `games/README.md`.

1. **Read the sentence.** List each separate thing it asks for, and tick them off at the end. Then the one thing the player does again and again: what is it, and what does it leave behind?
2. **The rules, with nothing drawn.** `rules.js`, played by bots who see only what a player could. Doing nothing must lose; playing the way people do must win. When a bot loses, watch it lose before you touch the rules: it may play like nobody would
3. **One world for every screen.** Same area, sides that follow the screen, places as shares of it. Bots play it wide, tall and square
4. **Draw it.** What never moves is painted once and kept. The light, a shape, a row of things can say what a number would (how-other-games-look)
5. **Sound, from what the rules say happened.** `studio.mjs hear` says what each one is, unprompted, and what a phone loses of it; `sound/palette.js` has some by name (read-a-players-rhythm-against-their-own-gap, recorded-sounds)
6. **Every screen.** path/a-screen. The first minute teaches with nothing at stake. On a phone one finger can do what three buttons would: read-one-finger-controls. A closing screen goes where nothing else is happening
7. **Play it through.** `games/bellwether/tests/play.mjs`: start to finish in a real browser, as a phone and as a PC. It fails for no reason? read-testing-a-game-that-runs (headless-hides-touch-bugs, touch-action-on-the-play-area-only, never-resize-the-canvas-in-play)
8. **Show it.** Go back to the list from step 1. Say what you checked, and that nobody has held it yet. What making it taught goes in its entry: `learn piece`. Small games are made for that. A page to play: `build` (a-whole-html-document)
