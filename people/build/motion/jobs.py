# jobs.py [name ...]   What each worker does, start to finish: walks in from a side, works, walks out by a side. Kept in people/mocap/crew/NAME.npz
import sys, time, hashlib, multiprocessing as mp; from work import *; from tuck import tuck, inside, near
OUT=P+'/mocap/crew/'; BENCH=.733; WEST,EAST=D_(-90),D_(90); import re; UP=float(re.search(r'SPEAKERS = ([\d.]+)',open(P+'/../site/src/tall.js').read())[1])   # UP: how much taller the speakers stand on the site than they were built
m_=lambda v:tuple(np.array(v,'d')*(-1,1,1))
def two(p,d,b,k,*f): return dict(L=(p,d,b,k,*f),R=(m_(p),m_(d),m_(b),k,*f))
RIM=two((.166,0,-.02),(-.24,-.12,1),(1,-.30,.1),'rim',.42)      # a record held by its sides
EDGE=two((.118,0,-.126),(-.20,-.05,1),(.85,-.5,0),'rim',.42)    # a record held by its near edge
TOP=dict(L=((.105,0,.132),(.25,-.42,.85),(.90,.40,.1),'rim',0.),R=((-.105,0,.132),(.60,-.32,.70),(-.65,.68,.1),'rim',0.))      # and by the top of its edge, to slide it in somewhere
BOX=two((.198,-.05,.03),(-.06,-.30,1),(1,.05,.05),'flat')  # a crate
BACK_,HIS=[(1.42,-.95),(1.05,-2.75)],[(-.04,-1.6,1.32)]       # the way behind him, from the right. HIS: the floor between the speakers is his (groove.py), so they pass a good step further back
def bench(j,sd,z,x=-1.83,**k): return j.touch(sd,(x,BENCH+.003,z),(-.42,-.90,.0),(-.8,.6,0),**k)   # leaning on the fingertips
def let(j,t=1.0,at=None): j.free('L',.75); j.free('R',.85); at is not None and j.look(at,-.15); return j.wait(t)   # both hands down
def synth(j,x,z):   # up to the big synth
    j.look((-2.55,1.12,z+.05)); j.wait(.35); j.room=.04; j.step(x,z,WEST); return j
def knobs(j):   # sees to the big synth: one hand on the bench, the other on the knobs, then both
    j.go(-1.50,-1.62,WEST); synth(j,-1.595,-1.66); bench(j,'R',-1.93,wait=False)
    j.knob('L',knob(1.155,-1.52),3.2); j.look((-2.65,1.29,-1.67),.1); j.wait(.9); j.knob('L',knob(1.03,-1.60),2.6); j.knob('L',knob(1.10,-1.78),2.8); j.look((-2.65,1.29,-1.67),.1); j.wait(1.1)
    j.free('L',.8); j.knob('R',knob(1.09,-1.93),2.2); bench(j,'L',-1.52,wait=False); j.wait(.3); j.knob('R',knob(1.155,-1.88),2.4); j.wait(.2); let(j,1.3,(-2.3,1.3,-1.4)); j.go(*GO['left'])
def patch(j):   # comes from the right behind him, checks the patch leads, leaves on the left
    j.go(-1.46,-2.00,WEST,via=BACK_,avoid=HIS); synth(j,-1.59,-2.10); bench(j,'L',-1.84,wait=False); n=np.array([.935,.329,.132])
    for k,(p,t) in enumerate((((-2.571,1.248,-2.117),.8),((-2.538,1.262,-2.30),.7))): j.way=-n; j.push('R',p,-n+(0,-.12,0),(0,1,-.35),'pinch',.016,t); j.push('R',p,-n+(0,-.12,0),(0,1,-.35),'pinch',.012,.25,look=False); j.wait(.5)
    j.knob('R',knob(1.10,-2.12),2.4); j.look((-2.55,1.25,-1.8),.1); j.wait(.8); j.free('R',.8); j.knob('L',knob(1.06,-1.93),2.8); j.wait(.2); j.push('R',(-2.40,.90,-2.28),(-1,-.25,-.1),(0,1,-.4),'pinch',.014,.8); j.wait(.7); let(j,1.2,(-2.2,1.3,-1.6)); j.go(*GO['left'])
