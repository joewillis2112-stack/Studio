# Verdicts

What the user said about finished work, word for word, what it turned out to be, and what changed. **This is the ground the lessons stand on.** A lesson marked `[eye three-1]` rests on the entry of that name; `node studio.mjs know three-1` shows it and everything that relies on it. Don't read this page through: look things up.

Never reword a quote. New ones go in the day they're said.

## Photographs

### bench-1 · 2026-12-24 · round two, found at once
> "Tape measurer makes it obvious, the words on it were actually good but everything else about it looks not quite like one"

It was shown from its back: no button, no steel hook. `film/turn.py` now shows any scanned thing from eight sides before it's used.

### bench-2 · 2026-12-24 · round two
> "1 wood curl is defying physics, and physics is a genuine issue but others also are merging into eachother"

19 of 22 curls would have fallen over. `film.drop()` lets small things fall, `film.physical()` must print `0 wrong`.

### bench-3 · 2026-12-24 · round two
> "the lighting makes it quite obvious, if that wasnt taken on an at least $10,000 camera with studio lighting(which that scene never would be) then the quality and lighting are obvious giveaways"

Light came from everywhere at once. First answered wrongly, with a cheap camera and a flash (bench-5).

### bench-4 · 2026-12-24 · round two
> "Absolutely 0 grain to it ... you'll notice every other image contains some"

Grain was added at full size and averaged away in shrinking. The measurement had passed it because it counted the wood's texture as grain; it now looks only at the calmest patches.

### bench-5 · 2026-12-24 · the bench redone
> "its not about making it look like a crappy old pocket camera ... the goal is not at all to turn it into something crappy ... the 3 biggest problems are definitely 1. Lighting 2. Shadows and 3. The surfaces of certain items ... In the before a lot of stuff had a plasticy look"

Crops of ours beside crops of real things: ours were single even gradients. Led to `film.weather()`, `film.slab()` and one near window.

### bench-6 · 2026-12-24 · the bench a third time
> "The light is coming from the right and the tool and bucket are lit as if its from the left. They actually have the shadows but are still lit up as if they are in the light"

The photographed room used as fill had a ceiling lamp of its own, on the left, nearly four times stronger there. Led to `sky(cap=)`, `film.agree()` and the clay view. On surfaces, the same day: "But looking plasticky no i honestly cant say anything does".

### three-1 · 2026-12-26 · round three, the lettering
> "What really gave it away were the numbers and the upside down words on the front of the lens, the long string of random numbers on the bottom of the front of the lens was also quite revealing."

> "the main thing for me is one of the letters in the upper wording seemed like not a letter, or possibly Cyrillic"

The words were true to life: a real lens among our snapshots has its maker's name upside down and an eight-figure number. But its letters are thin and half lost in the ring; ours were thick, gold and the brightest thing on the darkest object. The odd letter was an X squeezed by the angle until it was a Л.

### three-2 · 2026-12-26 · round three, too good
> "it looks way too good, it looks like it was perfectly set up and is in a studio setting. And im saying that next to what appear to be genuine advertisement images. It looks amazing, and its very close to the balance of reality and quality."

Before the answer: "this is the first time I've actually had to zoom in and take time to find the ai photo". Beside 60 real pictures of cameras: ours had the best angle, a strap in a perfect curve, one tasteful notebook and an empty table, where real ones have a cable, glasses, half a box. All its colour was one hue, and nothing in it was white (its brightest tone 215 of 255, below nine in ten).

### found-1 · 2026-12-27 · Found, zoomed far in
> "the holes of letters containing openings such as R,p,o,etc. are losing quality and becoming not just your normal graininess from extreme zooming but a genuine strange appearance"

> "Your take away should be that i have to cherry pick to find an issue"

The picture was too small. At 1536 wide those letters are six pixels tall, so an R's hole has less than one. At 3993 wide the same corner is clean. The black outline round the letters was `sharpen=1.05`.

### four-1 · 2026-12-28 · round four, two cameras in one
> "It is 5 or 6, took about a minute. I can not choose beyond the two but if i had too i would say 5."

> "5 on the most focused parts looked like a $3000 camera but at the same time it was surrounded by a background that looked like much more like an iPhone image it had a weird mix"

Ours was 5; 6 was a real photograph. A phone's grain and sharpening had been laid over a big lens's blur (35 mm, f/5.6). A phone is about 26 mm and f/10 in the same terms. `photo(camera='phone')` now brings lens, blur and grain together.

### four-2 · 2026-12-28 · round four, the frosting
> "the bit of frosting on the spoon looks just strange, kinda looks like its floating slightly off the spoon"

