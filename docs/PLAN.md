# Plan

## Where this is going

Claude's own studio: say what you want to exist, and a Claude makes it, beautifully, with free tools, from a phone if need be. In the user's words:

> "Claude doesn't have in built photo or video generation, it has game generation but it is lacking ... I want that here, have it be realistic video generation, triple A graphic games with amazing features and fidelity, even 2 bit game creation." (2026-12-22)

> "I want you to be able to use these and maybe even more tools and MCPs to progressively improve token usage, rendering quality, and rendering speeds." (2026-12-22)

> "When it comes to actual realistic generation you are going to need many more research/build passes. You have to be able to understand what makes something realistic, you have to build galleries of references ... organizing and cataloging this trove of information into an efficient and effective library for you." (2026-12-24)

> "I am trying to cut the need for an ai video model out, why cant claude be an ai video model?" (2026-12-24)

## The six pieces

The studio is "done" when all six exist, finished and seen by the user.

| # | Piece | State |
|---|---|---|
| 1 | A 2-bit game, playable start to finish on a phone | **Made.** *The Long Dusk* (`pixel/games/long_dusk`). Its shopkeepers speak. "A much better example" of personality |
| 2 | A realistic film shot with sound | **Made.** The wagon camp, 5 s (`film/films/long_dusk.mp4`) |
| 3 | A film with something alive in it | **Made.** *Regret*, a mule comes back to the fire, 12.5 s (`film/films/regret.mp4`). "A good start"; the close-up "definitely was lacking" |
| 4 | A small 3D game with high-end looks | **Made.** *The Long Dusk: First Watch* (`world/games/long_dusk`). 60 frames a second on the user's iPhone. "Incredibly well made for the time being" |
| 5 | A designed piece | **Made.** Both games' screens (`ui/README.md`) |
| 6 | Another Claude, given one sentence and this repo, makes a film and a game that pass, with no help | **Begun.** A photograph (`film/films/sink.jpg`): one sentence, 31 minutes, alone. To come: a whole film, a whole game |

## Now: take in what we know

The library has a shelf for each craft (`node studio.mjs map`), lights up by itself, and is locked, gated and backed up. That will do for the machinery. "We need to get started on information processing and protecting into the repo before we can worry about perfecting the system" (the user, 2026-12-31). Next, in this order:

1. **Take in what is known already, and process it:** read a source once, and leave a tool, a lesson or a few lines of record, so nobody reads it again. The old repo's notes are in (`know read-old-repo`). Now the thin shelves: `sound` has an ear (`studio.mjs hear`) and a set of sounds for films and games (`studio.mjs sounds`), each one judged by it; five are not there yet. `animation` wants the same: something that sees whether a movement is right, and movements by name. Cost has to fall while it grows: every backup says what a session's start and an answer cost.
   *Bellwether* (`games/bellwether/`) went down well (`know bellwether-2`). Its animals have new voices (`know bellwether-3`). Then its trailer, which needs film, animation and sound at once.
2. **A fresh instance, from one sentence to a finished piece:** does it use `studio.mjs new`, does it leave what it learned? (Taking over from HANDOFF.md: done twice on a copy, 2026-12-30.)
3. **A running game that looks itself over,** as films, screens and places do: a creature nobody can hit goes by unsaid.
4. **What new instances make, seen by the user.** A score counts what is known and shows in a file. Whether the pictures are better is theirs to say.

## Resting: pictures people take for photographs

Where it stands and what is open: `node studio.mjs know pause-images`. Only these rest. Films, games, trailers, anything that moves: render what they need.

"We are good on image generation for now" (the user, 2026-12-29). What comes after, when they want it again:

Four blind rounds so far (`node studio.mjs know blind rounds`). Round two was found at once for four plain reasons. **Round three was found too, but it was "the first time I've actually had to zoom in and take time to find the ai photo."** That's the measure: how long it takes them, and what gave it away.

1. **Range:** "the ability to make anything with only a prompt" (range-1, range-2). `python3 tools/draw.py 4` draws prompts nobody chose; make the first ones that come out, as they are. Done: `film/films/cakes.py` (one cake, five ways) and `film/films/drawn.py`, `drawn2.py` (eight strangers). Not yet drawn or tried: full daylight, fog, snow, anything alive, under water, a slide or a tape camera.
   **Round five**, the blind test, comes out of that: whatever the sentence, ours among five real ones of the same kind and quality. In silence.
2. **Surfaces close up:** cloth with a weave, skin, wet things, glass with water. Each against crops of its own photographs. The mule's eye is the test; it was the weakest thing in *Regret*.
3. **Outdoors in daylight.** Sun, distance, leaves with light through them. Nothing here has been tried in full day.
4. **The same quality moving.** A hand-held shot, a few seconds, grain that changes every frame. A frame costs 5 to 9 minutes at round three's quality, so 100 frames is a night: find what can be cut first (samples, wear, reusing still parts of the frame).
5. **A face that can speak.** The hardest thing there is to do this way. `voice.mouth()` is ready for it. Start with someone at a distance, or turned away, or in a film where a stylised face is right, and be honest about how it looks.

## Piece 6: is it really Claude's studio?

A new session gets one sentence, such as "make me ten seconds of a lighthouse in a storm", and no help from the user or an earlier session. Whatever it stumbles on is a fault in the studio: fix it here.

## Ideas, not promises

- A film and a game that share one place and tell two sides of it.
- A sheet of small pictures to choose from before any big render, so the user picks a direction in one look.
- The 2-bit game has only three people in it. The ferry, the camps and the forage could each have someone.
- First Watch: its creatures are only eyes and a dark shape, and no hand holds the staff.
- An outside tool earns its place by being free and by saving more tokens than it costs. Searched in December 2026: nothing beat Blender and the kits here.

## Rules that keep this from going in circles

- Every session ends with something to watch, play or look at.
- A tool gets built when a piece needs it, never because another product has it.
- If two sessions in a row finish nothing, stop and tell the user.
- Each finished piece leaves its cost, speed and weak points (`node studio.mjs learn piece`). Compare them when the same job is done again; something new may cost more.

## Limits, said plainly

No graphics card here, so film is seconds or minutes a frame. A photoreal human face is out of reach today. "Triple A" means the look of one small place, not the size of a big studio's game. A real photograph of a real, particular place or person can't be made, only one that could have been.
