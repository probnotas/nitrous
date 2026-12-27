from lib import *
def mesh(name,v,f,sm=True):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,p)) for p in v],[],f); me.update(); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    for p in me.polygons: p.use_smooth=sm
    return o
def grid(name,fn,nu,nv,wrap=True):
    v=[fn(i/nu if wrap else i/(nu-1),j/(nv-1)) for j in range(nv) for i in range(nu)]; m=nu if wrap else nu-1
    return mesh(name,v,[(j*nu+i,j*nu+(i+1)%nu,(j+1)*nu+(i+1)%nu,(j+1)*nu+i) for j in range(nv-1) for i in range(m)])
def thick(o,t,sub=1,off=-1):
    m=o.modifiers.new('t','SOLIDIFY'); m.thickness=t; m.offset=off
    if sub: s=o.modifiers.new('s','SUBSURF'); s.levels=s.render_levels=sub
    return o
def tube(name,pts,r,seg=10,sub=0):
    pts=[V(p) for p in pts]; v=[];n=len(pts); up=V((.31,.2,.93)); rr=r if hasattr(r,'__len__') else [r]*n
    for i,p in enumerate(pts):
        d=(pts[min(i+1,n-1)]-pts[max(i-1,0)]).normalized(); a=d.cross(up).normalized(); b=d.cross(a)
        v+=[p+(a*math.cos(t*2*math.pi/seg)+b*math.sin(t*2*math.pi/seg))*rr[i] for t in range(seg)]
    f=[(i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j) for i in range(n-1) for j in range(seg)]+[tuple(range(seg))[::-1],tuple(range((n-1)*seg,n*seg))]
    return mesh(name,v,f)
def box(name,c,s,bev=.002,rot=None):
    x,y,z=[k/2 for k in s]; v=[V(q) for q in((-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z))]
    if rot: v=[rot@q for q in v]
    o=mesh(name,[q+V(c) for q in v],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]); m=o.modifiers.new('b','BEVEL'); m.width=bev; m.segments=3; return o
def ell(a,b): return lambda t:(a*math.cos(t),b*math.sin(t))
# ---- hard hat, ear defenders, visor. All in the standing body's own space, later carried by the head ----
def helmet():
    C=V((0,-.018,1.712)); out=[]
    def hat(u,w):
        a=u*2*math.pi; ca,sa=math.cos(a),math.sin(a); front=max(0,-sa)
        if w<.78:   # dome
            p=w/.78*math.pi/2; r=math.sin(p)**.93; h=math.cos(p)**.86; ridge=.0045*sum(math.exp(-((ca*r-q)/.075)**2) for q in(-.36,0,.36))*(1-w/.78)**.3*(h>.12)
            return (ca*.116*r,C.y+sa*.142*r,C.z+.004+h*(.122+ridge)+ridge)
        q=(w-.78)/.22; fl=q*(.017+.030*front**2.2); dz=-.012*q-.010*q*q*front-.006*q*(1-abs(sa)) + .012*math.exp(-((abs(ca)-1)/.25)**2)*q
        return (ca*(.116+fl),C.y+sa*(.142+fl),C.z+.004+dz)
    h=thick(grid('hat',hat,96,34),.0028,1); out.append((h,'plastic'))
    def visor(u,w):
        a=math.radians(-90+(u-.5)*158); r=.150+.006*w; return (math.cos(a)*r*.86,C.y-.004+math.sin(a)*r*1.12-.010*w,1.694-.172*w)
    vz=grid('visor',visor,60,14,False); out.append((vz,'visor'))
    def rail(u,w):
        a=math.radians(-90+(u-.5)*166); r=.151; return (math.cos(a)*r*.865,C.y-.004+math.sin(a)*r*1.125,1.706-.018*w)
    out.append((thick(grid('rail',rail,60,3,False),.005,1,0),'plastic'))
    for k in(1,-1):
        def cup(u,w):
            a=u*2*math.pi; e=2.6; ca,sa=math.cos(a),math.sin(a); n=(abs(ca)**e+abs(sa)**e)**(-1/e); p=w*math.pi/2; r=math.sin(p)**.62; return (k*(.090+.047*math.cos(p)**.55),.004+ca*n*.036*r,1.652+sa*n*.050*r)
        out.append((thick(grid('cup',cup,40,14),.003,1),'plastic'))
        out.append((tube('pad',[(k*.088,.004+math.cos(t)*.030,1.652+math.sin(t)*.043) for t in np.linspace(0,2*math.pi,33)],.010,10),'grey'))
        out.append((box('clip',(k*.121,-.002,1.742),(.012,.044,.040),.003),'plastic'))
        for q in(-.022,.026): out.append((tube('wire',[(k*.127,.000+q*.35,1.752),(k*.139,q*.8,1.715),(k*.139,.002+q*1.1,1.678),(k*.132,.003+q*1.15,1.655)],.0016,8),'metal'))
        out.append((box('arm',(k*.122,-.062,1.735),(.006,.085,.010),.002),'plastic')); out.append((box('hinge',(k*.121,-.100,1.722),(.010,.016,.036),.003),'plastic'))
    def strap(u,w):
        a=math.radians(-8+u*196); return (math.cos(a)*.098,-.002+math.sin(a)*.108,1.694-.020*math.sin(math.radians(u*180))-.022*w)
    out.append((thick(grid('strap',strap,40,3,False),.003,1),'black'))
    out.append((tube('knob',[(0,.112,1.664),(0,.121,1.664),(0,.124,1.664),(0,.136,1.664)],[.012,.012,.019,.017],20),'black')); return out
