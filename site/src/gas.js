// Smoke. It comes out of two nozzles in the floor behind him, one to his left and one to his right, and from nowhere else. Seen through his eyes there are two more like them at the far end, left and right of the player.
// While a song plays, cold fog runs out of both and lies on the floor. Once there are drums, both blow at the same moment, on the beat he nods on. Everything drifts the same way, the way the air in the room goes.
// How it rolls was worked out beforehand, like real air (people/smoke): two jets and a loop of the fog, moment by moment, on one picture each. Of every moment the picture knows how dense it is and how light from above, from the left and from the right gets into it,
// so here it only has to be put up at the right spot and lit by whatever the lamps do.
import * as THREE from 'three';
import { LIGHT, lamps } from './light.js';
import { JETS, FOG } from './smoke.js';
const MOST = 14, BEND = 1 / 1.7, LIFE = JETS.sheets[0].seconds / 1.2, WIND = [.10, 0, -.04];
// where the nozzles are, in metres, at both ends of the room, and how big their jets are
export const NOZZLES = [[[-1.02, -3.05], [1.02, -3.05]], [[-2.45, 3.75], [2.45, 3.75]]], TALL = [.95, .80];
const n = x => x.toFixed(4), boxes = s => s.sheets.flatMap(k => k.box);

function sheet(kind, uniforms, most) {
  const { sheets, rows } = kind, [s] = sheets, B = boxes(kind), g = new THREE.InstancedBufferGeometry();
  // two pieces: one stands up at the nozzle and turns to face you, the other lies on the floor in front of it, for the smoke that is nearer than the nozzle
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, 0, 0, 1, 0, 0, 1, 1, 0, -1, 1, 0, -1, -1, 0, 1, -1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3, 4, 5, 1, 4, 1, 0]);
  const spot = new THREE.InstancedBufferAttribute(new Float32Array(most * 3), 3), how = new THREE.InstancedBufferAttribute(new Float32Array(most * 4), 4); for (const b of [spot, how]) b.setUsage(THREE.DynamicDrawUsage); g.setAttribute('spot', spot); g.setAttribute('how', how); how.array.fill(-99); g.instanceCount = most;
  const mesh = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: { ...uniforms, uSheet: { value: null }, uBox: { value: B.map(b => new THREE.Vector3(...b)) } }, transparent: true, depthWrite: false, toneMapped: false, side: THREE.DoubleSide, vertexShader: `
    attribute vec3 spot; attribute vec4 how; uniform float uNow; uniform vec2 uFog; uniform vec3 uBox[${B.length}]; varying vec2 vAt; varying vec3 vHow, vTop, vLeft, vRight; varying vec2 vTile;
    ${LIGHT}
    void main(){
      gl_Position=vec4(2.,2.,2.,1.); float dense, f, way=sign(how.z), size=abs(how.z); vec3 p=spot, box;
      ${s.loop ? `// spot: where. how: which end of the room, where in the loop it began, how big (less than 0: the other way round), how dense
      float on=uFog[int(how.x)]; if(on<=.002) return; f=fract(uNow/${n(s.seconds)}+how.y)*${n(s.n)}; vTile=vec2(floor(f),mod(floor(f)+1.,${n(s.n)})); box=uBox[0]; size*=mix(.55,1.,on); dense=how.w*on;`
      : `// how: when it went off, which of the jets, how big (less than 0: the other way round), how dense
      float t=uNow-how.x, x=t/${n(LIFE)}; if(t<0.||x>=1.) return; f=max(${n(s.n)}*pow(x,${n(BEND)})-1.,0.); vTile=vec2(floor(f),min(floor(f)+1.,${n(s.n - 1)})); box=mix(uBox[int(how.y*${n(s.n)}+vTile.x+.5)],uBox[int(how.y*${n(s.n)}+vTile.y+.5)],fract(f)); vTile+=how.y*${n(s.n)};
      dense=how.w*pow(1.-x,1.15); p+=vec3(${WIND.map(n)})*t*smoothstep(0.,1.4,t);`}
      vec3 to=vec3(cameraPosition.x-p.x,0.,cameraPosition.z-p.z); float away=length(to); to/=away; vec3 side=vec3(to.z,0.,-to.x);
      vec3 q=side*position.x*box.x*size*way; if(position.y<0.) q+=to*box.y*size*${n(1 / Math.tan(11 * Math.PI / 180))}+vec3(0.,.012,0.); else q.y+=.012+position.y*box.z*size;   // the pictures look down on the smoke by 11 degrees
      vAt=vec2(position.x*.5+.5,position.y<0.?0.:(box.y+position.y*box.z)/(box.y+box.z)); vHow=vec3(fract(f),dense*smoothstep(.7,2.2,away),0.);
      vec3 at=p+vec3(q.x,clamp(q.y,.25,2.4),q.z), l=vec3(1.), r=l; vTop=l;
      if(uShow>0.){ vTop=lamplight(at,vec3(0.,1.,0.)); l=lamplight(at,-side); r=lamplight(at,side); }
      vLeft=way>0.?l:r; vRight=way>0.?r:l; gl_Position=projectionMatrix*viewMatrix*modelMatrix*vec4(p+q,1.); }`, fragmentShader: `
    uniform sampler2D uSheet; varying vec2 vAt; varying vec3 vHow, vTop, vLeft, vRight; varying vec2 vTile;
    ${LIGHT}
    // one moment out of the picture: how the light falls into it, and how dense it is
    vec4 moment(float i){ vec2 c=(vec2(mod(i,${n(s.cols)}),${n(rows)}-1.-floor(i/${n(s.cols)}))+clamp(vAt,.004,.996))/vec2(${n(s.cols * 2)},${n(rows)}); float d=texture2D(uSheet,c+vec2(.5,0.)).g; return vec4(texture2D(uSheet,c).rgb,d*d); }
    vec3 pale(vec3 c){ return mix(c,vec3(dot(c,vec3(.30,.45,.25))),uPale); }
    void main(){
      vec4 s=mix(moment(vTile.x),moment(vTile.y),vHow.x); float a=s.a*vHow.y; if(a<.003) discard;
      ${s.loop ? '' : 's.r+=(1.-s.r)*.88*exp(-vAt.y*vAt.y*5.);   // the white floor throws light back up into the foot of a jet'}
      gl_FragColor=vec4(toSee(gentle(max(pale(vTop)*(s.r*.95+.05)+pale(vLeft)*s.g*.28+pale(vRight)*s.b*.28,0.)*uBright)),a); }`.replace('uniform sampler2D', 'uniform float uBright, uPale; uniform sampler2D') }));
  mesh.frustumCulled = false; mesh.renderOrder = s.loop ? 8 : 9; mesh.visible = false; return { mesh, spot, how }; }

