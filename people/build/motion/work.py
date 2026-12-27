# work.py: real work for the crew. They walk on planned steps with the stride of real people (gait.py), each in a way of their own, and work with their hands exactly on the gear:
# feet stay planted, the eyes go first, the hand follows in one calm arc, and the body leans only as far as the arm needs.
# Everything is in three.js metres. A person facing +z has their left hand at +x.
import json
from track import *
D_=np.radians; STAND=.952; LA=sum(ARMLEN['L']); HB={'L':BI['hand.L'],'R':BI['hand.R']}; SG={'L':1.,'R':-1.}
def rx(a): return axis((1,0,0),np.asarray(a,'d'))
def rz(a): return axis((0,0,1),np.asarray(a,'d'))
def turnv(M,v): return np.einsum('...ij,...j->...i',M,v)
def wrap(a): return (a+np.pi)%(2*np.pi)-np.pi
# ---- hands ----
def hrot(f,b):   # a hand that points along f with its back towards b
    y=nrm(np.asarray(f,'d')); b=np.asarray(b,'d'); z=nrm(b-y*(y@b)); return np.stack([np.cross(y,z),y,z],1)
def fingers(sd,i,o):   # where the fingertips are, seen from the wrist, for these curls (index, the others)
    out={}; h=I['hand.'+sd]
    for f,c in(('index',i),('middle',o),('thumb',.1+.45*o)):
        R=np.eye(3); X=np.zeros(3); p=h
        for k in(1,2,3): j=I['%s%d.%s'%(f,k,sd)]; X=X+R@(RA[p].T@(HA[j]-HA[p])); R=R@(RA[p].T@RA[j])@rx(-c); p=j
        out[f]=X+R@(RA[p].T@(TA[p]-HA[p]))
    return out
SHAPE={'free':(.16,.20),'pinch':(.50,.62),'flat':(.04,.05),'rim':(.24,.28),'fist':(1.05,1.15),'press':(.05,.95),'pen':(.62,.80)}
def hold_at(sd,k):   # the bit of the hand that touches, seen from the wrist
    if k=='flat': return np.array([0,.085,-.018])
    if k=='fist': return np.array([0,.082,-.030])
    t=fingers(sd,*SHAPE[k]); return t['index'] if k=='press' else (t['thumb']+t['index'])/2 if k in('pinch','pen') else (t['thumb']+t['middle'])/2
TOUCH={(sd,k):hold_at(sd,k) for sd in 'LR' for k in SHAPE if k!='free'}
def grip(sd,k,d,b):   # a hand whose fingertips reach along d, with its back towards b
    return hrot(d,b)@between(TOUCH[sd,k],np.array([0,1.,0]))
# ---- the gear ----
_p=json.load(open(P+'/mocap/plan/parts.json'))
def _knobs(name,r=.018):
    c=np.array([x['c'] for x in _p[name]]); n=np.array([x['thin'] for x in _p[name]]); s=np.array([max(x['size']) for x in _p[name]]); ok=(s<.05)&(s>.008); c,n=c[ok],n[ok]; n=np.where((n@np.array([1,.6,0]))[:,None]<0,-n,n); left=np.ones(len(c),bool); out=[]
    for i in range(len(c)):
        if left[i]: m=np.linalg.norm(c-c[i],axis=1)<r; left[m]=False; N=np.array([.936,.326,.13]) if 'Synth' in name else np.array([.1,1,.05]); N=N/np.linalg.norm(N); q=c[m]; out.append(np.r_[q.mean(0)+N*((q-q.mean(0))@N).max(),N])
    return np.array(out)
KNOB=_knobs('SM_Synth_Knobs'); MIX=_knobs('SM_Mixer_Knobs')
def knob(y,z,K=None): K=KNOB if K is None else K; i=np.argmin((K[:,1]-y)**2+(K[:,2]-z)**2); return K[i,:3],K[i,3:]
# ---- easing ----
def bump(u): return np.sin(np.pi*np.clip(u,0,1))**1.6
def slow(t,s): return (np.sin(t+s*1.7)+.7*np.sin(t*.618+s*4.1)+.5*np.sin(t*.37+s*2.3))/2.2   # never quite repeats
def calm(c,k=.60,fade=9):   # plainer walking: the hips swing and tip less, the feet stay exactly where they were
    n=len(c); 
    if n<20: return c
    X=fk(c.R,c.hip); goal={'L':X[:,FL].copy(),'R':X[:,FR].copy()}; p,h=ground(c,(10,10)); Y=yaw(h); L=np.swapaxes(Y,1,2)@(c.R[:,0]@BR[0].T); q=m2q(L); q=np.where(q[:,3:]<0,-q,q); v=2*np.arccos(q[:,3].clip(-1,1))[:,None]*q[:,:3]/np.maximum(np.linalg.norm(q[:,:3],axis=1,keepdims=True),1e-9); m=blur(v,11); w=(1-(1-k)*ease(np.arange(n)/fade))[:,None]; v2=m+(v-m)*w; a=np.linalg.norm(v2,axis=1); R=c.R.copy(); R[:,0]=Y@axis(v2/np.maximum(a[:,None],1e-9),a)@BR[0]
    side=np.stack([np.cos(h),0*h,-np.sin(h)],1); off=((c.hip-np.stack([p[:,0],0*h,p[:,1]],1))*side).sum(1); mo=blur(off[:,None],11)[:,0]; hip=c.hip-side*((off-mo)*(1-w[:,0]))[:,None]; return legs(Clip(R,hip,c.con),goal)
