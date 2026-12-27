import test from 'node:test';
import assert from 'node:assert/strict';
import { Reel, firstHit } from '../src/reel.js';
const RATE = 44100, near = (a, b, by, what) => assert.ok(Math.abs(a - b) <= by, `${what ?? ''} ${a} should be ${b}`);
let seed = 7; const noise = () => (seed = seed * 16807 % 2147483647) / 1073741823.5 - 1;
// parts: [from, to, how loud], and drums: [when, how loud], which die away in a fifth of a second
const make = (sec, parts, drums = []) => { const d = new Float32Array(sec * RATE); for (const [a, b, v] of parts) for (let i = a * RATE | 0; i < b * RATE; i++) d[i] += noise() * v; for (const [t, v] of drums) for (let i = Math.round(t * RATE), k = 0; i < d.length && k < RATE; i++, k++) d[i] += v * Math.exp(-k / RATE * 7) * (k % 90 < 45 ? 1 : -1); return [d, d]; };

// from `first` on a drum every half second, up to the end
const band = (first, v, sec = 20) => Array.from({ length: Math.floor((sec - first) * 2) }, (_, i) => [first + i / 2, v]);

test('the first big hit is found to the millisecond', () => {
  near(firstHit(make(20, [[0, 20, .004]], band(1.25, .7)), RATE), 1.25, .001, 'after a quiet start');
  near(firstHit(make(20, [[0, 3.10, .09], [3.13, 20, .3]], band(3.13, .6)), RATE), 3.13, .001, 'after a short stop');
  near(firstHit(make(20, [[0, 20, .02]], [[.5, .08], ...band(6.4, .8)]), RATE), 6.4, .001, 'a soft tap before it does not count');
});
test('a clip that begins in the middle of the music does not begin with a hit, a whole song may', () => {
  const s = make(20, [[0, 20, .3]], [[.9, .95]]); s[0].fill(0, .86 * RATE | 0, .9 * RATE | 0);
  near(firstHit(s, RATE, { cut: true }), .9, .001, 'clip'); near(firstHit(s, RATE), 0, .001, 'song');
});
test('without a hit it is the first moment there is anything to hear', () => {
  const s = make(20, []); for (let i = RATE * 2; i < s[0].length; i++) s[0][i] = noise() * Math.min(.4, (i / RATE - 2) * .05); near(firstHit(s, RATE), 2.2, .3); assert.equal(firstHit(make(3, []), RATE), 0, 'nothing at all');
});

// a page's audio clock, as far as a reel uses it
const clock = () => { const nodes = [], param = () => ({ set: [], setValueAtTime(v, t) { this.set.push([v, t]); }, linearRampToValueAtTime() {}, setTargetAtTime() {}, cancelScheduledValues() {} });
  return { currentTime: 0, nodes, createGain: () => ({ gain: param(), connect: x => x }), createBufferSource() { const n = { playbackRate: param(), connect: x => x, start(at, pos) { Object.assign(n, { at, pos }); }, stop(t) { n.end = t; } }; nodes.push(n); return n; } }; };
const reel = cx => new Reel(cx, {}, { numberOfChannels: 2, sampleRate: RATE, duration: 20, getChannelData: i => S[i] }), S = make(20, [[0, 20, .004]], band(1.25, .7));
const landing = (n, hit) => n.at + hit - n.pos;   // when the hit is heard

test('the hit lands exactly on the bang, however early or late it is asked for', () => {
  const cx = clock(), r = reel(cx); near(r.hit, 1.25, .001); r.lay(13.0769); let n = cx.nodes.at(-1); near(landing(n, r.hit), 13.0769, 1e-9); assert.ok(n.at < 13.0769 && n.pos < r.hit, 'its front is whole');
  cx.currentTime = 5; r.lay(5.02); assert.ok(cx.nodes[0].end < cx.nodes[0].at, 'the first plan is off'); n = cx.nodes.at(-1); near(landing(n, r.hit), 5.02, 1e-9, 'skipped'); assert.ok(n.at > 5 && n.pos <= r.hit);
  r.lay(4.9); n = cx.nodes.at(-1); near(landing(n, r.hit), 4.9, 1e-9, 'asked too late: it is as far on as it should be'); assert.ok(n.at > 5 && n.pos > r.hit);
});
test('it knows where it is, also while it runs down like a tape', () => {
  const cx = clock(), r = reel(cx); r.lay(2); assert.equal(r.paused, false); cx.currentTime = 1; near(r.currentTime, r.hit, .009, 'not begun'); cx.currentTime = 3; near(r.currentTime, r.hit + 1, 1e-9);
  r.playbackRate = .5; cx.currentTime = 4; near(r.currentTime, r.hit + 1.5, 1e-9); r.playbackRate = 1; cx.currentTime = 4.5; near(r.currentTime, r.hit + 2, 1e-9); cx.currentTime = 99; assert.equal(r.currentTime, 20);
});
test('it says when it is over, but not when it was stopped', () => {
  const cx = clock(), r = reel(cx); let over = 0; r.ended = () => over++; r.lay(2); const n = cx.nodes.at(-1), done = n.onended; r.drop(); assert.equal(n.onended, null); done(); assert.equal(over, 0); r.lay(3); cx.nodes.at(-1).onended(); assert.equal(over, 1); assert.equal(r.paused, true);
});
