// The full songs. Whatever lies in public/songs (folders inside it too) is matched to the album by the title in the file's name, else by the number the name starts with.
// The site gets each one as songs/<track number>.<type>, because a name like "$100,000,000" or "Are You In Love?" doesn't survive as a web address. src/songs.js plays them instead of the 30-second clips
import { copyFileSync, createReadStream, mkdirSync, readFileSync, readdirSync, rmSync, statSync } from 'node:fs';
import { basename, join, resolve } from 'node:path';
import { pipeline } from 'node:stream';

const KIND = { mp3: 'audio/mpeg', m4a: 'audio/mp4', aac: 'audio/aac', wav: 'audio/wav', flac: 'audio/flac', ogg: 'audio/ogg', opus: 'audio/ogg' };
const kind = f => f.split('.').pop().toLowerCase(), plain = s => s.normalize('NFD').toLowerCase().replace(/[^a-z0-9]/g, '');
const site = (n, f) => String(n).padStart(2, '0') + '.' + kind(f);   // what the song is called on the site

// { track number: file }. If a song is there more than once the shortest name wins: that is the song itself, not its "(Instrumental)"
export function match(files, songs) {
  const found = {}, sound = files.filter(f => KIND[kind(f)] && !/(^|[\\/])\./.test(f)).sort((a, b) => basename(a).length - basename(b).length || (a < b ? -1 : 1));
  for (const f of sound) {
    const name = basename(f).replace(/\.[^.]*$/, ''), p = plain(name), number = +/^(?:\d *- *)?(\d{1,2})(?!\d)/.exec(name)?.[1];   // "05 MSG", or "1-05 MSG" with the disc in front
    const s = songs.find(s => p.includes(plain(s.t))) ?? songs.find(s => s.n === number); if (s) found[s.n] ??= f;
  }
  return found;
}

export default function songs() {
  const ID = '\0own-songs'; let dir, out, building;
  const album = JSON.parse(readFileSync(new URL('../src/album.json', import.meta.url))), here = () => { try { return match(readdirSync(dir, { recursive: true }), album.songs); } catch { return {}; } };
  return {
    name: 'songs', configResolved(c) { dir = join(c.publicDir, 'songs'); out = resolve(c.root, c.build.outDir, 'songs'); building = c.command === 'build'; },
    resolveId: id => id === 'own-songs' ? ID : null,
    load: id => id === ID ? 'export default ' + JSON.stringify(Object.fromEntries(Object.entries(here()).map(([n, f]) => [n, site(n, f)]))) : null,
    configureServer(s) {
      // songs came or went: once the copying has settled, open pages load again
      let wait; s.watcher.on('all', (e, f) => { if (!f.startsWith(dir)) return; clearTimeout(wait); wait = setTimeout(() => { const c = s.environments.client, m = c.moduleGraph.getModuleById(ID); if (m) c.moduleGraph.invalidateModule(m); c.hot.send({ type: 'full-reload' }); }, 700); });
      s.middlewares.use((req, res, next) => {
        const n = +/^\/songs\/(\d\d)\.\w+(?:\?|$)/.exec(req.url)?.[1], f = n && here()[n]; if (!f) return next();
        // players ask for a piece at a time, so that they can jump around in the song
        const file = join(dir, f), size = statSync(file).size, r = /^bytes=(\d*)-(\d*)$/.exec(req.headers.range ?? ''), a = !r ? 0 : r[1] ? +r[1] : Math.max(0, size - r[2]), b = r?.[1] && r[2] ? Math.min(+r[2], size - 1) : size - 1;
        if (a > b) { res.writeHead(416, { 'Content-Range': 'bytes */' + size }); return res.end(); }
        res.writeHead(r ? 206 : 200, { 'Content-Type': KIND[kind(f)], 'Content-Length': b - a + 1, 'Accept-Ranges': 'bytes', 'Cache-Control': 'no-cache', ...(r && { 'Content-Range': `bytes ${a}-${b}/${size}` }) });
        if (req.method === 'HEAD') res.end(); else pipeline(createReadStream(file, { start: a, end: b }), res, () => {});
      });
    },
    // the finished site gets the album's songs under their site names, and nothing else from that folder
    closeBundle() { if (!building) return; const all = Object.entries(here()); rmSync(out, { recursive: true, force: true }); if (all.length) mkdirSync(out, { recursive: true }); for (const [n, f] of all) copyFileSync(join(dir, f), join(out, site(n, f))); },
  };
}
