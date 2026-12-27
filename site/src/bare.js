// Hands: a shape of their own with four fingers and a thumb that all move. His are bare, with real skin on them (nails, knuckles, folds, veins; made in people/hand/). The crew's are the same in thin white gloves.
// Everything else on a person is a picture with the light already in it. A hand turns every which way, so here the light is worked out as he moves: from the light each hand gets from every side, out in the room and at the synth.
import * as THREE from 'three';
import { LIGHT, LAMPS, lamps } from './light.js';
import { share } from './body.js';
import { SEEN } from './cloth.js';
import light from './hand-light.json';
const M4 = () => new THREE.Matrix4(), FLIP = M4().makeScale(-1, 1, 1);

// four triangles for every one, laid on the curve that the directions at their corners ask for: so a knuckle is round from close by, and the file stays small
function finer({ x, f, uv, bone, weight, corner }) {
  const n = x.length / 3, X = [...x], F = [...f], U = [...uv], B = [...bone], W = [...weight], out = [], at = new Map(), dot = (a, i, b, j) => a[i] * b[j] + a[i + 1] * b[j + 1] + a[i + 2] * b[j + 2];
  const mid = (a, b) => {
    const key = a < b ? a * 65536 + b : b * 65536 + a; let m = at.get(key); if (m !== undefined) return m; at.set(key, m = n + at.size); const i = a * 3, j = b * 3, d = [0, 1, 2].map(k => x[j + k] - x[i + k]), s = [0, 1, 2].map(k => f[i + k] + f[j + k]), da = dot(d, 0, f, i), db = -dot(d, 0, f, j), v = 2 * dot(d, 0, s, 0) / (dot(d, 0, d, 0) || 1), h = s.map((q, k) => q - v * d[k]), hl = Math.hypot(...h) || 1, o = [0, 1, 2].map(k => s[k] / 4 + h[k] / hl / 2), ol = Math.hypot(...o) || 1;
    for (let k = 0; k < 3; k++) { X.push((x[i + k] + x[j + k]) / 2 - (da * f[i + k] + db * f[j + k]) / 8); F.push(o[k] / ol); } U.push((uv[a * 2] + uv[b * 2]) / 2, (uv[a * 2 + 1] + uv[b * 2 + 1]) / 2);
    const w = new Map(); for (const p of [a, b]) for (let c = 0; c < 4; c++) { const q = bone[p * 4 + c]; w.set(q, (w.get(q) || 0) + weight[p * 4 + c]); } const best = [...w].sort((p, q) => q[1] - p[1]).slice(0, 4), all = best.reduce((p, q) => p + q[1], 0); const w4 = [0, 1, 2, 3].map(c => Math.round((best[c]?.[1] ?? 0) / all * 255)); w4[0] = 255 - w4[1] - w4[2] - w4[3]; for (let c = 0; c < 4; c++) { B.push(best[c]?.[0] ?? 0); W.push(w4[c]); } return m; };   // the shares have to add up to exactly one, or the spot is pulled out of place
  for (let i = 0; i < corner.length; i += 3) { const [a, b, c] = [corner[i], corner[i + 1], corner[i + 2]], p = mid(a, b), q = mid(b, c), r = mid(c, a); out.push(a, p, r, p, b, q, r, q, c, p, q, r); }
  return { x: new Float32Array(X), f: new Float32Array(F), uv: new Uint16Array(U), bone: new Uint8Array(B), weight: new Uint8Array(W), corner: new Uint16Array(out) }; }

