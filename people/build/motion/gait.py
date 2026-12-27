# gait.py   Walks from where somebody stands to where they should stand, on their own two feet. Every step is planned: a foot comes down on its heel, stays on that very spot of the floor until it rolls off over
# the toes, and swings on to the next spot. Hips, back, arms and head move like the average stride of real people (cycle.py). The first step starts with the weight going over to one leg, the last one closes the feet
import sys; from cycle import *; from floor import route, clear as gap
wrap=lambda a:(np.asarray(a)+np.pi)%(2*np.pi)-np.pi; rx=lambda a:axis((1,0,0),np.asarray(a,'d')); rz=lambda a:axis((0,0,1),np.asarray(a,'d')); D_=np.radians
sm=lambda u:(lambda x:x*x*(3-2*x))(np.clip(u,0,1)); OFFS=.62; HEEL,BALL,MID,TOE=.0,1,{s:SOLE[s].mean(0) for s in 'LR'},.070; SG={'L':1.,'R':-1.}
# how somebody walks. v: metres a second, cad: steps a second, tip turn sway: how much the hips tip, turn and go from side to side against the recording, arms: how far the arms swing against the recording. In degrees: hang: arms ahead of the shoulders, elbow: its bend on average,
# out: upper arms away from the body, into: forearms towards the middle, palm: 0 palms to the thighs, 90 palms back, lean: chest further ahead, chin: head further down,
# wide: how far apart the feet come down, toes: how far they point out, back: shoulders
LOOK=dict(src=('82',),v=1.06,cad=1.78,tip=.62,turn=.85,chest=1.,sway=.42,arms=.85,hang=-1.,elbow=17.,out=6.,into=22.,palm=32.,lean=-1.,chin=3.,wide=.105,toes=6.,top=.957,bob=.80,seed=1)
class Gait:
    def __init__(s,**o):
        s.__dict__.update({**LOOK,**o}); m=model(list(s.src)); s.m=m; s.E={b:eul(m['q'][b]) for b in('hips','spine1','spine2','spine3','neck','head')}; s.L0=m['v']*m['T']/2; s.hy=m['hip'][:,1].max()-m['hip'][:,1]; s.hz=m['hip'][:,2]-m['hip'][:,2].mean(); C=q2m(m['q']['spine3']); s.arm={}
        for b in('clav','arm','fore','hand'):
            for k in 'LR': q=cont(m2q(np.swapaxes(C,1,2)@q2m(m['q'][b+'.'+k]))); q0=qmean(q[:,None])[0]; d=qmul(np.broadcast_to(q0*np.array([-1,-1,-1,1]),q.shape),q); d=np.where(d[:,3:]<0,-d,d); v=2*np.arccos(d[:,3:].clip(-1,1))*nrm(d[:,:3]); s.arm[b+'.'+k]=(q0,v)
        ph=np.arange(N)/N; bend=lambda K:np.interp(ph,*np.array(K,'d').T) if 0 else _pchip(np.array(K,'d'),ph); s.pit=bend(((0,-20),(.045,-9),(.09,0),(.34,0),(.40,3),(.45,8),(.50,16),(.55,29),(.60,47),(.62,54),(.66,62),(.70,60),(.74,50),(.78,36),(.82,20),(.86,7),(.90,-5),(.94,-14),(.97,-19),(1,-20))); s.pit[(ph>.095)&(ph<.335)]=0; s.ay=bend(((0,.108),(.09,.095),(.50,.12),(.62,.190),(.66,.222),(.70,.232),(.74,.226),(.78,.206),(.82,.173),(.86,.143),(.90,.123),(.94,.114),(.97,.1105),(1,.108)))
        q=lambda b:q2m(m['q'][b]); U=np.einsum('nij,j->ni',q('arm.L')@BR[BI['arm.L']],BOFF[BI['fore.L']]); W=np.einsum('nij,j->ni',q('fore.L')@BR[BI['fore.L']],BOFF[BI['hand.L']]); s.sh=np.degrees(np.arctan2(U[:,2],-U[:,1])); s.el=np.degrees(np.arccos((nrm(U)*nrm(W)).sum(1).clip(-1,1)))   # how the arm swings from the shoulder, and how the elbow bends with it
    def per(s,x,ph): u=(np.asarray(ph)%1)*N; i=np.floor(u).astype(int)%N; f=u-np.floor(u); f=f[:,None] if x.ndim==2 else f; return x[i]*(1-f)+x[(i+1)%N]*f
