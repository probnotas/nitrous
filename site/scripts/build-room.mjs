// Free, local. Turns room.png (the same picture as nitrous.png) into a room for the site, with no invented views.
//   public/room/picture.jpg  the picture itself
//   public/room/clean.jpg    the picture with the objects taken out, so nothing smears behind them when the camera moves
//   public/room/depth.bin    1280 x 720 uint16 millimetres from the camera, 0 where the pixel is plain wall, floor or ceiling
//   src/room.json            the picture's camera and the five flat surfaces, in metres, desk-centred, floor at y = 0
import { readFile, writeFile, mkdir, rm } from 'node:fs/promises';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import path from 'node:path';
import * as THREE from 'three';
import { readDepth } from './geometry.mjs';

const SITE = path.join(path.dirname(fileURLToPath(import.meta.url)), '..'), ATLAS = path.join(SITE, 'atlas'), OUT = path.join(SITE, 'public/room');
await mkdir(OUT, { recursive: true }); await mkdir(path.join(SITE, 'src'), { recursive: true });
const sips = (...a) => execFileSync('sips', a, { stdio: 'ignore' }), tmp = path.join(OUT, '.tmp.bmp');
async function pixels(file) { sips('-s', 'format', 'bmp', file, '--out', tmp); const b = await readFile(tmp), o = b.readUInt32LE(10), w = b.readInt32LE(18), H = b.readInt32LE(22), h = Math.abs(H), n = b.readUInt16LE(28) / 8, row = Math.ceil(w * n / 4) * 4, d = new Uint8Array(w * h * 3);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const s = o + (H < 0 ? y : h - 1 - y) * row + x * n, t = (y * w + x) * 3; d[t] = b[s + 2]; d[t + 1] = b[s + 1]; d[t + 2] = b[s]; } return { w, h, d }; }
async function save(file, w, h, get, q = '92') { const row = Math.ceil(w * 3 / 4) * 4, b = Buffer.alloc(54 + row * h); b.write('BM'); b.writeUInt32LE(b.length, 2); b.writeUInt32LE(54, 10); b.writeUInt32LE(40, 14); b.writeInt32LE(w, 18); b.writeInt32LE(-h, 22); b.writeUInt16LE(1, 26); b.writeUInt16LE(24, 28);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const c = get(x, y), t = 54 + y * row + x * 3; b[t] = c[2]; b[t + 1] = c[1]; b[t + 2] = c[0]; } await writeFile(tmp, b); sips('-s', 'format', file.endsWith('png') ? 'png' : 'jpeg', ...(file.endsWith('png') ? [] : ['-s', 'formatOptions', q]), tmp, '--out', file); }

const pic = await pixels(path.join(SITE, '..', 'room.png')), depth = await readDepth(path.join(ATLAS, 'downloads/pose-00.exr'));
const level = JSON.parse(await readFile(path.join(ATLAS, 'level.json'))), cam = JSON.parse(await readFile(path.join(ATLAS, 'state.json'))).jobs.pose.response.frames[0].camera;
const W = depth.w, H = depth.h, { fx, fy, cx, cy } = cam.intrinsics, S = level.scale;
const Q = new THREE.Quaternion(...level.quaternion).multiply(new THREE.Quaternion(...cam.extrinsics.quaternion)).normalize(), eye = new THREE.Vector3(...level.roomCamera.position), v = new THREE.Vector3();
const ray = (x, y) => v.set((x + .5 - cx) / fx, -(y + .5 - cy) / fy, -1).applyQuaternion(Q); // length 1 along the view axis
const Z = new Float32Array(W * H); for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const d = depth.at(x, y); Z[y * W + x] = d > 0 && Number.isFinite(d) ? d * S : 0; }

