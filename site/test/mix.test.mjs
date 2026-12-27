// From one clip into the next: on the bar, on the beat, and in time to the end
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { Strip, bars, leave, nextBeat } from '../src/mix.js';
import { Reel } from '../src/reel.js';
const { songs } = JSON.parse(readFileSync(new URL('../src/album.json', import.meta.url))), near = (a, b, by, what) => assert.ok(Math.abs(a - b) <= by, `${what ?? ''} ${a} should be ${b}`);

test('every clip is let go on a bar line, as late as it can be, but before it breaks off', () => { for (const s of songs) { const out = leave(s, 29.98), bar = 240 / s.bpm; assert.ok(out < 29.98 - .1 && out > 29.98 - .13 - bar, `${s.t}: ${out.toFixed(2)}`); near((out - s.beat) / bar, Math.round((out - s.beat) / bar), 1e-6); assert.equal(Math.round((out - s.beat) / bar), bars(s, 29.98)); } });
test('the next beat, for somebody who picks another song', () => { near(nextBeat(10, .1, .4, .1), 10.1, 1e-9); near(nextBeat(10.05, .1, .4, .1), 10.5, 1e-9); near(nextBeat(3, 0, .667, .1), 3.3350, 1e-9, 'half a beat of a slow song'); });
// a page's sound, as far as a strip and a reel use it: every gain and every filter writes down what is planned for it
const page = () => { const param = v => ({ value: v, plan: [], setValueAtTime(x, t) { this.plan.push(['set', x, t]); }, linearRampToValueAtTime(x, t) { this.plan.push(['line', x, t]); }, exponentialRampToValueAtTime(x, t) { this.plan.push(['curve', x, t]); }, setTargetAtTime(x, t) { this.plan.push(['to', x, t]); }, cancelScheduledValues() { this.plan = []; } }), node = o => ({ connect: x => x, disconnect() {}, ...o });
  return { currentTime: 0, sampleRate: 48000, createGain: () => node({ gain: param(1) }), createBiquadFilter: () => node({ frequency: param(350), Q: param(1) }), createBufferSource() { return node({ playbackRate: param(1), start(at, pos) { this.at = at; this.pos = pos; }, stop() {} }); } }; };
test('the old song is silent when the first beat of the new one lands, and nothing is planned in a wrong order', () => {
  const cx = page(), s = new Strip(cx, {}, {}); cx.currentTime = 10; for (const [when, long] of [[12, 1.54], [10.4, .4], [11, 1.8]]) { s.go(when, long); for (const p of [s.level.gain, s.send.gain, s.low.frequency]) { let t = 0; for (const [, v, at] of p.plan) { assert.ok(at >= t - 1e-9, 'one after the other'); assert.ok(Number.isFinite(v)); t = at; } } assert.deepEqual(s.level.gain.plan.at(-1).slice(1), [0, when - .003]); assert.equal(s.send.gain.plan.at(-1)[1], 0); }
  s.open(); assert.deepEqual(s.level.gain.plan.at(-1)[1], 1, 'and it can be called off'); });
test('the first strong beat of the new song lands on the bar line of the old one', () => {
  const cx = page(), sound = { numberOfChannels: 1, sampleRate: 48000, duration: 29.98, getChannelData: () => new Float32Array(10) }; let on = 0;
  for (let i = 0; i < songs.length; i++) { const a = songs[i], b = songs[(i + 1) % songs.length], one = new Reel(cx, {}, sound, true), two = new Reel(cx, {}, sound, true); cx.currentTime = on; one.lay(on + 1, a.beat, .045); const when = one.meets(leave(a, 29.98)); cx.currentTime = when - 3; two.lay(when, b.beat, .045); near(two.node.at + b.beat - two.node.pos, when, 1e-9, b.t); assert.ok(two.node.pos >= 0); cx.currentTime = when; near(two.currentTime, b.beat, 1e-9); near(one.currentTime, leave(a, 29.98), 1e-9); on = when; } });
