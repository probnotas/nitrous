// What a film camera adds to the picture, in the opening and, more gently, in the lab. Only what it looks at is sharp, as if all of it were a small model on a table: whatever is nearer or farther goes soft, and lamps in there turn into round spots.
// Lamps glow into the picture around them, a little redder than they are, as they do on film. And then how the film takes it: its curve, the colours of the shadows and of the lights, the dark corners, and the grain.
// In the opening's picture a lamp is many times brighter than white (RANGE in light.js). In the lab's it is white at most, so there whatever is that bright counts for more. All of this is worked out with light as it is, not as it is seen.
import * as THREE from 'three';
import { RANGE } from './light.js';
const FLAT = 'varying vec2 u; void main(){ u=uv; gl_Position=vec4(position.xy,0.,1.); }', LEVELS = 6, V2 = (...a) => new THREE.Vector2(...a);
// how far the light of a lamp goes around it, from its closest edge to all over the picture, and what colour that is
const HALO = [[.40, .29, .24], [.27, .205, .18], [.20, .17, .16], [.13, .125, .125], [.10, .10, .105], [.075, .085, .095]];
// from light to what is seen. Whoever draws something that has not been through the lens but should look like it has, uses it too (the letters in under.js)
export const FILM = `
vec3 develop(vec3 c){
  const vec3 L=vec3(.2126,.7152,.0722); c=max(c,0.)*.80; c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14); float y=dot(c,L); c=max(mix(vec3(y),c,1.07),0.);
  // the shadows lean to a cold green, the lights to a warm white, and black is never quite black
  c=c*vec3(1.025,1.,.955)+vec3(.0016,.0030,.0036)*(1.-c); c=mix(c*12.92,1.055*pow(max(c,1e-5),vec3(1./2.4))-.055,step(.0031308,c)); float s=dot(c,L); return c+vec3(-.012,.003,.007)*smoothstep(.02,.16,s)*(1.-smoothstep(.16,.55,s))+vec3(.012,.002,-.016)*smoothstep(.45,.95,s); }`;

// The lab. By day it stays as white as it is: a hint of cold in the lights, like the walls of the film's own white room, and corners that fall off a little. With the lamps down it is developed like the opening: deeper shadows, a little green in them, warm lights. uNight: 0 to 1
const LAB = `
uniform float uNight; vec3 toLight(vec3 c){ return mix(c/12.92,pow((max(c,0.)+.055)/1.055,vec3(2.4)),step(.04045,c)); }
vec3 take(vec3 v){ float m=max(v.r,max(v.g,v.b)); return toLight(v)*(1.+mix(2.6*smoothstep(.984,.998,m),1.1*smoothstep(.90,1.,m),uNight)); }
vec3 grade(vec3 c){
  c=max(c,0.); if(uNight>0.){ vec3 e=c*1.6; c=mix(c,(e*(2.51*e+.03))/(e*(2.43*e+.59)+.14),uNight); } c=mix(c*12.92,1.055*pow(max(c,1e-5),vec3(1./2.4))-.055,step(.0031308,c)); c=min(c,1.); const vec3 L=vec3(.2126,.7152,.0722); float y=dot(c,L), s=y*y*(3.-2.*y);
  c*=mix(1.,s/max(y,.004),mix(.15,.10,uNight)); y=dot(c,L); c=mix(vec3(y),c,mix(1.04,1.10,uNight));
  c*=mix(vec3(1.),vec3(.984,1.,.997),smoothstep(.45,.95,y)*(1.-uNight)); c+=vec3(-.010,.003,.006)*smoothstep(.02,.16,y)*(1.-smoothstep(.16,.60,y))+uNight*vec3(.012,.003,-.014)*smoothstep(.40,.95,y); return c+vec3(.006,.009,.011)*(1.-smoothstep(0.,.12,y)); }`;

