// The rest of the studio on his desk: a sampler with pads, a cassette recorder, tapes and cables. Made in Blender (gear/ next to this site) and baked in the white room, so all
// their light is in one picture; the lamps change it like everything else. While music plays the machines are on: pads light up under the drums and under his fingers, the meters and the little screen follow the song, and the cassette turns.
// Whatever he takes hold of moves with him: pads and keys go down, knobs and the wheel turn, faders slide (work.js says how far).
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js';
import info from '../scripts/gear/gear.json';
import { LIGHT, lamps } from './light.js';
import { MOVES, recorder as C, sampler as S, spot } from './work.js';
const DIR = import.meta.env.BASE_URL + 'gear3d/', WAVE = 72, TURNS = [...S.knobs, S.wheel, ...C.knobs];   // TURNS: whatever goes round, by its number: 31-35 and 48-70
// uv1 says which part a spot belongs to, and where on its face it is: 1-16 the pads, 20 the recorder's meters, 21 the sampler's screen, 22 and 23 the hubs in the cassette, 24 the power light, 25-28 the four mute buttons, 29 play. The rest is what he can move, see gear/build/gear.py. Up to 42 belongs to the sampler, from 43 on to the recorder
const vert = `attribute vec2 uv1; uniform vec3 uHub[2],uAxle[2]; uniform vec2 uTurn; uniform float uMove[${MOVES}]; uniform vec3 uMid[${TURNS.length}],uOut[2],uFar; varying vec2 vSpot,vPart; varying vec3 vAt,vN;
void round_(inout vec3 p, inout vec3 n, vec3 mid, vec3 k, float a){ float c=cos(a),s=sin(a); vec3 d=p-mid; p=mid+d*c+cross(k,d)*s+k*dot(k,d)*(1.-c); n=n*c+cross(k,n)*s+k*dot(k,n)*(1.-c); }
void main(){ vec3 p=position,n=normal; int id=int(uv1.x);
  if(id==22||id==23) round_(p,n,uHub[id-22],uAxle[id-22],id==22?uTurn.x:uTurn.y);
  else if(id>30&&id<36||id>47&&id<71) round_(p,n,uMid[id<36?id-31:id-43],uOut[id<43?0:1],uMove[id]);
  else if(id>42&&id<48) p+=uFar*uMove[id];
  else if(id>0&&id<17||id==29||id==30||id>35&&id<39) p-=uOut[0]*uMove[id]*(id<17?.0016:.0018);
  else if(id>70) p-=uOut[1]*uMove[id]*.0028;
  vSpot=vec2(uv.x,1.-uv.y); vPart=vec2(uv1.x,1.-uv1.y); vAt=(modelMatrix*vec4(p,1.)).xyz; vN=mat3(modelMatrix)*n; gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.); }`;
