# beats.py: where somebody's own bounce falls. phase(clip) counts up by one at every footfall or dip of the body, so the site can match it to a song
from move import *
def phase(c,every=.55):
    y=c.hip[:,1]; y=blur((y-blur(y[:,None],9)[:,0])[:,None],1.1)[:,0]; n=len(y); lows=[]
    for i in range(1,n-1):
        if y[i]<=y[i-1] and y[i]<y[i+1]:
            a=y[max(0,i-9):i+1].max()-y[i]; b=y[i:i+10].max()-y[i]
            if min(a,b)>.0035: lows.append((i,min(a,b)))
    keep=[]
    for i,p in lows:
        if keep and i-keep[-1][0]<.27*FPS:
            if p>keep[-1][1]: keep[-1]=(i,p)
        else: keep.append((i,p))
    t=[k[0]/FPS for k in keep]; T=n/FPS; t=[0.]+[x for x in t if .25<x<T-.25]+[T]; f=[0.]
    for a,b in zip(t[:-1],t[1:]): f.append(f[-1]+max(1,round((b-a)/every)) if b-a>1.05 else f[-1]+1)
    return np.interp(np.arange(n)/FPS,t,f)
