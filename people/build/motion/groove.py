# groove.py [name ...]   The masked player away from his synth, just feeling the music: calm, loose, nothing big. He steps back into the open space behind the desk, his weight goes from foot to foot,
# his knees and shoulders give a little on every slow beat, his arms hang and follow. Now and then a hand rests at his pocket, or floats in front of him and pats along. Then he steps up to the keys again.
# Everything counts in slow beats (two beats of the song), and whatever goes down is lowest right on one. The page plays it at the song's tempo and adds his nod on the same beat (site/src/player.js)
from stroll import *; from act import *; from desk import FEET
OUT=P+'/mocap/groove/'; SLOW=.75; Z0=-1.46; B0=1.05   # SLOW: seconds from one slow beat to the next in these recordings. Z0: how far back he stands. B0: when the first one comes
down=lambda q:np.where(q<.55,.5+.5*np.cos(np.pi*q/.55),.5-.5*np.cos(np.pi*(q-.55)/.45))   # 1 right on the beat, and a little quicker on the way down than on the way up
def hits(n,A,late=0.): m=n-late; return down(m%1)*np.asarray(A,'d')[np.clip(np.floor(m+.45).astype(int),0,len(A)-1)]   # A: how strong each beat is
def glide(n,V,late=0.,a=.10):   # from what it is on one beat to what it is on the next, there just in time
    V=np.asarray(V,'d'); m=np.clip(n-late,0,len(V)-1.0001); k=np.floor(m).astype(int); q=np.clip((m-k-a)/(1-a),0,1); e=.5-.5*np.cos(np.pi*q); return V[k]*(1-e)+V[k+1]*e
def drift(T,s,every=5.): return slow(T*2*np.pi/every,s)   # slow, and never twice the same
def swing(a_s,z=.34,w=6.6):   # an arm that hangs, moved only by its shoulder. a_s: how the shoulder speeds up (metres a second, each second). Gives an angle
    dt=1/FPS/4; u=np.repeat(a_s,4); th=v=0.; o=np.empty(len(u))
    for i,a in enumerate(u): v+=dt*(-w*w*th-2*z*w*v-a/.45); th+=dt*v; o[i]=th
    return o[::4]
acc=lambda x:np.gradient(np.gradient(blur(x[:,None],1.6)[:,0]))*FPS*FPS
def reach(S,G,w):   # upper arm and forearm so that the palm is at G; w: where the elbow goes
    a,b=UPA,FOA+PALM; d=G-S; r=np.linalg.norm(d,axis=1); q=np.clip(r,.34*(a+b),.985*(a+b)); dn=nrm(d); w=nrm(w-dn*(w*dn).sum(1,keepdims=True)); co=np.clip((a*a+q*q-b*b)/(2*a*q),-1,1); el=dn*(a*co)[:,None]+w*(a*np.sqrt(1-co*co))[:,None]; return nrm(el),nrm(dn*q[:,None]-el)
