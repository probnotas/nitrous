// Shared helpers: read the posed image + depth and turn pixels into world points.
import { readFile } from 'node:fs/promises';
import * as THREE from 'three';
import { EXRLoader } from 'three/examples/jsm/loaders/EXRLoader.js';

export async function readDepth(file) {
  const b = await readFile(file);
  const e = new EXRLoader().setDataType(THREE.FloatType).parse(b.buffer.slice(b.byteOffset, b.byteOffset + b.length));
  const ch = e.data.length / (e.width * e.height);
  // EXRLoader hands rows back bottom-up; flip so row 0 is the top of the image
  return { w: e.width, h: e.height, at: (x, y) => e.data[((e.height - 1 - y) * e.width + x) * ch] };
}
export const quat = c => new THREE.Quaternion(...c.extrinsics.quaternion);
export function toWorld(cam, x, y, d) {
  const i = cam.intrinsics;
  return new THREE.Vector3((x + .5 - i.cx) / i.fx * d, -(y + .5 - i.cy) / i.fy * d, -d).applyQuaternion(quat(cam)).add(new THREE.Vector3(...cam.extrinsics.position));
}