# ---- the torso: which lean, tip and twist brings the shoulders where the hands need them
CH=[('hips',None),('spine1','hips'),('spine2','spine1'),('spine3','spine2')]; FR_={'hips':(.22,.12,.22),'spine1':(.46,.40,.46),'spine2':(.76,.72,.76),'spine3':(1.,1.,1.)}; hA=lambda n:HA[I[n]]
def chest(p,s,w,a): return {n:yaw(a+w*f[2])@rz(-s*f[1])@rx(p*f[0]) for n,f in FR_.items()}   # p leans forward, s tips to his left, w turns to his left
def shoulders(p,s,w,a,hip):
    D=chest(p,s,w,a); X=hip
    for n,q in CH[1:]: X=X+turnv(D[q],hA(n)-hA(q))
    d=D['spine3']; return X+turnv(d,hA('arm.L')-hA('spine3')),X+turnv(d,hA('arm.R')-hA('spine3')),X,D
LIM=np.array([.90,.40,.75,.12,.11]); SC=np.array([.50,.26,.55,.085,.075])
def lean(T,W,a,hip,prev,gaze,rng,easy=0.,room=.12):   # T: wrist goals of both hands, W: how much each counts
    f=np.array([np.sin(a),0,np.cos(a)]); l=np.array([np.cos(a),0,-np.sin(a)]); best=prev.copy(); sig=SC*.55
    def cost(x):
        p,s,w,fw,sd=x.T; h=hip+f*(fw-.06*np.sin(p))[:,None]+l*sd[:,None]-np.array([0,1.,0])*(.010*np.abs(np.sin(p)))[:,None]; A=np.full(len(x),a); SL,SR,_,_=shoulders(p,s,w,A,h); c=1.15*(p/SC[0])**2*np.where(p<0,5,1)+1.5*(s/SC[1])**2+.9*(w/SC[2])**2+1.6*(fw/SC[3])**2+1.8*(sd/SC[4])**2+.10*(((x-prev)/SC)**2).sum(1)
        for S_,t,k,sg in((SL,T[0],W[0],1),(SR,T[1],W[1],-1)):
            if k<.02: continue
            e=np.linalg.norm(t-S_,axis=1)/LA; c=c+k*(26*np.maximum(e-(.86+easy),0)**2*10+900*np.maximum(e-.965,0)**2*4+14*np.maximum(.58-e,0)**2)
        if gaze is not None: c=c+1.2*np.maximum(np.abs(wrap(gaze-a-w))-.80,0)**2
        return c
    for r in range(8): L_=LIM*[1,1,1,room/.12,1]; x=np.clip(best+rng.normal(size=(56,5))*sig,-LIM,L_); x[0]=best; c=cost(x); best=x[c.argmin()]; sig=sig*.62
    return best
# ---- how somebody of the crew walks: brisk, on their way to something, and no two alike
def ways(seed):
    r=np.random.default_rng(seed*31+5); u=lambda a,b:float(r.uniform(a,b)); v=u(1.06,1.20)
    return dict(v=v,cad=1.80+(v-1.10)*.5+u(-.04,.04),tip=u(.45,.65),turn=u(.70,.95),chest=u(.85,1.1),sway=u(.38,.46),arms=u(.74,.98),hang=u(-2.5,2.5),elbow=u(14,22),out=u(5.5,8),into=u(14,22),palm=u(12,34),lean=u(-1.5,1.5),chin=u(2,6),wide=u(.100,.130),toes=u(4,9),seed=seed)
