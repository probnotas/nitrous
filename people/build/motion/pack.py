# pack.py OUT.bin [him]   Packs the crew's visits (jobs.py), or his routines (groove.py), into one small file for the site. 30 pictures a second, 12 bits a number, differences along time, gzip.
# Next to the pose it holds how the fingers are (iL oL iR oR) and where each carried thing is (NAME.x y z, its turn NAME.a b c d, and NAME.on)
import sys, json, gzip, struct; from move import *
STEP=1; Q=2047; MM=4000
scale=lambda n:MM if n[-2:] in('.x','.y','.z') else Q if n[-2:] in('.a','.b','.c','.d') else 256
def pack(c,ex):
    n=(len(c)-1)//STEP+1; i=np.arange(n)*STEP; L=local(c.R[i]); q=np.stack([cont(m2q(L[:,j])) for j in range(nB)],1); a=np.concatenate([np.round(q*Q).reshape(n,-1),np.round(c.hip[i]*MM)]+[np.round(np.asarray(v)[i]*scale(k))[:,None] for k,v in ex.items()],1).astype('i4').T
    d=np.diff(a,axis=1,prepend=0); assert np.abs(d).max()<32000; z=((d<<1)^(d>>31)).astype('u2'); return n,z.tobytes()
def main(out,who='crew'):
    import importlib; jobs=importlib.import_module('groove' if who=='him' else 'jobs')
    head=dict(fps=FPS//STEP,q=Q,mm=MM,bones=[b.replace('.','') for b in BODY],clips=[]); lo=[]
    for name in [*jobs.V,*(['up'] if who=='him' else [])]:
        c,m,ex=jobs.load(name); w=[x for x in m if x[0]=='walk']; n,b=pack(c,ex); one=dict(name=name,n=n,extra=list(ex),work=[round(w[0][1]+w[0][2],2),round(w[-1][1],2)])
        if who=='him': one.update(beat=[round(jobs.beat(name)[0],3),jobs.SLOW],quiet=name in jobs.QUIET)   # when his first slow beat comes, and how far apart they are
        head['clips'].append(one); lo.append(b); print('%-10s %5.1f s  %4.0f KB  %s'%(name,len(c)/FPS,len(b)/1024,sorted({k.split('.')[0] for k in ex if '.' in k})))
    body=b''.join(lo); u=np.frombuffer(body,'u2'); planes=(u&255).astype('u1').tobytes()+(u>>8).astype('u1').tobytes(); j=json.dumps(head,separators=(',',':')).encode(); j+=b' '*(-len(j)%4); raw=struct.pack('<I',len(j))+j+planes; z=gzip.compress(raw,9,mtime=0); open(out,'wb').write(z); print('all: %.0f KB, packed %.0f KB'%(len(raw)/1024,len(z)/1024))
if __name__=='__main__': main(*sys.argv[1:])
