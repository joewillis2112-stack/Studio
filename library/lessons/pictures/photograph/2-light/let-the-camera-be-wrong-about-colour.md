---
claim: Let the camera be wrong about colour
when: a phone or a home camera is meant; a studio photographer corrects the colour
known: measured 60 snapshots
uses: develop.develop@572988
asks: white balance, yellow, blue, tint, colour cast, orange picture
cue: Room photo comes out yellow and green, too much colour in every shot
cue: indoor photo looks too yellow, correct white balance
since: 2026-12-24 camera
confirmed: 2026-12-29 claude
---
Leave `warm=` alone: it guesses the light and takes out nine tenths, so a bulb-lit room stays yellow. Half of real snapshots have a `cast` over 5.7, a yellow room about 12. Far to the green is a fault, not a style.
