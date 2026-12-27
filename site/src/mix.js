// From one song into the next. Apple's clips are 30 seconds out of the middle of a song: they begin and end in mid-air. So a clip is let go on the last bar line it has, and the next one comes in right there, with its first strong beat. The beat never stops.
// On the way there the old one loses its bass, what is left of it drifts off into a big white hall, and a breath of gas builds up over its last bar and is let go when the new one lands.
const HALL = 2.3, SPARE = .12;   // seconds: how long the hall rings, and how much of a clip has to be left after its last bar
// how many whole bars a clip has, from its first strong beat on, and when the last one is over
export const bars = (s, long) => Math.floor((long - SPARE - s.beat) * s.bpm / 240);
export const leave = (s, long) => s.beat + bars(s, long) * 240 / s.bpm;
// the song is at t. When does its next beat come that is at least `soon` away? In a slow song the half ones will do
export const nextBeat = (t, first, beat, soon) => { const step = beat > .5 ? beat / 2 : beat; return first + Math.ceil((t + soon - first) / step - 1e-6) * step; };

// out: where the sound goes to. Gives the way in
export function hall(cx, out) {
  const rate = cx.sampleRate, n = Math.ceil(rate * HALL), b = cx.createBuffer(2, n, rate); let s = 23; const rnd = () => (s = s * 16807 % 2147483647) / 1073741823.5 - 1;
  for (const c of [0, 1]) { const d = b.getChannelData(c); let l = 0; for (let i = 0; i < n; i++) { const t = i / rate, dark = .55 * Math.exp(-t * 2.2) + .06; l += (rnd() - l) * dark; d[i] = l / Math.sqrt(dark) * Math.min(1, t / .03) * Math.exp(-6.9 * t / HALL); } }
  const way = cx.createGain(), thin = cx.createBiquadFilter(), room = cx.createConvolver(), loud = cx.createGain(); thin.type = 'highpass'; thin.frequency.value = 260; room.buffer = b; loud.gain.value = .85; way.connect(thin).connect(room).connect(loud).connect(out); return way; }

// What a song goes through on its way out. While it just plays nothing in here changes it
const FLAT = { low: 10, high: 22000 };
export class Strip {
  constructor(cx, out, hall) {
    this.cx = cx; this.in = cx.createGain(); const f = (type, v) => { const b = cx.createBiquadFilter(); b.type = type; b.frequency.value = v; b.Q.value = .5; return b; }; this.low = f('highpass', FLAT.low); this.high = f('lowpass', Math.min(FLAT.high, cx.sampleRate / 2)); this.level = cx.createGain(); this.send = cx.createGain(); this.send.gain.value = 0;
    this.in.connect(this.low).connect(this.high); this.high.connect(this.level).connect(out); this.high.connect(this.send).connect(hall); }
  // from wherever it is now, softly
  to(p, v, slow = .012) { const t = this.cx.currentTime, now = p.value; p.cancelScheduledValues(0); p.setValueAtTime(now, t); p.setTargetAtTime(v, t, slow); }
  open() { this.to(this.level.gain, 1); this.to(this.send.gain, 0); this.to(this.low.frequency, FLAT.low); this.to(this.high.frequency, Math.min(FLAT.high, this.cx.sampleRate / 2)); }
  shut() { this.to(this.level.gain, 0, .004); this.to(this.send.gain, 0, .004); }
  // somebody picked another song, and that one is still on its way: this one goes behind a wall at once
  under() { this.to(this.high.frequency, 620, .06); this.to(this.level.gain, .72, .08); }
  // over `long` seconds, and gone at `when`: just before it, so that its own next beat is not heard any more
  go(when, long, wash = .8) {
    const t = this.cx.currentTime, a = Math.max(t, when - long), { low, level, send } = this; for (const p of [low.frequency, level.gain, send.gain]) { const now = p.value; p.cancelScheduledValues(0); p.setValueAtTime(now, t); p.setValueAtTime(now, a); }
    low.frequency.linearRampToValueAtTime(35, a + long * .12); low.frequency.exponentialRampToValueAtTime(480, when - .02); level.gain.linearRampToValueAtTime(level.gain.value * .82, when - .032); level.gain.linearRampToValueAtTime(0, when - .003); send.gain.linearRampToValueAtTime(wash * .30, a + long * .5); send.gain.linearRampToValueAtTime(wash, when - .032); send.gain.linearRampToValueAtTime(0, when - .003); }
  end() { this.shut(); setTimeout(() => { for (const n of [this.in, this.low, this.high, this.level, this.send]) n.disconnect(); }, 120); }
}
