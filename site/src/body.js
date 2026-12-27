// One person: a body in what it wears (cloth.js), and the ways to move it.
// Everything is in metres. A person at rest faces +z, with the left hand at +x.
import * as THREE from 'three';
import { clone } from 'three/addons/utils/SkeletonUtils.js';
import { LIGHT, lamps } from './light.js';
import { wear } from './bare.js';
import { Arm } from './arm.js';
import { HIDDEN, SUIT, visor, weave } from './cloth.js';
export const V = (...a) => new THREE.Vector3(...a), Q = () => new THREE.Quaternion(), X = V(1, 0, 0), Y = V(0, 1, 0), Z = V(0, 0, 1);
export const FINGERS = ['index', 'middle', 'ring', 'pinky'], THUMB = .45;   // THUMB: how much its middle joint bends along with the last one
export const { smoothstep, clamp, lerp } = THREE.MathUtils, ease = x => { x = clamp(x, 0, 1); return x * x * (3 - 2 * x); }, wrap = a => a - Math.PI * 2 * Math.round(a / (Math.PI * 2)), any = a => a[Math.floor(Math.random() * a.length)];
// smooth, never-repeating wobble between -1 and 1
export const wob = (t, s) => (Math.sin(t + s * 1.7) + Math.sin(t * .618 + s * 4.1) * .7 + Math.sin(t * .37 + s * 2.3) * .5) / 2.2;
const q1 = Q(), q2 = Q(), v1 = V(), eu = new THREE.Euler(0, 0, 0, 'YXZ');

