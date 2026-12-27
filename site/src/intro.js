// The opening: how you get to the stage. A train goes by under the city, and when it is gone they stand there, in white. He walks up to you through a long low hall, light after light rolls over him, and he breathes in. Then a red passage rushes by,
// faster and faster, until time all but stops and he stands in front of a white light. And then it is all white, with the word in it, and in the word the passage still races on. Out of the white comes the lab, as the camera glides in.
// The mood is how the NITROUS short film opens. The places are in under.js, the sound is in score.js.
// Everything sits on the beat of the first song, so that it takes over without a seam. All times are in slow beats of it, two of the song's own.
import * as THREE from 'three';
import { COLUMNS, ROWS, lamps, overall } from './light.js';
import { V, clamp, ease, lerp, wob } from './body.js';
import { grip, thumb } from './moves.js';
import { Lens } from './lens.js';
import { Dust } from './dust.js';
import { nod } from './player.js';
import * as U from './under.js';
import word from './title.json';
export const BPM = 156, B = 120 / BPM;
// when each part begins. TRAIN: when it comes, a car for every beat, GONE: when it is past. STOP: time all but stops. GO: the word, and the song. LAB: the white lets go of the room. END: the stage is open
export const TRAIN = 1, GONE = 4, HALL = 6, MASK = 10, RUN = 11.5, STOP = 16, GO = 17, LAB = 19, END = 23;
const go = (x, a, b) => clamp((x - a) / (b - a), 0, 1), soft = (x, a, b) => ease(go(x, a, b)), LENS = V(0, 1.3, 1.2);

// The way down the passage. It starts as a walk, and is three times as fast with every second. t: seconds since. Gives how far you are and how fast you go
export const LAST = (STOP - RUN) * B;
const FIRST = 1.3, MORE = 1.117, FAST = FIRST * Math.exp(MORE * LAST), HOLD = .045, LONG = (FAST - FIRST) / MORE + FAST * HOLD;
export const way = t => t < LAST ? [FIRST * (Math.exp(MORE * t) - 1) / MORE, FIRST * Math.exp(MORE * t)] : [(FAST - FIRST) / MORE + FAST * HOLD * (1 - Math.exp((LAST - t) / HOLD)) + .22 * (t - LAST), FAST * Math.exp((LAST - t) / HOLD) + .22];
const DOOR = -(LONG + 9.2), THERE = DOOR + 4.9;   // where the white light is, and where he stands in front of it

// Who stands or walks where. at: seconds into their walk (people.march), x, z: where that walk begins, turn: which way they go
const stand = (p, clip, at, x, z, turn = 0) => { const s = clip.sample(at); p.group.position.set(x, 0, z); p.group.rotation.y = turn; p.put(s); for (const [i, k] of [[0, 'L'], [1, 'R']]) { const live = .03 * wob(at * .8, 3 + i * 3); p.curl(k, grip(.34 + live, .44 + live), .8); p.thumb(k, thumb(.42)); } p.face(); return p; };
const NAMES = ['one', 'two', 'three'];

