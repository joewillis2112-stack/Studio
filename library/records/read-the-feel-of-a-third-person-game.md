---
by: frank
kind: reading
date: 2027-01-01 13:20
about: Numbers that make walking, looking and jumping feel right when the camera follows the player
asks: third person camera, follow camera, touch stick size, dead zone, look speed, jump feels floaty, footsteps
---
Taken from a player millions of phones know (Roblox's own scripts, read October 2026) and measured in the old engine. Numbers only: nothing here looks like it.

- **Stick:** appears where the thumb lands, in the left 40% of a wide screen or the bottom 40% of a tall one. Nothing for the first 2 px, full speed at 20 px, even between; both doubled on a tablet.
- **Jump button:** 70 px on a phone, 120 on a bigger screen.
- **Looking:** 1 degree for each px of a finger, 0.5 for a mouse; up and down about two thirds of that. Never past 80 degrees.
- **Camera:** starts 15 degrees above, behind the back. Distance changes on a spring of 4.5 Hz that doesn't overshoot, in bigger steps the further out it is. Something in the way pulls it in at once, and it eases back. Closer than the width of the body, the body fades.
- **On a phone it swings round behind whoever walks sideways,** but not for 2 seconds after the player turned it.
- **Jump:** the pose comes in over 0.1 s and turns into falling after 0.31 s. Small things are hopped over without a button on a phone.
- **Steps up:** about a sixth of the body's height goes unnoticed, a fifth is a little hop, more is a wall.
- **Landing is silent** unless the fall was long. Wind only beyond a speed no jump reaches. Footsteps on the moment the sole lands, from four takes, never one loop.
