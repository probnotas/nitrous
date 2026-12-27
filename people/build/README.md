# How the people in the room are made

Run everything from this folder. A Blender step is `./run.sh script.py ...` (no window opens, the room file is only read). A picture step is
`uv run --no-project --with numpy --with opencv-python-headless python script.py ...`, short: `PY` below.

## The masked player
He is a slim driver in a loose race suit. The body under the cloth is made slim in `driver.py` (shoulders, chest, arms and legs, how wide the sleeves and trouser legs are cut), so that is the place to change his build. The last bit is done in `trim.py`, which `export3.py` runs at the very end: it takes the finished jacket in at the chest and the waist (the tables `WIDE` and `DEEP`), so a small change to his build needs no new baking. `export3.py` also keeps the lining of the cuffs inside the sleeves, smooths the lower edge of the jacket when he sits, and leaves out the hair nobody can see under the mask.

He never sits: he plays standing at the synth, and in between he steps back into the open space behind the table and vibes to the music, so one body does everything (`people/him4up`). It was made standing up, with his arms hanging. `HIM` says which folder, `HEMZ` is where the jacket ends: `POSE=stand HIM=him4up HEMZ=.874`

Since Dec 26, 2026 the page works out the light on everybody live, with the lamps as they stand at that moment (`site/src/cloth.js`; see "What they wear" below). His two baked pictures are still made, because the paint and the folds are read from the same files, but they are not in the site any more. The last ones are in `site-backup-dec26-with-blends/public/people3d/`:

- Out in the room, `full`, which `film3.py` reads (it was `player.webp`): `AT=0,2.0,0`, name `full`
- At the synth, `desk`, not needed any more (it was `player-desk.webp`): `DESK=1 AT=0,0,0`, name `desk`. `bake3.py` puts him in the pose from `motion/desk.py`, with the table and the speakers as tall as `site/src/tall.js` says. Change the pose or those heights by a lot and this one needs baking again

| Step | Command, with the settings above in front | Takes |
|---|---|---|
| Drop the cloth | `him3.py trousers`, `him3.py jacket` | about 5 min each |
| Mask, boots, hands, locks, cuffs and hems | `him3.py rest` | 2 min |
| Paint | `paint3.py 3072` | 5 min |
| Look at it before the long step | `look3.py OUT up upside upback` | 1 min |
| Light (GPU) | `AT=0,2.0,0 ./bake3.sh 3072 32 full`, and at the synth `DESK=1 AT=0,0,0 ./bake3.sh 3072 32 desk` | 12 min each, one at a time |
| Take the grain out | `clean3.py full`, `clean3.py desk` | 1 min |
| Shape for the site | `export3.py` | seconds |
| Pictures for the site | `PY finish3.py full OUT.webp 2048`, `PY finish3.py desk OUT.webp 3072` | seconds |

Copy `him4up/player1.glb` to `site/public/people3d/player.glb`, then make his three pictures with `film3.py` (below). The last row of the table is only for the old way.

Put `BASE=full` in front of the last step for `desk`. At the synth his arms lie against his sides and the locks against his mask, so no light got in there; those spots take their light from the other picture. Without it black patches show when he moves.

`export3.py` leaves out what nobody can see: the top of the trousers and the shirt under the jacket, and the locks under the mask. `bake3.py` leaves out the same trousers and shirt, so change both together.

`soft.py` decides how the jacket holds on to his bones: evenly along the back, so it bends in one smooth curve when he leans over the synth. `bake3.py` (at the synth) and `export3.py` both use it, so the light and the shape agree.

Small dark creases that should not be there can be wiped out: `wipe.json` in a figure's folder lists them as boxes on the picture (0 to 1, from the top left), and `finish3.py` lifts them to the cloth around them.

The light render is the heavy step. `bake3.sh` lights the picture in quarters and keeps each one in the figure's `parts/` folder, so after a stop you just run it again and it goes on where it was. It needs 3.4 GB of memory. Don't take out the `CYCLES_CONCURRENT_STATES_MAX` line: without it Blender takes 6.7 GB, which froze this 8 GB Mac on Dec 24, 2026. `finish3.py` also lifts the pitch-black spots deep inside folds.

The hands on these bodies are not used any more: `export3.py` leaves his out, and the page takes the crew's off. Everybody's hands come from `people/hand/` (below).

From when he still sat down: the seated body is in `people/him4`, his chair in `people/chair3` (`chair3.py`).

## What they wear, for the live light
Three pictures each, 2048 dots: `-paint` (the colour alone), `-relief` (which way every thread faces, and how shiny it is) and `-shade` (how much light gets into each fold). `site/src/cloth.js` lights them.

