# crew.py [name ...]   Makes every visit of the crew: walk in, do some jobs, walk out. One unbroken performance each, kept in people/mocap/crew/
import sys, hashlib, json, multiprocessing as mp; from track import *
D=np.radians; OUT=P+'/mocap/crew/'
IN={'left':(-3.35,1.15,D(95)),'right':(3.2,1.1,D(-95)),'machine':(-2.35,-5.85,D(10)),'door':(1.14,-8.1,0.)}; GO={'left':(-3.35,1.1,D(-90)),'right':(3.2,1.1,D(90)),'machine':(-2.35,-5.85,D(-150)),'door':(1.14,-8.1,D(180))}
AT={'patch':(-1.44,-1.95,D(-90)),'patch2':(-1.43,-1.1,D(-88)),'cabinet':(-1.95,-3.30,D(-92)),'tape':(-1.54,-3.63,D(-137)),'wipe':(-1.55,-3.70,D(-105)),'cases':(-.72,-5.22,D(180)),'press':(1.50,-3.42,D(90)),'records':(1.50,-1.75,D(90)),'mid':(.62,-3.55,D(-30)),'talkA':(.02,-4.35,D(75)),'talkB':(.98,-4.12,D(-105)),'box':(1.50,-2.30,D(90)),'speaker':(1.42,-.88,D(-90)),'watch':(1.30,-2.25,D(-37)),'f1':(.80,-2.40,0.),'f2':(-.80,-2.40,0.),'f3':(1.62,-2.78,D(-10)),'f4':(-1.70,-2.98,D(10))}
W=lambda k,**o:('walk',AT.get(k) or GO[k],o)
V={
 'patcher':('left',[W('patch'),('do','62_21',2,17,{}),W('tape'),('do','14_10',.5,13,{}),W('machine')]),
 'presser':('door',[W('press'),('do','62_06',2.2,12,{}),('do','62_16',.0,3.6,{}),W('records'),('do','62_10',2.2,12.5,{}),W('right')]),
 'checker':('right',[W('mid',speed=.95),('do','137_28',1,8,{}),W('talkA'),('do','18_08',1,12,{}),W('door')]),
 'fixer':('machine',[W('cabinet'),('do','62_05',2,8,{}),W('talkB'),('do','19_08',1,12,{}),W('press'),('do','62_12',2.2,6.6,{'ref':1}),W('right')]),
 'mopper':('door',[('walk',(.1,-3.0,D(-20)),{}),('do','14_13',.3,26.5,{}),W('left')]),
 'crosser':('left',[('walk',(3.35,1.32,D(90)),{'speed':1.15})]),
 'carrier':('right',[W('box'),('do','62_19',1.5,4.9,{'ref':.3}),('do','62_01',2.,8.,{}),('do','62_18',.3,3.4,{}),W('door')]),
 'wiper':('left',[W('wipe'),('do','80_50',.7,10.,{}),W('cabinet'),('do','62_14',1.2,5.,{}),W('machine')]),
 'watcher':('door',[W('watch',speed=.95),('do','40_10',12.6,20.,{}),('do','18_08',2,8,{}),W('right')]),
 'tuner':('right',[W('speaker'),('do','62_05',2,8,{}),W('press'),('do','62_12',2.2,6.6,{'ref':1}),W('door')]),
 'hurry':('door',[('walk',(-3.35,1.1,D(-90)),{'speed':1.35})]),
 'sorter':('machine',[W('cases'),('do','62_07',2,7,{}),('do','62_01',1.8,8,{}),W('patch2'),('do','62_21',17,28,{}),W('left')]),
}
# four of them fall in behind him and do his own steps with him, in time (him.py 'bop'), then go back to work
STEPS=[('do','15_04',108.9,114.4,{'n':12,'name':'twist'}),('do','15_04',123.,126.4,{'n':12,'name':'bounce'}),('do','15_04',117.,122.9,{'n':12,'name':'patch'})]
V|={'form1':('door',[W('f1'),*STEPS,W('right')]),'form2':('machine',[W('f2'),*STEPS,W('left')]),'form3':('right',[W('f3'),*STEPS,W('door')]),'form4':('left',[W('f4'),*STEPS,W('machine')])}
def build(n):
    start,ops=V[n]; key=hashlib.md5((repr(V[n])+repr(IN[start])+open(os.path.dirname(os.path.abspath(__file__))+'/track.py').read()+open(os.path.dirname(os.path.abspath(__file__))+'/match.py').read()).encode()).hexdigest(); f=OUT+n+'.npz'
    if os.path.exists(f) and str(np.load(f)['key'])==key: return n,'as before'
    t=time.time(); T=Track(*IN[start],seed=sum(map(ord,n)))
    for op in ops:
        if op[0]=='walk': T.walk(*op[1],**op[2])
        else: T.do(op[1],op[2],op[3],**op[4])
    c=T.done(); np.savez(f,q=np.stack([cont(m2q(c.R[:,j])) for j in range(nB)],1).astype('f4'),hip=c.hip.astype('f4'),con=c.con>.5,marks=json.dumps(T.marks,default=float),key=key); return n,'%.0f s long, slide %.3f, made in %.0f s'%(T.t,skate(c),time.time()-t)
def load(n): z=np.load(OUT+n+'.npz'); return Clip(q2m(z['q']),z['hip'].astype('d'),z['con']),json.loads(str(z['marks']))
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True); names=sys.argv[1:] or list(V)
    with mp.get_context('spawn').Pool(int(os.environ.get('N',3))) as p:
        for r in p.imap_unordered(build,names): print(*r,flush=True)
