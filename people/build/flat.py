# flat.py: lays clothes out flat like a pattern (in real metres), packs all pieces into one picture, and carries positions into it
from lib import *
def corners(me): l=np.empty(len(me.loops),'i'); me.loops.foreach_get('vertex_index',l); s=np.empty(len(me.polygons),'i'); me.polygons.foreach_get('loop_start',s); t=np.empty(len(me.polygons),'i'); me.polygons.foreach_get('loop_total',t); return l,s,t
def getuv(me,n): u=np.empty(len(me.loops)*2,'f'); me.uv_layers[n].data.foreach_get('uv',u); return u.reshape(-1,2).astype('d')
def setuv(me,n,u): (me.uv_layers.get(n) or me.uv_layers.new(name=n)).data.foreach_set('uv',np.asarray(u,'f').ravel())
def rest(me): r=np.empty(len(me.vertices)*3,'f'); me.attributes['rest'].data.foreach_get('vector',r); return r.reshape(-1,3).astype('d')
def tris(me): me.calc_loop_triangles(); n=len(me.loop_triangles); a=np.empty(n*3,'i'); me.loop_triangles.foreach_get('loops',a); b=np.empty(n*3,'i'); me.loop_triangles.foreach_get('vertices',b); c=np.empty(n,'i'); me.loop_triangles.foreach_get('polygon_index',c); return a.reshape(-1,3),b.reshape(-1,3),c
def islands(me,uv):   # which flat piece every face belongs to
    l,s,t=corners(me); key=np.concatenate([l[:,None],np.round(uv*2e5).astype('i8')],1); _,k=np.unique(key,axis=0,return_inverse=True); k=k.ravel(); par=np.arange(k.max()+1)
    def find(a):
        while par[a]!=a: par[a]=par[par[a]]; a=par[a]
        return a
    for i in range(len(s)):
        a=find(k[s[i]])
        for j in range(1,t[i]): par[find(k[s[i]+j])]=a
    r=np.array([find(k[a]) for a in s]); return np.unique(r,return_inverse=True)[1].ravel()
def area2(p): return .5*((p[:,1,0]-p[:,0,0])*(p[:,2,1]-p[:,0,1])-(p[:,2,0]-p[:,0,0])*(p[:,1,1]-p[:,0,1]))
def flatten(o,region,name='flat',method='MINIMUM_STRETCH',up=None,quiet=False):
    """cuts the piece where region(centre of face, normal) changes, lays it flat in metres with its height pointing up"""
    me=o.data; now=co(me).copy(); r=rest(me); setco(me,r); l,s,t=corners(me); F=np.add.reduceat(r[l],s)/t[:,None]; fn=np.empty(len(me.polygons)*3,'f'); me.polygons.foreach_get('normal',fn); reg=np.asarray(region(F,fn.reshape(-1,3))); 
    bm=bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); reg=reg.astype(int)
    for _ in range(3):   # no lonely faces along the cuts
        new=reg.copy()
        for f in bm.faces:
            q=[reg[e.link_faces[0].index if e.link_faces[1] is f else e.link_faces[1].index] for e in f.edges if len(e.link_faces)==2]
            if q and q.count(reg[f.index])<=len(q)/2-.5 : new[f.index]=max(set(q),key=q.count)
        reg=new
    for e in bm.edges: e.seam=bool(len(e.link_faces)==2 and reg[e.link_faces[0].index]!=reg[e.link_faces[1].index])
    bm.to_mesh(me); bm.free(); [me.uv_layers.remove(u) for u in list(me.uv_layers) if u.name==name]; me.uv_layers.new(name=name); me.uv_layers.active=me.uv_layers[name]; only(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    if method=='SMART': bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=.002,area_weight=.2)
    else:
     try: bpy.ops.uv.unwrap(method=method,iterations=30,margin=.001)
     except TypeError: bpy.ops.uv.unwrap(method='ANGLE_BASED',margin=.001)
    bpy.ops.uv.select_all(action='SELECT') if False else None; bpy.ops.object.mode_set(mode='OBJECT'); uv=getuv(me,name); tl,tv,tp=tris(me); isl=islands(me,uv); ti=isl[tp]; P3=r[tv]; A3=.5*np.linalg.norm(np.cross(P3[:,1]-P3[:,0],P3[:,2]-P3[:,0]),axis=1); A2=area2(uv[tl]); li=np.repeat(isl,t); h=(r[:,2] if up is None else up(r))[tv]
    for i in range(isl.max()+1):
        m=ti==i; k=math.sqrt(A3[m].sum()/max(abs(A2[m]).sum(),1e-12)); q=uv[tl[m]]*k; a=area2(q); e1,e2=q[:,1]-q[:,0],q[:,2]-q[:,0]; d1,d2=h[m][:,1]-h[m][:,0],h[m][:,2]-h[m][:,0]; D=np.where(abs(a)<1e-12,1e-12,2*a); gx=((d1*e2[:,1]-d2*e1[:,1])/D*abs(a)).sum(); gy=((-d1*e2[:,0]+d2*e1[:,0])/D*abs(a)).sum(); an=0 if method=='SMART' else math.atan2(gx,gy); c,s_=math.cos(an),math.sin(an); w=li==i; u=uv[w]*k; u=u-u.mean(0); uv[w]=np.stack([u[:,0]*c-u[:,1]*s_,u[:,0]*s_+u[:,1]*c],1)
    setuv(me,name,uv); setco(me,now); q=uv[tl]; e1,e2=q[:,1]-q[:,0],q[:,2]-q[:,0]; st=np.sqrt(abs(area2(q))/np.maximum(A3,1e-12)); quiet or print('LAID',o.name,isl.max()+1,'pieces, stretch %.2f to %.2f'%tuple(np.percentile(st,[5,95]))); return isl
