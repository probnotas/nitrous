// How everybody moves. people3d/moves.bin holds the crew's visits, from the first step in to the last step out, and him.bin how the player feels the music, from the synth and back (people/build/motion: jobs.py, groove.py and pack.py make them):
// 30 moments a second, each with the turn of 22 bones, the place of the hips, how the fingers are and where each carried thing is. Stored as small differences and zipped.
export async function loadMoves(url) {
  let b = new Uint8Array(await (await fetch(url)).arrayBuffer());
  if (b[0] === 0x1f && b[1] === 0x8b) b = new Uint8Array(await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
  const len = new DataView(b.buffer, b.byteOffset).getUint32(0, true), head = JSON.parse(new TextDecoder().decode(b.subarray(4, 4 + len))), lo = 4 + len, hi = lo + (b.length - lo) / 2, clips = {}; let at = 0;
  for (const c of head.clips) {
    const wide = 91 + c.extra.length, data = new Float32Array(wide * c.n);
    for (let k = 0; k < wide; k++) { const s = k < 88 ? 1 / head.q : k < 91 ? 1 / head.mm : scale(c.extra[k - 91], head); let v = 0; for (let i = 0; i < c.n; i++, at++) { const u = b[lo + at] | b[hi + at] << 8; v += (u >>> 1) ^ -(u & 1); data[i * wide + k] = v * s; } }
    clips[c.name] = new Clip(c, data, wide, head.fps);
  }
  return { bones: head.bones, clips };
}

const scale = (n, head) => /\.[xyz]$/.test(n) ? 1 / head.mm : /\.[abcd]$/.test(n) ? 1 / head.q : 1 / 256;

class Clip {
  constructor(c, data, wide, fps) { Object.assign(this, { name: c.name, work: c.work, beat: c.beat, quiet: c.quiet, n: c.n, data, wide, fps, long: (c.n - 1) / fps }); this.out = new Float32Array(wide); const at = n => 91 + c.extra.indexOf(n);
    this.fingers = ['L', 'R'].map(k => [k, at('i' + k)]).filter(([, i]) => i > 90); this.things = c.extra.filter(n => n.endsWith('.x')).map(n => [n.replace(/\d*\.x$/, ''), at(n)]); }   // work: when they stand at the gear for the first time, and when they turn to go. For him: when he has left the table, and when he goes back to it. beat: when his first slow beat comes, and how far apart they are. quiet: for when no music plays
  // everything at t seconds, on a smooth curve through the four nearest moments
  sample(t) {
    const { data, wide, n, out } = this, f = Math.min(Math.max(t * this.fps, 0), n - 1.0001), i = Math.floor(f), x = f - i, a = Math.max(i - 1, 0) * wide, b = i * wide, c = Math.min(i + 1, n - 1) * wide, d = Math.min(i + 2, n - 1) * wide,
      wa = x * (-.5 + x * (1 - .5 * x)), wb = 1 + x * x * (-2.5 + 1.5 * x), wc = x * (.5 + x * (2 - 1.5 * x)), wd = x * x * (-.5 + .5 * x);
    for (let k = 0; k < wide; k++) out[k] = wa * data[a + k] + wb * data[b + k] + wc * data[c + k] + wd * data[d + k];
    for (let k = 0; k < 88; k += 4) { const l = 1 / Math.hypot(out[k], out[k + 1], out[k + 2], out[k + 3]); out[k] *= l; out[k + 1] *= l; out[k + 2] *= l; out[k + 3] *= l; }
    return out;
  }
  // which floor spot somebody is above, without working out the whole pose
  spot(t) { const o = Math.min(Math.max(Math.round(t * this.fps), 0), this.n - 1) * this.wide; return [this.data[o + 88], this.data[o + 90]]; }
}

// The recordings say how far the index finger is bent, x, and the others, y (people/build/motion/work.py). A finger bends most in the middle and least at the tip; and the thumb comes towards the fingers as they close
const BEND = [[1.12, -.12], [1.45, .04], [.75, 0]], MORE = { ring: .03, pinky: .05 }, up = (y, a, b) => { const x = Math.min(1, Math.max(0, (y - a) / (b - a))); return x * x * (3 - 2 * x); };
export const grip = (x, y) => (f, i) => { const [m, c] = BEND[i - 1]; return Math.max(-.02, (f === 'index' ? x : y) * m + c) + (MORE[f] || 0); };
export const thumb = y => { const t = up(y, .28, .62); return [.08 + .34 * t, .22 + .18 * t, .42 - .20 * t]; };
