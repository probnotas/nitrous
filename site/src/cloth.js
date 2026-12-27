// What everybody wears, thread by thread. The light on them is worked out as they move, under the city and in the lab, from three pictures of each:
// the paint alone, which way each spot faces (seams, pleats, stitches and all) and how much light gets into each fold (people/build/film3.py makes them). On top of that comes what only shows from close by: the weave of the cloth and the grain of the leather.
// Leather, helmets, visors and eyes also mirror the place they are in: the rows of tubes, the lamps in the lab's ceiling, the big soft lamp, the red signs.
import * as THREE from 'three';
import { LAMPS, LIGHT, RANGE, lamps } from './light.js';

// Two small pieces of stuff that repeat without a seam, made when the page starts. r, g: which way each spot of a twill leans. b, a: the same for the grain of leather
let stuff = null;
export function weave() {
  if (stuff) return stuff; const n = 256, h = new Float32Array(n * n), g = new Float32Array(n * n), d = new Uint8Array(n * n * 4), rnd = (a, b) => { const s = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return s - Math.floor(s); }, T = 16, C = 18;
  const seeds = Array.from({ length: C * C }, (_, i) => [rnd(i, 1), rnd(i, 2), rnd(i, 3)]), bump = x => .5 + .5 * Math.cos((x - .5) * 2 * Math.PI);
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
    // the twill: every thread goes over two and under two, one further with each row
    const u = x / n * T, v = y / n * T, i = Math.floor(u), j = Math.floor(v), over = ((i + j) & 3) < 2, k = over ? bump(u - i) : bump(v - j); h[y * n + x] = Math.sqrt(k) * (over ? 1 : .82) + .16 * rnd(x, y) + .10 * rnd(i, 7 + (over ? 0 : j));
    // the grain: pebbles, each a little higher or lower, with fine creases between them
    const a = x / n * C, b = y / n * C, p = Math.floor(a), q = Math.floor(b); let one = 9, two = 9, up = 0; for (let r = -1; r <= 1; r++) for (let s = -1; s <= 1; s++) { const c = seeds[((q + r + C) % C) * C + (p + s + C) % C], e = Math.hypot(p + s + c[0] - a, q + r + c[1] - b); if (e < one) { two = one; one = e; up = c[2]; } else if (e < two) two = e; }
    const e = Math.min(1, (two - one) / .34); g[y * n + x] = Math.sqrt(1 - (1 - e) * (1 - e)) * (.75 + .25 * up) + .05 * rnd(x + 9, y); }
  const at = (f, x, y) => f[((y + n) % n) * n + (x + n) % n], put = (v, k) => Math.max(0, Math.min(255, 127.5 + v * k)); for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const o = (y * n + x) * 4; d[o] = put(at(h, x + 1, y) - at(h, x - 1, y), 200); d[o + 1] = put(at(h, x, y + 1) - at(h, x, y - 1), 200); d[o + 2] = put(at(g, x + 1, y) - at(g, x - 1, y), 300); d[o + 3] = put(at(g, x, y + 1) - at(g, x, y - 1), 300); }
  stuff = new THREE.DataTexture(d, n, n); stuff.wrapS = stuff.wrapT = THREE.RepeatWrapping; stuff.generateMipmaps = true; stuff.minFilter = THREE.LinearMipmapLinearFilter; stuff.magFilter = THREE.LinearFilter; stuff.anisotropy = 4; stuff.needsUpdate = true; return stuff; }

