---
claim: The way to a screen
known: eye screens-1
known: held watch-2
calls: /menus?|hud|ui.?s?|interfaces?|title screens?|(?:start|pause|settings|loading) screens?|buttons?|posters?|logos?|app screens?|web ?pages?|dashboards?/
asks: menu, hud, ui, interface, design, title screen, buttons, label, poster, page layout, steps
cue: Designing a game menu screen, what should I decide before laying it out
cue: designing a new UI screen
since: 2026-12-26 studio
confirmed: 2026-12-29 studio
---
Skip what the request doesn't need.

1. **The four questions.** in `ui/README.md`: whose hand made it, what object it is, what each number looks like, what it says when nothing is happening. A generic answer makes a generic screen (type-is-not-personality, what-comes-first-came-to-everybody, somebody-made-this, one-idea-through-everything)
2. **A typeface for that hand.** `ui/type.py` (fonts, what-must-be-read-is-plain, personality-in-words-not-lettering)
3. **Draw it.** `ui/ink.js` if a hand drew it, something else if not (clarity-before-personality, decoration-that-answers, every-person-has-a-face, each-line-is-worth-reading-once)
4. **In play.**  (a-tenth-of-the-screen, show-what-is-being-asked)
5. **On a phone.** `studio.mjs screen` with the longest name and the largest number in it (44-pixels, check-these-sizes, text-fits, fonts-change-size-late, tap-highlight)
6. **Before showing it.**  (cover-the-title, say-what-you-expect-first, show-it-plainly)
