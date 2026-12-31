---
by: frank
kind: reading
date: 2026-12-31 09:50
about: An endless block world in a phone browser: how it was made to run, with numbers
asks: minecraft like, voxel game, blocks world on a phone, chunks, terrain generation in a worker, block light, meshing, greedy
---
From the old repo's block world (pokecraft/), generated with real Minecraft rules in WebAssembly.

- **Generate and mesh in one worker.** 40 to 65 ms to make a chunk, 5 to 20 to mesh it, 2,000 to 3,000 triangles; a view of three chunks around is 31,000 triangles in 30 draw calls. The worker's code can sit in the page as a string and start from a blob, with the page itself as the way out.
- **Shade in the mesh:** corner darkening and the height of the open sky per corner, no lighting engine. Lamps: flood outwards a block at a time, 14 blocks past the chunk, as a second value per corner, mixed with the hour in one line of shader. A carried lamp is one number in the shader; hang it on the player, not on the friend behind.
- **A worker's answer can undo a newer change.** Number every edit, and let each answer say the last one it knows of; apply the later ones again on top.
- Three layers: solid, cut out, water. Leaves are no place to stand, or creatures appear on treetops.
- Turn the renderer's colour management off when the shade is baked in, or it is converted twice and washes out.
- Players notice a wrong digging time: hardness × 1.5 ÷ the tool's speed, × 5 without the right tool.
- Meeting creatures: count the distance walked and roll once a block, about 1 in 10, with a few safe steps after each fight.