const frag = `uniform sampler2D uPic,uWave; uniform float uPad[17],uBar[5],uPeak[5],uHead,uOn,uBeat; uniform vec3 uDesk[4]; uniform vec2 uCap[5]; uniform vec3 uInk,uInk2; varying vec2 vSpot,vPart; varying vec3 vAt,vN;
${LIGHT}
float in_(float a,float b,float x,float w){ return smoothstep(a-w,a+w,x)*smoothstep(b+w,b-w,x); }
void main(){
  vec3 n=normalize(vN),toCam=cameraPosition-vAt; if(dot(n,toCam)<0.) n=-n; vec3 c=toLight(texture2D(uPic,vSpot).rgb),own=vec3(0.); int id=int(vPart.x); vec2 q=vec2((fract(vPart.x)-.02)/.96,vPart.y),w=fwidth(q)*.7;
  if(id>0&&uOn>0.){
    if(id<17){ vec2 e=abs(q-.5)*2.; float edge=max(e.x,e.y),soft=.55+.45*exp(-dot(q-.5,q-.5)*7.); own=mix(uInk,uInk2,float((id-1)%4)/3.)*(uPad[id]*soft+.035*smoothstep(.7,1.,edge)); }
    else if(id==20){ vec2 g=q*vec2(1.10,1.24)-vec2(.05,.12); float r=floor(g.y*5.),y=fract(g.y*5.),x=g.x*30.,s=floor(x); int i=4-int(clamp(r,0.,4.));
      if(g.x>0.&&g.x<1.&&g.y>0.&&g.y<1.){ float cell=in_(.12,.88,fract(x),fwidth(x)*.7)*in_(.20,.80,y,fwidth(g.y*5.)*.7),on=step(s+.5,uBar[i]*30.)+.9*step(abs(s-floor(uPeak[i]*30.)),.5); own=(s<21.?vec3(.38,.62,1.):s<27.?vec3(1.,.55,.16):vec3(1.,.10,.06))*cell*(.022+.62*min(on,1.)); } }
    else if(id==21){ float x=q.x*${WAVE}.,v=texture2D(uWave,vec2(fract((floor(x)+.5)/${WAVE}.+uHead),.5)).r,y=abs(q.y-.44)*2.6,ink=in_(.18,.82,fract(x),fwidth(x)*.7)*smoothstep(v+.05+w.y*2.,v+.05-w.y*2.,y);
      float b=q.x*4.,dot_=in_(.30,.70,fract(b),.03)*in_(.86,.93,q.y,w.y+.01); own=vec3(.050,.045,.11)*(1.-.5*length(q-.5))+vec3(.62,.78,1.)*(ink*.62+dot_*(abs(floor(b)-uBeat)<.5?.8:.10)); }
    else if(id>24&&id<29) own=vec3(1.,.52,.14)*(.10+.75*uBar[id-25]);
    else if(id==29) own=vec3(.35,1.,.55)*.42;
    own*=uOn; }
  if(id==24) own=vec3(1.,.06,.03)*.75;
  // under every fader there is a little shadow, and it goes along
  if(id==0){ vec3 d=vAt-uDesk[0]; float h=dot(d,uDesk[3]); if(abs(h)<.0012){ vec2 g=vec2(dot(d,uDesk[1]),dot(d,uDesk[2])); if(g.x>-.150&&g.x<-.018&&g.y>.012&&g.y<.088) for(int i=0;i<5;i++){ vec2 e=abs(g-uCap[i])-vec2(.0050,.0088); c*=mix(.10,1.,smoothstep(-.0012,.0046,length(max(e,0.))+min(max(e.x,e.y),0.))); } } }
  if(uShow>0.) c=showlit(c,vAt,n,grainOf(gl_FragCoord.xy));
  gl_FragColor=vec4(toSee(min(gentle(c+own),1.))+(fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453)-.5)/255.,1.); }`;

// On the floor the cables from the table run on to the walls: [how thick, how high, where they touch down, where they go]. These few are drawn here, not in Blender
const RUNS = [[.0034, .0043, [[-.643, .29], [-.668, .33]], [[-.735, .387], [-.75, .40], [-.92, .53], [-1.35, .655], [-2, .60], [-2.7, .47], [-3.24, .28]]],
  [.0034, .0043, [[.60, .235], [.64, .28]], [[.70, .3025], [.72, .31], [.95, .41], [1.4, .50], [2, .53], [2.7, .48], [3.5, .33], [4.3, .06]]]];
