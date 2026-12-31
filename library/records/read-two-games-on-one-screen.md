---
by: frank
kind: reading
date: 2026-12-31 09:50
about: Running one game inside another: what worked, from two that were built
asks: one game drawn over another, hidden game, combine two engines, control an emulated game by touch
---
From Pokémon Red running inside a block world, and Duke's creatures in the same one.

- **One loop drives both.** The guest is stepped by the host at its own rate and never owns a loop, a clock or a sound output.
- **Drawing a game's screens over another world, without knowing them:** render its frame twice, with the world layer cleared to two different colours. What differs is the world: make it see-through. Fades come out right by themselves.
- **Who has the controls?** The guest, unless its layer is fully see-through and it shows its overworld. No list of menus needed.
- **Tapping a hidden game's menu:** find its own cursor in the picture, press up or down until it stands on the line that was tapped, then confirm.
- **Change a guest only through its own functions** (level up, evolve, add an item before the fight begins, for it copies the bag). Reimplemented numbers drift.
- **Its battles in 3D:** keep the camera at the player's eyes. Behind the shoulder it clips into trees. An opponent closer than 3.5 blocks is moved back to 5.
- **Powers that cross over fight each other** and can delete a loop: a partner that scares weak creatures off meant some players never met any. Try power against power, and make such a one a choice.
- Of the two, the user said they "read as a mod" (mashups-1): each brought one part of its game across, not the whole.
