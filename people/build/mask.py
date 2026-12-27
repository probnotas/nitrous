# mask.py: his mask, one piece from the crown to the neck. Padded eye rims, a moulded face plate with eight slits, a stitched forehead,
# perforated cheeks and neck, and a knitted back. Everything is modelled on the standing head (x sideways, y back, z up, metres) and carried into the pose later.
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from parts import *
from mathutils.geometry import delaunay_2d_cdt
from mathutils.bvhtree import BVHTree
def spline(pts,n,closed=False):   # a smooth line through the points, evenly spaced
    P=np.asarray(pts,'d'); m=len(P); g=(lambda i:P[i%m]) if closed else (lambda i:P[min(max(i,0),m-1)]); out=[]
    for i in range(m if closed else m-1):
        a,b,c,d=g(i-1),g(i),g(i+1),g(i+2)
        for t in np.linspace(0,1,24,endpoint=False): out.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    out.append(P[0] if closed else P[-1]); return even(np.array(out),n,closed)
def even(q,n,closed=False):
    u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; t=np.linspace(0,u[-1],n,endpoint=not closed); return np.stack([np.interp(t,u,q[:,k]) for k in range(q.shape[1])],1)
def outn(c):   # outward direction along a closed counter-clockwise line
    d=np.roll(c,-1,0)-np.roll(c,1,0); n=np.stack([d[:,1],-d[:,0]],1); return n/np.linalg.norm(n,axis=1,keepdims=True)
def ccw(c): x,z=c.T; return c if (x*np.roll(z,-1)-np.roll(x,-1)*z).sum()>0 else c[::-1]
# ---- the lines everything follows, drawn from the front (x, z) ----
EYE=(.0372,1.6825)
def eye(side=1,n=120):   # the opening: a little taller outside, the outer end higher
    t=np.linspace(0,2*np.pi,n,endpoint=False); c,s=np.cos(t),np.sin(t); f=lambda v,e:np.sign(v)*abs(v)**e; u=.0222*f(c,.80); w=np.where(s>0,.0138,.0122)*f(s,.84)*(1+.17*u/.0222); a=math.radians(10); x=EYE[0]+u*math.cos(a)-w*math.sin(a); z=EYE[1]+u*math.sin(a)+w*math.cos(a); return ccw(even(np.r_[np.stack([side*x,z],1),[[side*x[0],z[0]]]],n,True))
