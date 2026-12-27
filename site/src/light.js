// The lamps in the ceiling, and what they do to everything in the room. The room, the people and the synth are pictures with their light already in them. Here that light is shared out again among the twelve
// lamps that made it: each lamp can have its own colour and strength, and every spot changes by as much as that lamp lights it. With all lamps white, everything looks exactly like its picture.
// show.js decides what the lamps do. Whoever wants to be lit by them puts LIGHT in a shader, adds `lamps` to its uniforms and calls showlit().
import * as THREE from 'three';
import { TABLE } from './tall.js';
// three lamps next to each other, four rows from the back wall to the front: where each begins and ends (scripts of the Blender room, shell.py)
export const ACROSS = [[-3.063, -2.194], [-.889, .713], [2.065, 2.935]], ALONG = [[-7.22, -4.35], [-3.55, -.75], [.1, 2.9], [3.7, 6.5]], mid = a => (a[0] + a[1]) / 2;
const HIGH = 4.1, half = a => (a[1] - a[0]) / 2, n = x => x.toFixed(4), v3 = a => `vec3(${a.map(n)})`;
export const ROWS = ALONG.length, COLUMNS = ACROSS.length;
// The light that hangs in the air, on a coarse grid of the whole room. What each lamp gives to each place never changes, so once a frame only the lamps' colours have to be put in. That is far less work than asking every lamp for every pixel
const GRID = [16, 9, 22], LOW = [-4.7, 0, -7.4], SPAN = [9.2, HIGH, 14.6], CELLS = GRID[0] * GRID[1] * GRID[2], STRONG = ACROSS.map(half).map(w => w * half(ALONG[1]) * 4);
const field = new Float32Array(CELLS * ROWS * COLUMNS), inAir = new THREE.Data3DTexture(new Uint16Array(CELLS * 4), ...GRID); inAir.type = THREE.HalfFloatType; inAir.minFilter = inAir.magFilter = THREE.LinearFilter;
export const airAt = (x, y, z, r, c) => { const dx = mid(ACROSS[c]) - x, dy = Math.max(HIGH - y, .05), dz = Math.max(Math.abs(mid(ALONG[r]) - z) - half(ALONG[r]) * .8, 0), d = dx * dx + dy * dy + dz * dz; return STRONG[c] * dy * dy / (d * d + .6); };
for (let k = 0, i = 0; k < GRID[2]; k++) for (let j = 0; j < GRID[1]; j++) for (let h = 0; h < GRID[0]; h++) { const [x, y, z] = [h, j, k].map((v, a) => LOW[a] + (v + .5) / GRID[a] * SPAN[a]); for (let r = 0; r < ROWS; r++) for (let c = 0; c < COLUMNS; c++) field[i++] = airAt(x, y, z, r, c); }
// Every second layer of it in one picture and the others in the next: nobody sees a sixtieth of a second in the air, and it is half the work. After a while without any it is filled all at once.
// The numbers get packed right here, as halves of the usual size. None of them is negative, tiny or huge, so there is nothing else to look out for
let turn = 0, stale = true; const LAYER = GRID[0] * GRID[1], num = new Float32Array(3), raw = new Uint32Array(num.buffer), C = new Float32Array(ROWS * COLUMNS * 3);
export function fillAir() { if (lamps.uHaze.value <= 0 || lamps.uShow.value <= 0) { stale = true; return; } const out = inAir.image.data, n_ = ROWS * COLUMNS, step = stale ? 1 : 2; lamps.uLamp.value.forEach((m, r) => C.set(m.elements, r * COLUMNS * 3));
  for (let z = stale ? 0 : turn; z < GRID[2]; z += step) for (let i = z * LAYER, k = i * n_, o = i * 4, end = i + LAYER; i < end; i++, o += 4) { let r = 7e-5, g = 7e-5, b = 7e-5; for (let l = 0; l < n_ * 3; l += 3) { const w = field[k++]; r += w * C[l]; g += w * C[l + 1]; b += w * C[l + 2]; }
    num[0] = r; num[1] = g; num[2] = b; out[o] = raw[0] - 0x38000000 >>> 13; out[o + 1] = raw[1] - 0x38000000 >>> 13; out[o + 2] = raw[2] - 0x38000000 >>> 13; }
  stale = false; turn ^= 1; inAir.needsUpdate = true; }
