---
claim: Glass that looks like polished metal is inside out
known: measured one glass drawn both ways: facing in it rendered like metal, facing out like glass
uses: film.lathe@d4d3cc
asks: my glass looks like chrome, glass renders like a mirror
since: 2026-12-29 sinkhand
---
Its surface faces inwards. `film.lathe` turns it outwards by itself, whichever way it was drawn; for a mesh of your own, `bmesh.ops.recalc_face_normals`.