# ---- one visit ----
IN={'left':(-3.35,.75,D_(95)),'right':(3.2,.95,D_(-95))}; GO={'left':(-3.4,.75,D_(-90)),'right':(3.3,1.0,D_(90))}
class Job(Track):
    def __init__(s,start,seed=1,log=False):
        super().__init__(*IN[start],seed=seed,log=log); s.f=float(len(s.c)); s.H={'L':[],'R':[]}; s.G=[]; s.O={}; s.seen={}; s.steps=[]; s.lp=[]; s.BX=np.zeros((0,3)); s.BA=np.zeros(0); s.holds=[]; s.body(s.c); s.r=np.random.default_rng(seed*7+1); s.way=(0,0,1.); s.pen=[]; s.easy=0.; s.g=None; s.room=.12   # room: how far the hips may move forward, less at a bench
    # where the body is, without its small movements. Things that are carried hang on to this
    def body(s,c): p,h=ground(c,(4,5)); s.BX=np.r_[s.BX,np.stack([p[:,0],blur(c.hip[:,1:2],4)[:,0],p[:,1]],1)]; h=h+2*np.pi*np.round(((s.BA[-1] if len(s.BA) else h[0])-h[0])/(2*np.pi)); s.BA=np.r_[s.BA,h]
    @property
    def sec(s): return s.f/FPS
    def wait(s,t): s.f+=t*FPS; return s
    def go(s,x,z,a,via=(),least=.28,avoid=(),speed=None):   # walks there on their own two feet (gait.py)
        from gait import Gait, walk, standing
        s.g=s.g or Gait(**ways(s.seed)); s.settle(); n=len(s.c); p,h=s.now(); line,_=route(tuple(p),(x,z),via=via,least=least,like=.66,avoid=avoid); w=walk(line,h,a,s.g,standing(s.c),rng=s.rng,speed=speed,rest=.12,log=s.log); s.marks.append(('walk',round(s.t,2),round(len(w)/FPS,2),(round(x,2),round(z,2)))); s.c=softjoin(s.c,w,14); s.body(s.c.cut(n,len(s.c))); s.f=float(len(s.c)); s.lp.append((n,len(s.c))); return s
    def out(s,k,**o): return s.go(*GO[k],**o)
    # ---- things to say in a script
    def mark(s,n): s.marks.append((n,round(s.sec,2),0,(0,0))); return s
    def look(s,p,lead=.0,t=.42): p=p if callable(p) else (lambda idx,q=np.array(p,'d'):np.tile(q,(len(idx),1))); s.G.append((s.f-lead*FPS,s.f-lead*FPS+t*FPS,p)); return s
    def at(s,p,f,b=None,turn=None,push=None):   # a spot in the room. f: which way the hand points, b: where its back is, or a ready made turn. turn: angle over time around the line it reaches along, push: metres along that
        p=np.array(p,'d'); R=np.asarray(f,'d') if b is None else hrot(f,b); y=nrm(np.asarray(s.way if b is None else f,'d'))
        def fn(idx):
            n=len(idx); q=np.tile(p,(n,1)); M=np.tile(R,(n,1,1))
            if turn is not None: M=axis(y,turn(idx))@M
            if push is not None: q=q+y*push(idx)[:,None]
            return q,M
        return fn
    def near(s,p,f,b):   # a spot seen from the body: to his left, above the hips, ahead
        p,R=np.array(p,'d'),hrot(f,b); return lambda idx:(s.BX[idx]+turnv(yaw(s.BA[idx]),p),yaw(s.BA[idx])@R)
    def on(s,o,p,f,b): p,R=np.array(p,'d'),hrot(f,b); return lambda idx:(lambda X,M:(X+turnv(M,p),M@R))(*s.thing(o,idx))   # a spot on something that is carried
    def hand(s,sd,fn,shape='pinch',t=.8,arc=.04,dirn=None,wait=True,look=None,lead=.26):   # bring a hand there
        a=s.f; s.H[sd].append((a,a+t*FPS,fn,shape,arc,np.array(dirn if dirn is not None else (0,1,0),'d'))); look is not None and s.look(look,lead)
        if fn is not None: s.holds.append((sd,a+t*FPS))
        if wait: s.f+=t*FPS
        return s
    def free(s,sd,t=.8,wait=False): return s.hand(sd,None,'free',t,0,wait=wait)
    def knob(s,sd,kn,t=2.6,reach=None,look=True,wide=1.,tilt=.34,roll=None,d=None):   # take a knob and turn it, back and forth in small unhurried moves
        p,n=kn; reach=reach or .72+.16*s.r.random(); a=s.f+reach*FPS; tr=s.turns(a+4,t,wide); l=turnv(yaw(s.spot()[1]),np.array([1.,0,0])); d=-n+np.array([0,-tilt,0])-l*SG[sd]*.12 if d is None else np.array(d,'d'); b=np.array([0,1.,0])+l*SG[sd]*(.45 if roll is None else roll); s.way=-n
        s.hand(sd,s.at(p,grip(sd,'pinch',d,b),turn=tr),'pinch',reach,.045,n,look=p if look else None); s.f+=t*FPS; return s
    def touch(s,sd,p,d,b,shape='rim',t=.85,arc=.04,dirn=None,**k): s.way=d; return s.hand(sd,s.at(p,grip(sd,shape,d,b)),shape,t,arc,dirn,**k)   # fingertips on something
    def turns(s,a,t,wide=1.):
        k=[(a,0.)]; x=a; v=0.; way=s.r.choice([-1,1])
        while x<a+t*FPS-12: x+=s.r.uniform(.10,.55)*FPS; d=s.r.uniform(.28,.62)*FPS; w=way*s.r.uniform(.14,.42)*wide*(1 if s.r.random()<.70 else -.6); w=np.clip(v+w,-.55,.55)-v; k.append((x,d,w)); v+=w; x+=d; way=-way if abs(v)>.42 else way
        return lambda idx:sum((q[2]*ease((idx-q[0])/q[1]) for q in k[1:]),np.zeros(len(idx)))
    def push(s,sd,p,f,b,shape='press',deep=.012,t=.62,look=True):   # push something once
        a=s.f+t*FPS; s.way=f; s.hand(sd,s.at(p,grip(sd,shape,f,b),push=lambda idx:-.012+(deep+.012)*np.sin(np.pi*np.clip((idx-a-2)/(.42*FPS),0,1))**2),shape,t,.03,-np.array(f,'d'),look=p if look else None); return s.wait(.5)
    def step(s,x,z,a=None,t=.46):   # a few small steps to stand somewhere else, facing a
        (c,h)=s.spot(); s.steps.append((s.f,x,z,a,t)); d=np.hypot(x-c[0],z-c[1]); n=s.pairs(d,0 if a is None else wrap(a-h)); s.f+=2*n*t*FPS+4; s.where=(np.array([x,z],'d'),h if a is None else a); return s
    def pairs(s,d,a): return max(1,int(np.ceil(d/.27)),int(np.ceil(abs(a)/D_(62))))
    def spot(s): return s.where if s.steps else stance(s.c,-1)
    # ---- things that are carried
    def lend(s,o,fn): s.O.setdefault(o,[]).append((s.f-6,s.f-5,fn,0.)); s.seen.setdefault(o,[]).append([s.f,1e9]); return s
    def move(s,o,fn,t=1.,arc=0.,wait=False): s.O[o].append((s.f,s.f+t*FPS,fn,arc)); s.f+=t*FPS if wait else 0; return s
    def inside(s,o,p,yw=0.,tilt=0.,tip=0.):   # lying in or on another thing
        p=np.array(p,'d'); M=yaw(yw)@rx(tilt)@rz(tip); return lambda idx:(lambda X,Q:(X+turnv(Q,p),Q@M))(*s.thing(o,idx))
    def bring(s,o,fn,**hands):   # walks in with it. hands: L=(spot, reach, back, shape)
        s.O[o]=[(-9,-8,fn,0.)]; s.seen[o]=[[-1,1e9]]; [s.H[k].append((-9,-8,s.grab(o,*h),h[3],0.,np.array((0,1.,0)))) for k,h in hands.items()]; return s
    def grab(s,o,p,d,b,shape,k=None,sd=None):   # k: a disc held between the fingers may tip, the hands only follow that much
        sd=sd or ('L' if p[0]>0 else 'R')
        if k is not None:
            p,R=np.array(p,'d'),grip(sd,shape,d,b)
            def fn(idx): X,M=s.thing(o,idx); Y=yaw(s.BA[idx]); z=np.einsum('nji,nj->ni',Y,M[:,:,2]); t=np.arctan2(-z[:,1],np.hypot(z[:,0],z[:,2])*np.where(z[:,2]<-.35,-1,1)); return X+turnv(M,p),Y@rx(k*np.clip(t,-1.6,1.2))@R
            return fn
        p,R=np.array(p,'d'),grip(sd,shape,d,b); return lambda idx:(lambda X,M:(X+turnv(M,p),M@R))(*s.thing(o,idx))
    def pinch(s,o,p,d,b,shape):   # a spot on a carried thing (p, may move: a function of time), the hand turned as seen from the body
        R=grip('L' if d[0]<0 else 'R',shape,d,b); return lambda idx:(lambda X,M:(X+turnv(M,p(idx) if callable(p) else np.array(p,'d')),yaw(s.BA[idx])@R))(*s.thing(o,idx))
    def take(s,o,t=.8,arc=.03,wait=True,lead=.3,look=True,**hands):   # both hands to a thing
        a=s.f
        for i,(k,h) in enumerate(hands.items()): s.f=a+i*2.5; s.hand(k,s.grab(o,*h),h[3],t,arc,wait=False)
        s.f=a; look and s.look(lambda idx:s.thing(o,idx)[0],lead); s.f+=(t+.12)*FPS if wait else 0; return s
    def gone(s,o): s.seen[o][-1][1]=s.f; return s
    def put(s,p,yw,tilt=0.,tip=0.): p=np.array(p,'d'); M=yaw(yw)@rx(tilt)@rz(tip); return lambda idx:(np.tile(p,(len(idx),1)),np.tile(M,(len(idx),1,1)))   # lying somewhere
    def held(s,p,yw=0.,tilt=0.,tip=0.,wob=None):   # carried in front of the body
        p=np.array(p,'d'); M=yaw(yw)@rx(tilt)@rz(tip)
        def fn(idx): t=idx/FPS; Y=yaw(s.BA[idx]); q=np.tile(p,(len(idx),1))+(0 if wob is None else wob*np.stack([slow(t*1.1,1),slow(t*1.3,2),slow(t*.9,3)],1)); m=M if wob is None else M@rx(.9*wob*8*slow(t*.8,5))@rz(wob*9*slow(t*.7,6)); return s.BX[idx]+turnv(Y,q),Y@m
        return fn
    def thing(s,o,idx):
        q=None
        for a,b,fn,arc in s.O[o]:
            X,M=fn(idx); m=m2q(M); u=ease((idx-a)/(b-a))
            if q is None: P_,q=X,m
            else: m=np.where((m*q).sum(1,keepdims=True)<0,-m,m); P_=P_+(X-P_)*u[:,None]; P_[:,1]+=arc*bump(u); q=nrm(q*(1-u)[:,None]+m*u[:,None])
        return P_,q2m(q)
    def aim(s,sd,idx):   # where this wrist should be, how much it should, and how the fingers are
        n=len(idx); W=np.zeros(n); T=np.zeros((n,3)); q=np.zeros((n,4)); A=np.zeros((n,3)); C=np.tile(np.array(SHAPE['free'],'d'),(n,1))
        for a,b,fn,shape,arc,dr in s.H[sd]:
            if idx[-1]<a: continue
            u=ease((idx-a)/(b-a)); C=C+(np.array(SHAPE[shape])-C)*ease((idx-a)/(b-a)*1.0)[:,None]
            if fn is None: W=W*(1-u); continue
            X,M=fn(idx); X=X-turnv(M,TOUCH[sd,shape]); m=m2q(M); m=np.where((m*q).sum(1,keepdims=True)<0,-m,m); w0=W*(1-u); W2=w0+u; k=(u/np.maximum(W2,1e-9))[:,None]; k=np.where(W2[:,None]<1e-9,1,k); T=T+(X-T)*k; q=nrm(np.where(np.abs(q).sum(1,keepdims=True)<1e-9,m,q*(1-k)+m*k)); A=A+dr*(arc*bump(u))[:,None]; W=W2
        q=np.where(np.abs(q).sum(1,keepdims=True)<1e-9,np.array([0,0,0,1.]),q); return T+A,q,W,C
    # ---- standing: feet, hips, back and head for the time since the last step
    def settle(s):
        f0=len(s.c); n=int(round(s.f))-f0
        if n<=0: s.steps=[]; return s
        idx=np.arange(f0,f0+n); t=(idx-f0+1)/FPS; L=s.c.cut(f0-1,f0); X0=fk(L.R,L.hip)[0]; S0=soles(L,X0[None]); F={}; C={}
        for k in 'LR': C[k]=np.tile(S0[k][0][0].mean(0)[[0,2]],(n,1)); g=S0[k][1][0][:,2]; F[k]=np.full(n,np.arctan2(g[0],g[2]))
        F['R']+=2*np.pi*np.round((F['L'][0]-F['R'][0])/(2*np.pi)); up={k:np.zeros(n) for k in 'LR'}; tip={k:np.zeros(n) for k in 'LR'}; w=np.full(n,.5); con=np.ones((n,4)); half=np.linalg.norm(C['L'][0]-C['R'][0])
        for f,x,z,a,dt in s.steps:   # small steps, the nearer foot first
            i=int(np.clip(round(f)-f0,0,n-1)); c0=(C['L'][i]+C['R'][i])/2; a0=(F['L'][i]+F['R'][i])/2; a=a0 if a is None else a0+wrap(a-a0); e=np.array([x,z])-c0; m=s.pairs(np.linalg.norm(e),a-a0); l1=np.array([np.cos(a0),-np.sin(a0)]); first=('L' if a>a0 else 'R') if abs(a-a0)>.5 else 'L' if e@l1>=0 else 'R'; f_=f-f0; st=C['L'][i]-C['R'][i]; ahead=np.clip(st@np.array([np.sin(a0),np.cos(a0)]),-.05,.05)
            for j in range(m):
                for k in(first,'R' if first=='L' else 'L'):
                    aj=a0+(a-a0)*(j+1)/m; l1=np.array([np.cos(aj),-np.sin(aj)]); fw=np.array([np.sin(aj),np.cos(aj)]); g=c0+e*(j+1)/m+l1*SG[k]*.125+fw*SG[k]*ahead*.5; u=ease((idx-f0-f_)/(dt*FPS*.86)); raw=np.clip((idx-f0-f_)/(dt*FPS*.86),0,1); far=np.linalg.norm(g-C[k][min(n-1,int(max(0,f_)))]); C[k]=C[k]*(1-u)[:,None]+g*u[:,None]; ang=a0+(a-a0)*(j+1)/m+SG[k]*.10; F[k]=F[k]*(1-u)+ang*u; h=bump(raw); up[k]=up[k]+.042*min(1,far/.12+.25)*h; tip[k]=tip[k]+.26*h*(1-raw)-.10*h*raw; on=(raw>0)&(raw<1); con[on,(0 if k=='L' else 2):(2 if k=='L' else 4)]=0; far_=(idx-f0>f_-5)&(idx-f0<f_+dt*FPS*.80); w=np.where(far_,.10 if k=='L' else .90,w); f_+=dt*FPS
        w=blur(w[:,None],4.5)[:,0]; a=blur(((F['L']+F['R'])/2)[:,None],4)[:,0]; base=blur(C['L']*w[:,None]+C['R']*(1-w)[:,None],2.5); f_=np.stack([np.sin(a),0*a,np.cos(a)],1); l_=np.stack([np.cos(a),0*a,-np.sin(a)],1)
        out=1-ease(t/.95); H0=np.stack([base[:,0],np.full(n,STAND),base[:,1]],1)-f_*.018; m0=(S0['L'][0][0].mean(0)+S0['R'][0][0].mean(0))/2; m0[1]=0; b0=np.array([base[0,0],0,base[0,1]]); s.BX=np.r_[s.BX,H0+(s.BX[-1]-H0[0])*out[:,None]]; s.BA=np.r_[s.BA,a+(s.BA[-1]-a[0]-2*np.pi*np.round((s.BA[-1]-a[0])/(2*np.pi)))*out+2*np.pi*np.round((s.BA[-1]-a[0])/(2*np.pi))]
        aim={k:s.aim(k,idx) for k in 'LR'}; G,GW=s.gaze(idx); step=5; gi=np.unique(np.r_[np.arange(0,n,step),n-1]); x=np.zeros(5); xs=[]
        for i in gi:   # the back is a moment ahead of the hand
            q=min(n-1,i+4); T=[aim[k][0][q] for k in 'LR']; W=[aim[k][2][q] for k in 'LR']; hd=H0[q]+np.array([0,.62,0]); g=G[q]-hd; x=lean(T,W,a[q],H0[q],x,np.arctan2(g[0],g[2]) if GW[q]>.3 else None,s.r,s.easy,s.room); xs.append(x)
        xs=np.array(xs); x=np.stack([np.interp(np.arange(n),gi,xs[:,j]) for j in range(5)],1); x=blur(x,6.0); T_=t+f0/FPS; sd=s.seed
        wt=np.zeros(n); k=0; q=2.5+3*s.r.random(); lv=0.   # weight from one leg to the other now and then
        while q<t[-1]-1.5: nv=s.r.choice([-1,0,1])*s.r.uniform(.5,1); wt=wt+(nv-lv)*ease((t-q)/1.5); lv=nv; q+=s.r.uniform(4.5,9)
        live=1-out; p=x[:,0]+live*(.045+.010*slow(T_*.9,sd)+.006*np.sin(T_*2*np.pi/3.9)); si=x[:,1]+live*(.012*slow(T_*.7,sd+2)-.018*wt); tw=x[:,2]+live*.022*slow(T_*.55,sd+4); fw=x[:,3]+live*.007*slow(T_*.8,sd+5); sw=x[:,4]+live*(.022*wt+.006*slow(T_*.6,sd+6))
        hip=H0+f_*(fw-.06*np.sin(p))[:,None]+l_*sw[:,None]; hip[:,1]-=.010*np.abs(np.sin(p))+.006*np.abs(wt); hip=hip+(L.hip[0]-H0[0])*out[:,None]
        R=np.empty((n,nB,3,3)); D=chest(p,si,tw,a); rel={j:yaw(-s.BA[f0-1])@L.R[0,j]@BR[j].T for j in range(nB)}; Q0=np.array([0,0,0,1.])
        def ease_in(j,M):   # from how he stood when he stopped, into this
            q=m2q(rel[j][None])[0]; q=q if q[3]>0 else -q; Y=yaw(s.BA[f0:f0+n]); E=Y@q2m(np.stack([slerp(Q0,q,k) for k in out]))@np.swapaxes(Y,1,2); return E@M
        for nm in('hips','spine1','spine2','spine3'): R[:,BI[nm]]=ease_in(BI[nm],D[nm])@BR[BI[nm]]
        X=hip
        for nm,q in CH[1:]: X=X+turnv(R[:,BI[q]],BOFF[BI[nm]])
        nk=X+turnv(R[:,BI['spine3']],BOFF[BI['neck']]); g=G-(nk+np.array([0,.13,0])); py=a+tw; ry=np.clip(wrap(np.arctan2(g[:,0],g[:,2])-py),-1.15,1.15); rp=np.clip(-np.arctan2(g[:,1],np.hypot(g[:,0],g[:,2])),-.45,.95); ry=ry*GW; rp=rp*GW+(1-GW)*.10; ry=blur(ry[:,None],2.6)[:,0]+live*.03*slow(T_*.8,sd+8); rp=blur(rp[:,None],2.6)[:,0]+live*.02*slow(T_*.95,sd+9)
        R[:,BI['neck']]=ease_in(BI['neck'],yaw(py+.45*ry)@rx(.45*p+.40*rp))@BR[BI['neck']]; R[:,BI['head']]=ease_in(BI['head'],yaw(py+ry)@rx(rp)@rz(-.05*ry))@BR[BI['head']]
        for k in 'LR':
            i=BI['foot.'+k]; Fm=yaw(F[k])@rx(tip[k]); q=m2q((yaw(-F[k][0])@S0[k][1][0])[None])[0]; q=q if q[3]>0 else -q; Fm=Fm@q2m(np.stack([slerp(Q0,q,v) for v in 1-ease(t/.35)])); R[:,i]=Fm@FY[k]@BR[i]; R[:,BI['toe.'+k]]=Fm@FY[k]@BR[BI['toe.'+k]]; m=SOLE[k].mean(0); an=np.stack([C[k][:,0],up[k],C[k][:,1]],1)-turnv(Fm,np.tile(m,(n,1))); y0=X0[i]; an=an+(y0-an[0])*(1-ease(t/.35))[:,None]*(con[:,0 if k=='L' else 2]>.5)[:,None]; C[k]=an
            for nm in('clav.','arm.','fore.','hand.'): R[:,BI[nm+k]]=0
            for nm in('leg.','shin.'): R[:,BI[nm+k]]=yaw(a)@BR[BI[nm+k]]
            R[:,BI['clav.'+k]]=ease_in(BI['clav.'+k],D['spine3'])@BR[BI['clav.'+k]]; sh=X+turnv(R[:,BI['spine3']],BOFF[BI['clav.'+k]])+turnv(R[:,BI['clav.'+k]],BOFF[BI['arm.'+k]]); g=SG[k]; Yb=yaw(a+.6*tw); r0=yaw(-s.BA[f0-1])@(X0[HB[k]]-X0[BI['arm.'+k]]); rn=np.array([g*.085,-.530,.050]); rl=r0*out[:,None]+rn*(1-out)[:,None]; to=sh+turnv(Yb,rl); to=blur(to,2.5)
            R[:,BI['arm.'+k]]=yaw(a)@BR[BI['arm.'+k]]; R[:,BI['fore.'+k]]=yaw(a)@BR[BI['fore.'+k]]; hn=hrot((g*.10,-1,.16),(g*.92,0,.42)); q0,q1=m2q((yaw(-s.BA[f0-1])@L.R[0,HB[k]])[None])[0],m2q(hn[None])[0]; q0=q0 if q0@q1>0 else -q0; R[:,HB[k]]=yaw(a)@q2m(np.stack([slerp(q1,q0,v) for v in out])); XX=fk(R,hip); el0=yaw(-s.BA[f0-1])@(X0[BI['fore.'+k]]-X0[BI['arm.'+k]]); el=el0*out[:,None]+np.array([g*.22,-.5,-.45])*(1-out)[:,None]; H_=R[:,HB[k]].copy(); R=limb(R,XX,'arm.'+k,'fore.'+k,'hand.'+k,to,keep=XX[:,BI['arm.'+k]]+turnv(yaw(a),el)); R[:,HB[k]]=H_
        c=legs(Clip(R,hip,con),C); s.c=cat(s.c,c); s.steps=[]; return s
    def gaze(s,idx):   # what the eyes are on, and how much that decides
        n=len(idx); W=np.zeros(n); G=s.BX[idx]+turnv(yaw(s.BA[idx]),np.array([0,.45,1.6]))
        for a,b,fn in s.G:
            if idx[-1]<a: continue
            u=ease((idx-a)/(b-a)); g=fn(idx); G=G+(g-G)*u[:,None]; W=W+(1-W)*u
        return G,W
    # ---- the end: feet held still, arms brought to their goals
    def finish(s,tuck=None):
        s.settle(); w=np.zeros(len(s.BA)); k=np.arange(len(w))
        for q in [e for l in s.lp for e in l]: w=np.maximum(w,np.exp(-((k-q)/11)**4))   # where standing turns into walking, what he carries keeps flowing
        w=blur(w[:,None],3); s.BX=s.BX*(1-w)+blur(s.BX,7)*w; s.BA=s.BA*(1-w[:,0])+blur(s.BA[:,None],7)[:,0]*w[:,0]
        c=clear(s.c); c=tuck(c,s.marks) if tuck else c; n=len(c); idx=np.arange(n); R=c.R.copy(); X=fk(R,c.hip); ex={}; rep=[]
        for k in 'LR':
            T,q,W,C=s.aim(k,idx); ex['i'+k],ex['o'+k]=C[:,0],C[:,1]; A,F_,H_=BI['arm.'+k],BI['fore.'+k],HB[k]; hf=R[:,H_].copy(); w=W[:,None]; to=X[:,H_]*(1-w)+T*w; g=SG[k]; Y=yaw(s.BA)
            cl=BI['clav.'+k]; v=to-X[:,cl]; u=X[:,A]-X[:,cl]; far=np.clip((np.linalg.norm(to-X[:,A],axis=1)/LA-.84)/.16,0,1)*.30*W; ax=np.cross(u,v); R[:,cl]=axis(ax,far)@R[:,cl]; X=fk(R,c.hip)
            keep=X[:,A]+(X[:,F_]-X[:,A])*(1-w)+turnv(Y,np.array([g*.50,-1.,-.42]))*.28*w; R=limb(R,X,'arm.'+k,'fore.'+k,'hand.'+k,to,keep=keep,far=.9985); q0=m2q(hf); q0=np.where((q0*q).sum(1,keepdims=True)<0,-q0,q0); Hq=q2m(np.stack([slerp(a_,b_,x_) for a_,b_,x_ in zip(q0,q,W)])); X=fk(R,c.hip)
            # half of the hand's roll happens in the forearm
            d=nrm(X[:,H_]-X[:,F_]); rest_=BR[F_].T@BR[H_]; e=np.swapaxes(R[:,F_]@rest_,1,2)@Hq; P0=R[:,F_]@rest_; z0=P0[:,:,2]; z1=Hq[:,:,2]; z0=nrm(z0-d*(z0*d).sum(1,keepdims=True)); z1=nrm(z1-d*(z1*d).sum(1,keepdims=True)); an=np.arctan2((np.cross(z0,z1)*d).sum(1),(z0*z1).sum(1)); R[:,F_]=axis(d,blur((np.clip(np.unwrap(an),-1.9,1.9)*.5*W)[:,None],1.5)[:,0])@R[:,F_]; R[:,H_]=Hq; X=fk(R,c.hip)
            miss=np.linalg.norm(X[:,H_]-T,axis=1); bend=np.degrees(np.arccos((Hq[:,:,1]*d).sum(1).clip(-1,1)))
            s.bend=getattr(s,'bend',{}); s.bend[k]=(float(np.where(W>.6,bend,0).max()),round(float(np.where(W>.6,bend,0).argmax()/FPS),1))
            for sd,f in s.holds:
                if sd==k: i=min(n-1,int(round(f))+2); rep.append((round(f/FPS,1),k,round(1000*miss[i]),round(bend[i]),round(float(np.linalg.norm(T[i]-X[i,A])/LA),2)))
        s.rep=sorted(rep)
        for o in s.O: P_,M=s.thing(o,idx); q=cont(m2q(M)); on=sum(((idx>=a)&(idx<b)) for a,b in s.seen[o]).astype('d'); ex.update({o+'.x':P_[:,0],o+'.y':P_[:,1],o+'.z':P_[:,2],o+'.a':q[:,0],o+'.b':q[:,1],o+'.c':q[:,2],o+'.d':q[:,3],o+'.on':on})
        if s.pen:
            H_=HB['R']; tipp=X[:,H_]+turnv(R[:,H_]@BR[H_].T@RA[I['hand.R']] if False else Hq,TOUCH['R','pen']); up_=nrm(turnv(Hq,np.array([-.030,.030,.004])-TOUCH['R','pen']*.55)); q=cont(m2q(between(np.array([0,1.,0]),up_))); ex.update({'pen.'+k:v for k,v in zip('xyzabcd',[*tipp.T,*q.T])}); ex['pen.on']=(sum((idx>=a)&(idx<b) for a,b in s.pen)>0).astype('d')
        s.R=Clip(R,c.hip,c.con); s.ex=ex; return s.R,ex