export async function loadHands(dir, R) {
  const L = new THREE.TextureLoader(), picture = f => fetch(dir + f).then(r => r.blob()).then(b => createImageBitmap(b, { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }));
  const [raw, skin, four] = await Promise.all([fetch(dir + 'hand.bin').then(r => r.arrayBuffer()), L.loadAsync(dir + 'hand-skin.webp'), picture('hand-relief.webp')]);
  const long = new Uint32Array(raw, 0, 1)[0], head = JSON.parse(new TextDecoder().decode(new Uint8Array(raw, 4, long))), part = (k, T) => new T(raw, 4 + long + head.parts[k][0], head.parts[k][1]);
  const at = part('at', Uint16Array), uv = part('uv', Uint16Array), face = part('face', Int16Array), bone = part('bone', Uint8Array), weight = part('weight', Uint8Array), corner = part('corner', Uint16Array), plain = { x: Float32Array.from(at, (v, i) => head.lo[i % 3] + v / 65535 * (head.hi[i % 3] - head.lo[i % 3])), f: Float32Array.from(face, v => v / 32767), uv, bone, weight, corner };
  const pair = one => ['L', 'R'].map((s, right) => {
    const g = new THREE.BufferGeometry(), [x, f] = [one.x, one.f].map(a => right ? a.map((v, i) => i % 3 ? v : -v) : a), { uv, bone, weight } = one, c = one.corner.slice(); if (right) for (let i = 0; i < c.length; i += 3) [c[i + 1], c[i + 2]] = [c[i + 2], c[i + 1]];
    g.setAttribute('position', new THREE.BufferAttribute(x, 3)); g.setAttribute('normal', new THREE.BufferAttribute(f, 3)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2, true)); g.setAttribute('skinIndex', new THREE.BufferAttribute(bone, 4)); g.setAttribute('skinWeight', new THREE.BufferAttribute(weight, 4, true)); g.setIndex(new THREE.BufferAttribute(c, 1));
    return { g, rest: head.bones.map(b => { const m = M4().fromArray(b.flat()).transpose(); return right ? FLIP.clone().multiply(m).multiply(FLIP) : m; }) }; });
  // the four grey pictures become the four channels of one: which way the relief leans, sideways and up, how deep a spot lies, how much it shines
  const w = four.width / 2, h = four.height / 2, c = new OffscreenCanvas(four.width, four.height).getContext('2d', { willReadFrequently: true }); c.drawImage(four, 0, 0); const px = c.getImageData(0, 0, four.width, four.height).data, out = new Uint8Array(w * h * 4);
  for (let y = 0; y < h; y++) for (let i = 0; i < w; i++) { const o = ((h - 1 - y) * w + i) * 4, a = (y * w * 2 + i) * 4, b = a + w * 4, d = ((y + h) * w * 2 + i) * 4; out[o] = px[a]; out[o + 1] = px[b]; out[o + 2] = px[d]; out[o + 3] = px[d + w * 4]; }
  const relief = new THREE.DataTexture(out, w, h, THREE.RGBAFormat); relief.needsUpdate = true; skin.colorSpace = THREE.SRGBColorSpace;
  for (const t of [skin, relief]) { t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.anisotropy = R.capabilities.getMaxAnisotropy(); }
  return { bare: pair(finer(plain)), gloved: pair(plain), names: head.names, skin, relief };
}

