---
claim: Light and directions go in grey planes, not r, g, b
known: source how WebP stores colour
asks: webp, compression, blotchy light, texture format
cue: Colours in my light maps look banded and the dark areas go blocky
cue: baked light stored as WebP looks smeared
since: 2026-12-22 studio
---
WebP blurs colour and keeps brightness. Light is stored as its cube root, so the dark end keeps its steps.
