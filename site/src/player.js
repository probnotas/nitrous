// The masked player. Most of the time he works at his table, live to the music: he plays the synth, taps the pads of the sampler, rides the faders, turns knobs and winds the tape, takes a pace over to one machine or the other, looks at what he does, and his head nods along, slowly. What his hands do at the two machines is in work.js.
// Every few minutes he takes a few steps back and just feels the music, on the open floor between the speakers: nothing big, his weight goes from foot to foot, knees and shoulders give a little on the beat, arms hang loose. Then he goes back to the table.
// Those routines are made in people/build/motion/groove.py, counted in slow beats, and they go exactly by the song's. How he stands at the synth is their first and their last moment (desk.py), so he leaves from it and comes back into it.
import * as THREE from 'three';
import { V, Q, any, clamp, ease, lerp, smoothstep, wob } from './body.js';
import { Hand } from './hands.js';
import { keys, pads, knobs } from './synth.js';
import { TABLE } from './tall.js';
import { Drum, Faders, Keys, MOVES, Master, RECORDER, SAMPLER, START, TAPE, ALONE_TAPE, Turn, Wheel, knob, recorder, sampler } from './work.js';
import { grip, thumb } from './moves.js';
const WIDE = V(0, 1.12, 3.3), UPRIGHT = V(0, 1, 0), between = (a, b) => a + Math.random() * (b - a), rnd = n => { const x = Math.sin(n * 127.1) * 43758.5453; return x - Math.floor(x); };
// One nod of his own, when there is no song to go by: lowest on the beat, a little quicker on the way down than on the way up, and no two the same. n counts nods. With music it is nods.js that says how his head goes
export function nod(n) { const k = Math.floor(n + .45), q = n - Math.floor(n), s = q < .55 ? .5 + .5 * Math.cos(Math.PI * q / .55) : .5 - .5 * Math.cos(Math.PI * (q - .55) / .45); return s * (.74 + .36 * rnd(k + 9)); }
// the head at three moments of the same nod: his chest is a little ahead of the beat, his neck right on it, the head trails
const heads = m => m.nods ? { n: m.nods.n, sway: m.nods.sway, deep: f => m.nods.deep(f) } : { n: m.swing, sway: m.swing, deep: f => nod(m.swing + f) };
// How deep it goes, in radians: big enough to be seen from across the room. Between two beats his head comes up again, higher than it rests (UP), so that you see the mask rise and fall. SINK: how far his knees give (metres). TIP: he tips his head a little to one side on one beat and to the other on the next, now more and now less. some: no two nods are quite the same
const CHEST = .034, NECK = .185, HEAD = .145, UP = .56, SINK = .011, TIP = .055, tips = (n, t) => Math.cos(Math.PI * n) * TIP * (.55 + .45 * wob(t * .23, 4)), some = n => .94 + .14 * wob(n * .31, 6);
// how a key or pad goes down: just before the note, held for `long` seconds, then let go. s: seconds since the note
const push = (s, long) => s < 0 ? ease(1 + s / .075) : s < long ? 1 : 1 - ease((s - long) / .12), soon = (s, long) => s < 0 ? 1 - clamp(-s / .42, 0, 1) : 1 - clamp((s - long) / .28, 0, 1);
const HANDS = ['L', 'R'], at = V(), step = V(), heel = Q(), SIDE = V(1, 0, 0), FILM = 160;   // FILM: beats a minute in his routines as they were made
// from one pose, a, into another, b. x: how far
const blend = (a, b, x) => { for (let k = 0; k < 88; k += 4) { const d = a[k] * b[k] + a[k + 1] * b[k + 1] + a[k + 2] * b[k + 2] + a[k + 3] * b[k + 3] < 0 ? x - 1 : 1 - x; let l = 0; for (let i = k; i < k + 4; i++) { b[i] = a[i] * d + b[i] * x; l += b[i] * b[i]; } l = 1 / Math.sqrt(l); for (let i = k; i < k + 4; i++) b[i] *= l; } for (let k = 88; k < b.length; k++) b[k] = a[k] * (1 - x) + b[k] * x; return b; };
const STEP = { L: [.08, .52], R: [.54, .98] };   // when each foot takes its first step in "up"
const stride = d => .74 + 1.15 * Math.abs(d);   // how long a pace to the side takes
// What he can be at, and how he stands for it. L, R: what each hand does there; without that the left one plays the chords on the synth and the right one the tune. long: seconds.
// synth: both hands and his eyes are on it. on: which machine he works at. often: how likely, among the jobs there.
// step: how far he goes over, to his left, or (less than 0) to his right: nobody works at arm's length what is two feet away. side: how far his weight goes over, turn: his chest, to the left. bow: forwards. tip: sideways, to the right. look: what he looks at. near: a narrow screen shows it too
const dial = (m, list, out) => (p, H) => new Turn(p, H, knob(m, any(list), out)), tape = out => (p, H, m) => new Keys(p, H, recorder, any(m.on > .5 ? TAPE : ALONE_TAPE), out), S = { on: 'S', look: SAMPLER }, T = { on: 'T', look: RECORDER }, SCENES = {
  keys: { synth: true, near: true },
  tweak: { synth: true, long: [4, 6.5], near: true, bow: .11, R: (p, H) => { const k = any(Object.values(knobs).filter(k => k.x < 0)); return new Turn(p, H, { at: V(k.x, k.y - .003, k.z), r: .0069, id: 0, out: .12 }); } },
  // between the synth and the sampler, a hand on each. Then right in front of the sampler, with both
  beat: { ...S, often: 3, long: [8, 13], step: -.14, turn: -.07, bow: .05, R: (p, H) => new Drum(p, H) },
  dial: { ...S, often: 1.5, long: [5, 8], step: -.16, turn: -.05, bow: .10, R: dial(sampler, [0, 1], .1) },
  scroll: { ...S, often: 1, long: [5, 8], step: -.10, turn: -.06, bow: .07, R: (p, H) => new Wheel(p, H, .1) },
  atSampler: { ...S, often: 3, long: [9, 14], step: -.24, turn: -.12, bow: .06, L: (p, H) => new Wheel(p, H, -.1), R: (p, H) => new Drum(p, H, true) },
  setUp: { ...S, often: 2, step: -.24, turn: -.10, bow: .08, L: (p, H) => new Keys(p, H, sampler, any(START), .0), R: dial(sampler, [1, 2, 3], .1) },
  // the same on the other side, with the tape
  mix: { ...T, often: 2.5, long: [8, 12], step: .20, turn: .07, bow: .05, L: (p, H) => new Faders(p, H) },
  sound: { ...T, often: 1.5, long: [5, 8], step: .22, turn: .05, bow: .10, L: dial(recorder, [10, 11, 13, 14, 15], .1) },
  wind: { ...T, often: 1.5, near: true, step: .12, turn: .05, bow: .05, L: tape(.1) },
  atRecorder: { ...T, often: 3, long: [9, 14], step: .30, turn: .10, bow: .06, L: (p, H) => new Faders(p, H), R: (p, H) => new Master(p, H, -.1) },
  fine: { ...T, often: 2, step: .29, turn: .10, bow: .09, L: dial(recorder, [4, 5, 8, 9, 12, 13], .1), R: tape(-.1) } };