// What something shiny mirrors when it looks along r from p. soft: how rough it is, as how far it looks around itself (0: like glass)
export const SEEN = `
// how much of a long lamp shows, that hangs at \`to\` and is \`wide\`, for a look along d. s: how far away, b: how wide the look has become by then
float bar(vec2 to, vec2 d, float soft, float wide, out float s, out float b){ float dd=max(dot(d,d),1e-5); s=dot(to,d)/dd; b=1.; if(s<=0.) return 0.; float e=abs(to.x*d.y-to.y*d.x)*inversesqrt(dd); b=sqrt(soft*soft*s*s+wide*wide*.16); return wide/(b*2.5066)*exp(-.5*e*e/(b*b)); }
float edge(vec2 q, vec2 size, float b){ vec2 a=smoothstep(vec2(b),vec2(-b),abs(q)-size); return a.x*a.y; }
vec3 seen(vec3 p, vec3 r, float soft){
  const vec3 COOL=vec3(1.,.985,.925), RED=vec3(1.,.040,.022); vec3 c=vec3(0.); float s, b;
  if(uUnder.x<=0.){   // the lab: white walls and floor, as bright as the lamps make them, and the lamps in the ceiling
    c=(uLamp[0]+uLamp[1]+uLamp[2]+uLamp[3])*vec3(.0833)*mix(.46,.60,smoothstep(-.3,.4,r.y));
    if(r.y>.03){ s=min((4.1-p.y)/r.y,14.); b=soft*s*.8+.03; vec2 q=p.xz+r.xz*s; vec3 a=smoothstep(vec3(b),vec3(-b),abs(q.x-LX)-LW), l=vec3(0.); for(int i=0;i<4;i++) l+=uLamp[i]*(a*smoothstep(b,-b,abs(q.y-LZ[i])-LD[i])); c+=l*2.6*smoothstep(.03,.25,r.y); }
  } else if(uUnder.x<1.5){
    float v=bar(vec2(LINE_Y-p.y,LINE_Z-p.z),r.yz,soft,.030,s,b), x=p.x+r.x*s; c+=COOL*38.*uUnder.w*v*smoothstep(-b,b,x+5.2)*smoothstep(-b,b,10.4-x);
    v=bar(vec2(LINE_Y-p.y,FRONT_Z-p.z),r.yz,soft,.030,s,b); x=p.x+r.x*s; c+=COOL*38.*uUnder.w*v*smoothstep(-b,b,x+5.2)*smoothstep(-b,b,10.4-x);
    if(r.z<0.){ s=(-8.06-p.z)/r.z; b=soft*s+.02; vec2 q=p.xy+r.xy*s; c+=RED*.62*edge(q-vec2(0.,2.40),vec2(3.,.42),b)+vec3(.085,.088,.080)*smoothstep(-b,b,q.y)*smoothstep(3.6,1.2,q.y); }
    else c+=vec3(.010,.011,.012)+vec3(1.,.72,.44)*uTrainOn*.9*edge(vec2(0.,p.y+r.y*(-1.75-p.z)/r.z-1.48),vec2(1.,.50),soft*2.5+.03);
  } else {
    float P=uUnder.z, hall=uUnder.x<2.5?1.:0., H=uUnder.y-.064, t=(H-p.y)/max(r.y,.04), k0=floor((p.z+r.z*t)/P+.5), sum=0.;
    for(int i=-1;i<=1;i++){ float k=k0+float(i); vec2 e=ends(k); float v=bar(vec2(H-p.y,k*P-p.z),r.yz,soft,.068,s,b), x=p.x+r.x*s; sum+=v*smoothstep(-b,b,x-e.x)*smoothstep(-b,b,e.y-x); }
    c+=COOL*(21.+3.*(1.-hall))*uUnder.w*sum*exp(-t*.03);
    // the walls, and the lit red boxes on them
    float side=r.x<0.?-1.:1., w=(side*(hall>.5?5.6:3.3)-p.x)/(abs(r.x)<.001?side*.001:r.x), y=p.y+r.y*w, z=p.z+r.z*w; b=soft*w+.03; float in_=smoothstep(-b,b,y)*smoothstep(-b,b,H-y);
    c+=in_*mix(vec3(.10,.010,.008),vec3(.055,.058,.056),hall)*uUnder.w; if(hall>.5) c+=in_*RED*.62*edge(vec2(mod(z+(side<0.?5.6:.6)+5.,10.)-5.,y-1.44),vec2(.75,.86),b);
    if(uDoor.y>0.&&r.z<0.){ s=(uDoor.x-p.z)/r.z; b=soft*s+.02; vec2 q=p.xy+r.xy*s; c+=vec3(.95,.98,1.)*uDoor.y*3.4*edge(q-vec2(0.,uUnder.y*.5),vec2(3.3,uUnder.y*.5),b); }
    if(r.y<0.) c+=vec3(.012,.012,.011)*smoothstep(0.,-.3,r.y);
  }
  // the big soft lamp: a white square
  if(uKeyAt.w>0.){ vec3 k=uKeyAt.xyz-p; float far=length(k); k/=far; float f=dot(r,k); if(f>.05){ vec3 e=(r/f-k)*far, h=normalize(vec3(k.z,0.,-k.x)); c+=uKeyTint*uKeyAt.w*2.6*edge(vec2(dot(e,h),dot(e,cross(k,h))),vec2(.72,.42),soft*far+.03); } }
  return c; }
// the two directions in which a picture runs over whatever wears it, as it is now
void along(vec3 p, vec2 uv, vec3 n, out vec3 T, out vec3 B){ vec3 a=dFdx(p), b=dFdy(p); vec2 u=dFdx(uv), v=dFdy(uv); float s=sign(u.x*v.y-v.x*u.y); T=(a*v.y-b*u.y)*s; B=(b*u.x-a*v.x)*s; T=normalize(T-n*dot(n,T)+1e-9); B=normalize(B-n*dot(n,B)+1e-9); }
`;