function runs() {
  const group = new THREE.Group(), path = (pts, y) => new THREE.CatmullRomCurve3(pts.map(([x, z]) => new THREE.Vector3(x, y, z))), at = new THREE.Vector3(), way = new THREE.Vector3(), N = 80, spot = [], side = [], face = [];
  const black = new THREE.ShaderMaterial({ uniforms: { ...lamps }, toneMapped: false, vertexShader: 'varying vec3 vAt,vN; void main(){ vAt=position; vN=normal; gl_Position=projectionMatrix*viewMatrix*vec4(position,1.); }', fragmentShader: `varying vec3 vAt,vN; ${LIGHT} void main(){ vec3 n=normalize(vN),c=vec3(.0255,.0258,.0275)*(.5+1.3*smoothstep(-.4,1.,n.y)); if(uShow>0.) c=showlit(c,vAt,n,grainOf(gl_FragCoord.xy)); gl_FragColor=vec4(toSee(c),1.); }` });
  for (const [thick, y, down, on] of RUNS) { group.add(new THREE.Mesh(new THREE.TubeGeometry(path(on, y), N, thick, 7), black)); const c = path([...down, ...on], .0012);
    for (let i = 0; i <= N; i++) { c.getPointAt(i / N, at); c.getTangentAt(i / N, way); const b = spot.length / 3, fade = Math.min(1, i / 4); for (const s of [-1, 1]) { spot.push(at.x - way.z * s * .024, at.y, at.z + way.x * s * .024); side.push(s, fade); } if (i < N) face.push(b, b + 2, b + 1, b + 1, b + 2, b + 3); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(spot, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(side, 2)); g.setIndex(face);
  const soft = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, toneMapped: false, side: THREE.DoubleSide, vertexShader: 'varying vec2 vS; void main(){ vS=uv; gl_Position=projectionMatrix*viewMatrix*vec4(position,1.); }', fragmentShader: 'varying vec2 vS; void main(){ float k=1.-vS.x*vS.x; gl_FragColor=vec4(0.,0.,0.,.30*k*k*k*vS.y); }' })); soft.renderOrder = -1; group.add(soft); return group; }

