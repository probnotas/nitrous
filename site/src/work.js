// What his hands do at the two machines beside the synth. On the sampler (his right) he taps the pads, turns its knobs and scrolls with the wheel; on the recorder (his left) he rides the faders, turns the knobs of its tracks and winds the tape.
// Every job says where a hand should be right now: the wrist and five fingertips. player.js brings the hand there and lets the arm follow. What he touches moves with him: `set` keeps how far each knob is turned and each fader is pushed, `press` is what is down at this moment. gear.js shows both.
import { V, any, clamp, ease, lerp, wob } from './body.js';
import info from '../scripts/gear/gear.json';
const UP = V(0, 1, 0), between = (a, b) => a + Math.random() * (b - a), { sampler, recorder } = info, frames = new Map([sampler, recorder].map(k => [k, k.frame.map(a => V(...a))]));
const HAND = .51;   // a hand that isn't turned at all points this far inwards: that is how it lies on the synth
export const MOVES = 77;   // gear.py numbers whatever can move: 1-16 the pads, and so on
// a spot on a machine's panel: u to his right, v away from him, h above it
export const spot = (k, u, v, h = 0) => { const [o, x, y, z] = frames.get(k); return o.clone().addScaledVector(x, u).addScaledVector(y, v).addScaledVector(z, h); };
export const SAMPLER = spot(sampler, .01, .10, .02), RECORDER = spot(recorder, -.06, .10, .02);   // where he looks when he works on one of them

// one job for one hand. p: the player. H: the hand. t counts from when it has got there
class Job {
  constructor(p, H) { this.p = p; this.H = H; this.t = 0; this.k = H.s === 'L' ? 1 : -1; }
  // which way the hand points: 0 straight ahead, more is outwards. It goes along with the forearm, as far as the job lets it, so that the wrist stays straight. y: which way the job would have it. What comes out is for aim()
  point(y) { const { ahead } = this.p.body.arms[this.H.s], to = clamp(lerp(y, (ahead ?? y) + .06, .8), -.75, .7); this.lane = this.lane === undefined ? y : this.lane + (to - this.lane) * Math.min(1, this.p.dt * 3); return this.lane + HAND; }
  // turn the hand: nodding down, to the side (outwards), rolling. off: where its fingertips are then, at ease, seen from the wrist
  aim(x, y, z) { this.tw = [x, y * this.k, z * this.k]; return this.off = this.H.hand.offsets(this.p.turned(this.H.s, this.tw)); }
  // the wrist that suits these fingers best: {finger: its spot}
  wrist(at) { const w = V(), l = Object.entries(at); for (const [i, q] of l) w.add(q).sub(this.off[i]); return w.divideScalar(l.length); }
  // fingers without a task stay at ease, a little higher
  goal_(wrist, at, up = .009, more) { return { wrist, tips: this.off.map((o, i) => at[i] ?? wrist.clone().add(o).add(V(0, up + .002 * wob(this.t * .9, i * 2), 0))), tw: this.tw, off: this.off, wide: .05, speed: 12, ...more }; }
}

// ---- tapping the pads. T, I, M: thumb, index and middle finger. A bar is sixteen steps: which finger lands on which of them
const GRIPS = [[5, 6, 1], [9, 10, 5], [6, 7, 2], [10, 11, 6]];   // the pads under the index finger, the middle finger and the thumb. The first two are close to him
const BARS = [{ T: [0, 10], I: [8], M: [4, 12] }, { T: [0, 6, 10], I: [8], M: [4, 14] }, { T: [0, 3, 10], I: [8], M: [6, 12] }, { T: [0, 10], I: [8, 15], M: [4] }, { T: [0, 7], I: [8, 11], M: [4, 14] }], FILL = { T: [0, 6], I: [8, 12], M: [10, 14] };
const ALONE = { T: [.5, 3.3, 3.55], I: [1.15, 4.4], M: [1.8, 2.05, 5.2] }, ROUND = 6.4;   // no music on: he tries out a few sounds. In seconds
// how high a fingertip is over its pad. past: seconds since it last landed, next: until it lands again. It waits close above, lifts a little, and drops
export const stroke = (past, next) => { let y = .0075; if (next < .19) y = next > .055 ? lerp(.0145, .0075, ease((next - .055) / .135)) : .0145 * ease(next / .055); if (past < .19) y = Math.min(y, past < .07 ? -.0014 : .0089 * ease((past - .07) / .12) - .0014); return y; };
export class Drum extends Job {
  constructor(p, H, far) { super(p, H); this.grip = any(far ? GRIPS : GRIPS.slice(0, 2)); this.seed = Math.floor(Math.random() * 97); this.was = {}; }
  goal(dt, t, m) {
    this.t += dt; const { grip, seed } = this, rate = (m.bpm || 100) / 15, now = m.beats * 4 + .016 * rate, times = { T: [9, 9], I: [9, 9], M: [9, 9] }, take = (k, s) => { const w = times[k]; if (s >= 0) w[0] = Math.min(w[0], s); else w[1] = Math.min(w[1], -s); };
    if (m.on > .3) { const bar = Math.floor(now / 16); for (const b of [bar - 1, bar, bar + 1]) for (const [k, l] of Object.entries((b & 3) === 3 ? FILL : BARS[(Math.floor(b / 2) * 3 + seed) % BARS.length])) for (const x of l) take(k, (now - b * 16 - x) / rate); }
    else { const r = Math.floor(this.t / ROUND); for (const b of [r - 1, r, r + 1]) for (const [k, l] of Object.entries(ALONE)) for (const x of l) if (b >= 0) take(k, this.t - b * ROUND - x); }
    this.aim(.03 * wob(t * .5, 3), this.point(.18) + .03 * wob(t * .37, 8), .03 * wob(t * .43, 2)); const at = {}, first = {}; let low = 9;
    [[0, 'I'], [1, 'M'], [4, 'T']].forEach(([f, k], i) => { const [u, v, id] = sampler.pads[grip[i] - 1], h = this.t > 0 ? stroke(...times[k]) : .012; low = Math.min(low, h); at[f] = spot(sampler, u, v, .0046 + h); if (f < 4) first[f] = spot(sampler, u, v, .0046); this.p.press[id] = clamp(1 - h / .0025, 0, 1); if (times[k][0] < (this.was[f] ?? 0) - 1e-4) this.p.tap[id] = 1; this.was[f] = times[k][0]; });
    const w = this.wrist(first); w.y += .002 + .28 * clamp(low, 0, .012); return this.goal_(w, at, .010, { quick: true }); } }

