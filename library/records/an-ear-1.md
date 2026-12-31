---
by: frank
kind: trial
date: 2026-12-31 14:10
piece: bellwether
about: An ear for an instance that can't hear: how well it hears, and what it heard in our own work
asks: can an instance hear, how good is the ear, audio to text, spectrogram, what does the game sound like, do the sheep sound like sheep
---
The user asked why nobody here can hear, and whether a sound couldn't be turned into something readable. It can: `node studio.mjs hear FILE` (`sound/ear.py`). Two free listeners, notes, roughness, loudness, faults, and a picture.

**How well.** Of 40 labelled recordings (ESC-50, twenty kinds, used here only to test) it named 34 right at once and 36 in its first four guesses. It takes crickets for a rattle, and wind for a vehicle or music. All 50 notes of Bellwether's five hills were read right.

**Against the user's own ears,** without being told what they had said (bellwether-2): "pleasant" and "consistent in the type of sound", "raising and lowering in pitch". It called all five hills the same thing at nearly the same certainty (music, 72 to 77%), smooth, ten notes going up.

**What nobody knew.** None of the five kinds of sheep in Bellwether is heard as a sheep: a boing. A real one is, at 84 and 90%. The lowest bell loses nearly all of itself on a phone's speaker. The hills are pleasant and the animals are cartoons; the user liked the game as it was, so nothing in it was changed.

**Made with it.** `sound/palette.js`: a ewe, a lamb, a ram, from a throat and a mouth in plain numbers. Variations were tried until two listeners who don't know each other agreed; then, on 48 calls neither had been tuned on, 43 were named sheep, bleat or goat first.

**Its own mistakes, found the same day.** It read stereo 3 dB too loud, so two films seemed to clip that don't. And it took a strike for a click. Both have a check now (`sound/test_ear.py`). What an ear says is as good as its last test.
