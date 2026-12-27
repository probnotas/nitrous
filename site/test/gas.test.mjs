// The smoke keeps time with the song and stays in one place: two nozzles, both at once, on the beat he nods on, and only when there are drums
import test from 'node:test';
import assert from 'node:assert/strict';
import { Gas, NOZZLES } from '../src/gas.js';
import { Ear } from '../src/ear.js';

// plays `seconds` of music and writes down every jet. wobble: how unsure the ear is about where the beat is, in beats
function play(bpm, seconds, { e = 0, wobble = 0, playing = true, drops = 0, drums = 1 } = {}) {
  const gas = new Gas(), jets = [], cut = [], jet = gas.jet; let t = 0;
  gas.jet = function (x, z, ...a) { const b = this.jets.how, i = this.at % b.count, age = this.now - b.getX(i), life = this.last - this.shot; jets.push({ t, x, z }); jet.call(this, x, z, ...a); if (age < this.last - this.now) cut.push(age); };
  for (; t < seconds; t += 1 / 60) { gas.time({ playing, bpm, beats: t * bpm / 60 + wobble * Math.sin(t * 40), ear: { full: .8, drums } }, e, 1 / 60); if (drops && Math.floor(t / drops) !== Math.floor((t - 1 / 60) / drops)) gas.burst(1, e > .5); gas.update(1 / 60); }
  return { jets, cut, gas }; }
const beatsOf = jets => [...new Set(jets.map(j => j.t))];

test('both nozzles at once, on the beat he nods on, a moment ahead of it', () => {
  for (const bpm of [70, 90, 96, 128, 156]) for (const e of [0, 1]) { const { jets } = play(bpm, 20, { e }), at = beatsOf(jets), every = 60 / bpm * (bpm > 92 ? 2 : 1), n = Math.floor(20 / every);
    assert.ok(Math.abs(at.length - n) <= 1, `${bpm} bpm: ${at.length} times for ${n} beats`); for (const t of at) { assert.equal(jets.filter(j => j.t === t).length, 2); const late = t - Math.round(t / every) * every; assert.ok(late > -.09 && late < .02, `${bpm} bpm: ${late.toFixed(3)} s off the beat`); } } });
test('it comes from the two nozzles at that end of the room and from nowhere else', () => { for (const e of [0, 1]) for (const j of play(120, 12, { e, drops: 5 }).jets) assert.ok(NOZZLES[e].some(([x, z]) => x === j.x && z === j.z)); });
test('a guitar on its own gets the fog on the floor and no jets', () => { const { jets, gas } = play(120, 20, { drums: .2 }); assert.equal(jets.length, 0); assert.equal(gas.fog[0], 1); assert.equal(gas.fog[1], 0); });
test('nothing while the song is paused, and the fog goes away', () => { const { jets, gas } = play(120, 5, { playing: false }); assert.equal(jets.length, 0); gas.fog = [1, 0]; for (let i = 0; i < 180; i++) gas.time({ playing: false, bpm: 120, beats: 0, ear: { full: 0, drums: 1 } }, 0, 1 / 60); assert.deepEqual(gas.fog, [0, 0]); });
test('an unsure ear does not make it blow twice', () => { const at = beatsOf(play(120, 20, { wobble: .06 }).jets); for (let i = 1; i < at.length; i++) assert.ok(at[i] - at[i - 1] > .55); assert.ok(at.length >= 19); });
test('no nozzle blows more than three times in any second', () => { const { jets } = play(180, 20, { drops: 3 }); for (const a of jets) assert.ok(jets.filter(b => b.x === a.x && b.z === a.z && b.t >= a.t && b.t < a.t + 1).length <= 3); });
test('there is always room for new smoke: none is taken away while it can still be seen', () => { for (const bpm of [88, 92, 156, 180]) assert.deepEqual(play(bpm, 40, { drops: 8 }).cut, []); });
test('the ear tells drums and bass from a guitar on its own', () => {
  // bands: 35, 70, 125, 250, 500, 1000, 2200, 4500, 9000 Hz and up. A kick has nearly all of its strength in the first two
  const hear = (row, s) => { const ear = new Ear(); for (let i = 0; i < s * 60; i++) ear.take(row(i / 60), 1 / 60); return ear.drums; }, guitar = t => Float32Array.from([1e-6, 2e-6, 4e-4, 9e-4, 6e-4, 3e-4, 1e-4, 3e-5, 1e-5].map(v => v * (.4 + .6 * Math.exp(-(t % .5) * 5)))), kick = t => { const g = guitar(t), k = Math.exp(-(t % .5) * 9); g[0] += .006 * k; g[1] += .004 * k; return g; };
  assert.ok(hear(guitar, 8) < .1); assert.ok(hear(kick, 8) > .5); });