def _pchip(K,x):   # a line through these points without overshooting
    X,Y=K[:,0],K[:,1]; h=np.diff(X); d=np.diff(Y)/h; m=np.zeros(len(X)); 
    for i in range(1,len(X)-1):
        if d[i-1]*d[i]>0: w1,w2=2*h[i]+h[i-1],h[i]+2*h[i-1]; m[i]=(w1+w2)/(w1/d[i-1]+w2/d[i])
    m[0]=m[-1]=(d[0] if abs(d[0])>abs(d[-1]) else d[-1])*.5; i=np.clip(np.searchsorted(X,x,'right')-1,0,len(h)-1); t=(x-X[i])/h[i]; return Y[i]*(1+2*t)*(1-t)**2+m[i]*h[i]*t*(1-t)**2+Y[i+1]*t*t*(3-2*t)+m[i+1]*h[i]*t*t*(t-1)
def curve(line):   # the way along a line: place and direction after so many metres
    line=np.asarray(line,'d'); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(line,axis=0),axis=1))]; D=d[-1]; n=max(8,int(D/.01)); U=np.linspace(0,D,n); L=np.stack([np.interp(U,d,line[:,i]) for i in(0,1)],1); k=min(24,n-1); pad=lambda X:np.concatenate([2*X[:1]-X[1:k+1][::-1],X,2*X[-1:]-X[-k-1:-1][::-1]]); B=blur(pad(L),7)[k:k+n]; B[0],B[-1]=L[0],L[-1]; t=np.gradient(blur(pad(B),7)[k:k+n],axis=0); a=np.unwrap(np.arctan2(t[:,0],t[:,1])); return D,lambda s:np.stack([np.interp(s,U,B[:,i]) for i in(0,1)],-1),lambda s:np.interp(s,U,a)
def standing(c,i=-1):   # where the two feet are: the middle of each sole, and where it points
    x=c.cut(len(c)+i,len(c)+i+1) if i<0 else c.cut(i,i+1); S=soles(x); return {s:(S[s][0][0].mean(0)[[0,2]],float(np.arctan2(S[s][1][0][0,2],S[s][1][0][2,2]))) for s in 'LR'}
