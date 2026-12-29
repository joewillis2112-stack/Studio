---
claim: Develop, don't re-render
known: noticed bench, watch by studio
uses: develop.develop@572988
asks: change exposure, colour, quick tweak
cue: Every exposure tweak means another full render, it's painfully slow
cue: exposure slightly off, rerender whole image
since: 2026-12-22 studio
confirmed: 2026-12-29 claude
---
`render.py develop` changes exposure and colour in seconds; `film/patch.py` redoes a corner.
