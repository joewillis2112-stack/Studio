---
claim: Chromium needs `GL_ENV` to draw a whole 3D picture
known: measured here
asks: webgl blank, half the canvas, headless browser
since: 2026-12-22 studio
---
Without it part of the picture stays blank. `tools/browser.mjs` sets it.