HALF=[(0,1.6752),(.0060,1.6742),(.0112,1.6706),(.0150,1.6650),(.0205,1.6590),(.0300,1.6548),(.0410,1.6540),(.0520,1.6562),(.0610,1.6598),(.0670,1.6632),(.0712,1.6640),(.0734,1.6604),(.0730,1.6480),(.0706,1.6290),(.0668,1.6070),(.0622,1.5860),(.0582,1.5725),(.0530,1.5632),(.0455,1.5588),(.0300,1.5560),(.0150,1.5548),(0,1.5545)]
def plateline(n=420): h=HALF; return ccw(spline(h+[(-x,z) for x,z in h[-2:0:-1]],n,True))
def slit(side,i,n=44):
    cx,cz=side*(.0168+.0004*i),1.6338-.0113*i; L,r=.0060,.00185; a=math.radians(13)*side; t=np.linspace(-np.pi/2,np.pi/2,n//2); c=np.r_[np.stack([L+r*np.cos(t),r*np.sin(t)],1),np.stack([-L-r*np.cos(t),-r*np.sin(t)],1)]; return ccw(np.stack([cx+c[:,0]*math.cos(a)-c[:,1]*math.sin(a),cz+c[:,0]*math.sin(a)+c[:,1]*math.cos(a)],1))
SLITS=[slit(k,i) for k in(1,-1) for i in range(4)]
_br=spline([(-x,z) for x,z in((.100,1.6870),(.088,1.6925),(.074,1.7035),(.060,1.7140),(.046,1.7188),(.032,1.7180),(.018,1.7135),(.007,1.7090))]+[(0,1.7078)]+[(x,z) for x,z in((.007,1.7090),(.018,1.7135),(.032,1.7180),(.046,1.7188),(.060,1.7140),(.074,1.7035),(.088,1.6925),(.100,1.6870))],600)
BROW=lambda x:np.interp(x,_br[:,0],_br[:,1])   # the seam over the eyes
BAND=lambda z:np.interp(z,[1.44,1.50,1.56,1.62,1.68,1.72,1.75,1.775,1.79,1.80,1.812],[.004,.000,-.003,-.004,-.006,-.011,-.018,-.028,-.037,-.045,-.056])   # the padded strip over the crown, from ear to ear
# ---- the pieces ----
class Front:   # how far forward the mask is at a spot seen from the front
    def __init__(s,o): me=o.data; s.t=BVHTree.FromPolygons([V(p) for p in co(me)],[tuple(p.vertices) for p in me.polygons])
    def y(s,x,z):
        x,z=np.broadcast_arrays(np.asarray(x,'d'),np.asarray(z,'d')); out=np.empty(x.shape); nn=np.empty(x.shape+(3,))
        for i in np.ndindex(x.shape):
            h=s.t.ray_cast(V((x[i],-.4,z[i])),V((0,1,0)))
            if h[0] is None: h=s.t.find_nearest(V((x[i],-.05,z[i])))
            out[i]=h[0].y; n=h[1] if h[1].y<0 else -h[1]; nn[i]=n
        return out,nn
def BACK(x,y): return ss(100,130,np.degrees(abs(np.arctan2(x,-(np.asarray(y)-.035)))))   # 0 in front and at the sides, 1 behind
def HEM(p):   # how far a spot is above the hem of the neck. In front it ends just inside the collar, behind it hangs loose over it
    x,y,z=np.asarray(p,'d').T; b=BACK(x,y); r=np.sqrt((x/.98)**2+((y-.036)/1.06)**2); return np.minimum(z-.30*(y-.03)-(1.5085-.042*b),(.1310-r)*1.15+8*np.clip(z-1.535,0,1)+(1-b)*.25)
def headform(body,vox=.0024,low=1.445):   # the skull as it is, the face and ears smoothed away, then the goggle shape
    me=body.data.copy(); me.name='mask'; o=bpy.data.objects.new('mask',me); bpy.context.scene.collection.objects.link(o); o.vertex_groups.clear(); v=co(me).astype('d'); ed=edges(me); keep=v[:,2]<1.30
    x,y,z=v.T; lim=np.interp(z,[1.54,1.58,1.62,1.66,1.70,1.73],[.066,.070,.0750,.0780,.0815,.2]); v[:,0]=np.where((abs(x)>lim)&(z>1.57)&(y>-.03),np.sign(x)*lim,x)   # no ears
    soft=smooth(v,ed,150,.5,keep); near_=smooth(v,ed,14,.5,keep); k=ss(1.665,1.765,soft[:,2])[:,None]; v=soft*(1-k)+near_*k; setco(me,v); n=normals(me).astype('d'); z=v[:,2]; v=v+n*(.0088+.0010*ss(1.60,1.54,z)+.0022*(1-k[:,0]))[:,None]; v=smooth(v,ed,10,.5,keep); setco(me,v)
    r=o.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=vox; r.use_smooth_shade=True; only(o); bpy.ops.object.modifier_apply(modifier='r'); me=o.data; setco(me,smooth(co(me),edges(me),4)); bm=bmesh.new(); bm.from_mesh(me); g=list(bm.verts)+list(bm.edges)+list(bm.faces); bmesh.ops.bisect_plane(bm,geom=g,plane_co=(0,0,low-.03),plane_no=(0,.16,-1),clear_outer=True,dist=1e-5); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]); bm.to_mesh(me); bm.free(); me.materials.clear()
    v=co(me).astype('d'); x,y,z=v.T; fr=ss(-.035,-.08,y)
    v[:,1]-=fr*(.0040*np.exp(-((z-1.709)/.012)**2)*np.exp(-(x/.055)**4)-.0034*np.exp(-((abs(x)-.037)/.020)**2-((z-1.682)/.013)**2))   # a soft brow, slightly hollow around the eyes
    v=smooth(v,edges(me),3); setco(me,v); q=v[:,2]-.30*(v[:,1]-.03); v=v+normals(me).astype('d')*(.0125*ss(1.562,1.524,q)*BACK(v[:,0],v[:,1]))[:,None]; v=smooth(v,edges(me),6,.5,q>1.565); setco(me,v); trim(o,vox); return restof(o)   # the neck widens to fall over the collar
