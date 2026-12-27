// How strong the bass is on every beat of a clip, 0 (none) to 9 (as strong as it gets in this one), a digit for each beat from its first strong one on. That tells a guitar on its own from the drums, and shows where the beat drops.
// The answers are kept in src/album.json (feel); src/nods.js reads them. Only numbers come out of here, the sound stays in memory.
// In the page's console: await (await import('/scripts/look/feel.js')).default()
const RATE = 44100, STEP = .01, dB = x => 10 * Math.log10(x + 1e-10);
async function bass(url) {
  const all = await new OfflineAudioContext(2, 1, RATE).decodeAudioData(await (await fetch(url)).arrayBuffer()), cx = new OfflineAudioContext(1, all.length, RATE), src = cx.createBufferSource(); src.buffer = all; let x = src;
  for (let i = 0; i < 2; i++) { const b = cx.createBiquadFilter(); b.type = 'lowpass'; b.frequency.value = 115; b.Q.value = .7; x.connect(b); x = b; } x.connect(cx.destination); src.start();
  const d = (await cx.startRendering()).getChannelData(0), hop = RATE * STEP, e = new Float32Array(Math.floor(d.length / hop)); for (let i = 0; i < e.length; i++) { let s = 0; for (let j = i * hop, to = j + hop; j < to; j++) s += d[j] * d[j]; e[i] = s / hop; }
  return { e, long: all.duration }; }
const mean = (e, a, b) => { let s = 0, n = 0; for (let i = Math.max(0, Math.round(a / STEP)), to = Math.min(e.length, Math.round(b / STEP)); i < to; i++) { s += e[i]; n++; } return n ? s / n : 0; };
export default async function (list = window.__room.songs) {
  const found = {}; for (const s of list) { const { e, long } = await bass(s.clip), T = 60 / s.bpm, v = Array.from({ length: Math.floor((long - s.beat) / T) }, (_, i) => dB(mean(e, s.beat + (i - .15) * T, s.beat + (i + .85) * T))), top = [...v].sort((a, b) => b - a)[Math.floor(v.length * .08)];
    found[s.n] = v.map(x => Math.max(0, Math.min(9, Math.round(9 + (x - top) / 2.6)))).join(''); }
  return found; }
