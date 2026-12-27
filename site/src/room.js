// The Blender room. Its shapes come from public/room3d/shapes.glb and all its colour comes from pictures of it, taken inside Blender (scripts/room/views.json says from where).
// "views" are for the wide shot: the finished wide picture itself and three more round it. "way" are the ones along the camera's flight into his eyes, one every half metre or so.
// Every spot is coloured by the pictures that can really see it, favouring the one taken nearest to where the camera is now. So the whole room is there, solid, all the way.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js';
import { views, way, empty, sheet as SHEET } from '../scripts/room/views.json';
import { LIGHT, LAMPS, MACHINES, CONES, lamps, machines } from './light.js';
import { TABLE, lift } from './tall.js';

export const wide = views[0], eye = new THREE.Vector3(...wide.position);
// the tape machine's two reels: the middle of each face and its radius, which way they face, and how fast each turns while music plays (radians a second)
const REELS = [[-2.21423, 1.77621, -4.00662, .1951, 1.55], [-1.89128, 1.7832, -4.3082, .1982, 1.71]], AXIS = [.68251, 0, .73088];
const NEAR = .05, FAR = 24, N = views.length, all = [...views, ...way], A = all.length, LAST = A - 1, up = new THREE.Vector3(0, 1, 0), DIR = 'room3d/';   // the last one, "seat", is where the camera comes to rest, so it has a picture file of its own

// vW: the spot as the pictures show it. vAt: where it is now. Only the table and the speakers have moved (tall.js)
const vert = kind => `attribute vec3 tone; ${lift[kind] ? 'attribute vec3 old;' : ''} varying vec3 vW, vAt, vTone; ${kind === 'speakers' ? CONES : ''} void main(){ vec4 w=modelMatrix*vec4(position,1.); vAt=w.xyz; vW=${lift[kind] ? 'old' : 'vAt'}; vTone=tone; ${kind === 'speakers' ? 'if(uPump!=0.) for(int i=0;i<2;i++) w.xyz+=OUT[i]*(uPump*.024*onCone(vW,i)); ' : ''}gl_Position=projectionMatrix*viewMatrix*w; }`;
// Adds what a picture knows about this spot to the running sum. i: which one. share: how much it counts at this point of the flight. pic: how to read its colour at q.
// A picture that could only add a trace to what is there already is not looked up, which saves most of the work
// trace: what a picture still counts right behind an outline, where its pixels mix two objects. On plain floor and walls that is next to nothing, or the dark edge of a speaker stays behind there as a speck
const look = (i, share, pic, first = false, tall = false, trace = '1e-6') => `{ vec3 p=(uInto[${i}]*vec4(vW,1.)).xyz; float z=-p.z;
    if(z>.1){ vec2 q=(p.xy/z-uEdge[${i}].xy)/uEdge[${i}].zw, m=min(q,1.-q); float inside=min(m.x,m.y);
      if(inside>0.){ vec3 d=normalize(uFrom[${i}]-vW), o=d-toCam; float c=dot(n,d), near=1./(1e-6+.5*dot(o,o)); near*=near*${share};
        if(c>.02&&near>sum.a*.002${tall ? '&&inWide<1.' : ''}){ float slope=min(sqrt(max(1.-c*c,0.))/c,30.), px=z*uGrain[${i}];
          vec2 s=uCell[${i}].xy+q*uCell[${i}].zw; float seen=texture(uSeen,vec3(s,stored(z-.012-px*1.5*slope))), safe=texture(uSafe,vec3(s,stored(z-.014-px*4.*slope)));
          ${first
            ? `float w=near*seen*(max(uWhole,smoothstep(.02,.14,c)*max(safe,${trace})*smoothstep(0.,.03,inside))); other-=uWhole*seen; inWide=seen*smoothstep(0.,.03,inside);`
            : `float w=near*seen*smoothstep(.05,.3,c)*max(safe,${trace})*smoothstep(0.,.04,inside)*other${tall ? '*(1.-inWide)' : ''};`}
          if(w>0.){ vec2 gx=at(${i},vW+wx)-q, gy=at(${i},vW+wy)-q; sum+=vec4(${pic},1.)*w; } } } } }`;
