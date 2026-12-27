// Under the city, where the opening begins (intro.js): a station with a train going through it, a long low hall, and a red passage that you race down. The mood is how the NITROUS short film opens.
// The places are photographs. They were built in Blender, tile by tile, with real light from their lamps (opening/), and are laid here onto the walls, the floor and the ceiling they show. So the camera can move in them.
// What changes when you move is worked out live: what the polished floor and the enamel mirror, the people in it, their shadows, and the light of the train.
// The same goes for speed. When you move straight ahead every spot smears along the way you go. The passage has a second picture for that, drawn out over half a metre, one, two and more, so the blur is as smooth as a film camera's.
import * as THREE from 'three';
import { LIGHT, lamps } from './light.js';
import { FILM } from './lens.js';
import rows from './under.json';
export const STATION = 1, HALL = 2, RUN = 3;
// half its width, its height, how far one row of tubes is from the next, and where it ends. In the station: where its far wall is
const PLACES = { [STATION]: [30, 3.35, 1, -8.2], [HALL]: [5.6, 2.9, 2.5, -48], [RUN]: [3.3, 2.75, 2.9, -400] };
export const ROW = PLACES[RUN][2], EDGE = -4.5, CAR = 18, CARS = 3;   // where the platform on the other side begins. The train: how long a car is, and how many there are
// where each picture was taken from, and how far it sees to the side and up, a metre ahead. A phone gets taller ones
const FROM = { [STATION]: [0, 1.18, 1.05], [HALL]: [.06, 1.16, 4.9], [RUN]: [0, 0, 0] }, WIDE = [.72, .40], TALL = [.40, .80], LONG = 8.7;
const PICTURES = { [STATION]: ['station', 'station-tubes'], [HALL]: ['hall', 'hall-relief'], [RUN]: ['passage-wall', 'passage-wall-relief', 'passage-floor', 'passage-floor-relief', 'passage-lid', 'passage-streak'] }, SLOTS = ['uA', 'uB', 'uC', 'uD', 'uE', 'uF'];
const f = x => x.toFixed(3);
// How far everything smears in one picture (metres), at a speed (metres a second). The faster it goes, the longer the picture is open: by the time more than a few rows of tubes go by in a second they run into each other instead of blinking, and the walls melt into one red
export const smear = v => v * (.02 + .17 * Math.min(1, Math.max(0, (v - 3) / 5)));
// gets the pictures. tall: for a phone
export async function loadUnder(R, dir, tall) {
  const L = new THREE.TextureLoader(), got = { tall }, all = Object.entries(PICTURES).flatMap(([place, names]) => names.map(n => [n, +place]));
  await Promise.all(all.map(async ([n, place]) => { const t = got[n] = await L.loadAsync(dir + n + (tall && place !== RUN ? '-tall' : '') + '.webp'); t.anisotropy = R.capabilities.getMaxAnisotropy(); if (place === RUN) { t.wrapS = t.wrapT = THREE.RepeatWrapping; } if (n === 'passage-streak') { t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; t.wrapT = THREE.ClampToEdgeWrapping; } })); return got; }

