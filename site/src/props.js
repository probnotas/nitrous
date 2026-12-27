// The things the crew work with: a record, a crate of records, a clipboard and a pen. Where they are from moment to moment comes with the movement (moves.js).
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

const std = (color, roughness, o = {}) => new THREE.MeshStandardMaterial({ color, roughness, transparent: true, ...o });
// painted panels that have been on the road: grime along the edges, scratches, a few chips
function scuffs() {
  const c = Object.assign(document.createElement('canvas'), { width: 512, height: 512 }), x = c.getContext('2d'); let k = 7; const r = () => (k = k * 16807 % 2147483647) / 2147483647; x.fillStyle = '#fbfbfa'; x.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 90; i++) { const a = r() * 512, b = r() * 512, w = 20 + r() * 110, g = x.createRadialGradient(a, b, 0, a, b, w); g.addColorStop(0, `rgba(120,116,108,${.015 + r() * .035})`); g.addColorStop(1, 'rgba(120,116,108,0)'); x.fillStyle = g; x.fillRect(0, 0, 512, 512); }
  for (const [a, b, w, h] of [[0, 0, 512, 34], [0, 478, 512, 34], [0, 0, 34, 512], [478, 0, 34, 512]]) { const t = w > h, g = t ? x.createLinearGradient(0, b ? 512 : 0, 0, b ? 478 : 34) : x.createLinearGradient(a ? 512 : 0, 0, a ? 478 : 34, 0); g.addColorStop(0, 'rgba(90,86,80,.34)'); g.addColorStop(.35, 'rgba(100,96,90,.12)'); g.addColorStop(1, 'rgba(100,96,90,0)'); x.fillStyle = g; x.fillRect(a, b, w, h); }
  x.lineCap = 'round'; for (let i = 0; i < 70; i++) { const a = r() * 512, b = r() * 512, l = 8 + r() * r() * 150, d = (r() - .5) * .9 + (r() < .3 ? 1.57 : 0); x.strokeStyle = r() < .6 ? `rgba(110,106,100,${.10 + r() * .22})` : `rgba(255,255,255,.8)`; x.lineWidth = .5 + r() * 1.3; x.beginPath(); x.moveTo(a, b); x.quadraticCurveTo(a + Math.cos(d) * l * .5 + r() * 6, b + Math.sin(d) * l * .5, a + Math.cos(d) * l, b + Math.sin(d) * l); x.stroke(); }
  for (let i = 0; i < 46; i++) { const e = Math.floor(r() * 4), q = r() * 512, d = r() * r() * 26; x.fillStyle = `rgba(${95 + r() * 40},${90 + r() * 36},${82 + r() * 34},${.25 + r() * .4})`; x.beginPath(); x.ellipse(e < 2 ? q : e === 2 ? d : 512 - d, e < 2 ? (e ? 512 - d : d) : q, 1 + r() * 4, 1 + r() * 2.4, r() * 3, 0, 7); x.fill(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
// black vinyl. Its grooves run in circles, so a lamp shows up as two bright wedges that swing round as somebody tilts the record. tangent: which way the groove runs, and in w how far out it is
function vinyl() {
  const m = new THREE.MeshBasicMaterial({ transparent: true, toneMapped: false });
  m.onBeforeCompile = s => {
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 tangent; varying vec4 vGroove; varying vec3 vAt,vUp;').replace('#include <project_vertex>', '#include <project_vertex>\nvAt=(modelMatrix*vec4(transformed,1.)).xyz; vGroove=vec4((modelMatrix*vec4(tangent.xyz,0.)).xyz,tangent.w); vUp=(modelMatrix*vec4(normal,0.)).xyz;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
varying vec4 vGroove; varying vec3 vAt,vUp;
float sheen(vec3 L, float sharp, vec3 T, vec3 N, vec3 E){ float t=dot(T,normalize(L+E)); return pow(max(1.-t*t,0.),sharp)*smoothstep(0.,.35,dot(N,L)); }`).replace('#include <alphatest_fragment>', `#include <alphatest_fragment>
      vec3 E=normalize(cameraPosition-vAt), N=normalize(vUp), T=normalize(vGroove.xyz); if(dot(N,E)<0.) N=-N; float r=vGroove.w, gap=smoothstep(.0705,.0690,r); for(int k=0;k<5;k++) gap=max(gap,smoothstep(.0014,.0002,abs(r-(.0845+.0168*float(k)+.002*sin(float(k)*2.3)))));
      float shine=.26*sheen(vec3(.0995,.9701,.2214),70.,T,N,E)+.09*sheen(vec3(-.7493,.4683,.4683),40.,T,N,E); diffuseColor.rgb=vec3(.98,.99,1.02)*(.021+.12*pow(1.-max(dot(N,E),0.),3.)+shine*(1.-.6*gap)*(.92+.08*sin(r*420.+3.*sin(r*133.))));`); };
  return m;
}
const M = {}, mats = () => M.white || Object.assign(M, { white: std('#e6e8ea', .5, { emissive: '#e6e8ea', emissiveIntensity: .16 }), metal: std('#c9cdd0', .38, { metalness: .35, emissive: '#c9cdd0', emissiveIntensity: .08 }), black: std('#141518', .38), vinyl: vinyl(), paper: std('#f4f4f1', .85, { emissive: '#f4f4f1', emissiveIntensity: .15 }), wood: std('#8d7660', .7), label: std('#e6dcc4', .7, { emissive: '#e6dcc4', emissiveIntensity: .10 }), panel: std('#d9dcde', .55, { map: scuffs(), emissive: '#d9dcde', emissiveIntensity: .06 }) });
const put = (g, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0, uv = false) => { g = g.index ? g.toNonIndexed() : g; if (!uv) g.deleteAttribute('uv'); return g.applyMatrix4(new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(rx, ry, rz)).setPosition(x, y, z)); };
const thing = parts => { mats(); const g = new THREE.Group(); for (const [m, ...gs] of parts) { const o = new THREE.Mesh(mergeGeometries(gs), M[m]); o.castShadow = true; o.receiveShadow = true; o.renderOrder = 6; g.add(o); } return g; };
const box = (w, h, d, r = .004) => new RoundedBoxGeometry(w, h, d, 2, r), rod = (r, l, n = 14) => new THREE.CylinderGeometry(r, r, l, n);

const R = .1725, grooved = g => { const a = g.attributes.position, t = new Float32Array(a.count * 4); for (let i = 0; i < a.count; i++) { const x = a.getX(i), z = a.getZ(i), d = Math.hypot(x, z) || 1; t.set([-z / d, 0, x / d, d], i * 4); } return g.setAttribute('tangent', new THREE.BufferAttribute(t, 4)); };
const disc = (y = 0) => grooved(new THREE.LatheGeometry([[.0036, .0012], [.058, .0012], [.0595, .0008], [.069, .0010], [R - .0045, .0010], [R, .0002], [R - .0045, -.0010], [.058, -.0012], [.0036, -.0012]].map(p => new THREE.Vector2(p[0], p[1] + y)), 64)), label = () => new THREE.CylinderGeometry(.058, .058, .0032, 40);
const MAKE = {
  record() { return thing([['vinyl', put(disc())], ['label', put(label())]]); },
  // white panels with metal edges and grips in its sides, half full of records that stand upright. Two more fit in front (people/build/motion/jobs.py puts them there)
  crate() {
    const w = .38, h = .27, d = .39, t = .012, s = .008, e = [], recs = [], tags = []; for (const x of [-1, 1]) for (const z of [-1, 1]) e.push(put(box(s * 2, h, s * 2, .003), x * (w / 2 - s * .8), 0, z * (d / 2 - s * .8))); for (const y of [-1, 1]) { for (const z of [-1, 1]) e.push(put(box(w, s * 1.8, s * 1.8, .003), 0, y * (h / 2 - s * .8), z * (d / 2 - s * .8))); for (const x of [-1, 1]) e.push(put(box(s * 1.8, s * 1.8, d, .003), x * (w / 2 - s * .8), y * (h / 2 - s * .8), 0)); }
    for (let i = 0; i < 11; i++) { const z = (i < 3 ? -.150 : -.045) + i * .0155 - (i < 3 ? 0 : .0465), r = -Math.PI / 2 + .05 * Math.sin(i * 2.3), y = .050 + .003 * Math.sin(i * 5.1); recs.push(put(disc(), .003 * Math.sin(i * 3.7), y, z, r)); tags.push(put(label(), .003 * Math.sin(i * 3.7), y, z, r)); }
    return thing([['panel', ...[-1, 1].map(x => put(box(t, h - .012, d - .012), x * (w / 2 - t * .6), 0, 0, 0, 0, 0, true)), ...[-1, 1].map(z => put(box(w - .012, h - .012, t), 0, 0, z * (d / 2 - t * .6), 0, 0, 0, true)), put(box(w - .012, t, d - .012), 0, -h / 2 + t, 0, 0, 0, 0, true)], ['metal', ...e], ['vinyl', ...recs], ['black', ...[-1, 1].map(x => put(box(.004, .034, .115, .002), x * (w / 2 - .0005), -.032, .012))], ['label', ...tags]]); },
  board() { return thing([['wood', put(box(.225, .315, .004, .0015))], ['paper', put(box(.208, .285, .0016, .0005), 0, -.008, .0028)], ['metal', put(box(.10, .024, .010, .003), 0, .143, .006)], ['black', ...[0, 1, 2, 3, 4, 5].map(i => put(new THREE.BoxGeometry(.15 - (i % 3) * .03, .003, .0004), -.012 + (i % 3) * -.015, .08 - i * .032, .0038))]]); },
  pen() { return thing([['black', put(rod(.0042, .13, 10), 0, .055, 0)]]); }
};
const store = {}; let shelf;
export const shelve = g => { shelf = g; };
// things are made the first time somebody needs one, then used again
export function lend(kind) { const s = store[kind] ||= [], o = s.pop() || MAKE[kind](); if (!o.parent) shelf.add(o); o.visible = true; o.userData.kind = kind; return o; }
// they dissolve together with the people who carry them
export function giveBack(o) { o.visible = false; store[o.userData.kind].push(o); }
export const everyThing = () => Object.keys(MAKE);
