// The word NITROUS as outlines, for the opening (src/intro.js): there the camera flies through its letters, so a picture of them would get soft. Takes them out of the font and writes src/title.json.
//   node scripts/title.mjs
// One entry per letter: where it begins and ends, and its lines. m: go to, l: straight to, q: a curve to (its bend comes first). 1 is the height of a letter, and the word is centred on 0, 0
import { readFileSync, writeFileSync } from 'node:fs';
import opentype from 'three/examples/jsm/libs/opentype.module.js';
const f = readFileSync(new URL('../public/fonts/911porschav3.ttf', import.meta.url)), font = opentype.parse(f.buffer.slice(f.byteOffset, f.byteOffset + f.byteLength)), size = 1000, paths = font.getPaths('NITROUS', 0, 0, size), boxes = paths.map(p => p.getBoundingBox());
const x0 = Math.min(...boxes.map(b => b.x1)), x1 = Math.max(...boxes.map(b => b.x2)), y0 = Math.min(...boxes.map(b => b.y1)), y1 = Math.max(...boxes.map(b => b.y2)), k = 1 / (y1 - y0), X = x => +((x - (x0 + x1) / 2) * k).toFixed(4), Y = y => +(((y0 + y1) / 2 - y) * k).toFixed(4);
const letters = paths.map((p, i) => ({ c: 'NITROUS'[i], x: [X(boxes[i].x1), X(boxes[i].x2)], d: p.commands.flatMap(c => c.type === 'Z' ? [] : c.type === 'Q' ? ['q', X(c.x1), Y(c.y1), X(c.x), Y(c.y)] : c.type === 'C' ? ['c', X(c.x1), Y(c.y1), X(c.x2), Y(c.y2), X(c.x), Y(c.y)] : [c.type.toLowerCase(), X(c.x), Y(c.y)]) }));
writeFileSync(new URL('../src/title.json', import.meta.url), JSON.stringify({ wide: +((x1 - x0) * k).toFixed(4), letters }));
console.log('wide', ((x1 - x0) * k).toFixed(3), letters.map(l => `${l.c} ${l.x} ${l.d.filter(v => typeof v === 'string').length}`).join('\n'));