| Step | Command | Takes |
|---|---|---|
| Where every spot of the picture is on the body | in the page's console, `await maps_()` and `await points_()` from `site/scripts/clip/_real.js` (its README says how to set that up). They save `him-` and `crew-` `pos`, `part`, `face` and `crew-verts`, `-uv`, `-tris` as `.bin`: put those in `people/tex/`. What `maps_()` answers goes into `joints.json`. Do `maps_()` with an empty `crew-drape.bin` in the page, so that the shape has no folds yet | seconds |
| The crew's overalls as real cotton | `T=5 ./run.sh drape.py sim 40` | 5 min |
| Their hood | `T=6 ./run.sh drape.py hood 24` | half a minute |
| Put both on the page's shape | `T=4 ./run.sh drape.py map`, then copy `tex/crew-drape.bin` to `site/public/people3d/` | half a minute |
| Which way the crew's threads face | `./run.sh crewfilm.py crew 2048 1 .62,3.3,.004,0 .8` | a few minutes |
| The pictures | `PY film3.py ../../site/public/people3d 2048`, and the same with `CREW=1` in front | under a minute each |

`folds.py` draws the folds in his trousers and works for `film3.py`; the crew's come from the drape. `crew-drape.bin` moves the points of the crew's shape when the page loads (steps of 0.3 mm), so it fits only the `crew.glb` it was made for: after a new export run `maps_`, `points_` and `drape.py map` again, or the page leaves the folds out.

The places in the opening are made in `opening/` (its own README).

## Hands (`people/hand/`)
One detailed pair of hands for everybody: his bare, the crew's in thin white gloves (`site/src/bare.js` draws both and lights them live).

- `./run.sh shape.py`: the shape, in Blender. `PY skin.py`: skin, nails, veins and creases (about a minute). `PY light.py`: the room's light on them, for `site/src/hand-light.json`.
- `PY pack.py OUT` writes `hand.bin`, `hand-skin.webp` and `hand-relief.webp`. They go to `site/public/people3d/`.

## Smoke (`people/smoke/`)
`sim.py` works out real drifting smoke, `seen.py` how it looks from the wide camera, `pack.py` puts it in one picture. `site.sh SITE JET1 JET2 FOG` only packs runs that are finished. The runs kept here are not the exact two behind the site's `smoke.js`, so keep the site's files unless you mean to make new smoke. The page blows a puff on his nod while drums play (`site/src/smoke.js`, `gas.js`, `drums` in `ear.js`).

## How everybody moves (`motion/`)
Every step is planned in `gait.py`: a foot comes down on its heel, stays on that spot and rolls off over the toes. Hips, back, arms and head move like the average stride of many real people (`cycle.py`), from the recordings at mocap.cs.cmu.edu. The credit line on the page has to stay.

- `desk.py`: how he stands at the synth, both hands on it. Writes `people/mocap/desk.npz`. Everything he does starts and ends in that pose, so after a change run `groove.py` and pack again.
- `jobs.py [name]`: the crew's visits, to `people/mocap/crew/`. `HIS` there is his place behind the table: the crew goes round it.
- `groove.py [name]`: what he does away from the synth, to `people/mocap/groove/`. Six calm visits to the open space behind the table, about 30 seconds each: `rock`, `lean`, `pockets`, `hand` with music, `idle` and `wait` without, and `up`, the quick way back to the keys when somebody presses play. His weight goes from foot to foot, his knees and shoulders give a little, his arms hang, rest in his pockets, or one hand pats along for a few beats. Nothing big, nothing copied from a film. Everything counts in slow beats (two beats of the song, one at 90 a minute) and is lowest right on one; the page plays it at the song's own tempo and holds it there (`site/src/player.js`, `songs.js`). The plan of each visit is the table `V`.
- `act.py` turns such a performance into a body that stands on its feet: planted steps, knees to the front, elbows and wrists that only go where they can. `groove.py sheet OUT name from step n` draws rows of poses to look at.
- `stroll.py` made his old walks round the room. Those are gone from the site, but `groove.py` still uses its tools.
- `knees.py him`, `knees.py crew`: checks every clip. A knee bends to the front, over the toes; "sideways" has to be 0 %.
- `pack.py OUT.bin` packs the crew's visits for the site (`moves.bin`), `pack.py OUT.bin him` his routines (`him.bin`).
- His nod is not in there. `site/src/player.js` adds it live, in time with the song.
- `oneway.py`, `him.py` and `crew.py` are the older way and not used any more.
