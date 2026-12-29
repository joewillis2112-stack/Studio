---
claim: `touch-action: none` goes on the play area only
known: source how browsers combine it
asks: cannot scroll, list stuck, touch, ios
catches: css /(?:^|[\s,}])(?:html|body)\b[^{}]*\{[^}]*touch-action\s*:\s*none/
cue: On iPhone my lists stopped scrolling after I styled the whole page
cue: lists will not scroll on iPhone
since: 2026-12-22 studio
---
On `body`, iOS stops every list inside from scrolling.
