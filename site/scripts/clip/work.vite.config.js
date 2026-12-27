// The first version's files stay in public/ because the scripts that made them still read them, but they don't belong in the finished site
import { rmSync } from 'node:fs';
import { writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import songs from './scripts/songs.mjs';
let out = 'dist';
export default { cacheDir: '.vite-work', plugins: [{ name: 'save', configureServer(v) { v.middlewares.use('/__save/', (q, r) => { const n = q.url.replace(/[^\w.-]/g, ''), b = []; q.on('data', d => b.push(d)); q.on('end', () => writeFile('/private/tmp/claude-501/s/444362695259/scratchpad/shots/' + n, Buffer.concat(b)).then(() => r.end('ok'), e => { r.statusCode = 500; r.end(String(e)); })); }); } }, songs(),
  { name: 'leave-out-old-files', apply: 'build', configResolved(c) { out = resolve(c.root, c.build.outDir); }, closeBundle() { for (const f of ['music-room.glb', 'room']) rmSync(resolve(out, f), { recursive: true, force: true }); } }] };