def trim(o,vox):   # cut the neck along its hem line and even out the edge
    me=o.data; v=co(me).astype('d'); h=HEM(v); bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[q for q in bm.verts if h[q.index]<-vox*.45],context='VERTS'); bmesh.ops.delete(bm,geom=[q for q in bm.verts if not q.link_faces],context='VERTS')
    for _ in range(3): bmesh.ops.delete(bm,geom=[f for f in bm.faces if sum(e.is_boundary for e in f.edges)>=len(f.edges)-1],context='FACES'); bmesh.ops.delete(bm,geom=[q for q in bm.verts if not q.link_faces],context='VERTS')
    bm.verts.ensure_lookup_table(); E=[(e.verts[0].index,e.verts[1].index) for e in bm.edges if e.is_boundary]; B_=np.unique(E); bm.verts.index_update(); bm.to_mesh(me); bm.free(); v=co(me).astype('d'); bm=bmesh.new(); bm.from_mesh(me); E=np.array([(e.verts[0].index,e.verts[1].index) for e in bm.edges if e.is_boundary]); bm.free(); B_=np.unique(E)
    for _ in range(4):
        e=1e-4; h=HEM(v[B_]); G=np.stack([(HEM(v[B_]+np.eye(3)[k]*e)-h)/e for k in range(3)],1); n=normals(me).astype('d')[B_]; G-=n*(G*n).sum(1,keepdims=True); v[B_]-=G*np.clip(h/np.maximum((G*G).sum(1),.05),-vox,vox)[:,None]; m={a:i for i,a in enumerate(B_)}; v[B_]=smooth(v[B_],np.array([[m[a],m[c]] for a,c in E]),4); setco(me,v)
    keep=np.ones(len(v),bool); keep[h_near(v,vox)]=False; keep[B_]=True; setco(me,smooth(v,edges(me),5,.5,keep))
def h_near(v,vox): return HEM(v)<vox*4
Y0=lambda z:np.interp(z,[1.545,1.556,1.575,1.600,1.622,1.638,1.648,1.656,1.664,1.672,1.680],[-.1225,-.1258,-.1322,-.1392,-.1438,-.1462,-.1466,-.1448,-.1405,-.1345,-.1290])
def platey(F):   # the plate's surface: a clean bow from one cheek to the other with a nose, lying close to the mask along its edges
    L=plateline(); gx,gz=[a.ravel() for a in np.meshgrid(np.linspace(-.080,.080,61),np.linspace(1.553,1.678,46))]; q=np.stack([gx,gz],1); k=(away(q,L)<.006)&(away(q,L)>-.030); q=q[k]; y,n=F.y(q[:,0],q[:,1]); ok=(-n[:,1]>.12); q,y=q[ok],y[ok]
    B=lambda x,z:np.stack([(abs(x)/.07)**i*((z-1.615)/.06)**j for i in(0,2,4,6) for j in range(4)],1); c=np.linalg.lstsq(B(*q.T),y,rcond=None)[0]; print('CHEEK fit off by %.1f mm'%(1000*np.abs(B(*q.T)@c-y).mean()))
    def f(x,z):
        x,z=np.asarray(x,'d'),np.asarray(z,'d'); y=Y0(z)+9.5*x**2+950*x**4-.0050*np.exp(-(x/.0108)**2)*ss(1.6800,1.6640,z)*ss(1.606,1.646,z)-.0009*np.exp(-(x/.0022)**2)*ss(1.644,1.630,z)
        h=B(x,z)@c-.0028; d=-away(np.stack([x,z],1),L); y=y+ss(.018,.0,d)*np.clip(h-y,-.03,.0065); return h-.0015*np.logaddexp(0,(h-y)/.0015)
    return f
def loops(c,ds): n=outn(c); return [c+n*d for d in ds]
def inside(q,c):   # which points lie inside a closed line
    x,z=q[:,0][:,None],q[:,1][:,None]; a,b=c,np.roll(c,-1,0); k=((a[:,1]>z)!=(b[:,1]>z))&(x<(b[:,0]-a[:,0])*(z-a[:,1])/np.where(b[:,1]==a[:,1],1e-12,b[:,1]-a[:,1])+a[:,0]); return k.sum(1)%2==1
def away(q,c):   # distance to a closed line, minus inside
    a,b=c,np.roll(c,-1,0); d=b-a; L=(d*d).sum(1); out=np.empty(len(q))
    for i in range(0,len(q),4000): r=q[i:i+4000][:,None]-a; t=np.clip((r*d).sum(2)/L,0,1); out[i:i+4000]=np.sqrt((((r-t[...,None]*d))**2).sum(2).min(1))
    return np.where(inside(q,c),-out,out)
