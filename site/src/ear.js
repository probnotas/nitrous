// Listens to the song the way a body does: how much bass there is right now, when a drum lands and which kind, how full the music is, and when the bass comes back after a quiet moment.
// Every song and clip has its own loudness, so all of it is measured against the loudest this song has been in the last while. 0 is nothing, 1 is as much as it gets.
const sat = x => x < 0 ? 0 : x > 1 ? 1 : x, dB = p => 10 * Math.log10(p + 1e-12), CUT = [35, 70, 125, 250, 500, 1000, 2200, 4500, 9000, 14000], N = CUT.length - 1;
const LEAST = .35;    // seconds between two hits. Keeps the light under three pulses a second, which is safe for everybody's eyes
const DEEP = [1.25, 1.25, .75, .2, 0, 0, .1, .1, 0], SHARP = [0, 0, .25, .45, .6, .8, .9, .9, .7];   // how much each part of the sound counts for a kick, and for a snare or a clap

export class Ear {
  constructor() { this.bands = new Float32Array(N); this.slow = new Float32Array(N); this.fresh(); }
  fresh() { this.low = this.mid = this.high = this.full = this.kick = this.snap = 0; this.top = { low: -40, mid: -46, high: -62, all: -27 }; this.first = true; this.all = -60; this.usual = 6; this.was = 0; this.since = 9; this.thin = 0; this.heard = 0; this.drop = false; this.drums = 0; }
  // an: the page's analyser. Afterwards low, mid and high follow the sound; kick and snap are the strength of a drum that landed just now, or 0; drop is true in the moment the bass comes back. drums is near 1 while there are drums and bass, and near 0 while a guitar or a voice is on its own
  hear(an, dt) { if (!this.d || this.d.length !== an.frequencyBinCount) this.d = new Float32Array(an.frequencyBinCount); an.getFloatFrequencyData(this.d); this.take(this.split(this.d, an.context.sampleRate / 2 / this.d.length), dt); }
  split(d, hz) { for (let b = 0; b < N; b++) { let s = 0; for (let i = Math.max(1, Math.round(CUT[b] / hz)), to = Math.max(i + 1, Math.round(CUT[b + 1] / hz)); i < to; i++) s += 10 ** (d[i] / 10); this.bands[b] = s; } return this.bands; }
  take(P, dt) {
    const sum = (a, b) => { let s = 0; for (let i = a; i < b; i++) s += P[i]; return dB(s); }, L = sum(0, 2), M = sum(3, 7), H = sum(7, 9), A = sum(0, 9), T = this.top; this.heard += dt; this.since += dt; this.kick = this.snap = 0; this.drop = false;
    // the loudest lately. It sinks slowly, so a quiet part stays quiet for a while
    for (const [k, v] of [['low', L], ['mid', M], ['high', H]]) T[k] = Math.max(T[k] - .35 * dt, v, -75);
    const ease = (was, now, down) => now > was ? was + (now - was) * Math.min(1, dt * 45) : was + (now - was) * Math.min(1, dt * down), low = sat(1 + (L - T.low) / 20) ** 1.4; this.low = ease(this.low, low, 7); this.mid = ease(this.mid, sat(1 + (M - T.mid) / 22) ** 1.4, 6); this.high = ease(this.high, sat(1 + (H - T.high) / 20) ** 1.6, 14);
    this.all += (A - this.all) * Math.min(1, dt / (this.heard < 1 ? .25 : 1.1)); T.all = Math.max(T.all - .06 * dt, this.all); this.full = sat(1 + (this.all - T.all) / 11);
    // a hit: many parts of the sound jump up at once, well above where they just were and more than is usual in this song
    let deep = 0, sharp = 0; for (let b = 0; b < N; b++) { const v = Math.max(dB(P[b]), -80); if (this.first) this.slow[b] = v; const jump = v - this.slow[b], up = Math.min(14, Math.max(0, jump - 1)); this.slow[b] += jump * Math.min(1, dt * (jump > 0 ? 17 : 11)); deep += up * DEEP[b]; sharp += up * SHARP[b]; } this.first = false;
    const hit = Math.max(deep, sharp * .72), loud = this.all > T.all - 16, bass = loud ? sat((L - A + 14) / 8) : 0; this.drums += (bass - this.drums) * Math.min(1, dt * (bass > this.drums ? 9 : .7)); this.usual += (hit - this.usual) * Math.min(1, dt / 1.6);
    if (loud && this.since > LEAST && hit > 7 + 1.35 * this.usual && hit < this.was + 40) { const s = sat(.42 + (hit - this.usual) / 42); if (deep >= sharp * .72) this.kick = s; else this.snap = s; this.since = 0; if (this.thin > 1.3 && this.heard > 2.5 && low > .55) { this.drop = true; this.kick = this.kick || s; this.snap = 0; } }
    this.was = hit; this.thin = this.low < .30 ? this.thin + dt : this.kick || this.low > .6 ? 0 : this.thin; }
}
