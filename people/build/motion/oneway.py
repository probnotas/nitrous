# oneway.py: walks made of ONE unbroken recording each: somebody stands, turns, walks and stops, exactly as a real person did it. The recording is laid along the path that is wanted
# (its bends are taken out, the new ones put in), its length is trimmed by whole strides, and the feet are planted again afterwards.
from move import *
from floor import route, clear as gap
wrapa=lambda a:(np.asarray(a)+np.pi)%(2*np.pi)-np.pi
# recording, from, to, how much it is liked less
WALKS1=[('142_13',.6,9.9,0),('142_13',10.2,20.6,0),('142_13',20.2,29.9,0),('142_13',30.1,40.1,0),('136_25',.4,15.2,.2),('82_08',7.7,14.3,0),('82_11',0,6.0,0),('137_26',1.2,7.4,.2),('137_27',1.4,5.7,.2),('136_20',.2,8.4,.4),
 ('15_03',4.9,11.5,.1),('15_03',12.3,18.8,.1),('15_03',18.4,25.4,.1),('15_03',25.4,32.2,.1),('15_03',32.3,38.8,.1),('15_03',39.2,45.7,.1),('15_03',46.0,53.0,.1),('15_03',53.3,60.6,.3),('15_03',69.6,77.5,.2),('15_03',87.4,94.8,.2),('15_03',95.5,102.5,.3),
 ('15_09',4.2,11.0,0),('15_09',12.0,18.4,0),('15_09',19.2,25.7,0),('15_09',34.2,40.7,0),('15_09',40.6,47.5,.1),('15_09',47.8,55.9,.1),('15_09',56.1,62.4,0),('15_01',4.4,10.9,.2),('15_01',11.6,17.5,.2),('15_01',17.4,24.8,.3),('15_14',5.0,11.9,.4),('15_14',12.4,18.3,.4),('15_14',18.0,24.3,.4),
 ('69_13',.2,4.5,.1),('69_13',4.4,8.7,.1),('69_13',8.6,12.9,.1),('69_13',12.8,17.2,.1),('69_13',17.0,21.6,.1),('69_13',21.5,26.2,.1),('69_13',26.0,30.6,.1),('69_13',30.5,35.4,.1),('69_14',4.1,8.6,.2),('69_14',8.7,13.5,.2),('69_14',13.3,18.5,.2),('69_14',18.2,23.1,.2),('69_14',27.5,32.0,.2),('91_29',2.3,9.8,.4),('91_29',10.2,17.6,.4),('111_36',.6,6.9,.5)]
class Seg:
    def __init__(s,k,a,b,less,flip):
        c=take(k,a,b); c=c.mirror() if flip else c; s.name=k+('m' if flip else '')+'@%g'%a; s.less=less; n=len(c); p,h=ground(c,(4,7)); d=np.r_[0,np.linalg.norm(np.diff(p,axis=0),axis=1)]; v=blur(d[:,None],3)[:,0]*FPS; d=np.maximum(v-.05,0)/FPS; s.s=np.cumsum(d); s.L=s.s[-1]
        # the line that was walked, evenly spaced and without the wobble of each step
        u=np.r_[s.s[0],s.s[1:]+1e-9*np.arange(1,n)]; U=np.linspace(0,s.L,max(8,int(s.L/.02))); line=np.stack([np.interp(U,u,p[:,i]) for i in(0,1)],1); pad=np.concatenate([2*line[:1]-line[1:25][::-1],line,2*line[-1:]-line[-25:-1][::-1]]); line=blur(pad,12)[24:24+len(line)]; t=np.gradient(line,axis=0); s.dir=np.unwrap(np.arctan2(t[:,0],t[:,1])); s.U=U; dr=np.interp(s.s,U,s.dir); on=np.stack([np.interp(s.s,U,line[:,i]) for i in(0,1)],1)
        s.face=np.unwrap(h)-dr; s.face-=2*np.pi*np.round(np.median(s.face)/(2*np.pi)); Y=yaw(-h); s.q=np.stack([cont(m2q(x)) for x in np.swapaxes(local(Y[:,None]@c.R),0,1)],1); s.off=np.einsum('nij,nj->ni',Y,c.hip-np.stack([p[:,0],0*h,p[:,1]],1)); e=np.stack([p[:,0]-on[:,0],0*h,p[:,1]-on[:,1]],1); s.e=np.einsum('nij,nj->ni',yaw(-dr),e); s.con=c.con; s.turn0,s.turn1=float(wrapa(s.face[0])),float(wrapa(s.face[-1])); s.v=v; s.bend=float(abs(s.dir-np.linspace(s.dir[0],s.dir[-1],len(s.dir))).max())
        X=fk(world(q2m(s.q)),s.off); s.F=np.concatenate([X[:,i] for i in(TL,TR,BI['hand.L'],BI['hand.R'])],1); s.F=np.concatenate([s.F,np.gradient(s.F,axis=0)*8],1)
    def cuts(s,D):   # leave out whole strides, or walk some twice, until it is about D long: from frame i it goes on at frame j
        if D/1.10<s.L<D*1.10: return None
        longer=s.L<D
        ok=np.where(s.v>.42)[0]; best=None
        for i in ok[::1]:
            for j in ok[(ok<i-14) if longer else (ok>i+14)]:
                l=s.s[j]-s.s[i]; r=D/(s.L-l)
                if not .90<r<1.10: continue
                m=np.linalg.norm(s.F[i]-s.F[j])+.6*abs(s.face[i]-s.face[j])+.8*abs(np.log(r))
                if best is None or m<best[0]: best=(m,i,j)
        return best