export class Gas {
  constructor() {
    this.now = 0; this.beat = this.at = 0; this.last = this.shot = -99; this.fog = [0, 0]; this.u = { ...lamps, uNow: { value: 0 }, uFog: { value: new THREE.Vector2() }, uBright: { value: .66 }, uPale: { value: .30 } };
    this.jets = sheet(JETS, this.u, MOST); this.low = sheet(FOG, this.u, 4); this.group = new THREE.Group(); this.group.add(this.low.mesh, this.jets.mesh);
    NOZZLES.forEach((two, end) => two.forEach(([x, z], i) => { const k = end * 2 + i; this.low.spot.setXYZ(k, x, 0, z); this.low.how.setXYZW(k, end, i * .43 + end * .21, i ? -1 : 1, 1); })); }
  async load(base) { const l = new THREE.TextureLoader(); await Promise.all([[this.jets, 'jets'], [this.low, 'fog']].map(async ([k, f]) => { const t = await l.loadAsync(`${base}smoke/${f}.webp`); t.colorSpace = THREE.NoColorSpace; t.generateMipmaps = false; t.minFilter = t.magFilter = THREE.LinearFilter; k.mesh.material.uniforms.uSheet.value = t; })); return this; }
  // Keeps time. m: the music, as in main.js. e: 0 in the wide shot, 1 behind his eyes. busy(x, z): somebody stands there. wide: less than 1 on a narrow screen, where the nozzles are closer together.
  // It goes off with every beat of a slow song and with every second one of a quick song, a touch ahead, because smoke takes a moment to open up. No drums, no jets: a guitar on its own gets the fog on the floor and nothing else
  time(m, e, dt, busy = () => false, wide = 1) {
    const end = e < .5 ? 0 : 1; this.fog.forEach((v, i) => { const on = m.playing && i === end ? 1 : 0; this.fog[i] = on ? Math.min(1, v + dt / 3.2) : Math.max(0, v - dt / (m.playing ? .6 : 2.4)); }); this.wide = wide;
    const per = m.bpm > 92 ? 2 : 1, b = Math.floor((m.beats + .07 * m.bpm / 60) / per); if (!m.playing) { this.beat = b; return; } if (b <= this.beat && b > this.beat - 3) return; this.beat = b; if (this.now - this.shot < .55 || m.ear.drums < .5) return;
    this.blow(end, (b & 1 ? .86 : .96) + .08 * m.ear.full, .74 + .26 * m.ear.full, busy); }
  // both nozzles at once. Never twice the same: the left one and the right one take turns with the two jets, and now and then the other way round
  blow(end, size, dense, busy = () => false) {
    this.shot = this.now; this.turn = ((this.turn ?? 0) + 1) % 4; NOZZLES[end].forEach(([x, z], i) => { if (!busy(x * this.wide, z)) this.jet(x * (this.wide ?? 1), z, (i + this.turn) % 2, size * TALL[end] * (this.turn > 1 ? -1 : 1) * (i ? -1 : 1), dense); }); }
  jet(x, z, which, size, dense) { const i = this.at++ % MOST, { spot, how } = this.jets; spot.setXYZ(i, x, 0, z); how.setXYZW(i, this.now, which, size, dense); spot.needsUpdate = how.needsUpdate = true; this.last = Math.max(this.last, this.now + LIFE); }
  // the bass comes back: both of them, as hard as they can
  burst(strong = 1, inside = false) { this.blow(inside ? 1 : 0, 1.10 + .12 * strong, 1); }
  update(dt) {
    this.now += dt; this.u.uNow.value = this.now; const ease = v => v * v * (3 - 2 * v); this.u.uFog.value.set(ease(this.fog[0]), ease(this.fog[1])); this.jets.mesh.visible = this.now < this.last; this.low.mesh.visible = this.fog[0] + this.fog[1] > 0;
    if (this.wide !== this.was) { this.was = this.wide; NOZZLES.forEach((two, end) => two.forEach(([x], i) => this.low.spot.setX(end * 2 + i, x * this.wide))); this.low.spot.needsUpdate = true; } }
}
