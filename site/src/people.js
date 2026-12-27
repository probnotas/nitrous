// Everybody in the room: loads the bodies and their movement and puts them to work. body.js is one person, player.js the masked player, crew.js the crew and props.js what they carry.
// Their pictures only say what they wear; the light on it is worked out live (cloth.js). march: how each of the four stands and then walks straight on, for the opening. They walk with recordings of real people from the CMU Graphics Lab Motion Capture Database.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js';
import { Person, draped, mirrored, rounded, share } from './body.js';
import { Player } from './player.js';
import { handless, loadHands } from './bare.js';
import { Crew } from './crew.js';
import { everyThing, giveBack, lend, shelve } from './props.js';
import { loadMoves } from './moves.js';
const DIR = import.meta.env.BASE_URL + 'people3d/', LOOKS = [[1, '#fff'], [.993, '#fafbfb'], [1.007, '#fffdf8'], [1, '#f8f8f7']];   // four overalls. All nearly the same height, so that every hand meets the gear

export async function loadPeople(R, tick = () => {}) {
  const draco = new DRACOLoader().setDecoderPath(import.meta.env.BASE_URL + 'room3d/draco/'), gltf = new GLTFLoader().setDRACOLoader(draco), got = {};
  const picture = async (f, plain) => { const t = await new THREE.TextureLoader().loadAsync(DIR + f + '.webp'); t.colorSpace = plain ? THREE.NoColorSpace : THREE.SRGBColorSpace; t.flipY = false; t.anisotropy = R.capabilities.getMaxAnisotropy(); t.minFilter = THREE.LinearMipmapLinearFilter; return t; };
  const both = loadHands(DIR, R);   // the same hands for everybody: bare for him, in gloves for the crew
  const [{ bones, clips }, walks, march] = await Promise.all([...['moves', 'him', 'walk'].map(f => loadMoves(DIR + f + '.bin').then(x => (tick(), x))), ...['player', 'crew'].map(async f => {
    const [g, hands, paint, relief, shade, drape] = await Promise.all([gltf.loadAsync(DIR + f + '.glb'), both, picture(f + '-paint'), picture(f + '-relief', true), picture(f + '-shade', true), f === 'crew' ? fetch(DIR + 'crew-drape.bin').then(r => r.arrayBuffer()) : null]), film = { paint, relief, shade, plastic: f === 'crew' };
    if (drape && f === 'crew') { let left = new Int8Array(drape); const at = n => g.scene.getObjectByName(n)?.geometry, two = [at('crew'), at('crew_low')]; if (two.every(Boolean) && left.length === 3 * (two[0].attributes.position.count + two[1].attributes.position.count)) for (const s of two) left = draped(s, left); }
    g.scene.traverse(o => { if (o.isMesh) rounded(o.geometry); if (o.isMesh && o.geometry.attributes.uv1 && !/visor/i.test(o.name)) paint.channel = 1; if (o.isSkinnedMesh) { o.geometry.setAttribute('head', new THREE.BufferAttribute(share(o, /^(head|neck)/), 1)); if (f === 'crew') handless(o); } });
    got[f] = [g, film, hands, f === 'crew']; tick();
  })]);
  draco.dispose(); const group = new THREE.Group(), things = new THREE.Group(); group.name = 'people'; things.name = 'things'; shelve(things);
  const him = new Player(new Person('him', got.player, bones), walks.clips), crew = new Crew(LOOKS.map(([size, tint], i) => Object.assign(new Person('crew' + i, got.crew, bones, tint), { size })), clips); group.add(him.group, crew.group, things); crew.first();
  // cam: where the visitor looks from. into: 1 once that is behind his eyes. inside: they are there or on their way
  // everyone(true): the whole cast and all their things in view at once, to get them ready while the page loads. everyone(false) puts the things away again
  let out = []; const everyone = on => { if (on) { for (const b of [him.body, ...crew.bodies]) b.fade(.6); out = everyThing().map(lend); } else { out.forEach(giveBack); out = []; him.body.fade(1); for (const b of crew.bodies) if (!b.busy) b.fade(0); } };
  // sized: before a picture that is `high` dots high. Whoever is small in it is drawn from the light copy
  return { group, crew, him, march: march.clips, mirrored, everyone, sized(cam, high) { for (const b of [him.body, ...crew.bodies]) b.sized(cam, high); },
    // somebody is only half there: then how far away they are, as drawn, says nothing
    get vague() { return [him.body, ...crew.bodies].some(b => b.group.visible && b.dim); },
    // what the lens leaves out. near: it looks out of his eyes, so all of him
    uncounted: near => [...near ? [him.body.low, him.body.full] : him.body.uncounted, ...crew.bodies.flatMap(b => b.uncounted)], update(dt, t, m, cam, into = 0, inside = false) { him.body.into(him.trip ? 0 : into); him.update(dt, t, m, inside, crew, cam); crew.update(dt, into ? cam : null, cam); } };
}
