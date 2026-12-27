// The music player on the desk: the user's own synth, from its Blender file (synth/ next to this site). The page gets a simplified shape, and all its colour comes
// from pictures of it taken in the Blender room: through his eyes, from the side the camera swings round, and from the wide spot. Each is laid over the shape from where it was taken.
// A second set of pictures holds only its own purple glow, which follows the music. Keys and pads go down under his fingers; player.js says which.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js';
import info from '../scripts/synth/views.json';
import places from '../scripts/synth/parts.json';
import { LIGHT, lamps } from './light.js';
import { TABLE } from './tall.js';
const { views, sheet: [SW, SH], desk } = info, N = views.length, NEAR = .2, FAR = 6, DIR = import.meta.env.BASE_URL + 'synth3d/', LETTERS = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'];
// where every key, pad and knob is, for his fingers: { id, x, y (its top), z0 (the edge towards him), z1 }
const spot = n => { const p = places[n]; return { id: p.id, x: (p.x[0] + p.x[1]) / 2, y: p.top + TABLE, z0: p.z[0], z1: p.z[1] }; };
export const keys = LETTERS.map(k => ({ ...spot((k.length > 1 ? 'Black key ' : 'White key ') + k), black: k.length > 1 })), knobs = Object.fromEntries(['Sound', 'Perform', 'FX', 'Key', 'Bass', 'Loop', 'BPM', 'Options', 'Volume'].map(k => { const p = spot('Knob ' + k); return [k, { ...p, z: (p.z0 + p.z1) / 2 }]; })), pads = Object.fromEntries(['Dim', 'Min', 'Maj', 'Sus', '6', 'm7', 'M7', '9'].map(k => [k, spot('Pad ' + k)]));

const vert = `#include <common>
#include <shadowmap_pars_vertex>
uniform float uPress[21]; varying vec3 vW, vAt; varying float vP;   // vW: the spot as the pictures show it, vAt: where it is now
void main(){ int id=int(uv.x*32.+.5); vP=id>0?uPress[id]:0.; vW=position; vec3 transformed=position; transformed.y-=vP*uv.y*(id>12?.0024:.0042); vAt=(modelMatrix*vec4(position,1.)).xyz;
  #include <beginnormal_vertex>
  #include <defaultnormal_vertex>
  #include <worldpos_vertex>
  #include <shadowmap_vertex>
  gl_Position=projectionMatrix*modelViewMatrix*vec4(transformed,1.); }`;
const frag = `#include <common>
#include <packing>
#include <bsdfs>
#include <lights_pars_begin>
#include <shadowmap_pars_fragment>
#include <shadowmask_pars_fragment>
uniform sampler2D uLit,uOwn; uniform highp sampler2DShadow uSeen; uniform mat4 uInto[${N}]; uniform vec3 uFrom[${N}]; uniform vec4 uEdge[${N}],uCell[${N}]; uniform float uGrain[${N}],uGlow; varying vec3 vW, vAt; varying float vP;
${LIGHT}
float stored(float z){ return ${FAR.toFixed(1)}*(z-${NEAR})/(z*${(FAR - NEAR).toFixed(3)}); }
vec3 srgb(vec3 c){ return mix(c*12.92,1.055*pow(max(c,1e-5),vec3(1./2.4))-.055,step(.0031308,c)); }
vec3 flat_(vec3 c){ return mix(c/12.92,pow((c+.055)/1.055,vec3(2.4)),step(.04045,c)); }
void main(){
  vec3 toCam=normalize(cameraPosition-vAt), n=normalize(cross(dFdx(vW),dFdy(vW))); if(dot(n,toCam)<0.) n=-n;
  // what no picture shows is plain purple
  vec4 sum=vec4(vec3(.20,.05,.36)*(.7+.3*n.y),1.)*1e-4; vec3 own=vec3(.12,.0,.16)*1e-4;
  for(int i=0;i<${N};i++){ vec3 p=(uInto[i]*vec4(vW,1.)).xyz; float z=-p.z; vec2 q=(p.xy/z-uEdge[i].xy)/uEdge[i].zw, m=min(q,1.-q); if(z<.1||min(m.x,m.y)<=0.) continue;
    vec3 d=normalize(uFrom[i]-vW), o=d-toCam; float c=dot(n,d); if(c<.02) continue; float near=1./(1e-5+.5*dot(o,o)), slope=min(sqrt(max(1.-c*c,0.))/c,20.);
    vec2 s=uCell[i].xy+q*uCell[i].zw; float w=near*near*smoothstep(.02,.2,c)*max(texture(uSeen,vec3(s,stored(z-.0016-z*uGrain[i]*1.6*slope))),1e-6);
    sum+=vec4(texture2D(uLit,s).rgb,1.)*w; own+=texture2D(uOwn,s).rgb*w; }
  vec3 c=flat_(sum.rgb/sum.a), g=flat_(own/sum.a); float light=getShadowMask();
  // his hands keep the room's light off it, but not its own
  c=max(c-g*.85,0.)*mix(vec3(.30,.27,.36),vec3(1.),light)*(uShow>0.?lamplight(vAt,n)+uKeys*.35:vec3(1.))+g*(.85*mix(.72,1.,light)+uGlow)+vP*(g*1.6+vec3(.16,.012,.22)*(.35+.65*n.y));
  if(uShow>0.) c=gentle(air(c,vAt,grainOf(gl_FragCoord.xy)));
  gl_FragColor=vec4(srgb(min(c,1.))+(fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453)-.5)/255.,1.); }`;

