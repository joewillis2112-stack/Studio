---
claim: Never resize the canvas while the game runs
known: eye watch-3
known: test world/check.mjs
asks: flicker, black frame, blinking, screen goes black
catches: js /\b(?:frame|tick|pace|loop)\s*(?:=|\()[^\n]{0,500}?(?:\bcanvas\.(?:width|height)\s*=(?!=)|\b(?:gl|renderer)\.setSize\()/
cue: Screen flashes black every time the window changes size during play
cue: screen flashes black during gameplay
since: 2026-12-22 studio
---
It wipes the frame just drawn: a black flash each time.
