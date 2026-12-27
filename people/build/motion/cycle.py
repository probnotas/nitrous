# cycle.py   One clean stride out of recordings of real people walking: every stride is cut out, laid over the others by its two heel strikes, and averaged. gait.py walks with it
# Seen from somebody who moves along evenly (x to his left, y up, z ahead). Phase 0: left heel lands, .5: right heel lands
import sys; from move import *
N=64; UPB=['hips','spine1','spine2','spine3','neck','head','clav.L','arm.L','fore.L','hand.L','clav.R','arm.R','fore.R','hand.R']; FT=['foot.L','toe.L','foot.R','toe.R']
# recording, from, to (seconds): plain straight walking, picked with gaitcheck.py
GOOD={'82':[('82_13',.1,3.4),('82_08',9.4,13.6),('82_11',1.4,4.9)],'137':[('137_26',2.6,5.4),('137_27',2.7,4.9)],'16':[('16_34',.05,1.9)],'91':[('91_29',3.4,8.4),('91_29',11.0,15.9)],'86':[('86_10',5.5,7.6)],'15':[('15_03',.2,3.5),('15_09',5.2,9.5),('15_03',47.2,51.6)],'138':[('138_12',.1,2.6),('138_11',.1,3.6)]}
def qmean(q,w=None):   # the middle of a pile of turns: q  K x ... x 4
    r=q[0]; q=np.where((q*r).sum(-1,keepdims=True)<0,-q,q); return nrm(q.mean(0) if w is None else np.tensordot(w,q,1))
def strides(k,a,b):
    c=take(k,a,b); n=len(c); t=np.arange(n)/FPS; T=(t-t.mean())/max(t.std(),1e-6); A=np.stack([np.ones(n),T,T**2,T**3],1)[:,:(4 if n>75 else 3)]; fit=lambda y:A@np.linalg.lstsq(A,y,rcond=None)[0]; p=np.stack([fit(c.hip[:,0]),fit(c.hip[:,2])],1); v=np.gradient(p,axis=0)*FPS; h=np.unwrap(np.arctan2(v[:,0],v[:,1])); sp=np.linalg.norm(v,axis=1); Y=yaw(-h); X=fk(c.R,c.hip); S=soles(c,X); g=np.stack([p[:,0],0*h,p[:,1]],1)
    rel=lambda q:np.einsum('nij,nj->ni',Y,q-g); an={s:rel(X[:,BI['foot.'+s]]) for s in 'LR'}; hs=[]
    for s in 'LR':   # heel strikes: the ankle is as far ahead as it gets
        y=blur(an[s][:,2:],.8)[:,0]
        for i in range(2,n-2):
            if y[i]==y[max(0,i-8):i+9].max() and y[i]>.12:
                d=(y[i-1]-y[i+1])/(2*(y[i-1]-2*y[i]+y[i+1])-1e-12); hs.append((i+float(np.clip(d,-.5,.5)),s))
    hs.sort(); D_=np.swapaxes(Y[:,None]@c.R@np.swapaxes(BR,1,2),0,1); q={b:cont(m2q(D_[BI[b]])) for b in UPB+FT}; hip=rel(c.hip); out=[]
    for i in range(len(hs)-2):
        (a0,s0),(m,s1),(b0,s2)=hs[i:i+3]
        if s0!='L' or s1!='R' or s2!='L' or not 24<b0-a0<46: continue
        ph=np.arange(N)/N; u=np.where(ph<.5,a0+(m-a0)*ph*2,m+(b0-m)*(ph*2-1)); at=lambda x:np.stack([np.interp(u,np.arange(n),x[:,j]) for j in range(x.shape[1])],1); out.append(dict(q={b:nrm(at(q[b])) for b in q},hip=at(hip),an={s:at(an[s]) for s in 'LR'},T=(b0-a0)/FPS,v=float(np.interp((a0+b0)/2,np.arange(n),sp)),m=(m-a0)/(b0-a0)))
    return out
QM=np.array([1,-1,-1,1.])   # a turn seen in the mirror (left and right swapped)
def mirrored(o):   # the other half of the stride, seen in a mirror, is a stride too
    r=lambda x:np.roll(x,-N//2,0); sw=lambda b:b[:-1]+('R' if b[-1]=='L' else 'L') if b[-2]=='.' else b; return dict(q={b:r(o['q'][sw(b)])*QM for b in o['q']},hip=r(o['hip'])*(-1,1,1),an={s:r(o['an']['R' if s=='L' else 'L'])*(-1,1,1) for s in 'LR'},T=o['T'],v=o['v'],m=.5)
def smooth(x,k=7):   # keep only the slow part of something that repeats
    f=np.fft.rfft(x,axis=0); f[k+1:]=0; return np.fft.irfft(f,len(x),axis=0)
def model(ks,even=1.,h=7):   # the average of some strides. even: 1 left and right walk alike, 0 as recorded
    O=[o for k in ks for w in GOOD[k] for o in strides(*w)]; assert O,ks; M=O+[mirrored(o) for o in O]; w=np.r_[np.full(len(O),1-even/2),np.full(len(O),even/2)]/len(O); vv=np.array([o['v'] for o in M]); T=np.array([o['T'] for o in M])
    q={b:nrm(smooth(qmean(np.stack([o['q'][b]*np.sign(o['q'][b][:1,3:]+1e-9) for o in M]),w),h)) for b in UPB+FT}; av=lambda f:smooth(np.tensordot(w,np.stack([f(o) for o in M]),1),h); return dict(q=q,hip=av(lambda o:o['hip']),an={s:av(lambda o:o['an'][s]) for s in 'LR'},v=float(w@vv),T=float(w@T),n=len(O))
def eul(q):   # turn about up (to his left), tip ahead, tip to his right, in degrees
    f=q2m(q); return np.degrees(np.stack([np.arctan2(f[:,0,2],f[:,2,2]),-np.arcsin(f[:,1,2].clip(-1,1)),np.arctan2(f[:,1,0],f[:,1,1])],1))
if __name__=='__main__':
    for k in GOOD:
        m=model([k]); H,C,E=[eul(m['q'][b]) for b in('hips','spine3','head')]; r=lambda x:'%4.0f..%-4.0f'%(x.min(),x.max()); D0={b:q2m(m['q'][b]) for b in m['q']}; el=[]; sh=[]
        for s in 'LR':
            U=(D0['arm.'+s]@BR[BI['arm.'+s]]@BOFF[BI['fore.'+s]]); F=(D0['fore.'+s]@BR[BI['fore.'+s]]@BOFF[BI['hand.'+s]]); el.append(np.degrees(np.arccos((nrm(U)*nrm(F)).sum(1)))); sh.append(np.degrees(np.arctan2(U[:,2],-U[:,1])))
        print('%-4s %2d strides %.2f m/s, %3.0f steps/min, step %.2f | hips turn %s tip ahead %s side %s | sway %.1f cm bob %.1f cm | chest turn %s ahead %s | head ahead %s | shoulder %s elbow %s'%(k,m['n'],m['v'],120/m['T'],m['v']*m['T']/2,r(H[:,0]),r(H[:,1]),r(H[:,2]),np.ptp(m['hip'][:,0])*100,np.ptp(m['hip'][:,1])*100,r(C[:,0]),r(C[:,1]),r(E[:,1]),r(sh[0]),r(el[0])))
