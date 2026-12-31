// Bellwether: the knitting. Every title, button, slider and ending is a piece of the same scarf, stitch by stitch.
import { dice } from './rules.js';
export const WOOL = { cream: '#f3e8d0', red: '#c4412c', indigo: '#2b3d69', gold: '#dda32c', teal: '#3a857f', char: '#2a2833', heather: '#9a6298', sky: '#8fc3c9' };
// A band for each field: ground, figure, and the colour of the line between it and the next
export const BANDS = [['red', 'cream', 'char'], ['cream', 'teal', 'red'], ['indigo', 'sky', 'gold'], ['gold', 'char', 'cream'], ['heather', 'cream', 'indigo']];

const F = { A: '01110 10001 10001 11111 10001 10001 10001', B: '11110 10001 10001 11110 10001 10001 11110', C: '01111 10000 10000 10000 10000 10000 01111', D: '11110 10001 10001 10001 10001 10001 11110', E: '11111 10000 10000 11110 10000 10000 11111', F: '11111 10000 10000 11110 10000 10000 10000', G: '01111 10000 10000 10011 10001 10001 01111', H: '10001 10001 10001 11111 10001 10001 10001', I: '111 010 010 010 010 010 111', J: '00111 00010 00010 00010 00010 10010 01100', K: '10001 10010 10100 11000 10100 10010 10001', L: '10000 10000 10000 10000 10000 10000 11111', M: '10001 11011 10101 10101 10001 10001 10001', N: '10001 11001 10101 10011 10001 10001 10001', O: '01110 10001 10001 10001 10001 10001 01110', P: '11110 10001 10001 11110 10000 10000 10000', Q: '01110 10001 10001 10001 10101 10010 01101', R: '11110 10001 10001 11110 10100 10010 10001', S: '01111 10000 10000 01110 00001 00001 11110', T: '11111 00100 00100 00100 00100 00100 00100', U: '10001 10001 10001 10001 10001 10001 01110', V: '10001 10001 10001 10001 10001 01010 00100', W: '10001 10001 10001 10101 10101 11011 10001', X: '10001 10001 01010 00100 01010 10001 10001', Y: '10001 10001 01010 00100 00100 00100 00100', Z: '11111 00001 00010 00100 01000 10000 11111', ' ': '00 00 00 00 00 00 00', "'": '1 1 0 0 0 0 0', '.': '0 0 0 0 0 0 1' };
export function word(t) { const R = Array(7).fill(''); [...t.toUpperCase()].forEach((ch, i) => (F[ch] || F[' ']).split(' ').forEach((r, y) => { R[y] += (i ? '0' : '') + r; })); return R; }

export const SHEEP = ['001101100000', '011111110220', '111111111222', '111111111220', '111111111000', '011111110000', '020200202000', '020200202000'], BELL = ['00100', '01110', '01110', '01110', '11111', '11111', '00100'];
const ZIG = (x, y) => [x % 4 === 0, x % 4 === 1 || x % 4 === 3, x % 4 === 2][y], TEETH = (x, y) => y === 0 ? x % 2 === 0 : false, DIAMOND = (x, y) => Math.abs(x % 6 - 3) + Math.abs(y - 2) <= 1 || (y === 2 && x % 6 === 0);

// A piece: a grid of colours to be knitted. at(x, y) gives a wool, or null for no stitch
export class Piece {
  constructor(w) { this.w = w; this.rows = []; }
  plain(n, c) { for (let i = 0; i < n; i++) this.rows.push(Array(this.w).fill(c)); return this; }
  pattern(n, f, on, off) { for (let y = 0; y < n; y++) this.rows.push(Array.from({ length: this.w }, (_, x) => f(x, y) ? on : off)); return this; }
  zig(on, off) { return this.pattern(3, ZIG, on, off); } teeth(on, off) { return this.pattern(1, TEETH, on, off); } diamonds(on, off) { return this.pattern(5, DIAMOND, on, off); }
  put(lines, x, y, c, ink = '1') { lines.forEach((l, j) => [...l].forEach((v, i) => { if (v === ink && this.rows[y + j]?.[x + i] !== undefined) this.rows[y + j][x + i] = c; })); return this; }
  words(t, on, off, pad = 2) { const L = word(t), y = this.rows.length + pad; this.plain(7 + pad * 2, off); return this.put(L, Math.round((this.w - L[0].length) / 2), y, on); }
  flock(on, off, face) { const y = this.rows.length + 1; this.plain(10, off); const g = 14, n = Math.floor((this.w - 2) / g), x0 = Math.round((this.w - n * g + 2) / 2); for (let i = 0; i < n; i++) { this.put(SHEEP, x0 + i * g, y, on); this.put(SHEEP, x0 + i * g, y, face, '2'); } return this; }
}