def fader(j,sd,z,t,x=-2.335,y=.803,**k):   # pushes a fader on the small mixer up and down, a little at a time
    a=j.f+.95*FPS; v=j.r.uniform(-.02,.02); keys=[]; q=a+6
    while q<a+t*FPS-10: d=j.r.uniform(.45,.9)*FPS; w=np.clip(v+j.r.uniform(.012,.030)*j.r.choice([-1,1]),-.030,.030)-v; keys.append((q,d,w)); v+=w; q+=d+j.r.uniform(.15,.6)*FPS
    s0=v-sum(k[2] for k in keys); R=grip(sd,'pinch',(-.80,-.60,-.10*SG[sd]),(-.45,.85,.25*SG[sd]))
    def fn(idx): X=np.tile(np.array([x+s0,y,z]),(len(idx),1)); X[:,0]+=sum((c*ease((idx-b)/d) for b,d,c in keys),np.zeros(len(idx))); return X,np.tile(R,(len(idx),1,1))
    j.hand(sd,fn,'pinch',.95,.05,(0,1,0),look=(x,y,z)); return j.wait(t)
def mixer(j):   # the small mixer, then the left speaker, then the mixer again. Where he stands, the blue hoses run between his feet
    j.go(-1.44,-.45,WEST); j.look((-2.45,.84,-.74)); j.wait(.3); j.room=.05; j.step(-1.60,-.60,WEST); bench(j,'R',-1.02,-1.86,wait=False)
    fader(j,'L',-.70,2.6); fader(j,'L',-.76,2.2); j.look((-2.55,1.15,-1.5),-.1); j.wait(1.0); j.look((-1.1,1.0+UP,-.9),-.2); let(j,.7); j.room=.12
    j.step(-1.44,-1.00,EAST,.44); j.touch('R',(-1.00,1.116+UP,-.90),(1,-.35,-.1),(0,1,0),'flat',wait=False,look=(-1.0,1.0+UP,-1.0)); j.wait(.35); j.knob('L',((-1.055,.985+UP,-1.045),np.array([-.72,.12,-.68])),2.8,tilt=.1); j.look((-.2,1.35,-.5),.1); j.wait(1.5); j.knob('L',((-1.055,.985+UP,-1.045),np.array([-.72,.12,-.68])),1.6,reach=.4,tilt=.1); let(j,.8,(-2.3,.9,-.8))
    j.room=.05; j.step(-1.60,-.60,WEST,.44); bench(j,'R',-1.00,-1.86,wait=False); fader(j,'L',-.70,2.4); j.wait(.3); let(j,1.2,(-1.9,1.3,-.2)); j.go(*GO['left'])
A_=(2.113,.7630,-1.840); B_=(2.497,.7650,-1.700)
def hold(p=(0,.20,.36),tilt=-.95,tip=0.): return dict(p=p,tilt=tilt,tip=tip,wob=.004)
def check(j,o='record',n=3):   # tilts it in the light
    for i in range(n): j.move(o,j.held(**hold((.02*(-1)**i,.20+.02*(i%2),.35),(-1.15,-.62,-1.32,-.80)[(i+j.seed)%4],(.16,-.20,.05)[i%3])),j.r.uniform(.8,1.2)); j.wait(j.r.uniform(1.5,2.1))
def lay(j,o,p,yw,t=1.15): j.look(p,-.05); j.move(o,j.put(p,yw),t,.05); j.wait(t+.10)
def records(j):   # takes records off one pile, looks at them in the light, lays them on the other
    j.go(1.50,-1.72,EAST); j.look(A_); j.wait(.35); j.step(1.62,-1.80,EAST)
    for k in range(2): j.lend('record',j.put(A_,EAST)); j.take('record',**RIM); j.move('record',j.held(**hold()),1.15,.03); j.wait(1.3); check(j,n=2+(k==0)); lay(j,'record',(B_[0],B_[1]+.0015*k,B_[2]),EAST); j.free('L',.7); j.free('R',.75); j.look(A_ if k==0 else (2.3,1.2,-1.),-.2); j.wait(.95); j.gone('record'); j.wait(.35)
    j.wait(.5); j.go(*GO['right'])