HOLD={'hang':(-22.,.24,.36),'pocket':(-14.,.40,.55),'feel':(-20.,.42,.56)}   # how the hand is turned and how far the fingers are bent, for each thing an arm does
def arms(p,n,hold,A):   # hold[k]: what that arm does on each slow beat
    N=len(n); T=p['T']; R,C,Hd=trunk(p); hip=np.stack([p['x'],np.zeros(N),np.zeros(N)],1); X=fk(R,hip); Y=yaw(D_(p['turn'])); Yp=yaw(D_(p['hips'])); W={}
    for k,g in SG.items():
        S=X[:,BI['arm.'+k]]; s=ord(k); side=swing(acc(S[:,0])); fore=swing(acc(S[:,2]))+D_(2.6)*g*np.sin(np.pi*(n-.22))*p['sway']; side,fore=side.clip(-.16,.16),fore.clip(-.20,.20); bob=hits(n,A,.10)
        v=lambda a,b,c:np.broadcast_to(np.array([a,b,c],'d'),(N,3)); o={}
        u=turnv(Y,np.stack([g*.165+side+.012*drift(T,s),np.full(N,-.97),-.045+fore+.014*drift(T,s+3)],1)); f=turnv(Y,np.stack([g*.02+.75*side,np.full(N,-.93),.33+1.35*fore+.030*bob+.02*drift(T,s+5)],1)); o['hang']=(nrm(u),nrm(f))
        o['pocket']=reach(S,hip+turnv(Yp,v(g*.205,-.060,.050)),turnv(Y,v(g*.62,-.25,-.74)))
        G=v(g*.200,.235,.375)+np.stack([.018*glide(n,p['W'],.12)+.010*drift(T,s+1),-.036*hits(n,A,.05)+.012*drift(T,s+2),.012*drift(T,s+4)],1); o['feel']=reach(S,hip+turnv(Y,G),turnv(Y,v(g*.34,-1.,-.40)))   # his elbow stays by his ribs, a loose, half closed hand in front of it
        w={a:blur(np.interp(n,np.arange(len(hold[k])),[float(h==a) for h in hold[k]])[:,None],12.)[:,0] for a in HOLD}; z=sum(w.values()); w={a:b/z for a,b in w.items()}   # no hurry: from one resting place to the next an arm takes about two slow beats
        p['up'+k]=nrm(sum(o[a][0]*w[a][:,None] for a in HOLD)); p['lo'+k]=nrm(sum(o[a][1]*w[a][:,None] for a in HOLD)); p['roll'+k]=sum(w[a]*HOLD[a][0] for a in HOLD)+3*drift(T,s+6)
        c=sum(w[a][:,None]*np.array(HOLD[a][1:]) for a in HOLD); p['fall'+k]=1-.85*w['feel']; p['fing'+k]=c+np.stack([.030*drift(T,s+7,3.),.035*drift(T,s+8,3.4)],1)+(w['feel']*.05*hits(n,A,.02))[:,None]; W[k]=w
    return W
def sole(k,x,z,a): m=yaw(D_(a))@(MID[k]*[1,0,1]); return (SX+x+m[0],z+m[2],a)   # the middle of a sole, from where its ankle is (desk.py)
DESK={k:sole(k,*FEET[k]) for k in 'LR'}
def near(p,w):   # close to the table his arms hang straight down, clear of its edge
    for k,g in SG.items(): p['up'+k]=nrm(p['up'+k]*(1-w)[:,None]+np.array([g*.20,-.97,-.13])*w[:,None]); p['lo'+k]=nrm(p['lo'+k]*(1-w)[:,None]+np.array([g*.05,-.98,.12])*w[:,None]); p['roll'+k]=p['roll'+k]*(1-w)-16*w
LOOK=dict(ahead=(0,6,0),down=(0,17,0),left=(26,6,2),right=(-26,6,-2),up=(5,-5,3),easyL=(11,4,4),easyR=(-11,4,-4),inL=(8,14,4),inR=(-8,14,-4),roomL=(38,3,0),roomR=(-38,3,0))
# One line for each stretch: slow beats, what his weight does (rock: over to the other foot every time, slow: every second time, L or R: he stands on that leg and the other heel goes with the beat), how much of all this,
# right hand, left hand, which way he is turned, where he looks
V={
 'rock':(3,[(4,'slow',.8,'hang','hang',0,'ahead'),(8,'rock',1.,'hang','hang',-7,'easyR'),(5,'rock',1.05,'feel','hang',5,'inL'),(3,'rock',.95,'hang','hang',5,'easyL'),(6,'slow',.85,'hang','hang',8,'left'),(6,'slow',1.,'hang','pocket',0,'down')]),
 'lean':(8,[(4,'slow',.8,'hang','hang',0,'ahead'),(8,'R',.85,'hang','pocket',11,'easyL'),(8,'slow',1.,'hang','hang',-3,'inR'),(8,'L',.85,'pocket','hang',-12,'right'),(4,'rock',.95,'hang','hang',0,'ahead')]),
 'pockets':(5,[(4,'slow',.8,'hang','hang',0,'down'),(10,'slow',1.,'pocket','pocket',3,'ahead'),(8,'rock',1.,'hang','hang',-8,'easyR'),(8,'R',.85,'hang','pocket',9,'left')]),
 'hand':(12,[(4,'rock',.8,'hang','hang',0,'ahead'),(5,'slow',1.,'hang','feel',-6,'inR'),(3,'slow',1.,'hang','hang',-6,'ahead'),(8,'rock',1.05,'hang','hang',3,'up'),(5,'R',.9,'feel','pocket',10,'easyL'),(4,'R',.9,'hang','pocket',10,'ahead'),(4,'slow',.9,'hang','hang',0,'ahead')]),
 'idle':(21,[(5,'R',.22,'hang','pocket',9,'roomL'),(5,'R',.18,'hang','pocket',6,'down'),(6,'L',.22,'hang','hang',-10,'roomR'),(5,'L',.18,'pocket','hang',-4,'ahead'),(5,'R',.20,'pocket','pocket',4,'up')]),
 'wait':(34,[(6,'L',.20,'pocket','hang',-9,'right'),(6,'R',.22,'hang','hang',7,'ahead'),(5,'R',.18,'hang','hang',10,'roomL'),(6,'L',.20,'pocket','pocket',-3,'down')])}
