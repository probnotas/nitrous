// Free, local. Levels the posed room, places the new cameras, and writes
//   atlas/level.json    how the Atlas world maps to a level, desk-centred, metric world
//   atlas/cameras.json  the target cameras for "atlas.mjs views"
//   atlas/downloads/plan.png  what is already known from each camera (grey = Atlas must invent it)
import { readFile, writeFile } from 'node:fs/promises';
import { execFileSync } from 'node:child_process';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import * as THREE from 'three';
import { readDepth, toWorld } from './geometry.mjs';

const DIR = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', 'atlas'), DL = path.join(DIR, 'downloads');
const V = (x, y, z) => new THREE.Vector3(x, y, z), r3 = v => +v.toFixed(3);
const cam0 = JSON.parse(await readFile(path.join(DIR, 'state.json'))).jobs.pose.response.frames[0].camera;
const depth = await readDepth(path.join(DL, 'pose-00.exr'));
execFileSync('sips', ['-s', 'format', 'bmp', path.join(DL, 'pose-00.png'), '--out', path.join(DL, 'pose.bmp')], { stdio: 'ignore' });
const bmp = await readFile(path.join(DL, 'pose.bmp')), off = bmp.readUInt32LE(10), bw = bmp.readInt32LE(18), bh = bmp.readInt32LE(22), bpp = bmp.readUInt16LE(28) / 8, row = Math.ceil(bw * bpp / 4) * 4;
const rgb = (x, y) => { const o = off + (bh < 0 ? y : bh - 1 - y) * row + x * bpp; return [bmp[o + 2], bmp[o + 1], bmp[o]]; };

const pts = [];
for (let y = 0; y < depth.h; y += 2) for (let x = 0; x < depth.w; x += 2) { const d = depth.at(x, y); if (d > 0 && Number.isFinite(d)) pts.push({ p: toWorld(cam0, x, y, d), c: rgb(x, y), y }); }

/* floor plane: seeded random search over low points, then a least-squares y = a + bx + cz */
let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const low = pts.filter(q => q.y > 420 && q.p.y < .6).map(q => q.p); let best = [];
for (let i = 0; i < 300; i++) {
  const [a, b, c] = [0, 0, 0].map(() => low[Math.floor(rnd() * low.length)]), n = b.clone().sub(a).cross(c.clone().sub(a)).normalize();
  if (Math.abs(n.y) < .95) continue; const s = low.filter((_, k) => k % 7 === 0).filter(p => Math.abs(p.clone().sub(a).dot(n)) < .015); if (s.length > best.length) best = s;
}
const m = new THREE.Matrix3().set(0, 0, 0, 0, 0, 0, 0, 0, 0), e = m.elements; let sy = V(0, 0, 0);
for (const p of best) { const v = [1, p.x, p.z]; for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) e[j * 3 + i] += v[i] * v[j]; sy.add(V(p.y, p.x * p.y, p.z * p.y)); }
const [a, b, c] = sy.applyMatrix3(m.invert()).toArray(), up = V(-b, 1, -c).normalize(), level = new THREE.Quaternion().setFromUnitVectors(up, V(0, 1, 0));
const floorY = V(0, a, 0).applyQuaternion(level).y;
const flat = p => p.clone().applyQuaternion(level).sub(V(0, floorY, 0));

/* desk top: the flat patch in the middle of the picture */
const top = []; for (let y = 386; y < 398; y++) for (let x = 500; x < 780; x += 4) top.push(flat(toWorld(cam0, x, y, depth.at(x, y))));
const med = (l, k) => l.map(p => p[k]).sort((x, y) => x - y)[l.length >> 1], deskTop = med(top, 'y');
const edge = []; for (let x = 460; x < 820; x += 4) edge.push(flat(toWorld(cam0, x, 412, depth.at(x, 412))));
const back = []; for (let x = 500; x < 780; x += 4) back.push(flat(toWorld(cam0, x, 382, depth.at(x, 382))));
const front = med(edge, 'z'), rear = med(back, 'z'), cx = (Math.min(...edge.map(p => p.x)) + Math.max(...edge.map(p => p.x))) / 2, cz = (front + rear) / 2;
const O = V(cx, floorY, cz); // desk centre on the floor, in levelled Atlas units
const toDesk = p => p.clone().applyQuaternion(level).sub(O), inv = level.clone().invert(), toAtlas = p => p.clone().add(O).applyQuaternion(inv);
const metres = .74 / deskTop, eye = toDesk(V(...cam0.extrinsics.position));
console.log(`floor tilt ${r3(THREE.MathUtils.radToDeg(up.angleTo(V(0, 1, 0))))} deg, ${best.length} floor samples; desk top ${r3(deskTop)} units -> scale ${r3(metres)}; desk depth ${r3(front - rear)}; room.png camera, desk-centred: ${eye.toArray().map(r3)}`);
await writeFile(path.join(DIR, 'level.json'), JSON.stringify({ quaternion: level.toArray(), origin: O.toArray(), scale: metres, roomCamera: { position: eye.clone().multiplyScalar(metres).toArray(), fovY: THREE.MathUtils.radToDeg(2 * Math.atan(cam0.intrinsics.height / 2 / cam0.intrinsics.fy)) } }, null, 2) + '\n');

