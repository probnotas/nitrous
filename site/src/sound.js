// How the music sounds from where you are. In the wide shot it plays in the room: out of the two speakers, with the hard white walls around it. Behind his eyes it is all yours: close, wide, with all of its bass.
// On the way in it is pulled under, as if through a wall, and opens up as you land.
import { SPEAKERS as TALLER } from './tall.js';
const ROOM = [[-3.26, 4.46], [0, 4.11], [-7.3, 7]], SPEAKERS = [[-.9, .95 + TALLER, -.85], [.8, .95 + TALLER, -.85]], EAR = [0, 1.12, 3.3], SPEED = 343, TAIL = .85;   // metres, metres a second, and how long the room rings

// what the room does to a clap: every wall mirrors the speakers, and the mirrors mirror each other. After that it all runs together into a tail that gets darker as it fades
function ring(cx) {
  const rate = cx.sampleRate, n = Math.ceil(rate * TAIL * 1.1), out = cx.createBuffer(2, n, rate), [L, R] = [out.getChannelData(0), out.getChannelData(1)], near = Math.hypot(...EAR.map((v, i) => v - SPEAKERS[0][i])); let s = 11; const rnd = () => (s = s * 16807 % 2147483647) / 1073741823.5 - 1;
  for (const S of SPEAKERS) for (let a = -2; a <= 2; a++) for (let b = -2; b <= 2; b++) for (let c = -2; c <= 2; c++) {
    const hits = Math.abs(a) + Math.abs(b) + Math.abs(c); if (!hits || hits > 4) continue; const at = [a, b, c].map((k, i) => { const [lo, hi] = ROOM[i], w = hi - lo; return k % 2 ? lo + w * (k + 1) - (S[i] - lo) : S[i] + w * k; });
    const d = at.map((v, i) => v - EAR[i]), far = Math.hypot(...d), i = Math.round((far - near) / SPEED * rate); if (i < 1 || i >= n) continue; const g = .5 * .80 ** hits * near / far * (hits % 2 ? 1 : .9), side = d[0] / far, l = Math.sqrt(.5 * (1 - side)), r = Math.sqrt(.5 * (1 + side)), late = Math.round(side * 14);
    L[Math.min(n - 1, i + Math.max(0, late))] += g * l; R[Math.min(n - 1, i + Math.max(0, -late))] += g * r; }
  let l = 0, r = 0; for (let i = 0; i < n; i++) { const t = i / rate, dark = .62 * Math.exp(-t * 4.2) + .10, g = .050 * Math.min(1, t / .035) * Math.exp(-6.9 * t / TAIL); l += (rnd() - l) * dark; r += (rnd() - r) * dark; L[i] += l * g / Math.sqrt(dark); R[i] += r * g / Math.sqrt(dark); }
  return out; }

