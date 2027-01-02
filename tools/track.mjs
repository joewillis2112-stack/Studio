// A game's movement, handed to film/moves.py: node has no eyes either. In a test of the game's own:
//   import { watch, pointsOf, pen } from '../../../tools/track.mjs';
//   await watch('the wolf', { fps: 60, seconds: 3, frame: (t, dt) => { rig.animate(dt, { speed: 4 }); rig.root.position.z = 4 * t; return pointsOf(rig.root); } });            three.js: metres, y up
//   const p = pen(); await watch('a ewe', { unit: 'px', frame: (t, dt) => { p.clear(); hill.sheep(p, sheep, get, dt); return p.points; } });                                    a canvas: where its strokes begin and end
// It prints what is wrong and returns it as text, '' for nothing. floor: the height of the ground (0). loop: the last frame leads back to the first.
import { spawnSync } from 'node:child_process'; import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path';
const here = path.dirname(new URL(import.meta.url).pathname), py = path.join(here, '../.cache/film/venv/bin/python');

export async function watch(name, { fps = 60, seconds = 3, frame, floor = 0, loop = false, unit = 'm', say = true }) {
  const points = []; for (let i = 0; i < Math.round(fps * seconds); i++) points.push((await frame(i / fps, i ? 1 / fps : 0)).map(p => p.map(v => +v.toFixed(5))));
  const f = path.join(os.tmpdir(), `track-${process.pid}.json`); fs.writeFileSync(f, JSON.stringify({ name, fps, floor, unit, points })); const r = spawnSync(py, [path.join(here, '../film/moves.py'), f, ...(loop ? ['--loop'] : [])], { encoding: 'utf8' }); fs.unlinkSync(f);
  if (r.error || r.status || !/^moves:/m.test(r.stdout)) throw new Error('moves.py: ' + (r.error?.message || r.stderr.slice(-400))); if (say) console.log(r.stdout.trim()); return /^moves:.*look at:$/m.test(r.stdout) ? r.stdout.trim() : '';
}

// Every corner of everything that hangs from a three.js object, where it is now, as [x, y, height]
export function pointsOf(root) { root.updateWorldMatrix(true, true); const out = []; root.traverse(o => { const g = o.isMesh && o.visible && o.geometry?.attributes.position; if (!g) return; const v = o.position.clone(), n = Math.max(1, Math.ceil(g.count / 400)); for (let i = 0; i < g.count; i += n) { o.getVertexPosition(i, v); v.applyMatrix4(o.matrixWorld); out.push([v.x, v.z, v.y]); } }); return out; }

// Stands in for a canvas' context: draws nothing and notes where lines begin and end, in the canvas' own pixels, upwards positive
export function pen() {
  let m = [1, 0, 0, 1, 0, 0]; const stack = [], points = [], mul = (a, b) => [a[0] * b[0] + a[2] * b[1], a[1] * b[0] + a[3] * b[1], a[0] * b[2] + a[2] * b[3], a[1] * b[2] + a[3] * b[3], a[0] * b[4] + a[2] * b[5] + a[4], a[1] * b[4] + a[3] * b[5] + a[5]], put = (x, y) => points.push([m[0] * x + m[2] * y + m[4], 0, -(m[1] * x + m[3] * y + m[5])]);
  const own = { points, clear: () => { points.length = 0; stack.length = 0; m = [1, 0, 0, 1, 0, 0]; }, save: () => stack.push(m), restore: () => { m = stack.pop() || m; }, translate: (x, y) => { m = mul(m, [1, 0, 0, 1, x, y]); }, scale: (x, y) => { m = mul(m, [x, 0, 0, y, 0, 0]); }, rotate: a => { m = mul(m, [Math.cos(a), Math.sin(a), -Math.sin(a), Math.cos(a), 0, 0]); }, transform: (...a) => { m = mul(m, a); }, setTransform: (...a) => { m = typeof a[0] === 'object' ? [a[0].a, a[0].b, a[0].c, a[0].d, a[0].e, a[0].f] : a; }, moveTo: put, lineTo: put, createLinearGradient: () => ({ addColorStop() { } }), createRadialGradient: () => ({ addColorStop() { } }) };
  return new Proxy(own, { get: (o, k) => k in o ? o[k] : () => { }, set: () => true });
}
