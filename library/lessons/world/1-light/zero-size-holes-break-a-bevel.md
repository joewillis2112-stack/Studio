---
claim: Zero-size holes break a bevel
known: noticed watch by studio
asks: nan, black mesh, broken geometry
cue: My whole texture atlas came out empty after one bad shape
cue: baked texture atlas comes out completely empty
since: 2026-12-22 studio
---
One broken number then empties the whole atlas. `pack.py` drops such holes; fix the shape.
