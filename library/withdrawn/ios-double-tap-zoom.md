---
claim: iOS zooms on two quick taps whatever the page says
known: noticed watch by studio
asks: zooms in, double tap, safari
cue: On iPhone the game zooms in whenever I tap twice quickly
cue: iPhone zooms in when tapping quickly
since: 2026-12-22 studio
withdrawn: 2026-12-29 frank
---
Why it was withdrawn: Three Claudes without the library, asked what they would do in that situation, each said it unasked (2026-12-29). It said more than is true, too: `touch-action: manipulation` does stop it (WebKit's own description); `none` is reported not to, on elements placed absolutely.

Cancel `touchstart` and `touchend` (`passive: false`) on the play area.
