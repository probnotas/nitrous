# gaitcheck.py [take ...]   How normal is a walk? Steps a minute, length of a step, arm swing, knees ... of every recording, straight from the recording itself (no retargeting), against what people do on average
# On average (men, own pace): 105 to 115 steps a minute, 1.3 m/s, step = .42 of the body height, knee 5 deg at heel strike, 18 in stance, 60 in swing, the hand swings 35 to 45 cm, hips turn 8, tip 7, chest turns 8, step width 8 to 12 cm
import sys,glob,os,numpy as np
from rig import P,blur,nrm
J=lambda n,k:n.index(k)
def steps(z,fps):   # the moments when a heel lands: furthest ahead of the hips
    return z
def look(k,raw=True,X=None,n=None,fps=60,win=None):
    if X is None: z=np.load(P+'/mocap/npz/%s.npz'%k); n=[str(x) for x in z['names']]; X=z['X'].astype('d')
    g=lambda a:X[:,J(n,a)]; hip=(g('LeftUpLeg')+g('RightUpLeg'))/2; leg=np.linalg.norm(z['rest'][J(n,'LeftUpLeg')]-z['rest'][J(n,'LeftLeg')])+np.linalg.norm(z['rest'][J(n,'LeftLeg')]-z['rest'][J(n,'LeftFoot')]) if raw else 1.; s=.86/leg if raw else 1.
    p=blur(hip[:,[0,2]],20)*s; v=np.gradient(p,axis=0)*fps; sp=np.linalg.norm(v,axis=1); h=np.unwrap(np.arctan2(v[:,0],v[:,1])); turn=np.abs(np.gradient(blur(h[:,None],12)[:,0]))*fps; ok=(sp>.55)&(turn<np.radians(28)); d=np.diff(np.r_[0,ok.astype(int),0]); R=[(a,b) for a,b in zip(np.where(d==1)[0],np.where(d==-1)[0]) if b-a>fps*1.8]
    out=[]
    for a,b in R:
        i=slice(a,b); f=np.stack([np.sin(h[i]),0*h[i],np.cos(h[i])],1); r=np.stack([f[:,2],0*h[i],-f[:,0]],1); al=lambda q:((q[i]-hip[i])*f).sum(1)*s; si=lambda q:((q[i]-hip[i])*r).sum(1)*s; H=[]; ang=lambda A,B,C:np.degrees(np.arccos((nrm(B[i]-A[i])*nrm(C[i]-B[i])).sum(1).clip(-1,1)))
        for S in('Left','Right'):
            y=blur((al(g(S+'Foot')))[:,None],3)[:,0]; pk=[j for j in range(3,len(y)-3) if y[j]==y[max(0,j-14):j+15].max() and y[j]>.12]; H+=[(j,S) for j in pk]
        H.sort(); 
        if len(H)<3: continue
        t=np.diff([q[0] for q in H]); t=t[(t>14)&(t<90)]
        if not len(t): continue
        st=np.median(t)/fps; kn={S:ang(g(S+'UpLeg'),g(S+'Leg'),g(S+'Foot')) for S in('Left','Right')}; q=lambda x:np.percentile(x,97)-np.percentile(x,3)
        hand=np.mean([q(al(g(S+'Hand'))) for S in('Left','Right')]); el=np.mean([ang(g(S+'Arm'),g(S+'ForeArm'),g(S+'Hand')).mean() for S in('Left','Right')]); hs=np.mean([kn[S][j] for j,S in H]); sw=np.mean([np.percentile(kn[S],98) for S in kn]); lo=np.mean([np.percentile(kn[S],4) for S in kn])
        px=g('LeftUpLeg')[i]-g('RightUpLeg')[i]; sh=g('LeftArm')[i]-g('RightArm')[i]; T=lambda w:np.degrees(np.unwrap(np.arctan2((w*f).sum(1),(w*r).sum(1)))); bob=q(blur(hip[i][:,[1]],2)[:,0]-blur(hip[i][:,[1]],40)[:,0])*s; tip=q(np.degrees(np.arcsin(nrm(px)[:,1]))); out_=np.mean([np.abs(si(g(S+'Hand'))).mean() for S in('Left','Right')]); lean=np.degrees(np.arcsin((nrm(g('Neck')[i]-g('Hips')[i])*f).sum(1))).mean(); wid=np.median(np.abs([si(g(S+'Foot'))[j] for j,S in H]))*2
        out.append(dict(k=k,a=a/fps,b=b/fps,v=sp[i].mean(),cad=60/st,step=sp[i].mean()*st,hand=hand*100,elbow=el,hs=hs,swing=sw,low=lo,turn=q(T(px)),tip=tip,chest=q(T(sh)),bob=bob*100,out=out_*100,lean=lean,wide=wid*100))
    return out
if __name__=='__main__':
    T=sys.argv[1:] or sorted(os.path.basename(f)[:-4] for f in glob.glob(P+'/mocap/npz/*.npz')); A=[]
    for k in T:
        try: A+=look(k)
        except Exception as e: print(k,'?',repr(e)[:80])
    N=dict(cad=(108,12),v=(1.2,.25),hand=(38,14),hs=(7,6),swing=(62,7),low=(4,4),turn=(9,5),tip=(7,3.5),chest=(9,6),bob=(4.2,1.4),out=(27,5),lean=(3,4),elbow=(28,12),wide=(10,5))
    for o in A: o['odd']=float(np.mean([min(3,abs(o[q]-m)/w) for q,(m,w) in N.items()]))
    A.sort(key=lambda o:o['odd']); print('%-8s %5s %5s %5s %5s %5s | %5s %5s %5s | %5s %5s %5s | %5s %5s %5s %5s | %5s %5s %5s'%('take','from','to','m/s','st/min','step','hand','out','elbow','knee0','swing','low','turn','tip','chest','bob','lean','wide','ODD'))
    for o in A[:60]: print('%-8s %5.1f %5.1f %5.2f %5.0f %5.2f | %5.0f %5.0f %5.0f | %5.0f %5.0f %5.0f | %5.0f %5.0f %5.0f %5.1f | %5.0f %5.0f %5.2f'%tuple(o[q] for q in('k','a','b','v','cad','step','hand','out','elbow','hs','swing','low','turn','tip','chest','bob','lean','wide','odd')))