_S=None
def segs():
    global _S
    if _S is None: _S=[Seg(*w,f) for w in WALKS1 for f in(0,1)]
    return _S
def lay(s,line,h0,h1,cut=None,N=7):   # this recording along that line, from facing h0 to facing h1
    q,off,face,ds,e,con=s.q,s.off,s.face,np.r_[0,np.diff(s.s)],s.e,s.con
    if cut:   # the two strides run into each other over a few frames
        _,i,j=cut; k=np.arange(-N,N+1); w=ease((k+N)/(2*N)); A,B=i+k,(j+k).clip(0,len(q)-1); mix=lambda x:np.concatenate([x[:i-N],x[A]*(1-w).reshape((-1,)+(1,)*(x.ndim-1))+x[B]*w.reshape((-1,)+(1,)*(x.ndim-1)),x[j+N+1:]]); qa,qb=q[A],q[B]; qb=np.where((qa*qb).sum(2,keepdims=True)<0,-qb,qb); qm=np.stack([slerp(qa[:,b],qb[:,b],w) for b in range(nB)],1); q=np.concatenate([q[:i-N],qm,q[j+N+1:]]); off,face,ds,e=mix(off),mix(face),mix(ds),mix(e); con=np.concatenate([con[:i-N],np.where((w>.5)[:,None],con[B],con[A]),con[j+N+1:]])
    line=np.asarray(line,'d'); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(line,axis=0),axis=1))]; D=d[-1]; u=np.cumsum(ds); r=D/u[-1]; u=u*r; pad=np.concatenate([2*line[:1]-line[1:12][::-1],line,2*line[-1:]-line[-12:-1][::-1]]); L2=blur(pad,4)[11:11+len(line)]; t=np.gradient(L2,axis=0); dr=np.unwrap(np.arctan2(t[:,0],t[:,1])); dr=np.interp(u,d,dr); P2=np.stack([np.interp(u,d,line[:,i]) for i in(0,1)],1)
    h=dr+face; a0=wrapa(h0-h[0]); a1=wrapa(h1-h[-1]); w0=1-ease(u/min(1.1,D*.45)); w1=ease((u-(D-min(1.1,D*.45)))/min(1.1,D*.45)); h=h+a0*w0+a1*w1; Y=yaw(h); R=Y[:,None]@world(q2m(q)); E=np.einsum('nij,nj->ni',yaw(dr),e*r); hip=np.einsum('nij,nj->ni',Y,off)+np.stack([P2[:,0],0*h,P2[:,1]],1)+E; return Clip(R,hip,con),r,a0,a1
def oneway(p0,h0,x,z,a,rng,least=.34,avoid=(),via=(),speed=None,not_=(),log=False):
    line,close=route(tuple(p0),(x,z),via=via,avoid=avoid,least=least); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(line,axis=0),axis=1))]; D=d[-1]; k=lambda u:np.stack([np.interp(u,d,line[:,i]) for i in(0,1)]); g=min(.45,D*.3); s0=k(g)-k(0); s1=k(D)-k(D-g); d0,d1=np.arctan2(*s0),np.arctan2(*s1); want0,want1=wrapa(h0-d0),wrapa(a-d1); cand=[]
    for s in segs():
        r=D/s.L; t0,t1=wrapa(want0-s.turn0),wrapa(want1-s.turn1); med=np.median(s.v[s.v>.4]); c=s.less+1.5*abs(t0)+1.1*abs(t1)+.5*abs(s.bend)+(3*abs(np.log(r)) if .90<r<1.10 else .25 if r<1 else .30+.5*max(0,r-1.5))+(0 if speed is None else 1.2*abs(np.log(med/speed)))+(.8 if s.name in not_ else 0); cand.append((c+.10*rng.random(),s))
    cand.sort(key=lambda q:q[0]); out=[]
    for c,s in cand[:5]:
        fits=D/1.10<s.L<D*1.10; cut=None if fits else s.cuts(D)
        if not fits and cut is None: continue
        w,r,a0,a1=lay(s,line,h0,a,cut); out.append((c+(cut[0]*1.2 if cut else 0)+2*abs(np.log(r)),w,s,r,a0,a1,cut))
    out.sort(key=lambda q:q[0]); c,w,s,r,a0,a1,cut=out[0]
    if log: print('   %.1f m, turn %.0f then %.0f: %s, %.1f m of it at %.2f m/s, stretched %.2f, helped round by %.0f and %.0f degrees%s, cost %.2f, gap %.2f'%(D,*np.degrees([want0,want1]),s.name,s.L,np.median(s.v[s.v>.4]),r,*np.degrees([a0,a1]),', %.1f s %s (%.2f)'%(abs(cut[2]-cut[1])/FPS,'cut out' if cut[2]>cut[1] else 'walked twice',cut[0]) if cut else '',c,close))
    w.src=s.name; return w
if __name__=='__main__':
    for s in segs():
        if 'm@' not in s.name: print('%-12s %.1f m in %.1f s at %.2f m/s, faces %4.0f at the start, %4.0f at the end, bends %3.0f'%(s.name,s.L,len(s.s)/FPS,np.median(s.v[s.v>.4]),np.degrees(s.turn0),np.degrees(s.turn1),np.degrees(s.bend)))