// One entry for each shot, up to when it runs. x: how much of it has gone by, 0 to 1. me: the opening. place: where it is.
// view: where the camera is (p) and what it looks at (t), how many degrees of height it sees (f), what is sharp, and how soft the rest gets (open). act: what everybody does
const SHOTS = [
  { to: HALL, place: U.STATION, view: (x, me) => { const near = soft(me.beat, GONE - .3, HALL + 1.2), there = me.passing; return { p: V(0, 1.18, lerp(1.45, .70, near)), t: V(0, 1.18, -8), f: 38, sharp: V(0, 1.4, lerp(-8.1, -5.42, soft(me.beat, GONE - .1, GONE + 1.1))), open: 3.8, most: .012, key: [-3.5, 2.6, -4.3, 5], expose: 1.6, hand: 1 + 3 * there, shake: there }; },
    act(me) { const b = me.beat, { him, crew, march } = me, on = x => (b - TRAIN) * U.CAR - 2.4 > x ? 1 : 0, up = soft(b, GONE + .25, GONE + 1.15); stand(him, march.him, 1 + b * .5, -.12, -5.42).fade(on(-.12)); him.lean('neck', .20 * (1 - up)); him.lean('head', .24 * (1 - up));
      [[-1.55, -6.05, .16], [1.22, -6.3, -.10], [2.25, -5.85, -.30]].forEach(([dx, z, turn], i) => { stand(crew[i], march[NAMES[i]], [.2, .5, .1][i] + b * .5, dx, z, turn).fade(on(dx)); }); } },   // they are there from the moment the front of the train has gone past them
  // he comes up to you, a step on every beat, and the others behind him, each at their own pace
  { to: MASK, place: U.HALL, view: (x, me) => { const z = me.him.at(me.him.b.hips).z; return { p: V(lerp(.10, .02, x), 1.16, lerp(4.3, 3.5, x) + z), t: V(lerp(.02, 0, x), 1.16 + 1.15, lerp(4.3, 3.5, x) + z - 10), f: 38, sharp: V(0, 1.3, z + .05), open: 4.2, most: .015, key: [-2.6, 2.4, z + .9, 7.5], expose: 1.12 }; },
    act(me) { const b = me.beat - HALL, { him, crew, march } = me, w = march.him; stand(him, w, w.beat[0] + (b + .5) * w.beat[1], 0, -2.0).fade(1); him.lean('neck', .075 * (nod(b) - .5)); him.lean('head', .055 * (nod(b - .07) - .5));
      [[-1.55, -3.9, .96, .3], [1.62, -4.5, 1.03, 1.2], [.90, -6.0, .98, .7]].forEach(([dx, z, r, f], i) => { const c = march[NAMES[i]]; stand(crew[i], c, c.beat[0] + (b * r + f) * c.beat[1], dx, z).fade(1); }); } },
  // right up to the mask. He breathes in
  { to: RUN, place: U.HALL, view: (x, me) => ({ p: V(lerp(.05, .035, x), lerp(-.10, -.085, x), lerp(.57, .49, x)).add(me.face), t: V(lerp(.045, .040, x), -.026, 0).add(me.face), f: 25, sharp: V(0, 0, .046).add(me.face), open: 1.15, most: .026, key: [me.face.x - 1.35, me.face.y + .70, me.face.z + .85, 2.1] }),
    act(me, x) { const b = me.beat - MASK, { him, crew, march } = me, w = march.him, air = soft(x, .18, .62) * (1 - soft(x, .80, 1)); stand(him, w, w.beat[0] + (b + 4.5) * w.beat[1], 0, -2.0).fade(1); him.lean('spine2', -.030 * air); him.lean('spine3', -.035 * air); him.lean('neck', -.02 * air); him.lean('head', -.045 * air); for (const c of crew) c.fade(0); } },
  // and off
  { to: GO, place: U.RUN, view: (x, me) => { const t = me.since(RUN), [s, v] = way(t), k = go(v, FIRST, FAST), still = soft(t, LAST - .02, LAST + .35), f = lerp(lerp(56, 94, Math.sqrt(k)), 56, still), step = Math.abs(Math.sin(Math.PI * t / B * 1.5)) * .022 * Math.exp(-t * 1.1); me.speed = v;
      return { p: V(.02 * Math.sin(t * 2.1), 1.42 - .10 * soft(t, 0, LAST) + step, -s), t: V(.02 * Math.sin(t * 2.1), 1.38 - .02 * still, -s - 10), f, sharp: V(0, 1.2, THERE), open: 0, roll: .05 * Math.sin(t * 1.3) * soft(t, .5, 2.5) * (1 - still), hand: .6, shake: .8 * k }; },
    act(me) { const t = me.since(STOP), { him, crew, march } = me, w = march.him; stand(him, w, w.beat[0] + 1.62 * w.beat[1] + Math.max(0, t) * .10, 0, THERE, Math.PI).fade(1); him.group.position.z += him.at(him.b.hips).z > THERE ? 0 : THERE - him.at(him.b.hips).z; for (const c of crew) c.fade(0); } }];
