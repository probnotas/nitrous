// The song that comes in on the bang of the opening. An audio element starts when it gets round to it, a little later every time. This one is held in memory and laid on the same audio clock as the bang, so both land on the same sample, however busy the page is.
// And it comes in with its first big hit, not with whatever leads up to it. The deck uses it like the page's audio element. Once somebody stops the song or winds it, that element goes on from there.
// Every song that follows another one comes on a reel too, so that it lands right on the beat (mix.js)
const dB = x => 10 * Math.log10(x + 1e-10), RUN = .008;   // RUN: how much of what is before the hit is kept, seconds, so that its front stays whole

// When does the first big hit come? In seconds. That is where a song gets a lot louder from one moment to the next, and about as loud as it ever is. sound: one array for each channel. cut: it begins in the middle of the music, so its beginning is no hit.
// A song without one that soon: the first moment there is anything to hear
export function firstHit(sound, rate, { cut = false, within = 15 } = {}) {
  const n = Math.round(rate / 1000), N = Math.floor(sound[0].length / n), sum = new Float64Array(N + 1), k = sound.length * Math.ceil(n / 4);   // how loud every millisecond is. Every fourth sample will do
  for (let i = 0; i < N; i++) { let s = 0; for (const c of sound) for (let j = i * n, to = j + n; j < to; j += 4) s += c[j] * c[j]; sum[i + 1] = sum[i] + s / k; }
  const mean = (a, b) => (sum[Math.min(b, N)] - sum[Math.max(a, 0)]) / (b - a), jump = i => dB(mean(i, i + 60)) - dB(mean(i - 40, i)), all = []; for (let i = 0; i + 60 <= N; i += 30) all.push(mean(i, i + 60)); all.sort((a, b) => a - b); const loud = dB(all[Math.floor(all.length * .85)] ?? 0), end = Math.min(N - 60, within * 1000);
  let at = -1; for (let i = cut ? 60 : 0; i < end; i++) if (jump(i) > 9 && dB(mean(i, i + 60)) > loud - 6) { at = i; for (let j = i + 1; j < i + 40 && j < end; j++) if (jump(j) > jump(at)) at = j; break; }
  if (at < 0) for (let i = 0; i < N; i++) if (dB(mean(i, i + 5)) > loud - 30) { at = i; break; }
  // and to the sample: the first one that stands out
  const from = Math.max(0, at - 6) * n, to = Math.min(sound[0].length, (at + 40) * n); let top = 0; for (const c of sound) for (let i = from; i < to; i++) top = Math.max(top, Math.abs(c[i])); for (let i = from; i < to; i++) for (const c of sound) if (Math.abs(c[i]) > .3 * top) return i / rate; return 0;
}

export class Reel {
  static async fetch(url) { const r = await fetch(url); if (!r.ok) throw new Error(url + ': ' + r.status); return r.arrayBuffer(); }
  // sound: the song, unpacked. out: where it goes to. cut: it begins in the middle of the music
  constructor(cx, out, sound, cut) { Object.assign(this, { cx, out, sound, cut, node: null, on: false, at: 0, pos: 0, rate: 1 }); }
  // its first big hit, looked for when somebody asks
  get hit() { const { sound: s } = this; return this.hit_ ??= firstHit(Array.from({ length: s.numberOfChannels }, (_, i) => s.getChannelData(i)), s.sampleRate, { cut: this.cut }); }
  get duration() { return this.sound.duration; }
  get paused() { return !this.node; }
  get currentTime() { return Math.min(this.duration, this.pos + Math.max(0, this.cx.currentTime - this.at) * this.rate); }
  get playbackRate() { return this.rate; }
  set playbackRate(v) { this.pos = this.currentTime; this.at = Math.max(this.at, this.cx.currentTime); this.rate = v; this.node?.playbackRate.setValueAtTime(v, this.at); }
  // one spot of the song, its hit if nothing else is said, comes at `when`, on the audio clock. run: how much is heard before that, faded in. If it is too soon for that, it starts a little further on, but never late
  lay(when, spot = this.hit, run = RUN) {
    this.drop(); const { cx } = this, at = this.at = Math.max(when - Math.min(run, spot), cx.currentTime + .003), s = this.node = cx.createBufferSource(), g = this.gain = cx.createGain(); this.pos = spot + at - when; this.rate = 1; s.buffer = this.sound; s.connect(g).connect(this.out);
    g.gain.setValueAtTime(0, at); g.gain.linearRampToValueAtTime(1, at + run / 4); s.onended = () => { if (this.node === s) { this.node = null; this.ended?.(); } }; s.start(at, this.pos); }
  // when, on the audio clock, does it get to a certain spot?
  meets(spot) { return this.at + (spot - this.pos) / this.rate; }
  drop() { const { node: s, gain: g, cx } = this; this.node = null; if (!s) return; s.onended = null; g.gain.cancelScheduledValues(0); g.gain.setTargetAtTime(0, cx.currentTime, .004); s.stop(cx.currentTime + .03); }
}