QUIET=('idle','wait')   # for when no music plays
GO,COME=4,5   # slow beats it takes him to step back, and to step up again
def perform(n_):   # the whole visit to the open space, as curves for act()
    seed,plan=V[n_]; rng=np.random.default_rng(seed); quiet=n_ in QUIET; K=GO+sum(s[0] for s in plan)+COME; T=np.arange(0,B0+(K-1)*SLOW+.95,1/FPS); n=(T-B0)/SLOW; N=len(T); m=1 if seed%2 else -1
    W=np.zeros(K+1); A=np.zeros(K+1); far=np.zeros(K+1); hold={'L':['hang']*(K+1),'R':['hang']*(K+1)}; turn=[]; looks=[]; tapL=np.zeros(K+1); tapR=np.zeros(K+1); st={'R':[DESK['R']],'L':[DESK['L']]}; dt=.42/SLOW
    W[:GO]=[-1,1,-1,1]; far[:GO]=[.075,.072,.070,.062]; A[:GO]=[.35,.45,.55,.65] if not quiet else .25; t_=lambda k:B0+k*SLOW; at_={'R':(-.150,Z0-.02,-15),'L':(.110,Z0+.02,12)}
    step=lambda k,f,x,z,a,d=.42:(st[f].append((t_(k)-d,t_(k),x,z,a)),at_.__setitem__(f,(x,z,a)))
    step(0,'R',-.155,-1.00,-15); step(1,'L',.105,-1.27,12); step(2,'R',*at_['R'][:0],-.158,Z0-.03,-15); step(3,'L',.112,Z0+.02,12); looks+=[(0,0,17,0),(1.5,*LOOK['down'])]; turn+=[(0,0),(3,0)]; k=GO; side=1.
    for c,how,big,rh,lh,tu,lk in plan:   # each stretch begins with his weight wherever it is
        for i in range(c):
            j=k+i; prev=W[j-1] or 1.
            if how=='rock': W[j]=-np.sign(prev)*rng.uniform(.82,1.12); far[j]=.027
            elif how=='slow': W[j]=(-np.sign(prev) if i%2==0 else np.sign(prev))*rng.uniform(.85,1.1); far[j]=.031
            else: s=1. if how=='L' else -1.; W[j]=s*rng.uniform(.86,1.); far[j]=.042; (tapR if s>0 else tapL)[j]=0 if i==0 or i==c-1 else rng.uniform(.75,1.05)*(1 if big>.5 else 0)
            A[j]=big*(rng.uniform(.80,1.12) if rng.random()>.14 else .45); hold['R'][j],hold['L'][j]=rh,lh
        y,x,z=LOOK[lk]; turn+=[(k+.4,tu),(k+c-1,tu*rng.uniform(.6,1.))]; looks+=[(k+.7,y,x,z)]; q=k+.7+rng.uniform(2.5,4)
        while q<k+c-1.6: looks.append((q,y+rng.uniform(-7,7),x+rng.uniform(-4,5),z+rng.uniform(-2,2))); q+=rng.uniform(2.2,4.2)
        # he shifts a foot now and then, when his weight is on the other one: never more than a hand's width
        b=[j for j in range(k+1,k+c-1) if W[j-1]*W[j]<0]
        if b:
            j=int(rng.choice(b)); f='R' if W[j]<0 else 'L'; x0=SX+(-.13 if f=='R' else .135); step(j,f,x0+rng.uniform(-.028,.028),Z0+rng.uniform(-.055,.055),(-15 if f=='R' else 13)+tu*.5+rng.uniform(-4,4),.36)
        k+=c
    # up to the keys again. The last two steps are the ones he plays on
    s=np.sign(W[k-1]) or 1.; f1,f2=('R','L') if s>0 else ('L','R'); sg=-s; x1={'R':-.150,'L':.100}; far[k:]=.066; far[k+3:]=.030; A[k:]=.45 if not quiet else .22; A[k+3:]=.25; W[k:k+4]=[sg,-sg,sg,-sg]; W[k+4:]=0
    step(k,f1,x1[f1],-1.12,at_[f1][2]*.8); step(k+1,f2,x1[f2],-.86,at_[f2][2]*.8); step(k+2,f1,*DESK[f1],.40); step(k+3,f2,*DESK[f2],.36); turn+=[(k,0),(K,0)]; looks+=[(k+.3,0,12,0),(k+2.2,0,20,0),(K,0,21,0)]
    p=dict(T=T,beat=B0,knee=10.5,W=W,K=K,back=k); xc=SX-.004; g=lambda K_,s:blur(keys(K_,n)[:,None] if np.ndim(K_[0])==1 and len(K_[0])==2 else keys(K_,n),s); big_=np.interp(n,np.arange(K+1),A)
    way=glide(n,W*far); p['x']=blur((xc+way+.0045*drift(T,seed+1,6.))[:,None],1.2)[:,0]; sw=lambda late:glide(n,W*np.clip(far/.030,0,1.35),late); u=.55+.45*big_ if not quiet else .5+0*big_; p['sway']=sw(.0)*0+u
    p['lean']=(2.9*sw(.07)*u+.7*drift(T,seed+2,7.)); p['tilt']=2.6*sw(.12)*u+.5*drift(T,seed+3,8.); p['turn']=g(turn,9.)[:,0]+3.2*sw(.10)*u+1.1*drift(T,seed+4,8.); p['hips']=g(turn,9.)[:,0]*.72+.6*drift(T,seed+4,8.)
    p['bow']=3.4+2.3*hits(n,A,.06)+.8*drift(T,seed+5,9.); br=np.sin(2*np.pi*T/4.1+seed); p['shrug']=1.2*br*(1. if quiet else .5)+3.0*(1-hits(n,np.ones(K+1),.07))*np.clip(big_,0,1.1)*(0 if quiet else 1); p['dip']=12.5*hits(n,A)+(0 if quiet else 1.2)
    p['tap']={k_:9.5*(1-hits(n,np.ones(K+1),.0))*np.interp(n,np.arange(K+1),q) for k_,q in(('L',tapL),('R',tapR))}
    hd=g(looks,6.); p['head']=hd+np.stack([1.6*drift(T,seed+6,6.),1.0*drift(T,seed+7,5.),2.4*sw(.16)*u],1); p['turn']+=.16*blur(hd[:,:1],8)[:,0]*(1-ease((n-k)/1.5)); p['steps']=st; p['w']=arms(p,n,hold,A)
    a,b=1-ease((T-.55)/.95),ease((T-t_(k+1.6))/1.4); w=np.maximum(a,b); p['bow']=p['bow']*(1-w)+8*w; p['shrug']*=1-w
    for q in('turn','hips','lean','tilt'): p[q]=p[q]*(1-w)
    p['head']=p['head']*(1-w)[:,None]+np.array([0,21,0])*w[:,None]; near(p,np.maximum(1-ease((T-1.15)/.8),ease((T-t_(k+1.8))/.8))); p['mid']=(t_(GO-1)+.15,t_(k)-.42); return p
