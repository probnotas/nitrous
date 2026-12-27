# march.py OUT.bin [sheet.jpg]   The opening's walks (site: people3d/walk.bin). Each of the four stands for a while and then walks straight on, on planned steps with the average stride of real people (gait.py). 'him' has his own walk (stroll.py), the crew three others.
# Every clip starts at 0, 0 and goes towards +z. beat: when his first steady step comes down, and how far apart the steps are, so that the page can let him step on the beat
import sys, json, gzip, struct
from gait import *
from stroll import HIS
from pack import pack, Q, MM, STEP
STAND,FAR=3.6,10.2
WHO=dict(him=dict(HIS,seed=5),one=dict(v=1.0,cad=1.72,arms=.72,out=8.,wide=.12,toes=8.,chin=5.,seed=11),two=dict(v=1.04,cad=1.79,arms=.62,hang=1.,out=9.,elbow=19.,wide=.13,toes=10.,chin=2.,tip=.5,seed=23),three=dict(v=.98,cad=1.69,arms=.78,out=7.,palm=40.,wide=.11,toes=7.,chin=7.,seed=37))
def make(n):
    g=Gait(**WHO[n]); w=g.wide/2+.035; F0={'L':(np.array([w,.02]),D_(9)),'R':(np.array([-w,-.02]),D_(-10))}; L=np.stack([np.zeros(300),np.linspace(0,FAR,300)],1); c=walk(L,0.,0.,g,F0,wait=STAND,rest=.3,log=True)
    tN=c.T-.14; k=int((tN-STAND-1.9)/c.Ts); return c,tN-k*c.Ts,c.Ts   # by then he has found his pace
if __name__=='__main__':
    head=dict(fps=FPS//STEP,q=Q,mm=MM,bones=[b.replace('.','') for b in BODY],clips=[]); lo=[]; rows=[]
    for n in WHO:
        c,t0,Ts=make(n); m,b=pack(c,{}); lo.append(b); head['clips'].append(dict(name=n,n=m,extra=[],work=[STAND,round(float(c.T)-1.3,2)],beat=[round(float(t0),3),round(float(Ts),4)])); K=knees(c); S=soles(c)
        print('%-6s %.1f s, steps from %.2f every %.3f s, slides %.4f, knees %.0f to %.0f, lowest %.3f'%(n,len(c)/FPS,t0,Ts,skate(c),min(v.min() for v in K.values()),max(v.max() for v in K.values()),min(S[s][0][...,1].min() for s in 'LR')))
        if len(sys.argv)>2:
            from stick import strip, cv2
            rows+=[strip(c,t0,12,.1,label=n+' side',W=120,H=235,scale=115),strip(c,t0,12,.1,off=0.,label=n+' front',W=120,H=235,scale=115)]
    body=b''.join(lo); u=np.frombuffer(body,'u2'); planes=(u&255).astype('u1').tobytes()+(u>>8).astype('u1').tobytes(); j=json.dumps(head,separators=(',',':')).encode(); j+=b' '*(-len(j)%4); z=gzip.compress(struct.pack('<I',len(j))+j+planes,9,mtime=0); open(sys.argv[1],'wb').write(z); print('%.0f KB'%(len(z)/1024))
    if rows: cv2.imwrite(sys.argv[2],np.vstack(rows))
