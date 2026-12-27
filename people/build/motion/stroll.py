# stroll.py [name ...]   The masked player away from his synth: he steps back from the table, walks round the room, stops to look at things, and steps up to it again. No dancing.
# He walks on planned steps with the average stride of real people (gait.py, cycle.py); his nod is added live on the page, in time with the song.
# Every stroll starts and ends in the pose he plays in (desk.py). If somebody presses play meanwhile, the page puts him back at the synth just before the camera gets there
import sys, os, json, time, multiprocessing as mp
from track import *; from desk import desk, SX, HAND, TABLE
from work import calm, wrap, rx
from gait import Gait, walk, standing, gap
from tuck import tuck
D=np.radians; OUT=P+'/mocap/stroll/'
# his walk, as in his NITROUS film: unhurried, short steps with the feet a little apart, hips quiet, arms close with little swing and the hands in front of the thighs, head a bit down
HIS=dict(v=.95,cad=1.76,tip=.45,turn=.75,chest=.95,sway=.48,arms=.58,hang=3.,elbow=21.,out=6.5,into=17.,palm=46.,lean=-1.5,chin=8.,wide=.145,toes=9.)
class Stroll(Track):
    def __init__(s,seed=1,log=False): s.c=desk(4); s.rng=np.random.default_rng(seed); s.marks=[]; s.log=log; s.seed=seed; s.G=[]; s.legs_=[]; s.reach=[]; s.g=Gait(**{**HIS,'seed':seed}); s.at_=True
    def go(s,x,z,a,rest=.2,via=(),speed=None,feet=None,least=.34):   # walks there, faces a and stands for rest seconds
        p,h=s.now(); n=len(s.c); line,_=route(tuple(p),(x,z),via=via,least=least); w=walk(line,h,a,s.g,standing(s.c),feet,rng=s.rng,speed=speed,rest=rest,wait=.55 if s.at_ else 0.,log=s.log); m=int(w.T*FPS); s.marks.append(('walk',round(s.t,2),round(w.T,2),(x,z))); k=33 if s.at_ else 14; s.c=softjoin(s.c,w,k); s.legs_.append((n,n+m))
        if s.at_: s.reach.append((n-1,n-1+k,True)); s.at_=False
        return s
    def home(s,n=36,hold=8,**o):   # back to the synth: his last two steps are the ones he plays on, and his hands come up on the keys
        d=desk(1); F=standing(d); m=(F['L'][0]+F['R'][0])/2; s.go(m[0],m[1],0.,rest=.0,feet=F,**o); f=len(s.c); s.marks.append(('up',round(s.t,2),round(n/FPS,2),(SX,0))); s.c=softjoin(s.c,desk(n+hold),n,.0); s.reach.append((f-1,f-1+n,False)); return s
    def hands(s,c):   # on their way between the synth and his sides his hands go back over the edge of the table and then down, elbows by his ribs
        R=c.R.copy(); d=desk(1)
        for a,b,out in s.reach:
            m=np.arange(a,b); u=(m-a)/(b-a-1); u=u if out else 1-u; w=1-ease((u-.34)/.42); v=ease(u/.50)[:,None]; e=ease(u/.30)*(1-ease((u-.55)/.40))
            for k,g in(('L',1),('R',-1)):
                X=fk(R,c.hip); H=BI['hand.'+k]; A,F=BI['arm.'+k],BI['fore.'+k]; p0=np.array(HAND[k]); p1=p0+[g*.03,.05,-.16]; p2=np.array([SX+g*.255,.995+TABLE-.22+.075,-.44]); way=(1-v)**2*p0+2*v*(1-v)*p1+v*v*p2; goal=way*w[:,None]+X[m,H]*(1-w)[:,None]
                Y=yaw(np.arctan2(*(R[m,BI['spine3']]@BR[BI['spine3']].T)[:,[0,2],2].T)); own=nrm(X[m,F]-X[m,A]); rib=nrm(np.einsum('nij,j->ni',Y,np.array([g*.16,-.62,-.42]))); keep=X[m,A]+own*(1-e)[:,None]+rib*e[:,None]
                r=limb(R[m],X[m],'arm.'+k,'fore.'+k,'hand.'+k,goal,keep=keep); q0=np.repeat(m2q(d.R[:,H]),len(m),0); q1=m2q(R[m,H]); r[:,H]=q2m(slerp(q1,q0,1-ease((u-.22)/.52))); R[m]=r
        return Clip(R,c.hip,c.con)
    def ends(s,c,n=10):   # the first and the last moment are exactly the pose he plays in
        d=desk(1); A=m2q(local(d.R))[0]; q=m2q(local(c.R)); L=len(c)
        for i in range(n):
            for j,u in((i,ease(np.array(i/n))),(L-1-i,ease(np.array(i/n)))): q[j]=slerp(A,q[j],np.full(nB,float(u))); c.hip[j]=d.hip[0]*(1-u)+c.hip[j]*u
        return Clip(world(q2m(q)),c.hip,c.con)
    def level(s,c):   # whoever was recorded looks up at the ceiling or down at his feet now and then. He keeps his eyes on the room; only at the synth he looks down
        n=len(c); T=np.arange(n)/FPS; R=c.R.copy(); hd=(R[:,BI['head']]@BR[BI['head']].T)[:,:,2]; f=np.arctan2(hd[:,0],hd[:,2]); p=np.arcsin(hd[:,1].clip(-1,1)); e=D(4.); hi,lo=D(4.),D(-26.); q=hi-e*np.logaddexp(0,(hi-p)/e)
        w=ease((T-.7)/.8)*(1-ease((T-T[-1]+1.7)/.8)); q=w*(lo+e*np.logaddexp(0,(q-lo)/e))+(1-w)*q; Q=blur((p-q)[:,None],3)[:,0]
        for nm,k in(('neck',.42),('head',1.)): R[:,BI[nm]]=yaw(f)@rx(k*Q)@yaw(-f)@R[:,BI[nm]]
        return Clip(R,c.hip,c.con)
    def look(s,p,t=2.,lead=.5): s.G.append((s.t-lead,s.t-lead+t,np.array(p,'d'))); return s   # look at that spot of the room for t seconds, from now
    def eyes(s,c):   # turns the head there, the chest a little
        n=len(c); T=np.arange(n)/FPS; R=c.R.copy(); X=fk(R,c.hip); ch=(R[:,BI['spine3']]@BR[BI['spine3']].T)[:,:,2]; body=np.arctan2(ch[:,0],ch[:,2]); hd=(R[:,BI['head']]@BR[BI['head']].T)[:,:,2]; Y=np.zeros(n); Q=np.zeros(n)
        for a,b,p in s.G:
            w=ease((T-a)/.55)*(1-ease((T-b)/.65)); d=p-(X[:,BI['head']]+[0,.07,0]); y=np.clip(wrap(np.arctan2(d[:,0],d[:,2])-body),-1.2,1.2); far=1-ease((abs(wrap(np.arctan2(d[:,0],d[:,2])-body))-1.7)/.7); w=w*far; Y+=w*wrap(body+y-np.arctan2(hd[:,0],hd[:,2])); Q+=w*np.clip(np.arcsin(hd[:,1].clip(-1,1))-np.arctan2(d[:,1],np.hypot(d[:,0],d[:,2])),-.6,.6)
        Y=blur(Y[:,None],3)[:,0]; Q=blur(Q[:,None],3)[:,0]; f=np.arctan2(hd[:,0],hd[:,2])
        for nm,k in(('neck',.42),('head',1.)): F=yaw(f+k*Y); R[:,BI[nm]]=F@rx(k*Q)@yaw(-f)@R[:,BI[nm]]
        return Clip(R,c.hip,c.con)