def hands(c,reach_):   # on their way between the synth and his sides his hands go straight back over the edge of the table until the fingers are clear of it, and only then down
    R=c.R.copy(); d=desk(1)
    for a,b,out in reach_:
        m=np.arange(max(a,0),min(b,len(c))); u=(m-a)/(b-a-1); u=u if out else 1-u; v=ease(u/.56)[:,None]; w=1-ease((u-.50)/.44); e=ease(u/.30)*(1-ease((u-.62)/.36))
        for k,g in SG.items():
            X=fk(R,c.hip); H=BI['hand.'+k]; A_,F=BI['arm.'+k],BI['fore.'+k]; hz=c.hip[m,2]; p0=np.array(HAND[k]); p2=np.stack([np.full(len(m),SX+g*.285),np.full(len(m),p0[1]+.015),np.minimum(-.575,hz-.015)],1); p1=(p0+p2)/2+[g*.02,.035,0]; way=(1-v)**2*p0+2*v*(1-v)*p1+v*v*p2; goal=way*w[:,None]+X[m,H]*(1-w)[:,None]
            Y=yaw(np.arctan2(*(R[m,BI['spine3']]@BR[BI['spine3']].T)[:,[0,2],2].T)); own=nrm(X[m,F]-X[m,A_]); rib=nrm(np.einsum('nij,j->ni',Y,np.array([g*.24,-.60,-.62]))); keep=X[m,A_]+own*(1-e)[:,None]+rib*e[:,None]
            r=limb(R[m],X[m],'arm.'+k,'fore.'+k,'hand.'+k,goal,keep=keep); q0=np.repeat(m2q(d.R[:,H]),len(m),0); q1=m2q(R[m,H]); r[:,H]=q2m(slerp(q1,q0,1-ease((u-.44)/.46))); R[m]=r
    return Clip(R,c.hip,c.con)
