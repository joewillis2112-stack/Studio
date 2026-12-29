---
claim: Nothing small is set down by hand
known: eye bench-2
known: held bench-5
uses: film.drop@c92684, film.physical@533474
asks: floating, hovering, intersecting, standing on edge, passing through, gravity, scatter, pile
cue: I placed each crumb and cup by hand and it took forever
cue: placing small objects on a table
catches: film /(?i)(?<![a-z.])(?:pens?|pencils?|papers?|notes?|spoons?|forks?|knife|knives|coins?|cards?|screws?|nails?|curls?|shavings?|glasses|cables?|books?|cutlery|corks?|pebbles?|dice|apples?|lemons?|oranges?|biscuits?|cookies?)(?![a-z(])/ with /film\.photo\(/ without /film\.(?:drop|settle)\(/
since: 2026-12-24 studio
confirmed: 2026-12-29 studio
---
`film.drop(things, onto)` lets it fall, and takes what `film.model` gives back. Every look says by itself what hovers, is sunk or passes through; `film.physical(things, onto)` also finds what would tip, and must print `0 wrong`. A pile of flat things falls one at a time. A thin shell (a sink, a bowl) holds nothing up: drop onto a solid stand-in, and take it away after. Don't drop onto a finely modelled thing: leave it out and check it after.
