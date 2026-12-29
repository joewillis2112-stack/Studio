---
claim: Every light tells the same story
known: eye bench-6
known: held three-2
uses: film.agree@a9d139, film.sky@2527a6
asks: shadow on the wrong side, two suns, lights disagree, lit from both sides, fill light
catches: film /film\.sky\(/ with /film\.photo\(/ with /film\.(?:window|softbox|sun)\(/ without /cap\s*=/
cue: Room has a lamp but the windows still light it from a different side
cue: adding sky environment alongside a main lamp
catches: film /film\.(?:window|lamp|sun|softbox)\(/ with /film\.photo\(/ without /film\.agree\(/
since: 2026-12-24 studio
---
Photographed rooms have lamps of their own: `sky(id, cap=4)` whenever something else is the main light. `film.agree(at)` must not say they disagree.
