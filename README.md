# nitrous
cool new way of listening to don toliver's new album nitrous

![The opening, the lab, and the view through his eyes](site/shots/nitrous-filmed.jpg)

A 3D music lab in the browser. Press START for the opening, then pick a song: you see his hands on the synth through his own eyes, and the lights, the smoke and the crew move with the music.

## Run it
You need [Node](https://nodejs.org) 22.12 or newer.

```bash
git clone https://github.com/probnotas/nitrous.git
cd nitrous/site
npm install
npm run dev
```

Then open http://localhost:5173.

## Songs
It plays Apple's 30-second previews, straight from Apple. For full songs, put your own files in `site/public/songs/`. Git ignores them, so they stay on your computer.

## What's in here
| Folder | What it is |
|---|---|
| `site/` | The website, made with three.js and Vite. `npm test` runs its tests |
| `realistic-room/` | The lab in Blender, and the code that builds it |
| `people/build/`, `gear/`, `opening/` | The code that makes the people, the gear on the table and the places in the opening |

The large Blender files and renders behind these are too big for GitHub, so the site runs from here, but the Blender scripts won't without them.

## Credits
This is an unofficial fan project. It isn't made by or connected to Don Toliver or his label. The songs and the album cover belong to their owners.

- Song and video previews: provided courtesy of iTunes
- Movement data: [mocap.cs.cmu.edu](https://mocap.cs.cmu.edu), created with funding from NSF EIA-0196217
- Bodies: based on Blender Studio's Human Base Meshes (CC0)
- Lettering: 911 Porscha by Daniel Zadorozny, [Iconian Fonts](http://www.iconian.com) (free for non-commercial use), and News Cycle