def plate(F):   # the moulded face plate: a rounded edge and eight real slits with dark behind them
    f=platey(F); L=plateline(); P,E,Y=[],[],[]
    def ring(c,y): i=len(P); n=len(c); P.extend(map(tuple,c)); Y.extend([y]*n); E.extend([(i+k,i+(k+1)%n) for k in range(n)]); return i
    nL=outn(L); r0=[ring(L-nL*d,y) for d,y in((0,.0011),(.0003,.0005),(.0009,.0001),(.0021,0))]; r1=[[ring(c+outn(c)*d,y) for d,y in((0,.0009),(.0003,.0003),(.0009,0))] for c in SLITS]
    g=.0020; lo,hi=L.min(0),L.max(0); xs,zs=np.meshgrid(np.arange(lo[0],hi[0],g),np.arange(lo[1],hi[1],g*.866)); xs=xs+(np.arange(len(xs))%2)[:,None]*g/2; q=np.stack([xs.ravel(),zs.ravel()],1); q=q[(away(q,L)<-.0032)]; 
    for c in SLITS: q=q[away(q,c)>.0019]
    P.extend(map(tuple,q)); Y.extend([0]*len(q)); vs,_,fs,ov,_,_=delaunay_2d_cdt([V(p) for p in P],E,[],0,1e-7); vs=np.array(vs); y=np.array([Y[o[0]] if o else 0. for o in ov]); T=np.array([list(t) for t in fs]); m=vs[T].mean(1); keep=inside(m,L)
    for c in SLITS: keep&=~inside(m,c)
    T=T[keep]; v3=np.stack([vs[:,0],f(vs[:,0],vs[:,1])+y,vs[:,1]],1); new={o:i for i,q in enumerate(ov) for o in q}; v=list(map(tuple,v3)); dark=[0.]*len(v); F_=[tuple(t) for t in T]
    a,b,c=v3[T[0]]; F_=[t[::-1] for t in F_] if np.cross(b-a,c-a)[1]>0 else F_
    def wall(i0,c,deep,dk=0,cap=False):   # the side of an edge, going back into the mask
        n=len(c); prev=[new[i0+k] for k in range(n)]; y0=v3[prev,1]
        for d,(back,ins) in enumerate(deep): cur=[len(v)+k for k in range(n)]; cc=c+outn(c)*ins; bk=np.broadcast_to(back,(n,)); v.extend([(p[0],y0[k]+bk[k],p[1]) for k,p in enumerate(cc)]); dark.extend([dk if d else 0.]*n); F_.extend([(prev[k],prev[(k+1)%n],cur[(k+1)%n],cur[k]) for k in range(n)]); prev=cur
        if cap: cur=[len(v)+k for k in range(n)]; v.extend([v[i] for i in prev]); dark.extend([1.]*n); F_.append(tuple(cur))
    gap=np.clip(F.y(L[:,0],L[:,1])[0]-np.array([v[new[r0[0]+k]][1] for k in range(len(L))])+.0012,.0050,.0125); gap=smooth1(gap,12); wall(r0[0],L,((.0016,0),(gap,-.0006))); [wall(r[0],c,((.0012,0),(.0046,-.0001)),.55,True) for r,c in zip(r1,SLITS)]
    o=mesh('plate',v,F_); a_=o.data.attributes.new('extra','FLOAT','POINT'); a_.data.foreach_set('value',np.array(dark,'f')); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm,geom=[q for q in bm.verts if not q.link_faces],context='VERTS'); bm.verts.ensure_lookup_table(); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); t=max(bm.faces,key=lambda f:f.calc_center_median().z*0-abs(f.calc_center_median().x)-abs(f.calc_center_median().z-1.60)); k=t.normal.y>0; [f.normal_flip() for f in bm.faces if k]
    keepv=[q.index for q in bm.verts]; bm.to_mesh(o.data); bm.free(); return o
def rim(F,side):   # the padded ring around an eye, turning in towards the face
    c=eye(side,132); n=outn(c); prof=[(.0036,-.0145),(.0019,-.0090),(.0006,-.0050),(.0001,-.0034),(.0000,-.0021),(.0001,-.0008),(.0007,.0016),(.0020,.0032),(.0040,.0038),(.0060,.0032),(.0075,.0015),(.0083,-.0003),(.0086,-.0024)]; v=[]; y0,_=F.y(c[:,0]+n[:,0]*.0042,c[:,1]+n[:,1]*.0042); m=len(c); y0=smooth1(y0,3); d1,_=F.y(c[:,0]+n[:,0]*.0085,c[:,1]+n[:,1]*.0085); d1=smooth1(d1,2); al=np.arange(m)
    for d,h in prof: k=np.clip(d/.0085,0,1); y=y0*(1-k)+d1*k-h*(1+.05*np.sin(al*.9)*(h>0)); v+=[(c[i,0]+n[i,0]*d,y[i],c[i,1]+n[i,1]*d) for i in range(m)]
    f=[(j*m+i,j*m+(i+1)%m,(j+1)*m+(i+1)%m,(j+1)*m+i) for j in range(len(prof)-1) for i in range(m)]; o=mesh('rim',v,[q[::-1] for q in f]); a_=o.data.attributes.new('extra','FLOAT','POINT'); a_.data.foreach_set('value',np.repeat([1,1,1,.6]+[0]*(len(prof)-4),m).astype('f')); s=o.modifiers.new('s','SUBSURF'); s.levels=s.render_levels=1; return o
