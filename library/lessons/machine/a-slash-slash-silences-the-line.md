---
claim: A `//` in the middle of a long line silences the rest of it
known: measured here
asks: code after comment ignored, nothing happens, no error
catches: js /(?m)^(?=.{140,}$)(?!\s*(?:\/\/|\*))(?:(?!https?:|[\x27"`]).)*[;,})] \/\/ [^\n]*[;=(][^\n]*[;)}]\s*$/
cue: My JavaScript line got cut off and the rest of it stopped running
cue: code after a comment silently not running
since: 2026-12-22 studio
---
It has happened three times. Use `/* */`.
