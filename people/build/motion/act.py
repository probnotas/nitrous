# act.py   Turns a performance (curves of how the back leans, where the arms point, which steps are taken) into a movement of our body. Feet stand still on planned spots, knees go to the front,
# elbows bend like elbows, and a hand turns only as far as a forearm lets it. The performances are in groove.py
from work import *; from gait import SOLE as _S
MID={k:SOLE[k].mean(0) for k in 'LR'}; DOWN=np.array([0,-1.,0]); FWD=np.array([0,0,1.])
def pchip(t,v):   # a line through points that never overshoots
    t,v=np.asarray(t,'d'),np.asarray(v,'d'); v=v[:,None] if v.ndim==1 else v; h=np.diff(t)[:,None]; d=np.diff(v,axis=0)/h; m=np.zeros_like(v)
    if len(t)>2: a,b=d[:-1],d[1:]; w1,w2=2*h[1:]+h[:-1],h[1:]+2*h[:-1]; ok=a*b>0; m[1:-1]=np.where(ok,(w1+w2)/(w1/np.where(ok,a,1)+w2/np.where(ok,b,1)),0)
    def f(x): x=np.clip(x,t[0],t[-1]); i=np.clip(np.searchsorted(t,x,'right')-1,0,len(h)-1); u=((x-t[i])/h[i,0])[:,None]; H=h[i]; return v[i]*(1+2*u)*(1-u)**2+m[i]*H*u*(1-u)**2+v[i+1]*u*u*(3-2*u)+m[i+1]*H*u*u*(u-1)
    return f
def keys(K,T): K=np.array(K,'d'); o=pchip(K[:,0],K[:,1:])(T); return o[:,0] if o.shape[1]==1 else o
def at(t,v,T,s=1.5): return blur(pchip(t,v)(T).reshape((len(T),)+np.shape(v)[1:]),s)
def feet(st,T,tap=None):   # tap: how far a heel is off the floor while that foot stands, in degrees. st: {'L':[(x,z,turn), (up,down,x,z,turn), ...], 'R':...}: where each foot stands first, and every step: when it leaves the floor, when it is down again, and where. Gives ankles, tips, turns and contacts
    out={}; n=len(T)
    for k in 'LR':
        x,z,a=st[k][0]; S=[dict(on=-9.,p=np.array([x,0,z]),a=D_(a),land=0.)]
        for u,d,x,z,a in st[k][1:]: q=S[-1]; p=np.array([x,0,z]); v=p-q['p']; f=np.array([np.sin(q['a']),0,np.cos(q['a'])]); go=float(v@f); far=float(np.linalg.norm(v)); q['off']=u; q['lift']=10+14*min(1,far/.30); S.append(dict(on=d,p=p,a=q['a']+wrap(D_(a)-q['a']),land=float(np.clip(-26*go,-9,9)) if abs(go)>.05 else 5.,far=far))
        S[-1]['off']=99.; an=np.zeros((n,3)); tip=np.zeros(n); toe=np.zeros(n); ya=np.zeros(n); con=np.zeros((n,2)); H,B_=SOLE[k][0]*[1,1,1],SOLE[k][1]
        def pose(q,p):   # standing on q with the sole tipped by p degrees: up on the ball of the foot, or back on the heel
            Y=yaw(q['a']); o=q['p']-Y@(MID[k]*[1,0,1]); piv=B_ if p>=0 else H; ground_=o+Y@(piv*[1,0,1]); return ground_-Y@rx(D_(p))@piv
        for i,t in enumerate(T):
            j=max(m for m,q in enumerate(S) if q['on']<=t+1e-9); q=S[j]
            if t<q['off']:
                r=1-ease((t-q['on'])/.13) if j else 0.; l=ease((t-q['off']+.19)/.19); p=q['land']*r+q.get('lift',0)*l+(tap[k][i]*(1-l) if tap else 0); an[i]=pose(q,p); tip[i]=p; toe[i]=min(p,0)+max(0,p-28); ya[i]=q['a']; con[i]=(p<=1.5,p>=-1.5)
            else:
                w=S[j+1]; u=(t-q['off'])/(w['on']-q['off']); e=ease(u*.92+.04*(1-np.cos(np.pi*u))); p0,p1=pose(q,q['lift']),pose(w,w['land']); an[i]=p0*(1-e)+p1*e; an[i,1]+=(.022+.05*min(1,w['far']/.35))*np.sin(np.pi*u**.85)**2; pk=q['lift']*(1-ease(u/.7))+w['land']*ease((u-.35)/.65)+5*np.sin(np.pi*u); tip[i]=pk; toe[i]=pk; ya[i]=q['a']+(w['a']-q['a'])*ease(u)
        out[k]=dict(an=an,tip=tip,toe=toe,ya=ya,con=con,S=S)
    return out
