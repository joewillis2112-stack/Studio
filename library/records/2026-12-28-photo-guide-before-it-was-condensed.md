---
kind: raw
date: 2026-12-28
by: studio
about: The photo guide as it stood on 2026-12-28, before it was cut from 5,230 tokens to 2,236
---
# Real

How to make a picture people take for a photograph. The user's order (2026-12-24): research, build galleries, observe, edit, catalogue, over many passes. This page is the catalogue; read it before any picture meant to look real. **Every pass ends with a picture hidden among real ones for the user to find.**

```
python real/gather.py SUBJECT "words" ...            good photographs (25,000, with camera settings)      --phone: taken on phones
python real/gather.py SUBJECT "mug,table" --snap     ordinary snapshots (149,500), the better guide to "real"; LABELS prints what can be asked for
python real/gather.py ALL                            fetch every subject again on a new machine (subjects.json); then look at .cache/real/SUBJECT.jpg
python real/measure.py picture.jpg --of table,room   where a picture sits among them; ! marks what few real pictures do.  --of lineup: among ordinary snapshots, the right crowd for anything meant to be one
python film/patch.py film/films/x.py 950,555,1290,800     one corner of a finished picture again, in under a minute
python film/render.py develop raw.exr out.jpg ev=.4 iso=800 warm=.2     the camera step alone, in seconds, without rendering again
python film/views.py HDRI_ID                         what the camera would see behind the table, for six ways of turning a room
python film/turn.py MODEL_ID                         a scanned thing from eight sides
python real/lineup.py look | make | answer           the blind test
```
(`python` here means `node studio.mjs py`: `node studio.mjs py real/gather.py mug "mug"`.) A photographic still is a film with `film.photo(samples=170, ev=, iso=, warm=, black=, colour=)`; copy `film/films/breakfast.py`. 1500x1000 takes about five minutes; a look at `--size 60 --samples 24` takes 45 s.

## The rule: light and colour as they really fall (user, 2026-12-28)

"Color and light should be cast realistically when prompted to generate something realistically looking." Always, without being asked for.

- **Say what each light is,** never what colour it looks or how bright it seems: `film.lamp(at, color='bulb')`, `film.window(at, facing, color='dusk')`, `film.sun(38, -62, color='sun')`, `film.sky(..., lux=120)`. Each comes at its true colour and true strength (`LIGHTS` in `film/studio.py`); `dim=.1` is a dimmer. Typed by hand they were wrong both ways: our last "warm bulbs" were 4,500 and 4,700 K where a real one is 2,700, and the first evening kitchen had a bulb ten times as strong as any you can buy.
- **A light's strength never depends on the picture; its share does.** "If there is a red rgb bulb at very low brightness in an image generated to look naturally lit by the sun that color should still resonate, impacted by the surroundings and light, at a realistic amount but the 'lighting' wont be caused by this bulb. In a pitch black room this same bulb would be the main source of light and show even more color." `film/test_light.py` is that sentence: the cup beside the bulb comes out 1.01 times as red as green in the sun, 1.15 in a room by day, 21 in the dark.
- **So let the camera set the exposure.** `camera='phone'` meters by itself, takes a higher ISO when there's less light, and leaves dark places darker. `ev=` is only the photographer's correction. Never fix a dark picture by turning up a lamp.
- **Let the camera be wrong about colour.** It guesses the light's colour and takes out nine tenths, along the line real lights lie on, so a bulb-lit room stays yellow, what the window reaches goes blue, and a red bulb can't be corrected at all. Leave `warm` alone.
- **Things colour each other** by themselves. `lamp(..., globe=.045)` is a bulb you can see, and what shines in it and beside it takes its colour.
- **Check:** `measure.py --of lineup` has `cast`, `tint` and `mixed`. Half of real snapshots have a cast over 5.7 and a quarter over 12; half of good photographs are under 3.2. A yellow room should be near 12. Far to the green is a fault, not a style.
- An empty Blender world glows a faint grey, 16 lux of it, so no room was ever dark. `film.photo()` now turns it off.

## The user's four (round two, 2026-12-24): check these before anything else

1. **"Tape measurer makes it obvious ... everything else about it looks not quite like one."** I had shown its back: no button, no steel hook. Things everybody owns are judged hardest. `python film/turn.py ID` shows a scanned thing from eight sides; pick the one a child would draw.
2. **"1 wood curl is defying physics ... others also are merging into each other."** 19 of 22 would have fallen over. Nothing small is ever set down by hand: `film.drop(things, onto)` lets it fall, `film.physical(things, onto)` must print `0 wrong`.
3. **"If that wasnt taken on an at least $10,000 camera with studio lighting (which that scene never would be) then the quality and lighting are obvious giveaways."** I first took this to mean "use a bad camera". It doesn't: "the goal is not at all to turn it into something crappy". The light must be one that could be there, near enough to be brighter on one side, and strong enough to throw shadows: `film.window()` at arm's length, the photographed room (`sky`) turned down to about .4. `film.flash()` and `camera='phone' | 'compact' | 'old'` are there for when the picture is meant to be a snapshot.
4. **"Absolutely 0 grain to it ... every other image contains some."** It had been added at full size and lost in shrinking. Always give `width=`, the size it will be seen at. The grain measurement had called it fine because it counted the wood's texture; it now looks only at the calmest patches.