const FULL = 'varying vec3 vWay; uniform mat4 uBack; uniform vec3 uEye; void main(){ vec4 a=uBack*vec4(position.xy,1.,1.); vWay=a.xyz/a.w-uEye; gl_Position=vec4(position.xy,1.,1.); }';
const CUT = 'attribute vec3 hair; uniform float uHair; varying float vInk; varying vec3 vWay; uniform mat4 uBack; uniform vec3 uEye; void main(){ vInk=1.-hair.z; gl_Position=projectionMatrix*modelViewMatrix*vec4(position+vec3(hair.xy*uHair,0.),1.); vec4 a=uBack*vec4(gl_Position.xy/gl_Position.w,1.,1.); vWay=a.xyz/a.w-uEye; }';
const SHARED = `
varying vec3 vWay; uniform vec3 uEye; uniform vec4 uPlace; uniform float uPix, uSpeed, uLift; ${LIGHT}
float cum(float x, float every, float wide){ return floor(x/every)*wide+min(mod(x,every),wide); }
// strips, each this wide, one every so often: how much of the stretch b around x they cover
float strips(float x, float every, float wide, float b){ return clamp((cum(x+b*.5,every,wide)-cum(x-b*.5,every,wide))/b,0.,1.); }
float between(float x, float lo, float hi, float b){ return clamp((x-lo)/b+.5,0.,1.)-clamp((x-hi)/b+.5,0.,1.); }
float noise(float x){ float i=floor(x), f=x-i; f=f*f*(3.-2.*f); return mix(rnd(i),rnd(i+1.),f); }
float noise2(vec2 p){ vec2 i=floor(p), f=p-i; f=f*f*(3.-2.*f); float n=i.x+i.y*157.; return mix(mix(rnd(n),rnd(n+1.),f.x),mix(rnd(n+157.),rnd(n+158.),f.x),f.y); }
`;
// how far it is to the first thing in the way
const REACH = `
float walls(vec3 o, vec3 d, out int hit, out vec3 p){
  vec3 k=vec3(d.x>0.?uPlace.x:-uPlace.x,d.y>0.?uPlace.y:0.,uPlace.w), t3=(k-o)/d; if(d.z>=0.||uDoor.y<=0.&&uUnder.x>2.5) t3.z=1e5; float t=min(t3.x,min(t3.y,t3.z)); p=o+d*t; hit=t==t3.y?(d.y>0.?1:2):t==t3.x?3:4; return t; }
float platform(vec3 o, vec3 d, out int hit, out vec3 p){
  float best=1e5, t=(uPlace.w-o.z)/d.z; hit=0; p=o;
  if(t>0.){ float y=o.y+d.y*t; if(y>0.&&y<uPlace.y){ best=t; hit=1; } }
  t=-o.y/d.y; if(t>0.&&t<best){ float z=o.z+d.z*t; if(z<${f(EDGE)}&&z>uPlace.w){ best=t; hit=2; } }
  t=(uPlace.y-o.y)/d.y; if(t>0.&&t<best){ best=t; hit=3; }
  t=(${f(EDGE)}-o.z)/d.z; if(t>0.&&t<best){ float y=o.y+d.y*t; if(y<=0.&&y>-1.15){ best=t; hit=4; } }
  t=(-1.15-o.y)/d.y; if(t>0.&&t<best&&hit!=2){ best=t; hit=5; }
  p=o+d*best; return best; }
`;
const PICTURE = `
uniform sampler2D uA,uB,uC,uD,uE,uF,uReflect; uniform vec3 uFrom, uFeet[8]; uniform vec2 uField, uScreen; uniform float uDots, uMirror, uInk, uSeed;   // uFrom, uField: where the picture was taken from and how much it sees. uDots: how many of its dots are one metre, a metre ahead. uInk: 1 in the letters of the word, where all of it is darker and redder
${SHARED}${REACH}${FILM}
// the graphics chip draws dots in groups of 2 x 2, and each of them can see what the one beside it and the one above or below it got
vec3 beside(vec3 c){ return c+dFdx(c)*(1.-2.*mod(floor(gl_FragCoord.x),2.)); }
vec3 above(vec3 c){ return c+dFdy(c)*(1.-2.*mod(floor(gl_FragCoord.y),2.)); }
float grit(float k){ return fract(grainOf(gl_FragCoord.xy+k*vec2(5.588,1.327))+uSeed); }
// a spot in the photograph
vec2 spot(vec3 p){ vec3 q=p-uFrom; return .5+.5*q.xy/(-q.z*uField); }
vec3 photo(vec3 p, float soft){ return spread(textureLod(uA,clamp(spot(p),.0015,.9985),soft).rgb); }
// what their feet leave on the floor: dark right under the soles, and the less the higher a foot is
float shadows(vec2 p){ float s=1.; for(int i=0;i<8;i++){ vec2 q=p-uFeet[i].xy; float r=dot(q,q); if(r<1.2) s*=1.-uFeet[i].z*(.60*exp(-r*38.)+.34*exp(-r*5.)); } return s; }
// the people, mirrored in the floor, drawn out towards you
vec4 below(float wide, float long_){ vec2 s=gl_FragCoord.xy/uScreen; float n=grit(3.)-.5; vec4 q=vec4(0.); for(int i=0;i<9;i++){ float a=(float(i)-4.+n)*.25; q+=textureLod(uReflect,s+vec2(sin(a*9.+n*6.)*wide,a*long_),0.); } q/=9.; return vec4(spread(toSee(q.rgb/max(q.a,.001))),q.a*uMirror); }
float mirrorOf(float open){ return .04+.96*pow(1.-clamp(open,0.,1.),5.); }

// ---------- the station, seen from the other side of the tracks ----------
vec3 station(vec3 o, vec3 d){
  int hit; vec3 p; float t=platform(o,d,hit,p); vec3 c=photo(p,max(log2(uDots*uPix),0.)), warm=vec3(1.,.72,.44);
  c*=1.-(1.-uUnder.w)*textureLod(uB,clamp(spot(p),.002,.998),0.).r;
  // its windows, as they go by: they light the edge of the platform most, and the wall behind it a little
  if(uTrainOn>0.){ float near=1./(1.+max(${f(EDGE)}-p.z,0.)*.9); c*=1.+uTrainOn*warm*(hit==2?5.5*near:hit==1?1.5:hit==4?3.:.6); }
  if(hit==2){ float f=mirrorOf(-d.y)*(.62+.38*noise2(p.xz*vec2(2.1,5.))); vec4 q=below(.0012,.016); q.a*=smoothstep(-4.88,-5.05,p.z); c*=shadows(p.xz); c=mix(c,c*.52+q.rgb*f,q.a); }
  return c; }

// ---------- the hall ----------
vec3 hall(vec3 o, vec3 d){
  int hit; vec3 p; float t=walls(o,d,hit,p), soft=max(log2(uDots*uPix),0.); vec3 c=photo(p,soft); if(hit!=2) return c;
  // the floor. The photograph has it without its shine, and next to it which way each spot leans and how rough it is. So here it mirrors the rest of the photograph, and the people
  vec3 lean=textureLod(uB,clamp(spot(p)*vec2(1.,2.),.0015,.9985),soft).rgb; lean.xy=(lean.xy-.5)*.5; vec3 n=normalize(vec3(lean.y,1.,-lean.x)), m=vec3(0.); float rough=lean.z, a2=rough*rough, g=grit(0.), a=g*6.2832, blur=log2(max(1.,uDots*a2*.42));
  for(int i=0;i<8;i++){ float x=(float(i)+g)/8., k=min(a2*sqrt(x/(1.002-x)),.55); a+=2.39996; vec3 r=reflect(d,normalize(n+vec3(cos(a)*k,0.,sin(a)*k))), q; r.y=max(abs(r.y),.004); int w; walls(p,r,w,q); m+=photo(q,blur); }
  float f=mirrorOf(dot(-d,n))/(1.+a2*3.); vec4 q=below(.0008+.010*a2,.010+.10*a2); m=mix(m/8.,q.rgb,q.a); return c*shadows(p.xz)+m*f; }

// ---------- the red passage ----------
// the pictures of speed: on top of each other for half a metre, one, two, and everything. In each the wall, the floor and the ceiling. x: along the way, 1 is a whole piece. y: across, from the top of that picture
vec3 streak(int what, float x, float y, float b){ float size=what==0?320.:256., top=what==0?0.:what==1?320.:576., l=b<2.?max(log2(b*2.),0.):2.+smoothstep(2.,2.9,b), i=min(floor(l),2.), at=top+clamp(y*size,.75,size-.75);
  return mix(spread(textureLod(uF,vec2(x,1.-(at+832.*i)/3328.),0.).rgb),spread(textureLod(uF,vec2(x,1.-(at+832.*(i+1.))/3328.),0.).rgb),l-i); }
vec2 onWall(vec3 p, float side){ return vec2(side<0.?-p.z/${f(LONG)}:p.z/${f(LONG)}+.5,p.y/uPlace.y); }
// what is there, before its shine. wide: how much of it across one dot sees, b: and along the way
vec3 plain(int hit, vec3 p, float side, float wide, float b){
  float fast=smoothstep(.16,.46,b), x=(p.x+uPlace.x)/(2.*uPlace.x), z=-p.z/${f(LONG)}; vec3 c=vec3(0.), s=vec3(0.); vec2 u;
  if(hit==3){ u=onWall(p,side); if(fast<1.) c=spread(textureGrad(uA,u,vec2(b/${f(LONG)},0.),vec2(0.,wide/uPlace.y)).rgb); if(fast>0.) s=streak(0,u.x,1.-u.y,b); }
  else if(hit==2){ u=vec2(x,z); if(fast<1.) c=spread(textureGrad(uC,u,vec2(wide/(2.*uPlace.x),0.),vec2(0.,b/${f(LONG)})).rgb); if(fast>0.) s=streak(1,z,x,b); }
  else if(hit==1){ u=vec2(x,-z); if(fast<1.) c=spread(textureGrad(uE,u,vec2(wide/(2.*uPlace.x),0.),vec2(0.,b/${f(LONG)})).rgb); if(fast>0.) s=streak(2,-z,x,b); }
  c=mix(c,s,fast);
  // the light at the end falls on it too: on what it is made of, but not on its lamps
  float far=max(p.z-uDoor.x,0.), h=hit==3?uPlace.x*2.:uPlace.y; c=c*uUnder.w+min(c,vec3(.12))*(hit==3?7.:hit==2?4.5:2.)*uDoor.y*(1.-far/sqrt(far*far+h*h));
  return uInk>0.&&hit!=3?c*(hit==1?.12:.30):c; }
vec3 white(vec3 o, vec3 d, vec2 soft){ if(uDoor.y<=0.||d.z>=0.) return vec3(0.); float q=(uPlace.w-o.z)/d.z; vec2 e=soft*q*2.+.02; float k=between(o.x+d.x*q,-uPlace.x,uPlace.x,e.x)*between(o.y+d.y*q,0.,uPlace.y,e.y); return vec3(.95,.98,1.)*uDoor.y*3.4*k*k*k; }
vec3 seen(vec3 o, vec3 d, vec2 soft, float foot){ int hit; vec3 p; float t=walls(o,d,hit,p); vec3 c=hit==4?vec3(0.):plain(hit,p,sign(d.x),max(soft.x*t,foot),uSpeed+soft.y*t+foot); return c+white(o,d,soft+vec2(.045,.035)); }
vec3 passage(vec3 o, vec3 d){
  int hit; vec3 p, c, m=vec3(0.), glow=m, lean=vec3(.5,.5,0.); float t=walls(o,d,hit,p), foot=t*uPix, side=sign(d.x), f=0., open=hit==3?abs(d.x):abs(d.y), b=foot/max(open,.02)+uSpeed, wide=foot;
  if(hit==3) lean=textureGrad(uB,onWall(p,side),vec2(b/${f(LONG)},0.),vec2(0.,wide/uPlace.y)).rgb; else if(hit==2) lean=textureGrad(uD,vec2((p.x+uPlace.x)/(2.*uPlace.x),-p.z/${f(LONG)}),vec2(wide/(2.*uPlace.x),0.),vec2(0.,b/${f(LONG)})).rgb;
  // turn: how far the surface turns from one dot to the next. At a rail or a joint that is so much that one dot sees half the ceiling, and a lamp in there is only a faint glint
  lean.xy=(lean.xy-.5)*.5*(1.-smoothstep(.05,.40,b)); vec2 turn=2.*fwidth(lean.yx); float most=.10/max(turn.x+turn.y,.0004);
  if(hit==4) c=vec3(.95,.98,1.)*uDoor.y*3.4;
  else {
    c=plain(hit,p,side,wide,b); if(uInk>0.&&hit==3) c*=vec3(1.45,.55,.70);
    if(hit!=1){ vec3 n=normalize(hit==3?vec3(-side,lean.y,side*lean.x):vec3(lean.y,1.,-lean.x)); float a2=lean.z*lean.z; f=mirrorOf(dot(-d,n))*(uInk>0.&&hit==2?.5:1.);
      if(hit==3) m=min(seen(p,reflect(d,n),vec2(.012+a2*.5,.03+a2*1.2)+turn,foot),vec3(most));
      // the floor is polished, but not a mirror: every dot sees a few directions, and the lamps in it get soft edges and are drawn out towards you
      else { float rough=a2+.012, g=grit(1.), a=g*6.2832, first=0., next=0.; vec3 hot=vec3(0.); for(int i=0;i<5;i++){ float x=(float(i)+g)/5., k=rough*sqrt(-log(1.-.96*x)); a+=2.39996; vec3 r=reflect(d,normalize(n+vec3(cos(a)*k,0.,sin(a)*k))), l; r.y=max(abs(r.y),.004); l=min(seen(p,r,vec2(.03+rough,.09+rough*3.)+turn,foot),vec3(most)); float w=max(l.r,max(l.g,l.b)); if(w>first){ next=first; first=w; hot=l; } else next=max(next,w); m+=l; }
        m=(m-hot*(1.-min(1.,(next*1.5+.05)/max(first,.001))))/5.; }   // one ray alone that runs into a lamp would be a white dot
      if(hit==2&&uMirror>0.){ vec4 q=below(.0020,.014); m=mix(m,q.rgb,q.a); c*=shadows(p.xz); }
      // what shines on the enamel is drawn out into lines of light
      if(hit==3){ float quick=smoothstep(.6,3.,b), y=p.y+side*3.7, trail=pow(noise(y*13.),9.)+.7*pow(noise(y*37.+5.),12.)+.35*pow(noise(y*5.+9.),5.); glow=vec3(1.,.36,.26)*trail*.20*quick*(.45+.9*noise(p.z*.045+floor(y*4.)*7.3))*smoothstep(.22,.30,p.y)*smoothstep(uPlace.y-.12,uPlace.y-.2,p.y)*exp(-t*.02)*uUnder.w; } } }
  vec3 four=(m*2.+beside(m)+above(m))*.25; c+=(hit==2?four:m)*f+glow;
  float fog=exp(-t*.010); c=c*fog+vec3(.0012,.0016,.0015)*(1.-fog);
  // the light at the end hangs in the air as well
  if(uDoor.y>0.&&d.z<0.){ float far=o.z-uPlace.w, wide=min(uPlace.x/far,.6); vec2 q=o.xy+d.xy/-d.z*far, e=max(abs(q-vec2(0.,uPlace.y*.5))-vec2(uPlace.x,uPlace.y*.5),0.)/far; float a=length(e); c+=vec3(.95,.97,1.)*uDoor.y*(.16*exp(-a/(.02+.16*wide))+.09*wide*exp(-a*2.6)); }
  return c; }
#ifdef CUT
varying float vInk;
#else
const float vInk=1.;
#endif
void main(){ vec3 d=normalize(vWay), c=(uUnder.x<1.5?station(uEye,d):uUnder.x<2.5?hall(uEye,d):passage(uEye,d))*uLift; gl_FragColor=vec4(uInk>0.?develop(c):squeeze(c),vInk); }`;