// ---- a knob between thumb, index and middle finger, turned a bit at a time. Which way, and how far, changes all the time. knob: { at, r, id, out }: its middle at the height where he holds it, how thick it is, its number, and how far his hand points outwards
export class Turn extends Job {
  constructor(p, H, knob) { super(p, H); this.knob = knob; this.from = p.set[knob.id]; this.way = this.from > .8 ? -1 : this.from < -.8 ? 1 : any([-1, 1]); this.f = between(1.0, 1.4); }
  goal(dt, t) {
    this.t += dt; const { k, f, from, knob: { at: mid, r, id } } = this, out = this.point(this.knob.out), hold = ease((this.t - .04) / .20), s = Math.max(0, this.t - .2), a = hold * this.way * (.55 * Math.sin(s * f) + .30 * Math.sin(s * .53)), wide = r + .0016 + .007 * (1 - hold); this.p.set[id] = from + a;
    this.aim(-.08 + .02 * wob(t * .5, 3), out - k * a * .22, k * a * .25); const c = mid.clone().add(V(0, .010 * (1 - hold), 0)), ring = (x, z) => V(x * -k, 0, z).multiplyScalar(wide).applyAxisAngle(UP, a + (out - .12) * k).add(c);
    return this.goal_(c.clone().sub(this.off[0].clone().add(this.off[4]).multiplyScalar(.5)), { 0: ring(-.35, .93), 1: ring(-.98, .18), 4: ring(.8, -.6) }, .010); } }
// the knobs of a machine, by their place in gear.json. On the recorder four in a row, from the far row to the near one; 22 is the big one
export const knob = (m, n, out) => { const [u, v, id] = m.knobs[n], big = n === 22; return { at: spot(m, u, v, (big ? .012 : m.h) - .0035), r: m.r * (big ? 1.56 : 1), id, out }; };

// ---- the big wheel of the sampler: the index finger lies in its hollow and takes it round
export class Wheel extends Job {
  constructor(p, H, out) { super(p, H); this.out = out; this.way = any([-1, 1]); }
  goal(dt, t) {
    this.t += dt; const { p } = this, [u, v, id] = sampler.wheel, s = Math.max(0, this.t - .25), r = sampler.wheelr * .577, turn = q => { const a = .448 + p.set[id]; return spot(sampler, u + r * q * Math.cos(a), v + r * q * Math.sin(a), .0092 + .010 * (1 - ease(this.t / .22))); };
    // a turn or two, a look at the screen, and back a little
    p.set[id] += dt * this.way * 5.2 * Math.max(0, Math.sin(s * .95)) * Math.sin(s * .41 + .4); this.aim(-.04, this.point(this.out), .02 * wob(t * .5, 4)); const w = turn(.6).sub(this.off[0]); return this.goal_(w, { 0: turn(1) }, .013); } }

