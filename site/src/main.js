import * as THREE from 'three';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {loadRoom,eye,wide} from './room.js';
import {loadPeople} from './people.js';
import {loadSynth} from './synth.js';
import {loadGear} from './gear.js';
import {Glass} from './glass.js';
import {album,songs,Deck} from './songs.js';
import {clips} from './clips.js';
import {softShadows} from './shadow.js';
import {Show} from './show.js';
import {lamps} from './light.js';
import {TABLE} from './tall.js';
import {Gas} from './gas.js';
import {Pace,GOOD} from './pace.js';
import {Intro} from './intro.js';
import {Lens} from './lens.js';
import {loadUnder} from './under.js';
import {Score} from './score.js';
import config from './config.json';
const $=i=>document.getElementById(i), still=matchMedia('(prefers-reduced-motion:reduce)').matches;

/* ---------- the player: the pane of glass on the desk, and the dock ---------- */
const GO='M8 4.5v15l12-7.5z',REST='M6.5 4.5h4v15h-4zM13.5 4.5h4v15h-4z',mmss=t=>Math.floor(t/60)+':'+String(Math.floor(t%60)).padStart(2,'0'),deck=new Deck($('own'),()=>paint()),by=s=>album.a+(s.f?' feat. '+s.f:'');
const bit=(tag,text,...in_)=>{const e=document.createElement(tag);if(text)e.textContent=text;e.append(...in_);return e},pill=bit('div');pill.id='on';
const rows=songs.map((s,i)=>{const b=bit('button','',bit('i','',bit('s',String(s.n)),bit('b','',bit('u'),bit('u'),bit('u'))),bit('div','',bit('strong',s.t),...(s.f?[bit('small','feat. '+s.f)]:[])),bit('em',mmss(s.s)));b.className='row';b.onclick=()=>pick(i);return b});
$('list').append(...rows.map(b=>bit('li','',b)));$('list').before(pill);$('apple').href=album.link;$('apple').setAttribute('aria-label','Hear the full songs on Apple Music');
$('list').onkeydown=e=>{const d={ArrowDown:1,ArrowUp:-1}[e.key],i=rows.indexOf(document.activeElement);if(d&&i>=0){e.preventDefault();rows[Math.max(0,Math.min(rows.length-1,i+d))].focus()}};
// a new title rises into its place while the songs go over into each other
const say=(ids,text)=>{for(const i of ids){const e=$(i),had=e.textContent;if(had===text)continue;e.textContent=text;if(had&&!still)e.animate([{opacity:0,transform:'translateY(.55em)',filter:'blur(5px)'},{opacity:1,transform:'none',filter:'blur(0)'}],{duration:520,easing:'cubic-bezier(.2,.8,.2,1)'})}};
function paint(){const s=deck.song,on=deck.playing;$('clips').hidden=s.whole;$('from').hidden=songs.every(s=>s.whole);say(['nt','vt'],s.t);say(['na','va'],deck.failed?"Can't play this one right now":by(s));for(const i of['play','vplay'])$(i).setAttribute('aria-label',on?'Pause':'Play');$('pp').setAttribute('d',on?REST:GO);$('vpp').setAttribute('d',on?REST:GO);$('win').classList.toggle('on',on);
 rows.forEach((b,i)=>i===deck.cur?b.setAttribute('aria-current','true'):b.removeAttribute('aria-current'));place();tell();
 if('mediaSession' in navigator){navigator.mediaSession.playbackState=on?'playing':'paused';if(on)navigator.mediaSession.metadata=new MediaMetadata({title:s.t,artist:by(s),album:'NITROUS',artwork:[{src:new URL('album/nitrous.webp',document.baseURI).href,sizes:'640x640',type:'image/webp'}]})}}
// the pill slides to the song that is on, and the list follows
let shown=-1;function place(){const r=rows[deck.cur],l=$('songs'),t=$('list').offsetTop+r.offsetTop;pill.style.transform=`translateY(${t}px)`;if(shown===deck.cur)return;shown=deck.cur;const top=Math.max(Math.min(l.scrollTop,t-10),t+r.offsetHeight+34-l.clientHeight);l.scrollTo({top,behavior:still||!open?'auto':'smooth'})}
let winding=false;
function tell(){const[t,d]=deck.clock,f=winding?$('seek').value/1000:Math.min(1,t/d);$('t0').textContent=mmss(winding?f*d:t);$('t1').textContent=mmss(d);if(!winding)$('seek').value=f*1000;$('seek').style.setProperty('--at',(11/$('seek').clientWidth*(1-2*f)+f)*100+'%');$('seek').setAttribute('aria-valuetext',mmss(f*d))}
setInterval(()=>{if(open&&!document.hidden)tell()},250);
// open: the player is up. inside: the view through his eyes. Starting a song, or asking for the songs, takes you inside; "Room" steps back out while the music runs on
let open=false,inside=false,hand=null,stands=false,intro=null;   // stands: the 3D room is there and shows the player itself. intro: the opening, see intro.js
function view(o,i,to){const was=open;open=o;inside=i;$('dock').classList.toggle('off',o);$('back').classList.toggle('off',!i);
 if(o&&!was){hand=to??$('vplay');if(!stands)ready()}else if(was&&!o){hand=null;if(!stands)$('win').classList.add('off')}if(!o)back_();tell()}
