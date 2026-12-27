// his arms at the table. A plain skeleton with his measurements stands in for him
import test from 'node:test';
import assert from 'node:assert/strict';
import * as THREE from 'three';
import { Arm } from '../src/arm.js';
const V = (...a) => new THREE.Vector3(...a), Q = () => new THREE.Quaternion(), deg = 180 / Math.PI;
function man() {
  const rest = {}, b = { spine3: 'spine3' }, now = {}, put = (n, x, y, z) => { rest[n] = { p: V(x, y, z), w: Q(), wi: Q() }; b[n] = n; now[n] = Q(); };
  put('spine3', 0, 1.25, -.5); for (const [s, k] of [['L', 1], ['R', -1]]) { put('arm' + s, .16 * k, 1.41, -.48); put('fore' + s, (.16 + .195) * k, 1.41 - .195, -.48); put('hand' + s, (.16 + .395) * k, 1.41 - .395, -.47); put('index1' + s, (.16 + .46) * k, 1.41 - .46, -.44); put('middle1' + s, (.16 + .462) * k, 1.41 - .462, -.46); put('pinky1' + s, (.16 + .455) * k, 1.41 - .455, -.50); put('clav' + s, .03 * k, 1.42, -.49); b['clav' + s] = { updateMatrixWorld() {} }; }
  const len = Object.fromEntries(['L', 'R'].map(s => ['arm' + s, [rest['arm' + s].p.distanceTo(rest['fore' + s].p), rest['fore' + s].p.distanceTo(rest['hand' + s].p)]]));
  return { rest, b, len, size: 1, now, at: n => rest[n].p.clone(), worldQ: n => now[n].clone(), lean() {}, setWorld(n, q) { now[n].copy(q); },
    // where elbow and wrist really end up
    ends(s) { const S = rest['arm' + s].p, E = rest['fore' + s].p.clone().sub(S).applyQuaternion(now['arm' + s]).add(S); return { S, E, W: rest['hand' + s].p.clone().sub(rest['fore' + s].p).applyQuaternion(now['fore' + s]).add(E) }; } }; }
// a hand lying on the table, palm down, its fingers pointing the way the forearm would like to come from
const flat = (arm, k, yaw) => { const long = V(k * Math.sin(yaw), -.12, Math.cos(yaw)).normalize(), back = V(0, 1, 0).addScaledVector(long, -long.y).normalize(), side = back.clone().cross(long).multiplyScalar(k), m = (l, s, n) => new THREE.Matrix4().makeBasis(l, s, n); return Q().setFromRotationMatrix(m(long, side, long.clone().cross(side)).multiply(m(arm.long, arm.side, arm.long.clone().cross(arm.side)).transpose())); };
const spots = []; for (let x = -.10; x <= .26; x += .06) for (let z = -.26; z <= -.07; z += .06) spots.push([x, z]);

test('the wrist is where it should be, for both arms and all over the table', () => { for (const [s, k] of [['L', 1], ['R', -1]]) { const p = man(), a = new Arm(p, s); for (const [x, z] of spots) { const at = V(.16 * k + x * k * .6, 1.08, z); a.reach(at, flat(a, k, -.2)); assert.ok(p.ends(s).W.distanceTo(at) < .002, `${s} ${x.toFixed(2)} ${z.toFixed(2)}: ${(p.ends(s).W.distanceTo(at) * 1000).toFixed(1)} mm off`); } } });
test('elbows hang low and close: no wings, and no forearm carried out to the side like a tray', () => { for (const [s, k] of [['L', 1], ['R', -1]]) { const p = man(), a = new Arm(p, s); for (const [x, z] of spots) { a.reach(V(.16 * k + x * k * .6, 1.08, z), flat(a, k, -.2)); const { S, E, W } = p.ends(s), out = Math.atan2((E.x - S.x) * k, S.y - E.y) * deg, tray = Math.atan2((W.x - E.x) * k, W.z - E.z) * deg; assert.ok(E.y < S.y - .1, `${s}: elbow as high as the shoulder`); assert.ok(out < 42, `${s} ${x.toFixed(2)} ${z.toFixed(2)}: upper arm ${out.toFixed(0)} degrees out`); assert.ok(tray < 30, `${s} ${x.toFixed(2)} ${z.toFixed(2)}: forearm ${tray.toFixed(0)} degrees outwards`); } } });
test('left and right are mirror images', () => { const p = man(), l = new Arm(p, 'L'), r = new Arm(p, 'R'); for (const [x, z] of spots) { l.reach(V(.16 + x * .6, 1.08, z), flat(l, 1, -.2)); r.reach(V(-.16 - x * .6, 1.08, z), flat(r, -1, -.2)); assert.ok(Math.abs(l.a - r.a) < .02, `${l.a.toFixed(3)} and ${r.a.toFixed(3)}`); } });
test('a hand that glides over the table never makes the elbow jump', () => { const p = man(), a = new Arm(p, 'L'); let was = null; for (let i = 0; i <= 240; i++) { const u = i / 240, at = V(.02 + .34 * u, 1.08 + .05 * Math.sin(Math.PI * u), -.16 + .1 * Math.sin(u * 5)); a.reach(at, flat(a, 1, -.3 + .5 * u), i ? 1 / 60 : undefined); const { E } = p.ends('L'); if (was) assert.ok(E.distanceTo(was) < .012, `${(E.distanceTo(was) * 1000).toFixed(0)} mm in one picture at ${u.toFixed(2)}`); was = E; } });