SHOTS.forEach((s, i) => { s.from = i ? SHOTS[i - 1].to : 0; });

// Letters with a hair round every outline that fades out to nothing, as wide as one dot of the screen: that makes their edges smooth. hair: which way it points, and 1 on its far side
function edged(shapes, fine) {
  const g = new THREE.ShapeGeometry(shapes, fine), at = [...g.attributes.position.array], hair = new Array(at.length).fill(0), index = [...g.index.array];
  for (const s of shapes) { const { shape, holes } = s.extractPoints(fine); [shape, ...holes].forEach((line, hole) => { const p = line.filter((q, i) => q.distanceTo(line[(i + 1) % line.length]) > 1e-6), n = p.length, first = at.length / 3, turn = THREE.ShapeUtils.isClockWise(p) === !!hole ? 1 : -1;   // the ink lies to the left of the line, or it is walked the other way round
    const out = p.map((q, i) => { const r = p[(i + 1) % n]; return new THREE.Vector2(r.y - q.y, q.x - r.x).normalize().multiplyScalar(turn); });
    p.forEach((q, i) => { const a = out[(i + n - 1) % n], m = a.clone().add(out[i]); m.multiplyScalar(1 / Math.max(m.dot(out[i]), .3)); at.push(q.x, q.y, 0, q.x, q.y, 0); hair.push(0, 0, 0, m.x, m.y, 1); const u = first + i * 2, v = first + (i + 1) % n * 2; index.push(u, u + 1, v, v, u + 1, v + 1); }); }); }
  return new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(at, 3)).setAttribute('hair', new THREE.Float32BufferAttribute(hair, 3)).setIndex(index); }

