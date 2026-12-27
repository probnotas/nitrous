// Liquid glass: panes that bend, frost and light up whatever the room shows behind them, live.
// The look and its numbers (bend, bezel, frost, tone, rim light, squircle corners, shadow) follow the "Apple Tahoe Liquid Glass Button" by jahed on 21st.dev. That one bends the page with an SVG filter,
// which only Chromium can do. This one is drawn along with the room, so it is the same in every browser and can stand in the room as well. The words and buttons on it are ordinary page elements on top.
import * as THREE from 'three';

const vert = 'uniform vec4 O,X,Y; uniform vec2 uSize; varying vec2 p; void main(){ p=mix(vec2(-56.),uSize+56.,uv); gl_Position=O+X*p.x+Y*p.y; }';
const frag = `
uniform sampler2D uBehind; uniform vec4 O,X,Y,uCut; uniform vec2 uSize,uLight; uniform float uRound,uBezel,uBend,uSplit,uGrain,uShow,uTop,uDeep,uFrost,uNear,uNight,uCalm; uniform vec3 uRim; varying vec2 p;
#ifdef COVER
uniform sampler2D uPic; uniform vec4 uPicAt,uPicCut,uBarAt; uniform vec2 uPicRound; uniform float uPicGrain; uniform vec3 uPicLit;
// the spot of the cover that lies under p, pulled aside by v. uPicCut: which part of the cover shows (x, y from the top, width, height)
#define UNDER(v) vec2(0.,1.)+vec2(1.,-1.)*(uPicCut.xy+(p-(v)-uPicAt.xy)/uPicAt.zw*uPicCut.zw)
#endif
#define sat(x) clamp(x,0.,1.)
// how far q is from the edge of a box with squircle corners (inside is less than 0), and which way is out
float shape(vec2 q, vec2 h, float r, out vec2 n){
  float s=clamp(min(h.x,h.y)/r-1.,0.,.8125), e=r*(1.+s), k=-1./log2(1.-.292893/(1.+s)); vec2 a=abs(q)-(h-e), o=vec2(q.x<0.?-1.:1.,q.y<0.?-1.:1.);
  if(min(a.x,a.y)<=0.){ n=a.x>a.y?vec2(o.x,0.):vec2(0.,o.y); return max(a.x,a.y)-e; }
  float f=pow(pow(a.x,k)+pow(a.y,k),1./k); vec2 g=pow(a/f,vec2(k-1.)); float l=length(g); n=g/l*o; return (f-e)/l; }
// a smooth look at one of the smaller copies of a picture. blur: how soft, in its own pixels
vec3 soft(sampler2D t, vec2 u, float blur){
  float l=floor(max(log2(max(blur,.01)/.645)+.5,0.)); vec2 s=vec2(textureSize(t,int(l))), c=u*s-.5, i=floor(c), f=c-i, g=1.-f;
  vec2 w0=g*g*g/6., w1=(4.-6.*f*f+3.*f*f*f)/6., w3=f*f*f/6., w2=1.-w0-w1-w3, a=w0+w1, b=w2+w3, A=(i-.5+w1/a)/s, B=(i+1.5+w3/b)/s;
  return a.y*(a.x*textureLod(t,A,l).rgb+b.x*textureLod(t,vec2(B.x,A.y),l).rgb)+b.y*(a.x*textureLod(t,vec2(A.x,B.y),l).rgb+b.x*textureLod(t,B,l).rgb); }
vec2 screen(vec2 q){ vec4 c=O+X*q.x+Y*q.y; return clamp((c.xy/c.w*.5+.5-uCut.xy)/uCut.zw,.002,.998); }
// frosted glass: a fine blur with a wide one shining through, then its own tone. The wide one only lightens
vec3 tone(vec3 frost, vec3 fill){ vec3 v=mix(frost,max(frost,fill),.34); v=.8*(.36+.67*v-.1113*v*v)+.2*v; return mix(vec3(dot(v,vec3(.2126,.7152,.0722))),v,1.1031); }
// with the lamps down it is smoked glass: never brighter than white words on it can stand
vec3 smoked(vec3 v){ vec3 s=max(mix(vec3(dot(v,vec3(.2126,.7152,.0722))),v,1.35),0.); float m=max(max(s.r,s.g),max(s.b,.001)); return .035+.27*mix(1.-exp(-1.25*s),s/m*(1.-exp(-1.25*m)),.8); }
float facing(float a, float c){ return pow(sat((abs(a)-c)/(1.-c)),1.25); }
// the light along the rim: bright where it faces up or down, a thin shade at the sides, and the thickness of the pane itself. uLight turns it a little, with the pointer and his nods
vec3 rim(vec3 col, float d, vec2 n, float edge, float deep){
  float t=.30+uLight.x*.8; vec2 m=mat2(cos(t),sin(t),-sin(t),cos(t))*n; float body=sat(.5-d), line=sat(d+1.6)*sat(.5-d), s=facing(m.y,.4713)*line; s/=1.+.5*(1.-s);
  float glow=sat(s+facing(m.y,.7634)*.26*pow(1.-sat(-d/7.),2.)*body), side=sat((abs(m.x)-.5570)/.4430)*sat(d+1.)*sat(.5-d)*.48;
  col*=1.-deep*edge*edge*(.55+.45*n.y); col+=deep*.55*pow(edge,3.)*max(-n.y,0.);
  return mix(col*(1.-side),mix(vec3(1.),uRim,uNight),glow); }
float shadow(vec2 q, vec2 h, float r, float s){ vec2 n; float d=shape(q,h,r,n); return 1.-smoothstep(-1.6*s,2.*s,d); }
void main(){
  vec2 h=uSize*.5, q=p-h, n; float d=shape(q,h,uRound,n), body=sat(.5-d/max(fwidth(d),1e-3)), depth=sat(-d/uBezel), edge=1.-sqrt((2.-depth)*depth), fall=1.;
  if(uTop<1e4) fall=sat(uTop-p.y+.5);                                                  // the part that is still below the desk
  float dark=.10*shadow(q-vec2(0.,2.),h,uRound,4.)+.16*shadow(q-vec2(0.,8.),h-6.,uRound,12.); dark*=1.-body;
  if(body*uShow<.002){ gl_FragColor=vec4(0.,0.,0.,dark*uShow*fall); return; }
  vec2 pull=n*edge*uBend; vec3 frost; float fine=mix(uFrost,.8,sat(edge*2.2))*uGrain;                 // frosted in the middle, clear where it curves
  if(edge*uSplit>.004){ frost=vec3(soft(uBehind,screen(p-pull*(1.+uSplit)),fine).r,soft(uBehind,screen(p-pull),fine).g,soft(uBehind,screen(p-pull*(1.-uSplit)),fine).b); }
  else frost=soft(uBehind,screen(p-pull),fine);
  vec3 wide=soft(uBehind,screen(p-pull),15.*uGrain);
  if(uCalm>0.&&uNight<1.){ vec3 far=soft(uBehind,screen(p-pull),80.*uGrain); float k=uCalm*(1.-edge); frost=mix(frost,max(frost,far),k); wide=mix(wide,max(wide,far),k); }   // dark things behind the pane stay faint, so words on it read well
  vec3 col=mix(tone(frost,wide),frost,.45*sat(edge*1.6)); if(uNight>0.) col=mix(col,mix(smoked(mix(mix(frost,wide,.5),soft(uBehind,screen(p-pull),70.*uGrain),.7)),frost*.8,.55*sat(edge*1.4)),uNight);
  // the curved edge is a mirror as well: it shows what stands right next to the pane, such as the purple of the synth
  if(uNear>0.&&edge>.02){ vec3 next=soft(uBehind,screen(p+n*(uNear*.35+uNear*1.15*sqrt(depth))),2.6*uGrain); col=mix(col,next,.62*pow(edge,.8)); }
  // and the lamps in the ceiling lie on it, faintly
  { vec2 g=p/uSize.y+uLight*vec2(.22,.5); float t=g.x*.94-g.y*.55; col+=.075*(smoothstep(.98,1.10,t)-smoothstep(1.40,1.44,t)+.55*(smoothstep(1.52,1.55,t)-smoothstep(1.66,1.72,t)))*(1.-.5*sat(p.y/uSize.y))*sat(uNear)*(1.-.75*uNight); }
  col=rim(col,d,n,edge,uDeep);
#ifdef COVER
  { vec2 H=uPicAt.zw*.5, c=p-uPicAt.xy-H, m; float e=shape(c,H,uPicRound.x,m), on=sat(.5-e);
    if(on>0.){ vec3 pic=texture2D(uPic,UNDER(vec2(0.))).rgb;
      vec2 B=uBarAt.zw*.5, b=p-uBarAt.xy-B; float f=shape(b,B,uPicRound.y,m), sit=.10*shadow(b-vec2(0.,1.),B,uPicRound.y,3.)+.13*shadow(b-vec2(0.,5.),B-4.,uPicRound.y,9.); pic*=1.-sit*(1.-sat(.5-f));
      if(f<1.){ float z=sat(-f/min(22.,B.y)), g=1.-sqrt((2.-z)*z); vec2 w=m*g*26.;                                                       // the glass bar bends the cover that lies under it
        vec3 k=vec3(soft(uPic,UNDER(w*1.12),2.6*uPicGrain).r,soft(uPic,UNDER(w),2.6*uPicGrain).g,soft(uPic,UNDER(w*.88),2.6*uPicGrain).b); k=tone(k,soft(uPic,UNDER(w),14.*uPicGrain)); pic=mix(pic,rim(k,f,m,g,.10),sat(.5-f)); }
      col=mix(col,pic*(1.-.10*sat(e+1.2)*sat(.5-e))*mix(vec3(1.),uPicLit,uNight),on); } }
#endif
  float a=body+dark; gl_FragColor=vec4(col*body,a)*uShow*fall; }`;

