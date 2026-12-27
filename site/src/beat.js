// Knows where the beat is. `beats` counts them and is a whole number right on one, for the smoke and his hands. `swing` is for his nod, one every two beats, on the strong one, and never jerks.
// `count` is the song's own beat, 0 on its first strong one, for his head (nods.js).
// How fast a song goes is known (bpm in album.json). In Apple's clips it was also measured when the first strong beat comes (beat, in seconds; scripts/look/find.js), so there the song's own clock says it all.
// In any other file it listens for where the strong beats fall and leans towards that gently
const RATE = 50, KEEP = 10 * RATE;
export const SCREEN = .018;   // seconds a picture needs to get on the screen. Whatever goes with a sound is drawn that much before you hear it
export class Beat {
  constructor() { this.swing = this.beats = this.count = this.level = 0; this.env = new Float32Array(KEEP); this.fresh(120); }
  fresh(bpm, first = null) { this.every = 120 / bpm; this.first = first ?? null; this.lost(); }
  lost() { this.n = this.left = this.peak = this.ask = this.off = this.offBeat = 0; this.old = this.from = null; this.env.fill(0); }
  // t: how far the song is, in seconds
  hear(data, dt, t) {
    // how much louder each part of the sound got since the last look. A kick or a snare is a jump in many of them
    let up = 0; if (this.old) { for (let k = 2; k < 8; k++) up += 2.2 * Math.max(0, data[k] - this.old[k]); for (let k = 8; k < 200; k += 3) up += .16 * Math.max(0, data[k] - this.old[k]); this.old.set(data); } else this.old = data.slice();
    this.level = (data[2] + data[3] + data[4] + data[5]) / 1020; this.first === null ? this.step(up, dt) : this.follow(t, dt);
  }
  // the count goes on from where it was, whatever song comes next
  follow(t, dt) { const at = (t - this.first) / this.every; this.from ??= Math.round(this.swing - at); this.beats = (at + this.from) * 2; this.count = at * 2; this.swing += dt / this.every; this.swing += (at + this.from - this.swing) * Math.min(1, dt * 5); }
  step(up, dt) {
    const lean = this.off * Math.min(1, dt * 1.7); this.off -= lean; this.swing += dt / this.every + lean; const slip = this.offBeat * Math.min(1, dt * 1.7); this.offBeat -= slip; this.beats += 2 * dt / this.every + slip; this.count = this.beats; this.peak = Math.max(this.peak, up); this.left += dt * RATE; const m = Math.min(12, Math.floor(this.left)); if (!m) return;
    this.left -= m; for (let i = 0; i < m; i++) this.env[this.n++ % KEEP] = i === m - 1 ? this.peak : 0; this.peak = 0; if (this.n > 1.5 * RATE && (this.ask -= m) < 0) { this.ask = RATE * .4; this.find(); }
  }
  find() {
    // e[i]: how strong the jump was i steps ago, compared with what goes on around it
    const N = Math.min(this.n, KEEP), raw = i => this.env[(this.n - 1 - i + KEEP * 4) % KEEP], e = new Float32Array(N), w = 12; let near = 0; for (let i = 0; i < Math.min(w, N); i++) near += raw(i);
    for (let i = 0; i < N; i++) { e[i] = Math.max(0, raw(i) - 1.15 * near / (Math.min(i + w, N) - Math.max(0, i - w))); if (i + w < N) near += raw(i + w); if (i - w >= 0) near -= raw(i - w); }
    const at = i => { const a = Math.floor(i), f = i - a; return a >= 0 && a + 1 < N ? e[a] * (1 - f) + e[a + 1] * f : 0; }, P = this.every * RATE, now = (this.swing + this.off - Math.floor(this.swing + this.off)) * P;
    // a: how long ago the last strong beat was. The one it goes by already has to be beaten clearly, more so the longer it has held
    const hold = Math.min(1.75, 1.15 + .05 * this.n / RATE); let best = 0, top = 0; for (let a = 0; a < P; a++) { let v = 0; for (let j = 0, i = a; i < N; i += P, j++) v += (at(i) + .6 * at(i + 1) + .6 * at(i - 1)) * .95 ** j; let d = Math.abs(a - now); d = Math.min(d, P - d); if (d < .1 * P) v *= hold; if (v > top) { top = v; best = a; } }
    if (top > 0) { let d = best / P - (this.swing - Math.floor(this.swing)); d -= Math.round(d); this.off = d; d = 2 * best / P - this.beats; this.offBeat = d - Math.round(d); }   // when it finds that the other of two beats is the strong one, the beats themselves stay where they are
  }
}
