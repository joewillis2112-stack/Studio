---
by: frank
kind: reading
date: 2026-12-31 09:50
about: Rebuilding an old game exactly: the original runs beside it and is compared tick by tick
asks: port a game, rewrite an old game, make it behave exactly like the original, decompile, bit exact, test a port
---
From porting the Quake server, C to Rust, in the old repo: 72 of 72 runs came out the same to the bit.

- **Build the original first, as the judge.** Id's C compiles nearly as it is with about 60 lines of stubs, and it is cheap. 32-bit, plain C, SSE and no x87.
- **Prove that the judge can fail.** Change one number the game can't put right by itself: friction 4 to 4.01 parted on the first frame; gravity 800 to 801 was quietly overwritten by the map, and proved nothing.
- **Keep single and double precision as they were,** left to right, in every expression. That made it match at the first try. So did writing out the C library's own `rand()`.
- Compare strings by what they say, never by where they are.
- **Lift the scripts, not the engine.** Duke Nukem's own script language ran in another world once the host told it what it sees and carried out what it orders.
- Read the original before writing it: memory of a routine was close and wrong. Check what a port really ships, too: one used stand-ins for the part that mattered.
- Order of ease: a rebuild exists; the source was released; the engine ships readable code (LÖVE, PICO-8, C#, Godot, RPG Maker, Ren'Py); the formats are documented; the bare binary, which is weeks.
