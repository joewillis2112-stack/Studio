---
claim: iOS zooms on two quick taps whatever the page says
known: noticed watch by studio
asks: zooms in, double tap, safari
cue: On iPhone the game zooms in whenever I tap twice quickly
cue: iPhone zooms in when tapping quickly
since: 2026-12-22 studio
---
Cancel `touchstart` and `touchend` (`passive: false`) on the play area.