/* cameras: [name, position, look at], desk-centred Atlas units, +z towards the room.png camera */
const plan = [
  ['left 30', [-1.83, 1.15, 3.16], [0, .8, -.6]],
  ['right 30', [1.83, 1.15, 3.16], [0, .8, -.6]],
  ['left 60', [-2.55, 1.35, 1.45], [.5, .7, -.7]],
  ['right 60', [2.55, 1.35, 1.45], [-.5, .7, -.7]],
  ['pulled back', [0, 1.35, 5.1], [0, .95, 0]],
  ['high front', [0, 2.5, 2.7], [0, .5, -.6]],
  ['desk close', [-.55, 1.35, 1.35], [.05, .72, -.1]],
  ['over shoulder', [.54, 1.54, -.57], [-.06, .75, .1]],
  ['behind desk left', [-.4, 1.8, -1.9], [.1, .35, .5]],
  ['desk from the right', [1.6, 1.5, -.35], [-.4, .55, .15]],
  ['tape + patch', [.35, 1.35, -1.55], [-2.2, .9, -3.4]],
  ['press + table', [-.35, 1.35, -1.55], [2.4, .9, -2.6]],
];
const F = 800, W = 1280, H = 720, P = pts.map(q => ({ p: toDesk(q.p), c: q.c })), helper = new THREE.PerspectiveCamera();
const views = plan.map(([name, pos, look]) => { helper.position.set(...pos); helper.lookAt(...look); helper.updateMatrixWorld(); return { name, pos: V(...pos), q: helper.quaternion.clone() }; });
await writeFile(path.join(DIR, 'cameras.json'), JSON.stringify(views.map(v => ({
  extrinsics: { position: toAtlas(v.pos).toArray(), quaternion: inv.clone().multiply(v.q).normalize().toArray(), coordinateSystem: 'rub' },
  intrinsics: { width: W, height: H, fx: F, fy: F, cx: W / 2, cy: H / 2 } })), null, 1) + '\n');

/* preview sheet, 4 x 3 */
const tw = 400, th = 225, k = tw / W, sheet = Buffer.alloc(54 + tw * 4 * th * 3 * 3, 150); sheet.write('BM'); sheet.writeUInt32LE(sheet.length, 2); sheet.writeUInt32LE(0, 6); sheet.writeUInt32LE(54, 10); sheet.writeUInt32LE(40, 14); sheet.writeInt32LE(tw * 4, 18); sheet.writeInt32LE(-th * 3, 22); sheet.writeUInt16LE(1, 26); sheet.writeUInt16LE(24, 28); sheet.fill(0, 30, 54);
views.forEach((v, n) => {
  const z = new Float32Array(tw * th).fill(1e9), iq = v.q.clone().invert(), t = V(0, 0, 0); let near = 1e9;
  for (const { p, c } of P) {
    t.copy(p).sub(v.pos); near = Math.min(near, t.length()); t.applyQuaternion(iq); if (t.z > -.05) continue;
    const s = Math.max(1, Math.round(F * k * .009 * -t.z / -t.z)), X = Math.floor((F * t.x / -t.z + W / 2) * k), Y = Math.floor((-F * t.y / -t.z + H / 2) * k);
    for (let j = 0; j < s; j++) for (let i = 0; i < s; i++) { const x = X + i, y = Y + j; if (x < 0 || y < 0 || x >= tw || y >= th || z[y * tw + x] < -t.z) continue; z[y * tw + x] = -t.z; const o = 54 + (((n >> 2) * th + y) * tw * 4 + (n % 4) * tw + x) * 3; sheet[o] = c[2]; sheet[o + 1] = c[1]; sheet[o + 2] = c[0]; }
  }
  console.log(`${String(n).padStart(2)} ${v.name.padEnd(18)} nearest surface ${r3(near)}  already seen ${Math.round(z.filter(d => d < 1e9).length / z.length * 100)}%`);
});
await writeFile(path.join(DL, 'plan.bmp'), sheet); execFileSync('sips', ['-s', 'format', 'png', path.join(DL, 'plan.bmp'), '--out', path.join(DL, 'plan.png')], { stdio: 'ignore' });