// A tune, knitted: one note to every two to four stitches, as high as it was rung, and its reflection under it, which is how they do it on the islands
export function tuneBand(notes, field, w, upto = 1e9) {
  const [g, f, l] = BANDS[field], P = new Piece(w); P.teeth(l, g); const y0 = P.rows.length; P.plain(19, g); const n = Math.max(1, notes.length), step = Math.max(2, Math.min(4, Math.floor((w - 2) / n))), room = Math.floor(w / step), x0 = Math.max(0, Math.round((w - Math.min(room, n) * step) / 2)); P.x = [];
  for (let i = 0; i < room; i++) { const k = n <= room ? i : i + (n - room); if (k >= n) break; const row = notes[k].row < 0 ? 5 : notes[k].row, x = (n <= room ? x0 : 0) + i * step; P.x[k] = x; if (k >= upto) continue; for (const y of [9 - row, 9 + row]) for (let dx = 0; dx < step; dx++) if (P.rows[y0 + y] && x + dx < w) P.rows[y0 + y][x + dx] = f; if (row > 1 && k % 2 === 0) { for (let dx = 0; dx < step / 2; dx++) P.rows[y0 + 9][x + dx] = l; } }
  P.teeth(l, g); return P;
}

// ---- stitches
const sprites = new Map(), shade = (h, k) => { const v = [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16)), t = k < 0 ? [18, 14, 30] : [255, 246, 226]; return `rgb(${v.map((c, i) => Math.round(c + (t[i] - c) * Math.abs(k))).join()})`; };
function stitch(col, w, h, v) {
  const key = col + w.toFixed(2) + h.toFixed(2) + v; let c = sprites.get(key); if (c) return c; c = document.createElement('canvas'); const W = Math.ceil(w) + 2, H = Math.ceil(h * 1.5) + 2; c.width = W; c.height = H; const g = c.getContext('2d'); g.translate(1, 1); const lean = (v - 1) * .05;
  for (const s of [-1, 1]) { g.save(); g.translate(w / 2, 0); g.scale(s, 1); const leaf = (a, b) => { g.beginPath(); g.moveTo(.02 * w, h * (1.30 + lean)); g.bezierCurveTo(.02 * w + a, h * .78, w * .14 + a, h * .28, w * .44, h * .02); g.bezierCurveTo(w * .53, h * .30, w * .40 - b, h * .92, .02 * w, h * (1.30 + lean)); g.closePath(); }; g.fillStyle = shade(col, -.42); leaf(0, 0); g.fill(); g.fillStyle = shade(col, s < 0 ? .05 + v * .02 : -.06 + v * .02); leaf(w * .035, w * .035); g.fill(); if (w > 5) { g.strokeStyle = shade(col, .30); g.lineWidth = Math.max(.5, w * .05); g.globalAlpha = .7; for (let i = 0; i < 3; i++) { g.beginPath(); g.moveTo(w * (.10 + i * .07), h * (1.0 - i * .24)); g.lineTo(w * (.24 + i * .07), h * (.86 - i * .24)); g.stroke(); } } g.restore(); }
  sprites.set(key, c); if (sprites.size > 500) sprites.clear(); return c;
}

