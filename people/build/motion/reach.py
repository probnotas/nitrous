# reach.py take[:a-b] ...   For each recording: where the hands are (sideways, height, ahead) seen from the standing spot, how far the feet wander, every second
import sys; from move import *
def table(k,a=0,b=None,step=1.):
    c=take(k,a,b); X=fk(c.R,c.hip); n=len(c); out=[]
    for i in range(0,n-3,int(step*FPS)):
        m,h=stance(c,i); Y=yaw(-h); f=lambda j:(Y@(X[i,BI[j]]-np.array([m[0],0,m[1]]))).round(2); out.append((round(a+i/FPS,1),m.round(2),round(np.degrees(h)),f('hand.L'),f('hand.R'),round(float(X[i,BI['head'],1]),2)))
    return out
if __name__=='__main__':
    for q in sys.argv[1:]:
        k,_,r=q.partition(':'); a,b=(map(float,r.split('-')) if r else (0,None)); print('==',k)
        for t,m,h,L,R,y in table(k,a,b): print('  %5.1fs at %5.2f %5.2f facing %4d  L %5.2f %4.2f %5.2f  R %5.2f %4.2f %5.2f  head %.2f'%(t,*m,h,*L,*R,y))
