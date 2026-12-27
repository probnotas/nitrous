// the light in the air: the coarse grid has to say the same as asking every lamp
import test from 'node:test';
import assert from 'node:assert/strict';
import { DataUtils } from 'three';
import { lamps, airAt, fillAir, ROWS, COLUMNS } from '../src/light.js';
test('the grid of light in the air matches the lamps themselves', () => {
  let seed = 7; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647; lamps.uHaze.value = .02; lamps.uShow.value = 1; for (const m of lamps.uLamp.value) for (let i = 0; i < 9; i++) m.elements[i] = rnd(); fillAir();
  const { data, width: W, height: H, depth: D } = lamps.uAir.value.image, at = (x, y, z, c) => DataUtils.fromHalfFloat(data[(Math.max(0, Math.min(D - 1, z)) * W * H + Math.max(0, Math.min(H - 1, y)) * W + Math.max(0, Math.min(W - 1, x))) * 4 + c]);
  const grid = (p, c) => { const [u, v, w] = [(p[0] + 4.7) / 9.2 * W - .5, p[1] / 4.1 * H - .5, (p[2] + 7.4) / 14.6 * D - .5], [i, j, k] = [u, v, w].map(Math.floor), [a, b, d] = [u - i, v - j, w - k]; let s = 0; for (let n = 0; n < 8; n++) { const x = n & 1, y = n >> 1 & 1, z = n >> 2; s += (x ? a : 1 - a) * (y ? b : 1 - b) * (z ? d : 1 - d) * at(i + x, j + y, k + z, c); } return s; };
  // what a pixel adds up: looks along the way from the eye to a spot
  let worst = 0, sum = 0, n = 0; for (let t = 0; t < 400; t++) { const eye = t % 2 ? [0, 1.12, 3.3] : [-.03, 1.6, -.44], to = [-4.4 + rnd() * 8.8, rnd() * 4, t % 2 ? -7.2 + rnd() * 9 : rnd() * 6.5]; for (let c = 0; c < 3; c++) { let a = 0, b = 0; for (let i = 0; i < 3; i++) { const f = (i + .5) / 3, p = eye.map((v, k) => v + (to[k] - v) * f); a += grid(p, c); for (let r = 0; r < ROWS; r++) for (let k = 0; k < COLUMNS; k++) b += airAt(...p, r, k) * lamps.uLamp.value[r].elements[k * 3 + c]; } const d = Math.abs(a - b) / b; worst = Math.max(worst, d); sum += d; n++; } }
  console.log(`off by ${(sum / n * 100).toFixed(1)} % on average, ${(worst * 100).toFixed(1)} % at worst`); assert.ok(sum / n < .03 && worst < .15);
});
test('half of the layers at a time ends up the same as all of them at once', () => {
  const grid = lamps.uAir.value.image.data, layer = lamps.uAir.value.image.width * lamps.uAir.value.image.height * 4, set = v => { for (const m of lamps.uLamp.value) for (let i = 0; i < 9; i++) m.elements[i] = v * (1 + i % 3); }; lamps.uHaze.value = .02; lamps.uShow.value = 1;
  set(.2); fillAir(); fillAir(); const low = grid.slice(); set(.9); fillAir(); const moved = Array.from({ length: grid.length / layer }, (_, z) => grid[z * layer] !== low[z * layer]); assert.equal(moved.filter(Boolean).length, moved.length / 2); fillAir(); const halves = grid.slice();
  lamps.uShow.value = 0; fillAir(); lamps.uShow.value = 1; set(.9); fillAir(); assert.deepEqual(grid, halves);   // the lamps were out in between, so this one was all at once
});
