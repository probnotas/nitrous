# him.py [name ...]   The masked player away from his seat: gets up, bops, walks around, dances, sits down again. Every piece starts and ends in the seated pose.
import sys, hashlib, json, multiprocessing as mp; import track; from track import *
D=np.radians; OUT=P+'/mocap/him/'; SX,SZ=-.03,-.52; _s=np.load(P+'/mocap/seat.npz')
COOL=[(k,0,None) for k in('142_04','142_13','91_12','91_23','104_44','132_29','132_42')]+[(k,a,b,5.) for k,a,b in WALKS]
def seat(n=3): return Clip(np.repeat(_s['R'][None],n,0),np.repeat((_s['hip']+[SX,0,SZ])[None],n,0),np.ones((n,4)))
UP=dict(a=('111_10',0,1.95),b=('111_09',2.2,4.2),c=('114_06',2.5,4.9)); DOWN=dict(a=('143_18',.35,1.8),b=('143_18',3.1,4.45),c=('113_15',.75,3.1))
STAND=(SX,-.70)   # where he stands behind the desk
# moves he can do. name: recording, from, to, mirrored
MOVE={'twist':('15_04',108.9,114.4,0),'patch':('15_04',117.,122.9,0),'bounce':('15_04',123.,126.4,0),'funk':('15_04',132.2,139.2,0),'funkR':('15_04',132.2,139.2,1),'swing':('15_12',45.,49.4,0),'step':('111_05',.8,7.4,0),'stepR':('111_05',.8,7.4,1),'spin':('113_04',.2,7.9,0),'spinR':('113_04',.2,7.9,1),'salsa':('60_12',.6,12.4,0),'salsaR':('60_12',.6,12.4,1),'bob':('131_02',2.3,8.6,0),'bobR':('131_02',2.3,8.6,1),'hands':('15_12',25.6,31.2,0),'idle':('137_28',2,8,0),'nod':('18_08',4,10,0),'stretch':('114_04',4.8,7.4,0),'talk':('19_08',1,8,0)}
ZONE={'back':(-.95,.95,-2.75,-1.55),'frontR':(.35,1.25,.72,1.35),'frontL':(-1.25,-.35,.72,1.35),'front':(-.8,.8,.80,1.30),'left':(-1.0,-.7,-2.05,-1.5),'desk':(SX-.02,SX+.02,-.72,-.68)}
def chest(c): f=(c.R[:,BI['spine3']]@BR[BI['spine3']].T)[:,:,2]; return np.arctan2(f[:,0],f[:,2])
def fit(name,zone,look=None,start=None):   # where to begin a move so that it stays in its area and mostly faces the camera
    k,a,b,m=MOVE[name]; c=take(k,a,b); c=c.mirror() if m else c; c=here(c,0,0,0,0); p=ground(c)[0][::4]; h=np.unwrap(chest(c))[::4]; x0,x1,z0,z1=ZONE[zone]; best=None
    for A in np.radians(np.arange(-180,180,12)):
        Y=yaw(A); q=np.stack([p[:,0]*Y[0,0]+p[:,1]*Y[0,2],p[:,0]*Y[2,0]+p[:,1]*Y[2,2]],1)
        for x in np.arange(x0,x1+.01,.1 if x1-x0>.1 else .02):
            for z in np.arange(z0,z1+.01,.1 if z1-z0>.1 else .02):
                w=q+[x,z]; out=np.maximum(0,np.maximum(np.maximum(x0-w[:,0],w[:,0]-x1),np.maximum(z0-w[:,1],w[:,1]-z1))); cam=np.arctan2(0-w[:,0],3.3-w[:,1]) if look is None else look; tight=min(room_clear(*r) for r in w[::3]); s=30*(out**2).mean()+6*out.max()+(1-np.cos(h+A-cam)).mean()*1.2+20*max(0,.30-tight)+.15*np.hypot(w[:,0].mean()-(x0+x1)/2,w[:,1].mean()-(z0+z1)/2)+(0 if start is None else .35*np.hypot(x-start[0],z-start[1])+.12*abs((A-start[2]+np.pi)%(2*np.pi)-np.pi))
                if best is None or s<best[0]: best=(s,x,z,float(A),float(out.max()))
    return best
