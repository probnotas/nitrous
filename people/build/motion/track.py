# track.py: strings recorded pieces together into one long, unbroken performance for one person
import time
from match import *
from floor import route, clear as room_clear
WALKS=[w for w in WANDER if w[0] not in('40_10','40_11','137_26')]
_L={}
def lib(name='crew',takes=None):
    if name not in _L: _L[name]=Library(takes or WALKS)
    return _L[name]
def cat(A,B): return Clip(np.concatenate([A.R,B.R]),np.concatenate([A.hip,B.hip]),np.concatenate([A.con,B.con]))
HX=None
def on_hose(c):   # how often a foot comes down on a hose
    from floor import HOSE
    S=soles(c); bad=0
    for s,k in(('L',0),('R',2)):
        for a,b in runs((c.con[:,k]>.5)|(c.con[:,k+1]>.5)):
            p=S[s][0][(a+b)//2].mean(0); bad+=np.hypot(HOSE[:,0]-p[0],HOSE[:,1]-p[2]).min()<.10
    return bad
class Track:
    def __init__(s,x,z,a,first=('137_28',1.0),seed=1,log=False):
        c=take(first[0],first[1],first[1]+.08); s.c=here(c,0,x,z,a); s.rng=np.random.default_rng(seed); s.marks=[]; s.log=log; s.seed=seed; s.keep=[]
    @property
    def t(s): return len(s.c)/FPS
    def now(s): return stance(s.c,-1)
    def walk(s,x,z,a,speed=1.05,via=(),tries=14,avoid=(),library='crew',least=.26,wait=0,**k):
        (p,h)=s.now(); line,close=route(tuple(p),(x,z),via=via,avoid=avoid,least=least); P_=Path(line); best=None; first=s.c.cut(len(s.c)-1,len(s.c)); T=time.time()
        for i in range(tries):
            c=follow(lib(library),P_,h,a,first,speed=speed*(.94+.12*s.rng.random()),rng=np.random.default_rng(s.seed*1000+len(s.marks)*50+i),**k); m,f=stance(c,-1); miss=np.hypot(m[0]-x,m[1]-z); turn=abs((f-a+np.pi)%(2*np.pi)-np.pi); X=ground(c)[0]; tight=min(room_clear(*q) for q in X[::5]) if len(X) else 1
            score=c.cost*.6+22*miss+6*turn+(0 if c.done else 100)+3*on_hose(c)+40*max(0,min(close,.27)-tight)+.25*len(c)/FPS/max(P_.len,.6)
            if best is None or score<best[0]: best=(score,c,miss,turn)
        c=best[1]; c=warp(c,x-stance(c,-1)[0][0],z-stance(c,-1)[0][1],0.) if best[2]>.01 else c; s.marks.append(('walk',round(s.t,2),round(len(c)/FPS,2),(round(x,2),round(z,2)))); s.c=cat(s.c,c.cut(1,len(c)))
        if s.log: print('   walk %.1f m in %.1f s, score %.2f, off by %.3f m %.0f deg, hose steps %d, took %.1f s'%(P_.len,len(c)/FPS,best[0],best[2],np.degrees(best[3]),on_hose(c),time.time()-T))
        return s
    def do(s,k,a,b,mirror=False,x=None,z=None,face=None,speed=1.,n=16,ref=0,name=None):   # play seconds a to b of a recording, standing where he is now
        c=take(k,a,b); c=c.mirror() if mirror else c; c=c.slow(speed) if speed!=1 else c; p,h=s.now(); x=p[0] if x is None else x; z=p[1] if z is None else z; h=h if face is None else face; c=here(c,int(ref*FPS),x,z,h); s.marks.append((name or k,round(s.t,2),round(len(c)/FPS,2),(round(float(x),2),round(float(z),2)))); s.c=softjoin(s.c,c,n); return s
    def done(s): c=clear(plant(s.c)); s.c=c; return c
