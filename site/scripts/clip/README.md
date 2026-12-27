How the silent clips of the page are made, and how to try things without touching the page somebody has open. None of this gets into the build.

1. Make a work copy beside `site/`: `rsync -a --exclude node_modules --exclude .vite-work site/ site-work/`, then `ln -s ../site/node_modules site-work/node_modules`, put `_me.js`, `_film.js`, `_under.js`, `_real.js` and `_mix.js` in `site-work/scripts/` and `work.vite.config.js` over `site-work/vite.config.js`. Set the folder for the pictures in that file (`/__save/`).
2. Start it on another port: `npm --prefix site-work run dev -- --port 5174`.
3. In its console: `await (await import('/scripts/_me.js')).default(false)`, then `const F = await import('/scripts/_film.js'); F.film(F.SHOTS)`. It writes every picture as a jpg, 30 a second, whatever speed the Mac runs at. `window.filmAt` says how far it is. `F.STILLS` makes single large pictures. The clip is n1, n2, n3 one after the other, with the opening's own sound from `score_('score.wav', 19.2)` (run it first, on a fresh page). Never the song itself.
4. When everything is right, copy `src`, `public`, `index.html` and `scripts` back to `site/`, without these helpers and without `vite.config.js`.

`_real.js` is for judging the picture: `shot_([4.7, 10.8], 'name', { W: 1600 })` takes the opening at those beats (going up, never back), `lab_('name')` the lab by day, by night and from behind his eyes, `who_([{ who: 0, a: 20, d: 2 }], 'name.jpg')` somebody from close by. `maps_()` and `points_()` are for `people/build/`. `_mix.js` checks how the 30-second songs run into each other.

How long a picture takes changes all the time on this Mac (low power mode, heat). To see whether something got faster, switch it on and off in turns, a few pictures each, and compare those. `_gpu.js` does that: `await trial_({ name: () => { switch something; return () => switch it back } })`. `hand_()` draws the whole opening and the first song picture by picture and times each of them, `hands_()` reads that. `hush_()`, a click on START, `watch_()` and later `seen_()` time the real thing, without sound; the page has to be in front for that, or the browser draws one picture a second.

Things that are easy to break and hard to see:
- The lens goes by how far away things are. Smoke must not count as something: `frame()` leaves `gas.group` out.
- Try the page as somebody who asked for less movement, and at full sharpness, too. This Mac does neither by itself.
- `public/room3d/seen.bin` says which triangles of the gear are drawn. Make it again (`scripts/room/seen.js`) when `shapes.glb` or the camera's way changes, or parts of the gear go missing.
