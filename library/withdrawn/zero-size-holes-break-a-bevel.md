---
claim: Zero-size holes break a bevel
known: noticed watch by studio
asks: nan, black mesh, broken geometry
cue: My whole texture atlas came out empty after one bad shape
cue: baked texture atlas comes out completely empty
since: 2026-12-22 studio
withdrawn: 2026-12-29 frank
---
Why it was withdrawn: Three Claudes without the library, asked what they would do in that situation, each said it unasked (2026-12-29).

One broken number then empties the whole atlas. `pack.py` drops such holes; fix the shape.