export async function loadSynth(R, tick = () => {}) {
  const draco = new DRACOLoader().setDecoderPath(import.meta.env.BASE_URL + 'room3d/draco/'), pic = async n => { const t = await new THREE.TextureLoader().loadAsync(DIR + n); t.anisotropy = R.capabilities.getMaxAnisotropy(); t.minFilter = THREE.LinearMipmapLinearFilter; return t; };
  const [file, lit, own, ground] = await Promise.all([new GLTFLoader().setDRACOLoader(draco).loadAsync(DIR + 'shape.glb'), pic('lit.webp'), pic('glow.webp'), pic('desk.webp')]); draco.dispose(); tick();
  let shape; file.scene.traverse(o => { if (o.isMesh) shape = o.geometry; }); shape.computeVertexNormals();
  // what each picture could see: the same shape, measured from where it was taken
  const depth = new THREE.DepthTexture(SW, SH, THREE.UnsignedIntType); depth.compareFunction = THREE.LessEqualCompare; depth.minFilter = depth.magFilter = THREE.LinearFilter; const seen = new THREE.WebGLRenderTarget(SW, SH, { depthTexture: depth });
  const stage = new THREE.Scene(), solid = new THREE.Mesh(shape, new THREE.MeshBasicMaterial({ side: THREE.DoubleSide, colorWrite: false })), cam = new THREE.PerspectiveCamera(), into = [], was = [R.shadowMap.autoUpdate, R.autoClear]; solid.frustumCulled = false; stage.add(solid); cam.matrixAutoUpdate = false; R.shadowMap.autoUpdate = R.autoClear = false; R.setRenderTarget(seen); R.clear();
  for (const v of views) {
    const from = new THREE.Vector3(...v.position); cam.matrix.lookAt(from, new THREE.Vector3(...v.target), new THREE.Vector3(0, 1, 0)).setPosition(from); cam.matrixWorldNeedsUpdate = true; cam.updateMatrixWorld(true); into.push(cam.matrixWorldInverse.clone());
    cam.projectionMatrix.makePerspective(v.l * NEAR, v.r * NEAR, v.t * NEAR, v.b * NEAR, NEAR, FAR); cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert(); seen.viewport.set(...v.cell); R.setRenderTarget(seen); R.render(stage, cam); }
  R.setRenderTarget(null); [R.shadowMap.autoUpdate, R.autoClear] = was;
  const press = new Float32Array(21), u = { ...THREE.UniformsUtils.clone(THREE.UniformsLib.lights), uLit: { value: lit }, uOwn: { value: own }, uSeen: { value: depth }, uInto: { value: into }, uPress: { value: press }, uGlow: { value: 0 }, ...lamps, uFrom: { value: views.map(v => new THREE.Vector3(...v.position)) }, uGrain: { value: views.map(v => (v.r - v.l) / v.cell[2]) },
    uEdge: { value: views.map(v => new THREE.Vector4(v.l, v.b, v.r - v.l, v.t - v.b)) }, uCell: { value: views.map(({ cell: c }) => new THREE.Vector4(c[0] / SW, c[1] / SH, c[2] / SW, c[3] / SH)) } };
  const group = new THREE.Group(), body = new THREE.Mesh(shape, new THREE.ShaderMaterial({ uniforms: u, vertexShader: vert, fragmentShader: frag, lights: true, side: THREE.DoubleSide, toneMapped: false })); group.name = 'synth'; group.position.y = TABLE; body.receiveShadow = true; body.frustumCulled = false; group.add(body);
  // its shadow on the desk, with a breath of purple, measured in Blender: the desk's picture is multiplied by this
  const under = new THREE.Mesh(new THREE.PlaneGeometry(...desk.size), new THREE.MeshBasicMaterial({ map: ground, transparent: true, depthWrite: false, toneMapped: false, blending: THREE.CustomBlending, blendSrc: THREE.DstColorFactor, blendDst: THREE.ZeroFactor, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 })); under.rotation.x = -Math.PI / 2; under.position.set(desk.center[0], .7722, desk.center[1]); under.renderOrder = -1; group.add(under);
  let glow = 0;
  // m: the music, as in main.js. touch: how far each key and pad should be down, 0 to 1
  return { group, update(m, dt, touch) {
    for (let i = 1; i < 21; i++) { const to = touch ? touch[i] : 0; press[i] += (to - press[i]) * Math.min(1, dt * (to > press[i] ? 45 : 20)); }
    const to = m.on * (.12 + .75 * m.level); glow += (to - glow) * Math.min(1, dt * (to > glow ? 14 : 5)); u.uGlow.value = glow; } };
}
