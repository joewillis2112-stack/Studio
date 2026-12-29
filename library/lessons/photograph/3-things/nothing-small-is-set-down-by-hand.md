---
claim: Nothing small is set down by hand
known: eye bench-2
known: held bench-5
uses: film.drop@382ed7, film.physical@d2b6a9
asks: floating, hovering, intersecting, standing on edge, passing through, gravity, scatter, pile
cue: I placed each crumb and cup by hand and it took forever
cue: placing small objects on a table
catches: film /(?i)\b(?:pens?|pencils?|papers?|notes?|spoons?|forks?|knife|coins?|cards?|clips?|keys?|curls?|shavings?|glasses|cables?|books?|cutlery|crumbs?)\b/ with /film\.photo\(/ without /film\.(?:drop|settle)\(/
since: 2026-12-24 studio
---
`film.drop(things, onto)` lets it fall; `film.physical(things, onto)` must print `0 wrong`. A pile of flat things falls one at a time. Don't drop onto a finely modelled thing: leave it out and check it after.
