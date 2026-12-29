---
claim: Keep commands quiet
known: noticed bench, watch by studio
asks: output too long, logs, tokens
cue: The build tool floods my terminal with output every time I run it
cue: Blender output floods the context
since: 2026-12-22 studio
---
`studio.mjs` prints a line or two. Filter Blender's output, never tail it.
