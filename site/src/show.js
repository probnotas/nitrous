// What the music does to the room. Press play and the white lamps go down, row by row. From then on the song runs the lights: a soft white one stays on him, the walls take the song's own colours, and every kick
// runs through the lamps as a wave, away from his synth and into the room. A snare or a clap lights the sides in the song's second colour. When the bass comes back after a quiet moment the whole room goes white for a second. Seen from behind his eyes it is darker still.
// Pause, and the lab is white again.
import * as THREE from 'three';
import { lamps, machines, overall, fillAir, ROWS, COLUMNS, ACROSS, ALONG, mid } from './light.js';
const C = c => { const k = new THREE.Color(c), g = (.174 / (.2126 * k.r + .7152 * k.g + .0722 * k.b)) ** .75; return [k.r * g, k.g * g, k.b * g]; },   // all equally strong: gold would be three times as bright as violet otherwise
  mix = (a, b, t) => a + (b - a) * t, ease = x => x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x);
// three colours for each of the sixteen songs: the kicks, the melody, and the walls in between. Violet is the album's own, so it is always near. Gold, cream and white only ever flash: turned down low they would look brown or grey
const VIOLET = '#9a3dff', ORCHID = '#c763ff', ICE = '#7fc4ff', ROSE = '#ff5d9e', GOLD = '#ffb04a', CREAM = '#ffdca6', BLUE = '#3f6bff', CYAN = '#52e0ff', WHITE = '#f1f4ff', LILAC = '#c7a6ff';
const LOOKS = [[VIOLET, WHITE, VIOLET], [ORCHID, ROSE, ORCHID], [GOLD, LILAC, VIOLET], [ICE, VIOLET, BLUE], [ROSE, ORCHID, VIOLET], [ROSE, LILAC, ROSE], [GOLD, ROSE, ORCHID], [BLUE, VIOLET, BLUE], [CREAM, ORCHID, VIOLET], [VIOLET, CYAN, VIOLET], [GOLD, VIOLET, LILAC], [CYAN, VIOLET, BLUE], [ORCHID, ICE, VIOLET], [BLUE, ORCHID, VIOLET],
  [WHITE, VIOLET, BLUE], [LILAC, ROSE, ORCHID]].map(p => p.map(C));
const PURPLE = C('#a12bff'), DIM = [.86, .87, 1];
// How strong each lamp is, as [side, middle, side], from the row at the back wall to the one at the front: first for the wide shot, then for the view from behind his eyes, where the room lies the other way round.
// SOFT: the white that stays on. WALL: the colour of the walls, with the bass. TUNE: with voices and melody. KICK: how much a lamp takes part in the waves
const SOFT = [[[.004, .004, .004], [.006, .006, .006], [.008, .010, .008], [.008, .012, .008]], [[.006, .006, .006], [.010, .15, .010], [.008, .05, .008], [.006, .006, .006]]];
const WALL = [[[.26, .20, .26], [.10, .03, .10], [.05, .01, .05], [.04, .03, .04]], [[.01, .01, .01], [.03, .02, .03], [.08, .03, .08], [.20, .24, .20]]];
const TUNE = [[[.05, .20, .05], [.12, .01, .12], [.08, .01, .08], [.03, .03, .03]], [[.01, .01, .01], [.02, .01, .02], [.14, .01, .14], [.10, .05, .10]]];
const KICK = [[[2.0, 1.6, 2.0], [1.7, .6, 1.7], [1.0, .35, 1.0], [.8, .6, .8]], [[.2, .2, .2], [.7, .6, .7], [1.5, 1.2, 1.5], [2.1, 2.0, 2.1]]];
// the same for a snare or a clap
const SNAP = [[[.9, 1.9, .9], [1.4, .2, 1.4], [1.1, .2, 1.1], [.5, .3, .5]], [[.1, .1, .1], [.4, .2, .4], [1.7, .4, 1.7], [1.2, 1.7, 1.2]]];
// which way a kick runs: seconds until it gets to row r, column c. The way changes every sixteen beats
const WAYS = [(r, c) => (r === 2 ? 0 : r === 0 ? .17 : .085) + (c === 1 ? 0 : .03), (r, c, n) => (c === 1 ? .055 : (c === 0) === (n % 2 === 0) ? 0 : .15) + Math.abs(r - 2) * .03, (r, c) => (r === 2 ? 0 : r === 0 ? .13 : .065) + (c === 1 ? .09 : 0), (r, c, n) => (n % 2 ? r : 3 - r) * .06];
const ROW_X = ACROSS.map(mid), ROW_Z = ALONG.map(mid);
// No lamp gets a fourth wave within this many seconds. That keeps every lamp, and the room as a whole, to three flashes a second at most, which is safe for everybody's eyes
const THREE_IN = 1.07;
const pulse = (t, hold) => t <= 0 ? 0 : t < .035 ? t / .035 : Math.exp(-(t - .035) / hold);