const ADD = ['m7', null, '9', 'm7'], AGAIN = [[], [10], [], [6, 12]];   // what his left index finger adds to each bar's chord, and where in the bar he presses it again

export class Player {
  constructor(body, clips) {
    const { up, ...routines } = clips; this.body = body; this.clips = routines; this.up = up; this.group = new THREE.Group(); this.group.name = 'player'; this.group.add(body.group); this.touch = new Float32Array(21); this.dip = 0;
    this.base = Float32Array.from(Object.values(clips)[0].sample(0)); body.put(this.base); body.atDesk(1); body.root.updateMatrixWorld(true); const spot = n => ({ at: body.at(body.b[n]), q: body.worldQ(body.b[n]) });
    this.hips = V(...this.base.slice(88, 91)); this.foot = { L: spot('footL'), R: spot('footR') }; this.palm = { L: spot('handL').q, R: spot('handR').q }; this.R = this.side('R'); this.L = this.side('L');
    this.mood = 'play'; this.moodFor = 6; this.how = { deep: 0, look: 0, side: 0, back: 0 }; this.turn = 1;
    this.set = new Float32Array(MOVES); this.press = new Float32Array(MOVES); this.tap = new Float32Array(MOVES); this.wind = 0;   // what he does to the machines, for gear.js: see work.js. tap: which pads he has just hit. wind: -1 while he winds the tape back, 1 forward
    this.scene = 'keys'; this.sceneFor = 6; this.last = []; this.stance = {}; this.eyes = RECORDER.clone(); this.gaze = 0; this.pace_ = { x: 1, at: 0, from: 0, to: 0 }; for (const k of ['side', 'turn', 'bow', 'tip', 'look']) this.stance[k] = [0, 0];
    this.leg = 0; this.legFor = 5; this.over = this.drift = 0;   // which leg his weight is on, how far it has gone over there, and how fast
    this.trip = null; this.wait = between(80, 110); this.owed = 0; this.late = 0; this.recent = []; this.feel = 0; this.fresh = 1; this.brow = spot('head').at; this.takes = new Map();   // brow: where his head is at the synth. While he is away it stays there, for the camera that comes for it
  }
  side(s) { const hand = new Hand(this.body, s); return { s, hand, at: null, tips: null, tw: [0, 0, 0], job: null, x: 1 }; }   // job: what it does at a machine, if anything. x: how far it has got on its way there, 0 to 1
  // trip: the routine he is in, if any. inside: somebody looks through his eyes, or is on the way there. cam: the camera
  update(dt, t, m, inside, crew, cam) {
    const { body } = this; let a = this.trip, s = null, w = 0; this.feel += ((m.playing ? m.ear.full : 0) - this.feel) * Math.min(1, dt * .9); this.fresh = Math.min(1, this.fresh + dt / 1.4); this.owed = clamp(this.owed + (a || !SCENES[this.scene].synth ? dt : -dt), -30, 60);
    this.press.fill(0); this.tap.fill(0); this.wind = 0; if (this.seen !== inside) { this.seen = inside; if (SCENES[this.scene].on) this.go('keys', m); this.wait = Math.max(this.wait, between(15, 30)); }   // whoever looks through his eyes stands where he does: no paces to the side
    if (!a && !inside && (this.wait -= dt) < 0) a = this.leave(crew, m);
    if (a && inside && !a.up) a = this.called(a);
    if (a) { a.t += this.pace(a, m, dt); if (a.t <= 0 || a.t >= a.clip.long || inside && cam.position.distanceTo(this.brow) < .16) { this.home(inside && a.t > .8 && a.t < a.clip.long - .8); a = null; }
      else { s = a.clip.sample(a.t); w = a.up ? ease((a.clip.long - a.t) / .6) : Math.min(ease(a.t / .8), ease((a.clip.long - a.t) / .8)); if (a.from) blend(a.from, s, ease(a.t / .7)); } }   // w: how much of him is in that routine. The rest still plays, or plays again
    if (w < 1) this.play(dt, t, m, inside, cam); if (a) this.touch.fill(0); else this.brow.copy(body.at(body.b.head));
    if (s) {
      // his nod comes on top of it, on the beat, slow or lively as the song has it. Louder music goes a little deeper. Without music it is hardly there. And his fingers never stand quite still
      body.put(s, w); if (a.feet) this.stepping(a); const N = heads(m), c = a.up ? m.swing : this.count(a), deep = (.80 + .32 * this.feel) * m.on * w * some(N.n), low = (a.clip.quiet ? .10 : .20) * (1 - m.on) * w, big = f => (N.deep(f) - UP) * deep + (nod(c + f) - UP) * low, tip = tips(N.sway, t) * deep + tips(c, t) * low; body.lean('spine3', CHEST * big(.05)); body.lean('neck', NECK * big(0), 0, tip * .5); body.lean('head', HEAD * big(-.07), 0, tip * .5);
      for (const [k, i] of a.clip.fingers) { const live = .025 * wob(t * .9, k === 'L' ? 3 : 6); body.curl(k, grip(s[i] + live, s[i + 1] + live), .8, w); body.thumb(k, thumb(s[i + 1]), w); } }
    // the table darkens his front only while he stands at it. And when the camera comes right by him on its way he makes room for it
    const away = s ? Math.hypot(s[88] - this.hips.x, s[90] - this.hips.z) : 0; body.atDesk(1 - smoothstep(away, .06, .5)); body.part(s && inside ? lerp(1, smoothstep(cam.position.distanceTo(at.set(s[88], s[89] + .45, s[90])), .55, 1), w) : 1);
    body.face();
    crew.him = a ? [a] : [];
  }
  // which of its slow beats a routine is at. A whole number is right on one
  count(a) { const [first, gap] = a.clip.beat; return (a.t - first) / gap; }
  // how far a routine goes on in dt seconds. One slow beat of his is two of the song's, and the strong one of them is the same: he catches up with it, or lets it come to him, so slowly that nobody sees it.
  // A very slow song gets two of his for one. Without music he takes his time, and when the music stops while he is in it, he slows down to a sway
  behind(t, clip, m) { const [first, gap] = clip.beat, d = m.swing * (m.bpm < 110 ? 2 : 1) - (t - first) / gap; return d - Math.round(d); }
  pace(a, m, dt) {
    if (a.back) return -1.3 * dt; if (a.up) return 1.1 * dt; const on = m.on > .5; const [there, back] = a.clip.work, rest = a.clip.quiet || a.t < there || a.t > back ? .86 : .55; a.pace += ((on ? m.bpm * (m.bpm < 110 ? 2 : 1) / FILM : rest) - a.pace) * Math.min(1, dt * 2);
    return dt * a.pace * (1 + (on ? clamp(this.behind(a.t, a.clip, m) * 1.2, -.2, .2) : 0) + (a.hurry ? .25 : 0)); }
  // off he goes, on the beat, unless somebody of the crew would be in the way
  leave(crew, m) {
    if (this.scene !== 'keys' || this.L.x < 1 || this.R.x < 1 || this.pace_.x < 1 || this.pace_.at) return null;
    const on = m.on > .5, quiet = !on, all = Object.keys(this.clips).filter(n => this.clips[n].quiet === quiet), n = any(all.filter(n => !this.recent.slice(quiet ? -1 : -2).includes(n))), a = { clip: this.clips[n], t: 0, pace: on ? m.bpm * (m.bpm < 110 ? 2 : 1) / FILM : .86 };
    if (on && Math.abs(this.behind(0, a.clip, m)) > .08 && (this.late += 1) < 150) return null; this.late = 0;
    if (!crew.clear(a)) { this.wait = .7; return null; }
    this.recent = [...this.recent, n].slice(-2); return this.trip = a; }
  // somebody pressed play and the camera is on its way to him. He has only just left: he steps up again. He is nearly back: he hurries a little. Else he drops what he is doing and goes to the keys, from wherever his feet are
  called(a) {
    const s = a.clip.out, far = Math.hypot(s[88] - this.hips.x, s[90] - this.hips.z), [there, back] = a.clip.work;
    if (a.back || a.t < there && far < .5) { a.back = true; return a; } if (a.t > back && far < .8) { a.hurry = true; return a; }
    const { body } = this, feet = {}; body.root.updateMatrixWorld(true); for (const k of HANDS) { const f = body.b['foot' + k]; feet[k] = { at: body.at(f), q: body.worldQ(f) }; }
    return this.trip = { clip: this.up, t: 0, pace: 1.1, up: true, from: Float32Array.from(s), feet }; }
  // his feet leave the floor from where they were when he was called, one after the other
  stepping(a) { if (a.t > STEP.R[1]) { a.feet = null; return; } const { body } = this; body.root.updateMatrixWorld(true); for (const k of HANDS) { const [p, q] = STEP[k], x = ease((a.t - p) / (q - p)), f = body.b['foot' + k], old = a.feet[k]; if (x < 1) body.plant(k, old.at.clone().lerp(body.at(f), x), old.q.clone().slerp(body.worldQ(f), x)); } }
  // where he will be in a moment, for a camera that has to keep him in the picture
  ahead(sec, out) { const a = this.trip; if (!a) { out.copy(this.hips); out.x += this.over_ ?? 0; return out; } const s = a.clip.spot(clamp(a.t + (a.back ? -sec : sec), 0, a.clip.long)); return out.set(s[0], this.hips.y, s[1]); }
  // back at the synth. quick: the camera is there before him. His hands come up over the edge of the table
  home(quick) { this.trip = null; this.wait = between(170, 240); this.sceneFor = between(8, 12); if (quick) { this.fresh = 0; for (const [H, k] of [[this.L, 1], [this.R, -1]]) if (H.at) { const d = V(this.hips.x + k * .21, .885 + TABLE, -.40).sub(H.at); H.at.add(d); H.tips.forEach(q => q.add(d)); } } }
  // where he stands for it. Whoever looks through his eyes stays where the camera is
  get place() { return this.seen ? 0 : SCENES[this.scene].step ?? 0; }
  // something else to do. Both hands get their part of it, and he walks over if it takes a pace
  go(name, m) {
    const c = SCENES[name]; this.scene = name; this.last = [...this.last, name].slice(-3); this.sceneFor = 0;
    for (const H of [this.L, this.R]) { const job = c[H.s]?.(this, H, m) ?? null; if (job?.long) this.sceneFor = Math.max(this.sceneFor, job.long + 1); if (!job && !H.job) continue; H.job = job; if (H.at) { H.from = { at: H.at.clone(), rel: H.tips.map(q => q.clone().sub(H.at)), tw: [...H.tw], over: this.over_ ?? 0 }; H.x = 0; H.long = 0; } }
    if (c.long) this.sceneFor = between(...c.long); else if (name === 'keys') this.sceneFor = clamp(this.owed + between(6, 10), 8, 24); }
  // The opening (intro.js) tells him what to do. After a cut he is there at once
  cue(scene, m, cut = true) {
    SCENES.cue = scene; this.go('cue', m); this.sceneFor = this.wait = 1e9; if (!cut) return; this.cut = true; for (const H of [this.L, this.R]) { H.x = 1; H.at = null; } for (const k in this.stance) this.stance[k] = [k === 'look' ? +!!scene.look : scene[k] ?? 0, 0]; for (const k in this.how) this.how[k] = 0; this.pace_ = { x: 1, at: this.place, from: 0, to: this.place }; this.mood = 'play'; this.moodFor = 1e9; if (scene.look) this.eyes.copy(scene.look); }
  free(m) { this.go('keys', m); this.sceneFor = between(8, 11); this.moodFor = 5; this.owed = 0; this.wait = between(80, 110); }
  // what next? Half of his time belongs to the synth, the other half to the two machines and to the minutes away from the table. owed: how many seconds the synth is behind.
  // He changes over on a beat, if there is one, and does one or two things at a machine before he comes back. Soon before he steps away from the table he is at the keys. A narrow screen through his eyes only gets what it can show
  next(dt, m, inside, narrow) {
    const beat = Math.floor(m.swing), now = m.on < .5 || beat !== this.beat, at = SCENES[this.scene]; this.beat = beat; this.sceneFor -= dt; if (!inside && this.wait < 3.5) { if (this.scene !== 'keys' && now) this.go('keys', m); return; } if (this.sceneFor > 0 || !now || this.L.x < 1 || this.R.x < 1) return;
    if (at.synth ? this.owed > 3 : this.owed > 9 || this.twice || Math.random() < .5) { this.twice = false; return this.go(this.scene === 'keys' ? 'tweak' : 'keys', m); }
    const l = Object.entries(SCENES).filter(([n, c]) => c.often && !this.last.includes(n) && !(inside && (c.L && c.R || narrow && !c.near)) && (at.synth || c.on === at.on) && !(at.synth && this.was === c.on && Math.random() < .7)); if (!l.length) return this.go(this.scene === 'keys' ? 'tweak' : 'keys', m);
    // where everybody sees him from the front he mostly stands right at a machine, with both hands on it
    const often = c => c.often * (inside || c.L && c.R ? 1 : .4); let x = Math.random() * l.reduce((a, [, c]) => a + often(c), 0); this.twice = !at.synth; const [n, c] = l.find(([, c]) => (x -= often(c)) < 0) ?? l[0]; this.was = c.on; this.go(n, m); }
  // how he stands: everything goes over softly
  stand(dt, inside) {
    const c = SCENES[this.scene], S = this.stance, h = Math.min(dt, .03); for (const k in S) { const to = k === 'look' ? +!!c.look : (c[k] ?? 0) + (k === 'side' && inside ? clamp((c.step ?? 0) * .4, -.06, .06) : 0), v = S[k];   // where he can't take a pace, at least his weight goes over
      v[1] += ((to - v[0]) * 11 - v[1] * 6.4) * h; v[0] += v[1] * h; } if (c.look) this.eyes.lerp(c.look, Math.min(1, dt * 3.2)); this.gaze = S.look[0] * clamp((this.eyes.x - this.hips.x) * 3, -1, 1);
    // a pace to the side: the foot on that side first, then the other one, and his weight goes over in between
    const P = this.pace_, far = this.place; if (P.x < 1) { P.x = Math.min(1, P.x + dt / P.long); if (P.x === 1) P.at = P.to; } else if (Math.abs(far - P.at) > .01) { P.from = P.at; P.to = P.at + clamp(far - P.at, -.36, .36); P.x = 0; P.long = stride(P.to - P.from); }
    const d = P.to - P.from, x = P.x * .98, part = k => clamp((k === (d > 0 ? 'L' : 'R') ? x : x - .42) / .46, 0, 1); this.over_ = P.x < 1 ? P.from + d * ease((x - .08) / .74) - d * .10 * Math.sin(Math.PI * clamp(x / .3, 0, 1)) : P.at;
    return s => P.x < 1 ? { dx: P.from + d * ease(part(s)), up: Math.sin(Math.PI * part(s)) } : { dx: P.at, up: 0 }; }
  play(dt, t, m, inside, cam) {
    const p = this.body, h = this.how, on = m.on; this.next(dt, m, inside, cam?.aspect < 1); const feet = this.stand(dt, inside), { side, turn, bow, tip, look } = Object.fromEntries(Object.entries(this.stance).map(([k, v]) => [k, v[0]])), busy = clamp(look, 0, 1);
    // a mood holds for a while, then another takes over: closer to the keys, a look up at the room, a look to the side. At one of the machines he only has eyes for that
    if ((this.moodFor -= dt) < 0) { this.mood = any((inside ? ['play', 'play', 'deep'] : busy > .3 ? ['play', 'play', 'deep', 'look'] : on > .5 ? ['play', 'deep', 'play', 'look'] : ['play', 'look', 'side', 'play', 'back']).filter(k => k !== this.mood || k === 'play')); this.moodFor = this.mood === 'side' || this.mood === 'look' ? between(2.4, 4) : between(5, 10); this.turn = Math.random() < .5 ? -1 : 1; }
    for (const k in h) h[k] += ((this.mood === k && !(inside && k !== 'deep') && !(SCENES[this.scene].look && (k === 'side' || k === 'back')) ? 1 : 0) - h[k]) * Math.min(1, dt * 1.7);
    // the nod starts in his chest, the neck does most of it, the head trails a little
    const N = heads(m), big = on * (1 + .22 * h.deep + .16 * busy) * some(N.n), chest = N.deep(.05) * big, neck = (N.deep(0) - UP) * big, head = (N.deep(-.07) - UP) * big, tipped = tips(N.sway, t) * big, br = Math.sin(t * 1.45 + 1) * .010; this.dip = N.deep(0) * big;
    // nobody stands on both legs alike for long: every now and then his weight goes over to one side, that hip comes up a little, and his back makes up for it. Before he steps away he stands on both
    if ((this.legFor -= dt) < 0) { this.leg = this.leg ? any([0, -this.leg]) : any([-1, 1]); this.legFor = between(6, 14); } const leg = this.trip || !inside && this.wait < 1.6 || this.pace_.x < 1 ? 0 : this.leg; this.drift += ((leg - this.over) * 5 - this.drift * 4.4) * dt; this.over += this.drift * dt;
    const g = this.over + .14 * wob(t * .33, 3) + 12 * side; p.put(this.base, 1, .021 * (g - 12 * side) + side + this.over_, -.0035 * Math.abs(g) - SINK * chest - .05 * bow, .012 * h.back - .016 * h.deep + .003 * wob(t * .4, 8) - .10 * bow); p.lean('hips', .10 * bow, .025 * g + .20 * turn, .040 * g);
    p.lean('spine1', .012 * wob(t * .5, 1) + .085 * h.deep - .13 * h.back - .05 * h.look + .5 * bow, .025 * wob(t * .23, 5) + .16 * h.side * this.turn - .02 * g + .5 * turn, .008 * wob(t * .17, 2) - .028 * g + .4 * tip);
    p.lean('spine2', -br + CHEST * .35 * chest + .05 * h.deep - .07 * h.back + .5 * bow, .02 * wob(t * .31, 2) + .16 * h.side * this.turn + .5 * turn, -.014 * g + .4 * tip); p.lean('spine3', br * 1.4 + CHEST * .65 * chest + .03 * h.deep - .05 * h.back + .4 * bow, .10 * h.side * this.turn + .4 * turn, .3 * tip);
    p.lean('neck', .02 * wob(t * .4, 3) - .10 * h.look - .10 * h.back, .05 * wob(t * .27, 7) + .32 * h.side * this.turn, -.4 * tip); p.lean('head', .025 * wob(t * .35, 4) - .02 * on - .26 * h.look - .20 * h.back - .10 * h.side, .08 * wob(t * .21, 9) + .48 * h.side * this.turn, .012 * wob(t * .29, 6) - .3 * tip);
    // his feet stay where they are, unless he takes a pace. Then he looks where he works, half of it with his eyes only, so that his mask still shows, and the nod comes on top
    p.root.updateMatrixWorld(true); for (const s of HANDS) { const { dx, up } = feet(s), f = this.foot[s]; p.plant(s, at.copy(f.at).add(step.set(dx, .034 * up, 0)).clone(), up ? heel.setFromAxisAngle(SIDE, .20 * up).multiply(f.q).clone() : f.q); }
    if (busy > .01) { p.watch(this.eyes, busy * .62 * (1 - h.look)); p.root.updateMatrixWorld(true); } if (h.look > .01) { p.watch(WIDE, h.look * .8); p.root.updateMatrixWorld(true); }
    p.lean('neck', NECK * neck, 0, tipped * .5); p.lean('head', HEAD * head, 0, tipped * .5); p.root.updateMatrixWorld(true);
    this.dt = dt; this.touch.fill(0); this.right(dt, t, m); this.left(dt, t, m); this.cut = false;
  }
  // bring a hand to where its job wants it. From one job to the next it goes up, over and down in one movement, with the fingers together. When he takes a pace, the hand comes along with him and gets there when he does
  bring(H, g, dt) {
    if (H.x < 1 && H.at) { const { at: from, rel, tw, over } = H.from, a = step.copy(from), pace = Math.abs(this.place - over); a.x += (this.over_ ?? 0) - over; const far = a.distanceTo(g.wrist); H.long ||= Math.max(clamp(.46 + 1.15 * Math.max(0, far - pace), .5, 1.1), pace > .01 ? stride(pace) : 0); H.x = Math.min(1, H.x + dt * (.25 + .75 * this.fresh) / H.long); const e = H.x * H.x * H.x * (H.x * (6 * H.x - 15) + 10), up = (.022 + .13 * far) * Math.sin(Math.PI * e);
      H.at.copy(a).lerp(g.wrist, e).y += up; H.tips.forEach((q, i) => { q.copy(g.tips[i]).sub(g.wrist); q.lerpVectors(rel[i], q, e).add(H.at); }); H.tw = tw.map((x, i) => lerp(x, g.tw[i], e)); this.body.grab(H.s, H.at, this.turned(H.s, H.tw), this.cut ? undefined : dt); H.hand.reach(H.tips); return; }
    this.settle(H, g.wrist, g.tips, g.tw, dt, g.off, g.wide, g.speed, g.quick ? 75 : 26); }
  // put a hand somewhere: the wrist and the fingertips each glide to where they are wanted, so nothing ever jumps
  settle(H, wrist, tips, tw, dt, off, wide, speed = 11, sharp = 26) {   // off, wide: where the fingertips are at ease, and how far to the side of that they may go. A far key is reached with the hand, not with one long finger
    const p = this.body, f = Math.min(1, dt * speed * (.25 + .75 * this.fresh)), g = Math.min(1, dt * sharp * (.25 + .75 * this.fresh)); if (!H.at) { H.at = wrist.clone(); H.tips = tips.map(q => q.clone()); H.tw = [...tw]; }
    H.at.lerp(wrist, f); H.tips.forEach((q, i) => { q.lerp(tips[i], g); if (i < 4) q.x = clamp(q.x, H.at.x + off[i].x - wide, H.at.x + off[i].x + wide); }); tw.forEach((a, i) => { H.tw[i] += (a - H.tw[i]) * f; });
    p.grab(H.s, H.at, this.turned(H.s, H.tw), this.cut ? undefined : dt); H.hand.reach(H.tips); }
  // on the synth a hand goes along with its forearm as well, when he doesn't stand right in front of it. y: how far outwards it points there otherwise, and at: how far the forearm does
  along(H, y, at) { const now = H.lane ?? y, to = y + .8 * clamp((this.body.arms[H.s].ahead ?? at) - at, -.2, .8); return H.lane = now + (to - now) * Math.min(1, this.dt * 3); }
  turned(s, tw) { return Q().setFromEuler(new THREE.Euler(...tw, 'YXZ')).multiply(this.palm[s]); }