TAPE,PRESS,SYNTH,RECS,HERE=(-2.35,1.35,-4.35),(2.4,1.25,-3.3),(-2.5,1.1,-1.8),(2.2,.75,-1.9),(0,1.45,3.3)
def reels(j):   # to the tape machine, watches the reels go round, and back
    j.look(TAPE,4.6,-1.2); j.go(-1.34,-3.10,D(-142),4.4); j.look(TAPE,3.6,4.2); j.look(PRESS,2.4,-.5); j.go(.12,-2.35,D(12),2.4); j.look(HERE,2.6,2.2); return j.home()
def rounds(j):   # a slow lap behind the desk
    j.look(RECS,3.6,-1.0); j.go(1.02,-2.05,D(100),3.2); j.look(RECS,2.8,3.0); j.look(TAPE,2.6,-.6); j.go(-.62,-2.75,D(-80),3.4); j.look(SYNTH,3.2,3.2); return j.home()
def press(j):   # over to the press, a look at it, a look back over the room
    j.look(PRESS,3.6,-1.0); j.go(1.12,-3.05,D(98),3.6); j.look(PRESS,3.4,3.4); j.look((-1.5,1.3,-2.),2.4,-.4); j.go(-.35,-2.55,D(-15),2.8); j.look(HERE,2.6,2.6); return j.home()
