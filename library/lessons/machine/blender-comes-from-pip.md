---
claim: Blender comes from pip
known: measured here
asks: install blender, bpy, fluid simulation
cue: Blender from the official download won't run in this sandbox, what now
cue: installing Blender on this machine
since: 2026-12-22 studio
---
(`bpy` 5.3.1.) Its fluid solver crashes in that build; `film/fire.py` replaces it. Running the official Blender download is refused in auto mode, so don't.
