// Free, local. Repaints only what the play and mute buttons cover in atlas/restore/source.png.
//   node scripts/restore.mjs prepare   -> crop.png + mask.png for "atlas.mjs restore", and preview.jpg
//   node scripts/restore.mjs finish    -> atlas/images/mf-doom.png, original pixels everywhere else
import { readFile, writeFile, mkdir, rm } from 'node:fs/promises';
import { execFileSync } from 'node:child_process';
import { deflateSync, crc32 } from 'node:zlib';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const ATLAS = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', 'atlas'), DIR = path.join(ATLAS, 'restore');
const sips = (...a) => execFileSync('sips', a, { stdio: 'ignore' });
async function pixels(file) { // any image -> { w, h, d } with RGB bytes
  const t = path.join(DIR, `.tmp-${process.pid}.bmp`); sips('-s', 'format', 'bmp', file, '--out', t);
  const b = await readFile(t); await rm(t); const o = b.readUInt32LE(10), w = b.readInt32LE(18), H = b.readInt32LE(22), h = Math.abs(H), n = b.readUInt16LE(28) / 8, row = Math.ceil(w * n / 4) * 4, d = Buffer.alloc(w * h * 3);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const s = o + (H < 0 ? y : h - 1 - y) * row + x * n, t = (y * w + x) * 3; d[t] = b[s + 2]; d[t + 1] = b[s + 1]; d[t + 2] = b[s]; }
  return { w, h, d };
}
function png(w, h, d, ch) { // 1 channel = 8-bit greyscale (what Atlas needs for masks), 3 = RGB
  const chunk = (t, b) => { const r = Buffer.alloc(12 + b.length); r.writeUInt32BE(b.length); r.write(t, 4, 'latin1'); b.copy(r, 8); r.writeUInt32BE(crc32(r.subarray(4, 8 + b.length)), 8 + b.length); return r; };
  const head = Buffer.alloc(13); head.writeUInt32BE(w); head.writeUInt32BE(h, 4); head[8] = 8; head[9] = ch === 1 ? 0 : 2;
  const raw = Buffer.alloc(h * (w * ch + 1)); for (let y = 0; y < h; y++) d.copy(raw, y * (w * ch + 1) + 1, y * w * ch, (y + 1) * w * ch);
  return Buffer.concat([Buffer.from('89504e470d0a1a0a', 'hex'), chunk('IHDR', head), chunk('IDAT', deflateSync(raw)), chunk('IEND', Buffer.alloc(0))]);
}

const X0 = 162, Y0 = 348, W = 1280, H = 720; // one full-resolution window that holds both buttons
const STRIP = 22;                            // page background down the left edge of the screenshot
const tri = [[680, 465], [802, 529], [680, 593]], mute = [1394, 1016, 28], GROW = 9, FEATHER = 1; // the white edge reaches to about 3 px inside the repaint area, so blend only outside that
const seg = (x, y, [ax, ay], [bx, by]) => { const t = Math.max(0, Math.min(1, ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2))); return Math.hypot(x - ax - t * (bx - ax), y - ay - t * (by - ay)); };
const inside = (x, y) => tri.every(([ax, ay], i) => { const [bx, by] = tri[(i + 1) % 3]; return (bx - ax) * (y - ay) - (by - ay) * (x - ax) >= 0; });
// how far a pixel is inside the repaint area: <= 0 keeps the original
const depthIn = (x, y) => GROW - Math.min(inside(x, y) ? 0 : Math.min(...tri.map((p, i) => seg(x, y, p, tri[(i + 1) % 3]))), Math.max(0, Math.hypot(x - mute[0], y - mute[1]) - mute[2]));

