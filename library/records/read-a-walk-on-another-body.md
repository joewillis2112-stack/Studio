---
by: frank
kind: reading
date: 2027-01-01 13:20
about: Putting a ready-made walk on a different character, and bones into a mesh that has none
asks: retarget animation, walk cycle looks wrong, arms stick out, t-pose, rig a mesh, free animations, kaykit
---
From the old engine's side branch, December 2026, where KayKit's free clips (CC0: idle, walk, run, jump, sit; no climb or swim) were moved to slimmer bodies.

- **Carry over each bone's turn in the world, measured from the rest pose,** never the turn of the joint. Put the source's own rest pose through first: everything has to come out as no turn at all.
- **Arms that stand out on the first body stand out on every other.** Taking that turn away isn't enough: a level arm swings about the upright, and on a hanging arm the same turn is only a twist. Turn the whole movement by what brings the idle arm down.
- **Judge an arm by where the upper arm points.** A twist can't be seen there, and the angle alone hides it.
- **Measure a walk before using it:** the arms swing against each other, and each against the leg on its own side. Of three, one swung arm and leg together and one held both arms back. Legs of one clip with the arms of another is fine if they are in step.
- **A jump clip starts with a crouch,** and that crouch then happens in the air. Cut it to begin at the deepest point.
- From a T-pose, straight down buries the arms in a broad chest: 68 degrees hung them beside it.
- **Look from the side.** From behind, a cape hid that walk and run were the same.

**A mesh without bones** (one made from a picture): find its front by trying the 24 ways to lay it against the drawing. Hands come welded to thighs: cut the faces that join an arm to a leg and close the holes, or a walk stretches skin between them. Below the hips a point belongs to whichever limb is nearer along the surface, not through the air.

**Added 2027-01-02. A drawing becomes a small blocky figure, without any generator:** find the parts from the outline, take the colours at 8 to 32 squares across the head, stamp the eyes in so that they survive, and fill the back in from the edges. That half worked; the real figure after it was never made.
