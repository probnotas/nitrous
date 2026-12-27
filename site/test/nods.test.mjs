// How his head goes: slowly with a guitar, quicker when the beat drops, always on the beat, and never with a jerk
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { CALM, GROOVE, FULL, Nods, levels, plan } from '../src/nods.js';
import { bars } from '../src/mix.js';
const { songs } = JSON.parse(readFileSync(new URL('../src/album.json', import.meta.url))), DT = 1 / 60, long = 29.95, song = n => songs.find(s => s.n === n), ear = { drums: 1, drop: false };
// plays a clip and gives where his head is, picture by picture
const play = (s, { nods = new Nods(), from = 0, to = long } = {}) => { nods.fresh(plan(s.feel, s.bpm, bars(s, long))); const out = []; for (let t = from; t < to; t += DT) { nods.go(DT, (t - s.beat) * s.bpm / 60, 60 / s.bpm, ear); out.push([t, nods.deep(), nods.n]); } return out; };
// when it is lowest
const lows = v => v.filter(([, d], i) => i && i < v.length - 1 && d > v[i - 1][1] && d >= v[i + 1][1]).map(([t]) => t);

test('every clip was measured, a digit for each beat', () => { for (const s of songs) { assert.match(s.feel, /^[0-9]+$/, s.t); assert.ok(Math.abs(s.feel.length - (long - s.beat) * s.bpm / 60) < 1.5, `${s.t}: ${s.feel.length}`); } });
test('the drops are where they are heard', () => {
  const at = n => levels(song(n).feel).indexOf(FULL); assert.equal(at(1), 17, 'CENTERSTAGE, at 26 seconds'); assert.equal(at(3), 4, '$100,000,000'); assert.equal(at(8), 16, 'Headache'); assert.equal(at(12), 16, 'SURREAL'); assert.equal(at(15), 8, 'War Hero'); assert.equal(at(2), 0, 'VOGUE is all there from the start');
  assert.deepEqual(levels(song(1).feel).slice(0, 7), [CALM, CALM, CALM, CALM, CALM, CALM, GROOVE], 'the guitar at the beginning'); assert.ok(levels(song(10).feel).slice(10, 17).every(l => l === CALM), 'the drums are gone in the second half'); });
test('slow with the guitar, quicker with the drums, quickest when the beat drops', () => {
  const s = song(1), l = lows(play(s)), T = 60 / s.bpm, gaps = (a, b) => { const t = l.filter(t => t > a && t < b); return t.slice(1).map((v, i) => v - t[i]); }, mean = a => a.reduce((x, y) => x + y, 0) / a.length;
  const guitar = mean(gaps(s.beat + T, s.beat + 23 * T)), drums = mean(gaps(s.beat + 25 * T, s.beat + 35 * T)), drop = mean(gaps(s.beat + 67.5 * T, s.beat + 72.5 * T)); assert.ok(Math.abs(guitar - 4 * T) < .06 && Math.abs(drums - 2 * T) < .06 && Math.abs(drop - T) < .06, [guitar, drums, drop].map(v => v.toFixed(2)).join(' '));
  const d = play(s), up = Math.min(...d.filter(([t]) => t > s.beat + 65.5 * T && t < s.beat + 67 * T).map(([, v]) => v)), down = Math.max(...d.filter(([t]) => Math.abs(t - s.beat - 68 * T) < .05).map(([, v]) => v)); assert.ok(up < 0 && down > 1.15, `his head is all the way up before the drop, ${up.toFixed(2)}, and deep down on it, ${down.toFixed(2)}`); });
test('always lowest right on a beat', () => { for (const s of songs) for (const t of lows(play(s)).filter(t => t > 1.5 + s.beat && t < 29)) { const b = (t - s.beat) * s.bpm / 60; assert.ok(Math.abs(b - Math.round(b)) < .09, `${s.t}: ${b.toFixed(2)}`); } });
test('never a jerk, not from one song into the next either, nor when somebody winds', () => {
  const nods = new Nods(); let was = null, worst = 0; const calm = v => { for (const [t, d] of v) { if (was !== null) worst = Math.max(worst, Math.abs(d - was) / DT); was = d; } };
  for (const s of [...songs, songs[0]]) calm(play(s, { nods, from: s.beat, to: s.beat + bars(s, long) * 240 / s.bpm })); assert.ok(worst < 9.5, `${worst.toFixed(1)} nods a second at most`);
  calm(play(songs[1], { nods, from: 4.4, to: 9 })); calm(play(songs[4], { nods, from: 17.13, to: 20 })); assert.ok(worst < 12.5, `${worst.toFixed(1)} after winding`); });
test('without a measured song he goes by what he hears: slower when the drums are gone, lively after the drop', () => {
  const nods = new Nods(), T = 60 / 140, out = []; nods.fresh(null); for (let t = 0; t < 60; t += DT) { const e = { drums: t < 20 || t > 40 ? 1 : 0, drop: Math.abs(t - 40) < DT / 2 }; nods.go(DT, t / T, T, e); out.push([t, nods.deep()]); }
  const l = lows(out), n = (a, b) => l.filter(t => t > a && t < b).length / (b - a) * T; assert.ok(Math.abs(n(4, 19) - .5) < .06, `with drums ${n(4, 19).toFixed(2)}`); assert.ok(Math.abs(n(24, 39) - .25) < .05, `guitar ${n(24, 39).toFixed(2)}`); assert.ok(n(40.6, 45.5) > .85, `after the drop ${n(40.6, 45.5).toFixed(2)}`); });
