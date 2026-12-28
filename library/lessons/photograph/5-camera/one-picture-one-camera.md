---
claim: One picture, one camera
known: eye four-1
uses: film.photo@4261cb, film.camera@a0a530, develop.CAMERAS@c9ffd8
asks: lens, depth of field, background blur, phone, which camera, fstop
since: 2026-12-24 camera
---
`film.photo(samples=18, camera='phone')`, then leave `lens` and `fstop` out of `film.camera()`: lens, blur, grain and sharpening come as a set, and mixing two is seen by anyone. `studio`, `compact`, `old` and `ds` work the same way.
