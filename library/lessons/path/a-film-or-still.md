---
claim: The way to a film or a still
known: noticed camp, regret by studio
calls: /videos?(?! (?:model|gen))|films?|movies?|footage|newsreels?|time.?lapses?|clips?|trailers?|animat\w+|(?:seconds|minutes?) of (?!(?:my|your|our|his|her|their|its|it|this|that|the|time|work|waiting|silence|sleep)\b)|film\/films\/\w+\.py|shots? of|scenes? of|cinematic/
asks: which example to copy from, make a video, movie, film, shot, scene, seconds of footage, animation, clip, steps, order, render
cue: Making a realistic short film, where do I even start in the pipeline
cue: steps to make a short rendered film
proof: way
since: 2026-12-26 studio
---
Skip what the request doesn't need. Copy how it is built, not how it looks: `film/test_film.py` is the smallest one, `film/films/long_dusk.py` has a whole landscape, `regret.py` an animal in it.

1. **Read the sentence.** List each separate thing it asks for, and tick them off at the end. Whose place is it, what just happened there, what happens now? Twelve seconds hold one change of mind: arrive, notice, decide (what-comes-first-came-to-everybody, somebody-made-this)
2. **Look at real ones.** Before building: `real/gather.py`
3. **Something ugly on screen.** Big shapes at their real size, the camera, one light: `film.box` `film.model` `film.camera` `film.scatter` `film.grass` (scanned-things-and-your-own-hero, solid-blades-beat-cards)
4. **Light.** One warm light and the sky dimmed until it shows, judged in grey (`--clay`): `film.sky` `film.lamp` `film.fire` `film.window` (say-what-each-light-is, every-light-tells-the-same-story)
5. **Wear, and small things dropped.** Whoever was here left traces. `film.weather` `film.drop`, and `film.under` for how high the first thing below is (no-surface-is-one-even-gradient, nothing-small-is-set-down-by-hand)
6. **Life.** Something small moves by itself, or the place feels empty. An animal thinks with its ears; its body, its walk and its hair come from three places: `film/beast.py` (alive-means-breath-feet-and-voice)
7. **Look, small.** `--still` in three places. Name the worst thing in one phrase before changing anything (a-weak-close-up-lacks-detail)
8. **Check movement.** With numbers as well as pictures: stills hide a foot that slams (numbers-then-pictures, averages-hide-errors)
9. **Render.** Last, and in the background: `--render` (ten-samples-look-like-eighteen, motion-blur-triples-the-time)
10. **Sound, and cut.** Each sound on the frame of what makes it, and heard as a phone plays it, with nothing under 300 Hz: `--cut` `film/foley.py` (give-low-sounds-an-edge, never-say-it-sounds-good)
11. **Show it.** As it will be met: first, middle and last frame, phone size, phone speaker. Go back to the list from step 1. Say what you checked and what is still weak: `learn piece` (say-what-you-expect-first)
