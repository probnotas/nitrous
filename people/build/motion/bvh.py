# bvh.py   Reads the movement recordings into plain arrays: people/mocap/npz/<take>.npz at 60 frames a second, metres, Y up
import numpy as np, sys, os, glob
P=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); UNIT=.0254/.45
def read(f):
    L=open(f,encoding='ascii',errors='replace').read().split('\n'); names,par,off,chan,st=[],[],[],[],[]; i=0; cur=-1; end=False
    while not L[i].startswith('MOTION'):
        t=L[i].split(); i+=1
        if not t: continue
        if t[0] in('ROOT','JOINT'): names.append(t[1]); par.append(cur); cur=len(names)-1; off.append([0,0,0]); chan.append([])
        elif t[0]=='End': names.append(names[cur]+'_end'); par.append(cur); cur=len(names)-1; off.append([0,0,0]); chan.append([])
        elif t[0]=='OFFSET': off[cur]=[float(x) for x in t[1:4]]
        elif t[0]=='CHANNELS': chan[cur]=t[2:]
        elif t[0]=='{': st.append(cur)
        elif t[0]=='}': cur=par[st.pop()]
    n=int(L[i+1].split()[1]); dt=float(L[i+2].split()[2]); D=np.array([np.fromstring(x,sep=' ') for x in L[i+3:i+3+n]]); return names,np.array(par),np.array(off),chan,D,dt
def rot(ax,a):
    c,s=np.cos(a),np.sin(a); R=np.zeros(a.shape+(3,3)); R[...,0,0]=R[...,1,1]=R[...,2,2]=1; i,j={'X':(1,2),'Y':(2,0),'Z':(0,1)}[ax]; R[...,i,i]=c; R[...,j,j]=c; R[...,i,j]=-s; R[...,j,i]=s; return R
def world(names,par,off,chan,D):
    n=len(D); J=len(names); W=np.zeros((n,J,3,3)); X=np.zeros((n,J,3)); k=0
    for j in range(J):
        R=np.tile(np.eye(3),(n,1,1)); t=np.tile(off[j],(n,1))
        for c in chan[j]:
            v=D[:,k]; k+=1
            if c.endswith('position'): t[:,'XYZ'.index(c[0])]=v
            else: R=R@rot(c[0],np.radians(v))
        if par[j]<0: W[:,j]=R; X[:,j]=t
        else: W[:,j]=W[:,par[j]]@R; X[:,j]=X[:,par[j]]+np.einsum('nij,nj->ni',W[:,par[j]],t)
    return W,X
if __name__=='__main__':
    os.makedirs(P+'/mocap/npz',exist_ok=True)
    for f in sorted(glob.glob(P+'/mocap/bvh/*.bvh')):
        names,par,off,chan,D,dt=read(f); W,X=world(names,par,off,chan,D); step=max(1,round((1/60)/dt)); k=os.path.basename(f)[:-4]
        # frame 0 is a T-pose somebody added; keep it apart
        np.savez_compressed(P+'/mocap/npz/%s.npz'%k,names=names,par=par,rest=X[0].astype('f4')*UNIT,restW=W[0].astype('f4'),X=(X[1::step]*UNIT).astype('f4'),W=W[1::step].astype('f4'),fps=1/(dt*step))
        print(k,'%.1fs'%(len(D)*dt),'fps in %.0f'%(1/dt),flush=True)
