# move.py: pieces of recorded movement, and joining them without a visible seam
import numpy as np, sys, os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from rig import *
from retarget import SOLE, D
FPS=30; UP=np.array([0,1.,0]); nB=len(BODY); FL,FR=BI['foot.L'],BI['foot.R']; TL,TR=BI['toe.L'],BI['toe.R']
S3=np.diag([-1.,1,1]); MIRR=[BI[(n[:-1]+('R' if n[-1]=='L' else 'L')) if n[-2]=='.' else n] for n in BODY]
FY={s:yaw(-np.arctan2(D('foot.'+s)[0],D('foot.'+s)[2])+np.radians(7 if s=='L' else -7)) for s in 'LR'}   # foot bone at rest to "sole pointing ahead"
class Clip:   # R: every bone's turn in the world, hip: where the hips are, con: heel and ball of each foot down?
    def __init__(s,R,hip,con): s.R,s.hip,s.con=R,hip,con.astype(float)
    def __len__(s): return len(s.R)
    def cut(s,a,b): return Clip(s.R[a:b].copy(),s.hip[a:b].copy(),s.con[a:b].copy())
    def place(s,x,z,a): Y=yaw(a); return Clip(Y@s.R,s.hip@Y.T+np.array([x,0,z]),s.con)
    def mirror(s): d=s.R@np.swapaxes(BR,1,2); d=S3@d[:,MIRR]@S3; return Clip(d@BR,s.hip@S3,s.con[:,[2,3,0,1]])
    def slow(s,k):   # play k times as fast (or slower), resampled
        n=max(2,int(round((len(s)-1)/k))+1); t=np.linspace(0,len(s)-1,n); return s.at(t)
    def at(s,t):
        i=np.clip(np.floor(t).astype(int),0,len(s)-2); f=t-i; q=np.stack([cont(m2q(s.R[:,j])) for j in range(nB)],1); return Clip(q2m(slerp(q[i],q[i+1],f[:,None])),s.hip[i]*(1-f)[:,None]+s.hip[i+1]*f[:,None],s.con[np.round(t).astype(int).clip(0,len(s)-1)])
_c={}
def take(k,a=0,b=None):
    if k not in _c: z=np.load(P+'/mocap/our/%s.npz'%k); _c[k]=Clip(q2m(z['q']),z['hip'].astype('d'),z['con'])
    c=_c[k]; return c.cut(int(a*FPS),len(c) if b is None else int(b*FPS))
def head(R): f=(R[:,0]@BR[0].T)[:,:,2]; return np.arctan2(f[:,0],f[:,2])
def ground(c,soft=(5,6)):   # the path underneath somebody: position and facing, without the sway of each step
    a=np.unwrap(head(c.R)); p=blur(c.hip[:,[0,2]],soft[0]); return p,blur(a[:,None],soft[1])[:,0]
def ankles(c): X=fk(c.R,c.hip); return X[:,FL],X[:,FR],X
def soles(c,X=None):   # heel and ball of both feet
    X=fk(c.R,c.hip) if X is None else X; o={}
    for s,i in(('L',FL),('R',FR)): F=c.R[:,i]@BR[i].T@FY[s].T; o[s]=(X[:,i][:,None]+np.einsum('nij,kj->nki',F,SOLE[s]),F)
    return o
def runs(m): d=np.diff(np.r_[0,m.astype(int),0]); return list(zip(np.where(d==1)[0],np.where(d==-1)[0]))
def ease(u): u=np.clip(u,0,1); return u*u*u*(u*(6*u-15)+10)
def tidy(m,gap=2,least=3):   # drop flickers in an on/off signal
    m=m.copy()
    for a,b in runs(~m):
        if a>0 and b<len(m) and b-a<=gap: m[a:b]=True
    for a,b in runs(m):
        if b-a<least and a>0 and b<len(m): m[a:b]=False
    return m
def contacts(c,fast=.42,high=.055):   # which parts of the feet are really standing, judged from the finished movement
    S=soles(c); con=np.zeros((len(c),4))
    for s,k in(('L',0),('R',2)):
        for e in(0,1):
            p=blur(S[s][0][:,e],.8); v=np.linalg.norm(np.gradient(p[:,[0,2]],axis=0),axis=1)*FPS; con[:,k+e]=tidy((v<np.where(c.con[:,k+e]>.5,fast*1.5,fast*.55))&(p[:,1]<high))
    return con