// ---- keys that go down under the index finger. plan: [which, when, for how long]
export class Keys extends Job {
  constructor(p, H, k, plan, out) { super(p, H); this.m = k; this.plan = plan; this.out = out; }
  get long() { const [, a, b] = this.plan.at(-1); return a + b + .5; }
  goal(dt, t) {
    this.t += dt; const { m, plan, p } = this, tape = m === recorder, top = tape ? .0066 : .0042, deep = tape ? .0026 : .0016, back = tape ? .006 : 0; let i = plan.findIndex(([, a, b]) => this.t < a + b + .12); if (i < 0) i = plan.length - 1; const [name, a, b] = plan[i], was = plan[i - 1];
    const go = was ? ease((this.t - was[1] - was[2] - .12) / Math.max(.2, a - was[1] - was[2] - .26)) : 1, key = q => { const [u, v] = m.keys[q[0]]; return spot(m, u, v - back, top); }, c = was ? key(was).lerp(key(plan[i]), go) : key(plan[i]);
    const s = this.t - a, d = s < 0 ? ease(1 + s / .11) : s < b ? 1 : 1 - ease((s - b) / .14), id = m.keys[name][2]; p.press[id] = Math.max(p.press[id], clamp(d * 1.25 - .25, 0, 1)); if (tape && d > .6) { if (name === 'REW') p.wind = -1; if (name === 'F.FWD') p.wind = 1; if (name === 'PLAY') p.run = 1; if (name === 'STOP') p.run = 0; }
    c.y += .012 * (1 - d) - deep * d + (was ? .008 * Math.sin(Math.PI * go) : 0); this.aim(.02 + .05 * d, this.point(this.out), .02 * wob(t * .5, 4)); const w = c.clone().sub(this.off[0]); w.y += .004; const at = { 0: c }; if (tape) for (const i of [1, 2, 3]) at[i] = w.clone().add(this.off[i]).add(V(0, .030 - .002 * i, -.034)); return this.goal_(w, at, .014); } }   // the keys of the tape machine stand close together: one finger presses, the others are curled up
export const TAPE = [[['REW', .5, 1.3], ['PLAY', 2.9, .14]], [['F.FWD', .5, 1.0], ['REW', 2.4, .8], ['PLAY', 4.3, .14]], [['F.FWD', .6, 1.6], ['PLAY', 3.3, .14]]], ALONE_TAPE = [[['STOP', .5, .16], ['REW', 1.6, 1.5], ['PLAY', 4.4, .16]], [['F.FWD', .6, 1.2], ['STOP', 2.7, .16], ['PLAY', 4.0, .16]]], START = [[['PLAY', .6, .14], ['START', 1.9, .14]], [['STOP', .6, .14], ['DUB', 1.6, .14], ['PLAY', 2.9, .14]]];

// ---- four fingers on four faders. Now this one goes up a little, now those two come down, and in between he waits and listens
export class Faders extends Job {
  constructor(p, H) { super(p, H); this.f = [3, 2, 1, 0].map(i => recorder.faders[i]); this.y = this.f.map(([, , id]) => p.set[id]); this.v = [0, 0, 0, 0]; this.to = [...this.y]; this.next = .5; }
  goal(dt, t) {
    this.t += dt; const [lo, hi] = recorder.slot, { f, y, v, to } = this; this.aim(.03 * wob(t * .4, 3), this.point(.15) + .03 * wob(t * .31, 5), .02 * wob(t * .5, 1)); const [, , far] = frames.get(recorder), easy = this.off.slice(0, 4).map(o => o.dot(far)), mid = easy.reduce((a, b) => a + b) / 4;
    // where his fingers would lie by themselves, with the hand halfway up. Nothing moves far from there
    if ((this.next -= dt) < 0) { this.next = between(1.5, 3.2); const n = any([1, 1, 2, 3]), one = any([0, 1, 2, 3]), way = between(-.010, .012); this.mid = clamp((this.mid ?? .052) + between(-.008, .008), .044, .058); for (let i = 0; i < 4; i++) if (this.t < 1.5 || (i - one + 4) % 4 < n) to[i] = clamp(this.mid + .8 * (easy[i] - mid) + way + between(-.003, .003), lo + .0100, hi - .0100) - f[i][1]; }
    const at = {}; for (let i = 0; i < 4; i++) { v[i] += ((to[i] - y[i]) * 17 - v[i] * 8.2) * Math.min(dt, .03); y[i] += v[i] * Math.min(dt, .03); this.p.set[f[i][2]] = y[i]; at[i] = spot(recorder, f[i][0], f[i][1] + y[i], .0078 + .010 * (1 - ease(this.t / .22))); }
    return this.goal_(this.wrist(at), at, .004); } }
// one finger on the master
export class Master extends Job {
  constructor(p, H, out) { super(p, H); this.out = out; this.y = p.set[47]; this.v = 0; this.to = this.y; this.next = .4; }
  goal(dt, t) {
    this.t += dt; const [u, v0, id] = recorder.faders[4], [lo, hi] = recorder.slot; if ((this.next -= dt) < 0) { this.next = between(1.6, 3); this.to = between(lo + .012, hi - .010) - v0; } this.v += ((this.to - this.y) * 9 - this.v * 6) * Math.min(dt, .03); this.y += this.v * Math.min(dt, .03); this.p.set[id] = this.y;
    const c = q => spot(recorder, u + q, v0 + this.y, .0078 + .010 * (1 - ease(this.t / .22))); this.aim(0, this.point(this.out), .02 * wob(t * .5, 4)); return this.goal_(c(0).sub(this.off[0]).add(V(0, .003, 0)), { 0: c(0) }, .012); } }

export { sampler, recorder };