def press(j):   # runs the press, takes the fresh record out, looks at it, lays it on the pile
    j.go(1.50,-3.44,EAST); j.look((2.45,1.25,-3.47)); j.wait(.7); j.step(1.63,-3.50,EAST); bx=(1.985,1.125,-3.205)
    j.push('R',bx,(1,-.30,.28),(-.2,1,.2),t=.8); j.wait(.2); j.look((2.5,1.35,-3.47),-.1); j.touch('R',(2.00,1.205,-3.24),(1,-.45,.25),(0,1,.1),'flat',.7); j.wait(1.1); j.look((2.45,1.75,-3.47)); j.wait(1.0)
    j.hand('R',j.at((1.965,1.135,-3.165),grip('R','fist',(1,-.35,.35),(-.4,1,.3))),'fist',.7,.03,look=(1.98,1.12,-3.16)); j.wait(.15); j.hand('R',j.at((1.945,1.045,-3.165),grip('R','fist',(1,-.62,.35),(-.2,1,.3))),'fist',.55,0.); j.look((2.5,1.3,-3.47),-.1); j.wait(1.3); j.hand('R',j.at((1.965,1.135,-3.165),grip('R','fist',(1,-.35,.35),(-.4,1,.3))),'fist',.6,0.); j.free('R',.6); j.wait(.5)
    j.lend('record',j.put((2.50,1.152,-3.475),EAST)); j.take('record',1.0,**EDGE); j.wait(.15); j.move('record',j.put((2.12,1.185,-3.495),EAST),.95,0,wait=True); j.move('record',j.held(**hold((0,.21,.40),-.85)),1.0,0); j.wait(1.2); check(j,n=2); j.move('record',j.held(**hold((0,.10,.385),-.30)),.9); j.wait(.7); j.look((1.6,1.1,-2.0),-.1); j.wait(.25)
    j.go(1.53,-1.78,EAST); j.look(A_); j.step(1.62,-1.80,EAST); lay(j,'record',A_,EAST); j.free('L',.7); j.free('R',.75); j.wait(1.0); j.gone('record'); j.look((2.5,1.2,-1.),-.1); j.wait(.6); j.go(*GO['right'])
def crate(j):   # brings a crate, packs two records, takes it away
    j.bring('crate',j.held((0,-.055,.405),wob=.003),**BOX); T=(2.10,.648+.137,-2.33); j.go(1.50,-2.28,EAST); j.look(T); j.wait(.2); j.step(1.60,-2.31,EAST); j.move('crate',j.put(T,EAST),1.25,.05,wait=True); j.wait(.15); j.free('L',.7); j.free('R',.75); j.look(A_,-.2); j.wait(.4); j.step(1.60,-2.03,EAST)
    for k in range(2): o='record%d'%(k+1); j.lend(o,j.put(A_,EAST)); j.take(o,**RIM); j.move(o,j.held(**hold((.02,.22,.36),-1.0)),1.1,.03); j.wait(1.9); j.look(T,-.05); j.move(o,j.inside('crate',(0,.27,-.085+.028*k),0,-np.pi/2),1.1,.03); j.wait(.35); j.take(o,.55,.05,look=False,**TOP); j.wait(.25); j.move(o,j.inside('crate',(0,.052,-.085+.028*k),0,-np.pi/2),.7,wait=True); j.free('L',.65); j.free('R',.7); j.look(A_ if k==0 else T,-.2); j.wait(.8)
    j.step(1.60,-2.31,EAST); j.take('crate',.85,**BOX); j.wait(.1); j.move('crate',j.held((0,-.02,.42),wob=.003),1.1,.02,wait=True); j.look((1.4,1.2,-1.),-.1); j.wait(.2); j.go(*GO['right'])
def speaker(j):   # the right speaker: one hand on top, the other at the back
    j.go(1.46,-.84,WEST); j.look((.9,1.+UP,-.95)); j.wait(.3); j.step(1.36,-.90,WEST); K=((.945,.985+UP,-.965),np.array([.72,.12,-.68])); K2=((.935,.875+UP,-.965),np.array([.72,.12,-.68]))
    j.touch('L',(.90,1.106+UP,-.80),(-1,-.35,-.1),(0,1,0),'flat',wait=False); j.wait(.3); j.knob('R',K,2.8,tilt=.1); j.look((-.05,1.35,-.5),.1); j.wait(1.6); j.knob('R',K,1.8,reach=.35,tilt=.1,look=False); j.look(K[0]); j.wait(.6); j.way=(-.72,0,.68); j.push('R',K2[0],(-.62,-.78,.42),(0,1,-.2),'pinch',.014,.6); j.push('R',K2[0],(-.62,-.78,.42),(0,1,-.2),'pinch',.010,.25,look=False); j.look((.75,1.0+UP,-.75),.1); j.wait(1.2); let(j,1.2,(1.8,1.3,-.4)); j.go(*GO['right'])
def board(p=(.03,.085,.31),tilt=-.95): return dict(p=p,yw=np.pi,tilt=tilt,wob=.003)
def write(j,t=2.6):   # a few words
    a=j.f+.7*FPS; ln=j.r.integers(0,4)
    def at(idx): q=np.clip((idx-a)/FPS,0,t); return np.stack([-.070+.045*q+.0035*np.sin(q*19),.055-.034*ln+.0045*np.sin(q*27+1),.008+.004*np.clip(np.sin(q*5.1)-.7,0,1)],1)
    j.hand('R',j.pinch('board',at,(.50,-.30,.82),(-.45,.80,.20),'pen'),'pen',.7,.02,look=lambda idx:j.thing('board',idx)[0]); j.wait(t); j.hand('R',REST(j),'pen',.75,0,wait=False); return j
