# desk.py   How the masked player stands at the synth, both hands on it. Every stroll starts and ends like this (stroll.py), his second light picture is made like this (bake3.py with DESK=1),
# and on the page he plays from here (site/src/player.js). Writes mocap/desk.npz: every bone's turn in the world and where his hips are, in three.js metres
import re; from work import *
TABLE=float(re.search(r'TABLE = ([\d.]+)',open(P+'/../site/src/tall.js').read())[1])   # how much taller the table is than it was built
SX,HZ=-.03,-.55                                                                          # the middle of the synth, and how far back his hips are. The edge of the table is at -.364
FEET={'L':(.120,-.575,14),'R':(-.165,-.665,-19)}                                         # where his ankles are, and how far his toes point out: one foot a little ahead, as people stand
LEAN=(('spine1',6),('spine2',7),('spine3',6),('neck',10),('head',13))                    # bent forward, in degrees, each on top of the one before
HAND={'L':(.14,.875+TABLE,-.12),'R':(-.142,.873+TABLE,-.125)}
def pose():
    R=BR[None].copy(); hip=np.array([[SX-.008,.940,HZ]]); d=0
    for b,k in LEAN:
        d+=k; R[0,BI[b]]=rx(D_(d))@BR[BI[b]]
        if b=='spine3':
            for s,k in SG.items(): c=yaw(-k*D_(5))@rx(D_(d)); R[0,BI['clav.'+s]]=c@BR[BI['clav.'+s]]; R[0,BI['arm.'+s]]=rx(D_(-25))@BR[BI['arm.'+s]]; R[0,BI['fore.'+s]]=rx(D_(-75))@BR[BI['fore.'+s]]
    X=fk(R,hip)
    for s,k in SG.items():
        R=limb(R,X,'arm.'+s,'fore.'+s,'hand.'+s,np.array([HAND[s]]),keep=X[:,BI['arm.'+s]]+[k*.26,-.60,-.30]); R[0,BI['hand.'+s]]=hrot((-k*.22,-.16,.95),(k*.18,.97,.12)); X=fk(R,hip)
    out={s:np.arctan2(D('foot.'+s)[0],D('foot.'+s)[2]) for s in 'LR'}
    for s,(x,z,a) in FEET.items():
        t=yaw(D_(a)-out[s]); R[0,BI['foot.'+s]]=t@BR[BI['foot.'+s]]; R[0,BI['toe.'+s]]=t@BR[BI['toe.'+s]]; R[0,BI['leg.'+s]]=yaw(D_(a)*.45)@BR[BI['leg.'+s]]; R[0,BI['shin.'+s]]=yaw(D_(a)*.45)@rx(D_(6))@BR[BI['shin.'+s]]
    X=fk(R,hip); up_={s:HA[I['foot.'+s]][1] for s in 'LR'}; c=legs(Clip(R,hip,np.ones((1,4))),{s:np.array([[SX+x,up_[s],z]]) for s,(x,z,a) in FEET.items()}); return c
def desk(n=3): z=np.load(P+'/mocap/desk.npz'); return Clip(np.repeat(z['R'][None],n,0),np.repeat(z['hip'][None],n,0),np.ones((n,4)))
if __name__=='__main__':
    c=pose(); np.savez(P+'/mocap/desk.npz',R=c.R[0],hip=c.hip[0]); X=fk(c.R,c.hip)[0]; print({n:X[BI[n]].round(3).tolist() for n in('hips','neck','head','arm.L','fore.L','hand.L','fore.R','hand.R','shin.L','foot.L','shin.R','foot.R')})
    q=m2q(local(c.R)[0]); json.dump([*q.ravel().round(6).tolist(),*c.hip[0].round(5).tolist()],open(sys.argv[1],'w')) if len(sys.argv)>1 else None