def plant(c,steps=None,floor=True):   # hold each foot still while it is down, using the known contacts
    n=len(c); R=c.R.copy(); hip=c.hip.copy(); X=fk(R,hip); S=soles(c,X); goal={}; con=contacts(c)
    for s,i,k in(('L',FL,0),('R',FR,2)):
        pts,F=S[s]; h,b_=con[:,k]>.5,con[:,k+1]>.5; C=np.zeros((n,3)); known=np.zeros(n,bool)
        for a,b in runs(h|b_):   # one stand of this foot: a single spot on the floor for the ball, and the heel turns around it
            useb=b_[a:b].any(); e=1 if useb else 0; m=pts[a:b,e]; ok=(b_ if useb else h)[a:b]; g=np.median(m[ok],0); f=F[a:b][ok]; 
            C[a:b]=np.array([g[0],0,g[2]])-m; C[a:b,1]=-np.where(ok,m[:,1],np.minimum(m[:,1],0)); known[a:b]=True
            if useb and h[a:b].any():   # heel down before the ball: keep the heel where the flat foot has it
                q=np.where(h[a:b]&~ok)[0]; C[a:b][q]=C[a:b][q]*1.
        if known.any():
            t=np.arange(n); kk=np.where(known)[0]; C2=np.stack([np.interp(t,kk,C[kk,j]) for j in range(3)],1)
            for a,b in zip(kk[:-1],kk[1:]):
                if b-a>1: u=ease((np.arange(a,b+1)-a)/(b-a))[:,None]; C2[a:b+1]=C[a]*(1-u)+C[b]*u
            C=C2
        an=X[:,i]+C; low=(an[:,None]+np.einsum('nij,kj->nki',F,SOLE[s]))[...,1].min(1); an[:,1]+=blur(np.maximum(-low,0)[:,None],.6)[:,0]; goal[s]=an
    return legs(Clip(R,hip,con),goal)
def over_toes(R,k):   # which way a knee bends: to the front, over the toes, never out to the side
    of=lambda b,F:(lambda l:np.arctan2(-l[:,2],l[:,0]))((R[:,BI[b]]@BR[BI[b]].T@F)[:,:,0]); h=of('hips',np.eye(3)); d=(of('foot.'+k,FY[k].T)-h+np.pi)%(2*np.pi)-np.pi
    return h+np.clip(d,-1.1,1.1)*.55+np.radians(2. if k=='L' else -2.)
def legs(c,goal):   # legs reach for the given ankle spots; hips dip if they must
    R,hip=c.R.copy(),c.hip.copy(); X=fk(R,hip); L=sum(BONELEN['L'])*.998; need=np.zeros(len(R))
    for s in 'LR': h=X[:,BI['leg.'+s]]; d=goal[s]-h; hz=np.linalg.norm(d[:,[0,2]],axis=1).clip(0,L*.985); need=np.maximum(need,-d[:,1]-np.sqrt(L*L-hz*hz))
    dn=np.maximum(need,0); n=len(dn); dn=blur(np.array([dn[max(0,i-2):i+3].max() for i in range(n)])[:,None],1.6)[:,0]; hip[:,1]-=dn; X=fk(R,hip)
    for s in 'LR':
        U=yaw(over_toes(R,s))
        for b in('leg.','shin.'): R[:,BI[b+s]]=U@BR[BI[b+s]]
        X=fk(R,hip); R=limb(R,X,'leg.'+s,'shin.'+s,'foot.'+s,goal[s],keep=X[:,BI['leg.'+s]]+np.einsum('nij,j->ni',U,np.array([0,-.35,1.]))); X=fk(R,hip)
    return Clip(R,hip,c.con)
def warp(c,dx,dz,da,t0=0,t1=None):   # steer the whole walk a little so that it ends exactly where it should; nothing moves while standing still
    p,a=ground(c); v=np.r_[0,np.linalg.norm(np.diff(p,axis=0),axis=1)]+.25*np.r_[0,abs(np.diff(a))]; v=np.maximum(v-.004,0)+1e-6; n=len(c); 
    if t1: m=np.arange(n); v=v*((m>=t0)&(m<=t1))+1e-9
    u=np.cumsum(v); u=(u-u[0])/(u[-1]-u[0]); u=blur(u[:,None],2)[:,0]; u=(u-u[0])/(u[-1]-u[0]); A=da*u; Y=yaw(A); R=Y[:,None]@c.R; dp=np.diff(np.stack([p[:,0],p[:,1]*0,p[:,1]],1),axis=0,prepend=0); q=p[:1]; step=np.einsum('nij,nj->ni',Y[1:],np.stack([np.diff(p[:,0]),np.zeros(n-1),np.diff(p[:,1])],1)); P2=np.vstack([[p[0,0],0,p[0,1]],np.array([p[0,0],0,p[0,1]])+np.cumsum(step,0)]); off=c.hip-np.stack([p[:,0],np.zeros(n),p[:,1]],1); off=np.einsum('nij,nj->ni',Y,off); end=np.array([p[-1,0]+dx,0,p[-1,1]+dz]); P2=P2+(end-P2[-1])*u[:,None]; return Clip(R,P2+off,c.con)