## Round three's two (2026-12-26): what gave *Three* away

"It looks amazing, and its very close to the balance of reality and quality." Two things tipped it:

1. **"What really gave it away were the numbers and the upside down words on the front of the lens."** They were true to life: the scan copies a real lens, and a real one among our snapshots has its maker's name upside down and an eight-figure number too, but in thin white letters half lost in the ring, where ours were thick and gold. It doesn't matter. People hunting for a fake read the lettering first, and ours was the brightest thing on the darkest object, facing the camera. So: turn lettering away, let it fall out of focus or into shadow, or use words that are the right way up and make sense. Never the clearest thing in the picture. What the user noticed first was one letter that "seemed like not a letter, or possibly Cyrillic": the X of a word on the rim, squeezed by the angle until it was a Л. Big enough to read, or too soft to try; nothing in between.
2. **"It looks way too good, it looks like it was perfectly set up and is in a studio setting."** This was said beside pictures that were themselves close to adverts. Looking at 60 real pictures of cameras next to ours:
   - *It was styled.* The best three-quarter view, a strap laid in a perfect curve, one tasteful notebook in the corner, an empty table. Real ones have a cable, somebody's glasses, half a box, a second lens, a sofa.
   - *It was one colour.* Every hue in it points the same way (1.00 of 1; the middle real one .80), and nothing in it is white: its brightest tone is 215 of 255, below nine in ten real ones. That is what a graded advert looks like.

   So, before placing anything: **who took this, why, and what was already there?** Then leave in one thing that clashes, something white, and something cut off by the frame. Keep the quality; lose the arrangement.

**The answer:** `film/films/found.py` (2026-12-27) is the same camera as somebody came across it: out of a box of old things, among the postcards and the game pad's cord that came out with it, by a cold cup. What changed it from a layout into a snapshot, in the order it mattered:

- **Overlap, and cut things off.** The first try had the right clutter with clear table round every piece of it, and still looked laid out. Real ones have things on top of each other and four or five things leaving the frame.
- **Go closer.** The camera went from 19% of the picture's width to 27%, and with its strap it now crosses most of the frame.
- **Turn the lens away.** No ring lettering at all, and the engraving on top is the right way up only from behind, which is where a person holding it would be.
- **Disturb the scan's own arrangement.** A scanned strap is one perfect curve. A card fell across it.
- **Print the right way up.** A postcard's back landed with its heading upside down; `about()` turns the print and leaves the card where it fell.
- **Softness: judge it against snapshots.** Professional photographs said this one was too soft, so it was sharpened. Against 60 ordinary snapshots it had been normal, and the sharpened one has harder edges than 97 in 100. See round four.

**The user on *Found* (2026-12-27):** "I have to cherry pick to find an issue." The one they found, zoomed far in on the engraving at the camera's top left: "the holes of letters containing openings such as R,p,o,etc. are losing quality and becoming not just your normal graininess from extreme zooming but a genuine strange appearance."

- **Cause: the picture is too small, not the lettering.** The letters are clean in the model's own texture. At 1536 wide they're about six pixels tall, so an R's hole has less than a pixel. A phone's photo is 4000 wide, and people zoom.
- **Fix: finish at 4000 wide.** The same corner at 3993 wide has every hole open. More pixels need fewer samples: 20 there took 3.4 s, 48 at 1536 took 4.8 s. A whole picture that size took 11 minutes at 18 samples.
- **Sharpen less.** `sharpen=1.05` draws a black outline round white letters; .6 doesn't show it. `soft` and `halo` grow with the picture's width: at 4000, divide both by 2.6. Then measure again, because the grain and detail numbers were taken on pictures 1280 wide.

## Round four (2026-12-28): the first one they couldn't settle

A cake on a kitchen counter among five real cakes (`film/films/four.py`). "It is 5 or 6, took about a minute. I can not choose beyond the two but if i had too i would say 5." Ours was 5; 6 is a real photograph. What they saw:

1. **"The most focused parts looked like a $3000 camera but at the same time it was surrounded by a background that looked like much more like an iPhone image it had a weird mix."** The best note so far, and exactly what had been done: a phone's grain and sharpening over a big lens's blur (35 mm, f/5.6). A phone's lens is about 26 mm and f/10 in the same terms: it sees wider, stands closer and blurs far less. **One picture, one camera.** After `photo(camera='phone')`, leave `lens` and `fstop` out of `film.camera()` and it uses the phone's own; ask for more blur than it has and it says so.
2. **"The bit of frosting on the spoon looks just strange, kinda looks like its floating slightly off."** It was: cut off by the edge of its own grid while still thick there. I had seen a dark gap in a close-up, changed a number and not looked again. `smear()` now counts the points of its edge that hang in the air. A soft thing thins out into what it lies on.
3. **"Glossy bananas."** The scan's one even shine. Skin is waxy: rougher by .17, less reflective, then `weather`.
4. **"Virtually no loss of detail upon zooming in."** Said of both, and the reason a real photograph was suspected. Render at 4000 so small things don't close up, then let the camera's own softness work on it (the `phone` settings as they are) and check with `--of lineup`: near the middle is right, crisper is a warning.

**Compare with the right crowd.** Unsplash's photographs are good ones. Beside the 60 snapshots `lineup.py look` fetches, every one of our four pictures had too little false colour in its grain (lower than 83 to 97 in 100), and three had edges sharper than nine in ten. No comparison with good photographs could show that; they are clean too. `develop(speckle=)` adds it, and `measure.py --of lineup` compares with the snapshots.

**The four they never suspected** were lit by flash or yellow bulbs, or had a purple or green cast nobody corrected. The two they did suspect had the least cast of the six (5.8 and 1.9, against 6.3 to 15.7). See the rule at the top.

## The big three (user, after seeing it redone): lighting, shadows, surfaces

"A lot of stuff had a plasticy look." Put crops of ours beside crops of real things and it's plain why: a real surface is never one even gradient. It is chips, scuffs, dust in the corners and specks that catch the light.

- **Surfaces:** `film.weather(things, dust=, specks=, scuffs=, chips=, under=, metal=)` goes over whatever a scanned thing already has. Use it on everything; scans arrive clean. Old painted metal: chips .75, metal 1. Plastic that has been in a pocket: scuffs .8, chips .35.
- **Relief:** `film.slab(id, size, deep=.0055)` cuts the cracks in for real, so they hold shadow. A bump map only paints them.
- **Light and shadow:** one window, close (about 1.4 m) and not too big (.5 x .75 m). Shadows are then sharp at a thing's foot and soft at their end, and one side of the table is brighter than the other. A photographed room by itself lights everything from far away, and nothing sits.
- **One story.** "The light is coming from the right and the tool and bucket are lit as if its from the left. They actually have the shadows but are still lit up." A photographed room has lamps of its own; ours had one on the left, 30% of all its light, and it lit the side the window left dark. With any main light, the room only fills: `film.sky(..., cap=4)`, its background kept bright with `seen=`. `film.agree(at)` adds up the light on each side and says so when two lights disagree; the far side should get 5 to 15%.
- **Judge light in clay.** `render.py ... --clay --size 50 --samples 16` draws everything plain grey in under 20 s. Paint and rust hide a wrong light; grey doesn't.
- **Soft things obey too:** a scanned strap or cord is frozen in mid-air. Cut it off and lay your own: cloth through `film.settle(..., hold=[...])`, a strap as a loop resting on its edge (`webbing()` in `films/bench.py`), tried in thirty positions against `film.physical()` until one was clear.

## What makes it real, most important first