export const lamps = {
  uAir: { value: inAir },
  uShow: { value: 0 },                                                            // 0: the white room as it is, and none of this costs anything
  uLamp: { value: ALONG.map(() => new THREE.Matrix3().set(1, 1, 1, 1, 1, 1, 1, 1, 1)) },   // one row each. Its columns are the colours of the three lamps
  uKeys: { value: new THREE.Color(0, 0, 0) },                                     // the light that comes out of the synth
  uHaze: { value: 0 },                                                            // how much there is in the air for the light to hang in
  // Under the city, where the opening begins (under.js). uUnder: which place it is (0: none of them, everybody is in the lab), how high its tubes hang, how far one row of them is from the next, and how strong they are. uDoor: the white light at the end of the way: where that is, and how strong
  uUnder: { value: new THREE.Vector4(0, 2.9, 2.5, 1) }, uDoor: { value: new THREE.Vector2(-400, 0) },
  uEnds: { value: Array.from({ length: 24 }, () => new THREE.Vector2(-1, 1)) }, uKeyAt: { value: new THREE.Vector4(0, 3, 0, 0) }, uKeyTint: { value: new THREE.Color(1, .955, .90) }, uTrainOn: { value: 0 },   // where each row of tubes begins and ends, the big soft lamp for whoever the picture is about and its colour, and how much of the train is going by
  uTime: { value: 0 }
};
// Under the city a lamp is many times brighter than white. The picture keeps that, squeezed into what a picture can hold, and the lens spreads it out again
export const RANGE = `
vec3 squeeze(vec3 c){ c=max(c,0.); return sqrt(c/(1.+c)); }
vec3 spread(vec3 v){ v=min(v*v,.991); return v/(1.-v); }
`;
export const LIGHT = `${RANGE}
uniform vec4 uUnder; uniform vec2 uDoor;
uniform highp sampler3D uAir; uniform float uShow, uHaze, uTime; uniform mat3 uLamp[${ROWS}]; uniform vec3 uKeys;
const vec3 LX=${v3(ACROSS.map(mid))}, LW=${v3(ACROSS.map(half))}, SIZE=${v3(ACROSS.map(half).map(w => w * half(ALONG[1]) * 4))}, SYNTH=vec3(-.03,${n(.87 + TABLE)},.03);
const vec4 LZ=vec4(${ALONG.map(a => n(mid(a)))}), LD=vec4(${ALONG.map(a => n(half(a)))});
vec3 toLight(vec3 c){ return mix(c/12.92,pow((max(c,0.)+.055)/1.055,vec3(2.4)),step(.04045,c)); }
vec3 toSee(vec3 c){ return mix(c*12.92,1.055*pow(max(c,1e-5),vec3(1./2.4))-.055,step(.0031308,c)); }
vec3 gentle(vec3 c){ if(uUnder.x>0.) return toLight(squeeze(c)); float m=max(c.r,max(c.g,c.b)); if(m<=.72) return c; float t=.72+.28*(1.-exp(-(m-.72)/.28)); c*=t/m; return mix(c,vec3(t),smoothstep(.9,3.,m)*.55); }   // what gets too bright rolls off, and turns whiter
// the colour of the light that falls on a spot p that faces n, compared with the white light it had
vec3 lamplight(vec3 p, vec3 n){
  vec3 sum=vec3(0.), dx=mix(LX,clamp(vec3(p.x),LX-LW,LX+LW),.5)-p.x; float all=0., dy=max(${n(HIGH)}-p.y,.02), up2=dy*dy; vec3 flat2=dx*dx+up2, to=(dx*n.x+dy*n.y)*.9; vec4 dz=mix(LZ,clamp(vec4(p.z),LZ-LD,LZ+LD),.5)-p.z;
  for(int r=0;r<${ROWS};r++){ vec3 d2=flat2+dz[r]*dz[r], k=inversesqrt(d2), cone=up2*k*k, near=d2+.7, far=d2+9.;
    // straight from the lamp, w/near, and what the white walls hand on, .018/far. As one fraction, because divisions are what costs here
    vec3 w=SIZE*(cone*cone*max((to+dz[r]*n.z*.9)*k+.1,0.)*far+.018*near)/(near*far); sum+=uLamp[r]*w; all+=w.x+w.y+w.z; }
  return sum/all; }
// the synth throws its own light on his hands, on the desk and up at him. The desk keeps it off the floor
vec3 keylight(vec3 p, vec3 n){
  vec3 d=SYNTH-p; float r2=dot(d,d), open=1.; d*=inversesqrt(r2);
  if(p.y<${n(.765 + TABLE)}){ vec2 q=abs(p.xz+(SYNTH.xz-p.xz)*(${n(.77 + TABLE)}-p.y)/(SYNTH.y-p.y)-vec2(-.025,.033))-vec2(.575,.397); open=smoothstep(-.02,.10,max(q.x,q.y)); }
  vec3 k=uKeys*open*max(dot(n,d)*.72+.28,0.)/(r2+.028);
  return k; }
// light hanging in the air between the eye and p. A few looks along the way, each pixel at slightly different spots
vec3 air(vec3 c, vec3 p, float grain){
  if(uHaze<=0.) return c; vec3 way=p-cameraPosition, sum=vec3(0.), m=cameraPosition+way*.55; float far=length(way), step_=far/3.;
  for(int i=0;i<3;i++) sum+=textureLod(uAir,(cameraPosition+way*((float(i)+grain)/3.)-${v3(LOW)})/${v3(SPAN)},0.).rgb;
  sum*=.75+.25*sin(m.x*1.7+uTime*.21+2.*sin(m.z*.9-uTime*.13))*sin(m.y*2.3-uTime*.17+m.z);
  // the synth's own glow, all along the way at once
  vec3 d=SYNTH-cameraPosition, u=way/far; float b=dot(d,u), h=sqrt(max(dot(d,d)-b*b,0.)+.05); sum+=uKeys*.55*(atan((far-b)/h)+atan(b/h))/(h*step_);
  float thick=1.-exp(-uHaze*far*.35); return c*(1.-thick*.8)+sum*(uHaze*step_*.050); }
// Under the city: rows of tubes across the way. Whoever walks there goes from light to dark and into the light again. The numbers are those of the lamps in opening/, so that everybody is lit as the place around them is
uniform vec2 uEnds[24]; uniform vec4 uKeyAt; uniform vec3 uKeyTint; uniform float uTrainOn; const float LINE_Y=2.98, LINE_Z=-7.5, FRONT_Z=-4.75;
float rnd(float n){ return fract(sin(n*127.1)*43758.5453); }
vec2 ends(float k){ return uUnder.x<1.5?vec2(-5.2,10.4):uEnds[int(clamp(uUnder.x<2.5?k+19.:mod(k,3.),0.,23.))]; }   // where a row begins and where it ends
// all the light that a long lamp throws on a spot that faces n: every piece of it, summed up exactly. ab: where it begins and ends, d: how high it hangs over the spot and how far along the way, all of that from the spot. down: how far away the lamp is, straight ahead of it
float line(vec2 ab, vec2 d, vec3 n, float down){ float D2=dot(d,d)+.0009, D=sqrt(D2); vec2 r=D2+ab*ab, s=ab/(2.*D2*r)+atan(ab/D)/(2.*D2*D); return max(max(down,0.)*((n.y*d.x+n.z*d.y)*(s.y-s.x)+n.x*.5*(1./r.x-1./r.y)),0.); }
vec3 tubeLight(vec3 p, vec3 n){ const vec3 COOL=vec3(1.,.985,.925);
  if(uUnder.x<1.5){ vec2 d=vec2(LINE_Y-p.y,LINE_Z-p.z), g=vec2(LINE_Y-p.y,FRONT_Z-p.z), e=vec2(2.40-p.y,-8.06-p.z), a=vec2(-5.2,10.4)-p.x; return uUnder.w*COOL*.36*(line(a,d,n,length(d))+line(a,g,n,length(g)))+vec3(1.,.030,.016)*.105*line(vec2(-3.,3.)-p.x,e,n,-e.y); }   // the station has two long lines of them along the platform, one over its edge, and the red sign
  float P=uUnder.z, k0=floor(p.z/P+.5), sum=0., dy=max(uUnder.y-.064-p.y,.05); for(int i=-2;i<=2;i++){ float k=k0+float(i); sum+=line(ends(k)-p.x,vec2(dy,k*P-p.z),n,dy); } return uUnder.w*COOL*.46*sum; }
// the big soft lamp that a film crew would hold up for whoever the picture is about. uKeyAt: where it is, and how strong
vec3 softbox(vec3 p, vec3 n){ vec3 l=uKeyAt.xyz-p; float r2=dot(l,l); return uKeyTint*uKeyAt.w*max((dot(n,l)*inversesqrt(r2)+.22)/1.22,0.)/r2; }
// the lit red boxes on the walls of the hall, one every ten metres on either side. They colour whoever comes past them
vec3 redlight(vec3 p, vec3 n){ if(uUnder.x<1.5||uUnder.x>2.5) return vec3(0.); vec2 z=mod(vec2(p.z+5.6,p.z+.6)+5.,10.)-5., x=vec2(5.6+p.x,5.6-p.x), r2=x*x+z*z+.6; vec2 l=max((vec2(-n.x,n.x)*x-n.z*z+n.y*(1.44-p.y))*inversesqrt(r2)+.15,0.)*x*inversesqrt(r2)/r2; return vec3(1.,.045,.026)*.50*uUnder.w*(l.x+l.y); }
vec3 underlight(vec3 p, vec3 n){ float far=p.z-uDoor.x; return tubeLight(p,n)+softbox(p,n)+redlight(p,n)+(uUnder.x<1.5?vec3(.80,.90,1.)*(.034*max(dot(n,vec3(.50,.16,.85))*.85+.15,0.)):vec3(0.))+vec3(.0105,.0100,.0098)*(1.+.4*n.y)+vec3(.94,.98,1.)*uDoor.y*max(-n.z*.85+.05,0.)*(1.-far/sqrt(far*far+9.)); }
// all the light that falls on a spot, wherever it is
vec3 allLight(vec3 p, vec3 n){ return uUnder.x>0.?underlight(p,n):lamplight(p,n)+keylight(p,n); }
// c: the picture's own colour (as light, not as seen). grain: 0 to 1, different for each pixel
vec3 showlit(vec3 c, vec3 p, vec3 n, float grain){ return gentle(air(c*allLight(p,n),p,grain)); }
float grainOf(vec2 at){ return fract(52.9829189*fract(dot(at,vec2(.06711056,.00583715)))); }
`;
// The lamps themselves, and how the polished floor mirrors them
export const LAMPS = `
vec3 lampAt(vec2 at){ int c=at.x<-1.5?0:at.x<1.4?1:2, r=at.y<-3.95?0:at.y<-.3?1:at.y<3.3?2:3; return uLamp[r][c]; }
vec3 mirrored(vec3 p, vec3 toCam){
  vec3 sum=vec3(0.); vec2 way=-toCam.xz/max(toCam.y,.03); float t=${n(HIGH)}-p.y, soft=.10+.075*t*length(way); vec2 q=p.xz+way*t; vec3 a=smoothstep(vec3(soft),vec3(-soft),abs(q.x-LX)-LW);
  for(int r=0;r<${ROWS};r++) sum+=uLamp[r]*(a*smoothstep(soft,-soft,abs(q.y-LZ[r])-LD[r]));
  float up=clamp(toCam.y,0.,1.); return sum*(.035+.55*pow(1.-up,4.)); }
`;
// What the machines show in the dark: the two meters on the tape machine light up and their needles follow the music, and small lights blink on the rack of modules. All found by eye in the picture of the room
const METER = [-2.0959, 1.2352, -4.148], LEDS = [[-2.6201, 1.1196, -1.4041], [-2.61, 1.1221, -1.5014], [-2.5992, 1.1196, -1.5739], [-2.5853, 1.1234, -1.6629], [-2.5508, 1.1288, -1.8166], [-2.5484, 1.1128, -1.9197], [-2.522, 1.0961, -2.0637], [-2.6036, 1.0627, -1.4006], [-2.5905, 1.0616, -1.4882], [-2.5795, 1.068, -1.5842], [-2.5233, 1.0073, -1.8277], [-2.5137, 1.0161, -1.9176], [-2.5412, 1.01, -1.707]];
export const machines = { uVu: { value: new THREE.Vector2() }, uLed: { value: new Float32Array(LEDS.length) }, uPump: { value: 0 } };
// The two speakers beside him: the middle of each woofer, as the pictures show it, and which way it faces. Their cones move with the bass, a little further than real ones, so that it can be seen from across the room
export const CONES = `
uniform float uPump; const vec3 CONE[2]=vec3[2](vec3(-.8927,.8916,-.8514),vec3(.7835,.8849,-.7518)), OUT[2]=vec3[2](vec3(.5490,0.,.8358),vec3(-.5015,0.,.8652));
float onCone(vec3 p, int i){ vec3 d=p-CONE[i]; float h=dot(d,OUT[i]); return abs(h)<.035?1.-smoothstep(.053,.079,length(d-h*OUT[i])):0.; }
`;
export const MACHINES = `
uniform vec2 uVu; uniform float uLed[${LEDS.length}]; const vec3 LEDS[${LEDS.length}]=vec3[${LEDS.length}](${LEDS.map(v3)});
vec3 glowing(vec3 c, vec3 own, vec3 p){
  vec3 m=p-${v3(METER)};
  if(abs(dot(m,vec3(.68,0.,.73)))<.03&&abs(m.y)<.08&&abs(m.x)<.30){ vec2 q=vec2(dot(m,vec3(.730,0.,-.683)),m.y); float two=step(.089,q.x); q-=two*vec2(.178,.005);
    vec2 e=abs(q)-vec2(.071,.040); float in_=smoothstep(.006,-.004,max(e.x,e.y)), near=exp(-max(max(e.x,e.y),0.)*34.); float a=mix(-.80,.80,two<.5?uVu.x:uVu.y); vec2 d=vec2(sin(a),cos(a)), k=q+vec2(0.,.058);
    float needle=smoothstep(.0052,.0020,abs(k.x*d.y-k.y*d.x))*step(0.,dot(k,d))*smoothstep(.094,.088,length(k)); vec3 warm=vec3(1.,.55,.20); c+=uShow*warm*(in_*(.30+1.15*dot(own,vec3(.333)))*(1.-.92*needle)*(.75+.35*(two<.5?uVu.x:uVu.y))+.10*near*(1.-in_)); }
  if(p.x<-2.35&&abs(p.y-1.06)<.14&&abs(p.z+1.73)<.45) for(int i=0;i<${LEDS.length};i++){ vec3 d=p-LEDS[i]; float r=dot(d,d); c+=uShow*uLed[i]*(i%3==1?vec3(1.,.50,.10):i%5==3?vec3(.45,.75,1.):vec3(1.,.10,.06))*(2.2*exp(-r*42000.)+.22*exp(-r*2600.)); }
  return c; }
`;
// for materials that three.js lights itself (what the crew carries): one light for all of them, as bright as the lamps are together
export function overall(out) { out.setRGB(0, 0, 0); for (const m of lamps.uLamp.value) for (let c = 0; c < COLUMNS; c++) { out.r += m.elements[c * 3]; out.g += m.elements[c * 3 + 1]; out.b += m.elements[c * 3 + 2]; } return out.multiplyScalar(1 / (ROWS * COLUMNS)); }
