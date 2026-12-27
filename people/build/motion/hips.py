# hips.py   How much every recording sways: hips to the side (cm), hips tipping and turning (degrees), arms swinging (degrees), chest turning. To pick plain walks
import sys; from move import *; from match import WANDER
print('%-8s %5s %5s | %5s %5s %5s | %5s %5s %5s | %s'%('take','secs','m/s','side','tip','turn','arms','elbow','chest','head nod'))
for k,a,b,*_ in WANDER:
    c=take(k,a,b); p,h=ground(c,(12,14)); v=np.linalg.norm(np.gradient(blur(p,6),axis=0),axis=1)*FPS; m=v>.6
    if m.sum()<30: print(k,'%.0f'%(len(c)/FPS),'hardly walks'); continue
    Y=yaw(-h); D_=lambda j:Y@(c.R[:,BI[j]]@BR[BI[j]].T); P_=D_('hips'); C_=D_('spine3'); off=np.einsum('nij,nj->ni',Y,c.hip-np.stack([p[:,0],0*h,p[:,1]],1)); q=lambda x:np.percentile(x[m]-np.median(x[m]),[5,95]).ptp() if hasattr(np.ndarray,'ptp') else float(np.diff(np.percentile(x[m],[5,95]))[0])
    tip=np.degrees(np.arcsin(P_[:,1,0].clip(-1,1))); turn=np.degrees(np.arctan2(P_[:,0,2],P_[:,2,2])); ch=np.degrees(np.arctan2(C_[:,0,2],C_[:,2,2])); X=fk(c.R,c.hip); arm=[]; el=[]
    for s in 'LR': d=np.einsum('nij,nj->ni',Y,X[:,BI['hand.'+s]]-X[:,BI['arm.'+s]]); arm.append(q(np.degrees(np.arctan2(d[:,2],-d[:,1])))); u=nrm(X[:,BI['fore.'+s]]-X[:,BI['arm.'+s]]); w=nrm(X[:,BI['hand.'+s]]-X[:,BI['fore.'+s]]); el.append(np.degrees(np.arccos((u*w).sum(1).clip(-1,1)))[m].mean())
    nod=np.degrees(np.arcsin((D_('head')@np.array([0,0,1.]))[:,1].clip(-1,1))); print('%-8s %5.0f %5.2f | %5.1f %5.1f %5.1f | %5.0f %5.0f %5.1f | %5.0f'%(k,m.sum()/FPS,v[m].mean(),100*q(off[:,0]),q(tip),q(turn),np.mean(arm),np.mean(el),q(ch),np.median(nod[m])))
