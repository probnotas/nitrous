// The crew's director. Never more than three in the room, each on a job of their own: they walk in from a side, see to the gear, and walk out by a side. Then somebody else comes in for something else.
// Nobody walks into anybody: before a visit starts it is played ahead against everyone who is around. The music does nothing to them, they are at work.
import * as THREE from 'three';
import { any, smoothstep } from './body.js';
import { grip, thumb } from './moves.js';
import { lend, giveBack } from './props.js';
const ALIKE = ['mixer', 'speaker'];   // both of these see to a speaker, one on the left and one on the right. At the same moment that looks like a dance
const APART = .72, MOST = 3, between = (a, b) => a + Math.random() * (b - a), shuffled = a => a.map(x => [Math.random(), x]).sort((x, y) => x[0] - y[0]).map(x => x[1]);
const way = new THREE.Vector3(), inFront = (cam, x, z) => { cam.getWorldDirection(way); const dx = x - cam.position.x, dz = z - cam.position.z, P = cam.projectionMatrix.elements, half = Math.atan((1 + Math.abs(P[8])) / P[0]) + .12; return dx * way.x + dz * way.z > Math.hypot(dx, dz) * Math.hypot(way.x, way.z) * Math.cos(Math.min(half, 1.5)); };

export class Crew {
  constructor(bodies, clips) {
    this.bodies = bodies; this.clips = clips; this.jobs = Object.keys(clips); this.acts = []; this.recent = []; this.next = 3; this.him = [];   // him: the player, while he is away from the synth
    this.group = new THREE.Group(); this.group.name = 'crew'; this.group.add(...bodies.map(b => b.group)); bodies.forEach(b => b.fade(0));
  }
  free(n) { return !this.acts.some(a => a.name === n || ALIKE.includes(n) && ALIKE.includes(a.name)); }
  // when the page opens they are in the middle of it already
  first() { for (const n of shuffled(this.jobs)) { if (this.acts.length >= MOST) break; if (!this.free(n)) continue; const [a, b] = this.clips[n].work, p = this.plan(n, between(a + 1.5, Math.max(a + 2, b - 7))); if (this.clear(p)) this.start(p); } }
  // everybody out, and these jobs instead: [[which, how far into it]]
  stage(list) { for (const a of this.acts) { a.body.busy = false; a.body.fade(0); a.held.forEach(([o]) => giveBack(o)); } this.acts = []; this.next = 9; for (const [n, t] of list) { const p = this.plan(n, t); if (this.clear(p)) this.start(p); } }
  // one visit. t: where in it to begin
  plan(name, t = 0) { return { name, clip: this.clips[name], t, pace: between(.97, 1.03) }; }
  start(a) { const body = this.bodies.find(b => !b.busy); if (!body) return; body.busy = true; a.body = body; a.held = a.clip.things.map(([kind, at]) => [lend(kind), at]); a.held.forEach(([o]) => { o.visible = false; }); this.acts.push(a); this.recent = [...this.recent, a.name].slice(-3); }
  // would this visit keep clear of everyone who is around now?
  clear(p) { const all = [...this.acts, ...this.him.filter(o => o.clip !== p.clip)], spot = (a, s) => { const t = a.t + s * a.pace; return t > a.clip.long || t < 0 ? null : a.clip.spot(t); }; for (let s = 0; s < p.clip.long; s += .3) { const a = spot(p, s); if (a) for (const o of all) { const b = spot(o, s); if (b && (b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2 < APART * APART) return false; } } return true; }
  // does somebody stand there, or walk past?
  near(x, z, r = .62) { return [...this.acts, ...this.him].some(a => { const [p, q] = a.clip.spot(a.t); return (p - x) ** 2 + (q - z) ** 2 < r * r; }); }
  // eyes: the camera, once it is behind his eyes. From there you only see the synth, the desk and the wall: whoever would walk through that view is left out of it. cam: the camera on its way there. Whoever it passes very closely fades before it could brush them
  update(dt, eyes, cam) {
    if ((this.next -= dt) < 0) { this.next = .8; if (this.acts.length < Math.min(MOST, this.bodies.length)) { const n = any(this.jobs.filter(n => !this.recent.includes(n) && this.free(n))), a = n && this.plan(n); if (a && this.clear(a)) { this.start(a); this.next = between(1.5, 5); } } }
    for (const a of this.acts) {
      a.t += dt * a.pace; const { body: b, clip } = a, s = clip.sample(Math.min(a.t, clip.long)), seen = !eyes || !inFront(eyes, s[88], s[90]); a.show = a.show === undefined ? +seen : Math.max(0, Math.min(1, a.show + (seen ? dt : -dt) / .6));
      b.fade(a.t <= clip.long ? a.show * smoothstep(Math.hypot(cam.position.x - s[88], cam.position.z - s[90]), .5, .9) : 0); if (!b.group.visible) { a.held.forEach(([o]) => { o.visible = false; }); continue; }
      b.put(s); for (const [k, i] of clip.fingers) { b.curl(k, grip(s[i], s[i + 1]), .75); b.thumb(k, thumb(s[i + 1])); } b.face();
      for (const [o, i] of a.held) { o.visible = s[i + 7] > .5 && a.show > .5; o.position.fromArray(s, i); o.quaternion.fromArray(s, i + 3).normalize(); }
    }
    for (const a of this.acts.filter(a => a.t >= a.clip.long)) { a.body.busy = false; a.body.fade(0); a.held.forEach(([o]) => giveBack(o)); } this.acts = this.acts.filter(a => a.t < a.clip.long);
  }
}
