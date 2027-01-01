# Gloamreach

A dark-fantasy survival game for a phone or a PC browser, made in September 2026, before the studio began. Every world grows from a word you type: 2 km of moor, wood, mire and mountain, 78 places joined by old roads, six guardians to beat and six beacons to light. Day and night, weather, dread in the dark, crafting, a map that fills in, and sound made in code.

**Play:** open `dist/gloamreach.html` (one file, 5 MB; offline the lettering falls back to the machine's own).

| | |
|---|---|
| `src/main.js`, `state.js` | the rules and the loop |
| `src/world/` | the land from a word: ground, places, roads, sky. `chunks.js` is the only one that asks for ground |
| `src/entities/` | the player, the enemies and their bodies, built in code |
| `src/physics.js` | Rapier: bodies, barrels that go off in a chain, ragdolls |
| `src/ui.js`, `input.js` | menus, the thumb stick, keys and gamepad |
| `src/config.js`, `items.js` | the numbers to turn |

**Build:** `npm install` in this folder once, then `node games/gloamreach/build.mjs`.
**Checks,** about a minute each: `node games/gloamreach/tests/smoke.mjs` (`--mobile`), `combat.mjs`, `flow.mjs` (from the first shrine to the ending). Pictures land in `build/gloamreach/`.
