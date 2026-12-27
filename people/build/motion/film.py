# film.py OUT take[:from-to][@yaw] ...   Rows of poses drawn with the real body, to judge the movement by eye
import numpy as np, cv2, sys, os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from rig import *
d=np.load(P+'/mocap/dummy.npz'); V0,T0,W0=d['v'].astype('d'),d['t'],d['w'].astype('d')
# fingers and root simply follow the hand and hips
LINK=np.array([next(BI[NAMES[k]] for k in iter(lambda c=[j]:(c.append(PAR[c[-1]]) or c[-2]),None) if NAMES[k] in BI) if j else 0 for j in range(len(NAMES))])
WB=np.zeros((len(V0),len(BODY))); np.add.at(WB.T,LINK,W0.T); WB/=WB.sum(1,keepdims=True)
def skin(R,hip): X=fk(R[None],hip[None])[0]; M=np.einsum('bij,bkj->bik',R,BR); t=X-np.einsum('bij,bj->bi',M,HA[B]); return np.einsum('vb,bij,vj->vi',WB,M,V0)+WB@t
def draw(im,v,cx,gy,s,az,el=.12,tint=(225,226,228)):
    ca,sa=np.cos(az),np.sin(az); x=v[:,0]*ca-v[:,2]*sa; z=v[:,0]*sa+v[:,2]*ca; y=v[:,1]*np.cos(el)-z*np.sin(el); zz=z*np.cos(el)+v[:,1]*np.sin(el); p=np.stack([cx+x*s,gy-y*s],1); t=T0[np.argsort(zz[T0].mean(1))]; a,b,c=[np.stack([x,y,zz],1)[t[:,i]] for i in range(3)]; n=nrm(np.cross(b-a,c-a)); k=n[:,2]>-.05; sh=(.42+.58*np.clip(n@nrm(np.array([-.35,.75,.55])),0,1))
    for q,g in zip(p[t[k]],sh[k]): cv2.fillConvexPoly(im,(q*8).astype('i4'),tuple(float(c*g) for c in tint),cv2.LINE_AA,3)
def row(R,hip,N=13,w=118,h=205,s=98.,yaw0=.5,label='',t0=0,fps=30,follow=True):
    im=np.full((h,N*w,3),250,'u1'); hd=np.arctan2(*(R[0,0]@BR[0].T@np.array([0,0,1.]))[[0,2]])
    for i in range(N):
        q=min(len(R)-1,int((i+.5)*len(R)/N)); v=skin(R[q],hip[q]); v=v-np.array([hip[q,0],0,hip[q,2]]); cv2.line(im,(w*i+8,h-20),(w*(i+1)-8,h-20),(215,215,215),1); draw(im,v,w*(i+.5),h-20,s,-(hd)-yaw0+0); cv2.putText(im,'%.1f'%(t0+q/fps),(w*i+4,h-4),0,.32,(120,120,120),1,cv2.LINE_AA)
    cv2.putText(im,label,(4,12),0,.42,(0,0,0),1,cv2.LINE_AA); return im
def load(k,r=None):
    z=np.load(P+'/mocap/our/%s.npz'%k); R=q2m(z['q']); hip=z['hip'].astype('d'); a,b=(0,len(R)) if not r else (int(float(r.split('-')[0])*30),int(float(r.split('-')[1])*30)); return R[a:b],hip[a:b],z['con'][a:b],a/30
if __name__=='__main__':
    rows=[]
    for a in sys.argv[2:]:
        a,_,y=a.partition('@'); k,_,r=a.partition(':'); R,hip,con,t0=load(k,r); rows.append(row(R,hip,label='%s  %.1fs'%(k,len(R)/30),t0=t0,yaw0=float(y) if y else .5))
    cv2.imwrite(sys.argv[1],np.vstack(rows),[cv2.IMWRITE_JPEG_QUALITY,88])
