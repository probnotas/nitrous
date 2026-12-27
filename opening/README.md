# The places in the opening

The station, the hall and the red passage are built in Blender with real lamps, photographed there, and used on the page as pictures with depth. The people, the train and the shine on wet floors and enamel are drawn live on top of them (`site/src/under.js`, `cloth.js`), lit by the same lamps in the same spots.

Nothing here touches the room file. Every script opens its own empty Blender without a window.

| Step | Command, from this folder | Takes |
|---|---|---|
| All pictures again | `./all.sh`, or one place: `./all.sh station`, `hall`, `passage`, `tall` (for phones) | about 25 minutes, or 4 to 8 each |
| Files for the page | `uv run --no-project --with numpy --with opencv-python-headless python -I pack.py ../site/public/under`, or with `station`, `hall` or `passage` behind it | seconds |
| Look at one picture | `uv run --no-project --with numpy --with opencv-python-headless python -I see.py OUT.jpg raw/station` | seconds |

- `station.py`, `hall.py`, `passage.py`: the three places. `kit.py`: shapes and paints. `stuff.py`: what things are made of (tiles, enamel, concrete, wet floor, steel), the lamps and the camera.
- `lamps.json`: where every row of tubes hangs, which of them are broken, and where the walls and the red boxes are. The page has a copy of it, `site/src/under.json`: after a change here, copy it over, or the people are lit by lamps that hang somewhere else.
- `people.json`: where the people stand on the platform, for their shadows on the floor.
- `raw/`: the pictures as Blender made them, with real brightness. `pack.py` squeezes them so that a lamp can stay many times brighter than white.
- `run.sh` keeps Blender small (`CYCLES_CONCURRENT_STATES_MAX`). Without that line it takes 6.7 GB, and this Mac has 8.
