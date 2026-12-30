---
claim: The way to a 3D game
known: noticed watch by studio
calls: /3-?d (?:\w+ )?(?:game|world|place|run|track|course|maze|simulator)s?|low.?poly|(?:playable|games?) in (?:a|the|my|your) browser|browser games?|first.person|walk around|open world|triple.?a|high.end (?:\w+ )?(?:graphics?|games?)|graphics? games?/
asks: which example to copy from, first person, 3d game, walk around, high end graphics, triple a, steps, order
cue: Starting a browser 3D game, what should I build first
cue: steps to build a browser 3D game
proof: way
since: 2026-12-26 studio
---
Skip what the request doesn't need. Copy how it is built, not how it looks: `world/games/long_dusk/`.

1. **Read the sentence.** List each separate thing it asks for, and tick them off at the end. Look at how others do it: `world/looks.py` (what-comes-first-came-to-everybody, match-a-famous-relative-first, examples-are-ideas, how-other-games-look, look-for-an-open-rebuild-first)
2. **Rules first, nothing drawn.** `rules.js`, played by `bots.mjs`: is it a game? A bot that always wins may be stuck where nothing reaches it
3. **The place, as a film set.** `place.py` (look-from-every-side)
4. **Draft light.** `bake --draft`: 512 pixels for everything, so stripes on small things are its size (bake-as-one-object, light-goes-in-grey-planes)
5. **Controls and screens.** `controls.js`, then path/a-screen. A tap shorter than a step still counts. The first minute teaches with nothing at stake (show-what-is-being-asked, start-in-light, wrap-angles-every-time, touch-action-on-the-play-area-only)
6. **Real light.** `bake`, all of it, after any change to the set. Mist takes the ground's colour, or a plain becomes a lake; fire keeps blue near zero, or it goes pink (scans-carry-false-emission)
7. **Speed.** (shrink-the-picture-not-the-canvas, never-resize-the-canvas-in-play, what-made-frames-cheaper, software-drawing-says-nothing-about-speed)
8. **Check.** `world NAME check`, then phone sizes: `studio.mjs screen` (clamp-before-pow, 44-pixels, headless-hides-touch-bugs)
9. **Show it.** Go back to the list from step 1. Say what you checked and what is still weak: `learn piece`. A page to play: `build` (a-whole-html-document, say-what-you-expect-first)