W_=dict(hips=(0,.22,.22),spine1=(.35,.75,.80),spine2=(.72,1.15,1.25)); tr=lambda y,x,z:yaw(D_(y))@rx(D_(x))@rz(-D_(z))
def trunk(p):   # hips, spine, neck and head
    n=len(p['T']); R=np.repeat(BR[None],n,0); ch,ln,bw,sh=p['turn'],p['lean'],p['bow'],p['tilt']; hy=p.get('hips',ch*.45); DR={b:tr(hy+(ch-hy)*a,bw*x+dict(hips=2,spine1=3,spine2=4)[b],ln*z) for b,(a,x,z) in W_.items()}; DR['spine3']=tr(ch,bw*1.45+4.5,.72*ln+.55*sh)
    for b,M in DR.items(): R[:,BI[b]]=M@BR[BI[b]]
    hd=p['head']; Hd=tr(hd[:,0],hd[:,1],hd[:,2]); q0,q1=cont(m2q(DR['spine3'])),cont(m2q(Hd)); R[:,BI['neck']]=q2m(slerp(q0,q1,np.full(n,.52)))@BR[BI['neck']]; R[:,BI['head']]=Hd@BR[BI['head']]; return R,DR['spine3'],Hd
def girdle(C,g,u): rise=np.clip((u[:,1]+.35)/1.1,0,1); return C@axis((0,0,1),g*D_(24)*rise)@yaw(-g*D_(9)*np.clip(u[:,2],0,1))   # a shoulder goes up and forward with its arm
PALM=.075; UPA,FOA=BONELEN['A'] if 'A' in BONELEN else ARMLEN['L']
def toward(p,H,E,F=None,iters=3):   # which way the arms point when each palm is at H (from the middle of his eyes: to his left, up; and in front of his shoulders), E: 0 elbow down by his ribs, 1 elbow out and up; F: elbow in front
    R,C,Hd=trunk(p); n=len(C); hip=np.zeros((n,3)); u={k:np.tile([0,-1.,.1],(n,1)) for k in 'LR'}; Y=yaw(D_(p['turn']))
    for _ in range(iters):
        for k,g in SG.items(): R[:,BI['clav.'+k]]=girdle(C,g,u[k])@BR[BI['clav.'+k]]
        X=fk(R,hip); eyes=X[:,BI['head']]+turnv(Hd,np.array([0,.105,.095])); mid=(X[:,BI['arm.L']]+X[:,BI['arm.R']])/2
        for k,g in SG.items():
            S=X[:,BI['arm.'+k]]; G=np.stack([eyes[:,0]+H[k][:,0],eyes[:,1]+H[k][:,1],mid[:,2]+H[k][:,2]],1); d=G-S; a,b=UPA,FOA+PALM; r=np.linalg.norm(d,axis=1); q=np.clip(r,.30*(a+b),.988*(a+b)); dn=d/np.maximum(r,1e-6)[:,None]; e=E[k][:,None]; low=turnv(Y,np.array([g*.30,-1.,-.42])); high=turnv(Y,np.array([g*1.,.02,-.22])); w=low*(1-e)+high*e; w=w if F is None else w*(1-F[k][:,None])+turnv(Y,np.array([g*.22,-.35,1.]))*F[k][:,None]; w=nrm(w-dn*(w*dn).sum(1,keepdims=True)); co=np.clip((a*a+q*q-b*b)/(2*a*q),-1,1); el=dn*(a*co)[:,None]+w*(a*np.sqrt(1-co*co))[:,None]; u[k]=nrm(el); p['up'+k],p['lo'+k]=u[k],nrm(dn*q[:,None]-el)
    return p