/* the five flat surfaces: a robust fit of one axis against the other two */
const solve = (A, b) => { const m = new THREE.Matrix3().set(...A).invert(); return new THREE.Vector3(...b).applyMatrix3(m).toArray(); };
function fit(axis, boxes, start) { // axis value = a + b*u + c*v
  const o = [0, 1, 2].filter(i => i !== axis), P = []; for (const [x0, y0, x1, y1] of boxes) for (let y = y0; y < y1; y += 3) for (let x = x0; x < x1; x += 3) { const z = Z[y * W + x]; if (z) P.push(ray(x, y).multiplyScalar(z).add(eye).toArray()); }
  let k = [start, 0, 0], tol = .5; for (let n = 0; n < 12; n++) { const A = Array(9).fill(0), b = [0, 0, 0]; let c = 0; for (const p of P) { const r = [1, p[o[0]], p[o[1]]]; if (Math.abs(p[axis] - r[0] * k[0] - r[1] * k[1] - r[2] * k[2]) > tol) continue; c++; for (let i = 0; i < 3; i++) { b[i] += r[i] * p[axis]; for (let j = 0; j < 3; j++) A[i * 3 + j] += r[i] * r[j]; } } k = solve(A, b); tol = Math.max(.05, tol * .7); if (n === 11) console.log('  fit', 'xyz'[axis], k.map(t => +t.toFixed(3)), `${c} of ${P.length} samples within 5 cm`); }
  const nrm = [0, 0, 0]; nrm[axis] = 1; nrm[o[0]] = -k[1]; nrm[o[1]] = -k[2]; const l = Math.hypot(...nrm); return { n: nrm.map(t => t / l), d: k[0] / l }; } // n.p = d
const planes = { floor: { n: [0, 1, 0], d: 0 }, back: fit(2, [[250, 40, 1030, 160], [450, 160, 780, 300]], -5.85), left: fit(0, [[10, 20, 225, 230]], -3.4), right: fit(0, [[1055, 30, 1270, 150]], 3.6), ceiling: fit(1, [[260, 2, 1020, 18]], 3.5) }, names = Object.keys(planes);
const hit = r => { let t = 1e9, k = 0; names.forEach((n, i) => { const { n: N, d } = planes[n], c = r.x * N[0] + r.y * N[1] + r.z * N[2], s = (d - eye.x * N[0] - eye.y * N[1] - eye.z * N[2]) / c; if (s > 0 && s < t) { t = s; k = i; } }); return [t, k]; };

/* which pixels are objects: clearly in front of the flat surface behind them */
const obj = new Uint8Array(W * H), side = new Uint8Array(W * H);
for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const i = y * W + x, r = ray(x, y), [t, k] = hit(r); side[i] = k; const z = Z[i] || t, up = eye.y + r.y * z; obj[i] = k === 0 ? +(up > .022 && t - z > .03) : +(t - z > Math.max(.12, t * .03) && up > .03 && up < 2.6); }
const spread = (m, n, on) => { let a = m; for (let k = 0; k < n; k++) { const b = Uint8Array.from(a); for (let y = 1; y < H - 1; y++) for (let x = 1; x < W - 1; x++) { const i = y * W + x; if (a[i] !== on && (a[i - 1] === on || a[i + 1] === on || a[i - W] === on || a[i + W] === on)) b[i] = on; } a = b; } return a; };
let mask = spread(spread(obj, 1, 0), 1, 1); // drop single-pixel noise
{ // drop small islands
  const seen = new Uint8Array(W * H); for (let s = 0; s < W * H; s++) { if (!mask[s] || seen[s]) continue; const q = [s]; seen[s] = 1; for (let h = 0; h < q.length; h++) { const i = q[h]; for (const j of [i - 1, i + 1, i - W, i + W]) if (j >= 0 && j < W * H && mask[j] && !seen[j]) { seen[j] = 1; q.push(j); } } if (q.length < 160) q.forEach(i => { mask[i] = 0; }); } }

