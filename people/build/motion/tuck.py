# tuck.py [name ...]   Keeps arms out of the furniture: where a hand would go through something, it is drawn in towards the body a moment before, the way people do in a narrow gap
import sys, json, struct; from move import *
CELL=.02; LO=np.array([-5.,-.02,-7.4]); N=np.array([500,115,560])   # a grid of everything solid in the room up to 2.3 m
def solid():
    f=P+'/mocap/plan/solid.npz'
    if os.path.exists(f): z=np.load(f); return taller(np.unpackbits(z['b'])[:N.prod()].reshape(N).astype(bool))
    b=open(P+'/../realistic-room/web/room-geometry.glb','rb').read(); n=struct.unpack('<I',b[12:16])[0]; g=json.loads(b[20:20+n]); D=b[20+n+8:]; S=np.zeros(N,bool)
    def acc(i): a=g['accessors'][i]; v=g['bufferViews'][a['bufferView']]; t={5126:'f4',5125:'u4',5123:'u2',5121:'u1'}[a['componentType']]; k={'SCALAR':1,'VEC3':3}[a['type']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); st=v.get('byteStride'); assert not st or st==np.dtype(t).itemsize*k; return np.frombuffer(D,t,a['count']*k,o).reshape(-1,k)
    def mat(d):
        if 'matrix' in d: return np.array(d['matrix'],'d').reshape(4,4).T
        M=np.eye(4); M[:3,:3]=q2m(np.array(d.get('rotation',[0,0,0,1.])))*np.array(d.get('scale',[1,1,1.])); M[:3,3]=d.get('translation',[0,0,0]); return M
    def walk(i,M):
        d=g['nodes'][i]; M=M@mat(d); nm=d.get('name','')
        if 'mesh' in d and not any(w in nm for w in('Hose','Cable','Floor','Wall','Ceil','Panel','Shell','Room')):
            for p in g['meshes'][d['mesh']]['primitives']:
                X=acc(p['attributes']['POSITION'])@M[:3,:3].T+M[:3,3]; T=X[acc(p['indices']).reshape(-1,3)]; e=np.maximum(np.linalg.norm(T[:,1]-T[:,0],axis=1),np.linalg.norm(T[:,2]-T[:,0],axis=1)); k=np.minimum(np.ceil(e/(CELL*.8)).astype(int),300)
                for m in np.unique(k):
                    t=T[k==m]; m=max(m,1); u,v=np.meshgrid(np.arange(m+1),np.arange(m+1)); o=u+v<=m; u,v=(u[o]/m)[None,:,None],(v[o]/m)[None,:,None]
                    for q in np.array_split(t,max(1,len(t)*u.size//4000000+1)): x=np.floor((q[:,:1]*(1-u-v)+q[:,1:2]*u+q[:,2:]*v-LO)/CELL).astype(int).reshape(-1,3); x=x[((x>=0)&(x<N)).all(1)]; S[x[:,0],x[:,1],x[:,2]]=True
            print('  %-34s %s'%(nm[:34],(X.min(0).round(2).tolist(),X.max(0).round(2).tolist())))
        for c in d.get('children',[]): walk(c,M)
    for r in g['scenes'][g.get('scene',0)]['nodes']: walk(r,np.eye(4))
    np.savez_compressed(f,b=np.packbits(S)); return taller(S)
def taller(S):   # the table and the speakers stand taller on the site than they were built (site/src/tall.js)
    import re; t=open(P+'/../site/src/tall.js').read(); up=lambda k:int(np.ceil(float(re.search(k+r' = ([\d.]+)',t)[1])/CELL)); S=S.copy(); c=lambda v,a:int((v-LO[a])/CELL)
    for x0,x1,z0,z1,foot,n in((-.68,.63,-.40,.47,.40,up('TABLE')),(-1.12,-.75,-1.06,-.70,.40,up('SPEAKERS')),(.67,1.03,-1.06,-.70,.40,up('SPEAKERS'))): b=(slice(c(x0,0),c(x1,0)),slice(None),slice(c(z0,2),c(z1,2))); q=S[b]; j=c(foot,1); o=q.copy(); o[:,j+n:]=q[:,j:-n]; o[:,j:j+n]=q[:,j-1:j]; S[b]=o
    return S
_S={}
def near(r):   # the grid, grown by r cells
    if r not in _S:
        s=solid() if 0 not in _S else _S[0]; _S[0]=s
        for a in range(3):
            o=s.copy()
            for k in range(1,r+1): i=[slice(None)]*3; j=[slice(None)]*3; i[a]=slice(k,None); j[a]=slice(None,-k); o[tuple(i)]|=s[tuple(j)]; o[tuple(j)]|=s[tuple(i)]
            s=o
        _S[r]=s
    return _S[r]
def inside(S,p): i=np.floor((p-LO)/CELL).astype(int); ok=((i>=0)&(i<N)).all(-1); i=np.where(ok[...,None],i,0); return S[i[...,0],i[...,1],i[...,2]]&ok
def spread(x,a,b):   # reach out in time by a frames, then soften
    n=len(x); y=np.max([x[np.clip(np.arange(n)+k,0,n-1)] for k in range(-a,a+1)],0); return blur(y[:,None],b)[:,0]
def tuck(c,marks,log=''):
    X=fk(c.R,c.hip); S=near(1); n=len(c); note=[]
    axis_=X[:,BI['hips']]*.5+X[:,BI['spine2']]*.5
    for s in 'LR':
        E,H=X[:,BI['fore.'+s]],X[:,BI['hand.'+s]]; tip=c.R[:,BI['hand.'+s]]@BR[BI['hand.'+s]].T@TIP[s]; d=axis_-H; d[:,1]=0; far=np.linalg.norm(d,axis=1); d=nrm(d); most=np.maximum(far-.17,0)
        u=np.linspace(.25,1,9)[None,:,None]; v=np.linspace(.1,1,7)[None,:,None]
        def least(mv,top):   # the smallest step along mv that frees forearm and hand, for every moment. nan: none does
            need=np.full(n,np.nan); todo=np.ones(n,bool)
            for k in np.arange(0,top,.02):
                m=k*mv; h=H+m; hit=inside(S,(E+m*.35)[:,None]*(1-u)+h[:,None]*u).any(1)|inside(S,h[:,None]+tip[:,None]*v).any(1); need[todo&~hit]=k; todo&=hit
                if not todo.any(): break
            return need
        side=least(d,.44); side[side>most+.03]=np.nan; hit=~(side<.01)
        if not hit.any(): continue
        rise=least(np.array([[0,1.,0]]),.36); P1,P2=np.zeros(n),np.zeros(n); left=0
        for a,b in runs(spread(hit.astype('d'),6,0)>.5):   # one way out for each brush: draw the hand in, or lift it over
            i=slice(a,b); g=lambda x:np.nanmax(np.nan_to_num(x[i],nan=.5)); w1=g(side); w2=g(rise); w2=w2*1.2+3*max(0,w2-.17); (P1 if w1<=w2 else P2)[i]=np.nan_to_num((side if w1<=w2 else rise)[i],nan=0.); left+=int(np.isnan((side if w1<=w2 else rise)[i]).sum())
        P1,P2=np.minimum(spread(P1,4,3.5),most),spread(P2,4,3.5); R=limb(c.R.copy(),X.copy(),'arm.'+s,'fore.'+s,'hand.'+s,H+P1[:,None]*d+P2[:,None]*[0,1.,0]); w=(P1+P2>.002)[:,None,None]
        for b in('arm.','fore.'): c.R[:,BI[b+s]]=np.where(w,R[:,BI[b+s]],c.R[:,BI[b+s]])
        X=fk(c.R,c.hip); note.append('%s %.1f s, in %.0f cm, up %.0f cm%s'%(s,hit.sum()/FPS,P1.max()*100,P2.max()*100,', %d left'%left if left else ''))
    if log: print('   arms in: %-9s %s'%(log,'; '.join(note) or 'never'))
    return c
# from the wrist to the fingertips, at rest
TIP={s:(HA[I['middle1.'+s]]-HA[I['hand.'+s]])*1.75 for s in 'LR'}
if __name__=='__main__':
    import stroll
    for n in sys.argv[1:] or [*stroll.V]: r=stroll.load(n); tuck(r[0],r[1],n)
