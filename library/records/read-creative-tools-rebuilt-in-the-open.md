---
by: frank
kind: reading
date: 2027-01-01 13:20
about: Open rebuilds of Photoshop, Illustrator, After Effects and the like, to borrow parts from
asks: brush engine, blend modes, psd file, vector booleans, colour grading code, keyframe timeline, text editor in a page
---
Licences read in each project's own files, October and November 2026. Look again before use: they were weeks old and moving fast, and how finished they are is their own word.

- **storytold's "craft" family** (github.com/storytold, Rust, MIT or Apache, all run in a browser): `photocraft` (Photoshop), `vectorcraft` (Illustrator), `lightcraft` (Lightroom), `effectcraft` (After Effects), `filmcraft` (Premiere), `printcraft`, `designcraft`, `soundcraft`. Not theirs to give: the name, the logo, and what their NOTICE files list.
- Parts that were really lifted, and matched the original, most of them to the bit: photocraft's brushes, 17 blend modes, resampling and selections; vectorcraft's shapes, rounded corners and joining or cutting of shapes; lightcraft's exposure, curves and colour. `photocraft-psd` reads and writes layered PSD files.
- **How:** build the original here and let both read the same file of cases. It was nearly always right the first time, and a wrong sign showed at once.
- **Others, MIT:** animation-timeline-control (keyframes to drag), CodeMirror 6 (an editor in a page), three.js's own `TransformControls`.
- **Two tricks:** a PNG can carry its layers in a private chunk, and an SVG its drawing in `<metadata>`: any viewer shows the picture, the tool opens it again as it was.
- **Khronos's glTF validator** (`npm i gltf-validator`) finds broken models in a second.