/* clean plate: fill the objects from the same surface around them (a pull-push pyramid per surface) */
const near = (x, y) => [Math.min(W - 1, Math.floor(x * W / pic.w)), Math.min(H - 1, Math.floor(y * H / pic.h))], hole = spread(mask, 7, 1), far = spread(hole, 6, 1), clean = Float32Array.from(pic.d);
for (let k = 0; k < names.length; k++) {
  const levels = [{ w: pic.w, h: pic.h, c: new Float32Array(pic.w * pic.h * 4) }];
  for (let y = 0; y < pic.h; y++) for (let x = 0; x < pic.w; x++) { const [a, b] = near(x, y), i = b * W + a, o = (y * pic.w + x) * 4, p = (y * pic.w + x) * 3; if (side[i] === k && !far[i] && pic.d[p + 1] > (k === 0 ? 212 : 222)) { for (let c = 0; c < 3; c++) levels[0].c[o + c] = pic.d[p + c]; levels[0].c[o + 3] = 1; } }
  while (Math.max(levels.at(-1).w, levels.at(-1).h) > 1) { const a = levels.at(-1), w = a.w + 1 >> 1, h = a.h + 1 >> 1, c = new Float32Array(w * h * 4); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { let s = 0; const t = [0, 0, 0]; for (const [i, j] of [[0, 0], [1, 0], [0, 1], [1, 1]]) { const X = Math.min(a.w - 1, x * 2 + i), Y = Math.min(a.h - 1, y * 2 + j), o = (Y * a.w + X) * 4, m = a.c[o + 3]; s += m; for (let q = 0; q < 3; q++) t[q] += a.c[o + q] * m; } const o = (y * w + x) * 4; if (s) { for (let q = 0; q < 3; q++) c[o + q] = t[q] / s; c[o + 3] = Math.min(1, s); } } levels.push({ w, h, c }); }
  for (let l = levels.length - 2; l >= 0; l--) { const a = levels[l], b = levels[l + 1]; for (let y = 0; y < a.h; y++) for (let x = 0; x < a.w; x++) { const o = (y * a.w + x) * 4, m = a.c[o + 3]; if (m >= 1) continue; const X = Math.max(0, Math.min(b.w - 1, (x + .5) / 2 - .5)), Y = Math.max(0, Math.min(b.h - 1, (y + .5) / 2 - .5)), x0 = Math.floor(X), y0 = Math.floor(Y), u = X - x0, w = Y - y0, x1 = Math.min(b.w - 1, x0 + 1), y1 = Math.min(b.h - 1, y0 + 1); for (let q = 0; q < 3; q++) { const f = (i, j) => b.c[(j * b.w + i) * 4 + q], t = (f(x0, y0) * (1 - u) + f(x1, y0) * u) * (1 - w) + (f(x0, y1) * (1 - u) + f(x1, y1) * u) * w; a.c[o + q] = a.c[o + q] * m + t * (1 - m); } a.c[o + 3] = 1; } }
  for (let y = 0; y < pic.h; y++) for (let x = 0; x < pic.w; x++) { const [a, b] = near(x, y), i = b * W + a, o = y * pic.w + x; if (side[i] === k && hole[i]) for (let c = 0; c < 3; c++) clean[o * 3 + c] = levels[0].c[o * 4 + c]; }
}
const at = (d, w) => (x, y) => { const i = (y * w + x) * 3; return [d[i], d[i + 1], d[i + 2]]; };
await save(path.join(OUT, 'picture.jpg'), pic.w, pic.h, at(pic.d, pic.w), '94'); await save(path.join(OUT, 'clean.jpg'), pic.w, pic.h, at(clean, pic.w), '90');

/* calm the measured distances: a median over close neighbours, never across an outline */
{ const src = Float32Array.from(Z), l = []; for (let y = 3; y < H - 3; y++) for (let x = 3; x < W - 3; x++) { const i = y * W + x; if (!mask[i]) continue; l.length = 0; for (let v = -3; v <= 3; v++) for (let u = -3; u <= 3; u++) { const j = i + v * W + u; if (mask[j] && Math.abs(src[j] - src[i]) < src[i] * .03) l.push(src[j]); } l.sort((a, b) => a - b); Z[i] = l[l.length >> 1]; } }

/* the hoses: follow each one through the picture (its blue tint gives the middle and the width) and store it as a 3D line */
const world = (x, y) => { const X = Math.max(0, Math.min(W - 1, Math.round(x))), Y = Math.round(y); const d = Z[Y * W + X] || hit(ray(X, Y))[0]; return ray(X, Y).clone().multiplyScalar(d).add(eye); };
const TRACE = [ // rough points, in 1400-wide picture pixels; refined below
  [[678, 601], [650, 610], [620, 618], [590, 625], [550, 631], [510, 632], [470, 631], [430, 627], [390, 620], [350, 612], [310, 607], [270, 605], [230, 604], [130, 603], [90, 598], [60, 592], [30, 582], [4, 572]],
  [[724, 604], [738, 620], [760, 633], [790, 642], [830, 648], [870, 652], [910, 657], [950, 663], [990, 671], [1030, 679], [1070, 685], [1110, 689], [1150, 691], [1200, 692], [1260, 693], [1330, 694], [1396, 694]],
  [[215, 592], [260, 586], [300, 581], [350, 578], [400, 575], [430, 570], [460, 566], [505, 566], [540, 572], [580, 578], [620, 582], [660, 584], [740, 584], [780, 582], [820, 577], [860, 571], [900, 569], [945, 572], [990, 572], [1030, 567], [1070, 560], [1100, 552], [1125, 541], [1136, 527], [1128, 513], [1108, 503]],
  [[1150, 528], [1175, 542], [1210, 555], [1250, 566], [1290, 574], [1330, 581], [1370, 586], [1396, 589]] ];