def walk(line,h0,h1,g,feet0,feet1=None,rng=None,speed=None,rest=.25,first=None,wait=0.,log=False):   # wait: stands that long before he goes
    rng=rng or np.random.default_rng(g.seed); D,P_,psi=curve(line); V=(speed or g.v)*min(1.,.62+.20*D); e0=float(wrap(h0-psi(0.))); e1=float(wrap(h1-psi(D))); W=D_(98); T0=max(.5,abs(e0)/W); T1=max(.5,abs(e1)/W); Q=240; al=lambda e:.07+.93*np.clip(np.cos(e),0,1)**1.8
    E0=lambda t:e0*(1-ease((t-wait-.10)/T0)); E1=lambda t,T:e1*ease((t-(T-T1-.12))/T1); spd=lambda t,T:V*sm((t-wait-.12)/1.00)*al(E0(t))*sm((T-t-.10)/1.05)*al(E1(t,T))
    lo,hi=1.2+wait,40.+wait
    for _ in range(40): T=(lo+hi)/2; t=np.arange(0,T,1/Q); lo,hi=(T,hi) if spd(t,T).sum()/Q<D else(lo,T)
    t=np.arange(0,T+rest+1/Q,1/Q); v=spd(np.minimum(t,T),T); s=np.cumsum(v)/Q; s=s*D/s[-1]; S_=lambda x:np.interp(x,t,s); V_=lambda x:np.interp(x,t,v); yw=lambda x:psi(S_(x)+.06*V_(x)/V)+E0(np.asarray(x,'d'))+E1(np.asarray(x,'d'),T)
    # when each foot comes down
    Ts=1/(g.cad*(V/g.v)**.42); t1=wait+.16+Ts; tN=T-.14; n=max(1,int(round((tN-t1)/Ts))); Ts=(tN-t1)/n if tN-t1>.35 else Ts; tl=t1+np.arange(n+1)*Ts
    if first is None:
        ah={k:(feet0[k][0]-P_(0.))@np.array([np.sin(psi(0.)),np.cos(psi(0.))]) for k in 'LR'}; first=('L' if e0<0 else 'R') if abs(e0)>D_(28) else min(ah,key=ah.get)
    LS=[first if k%2==0 else 'LR'[first=='L'] for k in range(n+1)]; tau=.274*2*Ts; st={k:[dict(on=-9.,p=np.array(feet0[k][0]),a=feet0[k][1],r=0.)] for k in 'LR'}
    for k,(tk,f) in enumerate(zip(tl,LS)):
        x=min(tk+tau,T); vv=V_(x)/V; yk=float(yw(min(tk,T))); yy=yk+float(np.clip(yw(x)-yk,-D_(34),D_(34))) if x<T-1e-6 else float(yw(T)); wd=g.wide/2+(.100-g.wide/2)*(1-min(1,vv))**1.4; l=np.array([np.cos(yy),-np.sin(yy)]); p=P_(S_(x))+l*SG[f]*(wd+rng.normal()*.004)+np.array([np.sin(yy),np.cos(yy)])*rng.normal()*.008; a=yy+SG[f]*D_(g.toes+4*(1-min(1,vv))+rng.normal()*1.); last=k>=n-1
        if last and feet1 is not None: p,a=np.array(feet1[f][0]),feet1[f][1]
        q=st[f][-1]; a=q['a']+wrap(a-q['a']); d=p-q['p']; dr=np.array([np.sin(a),np.cos(a)]); r=float(np.clip(d@dr/(2*g.L0),-.35,1.15)); st[f].append(dict(on=tk,p=p,a=a,r=r,off=tk-(1-OFFS)*2*Ts,d=float(np.hypot(*d))))
    F=np.arange(0,T+rest,1/FPS); n_=len(F); vv=V_(F)/g.v; A=blur(np.clip(vv,0,1.15)[:,None],2.)[:,0]; body=yw(F); R=np.empty((n_,nB,3,3)); con=np.zeros((n_,4))
    # the soles, moment by moment
    def sole(k,x):   # where the ankle is and how the foot and toes tip, at these times
        L_=st[k]; m=len(x); an=np.zeros((m,3)); tip=np.zeros(m); toe=np.zeros(m); ya=np.zeros(m); down=np.zeros((m,2)); PH=np.zeros(m); SZ=np.zeros(m); i_=np.array([max(j for j,q in enumerate(L_) if q['on']<=y+1e-9) for y in x])
        def on(q,nx,ph):   # standing on q; ph: how far the stride is
            ph=np.asarray(ph,'d'); rr=max(0,q['r'])**.7; ro=0 if nx is None else np.sign(nx['r'])*abs(nx['r'])**.6 if nx['r']>0 else .30*min(1,nx['d']/.25); pi=g.per(g.pit,np.clip(ph,0,.62)); pi=np.where(ph<.25,pi*rr,pi*ro); fl=np.clip(pi,0,30.); tp=pi-fl; Y=yaw(np.full(len(ph),q['a'])); Rf=Y@rx(D_(pi)); mid=np.array([q['p'][0],0,q['p'][1]]); B0=mid+Y@(SOLE[k][1]-MID[k])*[1,0,1]; H0=mid+Y@(SOLE[k][0]-MID[k])*[1,0,1]; f=Y@np.array([0,0,1.]); ball=B0+f*TOE*(1-np.cos(D_(np.maximum(tp,0))))[:,None]+np.array([0,1.,0])*TOE*np.sin(D_(np.maximum(tp,0)))[:,None]
            return np.where((pi<0)[:,None],H0-np.einsum('nij,j->ni',Rf,SOLE[k][0]),ball-np.einsum('nij,j->ni',Rf,SOLE[k][1])),pi,np.maximum(tp,0)+np.minimum(pi,0)
        for j,q in enumerate(L_):
            m_=i_==j; nx=L_[j+1] if j+1<len(L_) else None
            if not m_.any(): continue
            y=x[m_]; ph=np.minimum((y-q['on'])/(2*Ts),.30) if nx is None else np.maximum(1-(nx['on']-y)/(2*Ts),.12 if j==0 else 0); w=ph<OFFS; PH[m_]=ph; SZ[m_]=max(0,q['r']); a_=np.zeros((len(y),3)); ti=np.zeros(len(y)); to=np.zeros(len(y)); yy=np.full(len(y),q['a']); 
            if w.any(): a_[w],ti[w],to[w]=on(q,nx,ph[w])
            down[m_]=np.stack([w&(ph<.45),w&((ph>.085)|(q['r']<.1))],1)
            if (~w).any():
                e=.02; p0,i0,o0=on(q,nx,[OFFS-e,OFFS]); p1,i1,_=on(nx,None,[0,e]); u=(ph[~w]-OFFS)/(1-OFFS); K=(1-OFFS)/e; u_=u[:,None]; d=p1[0]-p0[1]; v0=(p0[1]-p0[0])*K; v1=.38*d; h=p0[1]+d*(10*u_**3-15*u_**4+6*u_**5)+v0*(u_-6*u_**3+8*u_**4-3*u_**5)+v1*(-4*u_**3+7*u_**4-3*u_**5)
                r=min(1,max(nx['r'],.32*min(1,nx['d']/.16)*(1 if nx['r']<.32 else 0))) ; hh=.095+(g.per(g.ay,ph[~w])-.095)*r**.75; b0=.095+(g.per(g.ay,np.array([OFFS]))[0]-.095)*r**.75; b1=.095+(g.ay[0]-.095)*r**.75; h[:,1]=hh+(p0[1,1]-b0)*(1-sm(u/.75))+(p1[0,1]-b1)*sm((u-.35)/.65); l=np.array([np.cos(nx['a']),0,-np.sin(nx['a'])])*SG[k]; h+=l*(.012*np.sin(np.pi*u)**2)[:,None]
                pi=g.per(g.pit,ph[~w]); r1=max(0,nx['r'])**.7; r0=i0[1]/max(1e-6,g.per(g.pit,np.array([OFFS]))[0]); z=sm((ph[~w]-.76)/.12); ti[~w]=np.where(pi>0,pi*(r0*(1-z)+max(r1,0)*z),pi*r1); to[~w]=ti[~w]-np.clip(i0[1],0,30.)*(1-sm(u/.40))*(ti[~w]>0); a_[~w]=h; yy[~w]=q['a']+(nx['a']-q['a'])*sm((u-.02)/.90)
            an[m_],tip[m_],toe[m_],ya[m_]=a_,ti,to,yy
        return an,tip,toe,ya,down,PH,SZ
    foot={k:sole(k,F) for k in 'LR'}
    for k in 'LR':   # nothing goes through the floor, and a foot does not go through the other leg
        an,tip,toe,ya,down=foot[k][:5]; Rf=yaw(ya)@rx(D_(tip)); low=(an[:,None]+np.einsum('nij,kj->nki',Rf,SOLE[k]))[...,1].min(1); tt=an+np.einsum('nij,j->ni',Rf,SOLE[k][1])+np.einsum('nij,j->ni',yaw(ya)@rx(D_(toe)),np.array([0,0,TOE])); low=np.minimum(low,tt[:,1]); an[:,1]+=blur(np.maximum(.004*(down.sum(1)==0)-low,0)[:,None],.7)[:,0]; o=foot['LR'[k=='L']][0]; air=down.sum(1)==0; e=an-o; e[:,1]=0; dd=np.linalg.norm(e,axis=1); far=np.maximum(.105-dd,0)*air; l=np.stack([np.cos(body),0*body,-np.sin(body)],1)*SG[k]; an+=l*blur(far[:,None],1.6)
        con[:,(0 if k=='L' else 2):(2 if k=='L' else 4)]=down
    # the weight goes from foot to foot, the hips follow it a little
    ph=np.interp(F,np.r_[tl[0]-4*Ts,tl,tl[-1]+4*Ts],(0 if LS[0]=='L' else .5)+.5*np.r_[-4,np.arange(n+1),n+4]); base=P_(S_(F)); f_=np.stack([np.sin(body),np.cos(body)],1); l_=np.stack([np.cos(body),-np.sin(body)],1); up={k:foot[k][4].sum(1)==0 for k in 'LR'}; wl=np.where(up['L'],0.,np.where(up['R'],1.,.5)); ll=0*F
    c_=np.arange(n_); known=up['L']|up['R']; wl=np.interp(c_,c_[known],wl[known]) if known.any() else wl; wl=np.where(F<tl[0]-(1-OFFS)*2*Ts,.5+(wl-.5)*sm((F-wait-.02)/max(.1,tl[0]-(1-OFFS)*2*Ts-wait-.02)),wl); e_=sm((F-tl[-1]+.05)/.45); lean_to=1. if rng.random()<.5 else 0.; hold=ease((F-T-.15)/1.2)*(1-ease((F-(T+rest)+.70)/.65)) if rest>1.4 else 0*F; wl=wl*(1-e_)+e_*(.5+(lean_to-.5)*hold)
    pos=lambda k:np.stack([np.interp(F,[q['on'] for q in st[k]],[0]*len(st[k])),]) ; mid={k:foot[k][0]+np.einsum('nij,j->ni',yaw(foot[k][3]),MID[k]) for k in 'LR'}
    xl={k:((mid[k][:,[0,2]]-base)*l_).sum(1) for k in 'LR'}; zl={k:((mid[k][:,[0,2]]-base)*f_).sum(1) for k in 'LR'}; kap=g.sway+(.60-g.sway)*(1-np.clip(A,0,1)); side=blur((kap*np.where(wl>.5,wl*xl['L']+(1-wl)*np.clip(xl['R'],-.2,.2),wl*np.clip(xl['L'],-.2,.2)+(1-wl)*xl['R']))[:,None],2.6)[:,0]
    om=np.gradient(body)*FPS; lean=blur(np.clip(V_(F)*om/9.81,-.055,.055)[:,None],5)[:,0]; z=-.018+g.per(g.hz,ph)*A; y=np.zeros(n_)
    hip=np.stack([base[:,0],y,base[:,1]],1); hip[:,[0,2]]+=l_*(side+.55*lean)[:,None]+f_*z[:,None]
    KP=np.array([0,.05,.12,.20,.30,.40,.50,.56,.62,1.]); KV=np.array([4.,9,13,11,7.5,5.5,9,20,36,36]); la,lb=BONELEN['L']; jo={k:HA[I['leg.'+k]]-HA[I['hips']] for k in 'LR'}; hh={}
    for k in 'LR':   # the height this leg gives them, with its knee as people have it at that moment of the stride
        p_=foot[k][5]; am_=np.clip(foot[k][6],0,1); kv=D_(6.5+(np.interp(p_,KP,KV)-6.5)*am_); far=np.sqrt(la*la+lb*lb+2*la*lb*np.cos(kv)); hj=hip+l_[:,[0,0,1]]*[1,0,1]*jo[k][0]+f_[:,[0,0,1]]*[1,0,1]*jo[k][2]; d=foot[k][0]-hj; hz=np.hypot(d[:,0],d[:,2]); hh[k]=foot[k][0][:,1]+np.sqrt(np.maximum(far**2-hz**2,.3))-jo[k][1]
    hip[:,1]=blur((wl*hh['L']+(1-wl)*hh['R'])[:,None],1.7)[:,0]
    # hips, back, arms, head
    nz=lambda k,a:a*(np.sin(F*1.13+g.seed*2.1+k)+.7*np.sin(F*.71+g.seed*4.7+k*3))/1.7; t_=lambda x:yw(np.clip(F+x,0,T)); H=t_(.02); C=t_(.10)
    def tr(b,kt,kr,h,extra=0.):
        e=g.E[b]; m=e.mean(0); return yaw(h+D_(kt*A*g.per(e[:,0],ph)))@rx(D_(m[1]*0+extra+A*g.per(e[:,1]-m[1],ph)))@rz(D_(kr*A*g.per(e[:,2],ph))-np.asarray(lean)*.9+D_(2.6)*(lean_to-.5)*2*hold*dict(hips=1.,spine1=.5,spine2=0.,spine3=-.35)[b])
    P0=g.lean+nz(1,.5); an_=dict(hips=(g.turn,g.tip,H,2.0+.4*g.lean),spine1=(.6*g.turn,.55*g.tip+.10,H*.7+C*.3,3.0+.7*P0),spine2=(-.1,.35,H*.35+C*.65,4.0+.9*P0),spine3=(g.chest,1.,C,4.5+P0)); DR={b:tr(b,*v) for b,v in an_.items()}
    for b,M in DR.items(): R[:,BI[b]]=M@BR[BI[b]]
    ahead=wrap(t_(.62)-body); hy=np.clip(ahead*.80,-1.0,1.0); hy=blur(hy[:,None],3)[:,0]+D_(nz(2,2.2)); e=g.E['head']; hp=g.chin+A*g.per(e[:,1]-e[:,1].mean(),ph)*.6+nz(3,1.2)+5*np.clip(abs(ahead),0,1); R[:,BI['neck']]=yaw(C+.42*hy)@rx(D_(.55*(4.5+P0)+.40*hp))@rz(-lean*.6)@BR[BI['neck']]; R[:,BI['head']]=yaw(body+hy)@rx(D_(hp))@rz(-lean*.25-.04*hy)@BR[BI['head']]
    CH=DR['spine3']; am={k:1+nz(5+q,.07) for q,k in enumerate('LR')}; Ya=yaw(body*.5+C*.5); w=np.clip(A,0,1.1)**.9
    for k in 'LR':
        sg=SG[k]; p_=ph if k=='L' else ph+.5; w_=w*g.arms*am[k]; sw_=g.per(g.sh,p_)-g.sh.mean(); al_=D_(g.hang+w_*np.where(sw_<0,.85,1.)*sw_); ep=D_(np.maximum(g.elbow+1.15*w_*(g.per(g.el,p_)-g.el.mean()),6.)); be=D_(g.out+1.0*np.sin(al_)*0); ga=D_(g.into); u=np.stack([sg*np.sin(be)*np.ones(n_),-np.cos(be)*np.cos(al_),np.cos(be)*np.sin(al_)],1); v=np.tile(np.array([-sg*np.sin(ga),0,np.cos(ga)]),(n_,1)); v=nrm(v-u*(v*u).sum(1,keepdims=True)); f=u*np.cos(ep)[:,None]+v*np.sin(ep)[:,None]; v2=v*np.cos(ep)[:,None]-u*np.sin(ep)[:,None]
        bk=np.tile(np.array([sg*np.cos(D_(g.palm)),0,np.sin(D_(g.palm))]),(n_,1)); hd=nrm(f*np.cos(D_(6.))+bk*np.sin(D_(-6.))*-1*0+u*.12); bk=nrm(bk-hd*(bk*hd).sum(1,keepdims=True)); Hq=np.stack([np.cross(hd,bk),hd,bk],-1); R[:,BI['clav.'+k]]=CH@BR[BI['clav.'+k]]; a0,f0=(nrm(HA[I[q+'.'+k]]-HA[I[p+'.'+k]]) for p,q in(('arm','fore'),('fore','hand'))); fr=lambda d,e:np.stack([d,nrm(e-d*(e*d).sum(-1,keepdims=True)),np.cross(d,nrm(e-d*(e*d).sum(-1,keepdims=True)))],-1); T1_=fr(u,v)@fr(a0,f0).T; T2_=fr(f,v2)@fr(f0,f0-a0*(1/max(1e-6,a0@f0))).T
        R[:,BI['arm.'+k]]=Ya@T1_@BR[BI['arm.'+k]]; Fo=T2_@BR[BI['fore.'+k]]; e0_=Fo@BR[BI['fore.'+k]].T@BR[BI['hand.'+k]]; z0=e0_[:,:,2]; z0=nrm(z0-f*(z0*f).sum(1,keepdims=True)); z1=nrm(bk-f*(bk*f).sum(1,keepdims=True)); tw=np.arctan2((np.cross(z0,z1)*f).sum(1),(z0*z1).sum(1)); R[:,BI['fore.'+k]]=Ya@axis(f,tw*.5)@Fo; R[:,BI['hand.'+k]]=Ya@Hq
    # the legs reach from the hips to the ankles, knees over the toes
    for k in 'LR': an,tip,toe,ya=foot[k][:4]; Rf=yaw(ya)@rx(D_(tip)); R[:,BI['foot.'+k]]=Rf@FY[k]@BR[BI['foot.'+k]]; R[:,BI['toe.'+k]]=yaw(ya)@rx(D_(toe))@FY[k]@BR[BI['toe.'+k]]
    goal={k:foot[k][0] for k in 'LR'}; Lg=sum(BONELEN['L'])*.9985; need=np.full(n_,-9.); X=fk(R,hip)
    for k in 'LR': h=X[:,BI['leg.'+k]]; d=goal[k]-h; hz=np.linalg.norm(d[:,[0,2]],axis=1).clip(0,Lg*.98); need=np.maximum(need,-d[:,1]-np.sqrt(Lg*Lg-hz*hz))
    q=.003; dn=q*np.logaddexp(0,need/q); dn=blur(dn[:,None],1.1)[:,0]; dn=np.maximum(dn,need); hip[:,1]-=dn; X=fk(R,hip)
    for k in 'LR':
        ya=foot[k][3]; kn=H+np.clip(wrap(ya-H),-1.1,1.1)*.55+SG[k]*D_(2.); U=yaw(kn)
        for b in('leg.','shin.'): R[:,BI[b+k]]=U@BR[BI[b+k]]
        X=fk(R,hip); R=limb(R,X,'leg.'+k,'shin.'+k,'foot.'+k,goal[k],keep=X[:,BI['leg.'+k]]+np.einsum('nij,j->ni',U,np.array([0,-.35,1.])),far=.9992); X=fk(R,hip)
    c=Clip(R,hip,con); c.src='gait'; c.steps=n+1; c.T=T; c.Ts=Ts; c.V=V
    if log: print('   %.1f m, turn %.0f then %.0f: %d steps of %.2f s at %.2f m/s, longest %.2f m, %.1f s; hips down %.1f cm for the legs'%(D,np.degrees(e0),np.degrees(e1),n+1,Ts,V,max(q['d'] for k in 'LR' for q in st[k][1:])/2,len(c)/FPS,100*dn.max()))
    return c