// once the dock is back the keyboard goes there. A moment later: while it is hidden it can't take it
function back_(){setTimeout(()=>{if(!open&&(document.activeElement===document.body||$('win').contains(document.activeElement)||document.activeElement===$('back')))$('find').focus({preventScroll:true})},90)}
// the player is up: the keyboard goes to it
function ready(){$('win').classList.remove('off');hand?.focus({preventScroll:true});hand=null}
// music starts: go inside, with the player up. Somebody who put it away while inside doesn't get it back by pressing play
const come=()=>view(!inside||open,true),enter=()=>view(true,true,rows[deck.cur]),shut=()=>view(false,inside&&deck.playing),leave=()=>view(false,false),step=()=>inside?open?shut():leave():enter();
const toggle=()=>{deck.toggle();if(deck.playing)come();else if(!open)view(false,false)},pick=i=>{const was=deck.playing;deck.pick(i);if(!was)come()};
$('find').onclick=enter;$('close').onclick=shut;$('back').onclick=leave;$('play').onclick=$('vplay').onclick=toggle;$('prev').onclick=$('vprev').onclick=()=>pick(deck.cur-1);$('next').onclick=$('vnext').onclick=()=>pick(deck.cur+1);
$('seek').oninput=()=>{winding=true;tell()};$('seek').onchange=()=>{winding=false;deck.wind($('seek').value/1000);tell()};
addEventListener('keydown',e=>{if(e.key!=='Escape')return;if(intro?.on)$('out').click();else if(inside)step()});
addEventListener('pointermove',e=>{const b=e.target.closest?.('.ic,.row,#find,#back');if(!b)return;const r=b.getBoundingClientRect();b.style.setProperty('--x',(e.clientX-r.left)/r.width*100+'%');b.style.setProperty('--y',(e.clientY-r.top)/r.height*100+'%')},{passive:true});
if('mediaSession' in navigator)for(const[k,f]of Object.entries({play:toggle,pause:toggle,previoustrack:()=>pick(deck.cur-1),nexttrack:()=>pick(deck.cur+1)}))navigator.mediaSession.setActionHandler(k,f);
paint();