const frag = kind => { const gear = kind === 'gear', hull = kind === 'shell' || kind === 'floor', trace = hull ? '1e-12' : '1e-6', turn = i => gear ? `(reel<0?q:turned(${i},q))` : 'q'; return `
uniform sampler2D uPic[${N}], uWay, uSeat; uniform highp sampler2DShadow uSeen, uSafe;
uniform mat4 uInto[${A}]; uniform vec3 uFrom[${A}]; uniform vec4 uEdge[${A}], uCell[${A}], uPlace[${A}]; uniform float uGrain[${A}], uWhole, uDusk; uniform vec2 uRest; uniform int uNow[4]; uniform float uOn[4];
${hull ? 'uniform sampler2D uEmpty; uniform vec4 uEmptyEdge;' : ''}
${kind === 'floor' ? 'uniform sampler2D uReflect; uniform vec2 uScreen; uniform float uMirror;' : ''}
varying vec3 vW, vAt, vTone;
${LIGHT}${hull ? LAMPS : ''}${kind === 'gear' ? MACHINES : kind === 'speakers' ? CONES : ''}
vec2 at(int i, vec3 w){ vec3 p=(uInto[i]*vec4(w,1.)).xyz; return (p.xy/min(p.z,-.01)*-1.-uEdge[i].xy)/uEdge[i].zw; }
${gear ? `uniform vec4 uReel[2], uTurn; const vec3 AXIS=vec3(${AXIS.map(x => x.toFixed(5))}); int reel=-1;
// where to look in a picture for a spot on a turning reel. Only the ring with the windows moves: hub and rim look the same all the way round, so they keep their light
vec2 turned(int i, vec2 q){ vec4 R=uReel[reel]; vec3 d=vW-uFrom[i], s=uFrom[i]+d*dot(R.xyz-uFrom[i],AXIS)/dot(d,AXIS)-R.xyz, side=vec3(AXIS.z,0.,-AXIS.x);
  vec2 a=vec2(dot(s,side),s.y), t=reel==0?uTurn.xy:uTurn.zw; float r=length(a)/R.w; if(r<.40||r>.90) return q;
  return at(i,R.xyz+side*(a.x*t.x+a.y*t.y)+vec3(0.,a.y*t.x-a.x*t.y,0.)); }` : ''}
${hull ? `// nothing is perfectly even: four kinds of humps between 0 and 1, one hump for every step of 1. They come from a small picture (uneven, below), which costs next to nothing
uniform sampler2D uHumps; vec4 humps(vec2 p){ return texture2D(uHumps,p*.015625); }` : ''}
float stored(float z){ return ${FAR.toFixed(1)}*(z-${NEAR})/(z*${(FAR - NEAR).toFixed(3)}); }
vec3 srgb(vec3 c){ return mix(c*12.92,1.055*pow(max(c,1e-5),vec3(1./2.4))-.055,step(.0031308,c)); }
// a picture of the way: they share one sheet, except the last
vec3 along(int i, vec2 q, vec2 gx, vec2 gy){ return i==${LAST}?textureGrad(uSeat,q,gx,gy).rgb:textureGrad(uWay,uPlace[i].xy+q*uPlace[i].zw,gx*uPlace[i].zw,gy*uPlace[i].zw).rgb; }
void main(){
  vec3 toCam=normalize(cameraPosition-vAt), wx=dFdx(vW), wy=dFdy(vW), n=normalize(cross(wx,wy)); if(dot(n,toCam)<0.) n=-n;
  // spots no picture shows: the object's own average colour, lit softly from above, tinted like whatever is around it. Walls and floor have a picture of the empty room for this, all the way: the table and the speakers used to hide some floor that shows now that they are taller. From the front the polished floor is a little lighter than on that picture, from behind him darker. The lamps in the ceiling are always white
  float lit=vTone.g>.999&&vW.y>4.?1.:.9+n.y*(n.y>0.?.4:.35), bare=0.; vec4 sum=vec4(srgb(min(vTone*lit,1.)),1.)*.02;
  { vec3 p=(uInto[0]*vec4(vW,1.)).xyz, o=normalize(uFrom[0]-vW)-toCam; if(p.z<-.1${hull ? '' : '&&uRest.x>0.'}){ vec2 a=p.xy/-p.z; ${hull
    ? `vec2 q=(a-uEmptyEdge.xy)/uEmptyEdge.zw, m=min(q,1.-q); float near=1./(1e-6+.5*dot(o,o)); bare=smoothstep(0.,.05,min(m.x,m.y)); vec3 plain=textureLod(uEmpty,q,0.).rgb;${kind === 'floor' ? ' plain*=mix(1.,mix(1.05,.95,smoothstep(0.,.5,uDusk)),1.-uRest.x);' : ''} sum=mix(sum,vec4(plain,1.)*(.02+near*near*1e-3*uRest.x),bare);`
    : `vec2 q=(a-uEdge[0].xy)/uEdge[0].zw, m=min(q,1.-q); sum=mix(sum,vec4(textureLod(uPic[0],q,5.).rgb,1.)*.02,uRest.x*.65*smoothstep(0.,.05,min(m.x,m.y)));`} } }
  if(uNow[0]>=0){ int i=uNow[0]; vec3 p=(uInto[i]*vec4(vW,1.)).xyz; if(p.z<-.1){ vec2 q=(p.xy/-p.z-uEdge[i].xy)/uEdge[i].zw, m=min(q,1.-q); vec3 soft=i==${LAST}?textureLod(uSeat,q,5.).rgb:textureLod(uWay,uPlace[i].xy+clamp(q,.01,.99)*uPlace[i].zw,4.5).rgb;
    sum=mix(sum,vec4(soft,1.)*.02,(1.-uRest.x)*(1.-bare)*${hull ? '.94' : '.2'}*smoothstep(0.,.04,min(m.x,m.y))); } }
  ${gear ? 'for(int k=0;k<2;k++){ vec3 r=vW-uReel[k].xyz; float h=dot(r,AXIS); if(abs(h)<.045&&length(r-h*AXIS)<uReel[k].w) reel=k; }' : ''}
  float other=1., inWide=0.;
  if(uRest.x>0.){ ${views.map((v, i) => { const s = i && v.name !== 'tall' ? 'uRest.y' : 'uRest.x', l = look(i, s, `textureGrad(uPic[${i}],${turn(i)},gx,gy).rgb`, !i, v.name === 'tall', trace); return s === 'uRest.y' ? `if(uRest.y>0.) ${l}` : l; }).join('\n')} }
  for(int k=0;k<4;k++){ int i=uNow[k]; if(i<0) break; ${look('i', 'uOn[k]', `along(i,${turn('i')},gx,gy)`, false, false, trace)} }
  vec3 col=sum.rgb/sum.a;
  ${kind === 'floor' ? `// the floor has been walked on: where it is worn it shines less, the varnish is a little wavy, and there are fine scratches and scuffs
  vec2 g=vW.xz; vec4 h1=humps(g*1.3), h2=humps(g*4.1+7.); float fine=smoothstep(.030,.004,length(wx)+length(wy)), rub=.55*h1.r+.30*h2.g+.15*humps(g*13.+3.).b, scuff=smoothstep(.62,.86,humps(vec2(g.x*2.1+g.y*.8,g.y*9.-g.x*3.)+40.).a)*smoothstep(.45,.75,h2.r);
  float shine=mix(.55,1.45,rub)*(1.-.5*scuff); col*=1.-.022*(rub-.5)-.010*scuff-.05*fine*smoothstep(.93,.99,humps(g*vec2(160.,38.)).r)*h2.b;
  if(uMirror>0.){ vec2 s=gl_FragCoord.xy/uScreen+(humps(g*7.+11.).ga-.5)*vec2(.007,.016); vec4 r=vec4(0.); for(int i=0;i<7;i++) r+=textureLod(uReflect,s+vec2(0.,(float(i)-3.)*.006*(1.6-shine*.6)),0.); r/=7.; col=mix(col,r.rgb/max(r.a,.001),r.a*.17*shine*uMirror); }` : kind === 'shell' ? 'if(vW.y<4.) col*=1.-.022*(humps(vec2(vW.x+vW.z,vW.y)*.9).r-.5)-.014*(humps(vec2(vW.x-vW.z,vW.y)*3.7+5.).g-.5);' : ''}
  ${hull ? '// behind his eyes the light gathers on the desk and the room falls back a little\n  col*=1.-uDusk*(.04+.13*smoothstep(.4,6.5,length(vW.xz)));' : ''}
  // the lamps: what each of them does to this spot
  if(uShow>0.){ float grain=grainOf(gl_FragCoord.xy); vec3 c=toLight(clamp(col,0.,1.));
    ${kind === 'shell' ? 'if(vTone.g>.999&&vW.y>4.) c=gentle(air(lampAt(vW.xz)*1.35,vW,grain)); else' : ''} ${kind === 'floor' ? 'c=gentle(air(c*(lamplight(vW,n)+keylight(vW,n))+mirrored(vW,toCam)*uShow*shine,vW,grain));' : kind === 'gear' ? 'c=gentle(glowing(air(c*(lamplight(vW,n)+keylight(vW,n)),vW,grain),c,vW));' : kind === 'speakers' ? 'c=showlit(c*(1.+.55*(uPump-.25)*max(onCone(vW,0),onCone(vW,1))),vAt,n,grain);' : 'c=showlit(c,vAt,n,grain);'} col=toSee(c); }
  // a trace of noise keeps the white walls from banding
  col+=(fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453)-.5)/255.;
  gl_FragColor=vec4(col,1.); }`; };