// What their own arms, legs and head keep away from a spot, 0 to 1. x: of the light that comes from everywhere, y: from above, z: from the big soft lamp, whose shadow has a soft edge.
// It changes so slowly over a body that it is enough to know it for every point of the shape (body.js), instead of for every dot of the picture. uLimb, uEnd: where their arms, legs, head and body are, as thick lines
export const HIDDEN = `
uniform vec4 uLimb[LIMBS]; uniform vec3 uEnd[LIMBS]; uniform vec4 uKeyAt; uniform float uUp;
vec3 hidden(vec3 p, vec3 n){
  vec3 free=vec3(1.), l=normalize(uKeyAt.xyz-p);
  for(int i=0;i<LIMBS;i++){ vec3 a=uLimb[i].xyz-p, ab=uEnd[i]; vec3 d=a+ab*clamp(-dot(a,ab)/max(dot(ab,ab),1e-5),0.,1.); float far=max(length(d),.001), r=uLimb[i].w/max(far,uLimb[i].w*.8), c=dot(n,d)/far; d/=far; float o=max(c+.05,0.)*r*r; free.x*=1.-.80*min(o,1.); free.y*=1.-min(o*1.25,.92)*smoothstep(-.25,.55,d.y);
    float lo=1.-.5*(r+.24)*(r+.24), hi=1.-.5*max(r-.24,0.)*max(r-.24,0.); free.z*=1.-.94*smoothstep(lo,hi,dot(d,l))*smoothstep(-.10,.15,c); }
  return free; }
`.replaceAll('LIMBS', '10');

