---
by: frank
kind: reading
date: 2027-01-01 13:20
about: Reading how an old game works, by the engine it was made in, and the tools for it
asks: decompile a game, what engine, unity mono il2cpp, flash swf, pico-8 cart, rpg maker, apk, read game code
---
Tried in the old repo or looked up there, October to December 2026. For a game somebody owns; what comes out is read, never put in this public repo.

| Made in | The code is | Opened with |
|---|---|---|
| PICO-8 | text in the cart | any editor; runs in pico-r |
| LÖVE | Lua in a zip, often inside the program file | unzip |
| XNA, FNA, MonoGame; Unity with `Assembly-CSharp.dll` | C#, nearly as written | ILSpy (`ilspycmd -p -o out X.dll`): all 182 types of one game came back |
| Unity with `libil2cpp.so` | machine code, the names in `global-metadata.dat` | Il2CppDumper, then Ghidra without its first analysis, naming only what is asked for: 2 minutes in all |
| Android, Java or Kotlin | `classes.dex` | JADX; names may be shortened, small functions folded into their callers |
| Godot | a `.pck` | GDRE Tools |
| RPG Maker MV, MZ | JavaScript, in the open | any editor |
| Ren'Py | `.rpy`, or `.rpyc` | text, or unrpyc |
| Scratch | a zip | unzip |
| Flash | `.swf` | JPEXS; runs in Ruffle |
| NES, Game Boy, DOS | the cartridge | vgrichina/re-skill, a skill that goes from cartridge to a web port |

Step by step for modding and for programs: two public skill packs, `rehan-remade/universal-modder` and `morluto/rea`. F-Droid builds its apps from published source, so it is where to try a method against the truth.