| What the eye believes | How it goes wrong | How to do it here |
|---|---|---|
| **Light from a real room.** Every reflection and shadow comes from a place with windows, mess and corners | Lamps placed by hand, a painted sky, black nothing behind | An indoor HDRI (`film.sky('kiara_interior', '8k', turn=)`) lights the scene and stands out of focus behind it. `python film/views.py ID` draws what the camera will see for six `turn`s: choose by side light and a readable background |
| **A camera took it.** Soft lens, grain, a little glare, darks that never reach black | Razor-clean, or a film look laid over the top | `develop.py`, in a camera's own order: lens, sensor, tone. Render to EXR and leave Blender's tone curve out |
| **Things sit on things.** Weight, contact, a dark line underneath | Sunk 20 mm into the board; hovering | `film.under(x, y)` gives the height to set a thing on. Call `film.set_down()` after the big things: scattering two thousand small ones then takes under a second instead of a minute. Anything that could roll or tip goes through `film.drop()`. A pile of flat things falls one at a time, each onto the last (`found.py`): all at once, the weight on top pushes the first ones through whatever is thin. Never give `drop` a finely modelled thing to land on (with the mug, two minutes weren't enough); leave it out and check it with `physical` |
| **Scanned objects, in the middle of use** | One perfect object, centred | Poly Haven at 4k. Cut some off with the frame, turn each its own way |
| **Someone was here.** Crumbs in every size (few big, very many tiny) where the eating was, a cup's ring, wipe marks in the shine, scratches | An even sprinkle; clean surfaces | `crumbs()` and `used()` in `breakfast.py`: wear goes in the shine more than in the colour |
| **Thin things let light through.** Shavings, leaves, paper, ears glow where the light is behind them | Solid all the way: a wood shaving that looks like pasta | Mix half `Translucent` into the surface, real thickness under .1 mm, and the grain strong enough to see (`pine()` in `films/bench.py`) |
| **Nothing is flat, round or straight.** A mug out of true by half a millimetre, glaze that ripples | Lathe-perfect, one roughness all over | Noise in the shape, the bump and the roughness, each at its own size |
| **Cloth is bent, never squeezed** | Tight buckles all over, like crêpe | Start from a sheet that is only curved, let `film.settle()` drop it, bending stiffness about 4 |
| **Sharpness varies.** One place crisp, the rest falling away | Even detail everywhere, or none (the mule's eye) | f/2 to f/2.8 indoors; keep the busiest detail at the focus |
| **Held by a hand** | Dead level, dead centre | `roll=1` or so, subject off centre, camera at a sitting person's height |

## What the numbers say (163 real pictures of tables, rooms and glass)

Darkest tone about 16 of 255, not 0. Half of all pictures blow nothing out to white; nine in ten under 2.5%. Middling colour (saturation .2), loud in one small place. Grain about 1 level at 1280 wide. Sharpest edges 2 to 4 pixels wide. *Regret*'s eye close-up was more saturated and more even than every one of 227 pictures; its wide shots were short of fine detail. Inside the range proves nothing by itself; outside it is a reason to look.

## Noticed in the pictures

- Snapshots: one colour of light spills over everything (yellow bulbs, blue window), and nobody corrected it. Windows are pure white. Half the frame is something that wasn't the subject.
- Used cups have a brown drip under the lip and a tide line inside. Old wood has chips and filled cracks that catch light. Pastry shines only where the glaze pooled.
- White china isn't white: six pieces sampled ran from about 90 to 200 of 255, tinted by the room, with only the highlight near 255. Its highlight has the window's shape. (My first mug came out at 243 and looked rendered; `room=` in `develop.py` fixed it.)
- Glass is drawn by its dark edges, not its shine. Water climbs where it meets the glass.
- One "real" kitchen among Google's snapshots carries a rendering program's watermark. People already take good renders for photographs.

## Passes

1. **Still life indoors** (2026-12-24): gallery of 15 subjects, measuring, the camera step, `film/films/breakfast.jpg`. Known weak: the cloth has no weave you can see and one odd knot, the knife is too simple, the table's grain is soft close up.
2. **A workbench** (same day): `film/films/bench.py`, four looks against the first one's ten, because the rules were written down and the room was chosen by drawing six views of it. Every measurement in range.
3. **The workbench three more times** (2026-12-24): falling, ordinary cameras, then a near window, cracks and wear, then one light that everything obeys. "Looking plasticky no i honestly cant say anything does."
4. **Three** (same day): `film/films/three.py`, a new subject framed like its five neighbours.
5. **Found** (2026-12-27): `film/films/found.py`, round three's camera without the arrangement.
6. **Four** (2026-12-28): `film/films/four.py`, a cake somebody just iced, made in silence; then again as one camera would have taken it.
7. Next: surfaces close up (cloth, skin, wet things, glass with water), each against crops of its own photographs. The mule's eye again, as the test.
8. Outdoors in daylight. 9. The same quality moving: hand-held camera, motion blur, grain that changes every frame. 10. A person.

**Results** (the user's eye against ours):

| Round | Picture | What happened |
|---|---|---|
| 1 | `breakfast.jpg` | Spoiled: I described it while making it |
| 2 | `bench.jpg`, first version | Found at once, for the four reasons above. Also, ours was the only arranged scene with a room behind it; the other five were close shots of one thing, so its style gave it away too |
| 3 | `three.jpg`, 2026-12-26 | Found, but "this is the first time I've actually had to zoom in and take time to find the ai photo". Same framing as the others. It was the lettering on the lens, and that it looked "perfectly set up" |
| 4 | `four.jpg` as it was shown (in git at c61245d), 2026-12-28 | **Not settled.** "5 or 6 ... I can not choose beyond the two", leaning to ours, after about a minute. The other was a real photograph. A mix of two cameras, frosting that floated, glossy bananas |

**Running the test:** `python real/lineup.py` (its first lines say how): six pictures, one ours, the same subject, framing, size and JPEG, in an order nobody has seen. Name the makers of the other five in the message. Say nothing about the picture while making it, not in messages and not in the names of steps. Then ask what gave it away.