export class Show {
  // still: somebody who asked for less movement gets the colours, but no pulses
  constructor(still) { this.still = still; this.down = 0; this.kicks = []; this.lit = Array.from({ length: ROWS * COLUMNS }, () => [-9, -9, -9]); this.white = new Float32Array(ROWS * COLUMNS); this.from = new Float32Array(ROWS * COLUMNS).fill(1e9); this.count = 0; this.flood = this.high = 0; this.push = this.keys = this.bass = this.tune = this.full = this.night = 0; this.now = 0; this.calm = 9; this.landed = false; this.x = 0; this.z = -.5; this.look = LOOKS[0].map(c => [...c]); this.sum = new THREE.Color(); }
  // from when on lamp i may light up again, and: it does, at time t
  free(i) { return this.lit[i][0] + THREE_IN; }
  took(i, t) { const l = this.lit[i]; l.shift(); l.push(t); l.sort((a, b) => a - b); return t; }
  // a wave sets off: when it gets to each of the lamps, or never, where the last one has only just been
  wave(strong, sharp, beats) {
    const way = WAYS[Math.max(0, Math.floor(beats / 16)) % WAYS.length], at = new Float32Array(ROWS * COLUMNS), n = this.count++;
    for (let r = 0, i = 0; r < ROWS; r++) for (let c = 0; c < COLUMNS; c++, i++) { const t = this.now + (sharp ? (c === 1 ? .07 : 0) + Math.abs(r - 2) * .035 : way(r, c, n)); at[i] = this.free(i) > t ? 1e9 : this.took(i, t); }
    this.kicks.unshift({ t: this.now, strong, sharp, at }); this.kicks.length = Math.min(this.kicks.length, 5); this.quiet = 0; }
  // m: the music, as in main.js, with its ear. e: 0 in the wide shot, 1 behind his eyes. song: which of the sixteen
  // him: where he is, if he is anywhere. A soft white light goes along with him
  update(dt, m, e, song, him) {
    const { still } = this, ear = m.ear, going = m.playing; this.now += dt; this.hold = Math.max(0, (this.hold ?? 0) - dt); this.down = Math.max(0, Math.min(1, this.down + (going ? this.hold ? 0 : dt / 1.5 : -dt / .9)));   // hold: seconds the room stays white yet, although the music is on
    LOOKS[song % LOOKS.length].forEach((c, i) => c.forEach((v, k) => { this.look[i][k] += (v - this.look[i][k]) * Math.min(1, dt * 2.5); }));
    const to = (k, v, up, fall) => { this[k] += (v - this[k]) * Math.min(1, dt * (v > this[k] ? up : fall)); }; to('bass', going ? ear.low : 0, 16, 5); to('tune', going ? ear.mid : 0, 9, 4); to('full', going ? ear.full : 0, .9, .7);
    // the first drum after you have landed behind his eyes, and the bass coming back, open the lamps wide
    if (e < .5) this.landed = false; this.calm += dt; this.burst = 0;
    this.quiet = (this.quiet ?? 0) + dt; let hit = going && !still ? ear.kick || ear.snap : 0; const nod = Math.floor(m.swing); if (this.quiet < .345) hit = 0;
    // no drum for a while, but the song goes on: a soft one with his nod keeps the room breathing
    if (!hit && going && !still && nod !== this.nod && this.quiet > 1.1 && this.now > 1) this.wave(.30 + .20 * ear.full, false, m.beats); this.nod = nod;
    if (hit) { const wide = (ear.drop || !this.landed && e > .97 && !(ear.drums < .5)) && this.calm > 5; if (wide) { this.burst = this.landed ? 1 : .8; this.calm = this.quiet = 0; this.from.forEach((_, i) => { this.from[i] = this.took(i, Math.max(this.now, this.free(i))); }); this.high = this.burst; } else this.wave(hit, !ear.kick, m.beats); if (e > .97) this.landed = true; }
    this.flood = 0; for (let i = 0; i < this.white.length; i++) { const t = this.now - this.from[i]; this.white[i] = t < 0 ? 0 : this.high * (1 - Math.exp(-t * 30)) * Math.exp(-Math.max(0, t - .10) / .50); this.flood += this.white[i] / this.white.length; }
    const inside = ease((e - .35) / .6), [A, B, W] = this.look, top = Math.max(...A, .01), on = (t, r, c) => mix(t[0][r][c], t[1][r][c], inside), wide = .65 + .5 * this.full, bass = still ? .85 : .62 + .7 * this.bass, tune = still ? .8 : .35 + 1.0 * this.tune, big = 1.15 * (.55 + .6 * this.full);
    if (him) { const f = Math.min(1, dt * 1.6); this.x += (him.x - this.x) * f; this.z += (him.z - this.z) * f; }
    for (let r = 0, i = 0; r < ROWS; r++) { const M = lamps.uLamp.value[r].elements;
      for (let c = 0; c < COLUMNS; c++, i++) {
        // the way down and up again: one row after the other, starting at the one farthest from him
        const w = ease(this.down * 1.9 - (going ? 3 - r : r) * .3); let kick = 0, snap = 0; for (const k of this.kicks) k.sharp ? snap += pulse(this.now - k.at[i], .15) * k.strong : kick += pulse(this.now - k.at[i], .19) * k.strong;
        const f = this.white[i], near = Math.exp(-(((this.x - ROW_X[c]) / 1.5) ** 2 + ((this.z + 1.1 - ROW_Z[r]) / 1.6) ** 2)) * .62 * (1 - inside);
        const g = on(KICK, r, c) * big, h = on(SNAP, r, c) * big, a = on(WALL, r, c) * wide * bass, b = on(TUNE, r, c) * wide * tune, s = on(SOFT, r, c);
        for (let k = 0; k < 3; k++) M[c * 3 + k] = mix(1, DIM[k] * (s + near) + W[k] * a + A[k] * kick * g + B[k] * (b + snap * h) + f * 1.05 * mix(A[k] / top, 1, f), w); } }
    // the needles swing like real ones, a little late and a little over. The small lights on the rack step along in sixteenths
    const vu = machines.uVu.value, led = machines.uLed.value, step = Math.floor(m.beats * 4), wob = Math.sin(this.now * 7.3) * .02; if (!this.swing) this.swing = [[0, 0], [0, 0]];
    this.swing.forEach((n, i) => { const want = going ? Math.min(1, .16 + (i ? .50 : .62) * ear.low + (i ? .42 : .26) * ear.mid) : 0; n[1] += ((want - n[0]) * 260 - n[1] * 20) * Math.min(dt, .02); n[0] += n[1] * Math.min(dt, .02); vu[i ? 'y' : 'x'] = Math.max(0, n[0] + (going ? wob * (i ? 1 : -1) : 0)); });
    if (step !== this.step) { this.step = step; if (going) for (let i = 0; i < led.length; i++) if ((Math.imul(step * 7 + i * 13, 2654435761) >>> 24) / 255 < .10 + .30 * ear.high + (step % 4 ? 0 : .22)) led[i] = 1; } for (let i = 0; i < led.length; i++) led[i] *= Math.exp(-dt * (still ? 1 : 9));
    this.cone ??= [0, 0]; const [at, by] = this.cone, h = Math.min(dt, .02); this.cone[1] += ((going && !still ? .25 * ear.low + .85 * (this.push ?? 0) : 0) - at) * 900 * h - by * 34 * h; this.cone[0] += this.cone[1] * h; machines.uPump.value = Math.abs(this.cone[0]) < .001 ? 0 : this.cone[0];
    const w = ease(this.down * 1.3), last = this.kicks.find(k => !k.sharp), beat = last ? pulse(this.now - last.t, .13) * last.strong : 0; to('keys', going ? .30 + .55 * ear.low + .25 * ear.mid : 0, 20, 7); to('push', beat, 40, 12);
    const g = this.keys * w * mix(.050, .075, inside) * (1 + .5 * beat); lamps.uKeys.value.setRGB(PURPLE[0] * g, PURPLE[1] * g, PURPLE[2] * g);
    if (this.burst) this.fog = 1; this.fog = (this.fog ?? 0) * Math.exp(-dt / 5); lamps.uHaze.value = w * mix(.012, .026, inside) * (.6 + .5 * this.full + 2.2 * this.fog); lamps.uTime.value = this.now; lamps.uShow.value = w > .002 ? w : 0; fillAir(); this.night = w; return overall(this.sum); }
}
