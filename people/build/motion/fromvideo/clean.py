# puts left and right back where they belong, fills the gaps and calms the jitter of a walk read from video (pose.swift). IN.json OUT.json
import sys,json,numpy as np
o=json.load(open(sys.argv[1])); K=['root','spine','neck','head','top','armL','foreL','handL','armR','foreR','handR','thighL','shinL','footL','thighR','shinR','footR']; n=len(o); ok=np.array(['joints' in f for f in o]); C=np.zeros((n,17,3))
for i,f in enumerate(o):
    if ok[i]: M=np.array(f['camera']); P=np.array([f['joints'][k] for k in K]); C[i]=(P-M[3])@M[:3].T   # as the camera sees it, so that nothing depends on which way the hips were guessed to face
    if ok[i]: C[i]-=C[i,0]
for a in range(3):
    for j in range(17): C[~ok,j,a]=np.interp(np.flatnonzero(~ok),np.flatnonzero(ok),C[ok,j,a])
def swap(P,part): Q=P.copy(); L=[K.index(k+'L') for k in part]; R=[K.index(k+'R') for k in part]; Q[L],Q[R]=P[R],P[L]; return Q
LEG,ARM=('thigh','shin','foot'),('arm','fore','hand')
for part in (LEG,ARM):   # the cheapest way through time: keep or swap each moment, so that nothing jumps
    opt=np.stack([C,np.array([swap(P,part) for P in C])]); idx=[K.index(k+s) for k in part[1:] for s in 'LR']; cost=np.zeros(2); back=[]
    for i in range(1,n): step=np.array([[np.linalg.norm(opt[b,i][idx]-opt[a,i-1][idx],axis=1).sum() for a in range(2)] for b in range(2)])+np.array([[0,.05],[.05,0]]); tot=step+cost[None]; back.append(tot.argmin(1)); cost=tot.min(1)
    s=[int(cost.argmin())]; [s.append(int(b[s[-1]])) for b in back[::-1]]; s=np.array(s[::-1]); s=s if s.mean()<=.5 else 1-s; C=np.where(s[:,None,None]==1,opt[1],opt[0]); print('SWAPPED:',part[0],int(s.sum()),'of',n)
med=lambda X,r:np.median(np.stack([X[np.clip(np.arange(n)+k,0,n-1)] for k in range(-r,r+1)]),0)
C=med(C,2); g=np.exp(-.5*(np.arange(-3,4)/1.2)**2); g/=g.sum(); C=sum(w*C[np.clip(np.arange(n)+k,0,n-1)] for w,k in zip(g,range(-3,4)))
json.dump([dict(t=f['t'],joints={k:C[i,j].tolist() for j,k in enumerate(K)}) for i,f in enumerate(o)],open(sys.argv[2],'w'))
