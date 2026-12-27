# rig.py: our skeleton in numpy. Three.js space: metres, Y up, a person at rest faces +Z with their left hand at +X
import numpy as np, os
P=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_r=np.load(P+'/mocap/rig.npz'); NAMES=[str(x) for x in _r['names']]; PAR=_r['par'].astype(int); RA,HA,TA=_r['R'],_r['H'],_r['T']; I={n:i for i,n in enumerate(NAMES)}
OFF=np.array([RA[PAR[j]].T@(HA[j]-HA[PAR[j]]) if PAR[j]>=0 else HA[j] for j in range(len(NAMES))])
BODY=['hips','spine1','spine2','spine3','neck','head','clav.L','arm.L','fore.L','hand.L','clav.R','arm.R','fore.R','hand.R','leg.L','shin.L','foot.L','toe.L','leg.R','shin.R','foot.R','toe.R']; B=[I[n] for n in BODY]; BI={n:i for i,n in enumerate(BODY)}
BPAR=[BODY.index(NAMES[PAR[j]]) if NAMES[PAR[j]] in BODY else -1 for j in B]; BOFF=OFF[B]; BR=RA[B]
# ---- turning ----
def nrm(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def between(a,b):   # the shortest turn from direction a to direction b
    a,b=np.broadcast_arrays(nrm(np.asarray(a,'d')),nrm(np.asarray(b,'d'))); v=np.cross(a,b); c=(a*b).sum(-1)[...,None,None]; K=skew(v); return np.eye(3)+K+K@K/np.maximum(1+c,1e-6)
def skew(v): z=np.zeros(v.shape[:-1]); return np.stack([np.stack([z,-v[...,2],v[...,1]],-1),np.stack([v[...,2],z,-v[...,0]],-1),np.stack([-v[...,1],v[...,0],z],-1)],-2)
def axis(v,a):
    v=nrm(np.asarray(v,'d')); a=np.asarray(a,'d'); K=skew(np.broadcast_to(v,a.shape+(3,)) if v.ndim==1 else v); s,c=np.sin(a)[...,None,None],np.cos(a)[...,None,None]; return np.eye(3)+s*K+(1-c)*(K@K)
def yaw(a): return axis((0,1,0),np.asarray(a,'d'))
def m2q(M):   # x y z w
    M=np.asarray(M,'d'); s=M.shape[:-2]; M=M.reshape(-1,3,3); K=np.empty((len(M),4,4)); a,b,c,d,e,f,g,h,i=[M[:,r,q] for r in range(3) for q in range(3)]; q=np.empty((len(M),4)); t=np.stack([a-e-i,e-a-i,i-a-e,a+e+i],1); k=t.argmax(1); r=np.sqrt(np.maximum(1+t[np.arange(len(M)),k],0))*.5; u=.25/np.maximum(r,1e-9)
    for n,cols in enumerate(((r,(b+d)*u,(c+g)*u,(h-f)*u),((b+d)*u,r,(f+h)*u,(c-g)*u),((c+g)*u,(f+h)*u,r,(d-b)*u),((h-f)*u,(c-g)*u,(d-b)*u,r))): m=k==n; q[m]=np.stack(cols,1)[m]
    return q.reshape(s+(4,))
def q2m(q):
    q=nrm(np.asarray(q,'d')); x,y,z,w=np.moveaxis(q,-1,0); return np.stack([np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],-1),np.stack([2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],-1),np.stack([2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],-1)],-2)
def cont(q):   # keep the numbers from flipping sign along time
    s=np.sign((q[1:]*q[:-1]).sum(-1)); s[s==0]=1; s=np.concatenate([np.ones_like(s[:1]),np.cumprod(s,0)]); return q*s[...,None]
def qmul(a,b): ax,ay,az,aw=np.moveaxis(a,-1,0); bx,by,bz,bw=np.moveaxis(b,-1,0); return np.stack([aw*bx+ax*bw+ay*bz-az*by,aw*by-ax*bz+ay*bw+az*bx,aw*bz+ax*by-ay*bx+az*bw,aw*bw-ax*bx-ay*by-az*bz],-1)
def slerp(a,b,t):
    d=(a*b).sum(-1,keepdims=True); b=np.where(d<0,-b,b); d=abs(d).clip(0,1); t=np.asarray(t,'d'); t=t[...,None] if t.ndim==a.ndim-1 else t; th=np.arccos(d); s=np.sin(th); small=s<1e-4; s=np.where(small,1,s); return nrm(np.where(small,a+(b-a)*t,(np.sin((1-t)*th)*a+np.sin(t*th)*b)/s))
def blur(x,s):   # soften along time
    if s<=0: return x
    r=int(np.ceil(s*3)); k=np.exp(-.5*(np.arange(-r,r+1)/s)**2); k/=k.sum(); y=np.concatenate([np.repeat(x[:1],r,0),x,np.repeat(x[-1:],r,0)]); f=y.reshape(len(y),-1); return np.stack([np.convolve(f[:,i],k,'valid') for i in range(f.shape[1])],1).reshape(x.shape)
def fk(R,hip):   # R: frames x 22 bones, turned in the world. Gives where each bone starts
    X=np.empty(R.shape[:2]+(3,)); 
    for j,p in enumerate(BPAR): X[:,j]=hip if p<0 else X[:,p]+R[:,p]@BOFF[j]
    return X
def local(R): return np.stack([R[:,j] if p<0 else np.swapaxes(R[:,p],1,2)@R[:,j] for j,p in enumerate(BPAR)],1)
def world(L):
    R=np.empty_like(L)
    for j,p in enumerate(BPAR): R[:,j]=L[:,j] if p<0 else R[:,p]@L[:,j]
    return R
BONELEN={s:(np.linalg.norm(BOFF[BI['shin.'+s]]),np.linalg.norm(BOFF[BI['foot.'+s]])) for s in 'LR'}
ARMLEN={s:(np.linalg.norm(BOFF[BI['fore.'+s]]),np.linalg.norm(BOFF[BI['hand.'+s]])) for s in 'LR'}
def limb(R,X,a,b,c,to,keep=None,far=.999):   # bend thigh+shin or upper+fore arm so that joint c lands on `to`; the knee or elbow keeps pointing where it did
    A,Bn,C=BI[a],BI[b],BI[c]; la,lb=np.linalg.norm(BOFF[Bn]),np.linalg.norm(BOFF[C]); h=X[:,A]; d=to-h; D=np.linalg.norm(d,axis=1).clip(abs(la-lb)+.02,(la+lb)*far); u=nrm(d); pole=X[:,Bn]-h if keep is None else keep-h; pole=pole-u*(pole*u).sum(1,keepdims=True); pole=nrm(pole)
    x=(la*la-lb*lb+D*D)/(2*D); y=np.sqrt(np.maximum(la*la-x*x,0)); mid=h+u*x[:,None]+pole*y[:,None]; end=h+u*D[:,None]; q1=between(X[:,Bn]-h,mid-h); q2=between((q1@(X[:,C]-X[:,Bn])[...,None])[...,0],end-mid); R[:,A]=q1@R[:,A]; R[:,Bn]=q2@q1@R[:,Bn]; return R
