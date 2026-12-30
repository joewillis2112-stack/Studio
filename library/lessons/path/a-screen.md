---
claim: The way to a screen
known: eye screens-1
known: held watch-2
calls: /menus?|hud|ui.?s?|interfaces?|title screens?|(?:start|pause|settings|loading|lock|home) screens?|(?!(?:the|my|your|this|that|a|full|phone|whole|black|green|blue|touch|on|off)\b)\w+ screens?(?= (?:for|from|with|of|where)\b)|high.?score tables?|\w+ apps?(?= (?:for|where|that|with)\b)|buttons?|posters?|logos?|app screens?|web ?pages?|dashboards?/
asks: menu, hud, ui, interface, design, title screen, buttons, label, poster, page layout, steps
cue: Designing a game menu screen, what should I decide before laying it out
cue: designing a new UI screen
proof: way
since: 2026-12-26 studio
---
Skip what the request doesn't need.

1. **The four questions.** in `ui/README.md`: whose hand made it, what object it is, what each number looks like, what it says when nothing is happening. A generic answer makes a generic screen (type-is-not-personality, what-comes-first-came-to-everybody, somebody-made-this, one-idea-through-everything)
2. **A typeface for that hand.** `ui/type.py` (fonts, what-must-be-read-is-plain, personality-in-words-not-lettering)
3. **Draw it.** `ui/ink.js` if a hand drew it, something else if not. What can be pressed looks it, at one glance. An ornament does something: an eye that opens as you aim. A line seen five times needs four others (every-person-has-a-face)
4. **In play.** (a-tenth-of-the-screen, show-what-is-being-asked)
5. **On a phone.** `studio.mjs screen` shows four sizes, with the longest name and the largest number in it. Typefaces change size when they arrive (44-pixels, text-fits, tap-highlight)
6. **Before showing it.** (cover-the-title, say-what-you-expect-first)
