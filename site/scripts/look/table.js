// table.js   The table and what stands on it, from any side: tiles([{p:[x,y,z],t:[x,y,z],f:30}],{cols:2}) gives a canvas. p: where from, t: where to, f: how wide the lens is
// clear(): does he ever touch the gear with a hand, an arm or his head? Goes through everything he does and gives the nearest he comes to each thing, in centimetres
import * as THREE from 'three';
export function tiles(views, { cols = 2, W = 640, H = 400, q = 1.5 } = {}) {
  const r = __room, el = r.R.domElement, c = document.createElement('canvas'), g = c.getContext('2d'); c.width = W * cols * q; c.height = Math.ceil(views.length / cols) * H * q;
  views.forEach((v, i) => { const cam = new THREE.PerspectiveCamera(v.f || 30, el.width / el.height, .02, 60); cam.position.set(...v.p); cam.lookAt(...v.t); cam.updateMatrixWorld(true); r.R.render(r.scene, cam); const w = Math.min(el.width, el.height * W / H), h = w * H / W; g.drawImage(el, (el.width - w) / 2, (el.height - h) / 2, w, h, (i % cols) * W * q, Math.floor(i / cols) * H * q, W * q, H * q); }); return c; }
const BOX = { sampler: [-.585, -.262, .99, 1.072, -.168, .105], recorder: [.186, .536, .99, 1.072, -.168, .105] };
export function clear() {
  const him = __room.people.him, near = {}, P = new THREE.Vector3(), b = him.body.b, names = Object.keys(b).filter(n => /^(hand|fore|index|middle|ring|pinky|thumb|head)/.test(n)), was = [him.trip, him.wait];
  const put = (thing, d, what) => { if (!(near[thing]?.[0] < d)) near[thing] = [+(d * 100).toFixed(1) / 100, ...what]; };
  for (const [name, clip] of Object.entries({ ...him.clips, up: him.up })) for (let t = 0; t < clip.long; t += .06) { him.trip = { clip, t, pace: .0001 }; him.update(1e-4, t, { on: 0, level: 0, playing: false, ear: {}, bpm: 100, swing: 0, beats: 0, note: () => -1, root: () => 0 }, false, __room.people.crew, __room.cam); him.group.updateMatrixWorld(true);
    for (const n of names) { b[n].getWorldPosition(P); for (const [k, [x0, x1, y0, y1, z0, z1]] of Object.entries(BOX)) put(k, Math.hypot(Math.max(x0 - P.x, P.x - x1, 0), Math.max(y0 - P.y, P.y - y1, 0), Math.max(z0 - P.z, P.z - z1, 0)), [n, name, +t.toFixed(1)]); } }
  [him.trip, him.wait] = was; return near; }
