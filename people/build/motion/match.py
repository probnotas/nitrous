# match.py: walks somebody along a path by picking, moment by moment, the recorded steps that fit best
import numpy as np, sys, os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from move import *
AH=(8,16,26)   # how far ahead it looks, in frames
class Library:
    def __init__(s,takes):
        s.L,s.H,s.D,s.A,s.C,s.F,s.ok,s.src=[],[],[],[],[],[],[],[]; s.bias=[]   # a fourth number on a recording makes it less liked
        for k,a,b,*less in takes:
            for flip in(0,1):
                c=take(k,a,b); c=c.mirror() if flip else c; n=len(c); p,h=ground(c); Y=yaw(-h); R=Y[:,None]@c.R; L=local(R); q=np.stack([cont(m2q(L[:,j])) for j in range(nB)],1); P3=np.stack([p[:,0],0*p[:,0],p[:,1]],1); ho=np.einsum('nij,nj->ni',Y,c.hip-P3)
                d=np.zeros((n,3)); d[:-1]=np.einsum('nij,nj->ni',Y[:-1],np.diff(P3,axis=0)); d[-1]=d[-2]; da=np.r_[np.diff(h),0]; X=fk(R,ho); fl,fr=X[:,TL],X[:,TR]; W=fk(c.R,c.hip); v=lambda i:np.einsum('nij,nj->ni',Y,np.gradient(blur(W[:,i],1),axis=0)*FPS); hv=np.einsum('nij,nj->ni',Y,np.gradient(blur(P3,2),axis=0)*FPS)
                T=[]
                for m in AH: i=np.minimum(np.arange(n)+m,n-1); e=np.einsum('nij,nj->ni',Y,P3[i]-P3); g=h[i]-h; T+=[e[:,0],e[:,2],np.sin(g),np.cos(g)]
                f=np.concatenate([fl,fr,v(TL),v(TR),hv[:,[0,2]],np.stack(T,1)],1); ok=np.ones(n,bool); ok[-AH[-1]:]=np.linalg.norm(hv[-1])<.12; ok[-6:]=False; s.L.append(q); s.H.append(ho); s.D.append(d[:,[0,2]]); s.A.append(da); s.C.append(c.con); s.F.append(f); s.ok.append(ok); s.bias.append(np.full(n,less[0] if less else 0.)); s.src+=[(k,flip,a,i) for i in range(n)]
        s.start=np.cumsum([0]+[len(x) for x in s.L]); s.L,s.H,s.D,s.A,s.C,s.F,s.ok,s.bias=[np.concatenate(x) for x in(s.L,s.H,s.D,s.A,s.C,s.F,s.ok,s.bias)]
        s.last=np.zeros(len(s.L),int)
        for a,b in zip(s.start[:-1],s.start[1:]): s.last[a:b]=b-1
        g=[(0,3,.9),(3,6,.9),(6,9,.8),(9,12,.8),(12,14,1.1)]+[x for i in range(len(AH)) for x in((14+4*i,16+4*i,1.0),(16+4*i,18+4*i,1.0))]; s.mu=s.F.mean(0); s.sc=np.ones(s.F.shape[1]); s.w=np.ones(s.F.shape[1])
        for a,b,w in g: s.sc[a:b]=s.F[:,a:b].std(0).mean(); s.w[a:b]=w
        s.N=((s.F-s.mu)/s.sc).astype('f4')
    def search(s,q,wp,wt): w=np.r_[np.full(14,wp),np.full(len(s.w)-14,wt)]*s.w; d=(s.N-((q-s.mu)/s.sc).astype('f4'))*w.astype('f4'); c=np.einsum('ij,ij->i',d,d)+s.bias; c[~s.ok]=1e9; return c
class Path:   # a smooth line on the floor
    def __init__(s,pts): 
        p=np.asarray(pts,'d'); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; k=max(2,int(d[-1]/.02)); u=np.linspace(0,d[-1],k); s.p=np.stack([np.interp(u,d,p[:,i]) for i in(0,1)],1); s.u=u; s.len=d[-1]; t=np.gradient(blur(s.p,4),axis=0); s.h=np.unwrap(np.arctan2(t[:,0],t[:,1]))
    def at(s,u): u=np.clip(u,0,s.len); return np.stack([np.interp(u,s.u,s.p[:,i]) for i in(0,1)],-1),np.interp(u,s.u,s.h)
    def near(s,q,u0): i=np.clip(np.searchsorted(s.u,[u0-.15,u0+.5]),0,len(s.u)-1); a,b=i[0],max(i[0]+1,i[1]); d=np.linalg.norm(s.p[a:b]-q,axis=1); return s.u[a+int(d.argmin())]