// what somebody wears, lit by the lamps as they stand now (cloth.js), with three ways to leave. uFade: the whole person. uInto: the head, and whatever is right in front of the lens, as the camera moves in behind his eyes.
// uKeep: only this share of the grains. film: their pictures. paint is the colour, relief the small shapes and how shiny it is, shade how much light gets into the folds
export function dressed(film, tint = '#fff') {
  const u = { uFade: { value: 1 }, uInto: { value: 0 }, uKeep: { value: 1 }, uPaint: { value: film.paint }, uRelief: { value: film.relief }, uFold: { value: film.shade }, uWeave: { value: weave() }, uPlastic: { value: film.plastic ? 1 : 0 }, uLimb: { value: LIMBS.map(() => new THREE.Vector4()) }, uEnd: { value: LIMBS.map(() => V()) }, uUp: turned }, m = new THREE.MeshBasicMaterial({ map: film.paint, color: tint, toneMapped: false, side: THREE.DoubleSide, transparent: true, forceSinglePass: true }); m.userData.u = u;
  m.customProgramCacheKey = () => 'dressed';
  m.onBeforeCompile = s => { Object.assign(s.uniforms, u, lamps);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float head; varying float vHead; varying vec3 vAt, vFace;\nvarying mat3 vTurn; varying float vTall; varying vec3 vFree;\n' + HIDDEN).replace('#include <project_vertex>', '#include <project_vertex>\nvHead=head; vAt=(modelMatrix*vec4(transformed,1.)).xyz;\n#ifdef USE_SKINNING\nvFace=mat3(modelMatrix)*objectNormal;\n#else\nvFace=mat3(modelMatrix)*normal;\n#endif\nvTall=position.y;\n#ifdef USE_SKINNING\nvTurn=mat3(modelMatrix)*mat3(skinMatrix);\n#else\nvTurn=mat3(modelMatrix);\n#endif\nvFree=hidden(vAt*vec3(1.,uUp,1.),normalize(vFace)*vec3(1.,uUp,1.));\n');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uFade,uInto,uKeep; varying float vHead; varying vec3 vAt, vFace;\n' + LIGHT + SUIT).replace('#include <map_fragment>', '').replace('#include <alphatest_fragment>', `#include <alphatest_fragment>
      float grain=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))); if(grain>=uKeep) discard;
      if(uInto>0.){ float keep=(1.-uInto*smoothstep(mix(.05,.012,uInto),mix(.4,.04,uInto),vHead))*smoothstep(mix(.09,.12,uInto),mix(.22,.14,uInto),distance(cameraPosition,vAt)); if(keep<=grain) discard; } diffuseColor.a*=uFade;
      diffuseColor.rgb=worn(vMapUv,vAt,diffuse); diffuseColor.rgb=gentle(uUnder.x<=0.&&uShow>0.?air(diffuseColor.rgb,vAt,grain):diffuseColor.rgb);`); };
  return m;
}
// Which way each point faces, smoothly. The files don't bring it along, so it is worked out here; points that were split for the picture count as one
export function rounded(g) {
  g.computeVertexNormals(); const p = g.attributes.position, n = g.attributes.normal, at = new Map(), k = new Int32Array(p.count); for (let i = 0; i < p.count; i++) { const s = Math.round(p.getX(i) * 4096) + ',' + Math.round(p.getY(i) * 4096) + ',' + Math.round(p.getZ(i) * 4096); let j = at.get(s); if (j === undefined) at.set(s, j = i); k[i] = j; }
  const a = new Float32Array(p.count * 3); for (let i = 0; i < p.count; i++) { const j = k[i] * 3; a[j] += n.getX(i); a[j + 1] += n.getY(i); a[j + 2] += n.getZ(i); } for (let i = 0; i < p.count; i++) { const j = k[i] * 3, l = Math.hypot(a[j], a[j + 1], a[j + 2]) || 1; n.setXYZ(i, a[j] / l, a[j + 1] / l, a[j + 2] / l); } return g; }
// The crew's overalls hang in folds: how far each point of them moved for that, in steps of 0.3 mm (people/build/drape.py). The same for points that share a spot, so nothing comes apart. Gives what is left for the next shape
export function draped(g, steps) { const p = g.attributes.position, n = p.count * 3; if (steps.length < n) return steps; for (let i = 0; i < p.count; i++) p.setXYZ(i, p.getX(i) + steps[i * 3] * .0003, p.getY(i) + steps[i * 3 + 1] * .0003, p.getZ(i) + steps[i * 3 + 2] * .0003); p.needsUpdate = true; return steps.subarray(n); }
// how much of each point follows the bones whose name fits
export function share(o, name) { const g = o.geometry, i = g.attributes.skinIndex, w = g.attributes.skinWeight, on = o.skeleton.bones.map(b => name.test(b.name)), a = new Float32Array(i.count); for (let k = 0; k < i.count; k++) for (let c = 0; c < 4; c++) if (on[i.getComponent(k, c)]) a[k] += w.getComponent(k, c); return a; }
// Only depth, a hair farther back than the real thing, so that no machine's rounding can hide it
const claim = new THREE.MeshBasicMaterial({ side: THREE.DoubleSide, colorWrite: false, transparent: true, forceSinglePass: true, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1 });
// The light copy of a body (8 thousand triangles, the full one has up to 70) makes its shadow and its reflection. In the normal picture it leaves no trace, unless its person is so small there that it stands in for the full one; for the reflection it puts on its real colours.
// Layer 0 is the picture, layer 1 is everything the reflection and the motion blur need.
export const unseen = new THREE.MeshBasicMaterial({ side: THREE.DoubleSide, colorWrite: false, depthWrite: false }), lights = [];
export function lighten(o, mat) { o.material = unseen; o.userData.colours = mat; o.castShadow = true; o.frustumCulled = false; o.layers.enable(1); lights.push(o); return o; }
const turned = { value: 1 }; export const mirrored = on => { turned.value = on ? -1 : 1; for (const o of lights) o.material = on || o.userData.stands ? o.userData.colours : unseen; };

// Arms, legs, head and body as thick lines: they keep the light off each other (cloth.js). From which bone to which, and how thick. up: how far the line goes on past its end
const LIMBS = [['neck', 'head', .100, .11], ['spine1', 'spine3', .135], ['armL', 'foreL', .060], ['foreL', 'handL', .050], ['armR', 'foreR', .060], ['foreR', 'handR', .050], ['legL', 'shinL', .086], ['legR', 'shinR', .086], ['shinL', 'footL', .062], ['shinR', 'footR', .062]];
export class Person {
  constructor(name, [gltf, film, hands, gloves], bones, tint) {
    this.name = name; this.root = clone(gltf.scene); this.group = new THREE.Group(); this.group.name = name; this.group.add(this.root); this.b = {}; this.mat = dressed(film, tint); this.visor = visor(); this.ghosts = []; this.meshes = []; this.helmet = film.plastic;
    this.root.traverse(o => { if (o.isBone) this.b[o.name.replace(/[.\s]/g, '')] = o; if (o.isMesh) this.meshes.push(o); });
    for (const o of this.meshes) {
      o.frustumCulled = false;
      if (/visor/i.test(o.name) || /visor/i.test(o.material.name)) { o.material = this.visor.tint; o.renderOrder = 7; const s = new THREE.SkinnedMesh(o.geometry, this.visor.shine); s.bind(o.skeleton, o.bindMatrix); s.frustumCulled = false; s.renderOrder = 8; o.add(s); continue; }
      o.onBeforeRender = () => this.limbs(); o.renderOrder = 6; if (/_low$/.test(o.name)) this.low = lighten(o, this.mat); else { o.material = this.mat; o.layers.enable(2); this.full = o; }
      // A person first claims their place in depth. So you never see through an arm into the body while they fade, and the light is only worked out for what shows, not for every layer behind it: half the work
      const g = new THREE.SkinnedMesh(o.geometry, claim); g.bind(o.skeleton, o.bindMatrix); g.frustumCulled = false; g.renderOrder = 5; g.visible = false; o.add(g); this.ghosts.push(g);
    }
    if (hands) wear(this, hands, this.mat.userData.u, gloves && tint); this.group.updateMatrixWorld(true);
    this.back = this.group.matrixWorld.clone().invert(); this.rest = {}; const gq = this.group.getWorldQuaternion(Q()).invert();
    for (const [n, o] of Object.entries(this.b)) { const w = gq.clone().multiply(o.getWorldQuaternion(Q())), pw = gq.clone().multiply(o.parent.getWorldQuaternion(Q())); this.rest[n] = { l: o.quaternion.clone(), at: o.position.clone(), w, wi: w.clone().invert(), pi: pw.clone().invert(), pw, p: this.at(o) }; }
    this.len = {}; for (const s of ['L', 'R']) for (const [a, b, c] of [['arm', 'fore', 'hand'], ['leg', 'shin', 'foot']]) { const [p, q, r] = [a, b, c].map(n => this.rest[n + s].p); this.len[a + s] = [p.distanceTo(q), q.distanceTo(r)]; }
    this.bones = bones.map(n => this.b[n]); this.names = bones; const h = this.b.hips.parent; this.hipQ = h.getWorldQuaternion(Q()).invert(); this.hipM = h.matrixWorld.clone().invert(); this.size = 1; this.alpha = 1; this.small = false;   // small: the light copy stands in for them. three.js only leaves out what is really false, not what is undefined
  }
  fade(v) { this.alpha = v; this.group.visible = v > .003; this.mat.userData.u.uFade.value = v; this.visor.opacity = v; this.claims(); this.shadow(v > .5); }
  // not while parts of them are left out: there is nothing there to hide what is behind it
  claims() { const u = this.mat.userData.u, on = this.alpha < 1 || u.uInto.value <= 0 && u.uKeep.value >= 1; for (const g of this.ghosts) g.visible = on && (g.parent !== this.low || this.small); }
  // how tall they are in the picture, in dots. When that is little the light copy stands in: every triangle of the full one would be smaller than a dot, and each dot would be painted four times over. high: how many dots the picture is high
  sized(cam, high) { if (!this.low || !this.group.visible) return; const far = v1.setFromMatrixPosition(this.b.spine1.matrixWorld).distanceTo(cam.position), px = .9 * cam.projectionMatrix.elements[5] * high / Math.max(far, .1), on = px < (this.helmet ? 600 : 300) * (this.small ? 1.06 : 1); if (on === this.small) return; this.small = on; this.full.visible = !on; this.low.userData.stands = on; this.low.material = on ? this.mat : unseen; this.claims(); }
  shadow(on) { if (this.low) this.low.castShadow = on; for (const s in this.bare) this.bare[s].castShadow = on; }
  // once everybody has moved: where the parts of them are that keep the light off each other
  limbs() { const { uLimb: a, uEnd: b } = this.mat.userData.u; if (a && this.group.visible) LIMBS.forEach(([p, q, r, up = 0], i) => { v1.setFromMatrixPosition(this.b[p].matrixWorld); a.value[i].set(v1.x, v1.y * turned.value, v1.z, i || !this.helmet ? r : .135); const e = b.value[i].setFromMatrixPosition(this.b[q].matrixWorld).sub(v1); e.y *= turned.value; if (up) e.multiplyScalar(1 + up / Math.max(e.length(), .01)); }); }
  get dim() { return this.alpha < 1 || this.mat.userData.u.uKeep.value < 1; }
  // what doesn't count when the lens measures how far away everything is: the light copy of somebody who is there in full (their outlines differ a little), or somebody who is hardly there
  get uncounted() { return this.alpha < .5 ? [this.group] : this.small ? [] : [this.low]; }
  into(v) { this.mat.userData.u.uInto.value = v; this.claims(); }
  // only a share of the grains
  part(v) { this.group.visible = v > .003; this.mat.userData.u.uKeep.value = v; this.claims(); this.shadow(v > .5); }
  // how much of the light where they stand most of the time
  atDesk(v) { this.mat.userData.u.uDesk.value = v; }
  at(o) { return o.getWorldPosition(V()).applyMatrix4(this.back); }
  // take the pose of one recorded moment. w: how much of it, the rest stays as it was
  put(s, w = 1, dx = 0, dy = 0, dz = 0) {
    for (let j = 0; j < this.bones.length; j++) { q1.fromArray(s, j * 4); if (!j) q1.premultiply(this.hipQ); w < 1 ? this.bones[j].quaternion.slerp(q1, w) : this.bones[j].quaternion.copy(q1); }
    v1.set(s[88] + dx, s[89] * this.size + dy, s[90] + dz).applyMatrix4(this.hipM); w < 1 ? this.b.hips.position.lerp(v1, w) : this.b.hips.position.copy(v1); this.b.hips.scale.setScalar(this.size);
  }
  // a little extra turn on top of whatever the bone is doing: x nods forward, y looks left, z tips sideways
  lean(n, x, y = 0, z = 0) { const r = this.rest[n]; this.b[n].quaternion.multiply(q1.copy(r.wi).multiply(q2.setFromEuler(eu.set(x, y, z))).multiply(r.w)); }
  // bend the fingers. shut: how far they close up next to each other, from spread as they were made (0) to side by side (1). w: how much of it
  curl(s, k, shut = 0, w = 1) { for (const f of FINGERS) for (const i of [1, 2, 3]) { const n = f + i + s, o = this.b[n]; if (!o) continue; q2.copy(this.rest[n].l); if (shut && i === 1) q2.multiply(q1.setFromAxisAngle(Z, shut * this.away(f, s))); q2.multiply(q1.setFromAxisAngle(X, -(typeof k === 'function' ? k(f, i) : k))); w < 1 ? o.quaternion.slerp(q2, w) : o.quaternion.copy(q2); } }
  // turn a hand about its own length, outwards. The forearm does part of it, as a real one does
  twist(s, a) { if (s === 'L') a = -a; this.b['fore' + s].quaternion.multiply(q1.setFromAxisAngle(Y, a * .4)); this.b['hand' + s].quaternion.multiply(q1.setFromAxisAngle(Y, a * .6)); }
  // which way the body faces, for the light on the hands: it comes from the room, however somebody turns
  face() { const f = v1.set(0, 0, 1).applyQuaternion(this.worldQ(this.b.hips).multiply(this.rest.hips.wi)), l = Math.hypot(f.x, f.z) || 1; this.mat.userData.u.uTurn?.value.set(f.z / l, f.x / l); }
  // a: how far the thumb comes down to the palm, b: how far it bends, z: how close it lies to the index finger
  thumb(s, [a, b, z], w = 1) { const k = s === 'L' ? 1 : -1; [[a, z * k], [b * THUMB, 0], [b, 0]].forEach(([x, y], i) => { const n = 'thumb' + (i + 1) + s, o = this.b[n]; if (!o) return; q2.copy(this.rest[n].l).multiply(q1.setFromAxisAngle(Z, y)).multiply(q1.setFromAxisAngle(X, -x)); w < 1 ? o.quaternion.slerp(q2, w) : o.quaternion.copy(q2); }); }
  // how far a finger stands away from the middle one at rest
  away(f, s) { const n = f + s; if (this.apart?.[n] === undefined) { const l = this.rest[f + '1' + s].l, d = V(0, 1, 0).applyQuaternion(this.rest['middle1' + s].l).applyQuaternion(l.clone().invert()); (this.apart ||= {})[n] = f === 'middle' ? 0 : Math.atan2(-d.x, d.y); } return this.apart[n]; }
  gq() { return this.group.getWorldQuaternion(Q()); }
  setWorld(o, q) { const p = o.parent.getWorldQuaternion(Q()).invert(); o.quaternion.copy(p.multiply(this.gq().multiply(q))); o.updateMatrixWorld(true); }
  worldQ(o) { return this.gq().invert().multiply(o.getWorldQuaternion(Q())); }
  // put a wrist at a spot and turn the hand to q; the elbow goes where an arm likes to have it. dt: since the last time. Without it, it is there at once
  get arms() { return this.arms_ ||= { L: new Arm(this, 'L'), R: new Arm(this, 'R') }; }
  grab(s, spot, q, dt) { this.arms[s].reach(spot, q, dt); }
  // a foot stands on its spot, and the knee bends to the front, over the toes, never out to the side
  plant(s, spot, q) {
    const k = s === 'L' ? 1 : -1, r = this.rest, [ra, rf, rh] = ['leg', 'shin', 'foot'].map(n => r[n + s]), [la, lb] = this.len['leg' + s].map(l => l * this.size), side = (w, n) => { const l = v1.copy(X).applyQuaternion(q1.copy(w).multiply(r[n].wi)); return Math.atan2(-l.z, l.x); };
    const toes = Math.atan2(r['toe' + s].p.x - rh.p.x, r['toe' + s].p.z - rh.p.z) - k * .122, h = side(this.worldQ(this.b.hips), 'hips'), U = Q().setFromAxisAngle(Y, h + clamp(wrap(side(q, 'foot' + s) + toes - h), -1.1, 1.1) * .55 + k * .035);
    const S = this.at(this.b['leg' + s]), d = spot.clone().sub(S), D = Math.min(d.length(), (la + lb) * .998), p = V(0, -.35, 1).applyQuaternion(U); d.normalize(); p.addScaledVector(d, -p.dot(d)).normalize();
    const x = (la * la - lb * lb + D * D) / (2 * D), knee = d.clone().multiplyScalar(x).addScaledVector(p, Math.sqrt(Math.max(la * la - x * x, 0))), low = d.multiplyScalar(D).sub(knee);
    const a = Q().setFromUnitVectors(rf.p.clone().sub(ra.p).applyQuaternion(U).normalize(), knee.normalize()), b = Q().setFromUnitVectors(rh.p.clone().sub(rf.p).applyQuaternion(U).applyQuaternion(a).normalize(), low.normalize()).multiply(a);
    this.setWorld(this.b['leg' + s], a.multiply(U).multiply(ra.w)); this.setWorld(this.b['shin' + s], b.multiply(U).multiply(rf.w)); this.setWorld(this.b['foot' + s], q);
  }
  // turn the head towards a spot, as far as a neck goes
  watch(spot, w) {
    if (w <= .001) return; const h = this.at(this.b.head), f = V(0, 0, 1).applyQuaternion(this.worldQ(this.b.head).multiply(this.rest.head.wi)), c = V(0, 0, 1).applyQuaternion(this.worldQ(this.b.spine3).multiply(this.rest.spine3.wi)), d = v1.copy(spot).sub(h), body = Math.atan2(c.x, c.z), off = wrap(Math.atan2(d.x, d.z) - body), behind = 1 - smoothstep(Math.abs(off), 1.7, 2.5);
    const y = wrap(body + clamp(off, -1.25, 1.25) - Math.atan2(f.x, f.z)) * w * behind, x = clamp(Math.asin(clamp(f.y, -1, 1)) - Math.atan2(d.y, Math.hypot(d.x, d.z)), -.7, .7) * w * behind; this.lean('neck', x * .4, y * .45); this.lean('head', x * .6, y * .55);
  }
}
