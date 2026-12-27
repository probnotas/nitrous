# trim.py   Takes him in at the chest and the waist, after everything is painted and lit. A little of this does not show in the light on him, and it saves hours of rendering again. Used by export3.py, sitting and standing alike.
# The jacket is measured along the spine (metres above the ground when he stands), so both poses are taken in at the same places
from flat import *
from mathutils.bvhtree import BVHTree
STAND={'hips':.950,'spine1':1.070,'spine2':1.190,'spine3':1.320}   # how high each of these bones begins when he stands
UP =[.740,.800,.860,.900,1.00,1.10,1.20,1.28,1.36,1.44,1.50]
WIDE=[1.,.970,.925,.905,.885,.875,.880,.900,.940,.980,1.]             # across
DEEP=[1.,.950,.880,.860,.835,.825,.825,.850,.900,.970,1.]             # front to back
def trim(v,W,names,rig,lab,T,jac,say=print):
    B=rig.data.bones; ix={n:i for i,n in enumerate(names)}; g=lambda *k:sum((W[:,ix[n]] for n in k if n in ix),np.zeros(len(v))); under=[]; big=np.bincount(lab,minlength=len(v))
    legs=lab==max((q for q in np.unique(lab) if g('leg.L','leg.R')[lab==q].mean()>.4),key=lambda q:big[q]); shirt=np.isin(lab,[q for q in np.unique(lab) if 100<big[q]<1500 and g('hips','spine1')[lab==q].mean()>.35 and g('root')[lab==q].mean()<.5]); cloth=jac|shirt|legs
    line=np.array(B['leg.L'].head_local)-np.array(B['leg.R'].head_local); wide=np.array(B['arm.L'].head_local)-np.array(B['arm.R'].head_local); out=v.copy(); new=v.copy(); lean=g('leg.L','leg.R')
    share={'hips':g('hips')+np.where(jac|shirt,lean,0),'spine1':g('spine1'),'spine2':g('spine2'),'spine3':g('spine3','clav.L','clav.R')}
    # when he stands the legs of the trousers are taken in with him, down to where they part. When he sits they point away and stay as they are
    down=np.array(B['leg.L'].tail_local)-np.array(B['leg.L'].head_local); down/=np.linalg.norm(down)
    if down[2]<-.8: share['hips']=share['hips']+np.where(legs,lean,0)
    for i,(n,h0) in enumerate(STAND.items()):
        b=B[n]; h=np.array(b.head_local); u=np.array(b.tail_local)-h; u/=np.linalg.norm(u); s=line/np.linalg.norm(line)*(1-i/3)+wide/np.linalg.norm(wide)*(i/3); s-=u*(s@u); s/=np.linalg.norm(s); f=np.cross(s,u); f*=np.sign(f@np.array([0,-1,0]))
        p=v-h; y,x,z=p@u,p@s,p@f; H=h0+y; mid=np.interp(H,[.90,1.0,1.15,1.30,1.45],MID)
        new+=share[n][:,None]*cloth[:,None]*(np.outer(x*(np.interp(H,UP,WIDE)-1),s)+np.outer((z-mid)*(np.interp(H,UP,DEEP)-1),f))
    # neighbours go the same way, or the hem on his lap gets torn: points in the same place count as one, and the way each of them goes is evened out along the cloth
    d=new-v; _,one=np.unique(np.round(v/2e-4).astype('i8'),axis=0,return_inverse=True); one=one.ravel(); n=one.max()+1; e=np.unique(np.sort(np.array([one[[t[k-1],t[k]]] for t in T for k in range(len(t)) if cloth[t[k]]]),axis=1),axis=0); e=e[e[:,0]!=e[:,1]]; many=np.bincount(one,minlength=n); D=np.stack([np.bincount(one,d[:,k],minlength=n)/many for k in range(3)],1); deg=np.bincount(e.ravel(),minlength=n)
    for _ in range(24): D=np.stack([(D[:,k]+(np.bincount(e[:,0],D[e[:,1],k],minlength=n)+np.bincount(e[:,1],D[e[:,0],k],minlength=n))/np.maximum(deg,1))/np.where(deg>0,2,1) for k in range(3)],1)
    new=v+np.where(cloth[:,None],D[one],0)
    # what was under the jacket stays under it
    J=[t for t in T if jac[t[0]]]; f=[one[list(t)] for t in J]; q,c=np.unique(np.sort(np.array([(t[k-1],t[k]) for t in f for k in range(len(t))]),axis=1),axis=0,return_counts=True); edge=np.isin(one,q[c==1]); old=BVHTree.FromPolygons([tuple(q) for q in v],J); now=BVHTree.FromPolygons([tuple(q) for q in new],J); put=0
    for i in np.nonzero(legs|shirt)[0]:
        q,m,k,d=old.find_nearest(V(v[i]),.05)
        if q is None or edge[list(J[k])].any(): continue   # next to its lower edge, but not under it
        a=(V(v[i])-q)@m
        if a>0: continue
        q,m,_,d=now.find_nearest(V(new[i]),.08)
        if q is None: continue
        c=(V(new[i])-q)@m; keep=-min(-a,.004)
        if c>keep: way=np.array(q+m*keep)-new[i]; far=np.linalg.norm(way); new[i]+=way*min(1,.012/max(far,1e-9)); put+=1
    say('TRIM  moved %d points, the farthest %.1f cm, %d kept under the jacket'%((np.linalg.norm(new-v,axis=1)>1e-4).sum(),100*np.linalg.norm(new-v,axis=1).max(),put)); return new