export class Sound {
  // cx: the page's sound. src: where the music comes from
  constructor(cx, src) {
    this.cx = cx; const gain = v => { const g = cx.createGain(); g.gain.value = v; return g; }, filter = (type, f, q = .707, g = 0) => { const b = cx.createBiquadFilter(); b.type = type; b.frequency.value = f; b.Q.value = q; b.gain.value = g; return b; };
    this.an = cx.createAnalyser(); this.an.fftSize = 2048; this.an.smoothingTimeConstant = 0; this.vol = gain(0); const both = gain(1); both.channelCount = 2; both.channelCountMode = 'explicit'; src.connect(both);
    // headphones without a wire play everything a moment later. What the page listens to waits just as long, so the light lands with the drum you hear
    this.wait = cx.createDelay(.6); this.late = 0; src.connect(this.wait).connect(this.an);
    // what is close: tone, bass, air, and how far left and right are apart
    this.tone = filter('lowpass', 9000, .9); this.bass = filter('lowshelf', 88, .7, -2); this.shine = filter('highshelf', 8500, .7, 0); const cut = cx.createChannelSplitter(2), join = cx.createChannelMerger(2); this.own = [gain(.7), gain(.7)]; this.other = [gain(.3), gain(.3)]; this.dry = gain(.6);
    both.connect(this.tone); this.tone.connect(this.bass).connect(this.shine).connect(cut); for (const i of [0, 1]) { cut.connect(this.own[i], i); cut.connect(this.other[i], i); this.own[i].connect(join, 0, i); this.other[i].connect(join, 0, 1 - i); } join.connect(this.dry);
    // the room around it
    const mono = gain(1), hall = cx.createConvolver(); mono.channelCount = 1; mono.channelCountMode = 'explicit'; hall.normalize = false; hall.buffer = ring(cx); this.wet = gain(.5); const soft = filter('lowpass', 5200, .5), thin = filter('highpass', 140, .5); this.tone.connect(mono).connect(thin).connect(soft).connect(hall).connect(this.wet);
    // small speakers can't play the deepest notes. Their overtones, quietly added, let you hear them anyway
    const deep = [filter('lowpass', 105), filter('lowpass', 105)], bite = cx.createWaveShaper(), k = 1024; bite.curve = Float32Array.from({ length: k }, (_, i) => { const x = i / (k - 1) * 2 - 1; return Math.tanh(3.2 * x) * .8 + .35 * x * x; }); this.over = gain(.1); both.connect(deep[0]).connect(deep[1]).connect(bite).connect(filter('highpass', 115)).connect(filter('lowpass', 390)).connect(this.over);
    // nothing gets louder than it may
    const safe = cx.createDynamicsCompressor(), level = gain(.93); Object.entries({ threshold: -3.5, knee: 4, ratio: 12, attack: .003, release: .14 }).forEach(([p, v]) => { safe[p].value = v; }); this.safe = safe; for (const g of [this.dry, this.wet, this.over]) g.connect(safe); this.out = gain(1); safe.connect(level).connect(this.vol).connect(this.out).connect(cx.destination);
  }
  // e: how far the camera is on its way in, 0 to 1. big: 1 while the word fills the screen at the end of the opening. There the song is as close as it gets, and the room takes over as the camera flies through
  place(e, big = 0) {
    const late = Math.min(.5, Math.max(0, (this.cx.outputLatency || 0) - .05)); if (Math.abs(late - this.late) > .02) this.wait.delayTime.value = this.late = late;
    if (e === this.e && big === this.big) return; this.e = e; this.big = big; const t = this.cx.currentTime, mix = (a, b, x) => a + (b - a) * x, step = (a, b) => { const x = Math.min(1, Math.max(0, (e - a) / (b - a))); return x * x * (3 - 2 * x); }, to = (p, v, slow = .03) => p.setTargetAtTime(v, t, slow), near = Math.max(big, step(.55, 1)), under = Math.min(step(.06, .45), 1 - step(.80, 1)) * (1 - big), w = mix(.45, 1.22, near);
    to(this.tone.frequency, mix(9000, 20500, near) * Math.exp(-3 * under)); to(this.tone.Q, .7 + .5 * under); to(this.bass.gain, mix(-1.5, 3.4, near)); to(this.shine.gain, mix(-1.5, 1.8, near)); for (const i of [0, 1]) { to(this.own[i].gain, (1 + w) / 2); to(this.other[i].gain, (1 - w) / 2); }
    to(this.dry.gain, mix(.44, .84, near) * (1 - .45 * under) * (1 + .45 * big)); to(this.wet.gain, mix(.26, .04, near) * (1 + .15 * under)); to(this.over.gain, mix(.07, .16, near) * (1 - .6 * under)); }
  get gas() { const { cx } = this, n = cx.sampleRate * 1.6 | 0; if (!this.noise) { this.noise = cx.createBuffer(1, n, cx.sampleRate); const d = this.noise.getChannelData(0); for (let i = 0; i < n; i++) d[i] = Math.random() * 2 - 1; } return this.noise; }
  // gas builds up behind the valve: it rises over the last beats of a song and is let go at `when`, with the next one. Gives a way to call it off
  rise(when, long, loud) {
    const { cx } = this, t = Math.max(cx.currentTime + .005, when - long), s = cx.createBufferSource(), b = cx.createBiquadFilter(), g = cx.createGain(); s.buffer = this.gas; s.loop = true; b.type = 'bandpass'; b.Q.value = 1.1; b.frequency.setValueAtTime(380, t); b.frequency.exponentialRampToValueAtTime(5200, when);
    g.gain.setValueAtTime(.0004, t); g.gain.exponentialRampToValueAtTime(loud, when - .02); g.gain.exponentialRampToValueAtTime(.0002, when + .16); s.connect(b).connect(g).connect(this.safe); s.start(t); s.stop(when + .2); return () => { const now = cx.currentTime; g.gain.cancelScheduledValues(0); g.gain.setTargetAtTime(0, now, .03); s.stop(now + .2); }; }
  // the valve opens: a breath of gas, just loud enough to come through the music
  gasp(loud = .2) {
    const { cx } = this, t = cx.currentTime + .01;
    const s = cx.createBufferSource(), b = cx.createBiquadFilter(), g = cx.createGain(); s.buffer = this.gas; b.type = 'bandpass'; b.Q.value = .6; b.frequency.setValueAtTime(5200, t); b.frequency.exponentialRampToValueAtTime(1500, t + 1.3); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(loud, t + .035); g.gain.exponentialRampToValueAtTime(loud * .32, t + .30); g.gain.exponentialRampToValueAtTime(.0002, t + 1.45); s.connect(b).connect(g).connect(this.safe); s.start(t); s.stop(t + 1.5); }
}
