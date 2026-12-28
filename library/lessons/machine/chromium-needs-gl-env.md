---
claim: Chromium needs `GL_ENV` to draw all of a 3D picture
known: measured here
asks: webgl blank, half the canvas, headless browser
since: 2026-12-22 studio
---
It is in `tools/browser.mjs`. Without it part of the picture stays blank.