def lap(j):   # once round the desk: past the right speaker to the front, a look at the room, and back round the other side
    j.go(.98,.80,D(-20),2.0,via=((1.38,-.62),)); j.look(HERE,2.2,2.2); j.look((-2.,1.2,-1.),2.0,-.3); j.go(-.98,.80,D(-60),2.3); j.look(SYNTH,2.4,2.3); return j.home(via=((-1.40,-.62),(-.92,-1.42)))
V={'reels':(reels,3),'rounds':(rounds,5),'press':(press,8),'lap':(lap,4)}
def load(n): z=np.load(OUT+n+'.npz'); return Clip(q2m(z['q']),z['hip'].astype('d'),z['con']),json.loads(str(z['marks'])),{}
def make(n):
    t=time.time(); f,sd=V[n]; j=Stroll(sd,log=True); f(j); c=clear(j.c); c=tuck(j.eyes(j.hands(c)),j.marks,n); c=j.ends(c); q=ground(c)[0]; fast=[]
    for a,b in j.legs_: v=np.linalg.norm(np.diff(q[a:b],axis=0),axis=1)*FPS; fast.append('%.1f m at %.2f m/s'%(v.sum()/FPS,np.median(v[v>.3]) if (v>.3).any() else 0))
    os.makedirs(OUT,exist_ok=True); np.savez(OUT+n+'.npz',q=np.stack([cont(m2q(c.R[:,i])) for i in range(nB)],1).astype('f4'),hip=c.hip.astype('f4'),con=c.con>.5,marks=json.dumps(j.marks,default=float)); away=[p for p in q[::3] if np.hypot(p[0]-SX,p[1]+.55)>.45]; g=sorted((round(float(gap(*p)),2),round(float(p[0]),2),round(float(p[1]),2)) for p in away); X=fk(c.R,c.hip)
    low=[round(float(X[a:b,BI['hand.'+k]][X[a:b,BI['hand.'+k],2]>-.40][:,1].min()),3) for a,b,_ in j.reach for k in 'LR']; v=np.linalg.norm(np.diff(X[:,[BI['hand.L'],BI['hand.R']]],axis=0),axis=2)*FPS
    return '%s: %.0f s, feet slide %.3f, closest to things %s, %s; hands over the table never lower than %s, fastest %.1f m/s; made in %.0f s\n   %s'%(n,len(c)/FPS,skate(c),g[:2],'; '.join(fast),low,v.max(),time.time()-t,[(m[0],round(m[1],1),round(m[2],1)) for m in j.marks])
def safe(n):
    import traceback
    try: return make(n)
    except Exception: return n+' FAILED '+traceback.format_exc()[-1200:]
if __name__=='__main__':
    with mp.get_context('spawn').Pool(2) as p:
        for r in p.imap_unordered(safe,sys.argv[1:] or list(V)): print(r,flush=True)