  // which finger takes a note: the nearest one that leaves the hand in its order and no wider than a hand likes to be. None there: he leaves that note out. The long note of the chord gives way to the tune
  finger(a, off) {
    const x = this.want ? this.want.x : a.key.x - off[1].x, wide = (f, b) => Math.abs(a.key.x - b.key.x - off[f].x + off[b.f].x) > .017 || (a.key !== b.key && f === b.f), others = [...this.takes.values()].filter(b => b.f >= 0 && !b.gone && (b.worth < 1 || Math.abs(b.s - a.s) < .24)); let best = -1, near = 1;
    for (let f = 0; f < 4; f++) { const d = Math.abs(a.key.x - x - off[f].x) + .012 * others.filter(b => b.worth < a.worth && wide(f, b)).length; if (d < near && !others.some(b => b.worth >= a.worth && wide(f, b))) { near = d; best = f; } }
    if (best >= 0) for (const b of others) if (b.worth < a.worth && wide(best, b)) { b.gone = true; b.left = 1; }
    return best; }

  right(dt, t, m) {
    const H = this.R, on = m.on, rate = (m.bpm || 100) / 15, j = m.beats * 4, there = H.x >= 1; if (H.job) { this.takes.clear(); this.want = null; return this.bring(H, H.job.goal(there ? dt : 0, t, m), dt); }
    const tw = [.02 * wob(t * .5, 3), -this.along(H, .22, -.42) + .03 * wob(t * .37, 8), .02 * wob(t * .43, 2)], off = H.hand.offsets(this.turned('R', tw)), best = off.map(() => ({ w: 0, press: 0 })), sum = V(); let all = 0, down = 0;
    const note = (id, pc, s, long, worth) => { let w = soon(s, long) * worth; if (w <= 0) return; let a = this.takes.get(id); if (!a) { a = { key: keys[pc], worth, s, long }; a.f = this.finger(a, off); this.takes.set(id, a); } a.s = s; a.seen = true; if (a.f < 0) return; if (a.gone) a.left = Math.max(0, a.left - dt / .16); const k = a.gone ? a.left : 1; w *= k; if (w > best[a.f].w) best[a.f] = { w, press: push(s, long) * k, key: a.key, pull: s > long ? w * clamp(1 - (s - long) / .10, 0, 1) : w }; };
    if (on > .02 && there) { for (let i = Math.floor(j) - 6; i < j + rate * .42; i++) { const pc = m.note(i); if (pc >= 0) note(i, pc, (j - i) / rate, .16, 1); } for (const b of [Math.floor(j / 16), Math.floor(j / 16) + 1]) note('r' + b, m.root(b), (j - b * 16) / rate, 12.5 / rate, .7); }
    for (const [id, a] of this.takes) if (a.seen) a.seen = false; else this.takes.delete(id);
    const contact = k => V(k.x, k.y, k.black ? k.z0 + .020 : k.z0 + .038), home = this.homeR ||= V(keys[5].x, keys[0].y, keys[0].z0 + .040);
    best.forEach((b, i) => { if (b.key) { const w = b.pull * b.pull; sum.addScaledVector(contact(b.key).sub(off[i]), w); all += w; down = Math.max(down, b.press); } });
    const rest = home.clone().sub(off[2]), want = all > .02 ? sum.divideScalar(all).lerp(rest, .35) : rest; want.y = keys[0].y - off[2].y - .003 * down * on; this.want = (this.want || want.clone()).lerp(want, Math.min(1, dt * 11)); const wrist = this.want.clone();
    const tips = best.map((b, i) => { const r = V(wrist.x + off[i].x, keys[0].y + .004 + .0015 * wob(t * 1.1, i * 2), clamp(wrist.z + off[i].z, keys[0].z0 + .012, keys[1].z0 - .006)); if (!b.key) return r; const c = contact(b.key); c.y += .008 * (1 - b.press) - .0034 * b.press; this.touch[b.key.id] = Math.max(this.touch[b.key.id], b.press * on); return r.lerp(c, ease(b.w * 1.6)); }); tips[4].set(wrist.x + off[4].x, keys[0].y + .003, clamp(wrist.z + off[4].z, keys[0].z0 + .004, keys[1].z0));
    this.bring(H, { wrist, tips, tw, off, wide: .019, speed: 13 }, dt);
  }
  left(dt, t, m) {
    const H = this.L, there = H.x >= 1; if (H.job) return this.bring(H, H.job.goal(there ? dt : 0, t, m), dt);
    const on = m.on, rate = (m.bpm || 100) / 15, j = m.beats * 4, tw = [.02 * wob(t * .45, 5), this.along(H, .24, -.14) + .03 * wob(t * .33, 1), .02 * wob(t * .4, 7)], off = H.hand.offsets(this.turned('L', tw)), C = k => V(pads[k].x, pads[k].y - .001, (pads[k].z0 + pads[k].z1) / 2);
    let middle = 0, index = 0, add = null, near = 0;
    if (on > .02) { const bar = Math.floor(j / 16); for (const b of [bar, bar + 1]) { const hits = [0, ...AGAIN[b & 3]]; hits.forEach((x, i) => { const s = (j - b * 16 - x) / rate, long = ((hits[i + 1] ?? 15.2) - x - 1.2) / rate, d = push(s, long); middle = Math.max(middle, d); if (soon(s, long) > near) { near = soon(s, long); add = ADD[b & 3]; index = add && !i ? d : add ? d * .9 : 0; } }); } }
    else { const s = t % 6.2; middle = push(s - 1.2, .5) * .8; index = push(s - 3.4, .35) * .8; add = 'm7'; } const on9 = add === '9' ? 2 : 1;   // the far pad is for the index finger with the ring finger on the chord: a hand that wide lies naturally
    const live = there ? on > .02 ? on : 1 : 0; middle *= live; index *= live; this.touch[pads.Min.id] = middle; if (add) this.touch[pads[add].id] = Math.max(this.touch[pads[add].id], index);
    const wrist = C('Min').sub(off[on9]).add(V(.004 * wob(t * .5, 2), -.002 * middle + .002, .003 * wob(t * .4, 6))), tips = off.map(o => wrist.clone().add(o)), low = (k, d) => C(k).add(V(0, .006 * (1 - d) - .0022 * d, 0));
    tips[1].y = tips[2].y = pads.Min.y + .005 + .002 * wob(t * .9, 3); tips[on9] = low('Min', middle); tips[0] = low(add || 'm7', index); if (!add) tips[0].y += .004; tips[3].y = pads.Min.y + .002 + .002 * wob(t * .7, 8); tips[4].y = pads.Min.y - .003 + .0015 * wob(t * .6, 4);
    this.bring(H, { wrist, tips, tw, off, wide: .03, speed: 9 }, dt);
  }
}