// Knits a piece onto a canvas. gauge: css px across one stitch. opts: fringe, upto (columns knitted so far), needles, ravel (0..1 how much has come undone)
export function knit(canvas, P, gauge, { fringe = 0, upto = 1e9, ravel = 0, dpr = Math.min(3, globalThis.devicePixelRatio || 1), needles = false } = {}) {
  const sw = gauge, sh = gauge * .82, m = needles ? gauge * 7 : gauge * .5, W = P.w * sw + m * 2, H = P.rows.length * sh + sh * .6 + fringe * sh + (needles ? gauge * 2 : 0), w = Math.round(W * dpr), h = Math.round(H * dpr); if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; } canvas.style.width = W + 'px'; canvas.style.height = H + 'px'; const g = canvas.getContext('2d'); g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, w, h); const r = dice(P.w * 31 + P.rows.length), a = sw * dpr, b = sh * dpr, x0 = m * dpr, y0 = (needles ? gauge * 1 : 0) * dpr;
  const n = P.rows.length, gone = (x, y) => ravel > 0 && (y + (Math.sin(x * .7) + Math.sin(x * .23 + 2)) * 1.3) > n * (1 - ravel);
  if (fringe) for (let x = 1; x < P.w; x += 2) { const c = P.rows[n - 1][x]; if (!c || gone(x, n - 1)) continue; for (let k = 0; k < 3; k++) { g.strokeStyle = shade(WOOL[c], [-.3, 0, .16][k]); g.lineWidth = a * .26; g.lineCap = 'round'; const X = x0 + (x + .5) * a + (k - 1) * a * .3, L = fringe * b * (.72 + r() * .26); g.beginPath(); g.moveTo(X, y0 + n * b); g.quadraticCurveTo(X + (r() - .5) * a, y0 + n * b + L * .5, X + (r() - .5) * a * 1.3, y0 + n * b + L); g.stroke(); } }
  for (let y = 0; y < n; y++) for (let x = 0; x < P.w; x++) { const c = P.rows[y][x]; if (!c || x > upto || gone(x, y)) continue; g.fillStyle = shade(WOOL[c], -.5); g.fillRect(Math.floor(x0 + x * a), Math.floor(y0 + y * b), Math.ceil(a) + 1, Math.ceil(b * 1.12) + 1); } // the wool behind the wool: nothing shows through
  for (let y = 0; y < n; y++) for (let x = 0; x < P.w; x++) { const c = P.rows[y][x], v = Math.floor(r() * 3); if (!c || x > upto || gone(x, y)) continue; g.drawImage(stitch(WOOL[c], a, b, v), x0 + x * a - 1, y0 + y * b - 1); }
  if (ravel > 0) { const c = WOOL[P.rows[Math.floor(n * (1 - ravel) * .7)]?.[4] || 'cream']; g.strokeStyle = shade(c, -.1); g.lineWidth = a * .3; g.lineCap = 'round'; const Y = y0 + n * (1 - ravel) * b; for (let k = 0; k < 5; k++) { let X = x0 + P.w * a * (.1 + k * .2), yy = Y + b; g.beginPath(); g.moveTo(X, yy - b * 2); const len = (h - Y) * (.55 + .4 * r()); for (let t = 0; t < 1; t += .04) g.lineTo(X + Math.sin(t * 24 + k * 2) * a * 1.4 * (1 - t * .3) + Math.sin(t * 5 + k) * a * 2.5 * t, yy + t * len); g.stroke(); } }
  if (needles && upto < P.w) { const X = x0 + (upto + 1) * a; for (const [dx, ang] of [[0, -.10], [a * .9, .12]]) { g.save(); g.translate(X + dx, y0 + n * b * .5); g.rotate(ang); g.fillStyle = '#d9c39a'; g.strokeStyle = '#7b6238'; g.lineWidth = dpr * .8; g.beginPath(); g.roundRect(-a * .32, -n * b * .62, a * .64, n * b * 1.24, a * .3); g.fill(); g.stroke(); g.fillStyle = '#8c2f22'; g.beginPath(); g.arc(0, (ang > 0 ? 1 : -1) * n * b * .62, a * .8, 0, 7); g.fill(); g.restore(); } }
  return { W, H, m, sw, sh };
}
