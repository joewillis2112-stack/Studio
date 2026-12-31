---
claim: Render 4000 wide
when: it should bear zooming in; `ds` is 640 wide by nature
known: eye found-1
known: held four-4
uses: film.photo@4261cb
asks: resolution, zoom in, small details mushy, picture size, samples
catches: film /FILM\s*=\s*dict\([^\n]*size=\(\s*(?:[1-9]\d\d|1\d{3}|2[0-1]\d\d)\s*,/ with /film\.photo\(/ without /camera\s*=\s*.ds/
cue: Tiny details vanish when I zoom into my render, and it takes ages
cue: what resolution for the final still
since: 2026-12-24 studio
---
Smaller, and tiny things close up when somebody zooms: at 1536 wide the hole in a small R had less than one pixel. 18 samples is enough at that size: about 11 minutes. Keep the picture at full size too; `width=` is only for the size it's shown at.
