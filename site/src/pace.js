// How sharp the picture is drawn. 1 is as sharp as the screen shows it; a slow machine gets less detail instead of a stutter.
// The white room, the room with its lights on and the opening cost very different amounts of work, so each has a sharpness of its own, and it changes over together with the lights
export const GOOD = 12; const LOW = .6, LOWEST = .5;   // ms a picture may take on its own for a smooth 60 a second: the browser needs some of the 16 too. LOW: less sharp than this only if it would stutter badly
const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
export class Pace {
  constructor() { this.fit = [1, 1, 1]; this.on = 0; this.wait = [5, 5, 5]; this.screen = 1000 / 60; this.last = null; this.fresh(); }
  // a new beginning. The first pictures after that don't count: a song that starts has a lot to set up
  fresh() { this.times = []; this.skip = 15; this.since = 0; this.before = null; }
  get sharp() { return this.fit[this.on]; }
  // Behind the loading screen: what one picture costs, in ms, at full sharpness and at a smaller one. on: 0 the white room, 1 the lights, 2 the opening
  learn(on, full, small, at) { const more = Math.max(.01, (full - small) / (1 - at * at)), rest = full - more; this.fit[on] = full <= GOOD ? 1 : clamp(Math.sqrt(Math.max(0, GOOD - rest) / more), LOW, 1); return this.fit[on]; }
  // how long a picture takes now, leaving out the slowest ones: a hiccup says nothing about the machine
  mean() { const l = [...this.times].sort((a, b) => a - b), n = Math.max(1, Math.floor(l.length * .85)); let s = 0; for (let i = 0; i < n; i++) s += l[i]; return s / n; }
  // Before every picture. t: now, in ms. Says whether the sharpness has changed
  tick(t, on, hidden) {
    const d = t - (this.last ?? t); this.last = t;
    if (on !== this.on) { const was = this.sharp; this.on = on; this.fresh(); return this.sharp !== was; }
    if (d <= 0 || d > 400 || hidden) return false;
    if (this.skip > 0) { this.skip--; return false; }
    this.times.push(Math.min(d, 120)); const n = this.times.length; if (n !== 40 && n < 90) return false;
    const mean = this.mean(); if (n < 90 && mean < 1.6 * this.screen) return false;
    this.times = []; this.since++; const now = this.sharp, to = v => { this.fit[on] = v; this.since = 0; this.skip = 5; return v !== now; };
    if (mean < .9 * this.screen) this.screen = Math.max(1000 / 60, mean);
    // too slow: less detail, step by step. before: how it was when this began
    if (mean > 1.2 * this.screen && now > LOW || mean > 1.6 * this.screen && now > LOWEST) { if (!this.before) { if (this.since < 4) this.wait[on] = Math.min(64, this.wait[on] * 2); this.before = [mean, now]; } return to(Math.max(now > LOW ? LOW : LOWEST, now * clamp(Math.sqrt(GOOD / mean), .72, .92))); }
    // Has that helped? If not, then it is the screen that is slow, or something else keeps the machine busy, and it goes back up. Only judged at the end: a screen shows pictures in fixed steps, so one step less may change nothing yet
    if (this.before) { const [ms, sharp] = this.before; this.before = null; if (mean > ms * .94) { this.screen = Math.max(this.screen, mean); return to(sharp); } }
    // all is well: try a little more, and wait longer each time that was too much
    if (mean < 1.12 * this.screen && now < 1 && this.since > this.wait[on]) return to(Math.min(1, now * 1.12));
    return false;
  }
}