def braid(name,path,r0=.0062,seed=0):   # three strands wound around a path, thinner to the tip, a bit messy
    rng=np.random.default_rng(seed); P=[V(p) for p in path]; n=56; pts=[]
    for i in range(n):
        t=i/(n-1)*(len(P)-1); k=min(int(t),len(P)-2); f=t-k; a,b,c,d=P[max(k-1,0)],P[k],P[k+1],P[min(k+2,len(P)-1)]; pts.append(.5*((2*b)+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3))
    L=sum((pts[i+1]-pts[i]).length for i in range(n-1)); out=[]
    for s in range(3):
        q=[];rr=[]
        for i,p in enumerate(pts):
            t=i/(n-1); d=(pts[min(i+1,n-1)]-pts[max(i-1,0)]).normalized(); a=d.cross(V((.2,.3,.9))).normalized(); b=d.cross(a); ph=t*L/.024*2*math.pi+s*2*math.pi/3; r=r0*(1.08-.62*t)*(1+.16*math.sin(t*L/.012*2*math.pi+s)); q.append(p+(a*math.cos(ph)*.95+b*math.sin(2*ph)*.55)*r*.8+V(rng.normal(0,.0005,3))); rr.append(r*.72)
        rr[-1]*=.5; o=tube(name,q,rr,6); uv=o.data.uv_layers.new(name='strand')
        for f in o.data.polygons:
            js=[o.data.loops[l].vertex_index%6 for l in f.loop_indices]; hi=max(js)-min(js)>3
            for l,j in zip(f.loop_indices,js): uv.data[l].uv=((o.data.loops[l].vertex_index//6)/(n-1),(6 if (hi and j==0) else j)/6)
        out.append(o)
    return out
def chair(z=.47,y=.03):
    out=[]
    def pad(cx,cy,cz,a,b,h,up):
        def f(u,w):
            t=u*2*math.pi; e=3.2; ca,sa=math.cos(t),math.sin(t); n=(abs(ca)**e+abs(sa)**e)**(-1/e); p=(w-.5)*math.pi; r=max(math.cos(p),1e-3)**.35; k=math.sin(p); q=(ca*n*a*r,sa*n*b*r,k*h/2)
            return (cx+q[0],cy+q[1],cz+q[2]) if up else (cx+q[0],cy+q[2]+.05*(q[0]/a)**2*-1,cz+q[1])
        return grid('pad',f,56,16)
    out.append((pad(0,y,z-.028,.205,.200,.055,True),'chairpad')); out.append((pad(0,y+.235,z+.285,.175,.120,.040,False),'chairpad'))
    out.append((tube('spine',[(0,y+.10,z-.065),(0,y+.22,z-.060),(0,y+.262,z-.02),(0,y+.268,z+.12),(0,y+.262,z+.27)],.010,14),'chrome'))
    out.append((tube('post',[(0,y,z-.055),(0,y,z-.20),(0,y,z-.201),(0,y,.12)],[.013,.013,.024,.024],20),'chrome')); out.append((box('plate',(0,y,z-.062),(.16,.16,.012),.003),'chrome'))
    for i in range(5):
        a=math.radians(18+72*i); d=V((math.cos(a),math.sin(a),0)); c=V((0,y,0)); out.append((tube('leg',[c+d*.02+V((0,0,.125)),c+d*.12+V((0,0,.112)),c+d*.25+V((0,0,.078)),c+d*.262+V((0,0,.060))],[.014,.013,.011,.008],12),'chrome'))
        s=V((-d.y,d.x,0)); w=c+d*.262+V((0,0,.027))
        for k in(-1,1): out.append((tube('wheel',[w+s*k*.006,w+s*k*.018],.026,20),'black'))
    return out