export async function loadGear(R, tick = () => {}) {
  const draco = new DRACOLoader().setDecoderPath(import.meta.env.BASE_URL + 'room3d/draco/'), pic = async n => { const t = await new THREE.TextureLoader().loadAsync(DIR + n); t.anisotropy = R.capabilities.getMaxAnisotropy(); t.minFilter = THREE.LinearMipmapLinearFilter; return t; };
  const [file, light, ground] = await Promise.all([new GLTFLoader().setDRACOLoader(draco).loadAsync(DIR + 'gear.glb'), pic('gear.webp'), pic('table.webp')]); draco.dispose(); tick();
  let shape; file.scene.traverse(o => { if (o.isMesh) shape = o.geometry; }); shape.computeVertexNormals();
  const wave = new THREE.DataTexture(new Uint8Array(WAVE), WAVE, 1, THREE.RedFormat); wave.wrapS = THREE.RepeatWrapping; wave.needsUpdate = true;
  const v = a => new THREE.Vector3(...a), pad = new Float32Array(17), bar = new Float32Array(5), peak = new Float32Array(5), rest = new Float32Array(5), turn = new THREE.Vector2(), move = new Float32Array(MOVES), cap = C.faders.map(f => new THREE.Vector2(f[0], f[1]));
  const u = { uPic: { value: light }, uWave: { value: wave }, uPad: { value: pad }, uBar: { value: bar }, uPeak: { value: peak }, uHead: { value: 0 }, uOn: { value: 0 }, uBeat: { value: 0 }, uInk: { value: new THREE.Vector3() }, uInk2: { value: new THREE.Vector3() }, uHub: { value: info.hubs.map(h => v(h[0])) }, uAxle: { value: info.hubs.map(h => v(h[1])) }, uTurn: { value: turn }, uMove: { value: move }, uMid: { value: TURNS.map(([a, b, id]) => spot(id < 43 ? S : C, a, b)) }, uOut: { value: [v(S.frame[3]), v(C.frame[3])] }, uFar: { value: v(C.frame[2]) }, uDesk: { value: C.frame.map(v) }, uCap: { value: cap }, ...lamps };
  const group = new THREE.Group(), body = new THREE.Mesh(shape, new THREE.ShaderMaterial({ uniforms: u, vertexShader: vert, fragmentShader: frag, side: THREE.DoubleSide, toneMapped: false })); group.name = 'on the table'; body.frustumCulled = false; group.add(body);
  // its shadow on the table, measured in Blender: the table's picture is multiplied by this
  const { center, size, top } = info.table, under = new THREE.Mesh(new THREE.PlaneGeometry(...size), new THREE.MeshBasicMaterial({ map: ground, transparent: true, depthWrite: false, toneMapped: false, blending: THREE.CustomBlending, blendSrc: THREE.DstColorFactor, blendDst: THREE.ZeroFactor, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 })); under.rotation.x = -Math.PI / 2; under.position.set(center[0], top, center[1]); under.renderOrder = -1; group.add(under, runs());
  let head = 0, wait = 0, loud = 0, half = -1, six = -1, lit = 0, speed = 0;
  const hit = (i, v) => { pad[i] = Math.max(pad[i], v); };
  // m: the music, as in main.js. look: the colours of the song that is on, as in show.js. him: the player, for what he does to it
  return { group, update(m, dt, look, him) {
    const on = m.on > .004 ? m.on : 0, e = m.ear; let own = 0;
    if (him) { for (let i = 1; i < MOVES; i++) { const to = him.press[i], was = move[i]; if (i > 30 && i < 36 || i > 42 && i < 71) move[i] = him.set[i]; else { move[i] += (to - was) * Math.min(1, dt * (to > was ? 60 : 22)); } if (him.tap[i]) { own = 1; hit(i, .95); } }
      C.faders.forEach((f, i) => { cap[i].y = f[1] + move[43 + i]; }); if (!on) move[72] = Math.min(move[72], him.press[72]) - .85 * (1 - him.press[72]); }   // the play key sticks up while the tape stands still
    // they stay on between songs, turned down: he goes on trying things out
    lit += (Math.max(on, .5) - lit) * Math.min(1, dt * 3); u.uOn.value = lit; for (let i = 1; i < 17; i++) pad[i] *= Math.exp(-dt / (i < 5 ? .20 : .32));
    // the drums on the lower pads, the hats next to them, what he plays on the ones above. While he taps them himself, they only light up for him
    const his = him?.R.job?.grip; if (m.playing && !his) { if (e.kick) { hit(1, .35 + .55 * e.kick); hit(5, .18 * e.kick); } if (e.snap) { hit(2, .30 + .50 * e.snap); hit(6, .18 * e.snap); } const h = Math.floor(m.beats * 2), s = Math.floor(m.beats * 4); if (h !== half) { half = h; if (e.high > .3) hit(3 + (h & 1), .34 * e.high); } if (s !== six) { six = s; const n = m.note(s); if (n >= 0) hit(7 + n % 10, .16 + .30 * e.mid); } }
    // what the meters show: kick, snare, bass, voices, everything. They jump up and sink back; a mark stays at the top for a moment
    [Math.max(bar[0] * Math.exp(-dt / .22), e.kick), Math.max(bar[1] * Math.exp(-dt / .22), e.snap), e.low * .95, e.mid * .92, m.level * .5 + e.full * .45].forEach((to, i) => { to = m.playing ? Math.min(1, to) : own ? .35 + .4 * (i % 2) : 0; bar[i] += (to - bar[i]) * Math.min(1, dt * (to > bar[i] ? 26 : 8)); rest[i] -= dt; if (bar[i] >= peak[i]) { peak[i] = bar[i]; rest[i] = .7; } else if (rest[i] < 0) peak[i] = Math.max(bar[i], peak[i] - dt * .6); });
    // the little screen: the last three seconds of the song, or what he taps
    loud = Math.max(loud * Math.exp(-dt / .06), m.playing ? .12 + .55 * m.level + .33 * Math.max(e.low * .8, e.kick, e.snap) : own * .8); wait += dt; while (wait > .042) { wait -= .042; wave.image.data[head] = 255 * Math.min(1, loud); head = (head + 1) % WAVE; wave.needsUpdate = true; } u.uHead.value = head / WAVE; u.uBeat.value = ((Math.floor(m.beats) % 4) + 4) % 4;
    // the cassette turns with the song. When he winds it, it runs
    const to = him?.wind ? 8 * him.wind : on; speed += (to - speed) * Math.min(1, dt * (Math.abs(to) > 1 ? 5 : 3)); turn.x -= dt * speed * 2.7; turn.y -= dt * speed * 1.7; if (look) { u.uInk.value.fromArray(look[0]).multiplyScalar(3.2); u.uInk2.value.fromArray(look[1]).multiplyScalar(3.2); }
  } };
}
