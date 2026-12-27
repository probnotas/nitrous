// The first version's files stay in public/ because the scripts that made them still read them, but they don't belong in the finished site
import { rmSync } from 'node:fs';
import { resolve } from 'node:path';
import songs from './scripts/songs.mjs';
let out = 'dist';
export default { plugins: [songs(),
  { name: 'leave-out-old-files', apply: 'build', configResolved(c) { out = resolve(c.root, c.build.outDir); }, closeBundle() { for (const f of ['music-room.glb', 'room']) rmSync(resolve(out, f), { recursive: true, force: true }); } }] };