const blue = (x, y) => { const i = (Math.max(0, Math.min(pic.h - 1, Math.round(y))) * pic.w + Math.max(0, Math.min(pic.w - 1, Math.round(x)))) * 3; return pic.d[i + 2] - pic.d[i] > 8 && pic.d[i + 1] < 222; };
const hoses = TRACE.map(line => line.map(([x, y], n) => {
  const k = pic.w / 1400, a = line[Math.max(0, n - 1)], b = line[Math.min(line.length - 1, n + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]), nx = -(b[1] - a[1]) / l, ny = (b[0] - a[0]) / l; let lo = 99, hi = -99, run = 0; // scan across the hose
  for (let t = -16; t <= 16; t += .5) if (blue(x * k + nx * t, y * k + ny * t)) { run++; lo = Math.min(lo, t); hi = Math.max(hi, t); }
  const ok = run > 8 && hi - lo < 34, c = ok ? (lo + hi) / 2 : 0, w = ok ? hi - lo : 0, px = (x * k + nx * c) * W / pic.w, py = (y * k + ny * c) * H / pic.h, p = world(px, py), d = p.distanceTo(eye); return { p, px, py, r: w * W / pic.w / fx * d / 2, ok }; }));
// the front right hose leaves the column in front of the lead's shoe, so its first stretch is held forward along the same lines of sight
[.08, .07, .04, .01, -.02, -.02].forEach((z, i) => { const q = hoses[1][i], d = ray(q.px, q.py); q.held = d.clone().multiplyScalar((z - eye.z) / d.z).add(eye); });
for (const h of hoses) { const m = h.filter(q => q.ok).map(q => q.r).sort((a, b) => a - b)[h.filter(q => q.ok).length >> 1] ?? .03; h.r = Math.max(.026, Math.min(.036, m)); h.forEach(q => { q.p.add(q.p.clone().sub(eye).normalize().multiplyScalar(h.r)); if (q.p.y < h.r + .035) { const d = ray(q.px, q.py); q.p.copy(d.clone().multiplyScalar((h.r - eye.y) / d.y).add(eye)); } if (q.held) q.p.copy(q.held); }); console.log(`hose: ${h.filter(q => q.ok).length} of ${h.length} points found, radius ${h.r.toFixed(3)} m`); }

/* object depth */
const D = new Uint16Array(W * H); let n = 0; for (let i = 0; i < W * H; i++) if (mask[i]) { D[i] = Math.round(Z[i] * 1000); n++; }
await writeFile(path.join(OUT, 'depth.bin'), Buffer.from(D.buffer));
await writeFile(path.join(SITE, 'src/room.json'), JSON.stringify({ eye: eye.toArray(), quaternion: Q.toArray(), fx, fy, cx, cy, width: W, height: H, planes, hoses: hoses.map(h => ({ r: +h.r.toFixed(4), points: h.map(q => q.p.toArray().map(t => +t.toFixed(3))) })) }, null, 2) + '\n');
if (process.argv[2]) await save(process.argv[2], W, H, (x, y) => { const i = y * W + x, [a, b] = [Math.floor((x + .5) * pic.w / W), Math.floor((y + .5) * pic.h / H)], p = at(pic.d, pic.w)(a, b); return mask[i] ? [p[0] * .45, p[1] * .45 + 90 * (Z[i] % .5), Math.min(255, p[2] * .45 + 130)] : p; });
await rm(tmp); console.log(`objects: ${n} pixels, ${(n / W / H * 100).toFixed(1)}% of the picture`);
