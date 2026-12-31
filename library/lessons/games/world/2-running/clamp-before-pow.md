---
claim: Clamp before `pow`
known: test world/check.mjs
asks: nan, black screen, shader, glow, bloom
catches: js /\bpow\(\s*(?:dot|[a-z]\w*(?:\.\w+)?\s*[-*])/ without /pow\(\s*max/
cue: A glow covers the whole screen on some chips and the numbers look broken
cue: whole screen glows or goes black on phone
since: 2026-12-22 studio
---
A hair under zero is a broken number on some chips, and glow spreads one over the whole screen.