const src = await pixels(path.join(DIR, 'source.png'));
if (src.w !== 1442 || src.h !== 1068) throw Error('source.png should be 1442 x 1068');
if (process.argv[2] === 'prepare') {
  const crop = Buffer.alloc(W * H * 3), mask = Buffer.alloc(W * H, 255), show = Buffer.alloc(W * H * 3); let n = 0;
  for (let y = 0; y < H; y++) { src.d.copy(crop, y * W * 3, ((y + Y0) * src.w + X0) * 3, ((y + Y0) * src.w + X0 + W) * 3); for (let x = 0; x < W; x++) { const i = y * W + x, hit = depthIn(x + X0, y + Y0) > 0; if (hit) { mask[i] = 0; n++; } for (let c = 0; c < 3; c++) show[i * 3 + c] = hit ? [255, 0, 200][c] : crop[i * 3 + c]; } }
  await writeFile(path.join(DIR, 'crop.png'), png(W, H, crop, 3)); await writeFile(path.join(DIR, 'mask.png'), png(W, H, mask, 1)); await writeFile(path.join(DIR, 'preview.png'), png(W, H, show, 3));
  console.log(`repaint area: ${n} pixels, ${(n / (src.w - STRIP) / src.h * 100).toFixed(2)}% of the picture`);
} else if (process.argv[2] === 'finish') {
  const fix = await pixels(process.argv[3] ?? path.join(ATLAS, 'downloads', 'restore.png')); if (fix.w !== W || fix.h !== H) throw Error(`expected ${W} x ${H}, got ${fix.w} x ${fix.h}`);
  // Atlas shifts brightness slightly everywhere, so match the repaint to the original just outside its edge
  const ring = []; for (let y = 0; y < H; y += 2) for (let x = 0; x < W; x += 2) { const e = depthIn(x + X0, y + Y0); if (e > -7 && e <= -1) { const f = (y * W + x) * 3, s = ((y + Y0) * src.w + x + X0) * 3; ring.push([x + X0, y + Y0, ...[0, 1, 2].map(c => Math.max(-14, Math.min(14, src.d[s + c] - fix.d[f + c])))]); } }
  const match = (x, y) => { let t = 0; const v = [0, 0, 0]; for (const q of ring) { const k = 1 / (((q[0] - x) ** 2 + (q[1] - y) ** 2 + 9) ** 1.5); t += k; for (let c = 0; c < 3; c++) v[c] += k * q[c + 2]; } return v.map(n => n / t); };
  // Atlas added a few red sparks that the original does not have: fill them from the pixels around them
  const at = (x, y) => (y * W + x) * 3, red = (x, y) => { const f = at(x, y); return fix.d[f] > 38 && fix.d[f] > 1.25 * fix.d[f + 1] && fix.d[f] > 1.25 * fix.d[f + 2]; }, spots = [];
  for (let y = 8; y < H - 8; y++) for (let x = 8; x < W - 8; x++) if (depthIn(x + X0, y + Y0) > 0 && red(x, y)) spots.push([x, y]);
  const clean = Buffer.from(fix.d);
  for (const [sx, sy] of spots) for (let j = -3; j <= 3; j++) for (let i = -3; i <= 3; i++) { const x = sx + i, y = sy + j, near = [[], [], []]; for (let v = -7; v <= 7; v++) for (let u = -7; u <= 7; u++) if (Math.hypot(u, v) > 5 && x + u >= 0 && x + u < W && y + v >= 0 && y + v < H) for (let c = 0; c < 3; c++) near[c].push(fix.d[at(x + u, y + v) + c]); for (let c = 0; c < 3; c++) clean[at(x, y) + c] = near[c].sort((a, b) => a - b)[near[c].length >> 1]; }
  fix.d = clean;
  const w = src.w - STRIP, out = Buffer.alloc(w * src.h * 3); let changed = 0;
  for (let y = 0; y < src.h; y++) for (let x = 0; x < w; x++) { const X = x + STRIP, a = Math.max(0, Math.min(1, depthIn(X, y) / FEATHER)), s = (y * src.w + X) * 3, o = (y * w + x) * 3, f = ((y - Y0) * W + X - X0) * 3; const m = a > 0 ? (changed++, match(X, y)) : null; for (let c = 0; c < 3; c++) out[o + c] = a > 0 ? Math.round(src.d[s + c] * (1 - a) + Math.max(0, Math.min(255, fix.d[f + c] + m[c])) * a) : src.d[s + c]; }
  const file = process.argv[4] ?? path.join(ATLAS, 'images', 'mf-doom.png'); await mkdir(path.dirname(file), { recursive: true }); await writeFile(file, png(w, src.h, out, 3));
  console.log(`saved ${w} x ${src.h}; ${(100 - changed / w / src.h * 100).toFixed(2)}% of pixels are the original's`);
} else throw Error('use "prepare" or "finish"');
