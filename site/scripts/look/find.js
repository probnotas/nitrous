// Finds where the beats of a clip are, once and for all, from the whole of it: how fast it really is and when the first strong beat comes. The answers are kept in src/album.json (bpm, beat).
// In the page's console: await (await import('/scripts/look/find.js')).default()
const STEP = .005;   // seconds
// how much louder each of three parts of the sound (deep, middle, sharp) gets at every moment, in dB
async function jumps(url) {
  const all = await new OfflineAudioContext(1, 1, 44100).decodeAudioData(await (await fetch(url)).arrayBuffer()), out = [];
  for (const [type, f, q] of [['lowpass', 110, .7], ['bandpass', 1800, .6], ['highpass', 6500, .7]]) {
    const cx = new OfflineAudioContext(1, all.length, 44100), src = cx.createBufferSource(), a = cx.createBiquadFilter(), b = cx.createBiquadFilter(); src.buffer = all; for (const x of [a, b]) { x.type = type; x.frequency.value = f; x.Q.value = q; } src.connect(a); a.connect(b); b.connect(cx.destination); src.start();
    const d = (await cx.startRendering()).getChannelData(0), n = Math.floor(d.length / 44100 / STEP), hop = 44100 * STEP, e = new Float32Array(n); for (let i = 0; i < n; i++) { let s = 0; for (let j = Math.floor(i * hop), to = Math.floor((i + 1) * hop); j < to; j++) s += d[j] * d[j]; e[i] = s / hop; }
    let top = 0; for (const v of e) top = Math.max(top, v); const L = Float32Array.from(e, v => 10 * Math.log10(v / top + 1e-4)), u = new Float32Array(n), w = f < 200 ? 5 : 3; for (let i = w; i < n; i++) { let was = 0; for (let j = 1; j <= w; j++) was = Math.max(was, L[i - j] + 40); u[i] = Math.max(0, L[i] + 40 - was) * Math.max(0, (L[i] + 26) / 26); } out.push(u); }
  return { u: out, long: all.duration }; }
export default async function (list = window.__room.songs) {
  const found = []; for (const s of list) { const { u: [low, mid, high], long } = await jumps(s.clip), n = low.length, sum = a => a.reduce((x, y) => x + y, 0), k = [1 / sum(low), 1 / sum(mid), .45 / sum(high)], e = Float32Array.from({ length: n }, (_, i) => low[i] * k[0] + mid[i] * k[1] + high[i] * k[2]);
    // every onset a little wide, so that a drummer who plays a touch early or late still counts
    const soft = a => { const o = new Float32Array(n); for (let i = 4; i < n - 4; i++) o[i] = a[i] + .85 * (a[i - 1] + a[i + 1]) + .6 * (a[i - 2] + a[i + 2]) + .3 * (a[i - 3] + a[i + 3]); return o; }, S = soft(e), at = (a, t) => a[Math.round(t / STEP)] || 0;
    const score = (T, p, a = S) => { let v = 0, c = 0; for (let t = p; t < long; t += T) { v += at(a, t); c++; } return v / c; };
    let best = { v: 0 }; for (let b = s.bpm - 1; b <= s.bpm + 1; b += .02) { const T = 60 / b; for (let p = 0; p < T; p += STEP) { const v = score(T, p) + .35 * score(T * 2, p) + .35 * score(T * 2, p + T); if (v > best.v) best = { v, b, p }; } }
    const T = 60 / best.b, folds = [low, mid, high].map(soft).map(a => { const f = Array.from({ length: 16 }, (_, i) => score(T * 4, best.p + i * T / 4, a)), m = Math.max(...f); return f.map(v => Math.round(9 * v / m)).join(''); });
    // of every two beats one is the strong one: kick or clap
    const strong = p => score(T * 2, p, soft(low)) * k[0] * 1.3 + score(T * 2, p, soft(mid)) * k[1]; const p = strong(best.p) >= strong(best.p + T) ? best.p : best.p + T;
    found.push({ n: s.n, t: s.t, bpm: +best.b.toFixed(2), beat: +p.toFixed(3), sure: +(best.v / (score(T, best.p + T / 2) * 1.7 + 1e-9)).toFixed(2), folds }); }
  return found; }