It was: cut off by the edge of its own grid while still thick there. The gap had been seen in a close-up, a number changed, and the close-up not looked at again.

### four-3 · 2026-12-28 · round four, the bananas
> "glossy bananas"

The scan has one even shine all over. Skin is waxy.

### four-4 · 2026-12-28 · round four, detail, said of ours and the real one
> "virtually no loss of detail upon zooming in ... Someone can just take a super good photo sure, but without serious equipment it is not possible to achieve that level when zoomed upon."

Beside 60 ordinary snapshots, three of our four pictures had harder edges than nine in ten, and all four too little false colour in the grain. Good photographs had hidden both. The four pictures never suspected had flash, yellow bulbs or a colour cast nobody corrected.

### light-1 · 2026-12-28 · a standing rule
> "Color and light should be cast realistically when prompted to generate something realistically looking"

> "If there is a red rgb bulb at very low brightness in an image generated to look naturally lit by the sun that that color should still resonate, impacted by the surroundings and light, at a realistic amount but the "lighting" wont be caused by this bulb. In a pitch black room this same bulb would be the main source of light and show even more color."

Lights typed by hand had been wrong both ways: "warm" bulbs at 4,500 K where a real one is 2,700, and one ten times stronger than any sold. `film/test_light.py` holds the kit to the red bulb: 1.01 times as red as green in the sun, 1.15 by day, 21 in the dark.

### range-1 · 2026-12-28 · on being asked whether the evening kitchen's light looked right
> "The light in the cake picture is good if that home uses yellow dimmed light or its sunlight. That is the point. Realistic. I dont care if its yellow or looks good or bad, that will change depending upon the prompting. I care that you can realistically create "a cake within a home with sunshine and yellow dim lights and medium quality" and also "a cake within a home with near studio lighting and quality" hell i care that you can make "an absolutely grotesque cake with terrible lighting and nintendo ds camera level quality". This is not about preference, this is about range"

I had been tuning every picture towards one look, an ordinary phone snapshot, and asking if they liked it. `film/films/cakes.py` is their three sentences, from one set.

### range-2 · 2026-12-29 · after I ended yet another picture with a question
> "YOU LITERALLY ANSWER YOUR OWN QUESTION EVERY TIME AND EXPLAIN THESE CONCEPTS PERFECTLY. Sometimes i really do wonder why you ever stop to reply ... so now just perfect it, and remember you are not simply perfecting the ability to make something look like it was taken on a multi million dollar camera, although if you're prompted that you need to try and perform it, the ability you are perfecting is the ability to make anything with only a prompt, the ability is range."

So prompts are now drawn by a machine (`tools/draw.py`), and made as they come. The first four are `film/films/drawn.py`.

### cakes-1 · 2026-12-28 · the rotten cake with sugar eyes
> "The eyeballs on the gross cake is exactly what humans mean, what I mean, when we say personality. That photo has personality, i was gonna joke about it at first but seriously, it is goofy, it looks like something a human would make or render as a meme. Just consider what made you even consider doing that and use that consideration in further considering, just you know not purely for puttin eyeballs on gross cakes"

> "the additional details in the prompt probably helped you pull more reference resources, once again only me guessing but i feel i should at least note i or better worded the prompt may be the reason for the extra detail in the purposely bad one."

I had written the eyes down as that picture's weakness ("funnier than they are foul"). What led to them, from the notes made at the time: at 640 pixels the cake was mush and needed big plain shapes; and I pictured who made it, a homemade character cake gone wrong. Nothing was looked up for it. The words "grotesque", "terrible lighting" and "Nintendo DS" already held a person, a place and a joke.

### cakes-2 · 2026-12-28 · could the rotten cake be believed?
> "Well absolutely the eyes on the gross cake will make someone think "oh this is fake" but anything 2ds quality these days people immediately assume is fake. But to be perfectly honest if i asked you to make the lighting more believable, even with the eyes, some people might genuinely believe that is real with the right context"

Tried straight away: `--take upload` is the same cake, eyes and camera under one ordinary ceiling bulb, with a person's shadow and cupboards above. Not yet judged by the user.

## Films

### regret-1 · 2026-12-24 · the mule's eye
> "The close up definitely was lacking but for a game thats supposed to look realistic its a good start."

Sixteen times the samples looked the same. What was missing is what an eye has: lid creases, a wet line, fibres, a reflection of the place.

### real-1 · 2026-12-24 · the direction
> "the photos and videos were kinda realistic but more gamey than genuinely ... You have to be able to understand what makes something realistic, you have to build galleries of references"

Began `real/`.