/* ---------- 3D room ---------- */
try{
softShadows();
// with many pages open a browser sometimes has no room for one more 3D picture just then. A moment later it does
let R;for(let i=0;!R;i++)try{R=new THREE.WebGLRenderer({canvas:$('stage')})}catch(e){if(i>7)throw e;await new Promise(r=>setTimeout(r,400+i*200))}
R.setPixelRatio(Math.min(devicePixelRatio,2));R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFShadowMap;R.toneMapping=THREE.NeutralToneMapping;R.toneMappingExposure=1.02;
const scene=new THREE.Scene(),cam=new THREE.PerspectiveCamera(40,1,.05,60);scene.background=new THREE.Color('#eceef0');
scene.environment=new THREE.PMREMGenerator(R).fromScene(new RoomEnvironment(),.04).texture;scene.environmentIntensity=.5;
// bright, soft, from the ceiling panels
const key=new THREE.DirectionalLight('#fff',1.45);key.position.set(-1.2,9,1.2);key.target.position.set(0,0,-2);key.castShadow=true;key.shadow.mapSize.set(2048,2048);Object.assign(key.shadow.camera,{left:-4,right:4,top:4.2,bottom:-4.2,near:1,far:14});key.shadow.radius=7;key.shadow.normalBias=.02;key.shadow.bias=-.0004;const sky=new THREE.HemisphereLight('#fff','#dfe4e8',1.05);key.layers.enable(1);sky.layers.enable(1);scene.add(key,key.target,sky);

const places=still?null:loadUnder(R,import.meta.env.BASE_URL+'under/',innerWidth<innerHeight).catch(e=>{console.error(e);return null});   // the photographs of the opening
let got=[0,0];const bar=(i,v)=>{got[i]=v;$('load').style.setProperty('--in',got[0]*.7+got[1]*.3)};let in_=0;
const [set,people,synth,gear]=await Promise.all([loadRoom(R,v=>bar(0,v)),loadPeople(R,()=>bar(1,++in_/6)).catch(e=>{console.error(e);return null}),loadSynth(R,()=>bar(1,++in_/6)),loadGear(R,()=>bar(1,++in_/6)).catch(e=>{console.error(e);return null})]);scene.add(set.group);
// everybody is in this group; it gives them shadows and a reflection in the floor
const cast=new THREE.Group();cast.name='cast';scene.add(cast,synth.group);if(gear)scene.add(gear.group);if(people)cast.add(people.group);
// Where the music is, for his hands and his head. beats: how many have gone by. swing: a slow count, one every two beats. nods: how his head goes with it, see nods.js. note(i): which of the twelve notes he plays on that sixteenth, or -1. root(bar): the chord's.
// The beat is followed by ear (songs.js); what he plays along to it is his own
let on=0,level=0;const mine={note:i=>i>=0&&(i%4===0||i%4===2&&(i*5>>1)%7<3)?[9,0,2,4,7][((i>>1)*3+(i>>5))%5]:-1,root:bar=>[9,5,0,7][((bar%4)+4)%4]};
function music(dt){const b=deck.listen(dt),s=deck.playing;on+=((s?1:0)-on)*Math.min(1,dt*2.5);level=s?b.level:level*.9;return{on,level,playing:s,ear:deck.ear,bpm:120/b.every,swing:b.swing,beats:b.beats,nods:deck.nods,...mine}}

// What the camera sees goes onto a plate first, together with how far away all of it is. The motion blur and the lens work with that, and what they make of it goes onto the page. samples: how smooth the edges are.
// three.js only writes colours as they are seen into the page itself or into the pictures of a headset, so the plate says that it is one of those
const plate=new THREE.WebGLRenderTarget(1,1,{samples:4,depthTexture:new THREE.DepthTexture(1,1,THREE.UnsignedIntType)}),smeared=new THREE.WebGLRenderTarget(1,1,{depthBuffer:false});plate.isXRRenderTarget=true;plate.texture.colorSpace=THREE.SRGBColorSpace;plate.texture.internalFormat='RGBA8';
// Where everything is gets worked out once per picture and not once per pass: a laptop on battery often gives a page only its slow cores
scene.matrixWorldAutoUpdate=false;function expose(){scene.updateMatrixWorld();R.setRenderTarget(plate);R.render(scene,cam);R.setRenderTarget(null)}

// a faint reflection in the polished floor: the same people, seen from under the floor. The room's own reflections are in its pictures
const mirror=new THREE.WebGLRenderTarget(512,512,{samples:4,type:THREE.HalfFloatType}),mcam=new THREE.PerspectiveCamera(),flip=new THREE.Matrix4().makeScale(1,-1,1);set.uniforms.uReflect.value=mirror.texture;mcam.layers.set(1);
// three.js looks up the program of a material again whenever the kind of picture changes, and here it changes twice per picture. So the mirror, 0, and the plate, 1, each keep what was found for them. both: the materials that are in the two of them
const both=new Map(),recall=i=>{for(const[m,l]of both){const p=R.properties.get(m);Object.assign(l[1-i],p);Object.assign(p,l[i])}};
function reflect(){const bg=scene.background,tm=R.toneMapping,shown=set.group.visible,au=R.shadowMap.autoUpdate;set.group.visible=false;scene.background=null;R.shadowMap.autoUpdate=false;mcam.matrixAutoUpdate=false;mcam.projectionMatrix.copy(cam.projectionMatrix);mcam.projectionMatrixInverse.copy(cam.projectionMatrixInverse);cast.matrixAutoUpdate=false;const old=cast.matrix.clone();cast.matrix.premultiply(flip);mcam.matrix.copy(cam.matrixWorld);mcam.matrixWorldNeedsUpdate=true;cast.updateMatrixWorld(true);R.setRenderTarget(mirror);R.setClearColor(0,0);R.clear();people?.mirrored(true);recall(0);R.render(scene,mcam);recall(1);people?.mirrored(false);R.setRenderTarget(null);cast.matrix.copy(old);cast.matrixAutoUpdate=true;cast.matrixWorldNeedsUpdate=true;scene.background=bg;set.group.visible=shown;R.shadowMap.autoUpdate=au;R.toneMapping=tm}

// two shots: the wide picture's own viewpoint, and through his eyes: hands on the music player, the table, the far wall. Between them the camera swings round to his side, over his shoulder and in behind his eyes
const V=(...a)=>new THREE.Vector3(...a),{seat}=config,path=new THREE.CatmullRomCurve3([eye,...config.around.map(p=>V(...p)),V(...seat.position)],false,'centripetal'),wideT=V(...wide.target),himT=V(...config.him),asideP=V(-1.15,1.5,2.3),asideT=V(.15,.85,-1.6),seatT=V(...seat.target),P=V(),T=V(),mix=THREE.MathUtils.lerp;path.arcLengthDivisions=400;
let k=0,side=0,calm=0,mx=0,my=0,sx=0,sy=0,now=0;const show=new Show(still),gas=await new Gas().load(import.meta.env.BASE_URL);cast.add(gas.group);for(const o of[gas.low.mesh,gas.jets.mesh])o.layers.enable(1);cast.traverse(o=>{for(const m of[o.material,o.userData.colours].flat())if(m)both.set(m,[{},{}])});let turns=0;   // turns: while the camera stands, a new reflection for every second picture is enough
// the landscape player stands on the desk right behind the synth and leans back to face him. The page draws it, so its text is sharp and it works like any page; every frame it is laid exactly where it stands in the room
const win=$('win'),foot=V(seat.position[0],.7728+TABLE,.209),eyeAt=V(...seat.position),ahead=seatT.clone().sub(eyeAt).normalize(),above=V(0,1,0).addScaledVector(ahead,-ahead.y).normalize(),high=p=>{const d=p.clone().sub(eyeAt);return d.dot(above)/d.dot(ahead)},reach=foot.clone().sub(eyeAt).dot(ahead),FOOT=high(foot),EDGE=high(V(foot.x,.80+TABLE,-.09)),panel={w:0,h:0,px:1,aim:0},cover=await new THREE.TextureLoader().loadAsync(import.meta.env.BASE_URL+'album/nitrous.webp');cover.minFilter=THREE.LinearMipmapLinearFilter;cover.anisotropy=8;
// the three panes of glass: the player on the desk, the dock, and the button back to the room
const card=new Glass(R,{round:30,bezel:30,bend:46,split:.22,deep:.12,near:44,calm:.96,cover}),flats=[[$('dock'),new Glass(R,{round:32,bezel:24,bend:30})],[$('back'),new Glass(R,{round:24,bezel:18,bend:22})]];
let night=false;const rimC=new THREE.Color();function panes(){const s=R.getPixelRatio(),dark=show.night,rimOf=v=>Math.min(1,.20+1.15*Math.sqrt(v));rimC.setRGB(rimOf(show.sum.r),rimOf(show.sum.g),rimOf(show.sum.b));if(dark>.5!==night){night=!night;document.body.classList.toggle('night',night)}if(up>0){card.u.uLight.value.set(sx*1.6,-.2-sy);card.u.uNight.value=dark;const[x,y,w,h]=cut,z=.022*show.push;card.u.uPicCut.value.set(x+w*z,y+h*z,w*(1-2*z),h*(1-2*z));card.u.uRim.value.copy(rimC);card.u.uPicLit.value.setRGB(1,1,1).lerp(rimC,.26*(1-show.flood)).multiplyScalar(Math.min(1,.90+.06*show.push+.1*show.flood));card.draw(s)}
 for(const[el,g]of flats){const c=getComputedStyle(el),o=c.visibility==='hidden'?0:+c.opacity;if(o<.01)continue;const r=el.getBoundingClientRect();g.over(r);g.u.uShow.value=o;g.u.uNight.value=dark;g.u.uRim.value.copy(rimC);g.u.uRound.value=Math.min(r.width,r.height)/2;g.u.uLight.value.set(sx*1.6,-.2-sy);g.draw(s)}}
let up=0,over=false,cut=[0,0,1,1];const touch=matchMedia('(hover:none)').matches;win.onpointerenter=e=>{over=e.pointerType!=='touch'};win.onpointerleave=()=>{over=false};
// EDGE and FOOT are heights in his view: the near edge of the synth, and the line where the player stands. On a big screen he looks up a little more than both need, for the far wall and the smoke in front of it
function lay(){const W=innerWidth,H=innerHeight,tall=W<H,half=Math.tan(THREE.MathUtils.degToRad((tall?seat.phoneFov:seat.fov)/2)),f=H/2/half,h=Math.round(tall?Math.max(330,Math.min(H*.58,700)):Math.max(236,Math.min(H*.45,560))),w=Math.round(tall?Math.min(W*.9,560):Math.min(Math.max(h*2.3,660),W*.92)),top=FOOT+h/f;
 Object.assign(panel,{w,h,px:f/reach,aim:Math.max((top+EDGE)/2+(tall||H<560?0:.09*half),top+((W-w)/2>170?18:tall?70:H<480?60:84)/f-half)});win.classList.toggle('tall',tall);win.style.width=w+'px';win.style.height=h+'px';win.style.setProperty('--h',Math.round(Math.min(h*.42,(w-20)*.62))+'px');
 // where on it the cover and the bar with the controls are. A cover that is wider than tall shows the middle of the picture
 const c=$('cover'),d=$('deck'),u=card.u,cw=c.offsetWidth,ch=c.offsetHeight,css=getComputedStyle(win),r=parseFloat(css.getPropertyValue('--r')),pad=parseFloat(css.getPropertyValue('--pad'));u.uSize.value.set(w,h);u.uRound.value=r;u.uPicAt.value.set(c.offsetLeft,c.offsetTop,cw,ch);u.uBarAt.value.set(c.offsetLeft+d.offsetLeft,c.offsetTop+d.offsetTop,d.offsetWidth,d.offsetHeight);u.uPicRound.value.set(r-pad,20);const v=ch/cw;cut=[0,Math.min(1-v,.36),1,v];u.uPicGrain.value=640/cw;place()}
const shade=new THREE.Mesh(new THREE.PlaneGeometry(1,1),new THREE.MeshBasicMaterial({color:'#11161a',transparent:true,depthWrite:false,toneMapped:false,polygonOffset:true,polygonOffsetFactor:-4,polygonOffsetUnits:-4,map:(()=>{const c=document.createElement('canvas');c.width=256;c.height=64;const g=c.getContext('2d'),d=g.createImageData(256,64);for(let i=0;i<256*64;i++){const x=Math.min(i%256,255-i%256)/14,y=((i>>8)-32)/13;d.data[i*4]=d.data[i*4+1]=d.data[i*4+2]=255;d.data[i*4+3]=255*Math.exp(-y*y)*Math.min(1,x*x*(3-2*Math.min(1,x)))}g.putImageData(d,0,0);return new THREE.CanvasTexture(c)})()}));shade.rotation.x=-Math.PI/2;shade.position.copy(foot);shade.renderOrder=-1;shade.visible=false;scene.add(shade);
const at4=[new THREE.Vector4(),new THREE.Vector4(),new THREE.Vector4()],through=new THREE.Matrix4();
function stand(near,dt){const go=inside&&open&&near>0,was=up;up=still?+go:Math.max(0,Math.min(1,up+(go?dt/.7:-dt/.32)));if(up===1&&was<1)ready();shade.visible=up>0;if(!up){if(was)win.classList.add('off');return}if(!was)win.classList.remove('off');
 // it slides up out of the desk: what is still below the top is cut off
 const r=1-(1-up)**3,s=1/panel.px,W=innerWidth/2,H=innerHeight/2,[o,x,y]=at4;shade.scale.set(panel.w*s+.05,.10,1);shade.material.opacity=.42*r;win.style.clipPath=r<1?`inset(-2px -2px ${((1-r)*panel.h).toFixed(1)}px)`:'';
 through.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse);P.copy(foot).addScaledVector(above,panel.h*s*r);o.set(P.x+panel.w/2*s,P.y,P.z,1).applyMatrix4(through);x.set(-s,0,0,0).applyMatrix4(through);y.set(0,-above.y*s,-above.z*s,0).applyMatrix4(through);
 const g=card.u;g.O.value.copy(o);g.X.value.copy(x);g.Y.value.copy(y);g.uTop.value=r<1?r*panel.h:1e5;
 const c=v=>[(v.x+v.w)*W/o.w,(v.w-v.y)*H/o.w,0,v.w/o.w].map(n=>+n.toFixed(7)).join();win.style.transform=`matrix3d(${c(x)},${c(y)},0,0,1,0,${c(o)})`}