class Him(Track):
    def __init__(s,seed=1,log=False): s.c=seat(); s.rng=np.random.default_rng(seed); s.marks=[]; s.log=log; s.seed=seed; s.chair=0.; s.roll=[(0,0.)]; lib('him',COOL)
    def up(s,k='a',n=27):   # rolls back from the desk and stands up
        c=take(*UP[k]); c=here(c,-1,STAND[0],STAND[1],0.); s.chair=float(c.hip[0,2]-(_s['hip'][2]+SZ)); a=len(s.c); s.marks.append(('up',round(s.t,2),round(len(c)/FPS,2),STAND)); s.c=softjoin(s.c,c,n,.05); s.roll+=[(a,0.),(a+n,s.chair)]; s.feet=here; return s
    def down(s,k='a',n=30,hold=8):   # sits down on the chair, which is where he left it, and rolls up to the desk
        c=take(*DOWN[k]); p,h=s.now(); c=here(c,0,p[0],p[1],h); e=_s['hip'][[0,2]]+[SX,SZ+s.chair]; dx,dz=e-c.hip[-1,[0,2]]; m=len(c); u=ease(np.arange(m)/(m-1))[:,None]; c=Clip(c.R,c.hip+np.array([dx,0,dz])*u,c.con); s.marks.append(('down',round(s.t,2),round(m/FPS,2),(SX,SZ))); s.c=softjoin(s.c,c,12); a=len(s.c); s.c=softjoin(s.c,seat(n+hold),n,.05); s.roll+=[(a,s.chair),(a+n,0.),(len(s.c)-1,0.)]; return s
    def go(s,x,z,a,**k): s.walk(x,z,a,library='him',avoid=((SX,SZ+s.chair,.27),),**{'speed':1.02,'least':.32,**k}); return s
    def dance(s,name,zone=None,look=None,**k):   # walks to where the move fits, if needed, and does it
        if zone:
            p,h=s.now(); name,(sc,x,z,a,o)=min(((q,fit(q,zone,look,(*p,h))) for q in(name,name+'R') if q in MOVE),key=lambda r:r[1][0]); s.log and print('   %s starts at %.2f %.2f facing %.0f, leaves its area by %.2f'%(name,x,z,np.degrees(a),o))
            t,u,b,m=MOVE[name]
            if np.hypot(p[0]-x,p[1]-z)<.42 and abs((a-h+np.pi)%(2*np.pi)-np.pi)<1.6: s.do(t,u,b,mirror=bool(m),n=int(18+9*abs((a-h+np.pi)%(2*np.pi)-np.pi)),name=name,x=x,z=z,face=a); return s   # close enough for one step
            s.go(x,z,a,**k)
        t,a,b,m=MOVE[name]; s.do(t,a,b,mirror=bool(m),n=12,name=name); return s
    def slide(s):   # where the chair is, frame by frame: with him while he rolls, otherwise standing still
        t=np.arange(len(s.c)); o=np.full(len(t),s.chair); (_,_),(a,_),(b,_),(c,_),(d,_),_=s.roll; hz=s.c.hip[:,2]-(_s['hip'][2]+SZ); o[:b]=hz[:b]; o[c:]=hz[c:]; o[:a]=0; o[d:]=0; return blur(o[:,None],1)[:,0]
B=(*STAND,0.)
V={
 'bop':[('up','a'),('dance','twist'),('dance','bounce'),('dance','patch'),('down','a')],
 'back':[('up','b'),('dance','spin','back'),('dance','step','back'),('go',B),('down','c')],
 'front':[('up','a'),('dance','step','frontR'),('dance','funk','frontR'),('go',B),('down','a')],
 'lap':[('up','c'),('go',(-1.0,.86,D(35)),{'via':((-1.30,-.55),)}),('dance','bob','front'),('go',(1.0,.86,D(110))),('go',B,{'via':((1.30,-.55),)}),('down','b')],
 'round':[('up','c'),('go',(-.84,-1.78,D(-75)),{'speed':.95}),('dance','nod'),('go',(.30,-2.45,D(150)),{'speed':.95}),('dance','stretch'),('go',B),('down','b')],
 'salsa':[('up','a'),('dance','salsa','back'),('dance','swing','back'),('go',B),('down','a')],
}
def build(n):
    here_=os.path.dirname(os.path.abspath(__file__)); key=hashlib.md5((repr(V[n])+''.join(open(here_+'/'+f).read() for f in('track.py','match.py','him.py'))).encode()).hexdigest(); f=OUT+n+'.npz'
    if os.path.exists(f) and str(np.load(f)['key'])==key: return n,'as before'
    t=time.time(); T=Him(seed=sum(map(ord,n)),log=True)
    for op in V[n]:
        o=op[-1] if isinstance(op[-1],dict) else {}; a=[x for x in op[1:] if not isinstance(x,dict)]
        T.go(*a[0],**o) if op[0]=='go' else getattr(T,op[0])(*a,**o)
    ch=T.slide(); c=T.done(); np.savez(f,q=np.stack([cont(m2q(c.R[:,j])) for j in range(nB)],1).astype('f4'),hip=c.hip.astype('f4'),con=c.con>.5,chair=ch.astype('f4'),marks=json.dumps(T.marks,default=float),key=key); return n,'%.0f s long, slide %.3f, made in %.0f s'%(T.t,skate(c),time.time()-t),[(m[0],round(m[1],1),round(m[2],1)) for m in T.marks]
def load(n): z=np.load(OUT+n+'.npz'); return Clip(q2m(z['q']),z['hip'].astype('d'),z['con']),json.loads(str(z['marks'])),z['chair']
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True); names=sys.argv[1:] or list(V)
    with mp.get_context('spawn').Pool(3) as p:
        for r in p.imap_unordered(build,names): print(*r,flush=True)
