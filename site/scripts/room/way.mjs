// Works out where along the camera's flight the room has to be photographed, and how wide, and writes that into views.json as "way".
//   node scripts/room/way.mjs            then pictures.py, towebp.py
// Between two of these spots the site blends their two pictures, so whatever is in view was photographed from right next to where the camera is.
import * as THREE from 'three';
import fs from 'node:fs';
const here = new URL('.', import.meta.url), file = new URL('views.json', here), J = JSON.parse(fs.readFileSync(file)), config = JSON.parse(fs.readFileSync(new URL('../../src/config.json', here)));
const V = a => new THREE.Vector3(...a), { seat } = config, wide = J.views[0], step = THREE.MathUtils.smootherstep, mix = THREE.MathUtils.lerp;
const path = new THREE.CatmullRomCurve3([V(wide.position), ...config.around.map(V), V(seat.position)], false, 'centripetal'); path.arcLengthDivisions = 400;
const L = path.getLength(), wideT = V(wide.target), himT = V(config.him), seatT = V(seat.target);
// the camera of src/main.js at e, for a window of this shape
function shot(e, a) {
  const at = path.getPointAt(e), T = wideT.clone().lerp(himT, step(e, 0, .35)).lerp(seatT, step(e, .5, .97)), M = new THREE.Matrix4().lookAt(at, T, new THREE.Vector3(0, 1, 0)), narrow = a < 1;
  const tall = (wide.t - wide.b) / 2, across = (wide.r - wide.l) / 2, h0 = (narrow ? Math.max(tall, .26 / a) : Math.min(tall, across / a)) * .985, h1 = Math.tan(THREE.MathUtils.degToRad((narrow ? seat.phoneFov : seat.fov) / 2)), h = mix(h0, h1, step(e, .1, 1)), w = h * a;
  return { at, T, M, cx: mix((wide.l + wide.r) / 2, 0, e), cy: mix((wide.t + wide.b) / 2, -.06 * h, e), w, h };
}
const metres = config.way, spots = metres.map(m => Math.min(1, m / L)), round = n => +n.toFixed(4), out = [];
spots.forEach((e, i) => {
  const me = shot(e, 1.6), back = me.M.clone().invert(), lo = [9, 9], hi = [-9, -9], from = i ? (spots[i - 1] + e) / 2 : e * .5, to = i < spots.length - 1 ? (e + spots[i + 1]) / 2 : 1;
  for (let k = 0; k <= 12; k++) for (const a of [.46, .75, 1.33, 1.6, 2]) { const s = shot(mix(from, to, k / 12), a); for (const x of [-1, 0, 1]) for (const y of [-1, 0, 1]) { const d = new THREE.Vector3(s.cx + x * s.w, s.cy + y * s.h, -1).transformDirection(s.M).transformDirection(back); if (d.z > -.2) continue; const p = [d.x / -d.z, d.y / -d.z]; for (const q of [0, 1]) { lo[q] = Math.min(lo[q], p[q]); hi[q] = Math.max(hi[q], p[q]); } } }
  const last = i === spots.length - 1, lim = (v, m) => Math.max(-m, Math.min(m, v)), l = lim(lo[0] * 1.06, 1.9), r = lim(hi[0] * 1.06, 1.9), t = lim(hi[1] * 1.05, 1.1), b = lim(lo[1] * 1.05, 1.2), px = 500, dir = me.T.clone().sub(me.at).normalize();
  // his own view: people look around in it, and on a phone the card tips it up as far as the ceiling, so it gets more room than the flight alone asks for
  if (last) { out.push({ name: 'seat', e: round(e), position: me.at.toArray().map(round), target: me.at.clone().add(dir.multiplyScalar(2)).toArray().map(round), l: -1.32, r: 1.4, t: 1.1, b: -1, size: [2176, 1680], samples: 40 }); return; }
  out.push({ name: 'way' + (i + 1), e: round(e), position: me.at.toArray().map(round), target: me.at.clone().add(dir.multiplyScalar(2)).toArray().map(round), l: round(l), r: round(r), t: round(t), b: round(b), size: [Math.round((r - l) * px / 2) * 2, Math.round((t - b) * px / 2) * 2], samples: 40 });
});
console.log('the flight is', L.toFixed(2), 'm long'); for (const o of out) console.log(o.name.padEnd(6), 'e', String(o.e).padEnd(7), 'at', o.position.map(n => n.toFixed(2)).join(' '), ' edges', [o.l, o.r, o.t, o.b].map(n => n.toFixed(2)).join(' '), ' ', o.size.join('x'), (o.size[0] * o.size[1] / 1e6).toFixed(2), 'MP');
console.log('all', (out.reduce((s, o) => s + o.size[0] * o.size[1], 0) / 1e6).toFixed(1), 'MP');
if (process.argv.includes('write')) { J.way = out; fs.writeFileSync(file, '{\n  "note": ' + JSON.stringify(J.note) + ',\n  "views": [\n' + J.views.map(v => '    ' + JSON.stringify(v)).join(',\n') + '\n  ],\n  "way": [\n' + out.map(v => '    ' + JSON.stringify(v)).join(',\n') + '\n  ],\n  "empty": ' + JSON.stringify(J.empty) + '\n}\n'); console.log('written'); }
