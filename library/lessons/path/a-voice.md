---
claim: The way to someone who speaks
known: noticed dusk by studio
calls: /voices?|narrat\w+|dialogues?|(?:speak|talk)(?:s|ing)?|voice-?overs?|speech/
asks: which example to copy from, speech, dialogue, talking, character speaks, narration, tts, steps
cue: How do I make a character speak lines, and check they sound right
cue: giving a character spoken dialogue
proof: way
since: 2026-12-26 studio
---
Skip what the request doesn't need. Copy how it is built, not how it looks: the shopkeepers in `pixel/games/long_dusk/`.

1. **Say the line.** `studio.mjs say`, and read what the listener wrote down (voices-and-a-listener, test-misheard-speech-step-by-step)
2. **Rephrase what it misheard.** In a voice of its own, worth reading once
3. **Give the mouth the same line.** `voice.mouth`, on the same frame (check-a-tools-timings)
4. **Measure it.** As a phone plays it, with nothing under 300 Hz (give-low-sounds-an-edge, never-say-it-sounds-good)
