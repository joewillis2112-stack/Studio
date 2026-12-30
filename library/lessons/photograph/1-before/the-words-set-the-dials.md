---
claim: The words of the request set the light, the camera and the state of the thing
known: user range-1
uses: film.softbox@eb3370, film.photo@4261cb, develop.CAMERAS@35febc
asks: prompt, request, style, quality level, realistic, studio quality, nintendo ds, range, preference
cue: How do I match the lighting to what my request actually said
cue: what does realistic mean for this request
since: 2026-12-28 camera
confirmed: 2026-12-29 claude
---
Realistic is not a look. Read the request for three separate things and put each where it says, however good or bad that is. What it doesn't say, choose from who took it and why. Never steer towards the look of the last picture, and don't ask if they like it: check it's what the words said.

- **Light,** what's switched on: from three `film.softbox()` flashes or `film.sun()` through a window wall, to one tube at `dim=.12` with somebody standing in it.
- **Camera,** `film.photo(camera=)`: `studio`, then `phone`, `compact`, `old`, down to `ds` (640 x 480, noise, a shaking hand).
- **The thing itself:** from clean and set down with care, to sunk, mouldy and running (`rot()`, `fuzz()`, `ooze()` in `film/films/cakes.py`, which is one set at five settings: `--take sun | studio | phone | ds | upload`).
