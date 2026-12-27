// How an arm brings its hand somewhere. The place of the wrist and the turn of the hand are given; what is still open is the elbow, which can swing round on a circle, from the ribs out to the side.
// It goes where an arm likes to be: the upper arm hangs, and doesn't turn outwards; the forearm lies behind the hand, so that the wrist is straight; and the palm is turned down no further than it has to be. Then the sleeve bends where the elbow is.
import * as THREE from 'three';
const V = (...a) => new THREE.Vector3(...a), Q = () => new THREE.Quaternion(), { clamp } = THREE.MathUtils, UP = V(0, 1, 0), AHEAD = V(0, 0, 1), LEFT = V(1, 0, 0), DOWN = V(0, -1, 0), M = new THREE.Matrix4();
// how far x is outside of what feels like nothing. soft: how soon that hurts
const out = (x, lo, hi, soft) => ((x < lo ? lo - x : x > hi ? x - hi : 0) / soft) ** 2;
// a frame from where a bone points and where the hinge of the elbow does
const frame = (along, hinge, q = Q()) => { const e = hinge.clone().addScaledVector(along, -hinge.dot(along)).normalize(); return q.setFromRotationMatrix(M.makeBasis(e, along, e.clone().cross(along))); };
const FROM = -.35, TO = 1.35, STEP = .1, SHARE = .22;   // how far the elbow can swing out from straight down. SHARE: how much of the turn of the hand the sleeve takes part in

export class Arm {
  constructor(p, s) {
    const [A, E, W] = ['arm', 'fore', 'hand'].map(n => p.rest[n + s]), u = E.p.clone().sub(A.p).normalize(), f = W.p.clone().sub(E.p).normalize(), e = u.clone().cross(f).normalize(), hand = p.rest['hand' + s].wi;
    Object.assign(this, { p, s, k: s === 'L' ? 1 : -1, uq: frame(u, e).invert(), fq: frame(f, e).invert() }); const seen = (a, b) => p.rest[a + s].p.clone().sub(p.rest[b + s].p).normalize().applyQuaternion(hand);
    this.long = seen('middle1', 'hand'); this.side = seen('index1', 'pinky1'); this.side.addScaledVector(this.long, -this.side.dot(this.long)).normalize(); this.back = this.long.clone().cross(this.side).multiplyScalar(this.k).normalize();   // the hand: along it, to the thumb's side, and out of its back
    this.rest = this.turned(u, f, this.side.clone().applyQuaternion(p.rest['hand' + s].w)); this.a = null; this.feel = {}; }
  // how far the thumb has gone from pointing up towards the body: 0 a handshake, 90 degrees palm down. u, f: where the upper arm and the forearm point
  turned(u, f, side) { const up = f.clone().multiplyScalar(u.dot(f)).sub(u).normalize(), mid = u.clone().cross(f).normalize().multiplyScalar(this.k); return Math.atan2(side.dot(mid), side.dot(up)); }
  // how it feels with the elbow at E. In angles, seen from his chest
  feels(S, E, W, hand) {
    const { k, T, feel } = this, u = E.clone().sub(S).normalize(), f = W.clone().sub(E).normalize(), side = this.side.clone().applyQuaternion(hand), to = LEFT.clone().multiplyScalar(k).applyQuaternion(T), up = UP.clone().applyQuaternion(T), ahead = AHEAD.clone().applyQuaternion(T);
    feel.out = Math.atan2(u.dot(to), -u.dot(up)); feel.ahead = Math.atan2(u.dot(ahead), -u.dot(up));   // the upper arm: away from the ribs, and forwards
    const swing = Q().setFromUnitVectors(up.clone().negate(), u), g = f.clone().addScaledVector(u, -f.dot(u)), bent = g.length(); feel.open = Math.atan2(g.dot(to.clone().applyQuaternion(swing)), g.dot(ahead.clone().applyQuaternion(swing)));   // turned outwards: the forearm points away from him, as if he carried a tray
    feel.palm = this.turned(u, f, side); const l = this.long.clone().applyQuaternion(hand), n = this.back.clone().applyQuaternion(hand); feel.wrist = Math.atan2(-f.dot(n), f.dot(l)); feel.skew = Math.atan2(-f.dot(side), f.dot(l));   // the wrist: bent up, and towards the thumb
    return out(feel.out, .05, .26, .24) + out(feel.ahead, -.35, .75, .6) + bent * out(feel.open, -.75, .02, .36) + .5 * out(feel.palm, 0, 1.2, .5) + .5 * out(feel.wrist, -.05, .5, .45) + .25 * out(feel.skew, -.3, .1, .30); }
  // spot, q: where the wrist goes, and how the hand is turned. dt: since the last time. Without it the elbow is there at once
  reach(spot, q, dt) {
    const { p, s, k } = this, b = p.b, [la, lb] = p.len['arm' + s].map(l => l * p.size), A = b['arm' + s]; this.T = p.worldQ(b.spine3).multiply(p.rest.spine3.wi); let S = p.at(A);
    // far away: the shoulder comes along a little
    const far = clamp((S.distanceTo(spot) / (la + lb) - .74) / .24, 0, 1); if (far > 0) { p.lean('clav' + s, 0, -k * .16 * far, k * .05 * far); b['clav' + s].updateMatrixWorld(true); S = p.at(A); }
    const d = spot.clone().sub(S), D = Math.min(d.length(), (la + lb) * .998), x = (la * la - lb * lb + D * D) / (2 * D), y = Math.sqrt(Math.max(la * la - x * x, 0)); d.normalize(); const W = S.clone().addScaledVector(d, D);
    const low = V(0, -1, -.3).applyQuaternion(this.T).add(DOWN); low.addScaledVector(d, -low.dot(d)).normalize(); const side = d.clone().cross(low).multiplyScalar(k), off = a => low.clone().multiplyScalar(Math.cos(a)).addScaledVector(side, Math.sin(a)), elbow = a => S.clone().addScaledVector(d, x).addScaledVector(off(a), y);
    let best = 0, least = 1e9; for (let a = FROM; a <= TO; a += STEP) { const c = this.feels(S, elbow(a), W, q); if (c < least) { least = c; best = a; } }
    if (best > FROM && best < TO - STEP / 2) { const l = this.feels(S, elbow(best - STEP), W, q), r = this.feels(S, elbow(best + STEP), W, q), bow = l + r - 2 * least; if (bow > 1e-6) best += clamp((l - r) / bow, -1, 1) * STEP / 2; }
    this.a = this.a === null || dt === undefined ? best : this.a + clamp((best - this.a) * Math.min(1, dt * 7), -3 * dt, 3 * dt);
    const E = elbow(this.a), u = E.clone().sub(S).normalize(), f = W.clone().sub(E).normalize(); this.cost = this.feels(S, E, W, q); this.ahead = Math.atan2(k * f.x, f.z);   // ahead: where the forearm points, 0 straight ahead, more is outwards
    const hinge = off(this.a).cross(d), turn = this.feel.palm - this.rest;
    p.setWorld(A, frame(u, hinge).multiply(this.uq).multiply(p.rest['arm' + s].w)); p.setWorld(b['fore' + s], frame(f, hinge.applyAxisAngle(f, k * SHARE * clamp(turn, -1.6, 1.6))).multiply(this.fq).multiply(p.rest['fore' + s].w)); p.setWorld(b['hand' + s], q); }
}