// The suit. uPaint, uRelief, uFold: the three pictures
export const SUIT = `
uniform sampler2D uPaint,uRelief,uFold,uWeave; uniform float uPlastic,uUp; varying mat3 vTurn; varying float vTall; varying vec3 vFree;   // uFold: how much light gets into the folds, and in green for the crew what is cloth. uPlastic: 1 for the crew, who wear a helmet instead of a mask. vFree: what their own limbs leave of the light (HIDDEN). vTall: how high up on them this is, standing straight. uUp: -1 for their reflection in the floor, which hangs upside down but is lit like they are
${SEEN}
// The light in the lab, lamp by lamp. They are big, so nothing they light ends in a hard line. What the white floor and walls hand on comes from everywhere. The table keeps some of it off his legs
vec3 lablight(vec3 p, vec3 n, vec3 free){
  vec3 straight=vec3(0.), round_=vec3(0.), dx=mix(LX,clamp(vec3(p.x),LX-LW,LX+LW),.5)-p.x; float dy=max(4.1-p.y,.4); vec3 flat2=dx*dx+dy*dy, to=dx*n.x+dy*n.y; vec4 dz=mix(LZ,clamp(vec4(p.z),LZ-LD,LZ+LD),.5)-p.z;
  for(int r=0;r<4;r++){ vec3 d2=flat2+dz[r]*dz[r], k=inversesqrt(d2); straight+=uLamp[r]*(SIZE*dy*k*max((to+dz[r]*n.z)*k*.88+.12,0.)/d2); round_+=uLamp[r]*(SIZE/(d2+9.)); }
  float under=smoothstep(.98,.80,p.y)*smoothstep(-1.05,-.45,p.z)*smoothstep(.60,.35,p.z)*smoothstep(.95,.5,abs(p.x+.02));
  return straight*(.50*free.y*(1.-.45*under))+round_*(.43*free.x*(1.-.12*under)*(1.-.10*n.y))+softbox(p,n)*free.z*(1.-.55*under)+(uShow>0.?keylight(p,n)*free.x:vec3(0.)); }
vec3 citylight(vec3 p, vec3 n, vec3 free){ vec3 up=tubeLight(p,n), key=softbox(p,n); return up*mix(1.,free.y,.85)+key*free.z+max(underlight(p,n)-up-key,0.)*free.x; }
vec3 worn(vec2 uv, vec3 p, vec3 tint){
  vec3 on=vec3(1.,uUp,1.), v, paint=texture2D(uPaint,uv).rgb, n=normalize(vTurn*(texture2D(uRelief,uv).xyz*2.-1.))*on, round_=normalize(vFace)*on; p*=on; v=normalize(cameraPosition*on-p); vec3 T, B, flat_=normalize(cross(dFdx(p),dFdy(p))+1e-12); vec2 deep=texture2D(uFold,uv).rg; float fold=deep.r*1.15;
  n=normalize(mix(round_,n,smoothstep(.1,.45,dot(n,round_)))); flat_*=sign(dot(flat_,v)); n-=2.*min(dot(n,flat_),0.)*flat_; n=normalize(n+flat_*max(.02-dot(n,flat_),0.)); along(p,uv,n,T,B);
  // what it is made of
  float lo=min(paint.r,min(paint.g,paint.b)), hi=max(paint.r,max(paint.g,paint.b)), white=smoothstep(.22,.55,lo), head=smoothstep(.45,.75,vHead), boot=smoothstep(.13,.09,vTall), up=smoothstep(.80,.92,vTall), skin=step(1.35,paint.r/max(paint.b,.002))*step(hi,.42);
  float leather=max(max(head,boot),up)*(1.-uPlastic), plastic=uPlastic*(1.-smoothstep(.35,.65,deep.g))*max(head*white,boot*.6);
  // it has been worn: a little grey at the hems and wherever it rubs, in patches
  vec4 big=texture2D(uWeave,uv*2.7,2.)*2.-1.; float worn_=dot(big,vec4(.35,.35,.5,.5)); paint*=tint*(1.-white*(.03+.08*smoothstep(.5,.0,vTall)*(1.-boot)+.03*worn_)); paint*=mix(vec3(1.),vec3(.985,1.,1.005),white*uPlastic);
  vec4 w=texture2D(uWeave,uv*mix(92.,46.,leather))*2.-1.; vec2 e=(w.xy*.34*(1.-leather)+w.zw*.30*leather)*white*(1.-plastic); n=normalize(n-T*e.x-B*e.y);
  float open=clamp(dot(n,v),0.,1.), soft=mix(mix(.62,.34,leather),.085,plastic)*(1.+.45*worn_), f=mix(.022,.045,max(leather,plastic)); f+=(1.-f)*pow(1.-open,5.)*mix(.10,.55,max(leather*.5,plastic));
  // no light gets behind the mask
  float hole=head*skin*(1.-uPlastic); vec3 free=vFree, light=(uUnder.x>0.?citylight(p,n,free):lablight(p,n,free))*fold; vec3 c=paint*light*(1.-.90*hole);
  // cloth has a fuzz that catches the light at its edges
  c+=white*(1.-plastic)*light*pow(1.-open,3.)*.16;
  c+=seen(p,reflect(-v,n),soft)*f*fold*fold*free.x*(1.-.8*hole);
  return c; }
`;