### life-1 · 2026-12-24 · a standing rule
> "life needs sound as well, and eventually intelligent life will need to speak in them"

## Games and screens

### watch-1 · 2026-12-22 · First Watch
> "Its tough, the lack of crosshair when you need to look at them exactly it is quite difficult. ... its incredibly well made for the time being."

Bots with shaky hands had won 95% of the time. A mark now fills while you stare.

### watch-2 · 2026-12-23 · First Watch, its screens redone
> "on the first watch it may be a little exaggerated ... the font is a fair but exaggerated and while i deeply enjoy seeing a backdrop for the in-game tutorial messages, it takes up about 1/3 of the screen ... its probably unfair to start players in the dead of night"

> "do not take the suggestions to heart, if you had an idea a suggestion is messing up, ignore it"

### watch-3 · 2026-12-23
> "the screen will start flashing black"

My own frame-rate helper resized the canvas during play, which wipes the frame just drawn.

### watch-4 · 2026-12-24
> "there is a bug where the creatures become invincible, looking at them does nothing"

The player's heading was wrapped once; turning right more than one and a half times lost it.

### screens-1 · 2026-12-23 · every screen so far
> "the ui's are still pretty mediocre. I heavily appreciate the broader font use, the overall deeper design involved, but every ui is still just lacking in personality."

### dusk-1 · 2026-12-23 · the 2-bit game, redone
> "Long dusk is a much better example in my opinion, the personality in the music, sounds, menus, gameplay, etc. are appealing and similar."

## Working together

### loop-1 · 2026-12-22
> "Can you like take a step back and look at what you're trying to do??? Its been weeks where my only message is "continue"… if you're stuck in a loop and don't know it i would like to help stop that"

### finish-1 · October 2026
> "It seems like you tend to half-ass stuff"

### memory-1 · 2026-12-28 · why this page exists
> "If you "teach" yourself to do something incorrectly and i cant find it, every piece of all of this is ruined."

## What we expected against what they saw

Seven pieces had their weak points written down before the user looked. They then raised 14 faults; we had named two of them, being generous (*Regret*'s smooth muzzle, *Bench*'s too-tidy curls). So a maker's own judgement can raise a doubt, and never makes a rule. Fill this in **before** showing a piece, then after:

| Piece | We expected | They raised | Named beforehand |
|---|---|---|---|
| First Watch | eyes-only creatures, no hand on the staff, dim canvas, nobody heard | no crosshair; screens without personality | 0 of 2 |
| The Long Dusk, 2-bit | simple legs, blocky cliff | screens without personality | 0 of 1 |
| Regret | smooth muzzle, mule too dark, faint hooves | the close-up | 1 of 1 |
| Bench | tidy curls, new screws | tape measure, physics, light, grain | 1 of 4 |
| Bench, second | alike sawdust, new screws | light, shadows, surfaces, the tape again | 0 of 4 |
| Bench, third | stripy curls, even paint | two lights disagree | 0 of 1 |
| Found | the strap's clean curve, the cup's ring | tiny letters closing up | 0 of 1 |
| Four, evening kitchen | pinker than nine snapshots in ten | nothing about the picture: I was asking the wrong question (range-1) | 0 of 1 |
| Cakes, three takes | sun: the bowl's icing looks painted. studio: plain, one jug for company. ds: the eyes are funnier than they are foul | no faults; the eyes, called a weakness here, were the best of it | 0 of 0 |
| Cakes, phone | the frosting left in the bowl and on the spoon is the least real thing in it | | |
| Cakes, upload | the slime is one even green, and the mould is too tidy | | |
| Drawn, band | the shadowed left third is plain noise | | |
| Drawn, choker | the bust steals the picture from the choker | | |
| Drawn, stool | coarse sand, more like a path than a beach | | |
| Drawn, bag | the tag is hard to read | | |

## Lessons that turned out wrong

Kept so nobody learns them twice.

| What we believed | Why it was wrong | What showed it |
|---|---|---|
| "Too good" means use a worse camera | It meant the light and the arrangement | the user, bench-5 |
| Its grain is in range | The number was counting wood | the user, bench-4 |
| *Found* is too soft; sharpen it | Compared with professional photographs, not snapshots | the user, found-1; then 60 snapshots |
| Bots win 95%, so it's playable | Bots don't need to see where they're aiming | the user, watch-1 |
| The rough light map makes the ridges on the fire pit | It was my ember glow | drawing one layer at a time |
| No black frames, says my test | The test drew over the evidence | breaking the game on purpose |
| A warm bulb is (1, .78, .54) | That's 4,500 K; a real one is 2,700 | working out the colour from the temperature |
