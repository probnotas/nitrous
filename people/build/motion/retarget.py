# retarget.py [take ...]   Puts each recording on our skeleton: people/mocap/our/<take>.npz (30 frames a second, feet planted)
import numpy as np, sys, os, glob
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from rig import *
SRC={'hips':'Hips','spine1':'LowerBack','spine2':'Spine','spine3':'Spine1','neck':'Neck','head':'Head'}
for s,k in(('L','Left'),('R','Right')): SRC.update({'clav.'+s:k+'Shoulder','arm.'+s:k+'Arm','fore.'+s:k+'ForeArm','hand.'+s:k+'Hand','leg.'+s:k+'UpLeg','shin.'+s:k+'Leg','foot.'+s:k+'Foot','toe.'+s:k+'ToeBase'})
D=lambda n:nrm(TA[I[n]]-HA[I[n]])
def rests(n,rest):   # how to turn each of our bones from its own rest into the recording's rest (arms straight out, legs straight down)
    A={k:np.eye(3) for k in BODY}; j=lambda k:rest[n.index(k)]
    for s,k in(('L','Left'),('R','Right')):
        ua,fa=j(k+'ForeArm')-j(k+'Arm'),j(k+'Hand')-j(k+'ForeArm'); A['arm.'+s]=between(D('arm.'+s),ua); q=A['arm.'+s]; A['fore.'+s]=between(q@D('fore.'+s),fa)@q; q=A['fore.'+s]; A['hand.'+s]=between(q@D('hand.'+s),fa)@q
        # palms face the floor there
        back=np.cross(HA[I['index1.'+s]]-HA[I['hand.'+s]],HA[I['pinky1.'+s]]-HA[I['hand.'+s]]); back=nrm(back)*(1 if s=='L' else -1); b=A['hand.'+s]@back; u=nrm(fa); up=np.array([0,1.,0]); up=nrm(up-u*(up@u)); b=nrm(b-u*(b@u)); tw=np.arctan2(np.cross(b,up)@u,b@up); TW[s]=np.degrees(tw)
        A['hand.'+s]=axis(u,tw)@A['hand.'+s]; A['fore.'+s]=axis(u,tw*.55)@A['fore.'+s]; A['arm.'+s]=axis(nrm(ua),tw*.12)@A['arm.'+s]
        t,h=j(k+'Leg')-j(k+'UpLeg'),j(k+'Foot')-j(k+'Leg'); A['leg.'+s]=between(D('leg.'+s),t); q=A['leg.'+s]; A['shin.'+s]=between(q@D('shin.'+s),h)@q
        f=D('foot.'+s); A['foot.'+s]=A['toe.'+s]=yaw(-np.arctan2(f[0],f[2])+np.radians(7 if s=='L' else -7))
    return A
TW={}
# where the sole is, as seen from the ankle, with the foot flat on the floor
SOLE={}
for s in 'LR':
    a=HA[I['foot.'+s]]; f=D('foot.'+s); y=yaw(-np.arctan2(f[0],f[2])+np.radians(7 if s=='L' else -7)); b=y@(HA[I['toe.'+s]]-a); d=nrm(np.array([b[0],0,b[2]])); SOLE[s]=np.array([[*(-d*.055)[[0]],-a[1],(-d*.055)[2]],[*(b[[0]]),-a[1],b[2]]])   # heel, ball
def planted(P,fps,lo,hi,v0):   # when is this spot of the foot standing still on the floor
    v=np.linalg.norm(np.gradient(blur(P,1.2),axis=0),axis=1)*fps; y=P[:,1]; on=(v<v0)&(y<hi); 
    # close short gaps, drop blips
    def runs(m): d=np.diff(np.r_[0,m.astype(int),0]); return list(zip(np.where(d==1)[0],np.where(d==-1)[0]))
    for a,b in runs(~on):
        if b-a<=2 and a>0 and b<len(on): on[a:b]=True
    for a,b in runs(on):
        if b-a<3: on[a:b]=False
    return on,runs(on)
def fit(W,X,n,rest,restW,fps=60,soft=1.3):
    A=rests(n,rest); q=np.stack([m2q(W[:,n.index(SRC[k])]@restW[n.index(SRC[k])].T) for k in BODY],1); q=np.stack([nrm(blur(cont(q[:,i]),soft)) for i in range(len(BODY))],1); Q=q2m(q); R=np.stack([Q[:,i]@A[k]@BR[i] for i,k in enumerate(BODY)],1)
    j=lambda k:X[:,n.index(k)]; r=lambda a,b:np.linalg.norm(rest[n.index(a)]-rest[n.index(b)]); src=r('LeftUpLeg','LeftLeg')+r('LeftLeg','LeftFoot'); s=(BONELEN['L'][0]+BONELEN['L'][1])/src
    mid=blur((j('LeftUpLeg')+j('RightUpLeg'))/2,soft*.8)*s; o=(HA[I['leg.L']]+HA[I['leg.R']])/2-HA[I['hips']]; hip=mid-(R[:,0]@BR[0].T@o[:,None])[:,:,0]*1.0; return R,hip,s
