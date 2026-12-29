---
claim: The way to someone who speaks
known: noticed dusk by studio
calls: /voices?|narrat\w+|dialogues?|(?:speak|talk)(?:s|ing)?|voice-?overs?|speech/
asks: which example to copy from, speech, dialogue, talking, character speaks, narration, tts, steps
cue: How do I make a character speak lines, and check they sound right
cue: giving a character spoken dialogue
since: 2026-12-26 studio
confirmed: 2026-12-29 studio
---
Skip what the request doesn't need. Copy how it is built, not how it looks: the shopkeepers in `pixel/games/long_dusk/`.

1. **Say the line.** `studio.mjs say`, and read what the listener wrote down (voices-and-a-listener, test-misheard-speech-step-by-step)
2. **Rephrase what it misheard.**  (each-line-is-worth-reading-once)
3. **Give the mouth the same line.** `voice.mouth` (check-a-tools-timings, one-event-one-frame)
4. **Measure it.**  (give-low-sounds-an-edge, measure-it-three-ways, never-say-it-sounds-good)