def smooth1(a,n):   # around a ring
    for _ in range(n): a=(np.roll(a,1)+2*a+np.roll(a,-1))/4
    return a
def restof(o):
    a=o.data.attributes.get('rest') or o.data.attributes.new('rest','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',co(o.data).ravel()); return o
def rest(me): r=np.empty(len(me.vertices)*3,'f'); me.attributes['rest'].data.foreach_get('vector',r); return r.reshape(-1,3).astype('d')
def openup(o):   # eye holes, and nothing where the plate covers it
    v=co(o.data)[:,[0,2]].astype('d'); front=co(o.data)[:,1]<-.03; e=np.minimum(away(v,eye(1)),away(v,eye(-1))); p=away(v,plateline()); bad=front&((e<.0042)|(p<-.0180)); bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[q for q in bm.verts if bad[q.index]],context='VERTS'); bmesh.ops.delete(bm,geom=[q for q in bm.verts if not q.link_faces],context='VERTS'); bm.to_mesh(o.data); bm.free(); return o
def face(body):   # his own skin behind the openings
    o=body.copy(); o.data=body.data.copy(); o.name='face'; o.parent=None; o.modifiers.clear(); bpy.context.scene.collection.objects.link(o); v=co(o.data); sel=(abs(v[:,0])<.072)&(v[:,2]>1.652)&(v[:,2]<1.712)&(v[:,1]<-.03); restof(o); bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[q for q in bm.verts if not sel[q.index]],context='VERTS'); bm.to_mesh(o.data); bm.free(); q=co(o.data).copy(); q[:,1]-=NEAR; setco(o.data,q); return o
NEAR=.0110   # his face sits this much closer to the mask than on the plain body
BALL=(.0357,-.0914,1.6803); BALLR=.0121
def balls():
    v,f=[],[]
    for k in(1,-1):
        o=len(v); nu,nv=28,16
        for j in range(nv+1):
            t=j/nv*1.35
            for i in range(nu): a=i/nu*2*np.pi; v.append((k*BALL[0]+BALLR*math.sin(t)*math.cos(a),BALL[1]-BALLR*math.cos(t),BALL[2]+BALLR*math.sin(t)*math.sin(a)))
        f+=[(o+j*nu+i,o+(j+1)*nu+i,o+(j+1)*nu+(i+1)%nu,o+j*nu+(i+1)%nu) for j in range(nv) for i in range(nu)]
    o=mesh('ball',v,f); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); up=sum(q.normal.y for q in bm.faces); [q.normal_flip() for q in bm.faces] if up>0 else None; bm.to_mesh(o.data); bm.free(); restof(o); q=co(o.data).copy(); q[:,1]-=NEAR-.0032; setco(o.data,q); return o   # the eyeballs sit a little deeper than the skin around them
def build(body):
    s=headform(body); F=Front(s); p=restof(plate(F)); r=[restof(rim(F,k)) for k in(1,-1)]; openup(s); f=face(body); q=co(f.data).copy(); y0=np.nan_to_num(np.asarray(F.y(q[:,0].astype('d'),q[:,2].astype('d'))[0],'d'),nan=-9.); q[:,1]=np.maximum(q[:,1],y0+.0052); setco(f.data,q)   # his skin never comes through the mask
    for o in[s,p,f,*r]:
        for q in o.data.polygons: q.use_smooth=True
    return dict(shell=s,plate=p,rims=r,face=f,balls=balls())
if __name__=='__main__':
    A=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.open_mainfile(filepath=P_+'/rig.blend'); body=bpy.data.objects['BODY']; body.modifiers.clear(); m=build(body); [print('PIECE',o.name,len(o.data.vertices),len(o.data.polygons)) for o in[m['shell'],m['plate'],m['face'],*m['rims']]]; bpy.data.objects.remove(body); shots(A[0],{'a':(0,.0),'b':(38,.0),'c':(90,0),'d':(0,.55)},(900,1100),.36,1.645)