const pace=new Pace();const size=()=>{lay();R.setPixelRatio(pace.sharp*Math.min(devicePixelRatio,2,Math.max(1,Math.sqrt(3.4e6/(innerWidth*innerHeight)))));R.setSize(innerWidth,innerHeight,false);cam.aspect=innerWidth/innerHeight;R.getDrawingBufferSize(set.uniforms.uScreen.value);const{x,y}=set.uniforms.uScreen.value;plate.setSize(x,y);smeared.setSize(x,y);const w=Math.min(1024,set.uniforms.uScreen.value.x/2);mirror.setSize(Math.round(w),Math.round(w/cam.aspect));turns=0};size();addEventListener('resize',size);
addEventListener('pointermove',e=>{if(e.pointerType==='touch')return;mx=e.clientX/innerWidth-.5;my=e.clientY/innerHeight-.5});
$('stage').onclick=()=>intro?.on||step();
let waiting=false;const clock=new THREE.Clock(),ease=t=>Math.min(1,t*t*t*(t*(6*t-15)+10)),{smootherstep,clamp}=THREE.MathUtils;
// a narrow window shows only a part of the room. There the camera goes along with him when he walks, slowly, looking a little ahead of him
let pan=0,going=0;const start=path.getPointAt(0),soon=V();
function follow(dt,w,room){const q=people.him.ahead(.6,soon),x=(q.x-start.x)/(start.z-q.z),free=Math.max(.05,w-.2),want=inside?0:clamp(x-clamp(x,-free,free),-room,room);going+=((want-pan)*9-going*6)*dt;pan+=going*dt}
const skull=V(),sight=new THREE.Frustum(),ball=new THREE.Sphere(),clip4=new THREE.Matrix4();
// his own head is taken away the moment it is out of the picture, just before the camera reaches his eyes. From there on the camera rides along with it: it leans in when he does, and nods with him
const headAt=()=>skull.copy(people.him.brow),headRest=people&&headAt().clone(),ride=V(),lean=V(),
 into=e=>{if(e<.8||!people)return 0;ball.center.copy(headAt()).add(P.set(0,.07,.02));ball.radius=.2;return ball.center.distanceTo(cam.position)<.2||!sight.setFromProjectionMatrix(clip4.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse)).intersectsSphere(ball)?1:0};