def act(p):   # p: T, x z (where the hips are), turn, lean (to his left), bow (forward), tilt (left shoulder down), head (turn, nod, tilt to his left), up lo (where each upper arm and forearm points), roll (0: thumb to the front of a hanging arm, + palm up, - palm down), steps, dip, shrug (both shoulders up), tap (heels)
    T=p['T']; n=len(T); R,C,Hd=trunk(p); bw=p['bow']
    F=feet(p['steps'],T,p.get('tap')); base={k:F[k]['an']+turnv(yaw(F[k]['ya']),MID[k]) for k in 'LR'}; up={k:F[k]['con'].sum(1)==0 for k in 'LR'}; dx=base['L'][:,0]-base['R'][:,0]; d2=(base['L']-base['R'])[:,[0,2]]
    wl=np.where(abs(dx)>.09,(p['x']-base['R'][:,0])/np.where(abs(dx)>.09,dx,1),.5).clip(0,1); wl=np.where(up['L'],0.,np.where(up['R'],1.,wl)); wl=blur(wl[:,None],3.2)[:,0]; mid=wl[:,None]*base['L']+(1-wl)[:,None]*base['R']; far=p['x']-mid[:,0]; x=mid[:,0]+.085*np.tanh(far/.085); z=mid[:,2]-.030-.0032*np.maximum(bw,0)+p.get('z',0); hip=np.stack([blur(x[:,None],2.2)[:,0],np.zeros(n),blur(np.pad(z,40,mode='edge')[:,None],p.get('soft',6.))[40:-40,0]],1)
    la,lb=BONELEN['L']; jo={k:HA[I['leg.'+k]]-HA[I['hips']] for k in 'LR'}; Rh=R[:,0]@BR[0].T; fl=D_(np.asarray(p.get('knee',10.))*np.ones(n)+p['dip']); reach=np.sqrt(la*la+lb*lb+2*la*lb*np.cos(fl)); hh={}
    for k in 'LR': j=hip+turnv(Rh,jo[k]); d=F[k]['an']-j; hh[k]=F[k]['an'][:,1]+np.sqrt(np.maximum(reach**2-d[:,0]**2-d[:,2]**2,.25))-turnv(Rh,jo[k])[:,1]
    lo=np.minimum(hh['L']+.03*up['L'],hh['R']+.03*up['R']); hip[:,1]=blur((.55*(wl*hh['L']+(1-wl)*hh['R'])+.45*lo)[:,None],2.0)[:,0]+p.get('y',0)
    for s,g in SG.items():
        a0,f0=(nrm(HA[I[q+'.'+s]]-HA[I[o+'.'+s]]) for o,q in(('arm','fore'),('fore','hand'))); fr=lambda d,e:(lambda e_:np.stack([d,e_,np.cross(d,e_)],-1))(nrm(e-d*(e*d).sum(-1,keepdims=True))); u,f=nrm(p['up'+s]),nrm(p['lo'+s]); R[:,BI['clav.'+s]]=girdle(C,g,u)@axis((0,0,1),g*D_(p.get('shrug',np.zeros(n))))@BR[BI['clav.'+s]]
        ease_=turnv(C,np.array([-g*.35,.10,1.])); v=f-u*(f*u).sum(1,keepdims=True); v=v+.16*(ease_-u*(ease_*u).sum(1,keepdims=True)); v=nrm(v); f=nrm(f); c_=(u*f).sum(1).clip(-1,1); ep=np.maximum(np.arccos(c_),D_(5)); f=u*np.cos(ep)[:,None]+v*np.sin(ep)[:,None]; t=v*np.cos(ep)[:,None]-u*np.sin(ep)[:,None]
        T1=fr(u,v)@fr(a0,f0).T; T2=fr(f,t)@fr(f0,f0-a0*(1/max(1e-6,a0@f0))).T; R[:,BI['arm.'+s]]=T1@BR[BI['arm.'+s]]; Fo=T2@BR[BI['fore.'+s]]; b=np.cross(t,f)*g; rl=D_(p['roll'+s]); back=b*np.cos(rl)[:,None]-t*np.sin(rl)[:,None]
        fall=.16*np.sqrt(np.clip(1-f[:,1]**2,0,1))*p.get('fall'+s,1.); hdir=nrm(f+DOWN*fall[:,None]+back*p.get('bend'+s,np.zeros(n))[:,None]); back=nrm(back-hdir*(back*hdir).sum(1,keepdims=True)); Hq=np.stack([np.cross(hdir,back),hdir,back],-1); e0=Fo@BR[BI['fore.'+s]].T@BR[BI['hand.'+s]]; z0=e0[:,:,2]; z0=nrm(z0-f*(z0*f).sum(1,keepdims=True)); z1=nrm(back-f*(back*f).sum(1,keepdims=True)); tw=np.unwrap(np.arctan2((np.cross(z0,z1)*f).sum(1),(z0*z1).sum(1))); tw-=2*np.pi*np.round(np.median(tw)/(2*np.pi)); R[:,BI['fore.'+s]]=axis(f,tw*.55)@Fo; R[:,BI['hand.'+s]]=Hq
    con=np.zeros((n,4))
    for j,k in((0,'L'),(2,'R')): f=F[k]; Rf=yaw(f['ya'])@rx(D_(f['tip'])); R[:,BI['foot.'+k]]=Rf@FY[k]@BR[BI['foot.'+k]]; R[:,BI['toe.'+k]]=yaw(f['ya'])@rx(D_(f['toe']))@FY[k]@BR[BI['toe.'+k]]; con[:,j:j+2]=f['con']; R[:,BI['leg.'+k]]=BR[BI['leg.'+k]]; R[:,BI['shin.'+k]]=BR[BI['shin.'+k]]
    c=legs(Clip(R,hip,con),{k:F[k]['an'] for k in 'LR'}); c=face(apart(clear(c))); return c
