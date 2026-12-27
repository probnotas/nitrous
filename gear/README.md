# The gear on the table

Everything on his table besides the synth: a pad sampler, a four-track cassette recorder, a tape box with a reel, two cassettes and the cables. All modelled here, no makers' names, only NITROUS in 911 Porscha.

- `build/plan.py`: where every button, knob and print sits. Change it here and both the print and the shape follow.
- `build/art.py`: prints the panels and labels (`art/*.png`).
- `build/gear.py`: builds all of it (`gear.blend`, one object). `parts.py` has the tools, `wrap.py` leaves out what no camera sees and unwraps the rest.
- `OFF` in `build/plan.py`: a microphone on an arm and headphones on a stand can still be built, but the user does not want them on the table. `build/cut.py` takes what is `OFF` out of the finished gear without lighting it all again; then run `./run.sh export.py ...`, `./run.sh table.py 1024 48 with`, `tonpy.sh` and `pack.py` as below. `gear-with-mic-and-headphones.blend` is the gear before that.
- `build/look.py`: a quick picture, for example `./run.sh look.py eyes,wide 12 1000`. Views: wide, eyes, side, left, right, backs, front, top, mic.
- `build/bake.py`: lights it in the white room. `clean.py` takes the grain out, `table.py` measures its shadow on the table.
- `build/export.py` and `build/pack.py`: put it into the site.

All of it again, from this folder's `build/`, about 20 minutes. Close the website while it runs.

```bash
./run.sh art.py && ./run.sh gear.py && ./run.sh bake.py 2048 96 && ./run.sh clean.py && ./run.sh table.py 1024 48 && ../../synth/build/tonpy.sh ../raw && ./run.sh export.py "$PWD/../../site/public/gear3d/gear.glb" && uv run --no-project --with numpy --with opencv-python-headless python pack.py ../../site
```

On the site `src/gear.js` shows it and moves its parts, and `src/work.js` has what his hands do there. The number each part carries (`id` in `gear.py`) says what it is:

| Number | Part |
|---|---|
| 1 to 16 | the sampler's pads |
| 20, 21 | the recorder's meters, the sampler's screen |
| 22, 23, 24 | the two turning hubs of the tape, the power light |
| 25 to 28, 29, 30 | the mute buttons, PLAY, REC |
| 31 to 34, 35 | the knobs INPUT, MIX, FILTER, LEVEL, and the wheel |
| 36 to 38 | DUB, STOP, START |
| 43 to 47, 48 to 67 | the recorder's faders, and the knobs above them |
| 68 to 70 | its knobs TAPE, PITCH, PHONES |
| 71 to 76 | its keys REC (the red one), PLAY, REW, F.FWD, STOP, PAUSE |

If only the numbers change, nothing has to be lit again: `./run.sh number.py`, then `export.py` and `pack.py` as above. `pack.py` also writes `site/scripts/gear/gear.json`: where each part sits and how it moves. The panel under the fader caps is repainted there, because the caps slide.