function shot(e,by){const a=cam.aspect,narrow=a<1,free=(1-e)**2,drift=still?0:1;
 // never quite still: a slow float in the wide shot, his breathing and his nod behind his eyes. He glances over at the machine his hand is on
 path.getPointAt(e,P);P.x+=(sx*.3+Math.sin(now*.21)*.11*drift)*free+Math.sin(now*.31)*.006*drift*e;P.y+=(-sy*.12+Math.sin(now*.17+1)*.035*drift)*free+Math.sin(now*1.45)*.0035*drift*e;P.z+=(Math.cos(now*.13)-1)*.09*drift*free;
 T.copy(wideT).lerp(himT,smootherstep(e,0,.35)).lerp(seatT,smootherstep(e,.5,.97));const glide=(intro?.glide??0)*(1-e);if(glide){P.lerp(asideP,glide);T.lerp(asideT,glide)}cam.position.copy(P);cam.up.set(0,1,0);cam.lookAt(T);
 const eyes=smootherstep(e,.7,1);if(people&&eyes>0){lean.copy(headAt()).sub(headRest).multiplyScalar(.6).clampLength(0,.13);ride.lerp(lean,by>=0?Math.min(1,by*7):1);cam.position.addScaledVector(ride,eyes*drift*(1-.75*calm))}const look=1-.6*side-.3*calm,loose=drift*(1-.75*calm),to=people?.him.gaze??0;cam.rotateY((-sx*.24*look+(Math.sin(now*.19)*.010+.052*to)*loose)*eyes);cam.rotateX((-sy*.16*look+(Math.sin(now*.27)*.006-(people?people.him.dip:0)*.021-.030*Math.abs(to))*loose)*eyes);cam.rotateZ(-.075*Math.sin(Math.PI*Math.min(1,e*1.1))*drift);
 // the wide shot fills the window with the picture, which was taken with a shifted lens; his view shifts a little to hold both the synth and the player above it when that is up
 const tall=(wide.t-wide.b)/2,across=(wide.r-wide.l)/2,h0=(narrow?Math.max(tall,.26/a):Math.min(tall,across/a))*.985,h1=Math.tan(THREE.MathUtils.degToRad((narrow?seat.phoneFov:seat.fov)/2)),h=mix(h0,h1,smootherstep(e,.1,1))*(1-mix(.006,.013,e)*show.push),w=h*a;if(by>0&&people&&!still)follow(by,h0*a,Math.max(0,across-h0*a));
 const cx=mix((wide.l+wide.r)/2+pan,0,e),cy=mix((wide.t+wide.b)/2,mix(a>1.05?-.09*h:-.12*h,panel.aim,side),e),n=cam.near;
 cam.projectionMatrix.makePerspective(n*(cx-w),n*(cx+w),n*(cy+h),n*(cy-h),n,cam.far);cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();cam.updateMatrixWorld(true);
 set.update(cam,e,true)}

