import test from 'node:test';
import assert from 'node:assert/strict';
import { Show } from '../src/show.js';
import { Ear } from '../src/ear.js';
import { lamps, ROWS, COLUMNS } from '../src/light.js';
const DT = 1 / 60, see = (r, g, b) => .2126 * Math.min(1, r) + .7152 * Math.min(1, g) + .0722 * Math.min(1, b);
const ear = o => ({ low: 0, mid: 0, high: 0, full: 1, kick: 0, snap: 0, drop: false, ...o }), song = (t, e) => ({ playing: true, ear: e, beats: t * 2.2, swing: t * 1.1 });
const each = () => lamps.uLamp.value.flatMap(m => Array.from({ length: COLUMNS }, (_, c) => see(...m.elements.slice(c * 3, c * 3 + 3))));
// a flash, as the web's accessibility rules count it (WCAG 2.3.1): a pair of changes, up and down again or the other way round, by a tenth of full white or more. This gives the most there are in any one second
const flashes = y => { let ext = y[0], dir = 0; const turns = []; y.forEach((v, i) => { const turn = d => { turns.push(i); dir = d; ext = v; }; if (dir >= 0 && v > ext) { ext = v; dir ||= 1; } else if (dir <= 0 && v < ext) { ext = v; dir ||= -1; } else if (dir > 0 && ext - v >= .1) turn(-1); else if (dir < 0 && v - ext >= .1) turn(1); }); return Math.max(0, ...turns.map(a => Math.floor(turns.filter(b => b >= a && b < a + 60).length / 2))); };

test('never more than three flashes a second, however hard and fast the drums are', () => {
  let s = 5; const rnd = () => (s = s * 16807 % 2147483647) / 2147483647;
  for (const e of [0, 1]) for (let n = 0; n < 12; n++) { const show = new Show(false), room = [], one = Array.from({ length: ROWS * COLUMNS }, () => []); let next = 2;
    for (let t = 0; t < 40; t += DT) { const hit = t > next, sharp = rnd() < .5; if (hit) next = t + .351 + (n % 3) * .06 * rnd(); const sum = show.update(DT, song(t, ear({ low: .5 + .5 * rnd(), mid: .8, kick: hit && !sharp ? 1 : 0, snap: hit && sharp ? 1 : 0, drop: hit && rnd() < .2 })), e, n); if (t > 2) { room.push(see(sum.r, sum.g, sum.b)); each().forEach((v, i) => one[i].push(v)); } }
    assert.ok(flashes(room) <= 3, `the room: ${flashes(room)}`); one.forEach((y, i) => assert.ok(flashes(y) <= 3, `lamp ${i} in look ${n}: ${flashes(y)}`)); }
});
test('the ear never hears two hits within a third of a second', () => {
  const e = new Ear(); let last = -9, hits = 0; for (let i = 0; i < 6000; i++) { const x = i % 12, level = -48 + 26 * (x < 2 ? (x + 1) / 2 : Math.exp(-(x - 1) / 4)); e.take(new Float32Array(9).fill(10 ** (level / 10)), DT); if (e.kick || e.snap) { assert.ok((i - last) * DT > .345, String((i - last) * DT)); last = i; hits++; } } assert.ok(hits > 20, String(hits));
});
test('pause, and the lab is white again, exactly', () => {
  const show = new Show(false); let t = 0; for (; t < 5; t += DT) show.update(DT, song(t, ear({ low: 1, mid: 1, kick: Math.floor(t * 2) !== Math.floor((t - DT) * 2) ? 1 : 0 })), 0, 3); assert.ok(lamps.uShow.value === 1); assert.ok(Math.max(...each()) < .9);
  for (let i = 0; i < 180; i++) show.update(DT, { ...song(t, ear({ full: 0 })), playing: false }, 0, 3); assert.equal(lamps.uShow.value, 0); assert.ok(show.sum.r === 1 && show.sum.g === 1 && show.sum.b === 1);
});
test('somebody who asked for less movement gets the colours without the pulses', () => {
  const show = new Show(true), y = []; for (let t = 0; t < 20; t += DT) { const hit = Math.floor(t * 2) !== Math.floor((t - DT) * 2); show.update(DT, song(t, ear({ low: hit ? 1 : .2, mid: .5, kick: hit ? 1 : 0, drop: hit })), 1, 0); if (t > 5) y.push(see(show.sum.r, show.sum.g, show.sum.b)); } assert.ok(Math.max(...y) - Math.min(...y) < .03, String(Math.max(...y) - Math.min(...y)));
});
