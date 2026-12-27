Helpers for looking at the room while working on it. They are not part of the site and never get into the build. With the dev server running, in the page's console:

    await (await import('/scripts/look/all.js')).default()

- `run(seconds)` moves everything on by that much, also in a hidden tab. `hide()` takes the picture sheet away.
- `playSong(i, from)` plays song i in silence, only for the lights. `song.playing = false` pauses it. `real(seconds)` runs the real song in silence. Load the helpers before the first click on play, because that is when they turn the sound off, and check that `__room.deck.sound.out.gain.value` is 0. After `playSong` the room only listens to the pretend music; `delete __room.fake` gives it back its ears.
- `tryFlash(0)` and `tryFlash(1)` count flashes in the wide shot and behind his eyes. No song may go over 3 a second.
- `play_()` puts him at the synth, alone and without music. `(await standPose(2.9)).shot(.5)`, `snapAt(from, at, lens)` and `row([...], w, h)` take pictures of him. `walk(seconds, name)` sends him off into one of his routines.
- `see(await shots(ES, { room: true, sharp: true }))` shows the empty room along the camera's flight. `pink(true)` first colours every spot that none of the room pictures covers.
- `film('rock', [.5, 1, -1], [from, at, lens])` takes pictures of him in one of his routines (`rock`, `lean`, `pockets`, `hand`, and without music `idle`, `wait`) at those moments.
- `const T = await import('/scripts/look/table.js')`: `see(T.tiles([{ p: [0, 1.5, 1.2], t: [0, 1, 0], f: 40 }]))` looks at the table from anywhere, `T.clear()` checks that he never bumps into the gear.
- `await toBeat(1, .2)` goes on to the next puff of smoke and .2 s further, `await after_()` shows one beat in six pictures. `await flashSeen(song, from, seconds)` counts flashes in the picture itself, smoke and all. `await cost(40)` is what a frame costs the graphics chip, in ms; `await cost(40, __room.gas.group)` the same without the smoke.
- `await (await import('/scripts/look/find.js')).default()` finds the speed and the first beat of every clip, for `bpm` and `beat` in `src/album.json`. Needed again when the full songs are in.
- `await (await import('/scripts/look/feel.js')).default()` listens how strong the bass is on every beat of every clip, for `feel` in `src/album.json`: that is how `src/nods.js` knows a guitar on its own (slow nods) from the drop (quicker ones). Needed again with the full songs, too.
- The first song comes in with its first big hit, right on the bang of the opening. `firstHit()` in `src/reel.js` looks for that hit in whatever file plays, also in a full song. `hit` in `src/album.json` is only for when the song isn't here in time. `mix_()`, `tap_()` and `landed_()` in `scripts/clip/_me.js` measure it.
- `const M = await import('/scripts/look/hand.js'); await M.ready(true)` loads all of this in one go, already behind his eyes (`false`: the wide shot). Then `see(await handsFrom([{ s: 'L', a: 30, h: 50 }], { d: .5, f: 28 }))` shows his hands from close by (`who: 0` for somebody of the crew), and `await M.hits(10)` measures how well his fingers hit the keys.
- `big(2)` draws the picture sharper, for pictures to keep. In a hidden tab fades and slides stand still, so switch them off first: `*{transition:none!important;animation:none!important}`.
