---
by: frank
kind: reading
date: 2026-12-31 09:50
about: A character that walks, jumps and climbs without sliding, sinking or catching on stairs
asks: feet slide, character controller, stairs, slopes, jump height wrong, walk cycle speed, blend animations, swim out of water
---
Measured in the old engine, on a body of blocks driven by a physics engine.

- **Don't stand a capsule on the ground.** It lost speed uphill, hopped downhill and stuck on stairs. Start it a step's height above the feet, find the floor with rays, and hold the height with a spring: slopes from 15 to 75 degrees and stairs came right in one change. Rays against the physics, not the picture.
- **A jump is exact at any frame rate** if each step moves by the mean of its first and last speed. With the new speed alone it goes too high (6.79 for 6.37).
- **Feet that don't slide:** the legs' rate goes by the speed of the sole as it passes under the hip, not by the average of its swing. Under 8% slip, from about 100%.
- **Clips only set some joints.** Go back to the rest pose before each new clip, or the last one's pose stays in: it walked lying on its back after dying.
- **Stacks that sink or wobble** want smaller steps, 4 to a frame, with once-a-frame events sent once.
- **A strong spring at its force limit has no damping left** and swings. Cap the speed of approach at what the limit can brake: the root of 2 × slowing × distance.
- **Out of the water:** swimming against a bank lifts you while there is room to stand within two blocks above. Without that rule people were stuck in ponds. Pick one speed rule in water; two average out.
- Collision sets the speed to nothing, so decide on a step up by the distance moved, not by the speed after it.