export class Intro {
  // start: called just before the bang, with the seconds that are left. The song itself has been laid on the bang long before, see Deck.meet. end: called once the stage is open
  constructor({ R, scene, cam, people, lab, gas, show, set, looks, pictures, plate }, { start, end }) {
    Object.assign(this, { R, scene, cam, people, lab, gas, show, set, plate, start, end }); this.on = this.gone = false; this.t = 0; this.face = V(); this.speed = this.passing = 0; this.him = people.him.body; this.crew = people.crew.bodies; this.march = people.march; this.lens = new Lens(R, looks); this.dust = new Dust();
    this.ear = { kick: 0, snap: 0, low: 0, mid: 0, high: 0, full: 0, drums: 0, drop: false }; this.under = new U.Under(pictures); scene.add(this.under.group); Object.assign(this.under.walls.material.uniforms, { uReflect: set.uniforms.uReflect, uScreen: set.uniforms.uScreen });
    this.card = this.title(); this.flat = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 2); this.flat.position.z = 1; this.ghost = new THREE.PerspectiveCamera(74, 1, .1, 60); }
  // The word, with the passage in its letters, on white
  title() {
    const shapes = []; for (const { d } of word.letters) { const path = new THREE.ShapePath(); for (let i = 0; i < d.length;) { const [o, a, b, x, y] = d.slice(i); if (o === 'q') { path.quadraticCurveTo(a, b, x, y); i += 5; } else { o === 'm' ? path.moveTo(a, b) : path.lineTo(a, b); i += 3; } }
      // not every letter in the font runs the same way round. The longest line of each is its outside
      const out = path.subPaths.map(p => p.getPoints()).sort((a, b) => Math.abs(THREE.ShapeUtils.area(b)) - Math.abs(THREE.ShapeUtils.area(a)))[0]; shapes.push(...path.toShapes(!THREE.ShapeUtils.isClockWise(out))); }
    const full = new THREE.PlaneGeometry(2, 2), flat = color => new THREE.Mesh(full, new THREE.MeshBasicMaterial({ color, toneMapped: false, transparent: true, depthTest: false, depthWrite: false }));
    this.white = flat('#fff'); this.word = new THREE.Mesh(edged(shapes, 10), this.under.window()); this.black = flat('#000'); this.edges = [1, -1].map(k => { const m = flat('#000'); m.userData.k = k; return m; });
    [this.white, this.word, this.black, ...this.edges].forEach((m, i) => { m.renderOrder = i; m.frustumCulled = false; }); const card = new THREE.Scene(); card.add(this.white, this.word, this.black, ...this.edges); return card; }
  get beat() { return this.t / B; }
  get shotNow() { const b = this.beat; return SHOTS.find(s => b < s.to) ?? null; }
  since(beat) { return (this.beat - beat) * B; }
  // how close the song sounds: right at your ears while the word fills the screen
  get big() { return this.on ? 1 - soft(this.beat, LAB, END) : 0; }
  // nothing but white behind the word: nobody would see the lab, so it isn't drawn yet. It is there a moment before it shows, and whatever that takes happens while nothing moves
  get blank() { return this.on && this.gone && !this.dry && this.beat < LAB - .5; }
  // how far the camera still has to glide to its place in the lab, 1 to 0
  get glide() { return this.on && this.gone ? 1 - soft(this.beat, GO + .5, END) : 0; }

  begin() { this.on = true; this.gone = false; this.t = 0; this.was = null; this.sung = this.deaf = false; this.stuck = 0; this.people.crew.stage([]); this.him.atDesk(0); this.him.part(1); lamps.uKeyTint.value.setRGB(1, .955, .90); this.hide(true); }
  // hide: the lab is not there, only the people
  hide(on) { for (const o of [...this.lab, this.gas.group]) o.visible = !on; this.R.shadowMap.autoUpdate = !on; this.under.group.visible = on; }
  // Behind the loading screen: draws every place, the lens and the letters once, so that nothing has to be prepared in the middle of the film. draw: draws one picture. time: measures how long one of the hall takes
  rehearse(draw, time) { this.begin(); this.dry = true; for (const b of [3, 5, 8, 10.6, 14, 16.5]) { this.t = b * B; draw(); } this.t = 8 * B; time(); this.gone = true; this.tidy(); for (const b of [17.3, 20]) { this.t = b * B; draw(); } this.on = this.dry = this.gone = false; this.t = 0; this.was = null; this.people.crew.first(); }
  // skipped: straight to the white, and from there into the room
  skip() { if (!this.on) return; if (this.beat < LAB) { this.t = LAB * B; this.go_(); } else this.stop(); }
  // back to the lab. The crew are gone, too: only who gets something to do there comes back, or somebody without a job would be left standing in front of the camera
  tidy() { this.hide(false); this.under.at(0); lamps.uDoor.value.y = 0; lamps.uKeyAt.value.w = 0; for (const b of [this.him, ...this.crew]) { b.group.position.set(0, 0, 0); b.group.rotation.y = 0; } for (const b of this.crew) b.fade(0); }
  stop() { if (!this.gone) this.go_(); this.on = false; this.end(); }
  // the song is on, and everybody is in the lab. From here on the page runs as always, and only the white and the word are left in front of it
  go_() { if (this.gone) return; this.gone = true; this.tidy(); this.show.hold = (END - Math.max(GO, this.beat) + .9) * B; this.people.crew.stage([['patch', 9], ['press', 9], ['crate', 6.5]]); this.people.him.cue({ look: LENS }, this.music()); this.people.him.free(this.music()); if (!this.sung) this.sing(); }
  // wait: seconds until the bang. A picture is too coarse a clock for it
  sing(wait = 0) { this.sung = true; this.start(wait); }
  music() { const b = this.beat; return { on: 0, level: 0, playing: false, ear: this.ear, bpm: BPM, swing: b, beats: b * 2, note: () => -1, root: () => 9 }; }

  // before a picture. Moves the story on. score: its sound, if there is any. The picture follows what you hear, without taking over how unevenly that clock ticks. If the clock stands still it goes on without it
  tick(dt, score) {
    if (this.dry) return;
    let heard = score?.heard, sent = score?.sent; if (heard !== undefined) { this.stuck = heard === this.last ? this.stuck + dt : 0; this.last = heard; if (this.stuck > 1.2) this.deaf = true; if (this.deaf) heard = sent = undefined; }
    this.t += dt; if (heard !== undefined) { const off = heard - this.t; this.t += Math.abs(off) > .12 ? off : off * Math.min(1, dt * 3); }
    const left = GO * B - (sent ?? this.t); if (!this.sung && left < .12) this.sing(Math.max(0, left)); if (this.beat >= GO) this.go_(); if (this.beat >= END) this.stop(); }

  // what everybody does, instead of what they do in the lab. Then where the light is
  act() { const s = this.shotNow; if (!s) return; s.act(this, go(this.beat, s.from, s.to)); this.scene.updateMatrixWorld(true); [this.him, ...this.crew].slice(0, 4).forEach((p, i) => ['footL', 'footR'].forEach((n, j) => { const f = p.at(p.b[n]); this.under.feet[i * 2 + j].set(f.x, f.z, p.alpha * (1 - .85 * go(f.y, .11, .30))); })); }
  light(sum) {
    const s = this.shotNow; if (this.gone || !s) return sum; const b = this.beat, { under } = this, dark = b > STOP ? Math.exp(-this.since(STOP) / .10) : 1, T = under.train, front = (b - TRAIN) * U.CAR;
    // the tubes in the station blink twice before they are on. In the passage they go out when time stops
    const t = this.since(0), wake = t < 0 ? 0 : t < .07 ? .5 : t < .16 ? .06 : t < .24 ? .7 : t < .34 ? .15 : Math.min(1, .6 + (t - .34) * 2); under.at(s.place, s.place === U.STATION ? wake : s.place === U.RUN ? lerp(.03, 1, dark) : 1);
    T.visible = s.place === U.STATION && front > -9 && front - U.CAR * U.CARS < 9; T.material.uniforms.uTrain.value.set(front, 1.75, wake); this.passing = T.visible ? go(front, -8, 0) * (1 - go(front - U.CAR * U.CARS, 0, 8)) : 0;
    const run = s.place === U.RUN, door = lamps.uDoor.value; door.set(run ? DOOR : -400, run ? lerp(.55, 1.5, go(b, RUN + 1, STOP) ** 2) : 0); if (run) under.u.uPlace.value.w = DOOR; under.u.uSpeed.value = run ? U.smear(this.speed) : 0; under.u.uLift.value = run ? 3 : 1; under.walls.material.uniforms.uMirror.value = 1; lamps.uTrainOn.value = this.passing;
    for (let r = 0; r < ROWS; r++) lamps.uLamp.value[r].elements.fill(.16); lamps.uKeys.value.setRGB(0, 0, 0); lamps.uHaze.value = 0; lamps.uShow.value = 1; return overall(sum); }

  // between his eyes, wherever his head is
  eyes(to) { const { him } = this, { head } = him.b; return to.set(0, .085, .10).applyQuaternion(him.worldQ(head).multiply(him.rest.head.wi)).add(him.at(head)); }
  // where the film camera is
  shot(dt = 0) {
    const s = this.shotNow; if (!s || this.gone) return false; const { cam } = this, a = cam.aspect, n = this.t, e = this.eyes(V()); s === this.was ? this.face.lerp(e, 1 - Math.exp(-dt * 22)) : this.face.copy(e); this.was = s;
    const { p, t, f, sharp, open, most, key = [0, 3, 0, 0], expose = 1, roll = 0, hand = 1, shake = 0 } = s.view(go(this.beat, s.from, s.to), this), jolt = V(Math.sin(n * 61) * .6 + Math.sin(n * 97), Math.sin(n * 73) + .7 * Math.sin(n * 113), 0).multiplyScalar(.0028 * shake); p.add(V(wob(n * .9, 3) * .0030, wob(n * 1.1, 7) * .0026, wob(n * .8, 1) * .002).multiplyScalar(hand)).add(jolt); t.add(jolt.multiplyScalar(-1)); cam.position.copy(p); cam.up.set(Math.sin(roll), Math.cos(roll), 0); cam.lookAt(t); cam.updateMatrixWorld(true); lamps.uKeyAt.value.set(...key);
    // a tall screen sees at least the middle of it
    const h = Math.min(this.under.most(s.place, a), Math.tan(f * Math.PI / 360) * Math.max(1, Math.min(2.1, 1.28 / a))), near = cam.near; cam.projectionMatrix.makePerspective(-near * h * a, near * h * a, near * h, -near * h, near, cam.far); cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert(); this.view = { focus: sharp.distanceTo(p), open, most, expose, dark: .55, dust: s.place === U.RUN ? 0 : .28 }; this.under.look(cam, this.set.uniforms.uScreen.value.y); return true; }

  // after the picture: the lens, then the white, the word and the black edges above and below
  draw() {
    const { R, scene, cam, card, white, word, black, ghost } = this, b = this.beat, a = cam.aspect; if (!this.gone && this.view) { const { lens, view, plate } = this; lens.draw(cam, plate.texture, view.open > 0 ? lens.sees(scene, cam, [this.him, ...this.crew].flatMap(p => p.uncounted), this.under.deep) : null, view); } if (!this.gone && this.view) this.dust.draw(R, cam, this.view, this.view.dust, this.t);
    const t = this.since(GO), on = t >= 0; this.flat.left = -a; this.flat.right = a; this.flat.updateProjectionMatrix();
    // it hits, and settles. When the room comes, the word is as near to you as something you walk past: it is gone to the side while the room behind it has hardly moved
    const x = go(b, LAB - .25, END - .6), again = b > GO + .98 ? .030 * Math.exp(-((b + .02) % 1) * B / .11) : 0, size = .128 * a * (1 + .16 * Math.exp(-Math.max(0, t) / .08) + .026 * clamp(t, 0, 3) + again); word.visible = on && x < 1; word.scale.set(size, size, 1); word.position.x = -2.35 * a * x * x * (1.6 - .6 * x);
    if (word.visible) { const u = word.material.uniforms, dots = this.set.uniforms.uScreen.value.y; u.uHair.value = 2.2 / (dots * size); const s = Math.max(0, t), v = 9 + 25 * Math.exp(-s / .9), far = 9 * s + 25 * .9 * (1 - Math.exp(-s / .9)), n = ghost.near, w = n * 1.35, h = w / a * 3.6; ghost.projectionMatrix.makePerspective(-w, w, h, -h, n, ghost.far); ghost.projectionMatrixInverse.copy(ghost.projectionMatrix).invert(); ghost.position.set(0, 1.35, -far - 1.1); ghost.updateMatrixWorld(true); this.under.look(ghost, dots, u); u.uSpeed.value = U.smear(v); u.uLift.value = 3.4; }
    white.visible = on && b < LAB + 1.6; white.material.opacity = 1 - soft(b, LAB, LAB + 1.6); black.visible = b < TRAIN - .02; white.scale.x = black.scale.x = a;
    // as wide as in the cinema, and all of the screen from the bang on
    const bar = on ? 0 : Math.max(0, 1 - a / 2.39) * (a > 1 ? 1 : .22); for (const e of this.edges) { e.visible = bar > .001; e.scale.set(a, bar / 2 + .001, 1); e.position.set(0, e.userData.k * (1 - bar / 2), 0); }
    const auto = R.autoClear; R.autoClear = false; R.render(card, this.flat); R.autoClear = auto; }
}