def write(n,c,ex,marks,b0): os.makedirs(OUT,exist_ok=True); np.savez(OUT+n+'.npz',q=np.stack([cont(m2q(c.R[:,i])) for i in range(nB)],1).astype('f4'),hip=c.hip.astype('f4'),con=c.con>.5,marks=json.dumps(marks,default=float),beat=np.array([b0,SLOW]),**ex)
def make(n):
    t=time.time(); p=perform(n); c=act(p); j=Stroll.__new__(Stroll); A=desk(4); m=len(A); back=[]; k=30; c=softjoin(A,c,k); back.append((m-1,m-1+36,True)); f=len(c); h=30; c=softjoin(c,desk(h+6),h,.0); back.append((f-1-14,f-1+26,False)); c=clear(c); c=hands(c,back); c=j.ends(c); N=len(c); ex={}
    for s in 'LR':
        v=np.vstack([np.tile([.16,.20],(m-1,1)),p['fing'+s],np.tile([.16,.20],(N,1))])[:N]; w=1-ease((np.arange(N)-f+20)/30); v=v*w[:,None]+np.array([.16,.20])*(1-w)[:,None]; v=blur(v,1.5); ex['i'+s],ex['o'+s]=v[:,0],v[:,1]
    o=(m-1)/FPS; a,b=p['mid']; write(n,c,ex,[('walk',.6,round(a+o-.6,2),(0,0)),('walk',round(b+o,2),3.2,(0,0))],o+B0)
    X=fk(c.R,c.hip); H=X[:,[BI['hand.L'],BI['hand.R']]]; v=np.linalg.norm(np.diff(H-c.hip[:,None],axis=0),axis=2)*FPS; i,j_=int((a+o)*FPS),int((b+o)*FPS); q=c.hip[i:j_]; y=c.hip[:,1]; bt=[(o+B0+k*SLOW)*FPS for k in range(GO,p['back'])]; lows=[(lambda s:s+int(np.argmin(y[s:s+15])))(int(round(b_))-7) for b_ in bt]; off=np.array(lows)-np.array(bt)
    low=[round(float(H[a_:b_][H[a_:b_][:,:,2]>-.40][:,1].min()),3) if (H[a_:b_][:,:,2]>-.40).any() else 9 for a_,b_,_ in back]
    return '%s: %.1f s, feet slide %.3f, hips x %.2f..%.2f z %.2f..%.2f, give %.0f mm, lowest %+.0f ms from the beat (spread %.0f), hands over the table never under %s, fastest hand against his hips %.2f m/s in the open (95%%: %.2f), %d steps; %.1f s'%(n,N/FPS,skate(c),q[:,0].min(),q[:,0].max(),q[:,2].min(),q[:,2].max(),np.median([y[max(0,s-10):s+10].max()-y[s] for s in lows])*1000,off.mean()/FPS*1000,off.std()/FPS*1000,low,v[i:j_].max(),np.percentile(v[i:j_],95),sum(len(p['steps'][k])-1 for k in 'LR'),time.time()-t)