// The train goes by between you and the platform. You see through its windows, on both sides of it, and it is so fast that there is little more of it than streaks
const TRAIN = `
uniform vec3 uTrain; ${SHARED}   // where its front is, how far it goes in one exposure, and how much light is on in it
// how much of the stretch b around u is car, and how much of that is window. y: how high. The long panes of the doors come by four times a second, so they are smeared further than the rest: they would blink
vec2 side(float u, float y, float b){ float car=between(u,${f(-CAR * CARS)},0.,b)*(1.-strips(u,${f(CAR)},.55,b)), pane=strips(u+.35,2.,1.52,b), door=strips(u+2.35,6.,1.52,max(b,5.)); return vec2(car*between(y,-.62,3.02,.05),max(pane*between(y,.98,1.98,.035),door*between(y,.34,1.98,.035))); }
void main(){ vec3 o=uEye, d=normalize(vWay); float t=(-1.75-o.z)/d.z, t2=(-3.95-o.z)/d.z; if(t<0.) discard; vec3 p=o+d*t, q=o+d*t2; vec2 a=side(p.x-uTrain.x,p.y,uTrain.y+t*uPix), c=side(q.x-uTrain.x,q.y,uTrain.y+t2*uPix);
  if(a.x<=.001) discard; float y=p.y;
  // its paint, a pale stripe, and the lamps over your own platform along its flank
  vec3 skin=mix(vec3(.30,.020,.014),vec3(.045,.048,.050),step(y,.12)+step(2.62,y)); skin=mix(skin,vec3(.55,.53,.47),between(y,.60,.70,.02)); skin=skin*(.05+.10*smoothstep(-.4,2.4,y))+vec3(1.,.95,.93)*(.10*exp(-pow((y-2.34)/.022,2.))+.018*exp(-pow((y-.88)/.03,2.)));
  // inside: warm light, the far side between its windows, and the line of its lamps
  vec3 room=vec3(1.,.80,.56)*uTrain.z*(.10+.22*smoothstep(.6,2.1,q.y)+7.*exp(-pow((q.y-2.08)/.035,2.))+.5*between(q.y,1.20,1.24,.02)); float shut=c.x*(1.-c.y);
  vec3 sum=skin*(1.-a.y)+a.y*(room*shut+vec3(.60,.66,.72)*.012); float solid=1.-a.y+a.y*(shut*.94+.06), al=a.x*solid; gl_FragColor=vec4(squeeze(sum/max(solid,.001)*uLift)*al,al); }`;