REST=lambda j:j.near((-.21,-.02,.24),(.22,-.10,.95),(-.70,.65,.15))
def rounds(j):   # goes round with a clipboard: the synth, then the press
    j.bring('board',j.held(**board((.05,.06,.30),-.80))); up=np.array((0,1.,0)); j.H['L'].append((-9,-8,j.pinch('board',(-.108,-.085,0),(-.22,.02,.97),(.80,-.55,.1),'rim'),'rim',0.,up)); j.pen=[(-9,1e9)]; j.H['R'].append((-9,-8,None,'pen',0.,up)); j.go(-1.36,-1.86,WEST); j.look((-2.55,1.15,-1.9)); j.wait(.5); j.hand('R',REST(j),'pen',.8,0,wait=False); j.wait(1.0); write(j,2.4); j.look((-2.6,1.05,-1.55),-.1); j.wait(1.7); write(j,2.0); j.hand('R',None,'pen',.8,0,wait=False); j.wait(.6)
    j.go(1.36,-3.10,D_(110),avoid=HIS); j.look((2.5,1.3,-3.45)); j.wait(.6); j.hand('R',REST(j),'pen',.8,0,wait=False); j.wait(1.0); write(j,2.6); j.look((2.0,1.1,-3.2),-.1); j.wait(1.5); write(j,1.7); j.hand('R',None,'pen',.8,0,wait=False); j.wait(.6); j.go(*GO['right'])
V={'knobs':(knobs,'left',3),'patch':(patch,'right',5),'mixer':(mixer,'left',2),'records':(records,'right',4),'press':(press,'right',6),'crate':(crate,'right',7),'speaker':(speaker,'right',8),'rounds':(rounds,'left',9)}
def load(n): z=np.load(OUT+n+'.npz'); return Clip(q2m(z['q']),z['hip'].astype('d'),z['con']),json.loads(str(z['marks'])),{k:np.array(v) for k,v in json.loads(str(z['ex'])).items()}
def make(n,log=False):
    t=time.time(); f,side,sd=V[n]; j=Job(side,sd); f(j); c,ex=j.finish(lambda c,m:tuck(c,m,n)); t2=len(c)/FPS; X=fk(c.R,c.hip); out=['%s: %.0f s long, made in %.0f s, feet slide %.3f'%(n,t2,time.time()-t,skate(c))]
    for k in 'LR': v=np.linalg.norm(np.diff(X[:,HB[k]],axis=0),axis=1)*FPS; i=v.argmax(); h=[q for q in j.rep if q[1]==k]; out.append('   %s: fastest %.1f m/s at %.1f s. furthest off %d mm, most bent %d, stretched %.2f to %.2f'%(k,v[i],i/FPS,max([q[2] for q in h] or [0]),max([q[3] for q in h] or [0]),min([q[4] for q in h] or [0]),max([q[4] for q in h] or [0])))
    for k in 'LR':   # does a forearm go through the furniture?
        E,H=X[:,BI['fore.'+k]],X[:,HB[k]]; u=np.linspace(0,.92,9)[None,:,None]; hit=inside(near(0),E[:,None]*(1-u)+H[:,None]*u).sum(1)>1; hit.any() and out.append('   %s forearm in something for %.1f s, first at %.1f s'%(k,hit.sum()/FPS,hit.argmax()/FPS))
    out.append('   most bent while holding: '+str(j.bend)); bad=[q for q in j.rep if q[2]>12 or q[3]>62]; bad and out.append('   look at: '+str(bad)); os.makedirs(OUT,exist_ok=True); np.savez(OUT+n+'.npz',q=np.stack([cont(m2q(c.R[:,i])) for i in range(nB)],1).astype('f4'),hip=c.hip.astype('f4'),con=c.con>.5,marks=json.dumps(j.marks,default=float),ex=json.dumps({k:np.asarray(v).round(5).tolist() for k,v in ex.items()}),lp=np.array(j.lp),key=''); return '\n'.join(out)
def safe(n):
    import traceback
    try: return make(n)
    except Exception: return n+' FAILED '+traceback.format_exc()[-900:]
if __name__=='__main__':
    with mp.get_context('spawn').Pool(2) as p:
        for r in p.imap_unordered(safe,sys.argv[1:] or list(V)): print(r,flush=True)
