---
claim: A headless browser never touch-scrolls or double-tap-zooms
known: measured headless against headed
asks: test touch, playwright, scrolling test
cue: Scrolling worked in my automated test but breaks on real touch
cue: testing scrolling and zoom in headless browser
since: 2026-12-22 studio
---
So it hides both bugs. `xvfb-run` with a headed one shows scrolling.
