---
claim: Blender's own fluid solver crashes
known: measured 5.2.6 and 5.3.1
uses: film.fire@b93f26
asks: smoke, flames, fire simulation, water
catches: film /bpy\.ops\.fluid|domain_settings/
cue: Blender keeps crashing the moment I turn on the fluid simulation
cue: adding fire simulation in Blender
since: 2026-12-22 studio
---
In the pip build. `fire.py` makes flames instead.
