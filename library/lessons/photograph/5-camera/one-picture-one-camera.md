---
claim: One picture, one camera
known: eye four-1
uses: film.photo@4261cb, film.camera@01722c, develop.CAMERAS@35febc
asks: lens, depth of field, background blur, phone, which camera, fstop
catches: film /film\.photo\([^\n;]*camera\s*=\s*.(?:phone|compact|old|ds)/ with /film\.camera\([^\n;]*\b(?:lens|fstop)\s*=/ without /camera\s*=\s*.studio/
cue: Picture has blur and sharpness from two different lenses at once
cue: setting lens blur and grain for photo
since: 2026-12-24 camera
confirmed: 2026-12-29 studio
---
`film.photo(samples=18, camera='phone')`, then leave `lens` and `fstop` out of `film.camera()`: lens, blur, grain and sharpening come as a set, and mixing two is seen by anyone. `studio`, `compact`, `old` and `ds` work the same way.