def feet(R,hip,fps,lift=0.):   # plant the feet: no sliding, no sinking, no floating
    X=fk(R,hip); n=len(R); cor={}; con={}; F={}
    # floor level of this recording: where the soles usually are while standing still
    low=[]; pts={}
    for s in 'LR':
        a=X[:,BI['foot.'+s]]; Rf=R[:,BI['foot.'+s]]@BR[BI['foot.'+s]].T; y0=yaw(-np.arctan2(D('foot.'+s)[0],D('foot.'+s)[2])+np.radians(7 if s=='L' else -7)); Rf=Rf@y0.T; F[s]=Rf; pts[s]=a[:,None]+np.einsum('nij,kj->nki',Rf,SOLE[s]); low.append(pts[s][...,1].min(1))
    low=np.minimum(*low); v=np.linalg.norm(np.gradient(hip,axis=0),axis=1)*fps; base=blur(np.array([np.percentile(low[max(0,i-90):i+91],35) for i in range(n)])[:,None],20)[:,0]; hip=hip.copy(); hip[:,1]-=base; 
    for s in 'LR': pts[s][...,1]-=base[:,None]
    X=fk(R,hip); Rn=R.copy()
    for s in 'LR':
        heel,ball=pts[s][:,0],pts[s][:,1]; h,hr=planted(heel,fps,0,.075,.38); b,br=planted(ball,fps,0,.060,.38); C=np.zeros((n,3)); Wt=np.zeros(n)
        for P,rr in((heel,hr),(ball,br)):
            for a_,b_ in rr: m=P[a_:b_]; c=np.median(m,0); c[1]=0; C[a_:b_]+=c-m; Wt[a_:b_]+=1
        ok=Wt>0; C[ok]/=Wt[ok,None]; t=np.arange(n)
        if ok.any():
            # between two plants the correction glides from one to the next
            k=np.where(ok)[0]; g=np.diff(k); C2=np.empty_like(C)
            for i in range(3): C2[:,i]=np.interp(t,k,C[k,i])
            for a_,b_ in zip(k[:-1][g>1],k[1:][g>1]): u=(np.arange(a_,b_+1)-a_)/(b_-a_); u=u*u*(3-2*u); C2[a_:b_+1]=C[a_]*(1-u)[:,None]+C[b_]*u[:,None]
            C=blur(C2,1.0)
        flat=blur((h&b).astype(float)[:,None],1.6)[:,0]; cor[s]=C; con[s]=(h,b)
        # lay the sole flat while both ends are down
        up=F[s]@np.array([0,1.,0]); fix=between(up,np.array([0,1.,0])); q=slerp(np.tile([0,0,0,1.],(n,1)),m2q(fix),flat); G=q2m(q); i=BI['foot.'+s]; Rn[:,i]=G@R[:,i]; Rn[:,BI['toe.'+s]]=G@R[:,BI['toe.'+s]]; F[s]=G@F[s]
        an=X[:,i]+C; low=(an[:,None]+np.einsum('nij,kj->nki',F[s],SOLE[s]))[...,1].min(1); an[:,1]+=blur(np.maximum(-low,0)[:,None],.8)[:,0]; cor[s]=an
    # hips come down a touch if a leg would have to stretch
    L=sum(BONELEN['L'])*.997; need=np.zeros(n)
    for s in 'LR':
        h=X[:,BI['leg.'+s]]; d=cor[s]-h; hz=np.linalg.norm(d[:,[0,2]],axis=1).clip(0,L*.98); need=np.maximum(need,-d[:,1]-np.sqrt(L*L-hz*hz))
    dn=np.maximum(need,0); dn=blur(np.array([dn[max(0,i-3):i+4].max() for i in range(n)])[:,None],2.2)[:,0]; hip[:,1]-=dn; X=fk(Rn,hip)
    for s in 'LR': Rn=limb(Rn,X,'leg.'+s,'shin.'+s,'foot.'+s,cor[s]+np.array([0,lift,0])); X=fk(Rn,hip)
    return Rn,hip+np.array([0,lift,0])*0,con
def heading(R): f=R[:,0]@BR[0].T@np.array([0,0,1.]); return np.arctan2(f[:,0],f[:,2])
def one(k):
    z=np.load(P+'/mocap/npz/%s.npz'%k); n=[str(x) for x in z['names']]; R,hip,s=fit(z['W'].astype('d'),z['X'].astype('d'),n,z['rest'].astype('d'),z['restW'].astype('d')); R,hip,con=feet(R,hip,60); q=np.stack([cont(m2q(R[:,i])) for i in range(R.shape[1])],1)
    np.savez_compressed(P+'/mocap/our/%s.npz'%k,q=q[::2].astype('f4'),hip=hip[::2].astype('f4'),con=np.stack([con['L'][0],con['L'][1],con['R'][0],con['R'][1]],1)[::2],scale=s); return k,s
if __name__=='__main__':
    os.makedirs(P+'/mocap/our',exist_ok=True); T=sys.argv[1:] or sorted(os.path.basename(f)[:-4] for f in glob.glob(P+'/mocap/npz/*.npz'))
    for k in T: k,s=one(k); print(k,'scale %.3f'%s,'palm turn L %.0f R %.0f'%(TW['L'],TW['R']),flush=True)