def knees(c): X=fk(c.R,c.hip); return {k:np.degrees(np.arccos((nrm(X[:,BI['shin.'+k]]-X[:,BI['leg.'+k]])*nrm(X[:,BI['foot.'+k]]-X[:,BI['shin.'+k]])).sum(1).clip(-1,1))) for k in 'LR'}
if __name__=='__main__':
    from stick import *; g=Gait(); F0={'L':(np.array([.10,0.]),D_(8)),'R':(np.array([-.10,0.]),D_(-8))}; L=np.stack([np.zeros(200),np.linspace(0,5.0,200)],1); c=walk(L,0.,0.,g,F0,log=True); k=knees(c); np.set_printoptions(linewidth=230,precision=0,suppress=True); print('knee L',k['L'][::2]); print('knee R',k['R'][::2]); print('slide %.3f'%skate(c)); S=soles(c); print('lowest %.3f'%min(S[s][0][...,1].min() for s in 'LR')); np.savez('/private/tmp/claude-501/s/444362695259/scratchpad/g0.npz',R=c.R,hip=c.hip,con=c.con)
    rows=[strip(c,1.2*j,12,.1,label='side',W=130,H=250,scale=125) for j in(0,2,4)]+[strip(c,1.6,12,.1,off=0.,label='front',W=130,H=250,scale=125)]
    a=np.linspace(0,np.pi*1.1,200); L2=np.stack([1.1-1.1*np.cos(a),1.1*np.sin(a)],1); c2=walk(L2,D_(-150),D_(180),g,{'L':(np.array([.10*np.cos(D_(-150)),-.10*np.sin(D_(-150))]),D_(-142)),'R':(np.array([-.10*np.cos(D_(-150)),.10*np.sin(D_(-150))]),D_(-158))},log=True); rows+=[strip(c2,1.2*j,12,.1,off=0.,label='turning, front',W=130,H=250,scale=125) for j in range(2)]
    cv2.imwrite(sys.argv[1],np.vstack(rows))
