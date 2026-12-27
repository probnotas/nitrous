// Dust in the air between the camera and what it looks at: scattered all through the place, and it stays where it is while the camera moves through it. Every speck is much too close to be sharp, so what you see is a faint round spot, the wider the closer it is.
// It is drawn onto the finished film picture (intro.js), because it is lighter than anything the lens could still blur.
import * as THREE from 'three';
const BOX = [2.4, 1.7, 3.0];
export class Dust {
  constructor(n = 170) {
    const g = new THREE.BufferGeometry(), a = new Float32Array(n * 4); for (let i = 0; i < a.length; i++) a[i] = Math.random(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3)); g.setAttribute('seed', new THREE.BufferAttribute(a, 4));
    this.u = { uEye: { value: new THREE.Vector3() }, uTime: { value: 0 }, uFocus: { value: 3 }, uOpen: { value: 1 }, uMost: { value: .015 }, uTall: { value: 1080 }, uLight: { value: 0 } };
    const m = new THREE.ShaderMaterial({ uniforms: this.u, transparent: true, depthTest: false, depthWrite: false, toneMapped: false, blending: THREE.AdditiveBlending, vertexShader: `attribute vec4 seed; uniform vec3 uEye; uniform float uTime,uFocus,uOpen,uMost,uTall,uLight; varying float vBright, vSoft;
      void main(){ const vec3 B=vec3(${BOX.map(x => x.toFixed(1))}); float s=seed.w*6.283; vec3 q=seed.xyz*B+vec3(sin(uTime*.23+s)*.10+uTime*.021,sin(uTime*.31+s*3.)*.05-uTime*.012,cos(uTime*.19+s*2.)*.08);   // it drifts, and sinks a little
        q=mod(q-uEye,B)-.5*B; vec3 e=1.-smoothstep(.36,.5,abs(q)/B); vec4 v=viewMatrix*vec4(q+uEye,1.); float z=-v.z; gl_Position=projectionMatrix*v; float soft=min(abs(1./z-1./uFocus)*uOpen,1.)*uMost*uTall*mix(.55,.95,seed.w), r=max(soft,1.); vSoft=clamp(1.5/r,.06,1.);
        vBright=uLight*e.x*e.y*e.z*smoothstep(.22,.40,z)*(.25+.75*fract(seed.w*17.3))*mix(1.,.30,smoothstep(2.,12.,r)); gl_PointSize=2.*r+2.; if(z<.2) gl_Position=vec4(2.,2.,2.,1.); }`,
      fragmentShader: 'varying float vBright, vSoft; void main(){ float r=length(gl_PointCoord-.5)*2.; gl_FragColor=vec4(vec3(1.,.97,.92)*vBright*smoothstep(1.,1.-vSoft*1.6-.12,r)*(.72+.28*r*r),1.); }' });   // a spot out of focus is a disc that is a touch brighter at its rim
    this.points = new THREE.Points(g, m); this.points.frustumCulled = false; this.scene = new THREE.Scene(); this.scene.add(this.points); }
  // light: how much of it shows, 0 to 1
  draw(R, cam, { focus, open, most }, light, t) { if (light <= .001) return; const { u } = this; u.uEye.value.setFromMatrixPosition(cam.matrixWorld); u.uTime.value = t; u.uFocus.value = focus; u.uOpen.value = Math.max(open, 1); u.uMost.value = most; u.uTall.value = R.getDrawingBufferSize(new THREE.Vector2()).y; u.uLight.value = light; const auto = R.autoClear; R.autoClear = false; R.render(this.scene, cam); R.autoClear = auto; }
}
