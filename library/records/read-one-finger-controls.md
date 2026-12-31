---
by: frank
kind: reading
date: 2026-12-31 09:50
about: Touch controls that worked on the user's phone: one finger does what three buttons did
asks: mobile controls, buttons too small, tap and hold, thumb, on screen buttons, page zooms, inventory on a phone, tapped twice
---
From what the user ran into, playing on an iPhone, and what mended it.

- **Right side, one finger:** drag looks, a tap uses, holding still for 280 ms digs, hits or eats, by what is in the hand. It replaced USE, MINE and BAG; "USE next to MINE" had only confused.
- **One function says what a tap will do and names it.** The line under the crosshair comes from the same function, so it can't promise something else.
- A button missed by a few pixels lands on the area behind it, and that does something too. Big targets, and nothing dangerous behind them.
- **The page zooms on a double tap** whatever the viewport says, and can't be pinched back. Cancel `touchstart` and `touchend` themselves, on the play area only.
- **A list won't scroll** if `touch-action: none` sits on anything above it: it adds up down the tree. A bag is a full sheet in `dvh`, tabs and the cross pinned, only the list moving.
- After a touch the browser makes up a mouse click: something that reads both gets every tap twice. `preventDefault()` on `touchend`.
- Screen updates by the clock, never by counting simulation steps: several steps can go by in one picture.
- What a test can't show: zoom happens only on a real iPhone, and touch scrolling only in a browser with a window (`xvfb-run`).
