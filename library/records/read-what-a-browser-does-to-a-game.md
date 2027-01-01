---
by: frank
kind: reading
date: 2027-01-01 13:20
about: Odd things a browser does to games, sound, video and pictures in a page
asks: video won't seek, tainted canvas, svg image missing font, swipe does nothing, sound meter reads old value, button under overlay
---
Each cost somebody an hour or a day in the old repo.

- **A `<video>` can't jump** when the server doesn't answer requests for part of a file (206, `Accept-Ranges`). Python's own `http.server` doesn't.
- **An SVG drawn as an image loads nothing from outside:** no fonts of the page, no pictures. Turn lettering into outlines, put pictures in as data. With HTML inside (`foreignObject`) it also locks the canvas when it came from a `blob:` address, not from a `data:` one.
- **Sound changes arrive a moment later.** The audio runs beside the page, and a meter holds the last 21 ms: wait before you read silence.
- **`pointer-events: none` is inherited.** A window laid over the game has to say `auto` for itself, or the click goes through it.
- **A finger that lifts while still moving is a throw,** and the next tap only stops it. In a test: hold still, then lift. To test a throw: no pause before lifting.
- **A key pressed and let go within one frame** is already up when the game looks. Keep it down until the next frame.
- **CSS runs by the clock, the game by its own time.** After fast-forwarding a game, a sliding card is still on its way.
- **Nothing that loads can arrive inside a loop.** A hundred steps at one go never see the picture come in.
- **A colour in a model's corners is linear,** one in a style sheet isn't: fed straight in, everything looks washed out.
- A missing picture of a model doesn't fail: it comes up plain. Count the refused requests.
