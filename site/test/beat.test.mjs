// The beat: in a clip that was measured it is right from the first moment on. In any other file it is found by ear, and never stands still while it is being looked for
import test from 'node:test';
import assert from 'node:assert/strict';
import { Beat } from '../src/beat.js';
import { Gas } from '../src/gas.js';
const DT = 1 / 60, off = x => Math.abs(x - Math.round(x));
// what the page's analyser shows of a drummer: a deep kick on 1, a clap on 3, hats in between. first: when the first strong beat comes
const heard = (t, bpm, first, data) => { const every = 60 / bpm, b = (t - first) / every; data.fill(20); for (let k = Math.floor(b) - 1; k <= b; k++) { const age = (b - k) * every, now = Math.exp(-age / .09); if (k % 2 === 0) for (let i = 2; i < 8; i++) data[i] = Math.max(data[i], 235 * now); for (let i = 60; i < 200; i++) data[i] = Math.max(data[i], (k % 2 === 0 ? 150 : 70) * Math.exp(-age / .04)); } return data; };
const run = (beat, bpm, first, from, to, each) => { const data = new Uint8Array(1024); for (let t = from; t < to; t += DT) { beat.hear(heard(t, bpm, first, data), DT, t); each?.(t); } };

test('a measured clip is on the beat at once, and stays there', () => {
  for (const [bpm, first] of [[156, .1], [90, .02], [129, .865]]) { const b = new Beat(); b.swing = 7.3; b.fresh(bpm, first); run(b, bpm, first, 0, 29, t => { const want = (t - first) * bpm / 60; assert.ok(off(b.beats - want) < 1e-6 && Math.abs(Math.round(b.beats - want)) % 2 === 0); if (t > 1.5) assert.ok(Math.abs(b.swing * 2 - b.beats) < .01, `his nod is ${(b.swing * 2 - b.beats).toFixed(3)} beats off`); }); }
});
test('his nod never jerks: not when a song begins, nor when somebody winds', () => {
  const b = new Beat(); let was = null; const calm = () => { if (was !== null) assert.ok(Math.abs(b.swing - was) < .09, `jumped by ${(b.swing - was).toFixed(3)}`); was = b.swing; };
  b.fresh(156, .1); run(b, 156, .1, 0, 6, calm); b.lost(); run(b, 156, .1, 19.7, 24, calm); b.fresh(90, .02); run(b, 90, .02, 0, 6, calm);
});
test('any other file: the beat is found by ear, within a few seconds', () => {
  for (const [bpm, first] of [[156, .23], [128, .31], [90, .5]]) { const b = new Beat(); b.fresh(bpm); let worst = 0; run(b, bpm, first, 0, 20, t => { if (t > 6) worst = Math.max(worst, off(b.beats - (t - first) * bpm / 60)); }); assert.ok(worst < .09, `${bpm}: ${worst.toFixed(3)} beats off`); }
});
test('the smoke goes off with his nod, measured or not: every second beat of a quick song, every beat of a slow one', () => {
  for (const first of [.23, null]) for (const bpm of [156, 129, 90]) { const b = new Beat(), gas = new Gas(), at = []; b.fresh(bpm, first); let shot = gas.shot; run(b, bpm, .23, 0, 25, t => { gas.time({ playing: true, bpm, beats: b.beats, ear: { full: .8, drums: 1 } }, 0, DT); gas.update(DT); if (gas.shot !== shot) { shot = gas.shot; at.push(t); } });
    const every = 60 / bpm * (bpm > 92 ? 2 : 1), late = at.filter(t => t > 6); for (let i = 1; i < late.length; i++) assert.ok(Math.abs(late[i] - late[i - 1] - every) < .06, `${bpm}: ${(late[i] - late[i - 1]).toFixed(2)} s between two puffs instead of ${every.toFixed(2)}`); for (let i = 1; i < at.length; i++) assert.ok(at[i] - at[i - 1] < every * 2.1, `${bpm}: nothing for ${(at[i] - at[i - 1]).toFixed(2)} s`); assert.ok(late.length > 17 / every); }
});