export class Lens {
  // looks: how many looks each spot takes around itself. A phone gets fewer. lab: for the lab, not for the opening. kin: another lens, to share its paper with. still: the grain does not flicker, for whoever asked for less movement
  constructor(R, looks = 26, { lab = false, kin = null, still = false } = {}) {
    const room = () => new THREE.WebGLRenderTarget(1, 1, { type: THREE.HalfFloatType, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false });
    this.R = R; this.far = new THREE.WebGLRenderTarget(1, 1, { depthTexture: new THREE.DepthTexture(1, 1, THREE.UnsignedIntType) }); this.flat = new THREE.MeshBasicMaterial({ side: THREE.DoubleSide, colorWrite: false }); this.size = V2(); this.eye = new THREE.Camera();
    this.small = room(); this.wide = room(); this.soft = room(); this.halo = Array.from({ length: LEVELS }, room); this.quad = new THREE.PlaneGeometry(2, 2); this.lab = lab; this.still = still; if (kin) { this.far = kin.far; this.small = kin.small; this.wide = kin.wide; this.soft = kin.soft; this.halo = kin.halo; }
    const one = { uRange: { value: V2() }, uFocus: { value: 1 }, uOpen: { value: 0 }, uMost: { value: .0165 }, uAspect: { value: 1 }, uNight: { value: 0 }, d: { value: this.far.depthTexture } }; this.u = one;
    const pass = (own, body, o) => { const m = new THREE.Mesh(this.quad, new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, toneMapped: false, uniforms: { ...one, ...own }, vertexShader: FLAT, fragmentShader: `uniform sampler2D t,d; uniform vec2 uOne,uRange; uniform float uFocus,uOpen,uMost,uAspect; varying vec2 u;
      float away(vec2 p){ return uRange.x*uRange.y/(uRange.y-texture2D(d,p).r*(uRange.y-uRange.x)); }
      float blur(float z){ return min(abs(1./z-1./uFocus)*uOpen,1.); }   // how wide a spot at that distance gets, as a share of uMost, which is a share of the picture's height
      ${lab ? LAB : RANGE + 'vec3 take(vec3 v){ return spread(v); }'}${body}`, ...o })); m.frustumCulled = false; const s = new THREE.Scene(); s.add(m); s.u = m.material.uniforms; return s; };
    // half as big: light as it is, and how far away it is (a)
    this.half = pass({ t: { value: null }, uOne: { value: V2() } }, 'void main(){ vec3 c=vec3(0.); float z=1e4; for(int i=0;i<4;i++){ vec2 p=u+(vec2(float(i&1),float(i>>1))-.5)*uOne; c+=take(texture2D(t,p).rgb); z=min(z,away(p)); } gl_FragColor=vec4(c*.25,uOpen>0.?z:1.); }');
    // every spot gathers the light that spreads over it. It looks closer around itself than farther out (x, w), because of what is only a little out of focus. a: how soft that spot is
    this.gather = pass({ t: { value: this.small.texture }, uOne: { value: V2() } }, `void main(){ vec4 o=texture2D(t,u); float n=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))), own=blur(o.a), all=mix(1.,.10,smoothstep(.04,.30,own)); vec2 h=vec2(cos(n*6.2832),sin(n*6.2832)), wide=vec2(.84/uAspect,1.)*uMost; const mat2 turn=mat2(-.7373685,.6754903,-.6754903,-.7373685); vec3 c=o.rgb*all;
      for(int i=0;i<LOOKS;i++){ float x=(float(i)+n)/float(LOOKS), e=sqrt(x), r=.5*(e+x); h=turn*h; vec4 q=texture2D(t,u+h*wide*r); float s=blur(q.a); if(q.a>o.a) s=min(s,own*1.1); float m=smoothstep(r-.07,r+.07,s)*(.25+.75*e+.5*x); c+=q.rgb*m; all+=m; }
      gl_FragColor=vec4(c/all,own); }`.replaceAll('LOOKS', looks));
    // then neighbours share what they have found, where it is soft, and what was grain becomes smooth
    this.share = pass({ t: { value: this.wide.texture }, uOne: { value: V2() } }, 'void main(){ vec4 o=texture2D(t,u); vec3 c=o.rgb; float all=1.; if(o.a>.05) for(int y=-1;y<=1;y++) for(int x=-1;x<=1;x++){ if(x==0&&y==0) continue; vec4 q=texture2D(t,u+vec2(float(x),float(y))*uOne*(.7+.9*o.a)); float w=smoothstep(.35,.9,min(q.a,o.a)/max(max(q.a,o.a),.001)); c+=q.rgb*w; all+=w; } gl_FragColor=vec4(c/all,o.a); }');
    // the glow: the picture smaller and smaller, and then all of them on top of each other again
    this.down = pass({ t: { value: null }, uOne: { value: V2() }, uFloor: { value: 0 } }, 'uniform float uFloor; void main(){ vec2 e=uOne; vec3 c=texture2D(t,u).rgb*.125; for(int i=0;i<4;i++){ vec2 k=vec2(float(i&1),float(i>>1))*2.-1.; c+=texture2D(t,u+k*e).rgb*.125+texture2D(t,u+k*e*2.).rgb*.03125+texture2D(t,u+(i==0?vec2(2.,0.):i==1?vec2(-2.,0.):i==2?vec2(0.,2.):vec2(0.,-2.))*e).rgb*.0625; } float m=max(c.r,max(c.g,c.b)); c*=max(m-uFloor,0.)/max(m,1e-4); gl_FragColor=vec4(min(c,90.),1.); }');   // uFloor: only what is brighter than this glows
    this.up = pass({ t: { value: null }, uOne: { value: V2() }, uTint: { value: new THREE.Vector3() } }, 'uniform vec3 uTint; void main(){ vec3 c=texture2D(t,u).rgb*.25; for(int y=-1;y<=1;y++) for(int x=-1;x<=1;x++){ if(x==0&&y==0) continue; c+=texture2D(t,u+vec2(float(x),float(y))*uOne).rgb*(x==0||y==0?.125:.0625); } gl_FragColor=vec4(c*uTint,1.); }', { transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor });
    // all of it together, and onto the film
    this.finish = pass({ t: { value: null }, s: { value: null }, g: { value: this.halo[0].texture }, w: { value: this.grain() }, m: { value: this.halo[LEVELS - 1].texture }, uOne: { value: V2() }, uDark: { value: 0 }, uGlow: { value: .06 }, uExpose: { value: 1 }, uShift: { value: V2() }, uGrain: { value: 1 } }, `
      uniform sampler2D s,g,w; uniform float uDark,uGlow,uGrain,uExpose; uniform vec2 uShift; ${lab ? '' : FILM}
      varying float vLit;   // how much bright light there is in all of the picture. When the whole room lights up, the lens closes a little, so that it keeps its colour
      void main(){ vec2 k=u-.5, r=k*vec2(min(uAspect,2.),1.); vec2 off=k*dot(r,r)*${lab ? '.0011' : '.0028'};   // towards the corners the colours part a little
        vec3 c=take(vec3(texture2D(t,u-off).r,texture2D(t,u).g,texture2D(t,u+off).b));
        float own=uOpen>0.?blur(away(u)):0.; if(own>.05){ vec4 q=vec4(0.); for(int i=0;i<4;i++){ vec4 a=texture2D(s,u+(vec2(float(i&1),float(i>>1))-.5)*1.3*uOne); float m=smoothstep(.2,.75,a.a/own)+1e-4; q+=vec4(a.rgb*m,m); } c=mix(c,q.rgb/q.a,smoothstep(.05,.20,own)); }
        vec3 halo=texture2D(g,u).rgb*vec3(${HALO[0].map(x => x.toFixed(4))});
        ${lab ? 'c+=halo*uGlow; c*=mix(vec3(1.),vec3(.80,.88,.93),uDark*smoothstep(.30,1.10,length(r))); c*=1.-uDark*uNight*.8*smoothstep(.25,1.10,length(r)); if(uNight>0.) c/=1.+uNight*1.5*vLit; c=grade(c*uExpose);' : 'c=mix(c,halo,uGlow); c*=1.-uDark*smoothstep(.18,1.10,length(r)); c=develop(c*uExpose);'}
        // grain sits in the middle greys, and hardly in the brightest lights
        vec3 n=texture2D(w,gl_FragCoord.xy/(256.*uGrain)+uShift).rgb-.5; float y=dot(c,vec3(.2126,.7152,.0722)); c+=mix(vec3(n.g),n,.4)*${lab ? 'mix(.045,.062,uNight)' : '.115'}*(.42+.58*smoothstep(0.,.25,y))*(1.-.75*smoothstep(.55,1.,y)); gl_FragColor=vec4(c,1.); }`,
      { vertexShader: 'uniform sampler2D m; varying vec2 u; varying float vLit; void main(){ u=uv; gl_Position=vec4(position.xy,0.,1.); vLit=0.; for(int i=0;i<9;i++){ vec3 q=textureLod(m,vec2(float(i%3),float(i/3))*.3+.2,0.).rgb; vLit+=max(q.r,max(q.g,q.b))/9.; } }' });
  }
  // a piece of film without a picture on it: grains that are a little bigger than a dot
  grain() { const n = 256, a = new Float32Array(n * n * 4), d = new Uint8Array(n * n * 4), at = (x, y, c) => a[(((y + n) % n) * n + (x + n) % n) * 4 + c]; for (let i = 0; i < a.length; i++) a[i] = (Math.random() + Math.random() + Math.random() + Math.random() - 2) * .87;
    for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) for (let c = 0; c < 4; c++) { const v = at(x, y, c) * .55 + (at(x - 1, y, c) + at(x + 1, y, c) + at(x, y - 1, c) + at(x, y + 1, c)) * .26 + (at(x - 1, y - 1, c) + at(x + 1, y + 1, c) + at(x + 1, y - 1, c) + at(x - 1, y + 1, c)) * .12; d[(y * n + x) * 4 + c] = Math.max(0, Math.min(255, 127.5 + v * 95)); }
    const t = new THREE.DataTexture(d, n, n); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; return t; }
  fit(s) { const { size, far, small, wide, soft, halo } = this; if (size.equals(s)) return; size.copy(s); far.setSize(s.x, s.y); const x = Math.ceil(s.x / 2), y = Math.ceil(s.y / 2); for (const r of [small, wide, soft]) r.setSize(x, y); halo.forEach((r, i) => r.setSize(Math.max(2, x >> i + 1), Math.max(2, y >> i + 1)));
    const put = (p, w, h) => p.u.uOne.value.set(1 / w, 1 / h); put(this.half, s.x, s.y); put(this.gather, x, y); put(this.share, x, y); put(this.finish, x, y); this.finish.u.uGrain.value = Math.max(1, s.y / 1080); }
  run(p, to) { const { R } = this; R.setRenderTarget(to); R.render(p, this.eye); }
  // How far away everything is. Whatever has been drawn knows that already, so this is only for when something should not count as it was drawn: hide. Layers 1 and 2 are what has a shape: the light bodies, the room and the machines, and the full bodies. deep: a scene that adds how far away the things are that have no shape of their own (under.js)
  sees(scene, cam, hide = [], deep = null) { const { R, far } = this, bg = scene.background, auto = R.autoClear, au = R.shadowMap.autoUpdate, was = hide.map(o => o.visible), mask = cam.layers.mask; this.fit(R.getDrawingBufferSize(V2())); scene.background = null; R.shadowMap.autoUpdate = false; hide.forEach(o => { o.visible = false; }); scene.overrideMaterial = this.flat; cam.layers.mask = 6; R.setRenderTarget(far); R.clear(); R.render(scene, cam); scene.overrideMaterial = null; if (deep) { R.autoClear = false; R.render(deep, cam); R.autoClear = auto; }
    R.setRenderTarget(null); cam.layers.mask = mask; hide.forEach((o, i) => { o.visible = was[i]; }); scene.background = bg; R.shadowMap.autoUpdate = au; return far.depthTexture; }
  // picture: what the camera has seen, depth: how far away all of that is. focus: how far away the sharp things are. open: how quickly everything else goes soft, most: and how soft at most. dark: the corners. glow: how much of a lamp's light goes astray. expose: how long the film sees the light, 1 is normal. night: how far the lab's lamps are down, floor: how bright something has to be to glow
  draw(cam, picture, depth, { focus = 1, open = 0, most = .0165, dark = .5, glow = .075, expose = 1, night = 0, floor = 0 }) {
    const { R, u, halo } = this, s = R.getDrawingBufferSize(V2()), auto = R.autoClear; this.fit(s); if (depth) u.d.value = depth; u.uRange.value.set(cam.near, cam.far); u.uFocus.value = focus; u.uOpen.value = open; u.uMost.value = most; u.uAspect.value = s.x / s.y; u.uNight.value = night;
    R.autoClear = false; this.half.u.t.value = picture; this.run(this.half, this.small); let last = this.small; if (open > 0) { this.run(this.gather, this.wide); this.run(this.share, this.soft); last = this.soft; } this.finish.u.s.value = last.texture;
    for (const r of halo) { this.down.u.uFloor.value = r === halo[0] ? floor : 0; this.down.u.t.value = last.texture; this.down.u.uOne.value.set(1 / last.width, 1 / last.height); this.run(this.down, r); last = r; }
    // each level is worth its colour in HALO. The first one is what they are all put on, so it gets its own colour last
    for (let i = LEVELS - 1; i > 0; i--) { const a = HALO[i], b = HALO[i - 1], r = halo[i], v = this.up.u; v.t.value = r.texture; v.uOne.value.set(1 / r.width, 1 / r.height); v.uTint.value.set(a[0] / b[0], a[1] / b[1], a[2] / b[2]); this.run(this.up, halo[i - 1]); }
    const f = this.finish.u; f.t.value = picture; f.uDark.value = dark; f.uGlow.value = glow; f.uExpose.value = expose; const tick = this.still ? 7 : Math.floor(performance.now() / 41.7); f.uShift.value.set((tick * .7548777) % 1, (tick * .5698403) % 1); this.run(this.finish, null); R.autoClear = auto; }
}