def quick():   # somebody pressed play while he was away: three easy steps and his hands are on the keys, before the camera gets there
    b=.50; q=.50; s=[b+i*q for i in range(5)]; T=np.arange(0,3.2,1/FPS); n=(T-b)/q; N=len(T); K=9; p=dict(T=T,beat=b,knee=10.5,W=np.array([1,-1,1,-1,0,0,0,0,0.]),sway=np.full(N,.5)); k=lambda *K_:keys(K_,T); z=np.zeros(N)
    p['steps']=dict(L=[(.112,Z0+.02,12),(s[1]-.40,s[1],.10,-.98,10),(s[3]-.36,s[3],*DESK['L'])],R=[(-.158,Z0-.03,-15),(s[0]-.40,s[0],-.15,-1.18,-13),(s[2]-.40,s[2],*DESK['R'])]); p['x']=k((0,.02),(s[0],-.08),(s[1],.03),(s[2],-.08),(s[3],.0),(3.2,SX)); p.update(dip=z+1.,turn=z.copy(),hips=z.copy(),lean=z.copy(),tilt=z.copy(),bow=z+3.5,head=np.stack([z,z+9,z],1)); arms(p,n,{'L':['hang']*K,'R':['hang']*K},np.zeros(K))
    w=ease((T-.7)/1.1); p['bow']=p['bow']*(1-w)+8*w; p['head']=p['head']*(1-w)[:,None]+np.array([0,21,0])*w[:,None]; near(p,ease((T-.5)/.6)); f=int((s[3]+.06)*FPS); c=act(p).cut(0,f); f=len(c); h=26; c=softjoin(c,desk(h+4),h,.0); c=hands(clear(c),[(f-1-16,f-1+20,False)]); d=desk(1); A=m2q(local(d.R))[0]; Q=m2q(local(c.R)); N=len(c)
    for i in range(10): u=float(ease(np.array(i/10))); Q[N-1-i]=slerp(A,Q[N-1-i],np.full(nB,u)); c.hip[N-1-i]=d.hip[0]*(1-u)+c.hip[N-1-i]*u
    c=Clip(world(q2m(Q)),c.hip,c.con); ex={}
    for s_ in 'LR':
        v=np.vstack([p['fing'+s_],np.tile([.16,.20],(N,1))])[:N]; w=1-ease((np.arange(N)-f+20)/26); v=v*w[:,None]+np.array([.16,.20])*(1-w)[:,None]; ex['i'+s_],ex['o'+s_]=v[:,0],v[:,1]
    write('up',c,ex,[('walk',0,round(N/FPS,2),(0,0))],b); return 'up: %.1f s, feet slide %.3f'%(N/FPS,skate(c))
def load(n): z=np.load(OUT+n+'.npz'); return Clip(q2m(z['q']),z['hip'].astype('d'),z['con']),json.loads(str(z['marks'])),{k:z[k] for k in('iL','oL','iR','oR')}
def beat(n): return np.load(OUT+n+'.npz')['beat'].tolist()
def safe(n):
    import traceback
    try: return quick() if n=='up' else make(n)
    except Exception: return n+' FAILED '+traceback.format_exc()[-1500:]
if __name__=='__main__' and sys.argv[1:2]!=['sheet']:
    with mp.get_context('spawn').Pool(3) as p_:
        for r in p_.imap_unordered(safe,sys.argv[1:] or [*V,'up']): print(r,flush=True)
if __name__=='__main__' and sys.argv[1:2]==['sheet']:   # OUT name from-second step n: drawn from the front and from his left
    import cv2; from stick import draw; c=load(sys.argv[3])[0]; a,st,n=map(float,sys.argv[4:7]); W_2,H_=130,235; I_=[int((a+st*i)*FPS) for i in range(int(n))]; L=[]
    for r in range(0,len(I_),15):
        for off in(0.,np.pi/2):
            im=[]
            for i in I_[r:r+15]: q=min(i,len(c)-1); m=draw(c,q,off=off,W=W_2,H=H_,a=0.,scale=112,cx=np.array([0,0,c.hip[q,2]])); cv2.putText(m,'%.1f'%(i/FPS),(3,12),0,.36,(0,0,160),1,cv2.LINE_AA); im.append(m)
            im+=[np.full_like(im[0],255)]*(15-len(im)); L.append(np.hstack(im))
    cv2.imwrite(sys.argv[2],np.vstack(L))