def softjoin(A,B,n=14,lift=.035):   # play A, then B. B starts where A ends; the leftover difference fades away over n frames, feet that have to move take a small step
    n=min(n,len(B)-2); qa=np.stack([m2q(A.R[-1:,j])[0] for j in range(nB)]); LB=local(B.R); LA=local(A.R[-2:]); q=np.stack([cont(m2q(LB[:,j])) for j in range(nB)],1); a1=m2q(LA[1]); 
    d=qmul(a1,q[0]*np.array([-1,-1,-1,1])); d=np.where(d[...,3:]<0,-d,d); u=1-ease(np.arange(len(B))/n); I0=np.tile([0,0,0,1.],(nB,1)); k=np.stack([slerp(I0,d,np.full(nB,x)) if x>0 else I0 for x in u]); q2=qmul(k,q); R=world(q2m(q2)); hip=B.hip+(A.hip[-1]-B.hip[0])*u[:,None]
    c=Clip(R,hip,B.con); gb=ankles(B); ga=ankles(A.cut(-2,len(A))); goal={}; m=len(B); t=np.arange(m); con=B.con.copy()
    for s,g,h,o,f in(('L',gb[0],ga[0],0.,FL),('R',gb[1],ga[1],.42,FR)):
        e=h[-1]-g[0]; far=np.linalg.norm(e[[0,2]]); w=ease((t/n-o)/.58); y=g+e*(1-w)[:,None]; up=lift*min(1,far/.10)*np.sin(np.pi*np.clip((t/n-o)/.58,0,1))**2; y[:,1]+=up; goal[s]=y
        fa=A.R[-1,f]; qd=m2q((fa@B.R[0,f].T)[None])[0]; qd=qd if qd[3]>0 else -qd; K=q2m(np.stack([slerp(np.array([0,0,0,1.]),qd,1-x) for x in w])); 
        c.R[:,f]=K@B.R[:,f]; tt=TL if s=='L' else TR; c.R[:,tt]=K@B.R[:,tt]; j=0 if s=='L' else 2; mv=(t/n>o)&(t/n<o+.58)&(far>.02); con[mv,j:j+2]=0
    c.con=con; c=legs(c,goal); return Clip(np.concatenate([A.R[:-1],c.R]),np.concatenate([A.hip[:-1],c.hip]),np.concatenate([A.con[:-1],c.con]))
def end(c): p,a=ground(c); return p[-1],a[-1]
def stance(c,i):   # where somebody stands, judged by their feet: middle of the feet, and the way they point
    x=c.cut(i,i+1) if i>=0 else c.cut(len(c)+i,len(c)+i+1); X=fk(x.R,x.hip); S=soles(x,X); m=(S['L'][0][0].mean(0)+S['R'][0][0].mean(0))/2; f=S['L'][1][0][:,2]+S['R'][1][0][:,2]; return m[[0,2]],np.arctan2(f[0],f[2])
def here(c,i=0,x=0,z=0,a=0):   # shift the clip so that at frame i the person stands at x,z facing a
    m,h=stance(c,i); Y=yaw(a-h); q=Y@np.array([m[0],0,m[1]]); return Clip(Y@c.R,c.hip@Y.T+np.array([x-q[0],0,z-q[2]]),c.con)
def skate(c,q=95):   # how fast the feet slide while they stand (metres a second, worst 5% of moments), leaving out the instant of landing and lifting
    S=soles(c); r=[]
    for s,k in(('L',0),('R',2)):
        for e in(0,1):
            p=S[s][0][:,e]; v=np.linalg.norm(np.gradient(p[:,[0,2]],axis=0),axis=1)*FPS
            for a,b in runs(c.con[:,k+e]>.5): r+=list(v[a+1:b-1])
    return np.percentile(r,q) if r else 0
# ---- arms keep clear of thick clothes ----
def clear(c,a=.180,b=.132,soft=1.2):   # a sleeve may lie against the body, it only must not sink into it
    R=c.R.copy(); X=fk(R,c.hip); 
    for s,sg in(('L',1),('R',-1)):
        A,F,H=BI['arm.'+s],BI['fore.'+s],BI['hand.'+s]
        for joint,(r,up_) in((F,(.050,1)),(H,(.045,0))):
            p=X[:,joint]; h=X[:,0]; ch=X[:,BI['neck']]; ax=nrm(ch-h); t=((p-h)*ax).sum(1); m=h+ax*t[:,None]; M=R[:,BI['spine2']]@BR[BI['spine2']].T if joint==F else R[:,0]@BR[0].T; q=np.einsum('nji,nj->ni',M,p-m); aa,bb=a+r,b+r; w=1-ease((t-.34)/.12); w*=ease((t+.26)/.10); k=np.sqrt((q[:,0]/aa)**2+(q[:,2]/bb)**2); in_=(k<1)
            qq=q.copy(); side=sg*np.maximum(q[:,0]*sg,.02); qq[:,0]=np.where(in_,side,q[:,0]); k2=np.sqrt((qq[:,0]/aa)**2+(qq[:,2]/bb)**2).clip(.05); push=np.where((k2<1)[:,None],qq*np.array([1,0,1])*(1/k2-1)[:,None],0)*w[:,None]; push=blur(push,soft); g=p+np.einsum('nij,nj->ni',M,push)
            if joint==F: R1=between(p-X[:,A],g-X[:,A]); 
            if joint==F:
                for j in(A,F,H): R[:,j]=R1@R[:,j]
            else: R2=between(p-X[:,F],g-X[:,F]); R[:,F]=R2@R[:,F]; R[:,H]=R2@R[:,H]
            X=fk(R,c.hip)
    return Clip(R,c.hip,c.con)
