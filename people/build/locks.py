# locks.py   His thick locks: two soft strands wound around each other, knobbly, with a blunt tip. lock() makes the fine one that gets lit, coarse() the light one for the website
from parts import *; import ink
NR,NS,PITCH=157,24,.0310
def along(path,n):   # even steps on a smooth line through the points
    P=np.array([tuple(p) for p in path],'d'); P=np.r_[[2*P[0]-P[1]],P,[2*P[-1]-P[-2]]]; out=[]
    for i in range(1,len(P)-2): a,b,c,d=P[i-1:i+3]; t=np.linspace(0,1,24,endpoint=False)[:,None]; out.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    q=np.r_[np.concatenate(out),P[-2:-1]]; s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; T=np.linspace(0,s[-1],n); return np.stack([np.interp(T,s,q[:,k]) for k in range(3)],1),s[-1]
def wave(s,f,seed): return 1.4*ink.noise(np.stack([s*f,np.full(len(s),seed*1.37+.3)],1),1,seed)
def lock(name,path,r0,seed):
    c,L=along(path,NR); s=np.linspace(0,L,NR); t=s/L; d=np.gradient(c,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True); A=np.zeros((NR,3)); a=np.array([.31,.2,.93])
    for i in range(NR): a=a-d[i]*(a@d[i]); a/=np.linalg.norm(a); A[i]=a
    B_=np.cross(d,A); k=ss(.12,.35,t)*.0034; c=c+A*(k*wave(s,34,seed+3))[:,None]+B_*(k*wave(s,34,seed+4))[:,None]
    ph=np.cumsum(2*np.pi/PITCH*np.clip(1+.55*wave(s,36,seed),.35,1.8))*(L/(NR-1))+seed*1.9; r=r0*(1-.24*t**1.6)*(1+.15*wave(s,58,seed+7)); tip=np.clip((t-.930)/.070,0,1); r*=np.sqrt(np.maximum(1-tip*tip,.0009)); al=np.arange(NS)/NS*2*np.pi; rho=np.zeros((NR,NS))
    for q in(0,1): de=al[None]-ph[:,None]-q*np.pi; a_=(.69*(1+.10*np.sin(2*np.pi*s/.0125+q*2.1+seed+2.2*wave(s,30,seed+5))+.16*wave(s,95,seed+11+q)))[:,None]; rho=np.maximum(rho,.31*np.cos(de)+np.sqrt(np.maximum(a_**2-(.31*np.sin(de))**2,0)))
    e=np.clip((rho-.58)/.42,0,1); dr=A[:,None]*np.cos(al)[None,:,None]+B_[:,None]*np.sin(al)[None,:,None]; p=c[:,None]+dr*(r[:,None]*rho)[...,None]; f=p.reshape(-1,3); fr=(.13*ink.noise(f,620,seed,2)+.08*ink.noise(f,1900,seed+1)).reshape(NR,NS)*(tip[:,None]<.9); p=p+dr*(r[:,None]*fr)[...,None]
    F=[(i*NS+j,i*NS+(j+1)%NS,(i+1)*NS+(j+1)%NS,(i+1)*NS+j) for i in range(NR-1) for j in range(NS)]; o=mesh(name,[tuple(q) for q in p.reshape(-1,3)],F); u=np.array([(t[i+a],(j+b)/NS) for i in range(NR-1) for j in range(NS) for a,b in((0,0),(0,1),(1,1),(1,0))],'f'); w=o.data.uv_layers.new(name='strand'); w.data.foreach_set('uv',u.ravel()); x=o.data.attributes.new('extra','FLOAT','POINT'); x.data.foreach_set('value',e.astype('f').ravel()); o['grid']=[NR,NS]; o['strip']=[float(L),float(2*np.pi*r0*.86)]; return o
def coarse(o,si=3,sj=3):   # every third ring and side; the flat picture keeps fitting
    me=o.data; nr,ns=o['grid']; v=np.empty(len(me.vertices)*3,'f'); me.vertices.foreach_get('co',v); v=v.reshape(nr,ns,3).astype('d'); m=v.mean(1,keepdims=True); v=m+(v-m)*1.04; v=(np.roll(v,1,1)+2*v+np.roll(v,-1,1))/4; I,J=np.arange(0,nr,si),np.arange(0,ns,sj); uv=np.empty(len(me.loops)*2,'f'); me.uv_layers['bake'].data.foreach_get('uv',uv); uv=uv.reshape(nr-1,ns,4,2); n=len(J); F,U=[],[]
    for a in range(len(I)-1):
        for b in range(n): i0,i1,j0,j1=I[a],I[a+1],J[b],J[b]+sj; F.append((a*n+b,a*n+(b+1)%n,(a+1)*n+(b+1)%n,(a+1)*n+b)); U+=[uv[i0,j0,0],uv[i0,j1-1,1],uv[i1-1,j1-1,2],uv[i1-1,j0,3]]
    q=mesh(o.name+'_light',[tuple(p) for p in v[I][:,J].reshape(-1,3)],F); w=q.data.uv_layers.new(name='bake'); w.data.foreach_set('uv',np.array(U,'f').ravel()); g=[q.vertex_groups.new(name=x.name) for x in o.vertex_groups]
    for k,i in enumerate((I[:,None]*ns+J[None]).ravel()): [g[x.group].add([k],x.weight,'REPLACE') for x in me.vertices[int(i)].groups if x.weight>1e-4]
    q['ink']='hair'; [setattr(f,'use_smooth',True) for f in q.data.polygons]; return q
