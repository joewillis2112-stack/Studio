---
claim: The way to a 3D game
known: noticed watch by studio
calls: /3-?d (?:\w+ )?(?:game|world|place)s?|first.person|walk around|open world|triple.?a|high.end (?:\w+ )?(?:graphics?|games?)|graphics? games?/
asks: which example to copy from, first person, 3d game, walk around, high end graphics, triple a, steps, order
cue: Starting a browser 3D game, what should I build first
cue: steps to build a browser 3D game
since: 2026-12-26 studio
confirmed: 2026-12-29 studio
---
Skip what the request doesn't need. Copy how it is built, not how it looks: `world/games/long_dusk/`.

1. **Read the sentence.** List each separate thing it asks for. Tick them off at the end. Look at how others do it: `world/looks.py` (decide-what-it-is-first, what-comes-first-came-to-everybody, match-a-famous-relative-first, examples-are-ideas, how-other-games-look, look-for-an-open-rebuild-first)
2. **Rules first, nothing drawn.** `rules.js`, played by `bots.mjs`: is it a game? (rules-with-nothing-drawn, a-winning-bot-may-be-stuck)
3. **The place, as a film set.** `place.py` (reuse-the-set, look-from-every-side, what-to-look-for-in-a-frame)
4. **Draft light.** `bake --draft` (a-draft-map-is-coarse, bake-as-one-object, light-goes-in-grey-planes, zero-size-holes-break-a-bevel)
5. **Controls and screens.** `controls.js`, then path/a-screen. The first minute teaches with nothing at stake (show-what-is-being-asked, start-in-light, wrap-angles-every-time, touch-action-on-the-play-area-only, keep-a-quick-tap, ios-double-tap-zoom)
6. **Real light.** `bake` (bake-again-after-any-change, roll-light-off-beside-a-lamp, mist-takes-the-grounds-colour, keep-blue-out-of-fire, scans-carry-false-emission, threejs-colour-twice)
7. **Speed.**  (shrink-the-picture-not-the-canvas, never-resize-the-canvas-in-play, what-made-frames-cheaper, software-drawing-says-nothing-about-speed)
8. **Check.** `world NAME check`, then phone sizes (clamp-before-pow, check-these-sizes, 44-pixels, headless-hides-touch-bugs, force-the-rare-screens)
9. **Show it.** Go back to the list from step 1. Say what you checked and what is still weak: `learn piece`. A page to play: `build` (a-whole-html-document, check-it-as-it-will-be-met, say-what-you-expect-first, show-it-plainly)
