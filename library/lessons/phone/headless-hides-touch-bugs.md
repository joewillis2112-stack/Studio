---
claim: A headless browser never touch-scrolls or double-tap-zooms
known: measured headless against headed
asks: test touch, playwright, scrolling test
since: 2026-12-22 studio
---
so it hides both bugs. `xvfb-run` with a headed one shows scrolling.
