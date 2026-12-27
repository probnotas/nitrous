# floor.py: where people can walk. Finds smooth lines across the room that keep clear of the furniture. three.js floor: x right, z towards the wide camera
import numpy as np, cv2, json, heapq, os, sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from rig import P, blur
_z=np.load(P+'/mocap/plan/plan.npz'); G=.04; X0,Z0=-5.,-8.4; NX,NZ=250,310   # x from -5 to 5, z from -8.4 (back) to 4
def cell(x,z): return int(round((x-X0)/G)),int(round((z-Z0)/G))
def spot(i,j): return X0+i*G,Z0+j*G
def _maps():
    hard=np.zeros((NZ,NX),bool); low,top=_z['low'],_z['top']; hit=(low<1.9)&(top>.17)
    for iy,ix in np.argwhere(hit):   # Blender y runs away from the camera
        x=float(_z['x0'])+(ix+.5)*float(_z['G']); y=float(_z['y0'])+(iy+.5)*float(_z['G']); i,j=cell(x,-y)
        if 0<=i<NX and 0<=j<NZ: hard[max(0,j-0):j+1,max(0,i-0):i+1]=True
    hard=cv2.morphologyEx(hard.astype('u1'),cv2.MORPH_CLOSE,np.ones((3,3),'u1'))>0
    # the hoses' high ends near the desk post do not count, the desk covers them. Walls: only the gap for the door in the back wall is open
    for j in range(NZ):
        x,z=spot(0,j)
        if z<-7.22:
            for i in range(NX):
                if not .80<spot(i,0)[0]<1.48: hard[j,i]=True
    i0,_=cell(-4.6,0); i1,_=cell(4.4,0); hard[:,:i0]=True; hard[:,i1:]=True
    for x0,x1,z0,z1 in ((-1.33,-.13,-6.26,-5.6),(-.06,.66,-6.3,-5.68),(1.37,2.48,-6.3,-5.7),(2.51,3.48,-6.74,-6.1),(-2.63,-1.85,-6.74,-6.17)): a,b=cell(x0,z0),cell(x1,z1); hard[a[1]:b[1]+1,a[0]:b[0]+1]=True
    return hard
HARD=_maps(); CLEAR=cv2.distanceTransform((~HARD).astype('u1'),cv2.DIST_L2,5)*G
_H=json.load(open(P+'/mocap/plan/hoses.json')); HOSE=np.array([[p[0],-p[1],p[2]] for k,v in _H.items() for p in v if k.startswith('SM_Hose')]); CABLE=np.array([[p[0],-p[1],p[2]] for k,v in _H.items() for p in v if not k.startswith('SM_Hose')])
def clear(x,z): i,j=cell(x,z); return CLEAR[j,i] if 0<=i<NX and 0<=j<NZ else 9.
def route(a,b,via=(),least=.26,like=.42,avoid=()):   # a smooth line from a to b (x,z). avoid: (x,z,radius) of people who stand there
    C=CLEAR.copy()
    if avoid: jj,ii=np.mgrid[0:NZ,0:NX]; 
    for x,z,r in avoid: C=np.minimum(C,np.hypot(X0+ii*G-x,Z0+jj*G-z)-r+least)
    cost=1+6*np.clip((like-C)/like,0,1)**2; cost[C<least]=60.; cost[C<.05]=1e6; pts=[a,*via,b]; line=[]
    for p,q in zip(pts[:-1],pts[1:]):
        s,t=cell(*p),cell(*q); D={s:0.}; F={}; h=[(0,s)]; seen=set()
        while h:
            _,c=heapq.heappop(h)
            if c==t: break
            if c in seen: continue
            seen.add(c)
            for dx,dz,l in((1,0,1),(-1,0,1),(0,1,1),(0,-1,1),(1,1,1.4142),(1,-1,1.4142),(-1,1,1.4142),(-1,-1,1.4142),(2,1,2.236),(1,2,2.236),(-2,1,2.236),(-1,2,2.236),(2,-1,2.236),(1,-2,2.236),(-2,-1,2.236),(-1,-2,2.236)):
                n=(c[0]+dx,c[1]+dz)
                if not(0<=n[0]<NX and 0<=n[1]<NZ): continue
                d=D[c]+l*(cost[c[1],c[0]]+cost[n[1],n[0]])/2
                if d<D.get(n,1e18): D[n]=d; F[n]=c; heapq.heappush(h,(d+np.hypot(n[0]-t[0],n[1]-t[1]),n))
        r=[t]
        while r[-1]!=s: r.append(F[r[-1]])
        r=[spot(*c) for c in r[::-1]]; r[0]=p; r[-1]=q; line+=r if not line else r[1:]
    L=np.array(line,'d')
    # pull it straight where nothing is in the way, then round the corners
    def free(p,q): n=max(2,int(np.hypot(*(q-p))/.03)); t=np.linspace(0,1,n)[:,None]; w=p*(1-t)+q*t; i=np.round((w[:,0]-X0)/G).astype(int); j=np.round((w[:,1]-Z0)/G).astype(int); lim=min(least+.06,max(.12,min(C[j[0],i[0]],C[j[-1],i[-1]]))); return (C[j,i]>=lim-.02).all()
    keep=[0]; i=0
    while i<len(L)-1:
        j=len(L)-1
        while j>i+1 and not free(L[i],L[j]): j-=max(1,(j-i)//8)
        keep.append(j); i=j
    S=L[keep]; d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(S,axis=0),axis=1))]; u=np.linspace(0,d[-1],max(8,int(d[-1]/.03))); R=np.stack([np.interp(u,d,S[:,i]) for i in(0,1)],1)
    for s in(9,5): B=blur(np.concatenate([2*R[:1]-R[1:40][::-1],R,2*R[-1:]-R[-40:-1][::-1]]),s)[len(R[1:40]):len(R[1:40])+len(R)]; w=np.minimum(1,np.minimum(np.arange(len(R)),np.arange(len(R))[::-1])/12)[:,None]; R=R*(1-w)+B*w
    c=np.array([clear(*p) for p in R]); return R,float(c[8:-8].min()) if len(c)>20 else float(c.min())