// for the lens: how far away it all is
const DEPTH = `${SHARED}${REACH} uniform vec2 uRange; uniform vec3 uAhead; void main(){ int hit; vec3 p, d=normalize(vWay); float t=uUnder.x<1.5?platform(uEye,d,hit,p):walls(uEye,d,hit,p), z=clamp(t*dot(d,uAhead),uRange.x,uRange.y); gl_FragDepth=uRange.y*(z-uRange.x)/(z*(uRange.y-uRange.x)); gl_FragColor=vec4(1.); }`;

export class Under {
  // pictures: from loadUnder
  constructor(pictures) {
    this.pictures = pictures; const quad = new THREE.PlaneGeometry(2, 2), none = new THREE.Texture(), make = (fragmentShader, u, o) => { const m = new THREE.Mesh(quad, new THREE.ShaderMaterial({ vertexShader: FULL, fragmentShader, uniforms: { ...lamps, ...this.u, ...u }, depthTest: false, depthWrite: false, toneMapped: false, ...o })); m.frustumCulled = false; return m; };
    this.group = new THREE.Group(); this.group.name = 'under'; this.group.visible = false; this.u = { uBack: { value: new THREE.Matrix4() }, uEye: { value: new THREE.Vector3() }, uPlace: { value: new THREE.Vector4() }, uPix: { value: .001 }, uSpeed: { value: 0 }, uLift: { value: 1 } };
    this.feet = Array.from({ length: 8 }, () => new THREE.Vector3()); this.walls = make(PICTURE, { ...Object.fromEntries(SLOTS.map(s => [s, { value: none }])), uFrom: { value: new THREE.Vector3() }, uField: { value: new THREE.Vector2(...(pictures.tall ? TALL : WIDE)) }, uDots: { value: 1000 }, uFeet: { value: this.feet }, uReflect: { value: none }, uScreen: { value: new THREE.Vector2(1, 1) }, uMirror: { value: 0 }, uInk: { value: 0 }, uSeed: { value: 0 } }); this.walls.renderOrder = -50;
    const one = THREE.OneFactor, rest = THREE.OneMinusSrcAlphaFactor; this.train = make(TRAIN, { uTrain: { value: new THREE.Vector3(-1e3, 1.75, 1) } }, { transparent: true, blending: THREE.CustomBlending, blendSrc: one, blendDst: rest, blendSrcAlpha: one, blendDstAlpha: rest }); this.train.renderOrder = 60; this.train.visible = false; this.group.add(this.walls, this.train);
    this.deep = new THREE.Scene(); this.deep.add(make(DEPTH, { uRange: { value: new THREE.Vector2(.05, 60) }, uAhead: { value: new THREE.Vector3() } }, { colorWrite: false, depthTest: true, depthWrite: true })); }
  // where the rows of tubes begin and end, for whoever walks under them. The passage has three that repeat
  ends(place) { const { hall, run } = rows; return Array.from({ length: 24 }, (_, i) => new THREE.Vector2(...(place === RUN ? run.ends[i % 3] : hall.ends[Math.min(i, hall.ends.length - 1)]))); }
  show(u, place) { PICTURES[place].forEach((n, i) => { u[SLOTS[i]].value = this.pictures[n]; }); u.uFrom.value.set(...FROM[place]); if (this.pictures.tall && place === HALL) u.uFrom.value.z = 5.4; u.uDots.value = this.pictures[PICTURES[place][0]].image.width / (2 * u.uField.value.x); }
  // A window onto the passage, for a flat thing to wear: the letters of the word. It has an eye of its own in there, and nobody else is lit by it
  window() {
    const all = this.walls.material.uniforms, own = { ...Object.fromEntries(SLOTS.map(s => [s, { value: null }])), uFrom: { value: new THREE.Vector3() }, uDots: { value: 1 }, uUnder: { value: new THREE.Vector4(RUN, PLACES[RUN][1], PLACES[RUN][2], 1) }, uDoor: { value: new THREE.Vector2(-400, 0) }, uPlace: { value: new THREE.Vector4(...PLACES[RUN]) }, uBack: { value: new THREE.Matrix4() }, uEye: { value: new THREE.Vector3() }, uPix: { value: .001 }, uSpeed: { value: 0 }, uLift: { value: 1 }, uMirror: { value: 0 }, uInk: { value: 1 }, uHair: { value: 0 } };
    this.show({ ...own, uField: all.uField }, RUN); return new THREE.ShaderMaterial({ defines: { CUT: 1 }, vertexShader: CUT, fragmentShader: PICTURE, uniforms: { ...all, ...own }, side: THREE.DoubleSide, transparent: true, depthTest: false, depthWrite: false, toneMapped: false }); }
  // which place it is. 0: none, and everybody is lit by the lamps of the lab again. bright: its tubes
  at(place, bright = 1) { const u = lamps.uUnder.value; if (place && place !== this.place) { this.show(this.walls.material.uniforms, place); lamps.uEnds.value = this.ends(place); } this.place = place; this.group.visible = !!place; if (!place) { u.x = 0; return; } const [w, h, p, z] = PLACES[place]; this.u.uPlace.value.set(w, h, p, z); u.set(place, h, p, bright); }
  // no more than the photographs show: how far up a picture may see, a metre ahead. a: how wide it is for its height
  most(place, a) { return place === RUN ? 99 : this.pictures.tall ? Math.min(.79, .39 / a) : Math.min(.395, .71 / a); }
  // before a picture. tall: how many pixels high it is. u: for a window
  look(cam, tall, u = this.u) { u.uBack.value.multiplyMatrices(cam.matrixWorld, cam.projectionMatrixInverse); u.uEye.value.setFromMatrixPosition(cam.matrixWorld); u.uPix.value = 2 / (cam.projectionMatrix.elements[5] * tall); if (u !== this.u) return; this.walls.material.uniforms.uSeed.value = (this.walls.material.uniforms.uSeed.value + .6180339) % 1; const d = this.deep.children[0].material.uniforms; d.uRange.value.set(cam.near, cam.far); cam.getWorldDirection(d.uAhead.value); }
}
