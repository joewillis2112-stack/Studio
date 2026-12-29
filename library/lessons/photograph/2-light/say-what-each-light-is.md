---
claim: Say what each light is
known: eye light-1
known: test film/test_light.py
uses: film.lamp@cdf7ae, film.window@175c57, film.sun@215b97, film.sky@73f6f3, studio.LIGHTS@21c2a2
asks: bulb colour, warm light, kelvin, brightness, how strong, daylight
catches: film /film\.(?:lamp|window|sun)\([^\n;]*\(\s*[01]?\.?\d*\s*,\s*[01]?\.\d+\s*,\s*[01]?\.\d+\s*\)/ with /film\.photo\(/
cue: My lamp and window lights are the wrong colour and strength
cue: choosing lamp colour and strength values
since: 2026-12-24 camera
confirmed: 2026-12-29 studio
---
Named by what it is, a light comes at its true colour and strength: `film.lamp(at, color='bulb')`, `film.window(at, facing, color='shade')`, `film.sun(38, -62, color='sun')`, `film.sky(id, lux=120)`. `dim=.1` is a dimmer; `globe=.045` a bulb you can see. Things then colour each other by themselves.