// The picture with the humps: 64 of them in either direction, then it begins again without a seam. Each colour has humps of its own
function uneven() { const n = 512, c = 64, k = n / c, d = new Uint8Array(n * n * 4), at = Uint8Array.from({ length: c * c * 4 }, () => Math.random() * 256), s = x => x * x * (3 - 2 * x);
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const i = Math.floor(x / k), j = Math.floor(y / k), u = s(x / k - i), v = s(y / k - j), a = (j * c + i) * 4, b = (j * c + (i + 1) % c) * 4, e = ((j + 1) % c * c + i) * 4, f = ((j + 1) % c * c + (i + 1) % c) * 4; for (let q = 0; q < 4; q++) d[(y * n + x) * 4 + q] = (at[a + q] * (1 - u) + at[b + q] * u) * (1 - v) + (at[e + q] * (1 - u) + at[f + q] * u) * v; }
  const t = new THREE.DataTexture(d, n, n); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.needsUpdate = true; return t; }

export async function loadRoom(R, progress = () => {}) {
  let done = 0; const tick = x => { progress(++done / (N + 4)); return x; };
  const draco = new DRACOLoader().setDecoderPath(DIR + 'draco/'), gltf = new GLTFLoader().setDRACOLoader(draco);
  const picture = async name => { const t = await new THREE.TextureLoader().loadAsync(DIR + name + '.webp'); t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = R.capabilities.getMaxAnisotropy(); return tick(t); };
  const list = fetch(DIR + 'seen.bin').then(r => r.arrayBuffer()).catch(() => null);
  const [file, bare, along, seat, ...pics] = await Promise.all([gltf.loadAsync(DIR + 'shapes.glb').then(tick), ...['empty', 'way', 'seat', ...views.map(v => v.name)].map(picture)]); draco.dispose();
  const group = new THREE.Group(), shape = n => { const g = file.scene.getObjectByName(n).geometry; g.setAttribute('tone', g.attributes.color); g.deleteAttribute('color'); return g; };

  /* what each picture could see: the same shapes, measured from where it was taken */
  const plain = new THREE.MeshBasicMaterial({ side: THREE.DoubleSide, colorWrite: false }), stage = new THREE.Scene(), shapes = { gear: shape('gear'), speakers: shape('speakers'), desk: shape('desk'), shell: shape('shell'), floor: shape('floor') };
  for (const g of Object.values(shapes)) { const m = new THREE.Mesh(g, plain); m.frustumCulled = false; stage.add(m); }
  // "safe" pulls back a few pixels from every outline, where a picture's edge pixels mix two objects
  const grow = new THREE.ShaderMaterial({ depthTest: true, depthFunc: THREE.AlwaysDepth, colorWrite: false, uniforms: { d: { value: null }, s: { value: new THREE.Vector2() } }, vertexShader: 'varying vec2 u; void main(){ u=uv; gl_Position=vec4(position.xy,0.,1.); }',
    fragmentShader: 'uniform highp sampler2D d; uniform vec2 s; varying vec2 u; void main(){ float m=1.; for(int y=-3;y<=3;y++) for(int x=-3;x<=3;x++) m=min(m,texture2D(d,u+vec2(x,y)*s).r); gl_FragDepth=m; }' });
  const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), grow), flat = new THREE.Scene(); quad.frustumCulled = false; flat.add(quad);
  // one sheet holds what every picture could see, because a page can only use 16 images at once. Tallest first, so little is wasted
  const cells = [], size = v => { const w = v === wide ? 2048 : v.name === 'seat' ? 1700 : v.name === 'tall' ? 680 : way.includes(v) ? Math.round(v.size[0] * .7) : 1360; return [w, Math.round(w * v.size[1] / v.size[0])]; }; let x = 0, y = 0, row = 0;
  for (const i of all.map((v, i) => i).sort((a, b) => size(all[b])[1] - size(all[a])[1])) { const [w, h] = size(all[i]); if (x + w > 4096) { x = 0; y += row; row = 0; } cells[i] = [x, y, w, h]; x += w; row = Math.max(row, h); }
  const SW = 4096, SH = y + row, sheet = compare => { const t = new THREE.DepthTexture(SW, SH, THREE.UnsignedIntType); if (compare) { t.compareFunction = THREE.LessEqualCompare; t.minFilter = t.magFilter = THREE.LinearFilter; } return new THREE.WebGLRenderTarget(SW, SH, { depthTexture: t }); };
  const raw = sheet(), seen = sheet(true), safe = sheet(true), into = [], cam = new THREE.PerspectiveCamera(), was = [R.shadowMap.autoUpdate, R.autoClear]; cam.matrixAutoUpdate = false; R.shadowMap.autoUpdate = R.autoClear = false;
  for (const t of [raw, seen, safe]) { R.setRenderTarget(t); R.clear(); }
  all.forEach((v, i) => {
    const from = new THREE.Vector3(...v.position);
    cam.matrix.lookAt(from, new THREE.Vector3(...v.target), up).setPosition(from); cam.matrixWorldNeedsUpdate = true; cam.updateMatrixWorld(true); into.push(cam.matrixWorldInverse.clone());
    cam.projectionMatrix.makePerspective(v.l * NEAR, v.r * NEAR, v.t * NEAR, v.b * NEAR, NEAR, FAR); cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
    for (const t of [raw, seen]) { t.viewport.set(...cells[i]); R.setRenderTarget(t); R.render(stage, cam); }
  });
  grow.uniforms.d.value = raw.depthTexture; grow.uniforms.s.value.set(1 / SW, 1 / SH); R.setRenderTarget(safe); R.render(flat, cam); R.setRenderTarget(null); [R.shadowMap.autoUpdate, R.autoClear] = was; raw.dispose();

  // now that the pictures know what they see, the table and the speakers go up to where they stand here
  for (const n in lift) { const g = shapes[n], p = g.attributes.position; g.setAttribute('old', p.clone()); for (let i = 0; i < p.count; i++) p.setY(i, p.getY(i) + lift[n](p.getY(i))); p.needsUpdate = true; }

  const V4 = (...a) => new THREE.Vector4(...a), u = { uPic: { value: pics }, uWay: { value: along }, uSeat: { value: seat }, uEmpty: { value: bare }, uEmptyEdge: { value: V4(empty.l, empty.b, empty.r - empty.l, empty.t - empty.b) }, uSeen: { value: seen.depthTexture }, uSafe: { value: safe.depthTexture },
    uInto: { value: into }, uFrom: { value: all.map(v => new THREE.Vector3(...v.position)) }, uEdge: { value: all.map(v => V4(v.l, v.b, v.r - v.l, v.t - v.b)) }, uGrain: { value: all.map((v, i) => (v.r - v.l) / cells[i][2]) }, uCell: { value: cells.map(c => V4(c[0] / SW, c[1] / SH, c[2] / SW, c[3] / SH)) },
    uPlace: { value: all.map(v => v.place ? V4(v.place[0] / SHEET[0], 1 - (v.place[1] + v.place[3]) / SHEET[1], v.place[2] / SHEET[0], v.place[3] / SHEET[1]) : V4(0, 0, 1, 1)) },
    uWhole: { value: 1 }, uDusk: { value: 0 }, uRest: { value: new THREE.Vector2(1, 1) }, uNow: { value: [-1, -1, -1, -1] }, uOn: { value: [0, 0, 0, 0] }, uReflect: { value: null }, uScreen: { value: new THREE.Vector2(1, 1) }, uMirror: { value: 1 }, uHumps: { value: uneven() }, uReel: { value: REELS.map(r => V4(...r)) }, uTurn: { value: V4(1, 0, 1, 0) }, ...lamps, ...machines };
  const parts = {}; for (const [n, g] of Object.entries(shapes)) { const m = parts[n] = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: u, vertexShader: vert(n), fragmentShader: frag(n), side: THREE.DoubleSide, toneMapped: false })); m.name = n; m.frustumCulled = false; group.add(m); } parts.gear.renderOrder = -4; parts.shell.renderOrder = -3;

  /* Most of the gear's 300,000 triangles are behind other things, wherever the camera goes. seen.bin says which ones show in the wide shot, on the camera's way, and behind his eyes (scripts/room/seen.js), and only those are drawn there. Without a list that fits, all of them are */
  const whole = shapes.gear, some = await list.then(b => { const n = whole.index.count / 3, long = Math.ceil(n / 8); if (b?.byteLength !== 4 + 3 * long || new DataView(b).getUint32(0, true) !== n) return null;
    return [0, 1, 2].map(k => { const bits = new Uint8Array(b, 4 + k * long, long), from = whole.index.array, to = new Uint32Array(from.length), g = new THREE.BufferGeometry(); let m = 0; for (let i = 0; i < n; i++) if (bits[i >> 3] >> (i & 7) & 1) for (let v = i * 3; v < i * 3 + 3; v++) to[m++] = from[v];
      for (const a in whole.attributes) g.setAttribute(a, whole.attributes[a]); g.userData.whole = whole; return g.setIndex(new THREE.BufferAttribute(to.slice(0, m), 1)); }); });

  /* invisible surfaces that only show the shadows of whoever is added to the room */
  const catcher = (w, h, x, y, z, o) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.ShadowMaterial({ color: '#26282a', opacity: o, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 })); m.rotation.x = -Math.PI / 2; m.position.set(x, y, z); m.receiveShadow = true; group.add(m); return m; };
  catcher(1.16, .78, -.02, .7715 + TABLE, .03, .24); catcher(14, 14, 0, .003, 0, .2);
  let speed = 0; const at = [0, 0], step = THREE.MathUtils.smoothstep, marks = [0, ...way.map(v => v.e)];
  return { group, parts, uniforms: u,
    // the reels run while music plays. They take a moment to get going and to stop, like the real thing
    spin(dt, on) { speed += (on - speed) * Math.min(1, dt * 1.8); REELS.forEach((r, i) => { at[i] = (at[i] + r[4] * speed * dt) % (Math.PI * 2); }); u.uTurn.value.set(Math.cos(at[0]), Math.sin(at[0]), Math.cos(at[1]), Math.sin(at[1])); },
    // e: how far along the flight the camera is, 0 in the wide shot and 1 behind his eyes. The pictures on either side of it count, and the ones beyond those fade in and out. flown: it is the page's own camera, which never goes anywhere that seen.bin doesn't know
    update(cam, e = 0, flown = false) {
      const p = cam.position; if (some) parts.gear.geometry = !flown ? whole : e >= 1 ? some[2] : e <= 0 && Math.abs(p.x - eye.x) < .30 && Math.abs(p.y - eye.y) < .12 && Math.abs(p.z - eye.z + .095) < .105 ? some[0] : some[1];
      u.uWhole.value = 1 - step(cam.position.distanceTo(eye), .001, .02); u.uDusk.value = THREE.MathUtils.smootherstep(e, .5, 1); u.uRest.value.set(1 - step(e, marks[1], marks[2]), 1 - step(e, .02, marks[1]));
      let i = 1; while (i < marks.length - 1 && e > marks[i]) i++; const s = i - 1 + (e - marks[i - 1]) / (marks[i] - marks[i - 1]);   // 0 in the wide shot, 1 at the first picture of the way, and so on
      const on = way.map((v, k) => [N + k, (1 - step(Math.abs(k + 1 - s), 1, 1.95)) * step(e, 0, .05), Math.abs(k + 1 - s)]).filter(a => a[1] > 0).sort((a, b) => a[2] - b[2]).slice(0, 4);
      for (let k = 0; k < 4; k++) { u.uNow.value[k] = on[k]?.[0] ?? -1; u.uOn.value[k] = on[k]?.[1] ?? 0; } } };
}
