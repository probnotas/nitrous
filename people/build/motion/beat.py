# beat.py take[:a-b] ...   Finds the tempo somebody is dancing at, from the bounce of hips and head
import sys; from move import *
def tempo(k,a=0,b=None,show=True):
    c=take(k,a,b); X=fk(c.R,c.hip); r={}
    for nm,y in(('hips',c.hip[:,1]),('head',X[:,BI['head'],1]),('side',(c.hip-blur(c.hip,20))[:,0]),('hands',X[:,BI['hand.L'],1]+X[:,BI['hand.R'],1])):
        y=y-blur(y[:,None],14)[:,0]; y=y*np.hanning(len(y)); f=np.fft.rfft(y,8192); p=abs(f)**2; hz=np.fft.rfftfreq(8192,1/FPS); m=(hz>.7)&(hz<4.2); i=np.where(m)[0][p[m].argmax()]; r[nm]=(hz[i]*60,p[i]/max(1e-12,p[m].mean()),float(y.std()*1000),float(-np.angle(f[i])/(2*np.pi)))
    p0,_=ground(c); trav=np.linalg.norm(p0.max(0)-p0.min(0)); 
    if show: print('%-8s %5.1f-%5.1f s  '%(k,a,a+len(c)/FPS)+'  '.join('%s %3.0f/min (clear %3.0f, %2.0f mm)'%(n,v[0],v[1],v[2]) for n,v in r.items())+'  roams %.1f m'%trav)
    return r
if __name__=='__main__':
    for q in sys.argv[1:]: k,_,r=q.partition(':'); tempo(k,*(map(float,r.split('-')) if r else ()))