// u: how he fades and where he is, shared with the rest of him (body.js)
function flesh(kit, s, u, glove) {
  const own = { uRelief: { value: kit.relief }, uRoom: { value: light[s + ' full'].map(c => new THREE.Vector3(...c)) }, uSynth: { value: light[s + ' desk'].map(c => new THREE.Vector3(...c)) } };
  const m = new THREE.MeshBasicMaterial({ map: kit.skin, toneMapped: false, transparent: true, forceSinglePass: true }); m.customProgramCacheKey = () => glove ? 'glove' : 'flesh'; if (glove) { m.defines = { GLOVE: 1 }; m.color.set(glove); }
  m.onBeforeCompile = p => {
    Object.assign(p.uniforms, u, lamps, own);
    p.vertexShader = p.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vAt, vFace;').replace('#include <project_vertex>', '#include <project_vertex>\nvAt=(modelMatrix*vec4(transformed,1.)).xyz; vFace=mat3(modelMatrix)*objectNormal;');
    p.fragmentShader = p.fragmentShader.replace('#include <common>', `#include <common>
      uniform float uFade,uInto,uKeep,uDesk; uniform vec2 uTurn; uniform sampler2D uRelief; uniform vec3 uRoom[9], uSynth[9]; varying vec3 vAt, vFace;
      ${LIGHT} ${LAMPS} ${SEEN}
      vec3 around(vec3 n){ n=vec3(n.x*uTurn.x-n.z*uTurn.y,n.y,n.x*uTurn.y+n.z*uTurn.x); vec3 a[9]; for(int i=0;i<9;i++) a[i]=mix(uRoom[i],uSynth[i],uDesk);
        vec3 l=a[0]+a[1]*n.x+a[2]*n.y+a[3]*n.z+a[4]*(n.x*n.y)+a[5]*(n.y*n.z)+a[6]*(n.x*n.z)+a[7]*(n.x*n.x-n.y*n.y)+a[8]*(3.*n.y*n.y-1.); float g=max(dot(l,vec3(.3333)),.34); return max(vec3(g)+(l-g)*.35,.2); }
      // the lamps in the ceiling, as they are mirrored in something as smooth as soft says
      vec3 ceiling(vec3 p, vec3 r, float soft){ if(r.y<=.03) return vec3(0.); float t=(4.1-p.y)/r.y; vec2 q=p.xz+r.xz*t; float s=soft*min(t,9.); vec3 a=smoothstep(vec3(s),vec3(-s),abs(q.x-LX)-LW), sum=vec3(0.); for(int i=0;i<4;i++) sum+=uLamp[i]*(a*smoothstep(s,-s,abs(q.y-LZ[i])-LD[i])); return sum*smoothstep(.03,.35,r.y); }`)
      .replace('#include <map_fragment>', '').replace('#include <alphatest_fragment>', `#include <alphatest_fragment>
      float grain=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))); if(grain>=uKeep) discard;
      if(uInto>0.&&smoothstep(mix(.09,.12,uInto),mix(.22,.14,uInto),distance(cameraPosition,vAt))<=grain) discard;
      vec3 n=normalize(vFace), see=normalize(cameraPosition-vAt); vec4 rel=texture2D(uRelief,vMapUv); vec3 skin=texture2D(map,vMapUv).rgb;
      // the relief leans in the picture's own two directions; here they are found again on the hand as it is now
      vec3 p1=dFdx(vAt), p2=dFdy(vAt); vec2 u1=dFdx(vMapUv), u2=dFdy(vMapUv); float det=sign(u1.x*u2.y-u2.x*u1.y); vec3 T=(p1*u2.y-p2*u1.y)*det, B=(p2*u1.x-p1*u2.x)*det; T=normalize(T-n*dot(n,T)); B=normalize(B-n*dot(n,B));
      vec2 e=rel.xy*2.-1.; e*=abs(e)*2.;
      #ifdef GLOVE
      // thin white cloth: what is under it shows through softly, and it takes the colour of the light as it is
      vec3 b=normalize(n-(T*e.x+B*e.y)*.28); float deep=mix(1.,rel.z*1.1,.5); vec3 lit=vec3(dot(around(b),vec3(.3333)))*deep, c=diffuse*.43*lit;
      if(uUnder.x>0.) c=diffuse*.82*underlight(vAt,b)*deep*(1.+.16*pow(1.-clamp(dot(b,see),0.,1.),3.));   // under the city: cloth.js
      diffuseColor.rgb=uUnder.x>0.?gentle(c):uShow>0.?gentle(air(c*allLight(vAt,b),vAt,grain)):gentle(c); diffuseColor.a*=uFade;
      #else
      vec3 b=normalize(n-T*e.x-B*e.y); float deep=rel.z*1.1, shine=rel.w, nail=smoothstep(.6,.8,shine);
      // light goes into skin and comes out again a little further on, red the furthest: so the relief shows least in red
      vec3 lit=mix(around(b),around(n),vec3(.55,.28,.18)*(1.-nail)); lit*=mix(vec3(deep),vec3(1.),vec3(.16,.04,0.)*(1.-nail));
      vec3 c=skin*lit, r=reflect(-see,b); float open=clamp(dot(b,see),0.,1.), edge=pow(1.-open,5.)*mix(.30,.75,nail), f=.030+.012*nail+edge; vec3 sh=(around(r)*(.55+.45*nail)*deep)*f*mix(.55,1.,nail); vec3 lamp=ceiling(vAt,r,mix(.42,.13,nail))*f*deep*mix(1.9*shine*2.,4.2,nail);
      if(uUnder.x>0.){ lit=mix(underlight(vAt,b),underlight(vAt,n),vec3(.55,.28,.18)*(1.-nail))*mix(vec3(deep),vec3(1.),vec3(.16,.04,0.)*(1.-nail)); c=skin*lit+seen(vAt,r,mix(.34,.13,nail))*(.034+.012*nail+.55*pow(1.-open,5.))*deep; }
      diffuseColor.rgb=uUnder.x>0.?gentle(c):uShow>0.?gentle(air((c+sh)*allLight(vAt,b)+lamp*.8,vAt,grain)):gentle(c+sh+lamp); diffuseColor.a*=uFade;
      #endif`); };
  return m;
}