# The lower edge of the jacket came frayed out of the cloth when he sits: the edge is drawn smooth along itself, and the cloth above it follows
def hem(v,W,names,T,jac,say=print):
    g=lambda *k:sum((W[:,names.index(n)] for n in k if n in names),np.zeros(len(v))); _,one=np.unique(np.round(v/2e-4).astype('i8'),axis=0,return_inverse=True); one=one.ravel(); n=one.max()+1; F=[one[list(t)] for t in T if jac[t[0]]]; e=np.sort(np.array([(f[k-1],f[k]) for f in F for k in range(len(f))]),axis=1); e=e[e[:,0]!=e[:,1]]; e,c=np.unique(e,axis=0,return_counts=True)
    many=np.bincount(one,minlength=n); P=np.stack([np.bincount(one,v[:,k],minlength=n)/many for k in range(3)],1); low=np.bincount(one,g('hips','spine1','leg.L','leg.R'),minlength=n)/many>.6; rim=np.zeros(n,bool); rim[e[(c==1)&low[e].all(1)]]=True
    far=np.where(rim,0.,9.)
    for _ in range(40): d=np.linalg.norm(P[e[:,0]]-P[e[:,1]],axis=1); np.minimum.at(far,e[:,0],far[e[:,1]]+d); np.minimum.at(far,e[:,1],far[e[:,0]]+d)
    w=np.where(low,np.clip(1-far/.055,0,1),0); r=e[(c==1)&rim[e].all(1)]
    def mean(P,e): deg=np.bincount(e.ravel(),minlength=n); return np.stack([(np.bincount(e[:,0],P[e[:,1],k],minlength=n)+np.bincount(e[:,1],P[e[:,0],k],minlength=n))/np.maximum(deg,1) for k in range(3)],1),deg>0
    Q=P.copy()
    for _ in range(30): m,ok=mean(Q,r); Q=np.where((rim&ok)[:,None],.5*Q+.5*m,Q); m,ok=mean(Q,e); k=(w*(~rim)*ok*.5)[:,None]; Q=Q+(m-Q)*k
    say('HEM  %d points on the edge, smoothed by up to %.1f mm'%(rim.sum(),1000*np.linalg.norm(Q-P,axis=1).max())); return v+np.where(jac[:,None],(Q-P)[one],0)
# where along the way from front to back the cloth stays put, metres in front of the spine: behind the middle, so more goes in front
MID=[-.040,-.040,-.040,-.040,-.040]