def raster(uv,vals,N,out,hit):   # carries numbers from the corners of every triangle into every spot of the picture: first a little beyond the edges, then the inside
    q=uv*N-.5; lo=np.clip(np.floor(q.min(1)).astype(int)-1,0,N-1); hi=np.clip(np.ceil(q.max(1)).astype(int)+1,0,N-1); d=(q[:,1,1]-q[:,2,1])*(q[:,0,0]-q[:,2,0])+(q[:,2,0]-q[:,1,0])*(q[:,0,1]-q[:,2,1]); ok=abs(d)>1e-9; sz=((hi-lo+1+3)//4)*4; key=sz[:,0]*100000+sz[:,1]; e=1.2/np.maximum(np.sqrt(abs(d)),1)
    for inner in(False,True):
        for k0 in np.unique(key[ok]):
            idx=np.nonzero(ok&(key==k0))[0]; w,h=k0//100000,k0%100000; m=max(1,int(1.5e6/(w*h)))
            for i in range(0,len(idx),m):
                c=idx[i:i+m]; X=(lo[c,0][:,None,None]+np.arange(w)[None,None,:]).repeat(h,1); Y=(lo[c,1][:,None,None]+np.arange(h)[None,:,None]).repeat(w,2); p=q[c][:,:,:,None,None]; D=d[c][:,None,None]; a=((p[:,1,1]-p[:,2,1])*(X-p[:,2,0])+(p[:,2,0]-p[:,1,0])*(Y-p[:,2,1]))/D; b=((p[:,2,1]-p[:,0,1])*(X-p[:,2,0])+(p[:,0,0]-p[:,2,0])*(Y-p[:,2,1]))/D; g=1-a-b; t=-e[c][:,None,None]; in_=(a>=0)&(b>=0)&(g>=0); k=in_ if inner else (a>t)&(b>t)&(g>t)&~in_; k&=(X<N)&(Y<N); n=np.nonzero(k)
                if not len(n[0]): continue
                v=vals[c[n[0]]]; ys,xs=Y[k],X[k]; out[ys,xs]=a[k][:,None]*v[:,0]+b[k][:,None]*v[:,1]+g[k][:,None]*v[:,2]; hit[ys,xs]=2 if inner else np.maximum(hit[ys,xs],1)