def palms(c): X=fk(c.R,c.hip); return {s:X[:,BI['hand.'+s]]+turnv(c.R[:,BI['hand.'+s]],np.array([0,.075,-.01])) for s in 'LR'},X
def apart(c,least=.085):   # two hands meet, they do not go through each other
    P_,X=palms(c); d=P_['L']-P_['R']; r=np.linalg.norm(d,axis=1); m=np.maximum(least-r,0)
    if m.max()<=0: return c
    v=blur(d+np.array([.004,.03,.02]),3); v=nrm(v)*blur(np.maximum(m[:,None],0),1.6)/2*1.25; R=c.R
    for s,g in(('L',1),('R',-1)): H=X[:,BI['hand.'+s]]+g*v; q=R[:,BI['hand.'+s]].copy(); R=limb(R,X,'arm.'+s,'fore.'+s,'hand.'+s,H); R[:,BI['hand.'+s]]=q; X=fk(R,c.hip)
    c.R=R; return c
def face(c,r=(.112,.150,.128),soft=1.4):   # a hand may come up to the mask, never into it
    R=c.R; X=fk(R,c.hip); Hd=R[:,BI['head']]@BR[BI['head']].T; m=X[:,BI['head']]+turnv(Hd,np.array([0,.085,.018])); r=np.array(r)+.022
    for s in 'LR':
        P_=palms(c)[0][s]; q=turnv(np.swapaxes(Hd,1,2),P_-m); k=np.linalg.norm(q/r,axis=1).clip(.2); push=np.where((k<1)[:,None],q*(1/k-1)[:,None],0)
        if not (k<1).any(): continue
        v=turnv(Hd,blur(push*1.15,soft)); q0=R[:,BI['hand.'+s]].copy(); R=limb(R,X,'arm.'+s,'fore.'+s,'hand.'+s,X[:,BI['hand.'+s]]+v); R[:,BI['hand.'+s]]=q0; X=fk(R,c.hip); c=Clip(R,c.hip,c.con)
    return c