// The crew's visors: a thin amber sheet. First it takes the blue out of what is behind it, then it mirrors what is in front of it, with the scratches of a long time in use. fade: 0 to 1
export function visor() {
  const u = { uFade: { value: 1 }, uWeave: { value: weave() } }, vertex = '#include <common>\n#include <skinning_pars_vertex>\nvarying vec3 vAt,vFace; varying vec2 vOn; void main(){\n#include <beginnormal_vertex>\n#include <skinbase_vertex>\n#include <skinnormal_vertex>\n#include <begin_vertex>\n#include <skinning_vertex>\nvec4 at=modelMatrix*vec4(transformed,1.); vAt=at.xyz; vFace=mat3(modelMatrix)*objectNormal; vOn=vec2(atan(position.x,position.z+.02)*.12,position.y); gl_Position=projectionMatrix*viewMatrix*at; }';
  const make = (body, o) => new THREE.ShaderMaterial({ uniforms: { ...lamps, ...u }, vertexShader: vertex, fragmentShader: `varying vec3 vAt,vFace; varying vec2 vOn; uniform float uFade; uniform sampler2D uWeave; ${LIGHT}${LAMPS}${SEEN}
    void main(){ vec3 v=normalize(cameraPosition-vAt), n=normalize(vFace); n*=sign(dot(n,v)); float open=max(dot(n,v),.05); vec4 dirt=texture2D(uWeave,vOn*3.1,1.5)*2.-1.; float mist=clamp(.5+dirt.b*1.4+dirt.a*.9,0.,1.); ${body} }`, side: THREE.DoubleSide, transparent: true, depthWrite: false, toneMapped: false, forceSinglePass: true, blending: THREE.CustomBlending, ...o });
  const tint = make('vec3 c=pow(vec3(.93,.72,.46),vec3(min(1./open,2.4)*(.72+.25*mist))); c=uUnder.x>0.?sqrt(c):toSee(c); gl_FragColor=vec4(mix(vec3(1.),c,uFade),1.);', { blendSrc: THREE.DstColorFactor, blendDst: THREE.ZeroFactor });
  const shine = make(`vec3 r=reflect(-v,n), c; float f=.045+.90*pow(1.-open,5.), cut=smoothstep(.35,.8,texture2D(uWeave,vec2(vOn.x*3.+vOn.y*9.,vOn.y*.7+vOn.x*.4)).r); f*=1.75;
    c=seen(vAt,r,.010)*(1.-.45*mist)+seen(vAt,r,.16)*(.45*mist+.5*cut);
    c=c*f+vec3(1.,.60,.24)*(uUnder.x>0.?underlight(vAt,n):lamplight(vAt,n)*.75)*(.020+.050*mist); c=uUnder.x>0.?squeeze(c):toSee(min(c,1.)); float a=dot(c,vec3(.3333)); gl_FragColor=vec4(c*uFade,a/(a+.42)*uFade);`, { blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor });
  return { tint, shine, get opacity() { return u.uFade.value; }, set opacity(v) { u.uFade.value = v; } }; }
