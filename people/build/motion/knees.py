# knees.py [him|crew]   How far each knee goes out to the side and to the front of the line from hip to ankle (mm), and how much it bends, in every clip. A knee may only go to the front
import importlib; from move import *
def way(c):
    X=fk(c.R,c.hip); l=(c.R[:,0]@BR[0].T)[:,:,0]; l=nrm(l*[1,0,1]); f=np.stack([-l[:,2],0*l[:,0],l[:,0]],1); o={}
    for k,g in(('L',1),('R',-1)): h,n,a=(X[:,BI[b+k]] for b in('leg.','shin.','foot.')); d=nrm(a-h); r=n-h; r=r-d*(r*d).sum(1,keepdims=True); o[k]=(1000*g*(r*l).sum(1),1000*(r*f).sum(1),np.degrees(np.arccos((nrm(n-h)*nrm(a-n)).sum(1).clip(-1,1))))
    return o
if __name__=='__main__':
    m=importlib.import_module('groove' if sys.argv[1:]==['him'] else 'jobs')
    for n in m.V:
        c=m.load(n)[0]; w=way(c); print('%-8s'%n,'  '.join('%s: out %4d to %3d, front from %3d, sideways %2d%% of the time, bent %2d typically, %2d at most'%(k,o.min(),o.max(),f.min(),100*((abs(o)>40)&(abs(o)>f*.8)).mean(),np.median(b),b.max()) for k,(o,f,b) in w.items()))