def near_angle(a,b): return b+(a-b+np.pi)%(2*np.pi)-np.pi
def follow(lib,path,h0,h1,first,speed=1.1,rng=None,wp=1.,wt=1.2,every=6,cut=.62,settle=14,most=600,turnlen=.55,accel=.5):
    """first: (R,hip,con) one-frame clip the walk starts from. Returns a Clip that starts at path[0] facing h0"""
    rng=rng or np.random.default_rng(0); pos=path.p[0].copy(); ang=h0; u=0.; v=0.; n=0; c0=1e9
    # start: the recorded moment most like the stance he is in
    p0,a0=ground(first,(0,0)); Y=yaw(-a0); LA=local(Y[:,None]@first.R)[0]; ho=Y[0]@(first.hip[0]-np.array([p0[0,0],0,p0[0,1]])); X=fk((Y[:,None]@first.R),ho[None])[0]; feat=np.r_[X[TL],X[TR],np.zeros(8)]; qp=np.stack([m2q(LA[j]) for j in range(nB)]); hp=ho; i=None; off=None; offh=np.zeros(3); age=99; Q,Hh,Pn,An,Cn,src=[],[],[],[],[],[]; h1=near_angle(h1,path.h[-1]); H0=near_angle(h0,path.h[0]); ang=H0; still=0; BL=12
    I0=np.tile([0,0,0,1.],(nB,1)); cost=0
    while n<most:
        if n%every==0 or (i is not None and i>=lib.last[i]-1):
            # what the next second should look like, seen from where he is now
            u=max(u,path.near(pos,u)); T=[]; s_,vv=u,v; tq=[]
            for m in range(AH[-1]+1):
                rem=path.len-s_; vv=min(vv+accel/FPS*2.2,speed,np.sqrt(max(2*.75*rem,0))+.02); s_=min(path.len,s_+vv/FPS)
                if m in AH: tq.append(s_)
            Y=yaw(-ang)
            for s_ in tq:
                p,h=path.at(s_); k=ease((s_-(path.len-turnlen))/turnlen); h=h*(1-k)+h1*k; e=Y@np.array([p[0]-pos[0],0,p[1]-pos[1]]); g=h-ang; T+=[e[0],e[2],np.sin(g),np.cos(g)]
            q=np.r_[feat if i is None else lib.F[i,:14],T]; c=lib.search(q,wp,wt*(1+.0*rng.random())); c=c*(1+.10*rng.random(len(c))) if rng is not None else c; j=int(c.argmin()); cur=c[i] if i is not None and i<lib.last[i]-1 else 1e9
            if c[j]<cur*cut and (i is None or abs(j-i)>3):
                # hide the jump: keep the old pose's difference and let it fade
                if i is not None: qp,hp=now
                d=qmul(qp,lib.L[j]*np.array([-1,-1,-1,1.])); off=np.where(d[:,3:]<0,-d,d); offh=hp-lib.H[j]; i=j; age=0; cost+=float(c[j])
            else: cost+=float(cur)*.5
        k=1-ease(age/BL) if age<BL else 0.; Lq=lib.L[i]; h_=lib.H[i]
        if k>0: Lq=qmul(slerp(I0,off,np.full(nB,k)),Lq); h_=h_+offh*k
        now=(Lq,h_); Q.append(Lq); Hh.append(h_); Pn.append(pos.copy()); An.append(ang); Cn.append(lib.C[i]); src.append(lib.src[i]); Y=yaw(ang); d=Y@np.array([lib.D[i,0],0,lib.D[i,1]]); v0=np.hypot(d[0],d[2])*FPS; v=v*.8+v0*.2; pos=pos+d[[0,2]]; ang+=lib.A[i]; i+=1; age+=1; n+=1
        if path.len-u<.16 and v0<.10 and abs(ang-h1)<.30: still+=1
        else: still=max(0,still-1)
        if still>settle: break
    q=np.array(Q); A=np.array(An); Pp=np.array(Pn); R=world(q2m(q)); Y=yaw(A); R=Y[:,None]@R; hip=np.einsum('nij,nj->ni',Y,np.array(Hh))+np.stack([Pp[:,0],0*A,Pp[:,1]],1); c=Clip(R,hip,np.array(Cn)); c.cost=cost/n; c.done=n<most; c.src=src; c.miss=np.linalg.norm(Pp[-1]-path.p[-1]); c.missa=abs(A[-1]-h1); return c
WANDER=[('15_01',0,None),('15_03',0,None),('15_09',0,None),('15_14',0,None),('82_08',0,None),('82_11',0,None),('82_13',0,None),('104_19',0,None),('91_29',0,None),('136_20',0,None),('142_13',0,None),('16_33',0,None),('16_34',0,None),('56_01',0,None),('69_13',0,None),('69_14',0,None),('137_28',0,None),('40_10',0,None),('40_11',0,None),('137_26',0,7)]
