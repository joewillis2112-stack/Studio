---
claim: Run two or four renders at once, and two browser tests at once
known: measured two 3D browser tests in 34 s against 66 s one after the other, four stills in 19 s against 30, two in 11 to 12 s against 13 to 16
asks: parallel, cpu, two browsers, slow, several renders, faster
cue: Can I run two browser tests or two renders at the same time here
cue: running multiple browser tests in parallel
proof: run library/proofs/two-at-once.py /times as long/
since: 2026-12-29 frank
---
Until 2026-12-29 this library said the opposite, that they starve each other and fail. Every instance asked agreed, and nobody had timed it. Both browser tests passed. What does fail: two that download the same thing or write to the same place.