// motion blur, only while the camera is moving: smear each pixel along the path it took since the last frame
const was=new THREE.Matrix4(),quad=new THREE.Mesh(new THREE.PlaneGeometry(2,2),new THREE.ShaderMaterial({depthTest:false,depthWrite:false,toneMapped:false,uniforms:{t:{value:null},d:{value:null},back:{value:new THREE.Matrix4()},was:{value:was},amt:{value:1}},vertexShader:'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:`uniform sampler2D t,d;uniform mat4 back,was;uniform float amt;varying vec2 u;
void main(){vec4 w=back*vec4(vec3(u,texture2D(d,u).r)*2.-1.,1.);w/=w.w;vec4 q=was*w;vec2 v=(u-(q.xy/max(q.w,.01)*.5+.5))*amt;float l=length(v);if(l>.07)v*=.07/l;float j=fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453)-.5;vec3 c=vec3(0.);for(int i=0;i<11;i++)c+=texture2D(t,clamp(u+v*((float(i)+.5+j)/11.-.5),0.,1.)).rgb;gl_FragColor=vec4(c/11.,1.);}`})),flatScene=new THREE.Scene();quad.frustumCulled=false;quad.layers.enable(1);flatScene.add(quad);for(const o of Object.values(set.parts))o.layers.enable(1);
function blur(dt,depth){const U=quad.material.uniforms,auto=R.autoClear;U.t.value=plate.texture;U.d.value=depth;U.back.value.copy(cam.projectionMatrix).multiply(cam.matrixWorldInverse).invert();U.amt.value=Math.min(2,.014/Math.max(dt,.004));R.autoClear=false;R.setRenderTarget(smeared);R.render(flatScene,mcam);R.setRenderTarget(null);R.autoClear=auto;return smeared.texture}
const vp=()=>new THREE.Matrix4().multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse);
// the opening. While it runs there is nothing on the page but the film and a way out of it. Whoever asked for less movement doesn't get it
let score=null;const pictures=await places;if(people&&gear&&pictures){for(const o of[gear.group,synth.group])o.traverse(m=>m.layers.enable(2));
 intro=new Intro({R,scene,cam,people,lab:[set.group,synth.group,gear.group],gas,show,set,looks:touch?26:44,pictures,plate},{start:wait=>{if(score&&score.last-deck.cx.currentTime-wait>.25)deck.meet(score.skip());setTimeout(()=>{deck.hit();deck.changed()},Math.max(0,wait-deck.lead)*1000)},end:()=>{document.body.classList.remove('film');score=null;$('find').focus({preventScroll:true})}})}
// The film camera in the lab: him sharp in the wide shot, his hands and the synth from behind his eyes, and everything nearer or farther a little soft. A big soft lamp stands to the left of the desk, for whoever is there
const film_=new Lens(R,touch?14:20,{lab:true,kin:intro?.lens,still}),chest=V();
function filmed(e,picture,depth){const s=smootherstep(e,.45,.97),n=show.night;film_.draw(cam,picture,depth,{focus:mix(chest.set(people?.him.brow.x??0,1.25+TABLE*.5,people?.him.brow.z??-.4).distanceTo(cam.position),.74,s),open:Math.exp(mix(Math.log(2.5),Math.log(.40),s)),most:.0115,dark:mix(.42,.55,n),glow:mix(.30,.50,n),floor:mix(.93,.30,n),night:n})}
function lampFor(){const n=show.night,c=lamps.uKeyTint.value;lamps.uKeyAt.value.set(-2.0,2.75,1.9,mix(3.4,2.3+.8*show.flood,n));c.setRGB(1,.985,.965);if(n)c.lerp(rimC,.45*n)}
let frozen=null;const taken=(x,z)=>!!people?.crew.near(x,z,.34);
function frame(by){const dt=by??Math.min(clock.getDelta(),.05);now+=dt;if(intro?.on){intro.tick(dt,by===undefined?score:null);if(intro.beat<1.2)$('load').style.setProperty('--out',1.05*clamp((intro.beat-.62)/.36,0,1))}const film=intro?.on?intro:null,story=film&&!film.gone;
 k=still?+inside:Math.max(0,Math.min(1,k+(inside?dt:-dt)/config.seconds));side=still?+open:side+((open?1:0)-side)*Math.min(1,dt*3.4);calm+=((up>0?over?1:touch||cam.aspect<1?.8:0:0)-calm)*Math.min(1,dt*3);sx+=((still?0:mx)-sx)*Math.min(1,dt*4);sy+=((still?0:my)-sy)*Math.min(1,dt*4);
 const e=frozen??ease(k);let blurDt=dt;if(frozen!==null){blurDt=1/60;shot(Math.max(0,e-1.875*(blurDt/config.seconds)*Math.min(1,4*e*(1-e)*1.2)));was.copy(vp())}
 // the shadow closes in on the desk as the camera does, so it gets sharper where you look
 const close=smootherstep(e,.55,.95);if(close!==key.userData.close){key.userData.close=close;const c=key.shadow.camera;c.right=mix(4,.95,close);c.left=-c.right;c.top=mix(4.2,.95,close);c.bottom=-c.top;key.target.position.set(0,0,mix(-2,-.3,close));key.position.set(mix(-1.2,-.8,close),9,mix(1.2,1.6,close));key.shadow.radius=mix(7,9,close);c.updateProjectionMatrix()}
 const m=story?film.music():import.meta.env.DEV&&window.__room?.fake?window.__room.fake(dt):music(dt),all=show.update(dt,m,e,deck.cur,people?.him.ahead(0,soon)),sum=story?film.light(all):all,lum=Math.max(sum.r,sum.g,sum.b,.001);key.color.copy(sum).multiplyScalar(1/lum);sky.color.copy(key.color);key.intensity=1.45*lum;sky.intensity=1.05*lum;scene.environmentIntensity=.5*lum;deck.sound?.place(e,intro?.big??0);set.spin(dt,still?0:m.on);shot(e,dt);
 const near=into(e);stand(near,dt);if(!story)lampFor();if(story){film.act();film.shot(dt)}else{if(people)people.update(still?0:dt,still?0:now,m,cam,near,inside);synth.update(m,still?1:dt,people?people.him.touch:null);gear?.update(m,still?0:dt,show.look,people?.him)}
 // the smoke goes with the drums. When the bass comes back it blows as hard as it can, with a hiss. With a hard kick a phone shivers in your hand
 if(!still&&!story){gas.time(m,e,dt,taken,Math.min(1,cam.aspect/1.2));if(show.burst){gas.burst(show.burst,e>.5);deck.sound?.gasp(.2*show.burst)}else if(touch&&m.ear.kick>.62&&e>.9)navigator.vibrate?.(Math.round(10+16*m.ear.kick))}gas.update(dt);
 if(!film?.blank){people?.sized(cam,set.uniforms.uScreen.value.y);const floor=e<.8;if(floor&&(story||e>0||turns++%2===0))reflect();set.uniforms.uMirror.value=floor?1-THREE.MathUtils.smoothstep(e,.5,.79):0;expose();
  // behind his eyes, or while somebody is only half there, the depth on the plate is not what the lens should go by
  if(!story){const depth=near>0||people?.vague?film_.sees(scene,cam,[...people.uncounted(near>0),gas.group]):plate.depthTexture;filmed(e,!still&&e>0&&e<1?blur(blurDt,depth):plate.texture,depth)}}
 film?.draw();panes();was.copy(vp())}
// draw everything once behind the loading screen, so nothing has to be prepared in the middle of a move
gas.jet(0,-3,0,.1,0);gas.fog=[1,1];for(const e of [.05,.3,.6,.95,1]){frozen=e;frame(0)}frozen=null;gas.last=-99;gas.fog=[0,0];people?.everyone(true);expose();people?.everyone(false);frame(0);
// How much can this machine draw? Timed here, still behind the loading screen, in the white room and with the lights on, so the first song doesn't start with a stutter. pace.js keeps an eye on it from then on
const gl=R.getContext(),dot=new Uint8Array(4),done=()=>gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,dot),time=(on,s)=>{pace.on=on;show.down=on&1;pace.fit[on]=s;size();const l=[];for(let i=0;i<5;i++){done();const t=performance.now();frame(0);done();if(i)l.push(performance.now()-t)}return l.sort((a,b)=>a-b)[2]},learn=on=>{const full=time(on,1);pace.learn(on,full,full>GOOD?time(on,.6):full,.6)};
// Whoever can't do all of it makes every edge from two samples instead of four. You can't tell the two apart, and it saves more than a less sharp picture would
if(time(1,1)>GOOD)for(const t of[plate,mirror]){t.samples=2;t.dispose()}
intro?.rehearse(()=>frame(0),()=>learn(2));learn(1);learn(0);pace.on=show.down=0;size();frame(0);
clock.getDelta();// a new size empties the canvas, so that comes before the picture is drawn
R.setAnimationLoop(()=>{if(waiting){clock.getDelta();return}if(pace.tick(performance.now(),intro?.on&&!intro.gone?2:+(show.down>0),document.hidden))size();frame()});stands=true;document.body.classList.remove('plain');win.classList.add('stands');document.fonts?.ready.then(size);
// the door. Sound needs a click anyway, so the opening waits for one
let black_=()=>{};const enter_=()=>{waiting=false;black_();deck.file=null;$('load').classList.add('done');document.body.classList.remove('door')};
if(intro){waiting=true;deck.fetch();black_=clips($('load'),album.films);$('load').classList.add('ready');$('msg').textContent='Turn the sound up';$('ways').hidden=false;$('start').focus({preventScroll:true});$('skip').onclick=enter_;
 $('start').onclick=()=>{if(intro.on)return;black_();try{deck.prime();score=new Score(deck.cx);score.play();deck.meet(score.last)}catch(e){console.error(e);score=null}waiting=false;document.body.classList.replace('door','film');$('load').classList.add('gone');intro.begin()};
 $('out').onclick=()=>{const t=score?.skip();if(t)deck.meet(t);intro.skip()};
 // whoever looks at another page in the middle of it misses nothing: the sound waits, and the picture goes by the sound
 document.addEventListener('visibilitychange',()=>{if(intro.on&&!intro.sung&&score)document.hidden?deck.cx.suspend():deck.cx.resume()})}else enter_();
if(import.meta.env.DEV)window.__room={plate,intro,show,lamps,gas,R,scene,key,view,set,cast,cam,people,synth,songs,deck,card,flats,set now(v){now=v},frame,get k(){return k},pace,get sharp(){return pace.sharp},freeze:v=>{frozen=v}};
}catch(err){console.error(err);$('msg').textContent="The 3D room couldn't load. You can still play the album.";$('load').classList.add('broken');document.body.classList.remove('door')}