def chart(lines=(),dots=(),s=3,labels=()):   # a map to look at
    im=np.full((NZ*s,NX*s,3),255,'u1'); h=np.repeat(np.repeat(HARD,s,0),s,1); im[h]=(185,185,185); px=lambda x,z:(int((x-X0)/G*s),int((z-Z0)/G*s))
    for x,z,_ in HOSE: cv2.circle(im,px(x,z),2,(235,205,150),-1)
    e=(0,3.3); cv2.line(im,px(*e),px(-.688*9.5,3.3-9.5),(120,120,240),1); cv2.line(im,px(*e),px(.6715*9.5,3.3-9.5),(120,120,240),1)
    col=[(200,80,0),(0,140,60),(30,30,210),(170,0,170),(0,150,190),(90,90,90),(0,90,200),(120,160,0)]
    for k,l in enumerate(lines): cv2.polylines(im,[np.array([px(*p) for p in l])],False,col[k%len(col)],2,cv2.LINE_AA)
    for k,(x,z,*r) in enumerate(dots): cv2.circle(im,px(x,z),5,(0,0,0),-1); (r and cv2.arrowedLine(im,px(x,z),px(x+.35*np.sin(r[0]),z+.35*np.cos(r[0])),(0,0,220),2,cv2.LINE_AA,tipLength=.35)); labels and cv2.putText(im,labels[k],(px(x,z)[0]+7,px(x,z)[1]-6),0,.45,(0,0,0),1,cv2.LINE_AA)
    return im
if __name__=='__main__':
    D=np.radians; SP={'patch':(-1.44,-1.92,D(-90)),'patch2':(-1.42,-1.0,D(-90)),'cabinet':(-1.93,-3.3,D(-90)),'tape':(-1.70,-3.80,D(-137)),'cases':(-.75,-5.2,D(180)),'press':(1.52,-3.45,D(90)),'records':(1.50,-1.95,D(90)),'mid':(.55,-3.5,0),'mid2':(-.35,-3.1,0),'talk':(.15,-4.4,D(60)),'D1':(-3.2,1.0,D(90)),'D2':(3.0,1.0,D(-90)),'D3':(-2.35,-5.75,0),'D4':(1.04,-7.9,0)}
    L=[];
    for a,b in(('D4','press'),('press','records'),('records','D2'),('D1','patch'),('patch','tape'),('tape','cases'),('cases','D3'),('D3','mid'),('mid','D4'),('cabinet','talk'),('talk','patch2'),('D2','mid2'),('mid2','D1')): l,c=route(SP[a][:2],SP[b][:2]); L.append(l); print(a,b,'length %.1f'%np.linalg.norm(np.diff(l,axis=0),axis=1).sum(),'closest %.2f'%c)
    cv2.imwrite(sys.argv[1],chart(L,list(SP.values()),labels=list(SP)))
