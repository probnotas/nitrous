// How his head goes with a song. For Apple's clips it is worked out before the song plays, so that his head is already up when the beat drops.
// A guitar or a voice on its own: slowly, once in four beats. With the drums in: once in two. When the beat drops he goes with every single beat, a deep one and a light one in turn, for four bars. After that it is two and two: as before, and lively again.
// A slow song has so much time between its beats that he counts them double
export const CALM = 0, GROOVE = 1, FULL = 2;
const rnd = n => { const x = Math.sin(n * 127.1) * 43758.5453; return x - Math.floor(x); }, turn = x => .5 - .5 * Math.cos(Math.PI * x), TOP = .55;   // TOP: he is a little quicker on the way down than on the way up

// Which of the three is it, bar by bar? feel: how strong the bass is on every beat, 0 to 9 (album.json, measured by scripts/look/feel.js)
export function levels(feel) {
  const d = [...feel].map(Number), n = Math.ceil(d.length / 4), strong = Array.from({ length: n }, (_, j) => { const b = d.slice(j * 4, j * 4 + 4).sort((a, c) => c - a); return (b[0] + (b[1] ?? b[0])) / 2; });
  // one weak bar between two strong ones is how the bass line goes, no quiet part
  const s = strong.map((v, j) => j && j < n - 1 ? Math.max(v, Math.min(strong[j - 1], strong[j + 1])) : v); let now = CALM;
  return s.map((v, j) => { const one = d[j * 4]; if (now === FULL && v >= 6) return FULL; return now = v >= 8 && one >= 6 ? FULL : v >= 6 && (one >= 5 || now === GROOVE) ? GROOVE : CALM; }); }

// Every nod of a clip. at: the beat it is lowest on, long: how many beats until the next one, deep: how far down it goes, top: how far down his head still is when it is up again. last: the bar in which the next song takes over
export function plan(feel, bpm, last = Infinity) {
  const lv = levels(feel), slow = bpm < 110, out = [], add = (at, ...all) => { let b = at; for (const [long, deep, top = 0] of all) { const x = rnd(b * 3.7 + feel.length); out.push({ at: b, long, deep: deep * (.90 + .2 * x), top }); b += long; } }; let since = 0;
  lv.forEach((l, j) => {
    const at = j * 4, drop = l === FULL && lv[j - 1] !== FULL; since = j && l === lv[j - 1] ? since + 1 : 0;
    // the bar before a drop, or before the next song: his head goes up for all of it, and comes down with the beat
    if (j + 1 === last || l !== FULL && lv[j + 1] === FULL) return slow ? add(at, [2, .95], [2, .9, -.10]) : add(at, [4, drop ? 1.2 : .95, -.12]);
    if (l === CALM) return slow ? add(at, [2, .85], [2, .8]) : add(at, [4, .95]);
    if (l === GROOVE) return add(at, [2, 1], [2, rnd(at) < .16 ? .55 : .94]);
    if (since > 3 && (since < 8 || since & 2)) return slow ? add(at, [2, 1.1], [2, 1]) : add(at, [2, 1.1], [2, 1.02]);
    add(at, [1, drop ? 1.32 : 1.08, .36], [1, .67, .22], [1, 1, .36], [1, .65, .20]); });
  return out; }

export class Nods {
  constructor() { this.n = this.sway = this.value = this.slip = 0; this.before = { deep: 0, top: 0 }; this.fresh(null); }
  // another song. list: what plan() made of it. Without one he goes by what he hears
  fresh(list) { this.list = list ?? []; this.live = !list; this.base = null; this.hot = 0; }
  // b: how many beats of this song have gone by since its first strong one. beat: how long one lasts, in seconds
  go(dt, b, beat, ear) {
    if (this.live) this.listen(b, ear); const l = this.list; let i = Math.max(0, Math.min(l.length - 1, this.i ?? 0)); while (i + 1 < l.length && l[i + 1].at <= b) i++; while (i > 0 && l[i].at > b) i--; this.i = i;
    const { at, long } = l[i] ?? { at: 0, long: 2 }, want = i + (b - at) / long, off = this.base === null ? 1 : this.base + want - this.n, was = this.n;
    // the count goes on from where it was, whatever comes next, and his head never jumps
    if (Math.abs(off) > .75) { this.before = this.nod(Math.floor(this.n)); this.base = Math.round(this.n - want); this.slip = this.value - this.deep(0, 0); }
    this.n = Math.max(was, was + dt / (beat * long) + (this.base + want - was) * Math.min(1, dt * 6)); this.sway += (this.n - was) * Math.min(1, long / 2); this.slip *= Math.exp(-dt * 7); this.value = this.deep(); }
  // no list: at half of every nod he makes up his mind about the next one. The bass comes back: he is there on the next beat, and lively for a while
  listen(b, ear) {
    const l = this.list; if (!l.length || b < l.at(-1).at - 9 || b > l.at(-1).at + 9) { l.length = 0; l.push({ at: Math.floor(b / 2) * 2, long: 2, deep: 1, top: 0 }); this.base = null; } if (ear.drop) { this.hot = b + 16; const c = l[Math.max(0, this.i)]; if (c && c.long > 1) { l.length = this.i + 1; c.long = Math.max(1, Math.ceil(b - c.at + .25)); } }
    const c = l.at(-1); if (b < c.at + c.long * .5) return; const at = c.at + c.long, even = at % 2 === 0, x = .9 + .2 * rnd(at * 3.7);
    l.push(b < this.hot ? { at, long: 1, deep: (even ? 1.05 : .66) * x, top: even ? .36 : .21 } : ear.drums < .45 && at % 4 === 0 ? { at, long: 4, deep: .95 * x, top: 0 } : { at, long: even ? 2 : 1, deep: x, top: 0 });
    if (l.length > 40) { l.splice(0, 20); this.base += 20; this.i -= 20; } }
  nod(k) { const i = k - this.base, l = this.list; return i < 0 ? this.before : l[Math.min(i, l.length - 1)] ?? this.before; }
  // how far down his head is: 0 is up, 1 a full nod. off: a little ahead of that, or behind, counted in nods
  deep(off = 0, slip = this.slip) { const n = this.n + off, k = Math.floor(n), q = n - k, a = this.nod(k), z = q < TOP ? a.deep + (a.top - a.deep) * turn(q / TOP) : a.top + (this.nod(k + 1).deep - a.top) * turn((q - TOP) / (1 - TOP)); return z + slip; }
}