// takes the hands a body came with off it: every piece of it that hangs on the wrist and the fingers
export function handless(o) {
  const g = o.geometry, P = g.attributes.position, c = g.index.array, at = new Map(), up = new Int32Array(P.count), root = i => { while (up[i] !== i) i = up[i] = up[up[i]]; return i; }, w = share(o, /^(hand|thumb|index|middle|ring|pinky)/), sum = new Map();
  for (let i = 0; i < P.count; i++) { const s = [P.getX(i), P.getY(i), P.getZ(i)].map(v => Math.round(v * 4096)).join(); if (!at.has(s)) at.set(s, i); up[i] = at.get(s); }
  for (let i = 0; i < c.length; i += 3) { up[root(c[i + 1])] = root(c[i]); up[root(c[i + 2])] = root(c[i]); }
  for (let i = 0; i < P.count; i++) { const r = root(i), a = sum.get(r) || [0, 0]; a[0] += w[i]; a[1]++; sum.set(r, a); }
  g.setIndex([...c].filter((v, i) => { const [a, n] = sum.get(root(c[i - i % 3])); return a < n * .5; })); }

// gives somebody these hands. Their bones hang from the wrists the body already has. glove: the colour of the gloves, if they wear any
export function wear(p, kit, u, glove) {
  u.uTurn ??= { value: new THREE.Vector2(1, 0) }; u.uDesk ??= { value: 0 }; p.bare = {};
  ['L', 'R'].forEach((s, i) => {
    const { g, rest } = kit[glove ? 'gloved' : 'bare'][i], at = Object.fromEntries(kit.names.map((n, j) => [n, rest[j]])), bones = kit.names.map(n => {
      if (n === 'fore' || n === 'hand') return p.b[n + s]; const b = new THREE.Bone(), k = +n.at(-1); b.name = n + s; (k > 1 ? p.b[n.slice(0, -1) + (k - 1) + s] : p.b['hand' + s]).add(b);
      (k > 1 ? at[n.slice(0, -1) + (k - 1)].clone().invert().multiply(at[n]) : at[n]).decompose(b.position, b.quaternion, b.scale); return p.b[n + s] = b; });
    const o = p.bare[s] = new THREE.SkinnedMesh(g, flesh(kit, s, u, glove)); o.bind(new THREE.Skeleton(bones, rest.map(m => m.clone().invert())), M4()); o.name = 'hand' + s; o.frustumCulled = false; o.castShadow = true; o.renderOrder = 6; o.layers.enable(1); p.group.add(o); });
}