export class Glass {
  // round: corner radius. bezel: how wide the curved edge is. bend: how far it pulls the picture. split: how much the colours come apart there. deep: how thick it looks. frost: how soft things behind it get. near: how far next to the pane its edge mirrors. calm: how faint dark things behind it get, for a pane with a lot of words on it
  constructor(R, { round = 28, bezel = 26, bend = 34, split = .14, deep = .10, frost = 3.2, near = 0, calm = 0, cover } = {}) {
    const V = (n = 4) => n === 4 ? new THREE.Vector4() : new THREE.Vector2(); this.R = R;
    this.u = { O: { value: V() }, X: { value: V() }, Y: { value: V() }, uCut: { value: V() }, uSize: { value: V(2) }, uLight: { value: V(2) }, uRound: { value: round }, uBezel: { value: bezel }, uBend: { value: bend }, uSplit: { value: split }, uGrain: { value: 1 }, uShow: { value: 1 }, uTop: { value: 1e5 }, uDeep: { value: deep }, uFrost: { value: frost }, uNear: { value: near }, uCalm: { value: calm }, uNight: { value: 0 }, uRim: { value: new THREE.Color(1, 1, 1) }, uBehind: { value: null },
      ...(cover && { uPic: { value: cover }, uPicAt: { value: V() }, uPicCut: { value: new THREE.Vector4(0, 0, 1, 1) }, uBarAt: { value: V() }, uPicRound: { value: V(2) }, uPicGrain: { value: 1 }, uPicLit: { value: new THREE.Color(1, 1, 1) } }) };
    const m = new THREE.ShaderMaterial({ defines: cover ? { COVER: 1 } : {}, uniforms: this.u, vertexShader: vert, fragmentShader: frag, transparent: true, depthTest: false, depthWrite: false, toneMapped: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor });
    this.scene = new THREE.Scene(); const q = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), m); q.frustumCulled = false; this.scene.add(q); this.cam = new THREE.Camera(); this.from = V(2); this.full = V(2);
  }
  // lay the pane flat on the screen, over an element of the page
  over(r) { const { O, X, Y, uSize } = this.u, W = innerWidth, H = innerHeight; O.value.set(2 * r.left / W - 1, 1 - 2 * r.top / H, 0, 1); X.value.set(2 / W, 0, 0, 0); Y.value.set(0, -2 / H, 0, 0); uSize.value.set(r.width, r.height); }
  // draw it over what is on the screen by now
  draw(scale) {
    const { R, u } = this, { O, X, Y, uSize: { value: s } } = u, full = R.getDrawingBufferSize(this.full), W = full.x, H = full.y, pad = (40 + 1.6 * u.uNear.value) * scale; let x0 = W, y0 = H, x1 = 0, y1 = 0;
    for (const [i, j] of [[0, 0], [1, 0], [0, 1], [1, 1]]) { const w = O.value.w + X.value.w * s.x * i + Y.value.w * s.y * j, x = ((O.value.x + X.value.x * s.x * i + Y.value.x * s.y * j) / w * .5 + .5) * W, y = ((O.value.y + X.value.y * s.x * i + Y.value.y * s.y * j) / w * .5 + .5) * H; x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
    if (x1 < 1 || y1 < 1 || x0 > W - 1 || y0 > H - 1) return;
    // copy the piece of the screen behind it, with ever smaller and softer copies of that. The copy only gets a new size when it really has to
    const fit = (a, b, m) => Math.min(m, Math.ceil((b - a + 2 * pad) / 64) * 64), w = fit(x0, x1, W), h = fit(y0, y1, H), t = this.t, was = t?.image;
    if (!t || was.width < w || was.height < h || was.width > w + 256 || was.height > h + 256 || was.width > W || was.height > H) { t?.dispose(); this.t = new THREE.FramebufferTexture(w, h); this.t.generateMipmaps = true; this.t.minFilter = THREE.LinearMipmapLinearFilter; this.t.magFilter = THREE.LinearFilter; u.uBehind.value = this.t; }
    const c = this.t, cw = c.image.width, ch = c.image.height, at = this.from.set(Math.round(Math.max(0, Math.min(W - cw, (x0 + x1 - cw) / 2))), Math.round(Math.max(0, Math.min(H - ch, (y0 + y1 - ch) / 2)))), gl = R.getContext();
    R.copyFramebufferToTexture(c, at); R.state.bindTexture(gl.TEXTURE_2D, R.properties.get(c).__webglTexture); gl.generateMipmap(gl.TEXTURE_2D); R.state.unbindTexture();
    u.uCut.value.set(at.x / W, at.y / H, cw / W, ch / H); u.uGrain.value = scale; const auto = R.autoClear; R.autoClear = false; R.render(this.scene, this.cam); R.autoClear = auto;
  }
}
