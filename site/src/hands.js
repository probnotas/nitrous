// A hand that knows where its fingertips are. Give a finger a spot on a key, a pad or a knob and its joints bend to reach it. The thumb is the fifth.
import * as THREE from 'three';
import { V, Q, X, Z, FINGERS, THUMB, clamp } from './body.js';
const qa = Q(), qb = Q(), inv = new THREE.Matrix4(), v = V(), DIP = .62;   // DIP: how much the last joint bends along with the middle one
// how a hand lies on keys when nobody thinks about it: how far each finger bends at the knuckle and in the middle, and how close it comes to its neighbour (0 as it was made, 1 side by side). For the thumb: down, bent, towards the index finger
const EASE = { index: [.08, .32, .55], middle: [.14, .38, 0], ring: [.14, .38, .6], pinky: [.06, .40, .68], thumb: [.20, .28, .36] };

export class Hand {
  constructor(p, s) {
    this.p = p; this.s = s; this.bone = p.b['hand' + s];
    this.f = [...FINGERS, 'thumb'].map(n => { const N = [1, 2, 3].map(i => n + i + s), r = N.map(k => p.rest[k]); const thumb = n === 'thumb', k = s === 'L' ? 1 : -1, [a, b, c] = EASE[n], side = thumb ? c * k : c * p.away(n, s), [u, v_] = thumb ? [.45, .30] : n === 'index' ? [.5, .5] : [.2, .2];
      return { n, b: N.map(k => p.b[k]), at: r.map(x => x.at), q: r.map(x => x.l), tip: V(), x: [a, b, side], easy: [a, b, side], hi: [...(thumb ? [.8, 1.1] : n === 'index' ? [.75, 1.0] : [1.15, 1.3]), side + Math.max(u * k, -v_ * k)], lo: [...(thumb ? [-.3, -.15] : [-.6, -.25]), side + Math.min(u * k, -v_ * k)], keep: thumb ? [6e-5, 5e-5, 9e-5] : n === 'index' ? [2e-5, 2e-5, 2e-5] : [2e-5, 3e-5, 9e-5], bend: thumb ? [THUMB, 1] : [1, DIP] }; });
    // the soft side of each fingertip, seen from its last bone (which points along +y and bends towards -z)
    const o = p.bare?.[s] ?? p.full, g = o.geometry, P = g.attributes.position, si = g.attributes.skinIndex, sw = g.attributes.skinWeight, own = new Map(this.f.map(F => [o.skeleton.bones.indexOf(F.b[2]), F])), pts = new Map(this.f.map(F => [F, []]));
    for (let i = 0; i < P.count; i++) for (let c = 0; c < 4; c++) { const F = own.get(si.getComponent(i, c)); if (F && sw.getComponent(i, c) > .7) pts.get(F).push(v.fromBufferAttribute(P, i).applyMatrix4(o.bindMatrix).applyMatrix4(o.skeleton.boneInverses[si.getComponent(i, c)]).clone()); }
    for (const [F, a] of pts) { F.long = Math.max(...a.map(q => q.y)); const low = a.filter(q => q.y > F.long * .35).sort((q, r) => q.z - r.z); low.length = Math.ceil(low.length * .12); low.forEach(q => F.tip.addScaledVector(q, 1 / low.length)); }
    this.easy = this.f.map(F => this.tip(F, F.easy).clone());
  }
  // where a fingertip ends up for these bends, seen from the hand: at the knuckle, in the middle, sideways
  tip(F, [a, b, s], out = V()) { return out.copy(F.tip).applyQuaternion(qa.setFromAxisAngle(X, -b * F.bend[1])).applyQuaternion(F.q[2]).add(F.at[2]).applyQuaternion(qa.setFromAxisAngle(X, -b * F.bend[0])).applyQuaternion(F.q[1]).add(F.at[1]).applyQuaternion(qa.setFromAxisAngle(X, -a)).applyQuaternion(qa.setFromAxisAngle(Z, s)).applyQuaternion(F.q[0]).add(F.at[0]); }
  // bend each finger so that its tip reaches spots[i] (in the room). A few small steps from where it was in the last picture
  reach(spots, rounds = 4) {
    inv.copy(this.bone.matrixWorld).invert(); const J = [V(), V(), V()], t = V(), to = V(), r = V();
    this.f.forEach((F, i) => {
      const { x, easy, hi, lo, keep } = F; to.copy(spots[i]).applyMatrix4(inv);
      for (let k = 0; k < rounds; k++) {
        this.tip(F, x, t); r.copy(to).sub(t); for (let j = 0; j < 3; j++) { const y = x.slice(); y[j] += .002; this.tip(F, y, J[j]).sub(t).multiplyScalar(500); }
        // three equations, solved by hand
        const A = [0, 1, 2].map(a => [0, 1, 2].map(b => J[a].dot(J[b]) + (a === b ? keep[a] : 0))), g = [0, 1, 2].map(a => J[a].dot(r) - keep[a] * (x[a] - easy[a])), det = (m, n, o) => m[0] * (n[1] * o[2] - n[2] * o[1]) - m[1] * (n[0] * o[2] - n[2] * o[0]) + m[2] * (n[0] * o[1] - n[1] * o[0]), D = det(...A); if (Math.abs(D) < 1e-18) break;
        for (let j = 0; j < 3; j++) { const B = A.map((row, a) => row.map((c, b) => b === j ? g[a] : c)); x[j] = clamp(x[j] + clamp(det(...B) / D, -.5, .5), lo[j], hi[j]); } }
      F.b[0].quaternion.copy(F.q[0]).multiply(qb.setFromAxisAngle(Z, x[2])).multiply(qb.setFromAxisAngle(X, -x[0])); F.b[1].quaternion.copy(F.q[1]).multiply(qb.setFromAxisAngle(X, -x[1] * F.bend[0])); F.b[2].quaternion.copy(F.q[2]).multiply(qb.setFromAxisAngle(X, -x[1] * F.bend[1]));
    });
  }
  // how far each fingertip is from the wrist in the room when the hand is turned to q and its fingers are at ease
  offsets(q) { return this.easy.map(e => e.clone().applyQuaternion(q)); }
}
