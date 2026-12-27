# person.py TAG worker|player POSE VOXEL FRAMES   Builds one dressed person and saves TAG.blend
import sys,os; P=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,P+'/build')
from parts import *
A=sys.argv[sys.argv.index('--')+1:]; TAG,WHO,POSE,VOX,END=A[0],A[1],A[2],float(A[3]),int(A[4]); PL=WHO=='player'
bpy.ops.wm.open_mainfile(filepath=P+'/rig.blend'); S=bpy.context.scene; body,rig=bpy.data.objects['BODY'],bpy.data.objects['RIG']
pose(rig,POSE); S.frame_set(40); b=co(body.data); bed=edges(body.data); B=bones(body,rig); W=weights(body); names=[g.name for g in body.vertex_groups]; HEAD=np.eye(len(names))[names.index('head')]
done=[]
def add(o,mat,keep=None):
    o['mat']=mat; o['person']=TAG; done.append(o); return o
def carried(o,soft=0):   # take something modelled on the standing body into the pose
    v=co(o.data); w=near(v,body,W); w=evenw(w,edges(o.data),soft) if soft else w; setco(o.data,carry(v,w,B)); setw(o,w,names); return o
fill=body.copy(); fill.data=body.data.copy(); fill.modifiers.clear(); fill.name='FILL'; S.collection.objects.link(fill); setco(fill.data,smooth(torso(b),bed,8,.5,~((b[:,2]>.72)&(b[:,2]<1.1)&(abs(b[:,0])<.24))))   # clothes are cut around this one
# sizes of the clothes
def parts(v): x,y,z=abs(v[:,0]),v[:,1],v[:,2]; arm=ss(.0,.05,x-(.19+(1.42-z)*.33))*(z>.7); leg=ss(.90,.70,z)*(1-arm); return x,y,z,arm,leg,(x-.403)*.357+(y+.04)*-.30+(z-.925)*-.884
def suit(L,legw,armw,neckin=.012,cuff=.009,waist=.022):
    def off(v,n):
        x,y,z,arm,leg,t=parts(v); d=.026*L*np.ones(len(v)); d+=waist*L*ss(1.34,1.14,z)*(1-arm)*(1-leg); d-=neckin*L*ss(1.40,1.47,z)*(1-arm)
        d=d*(1-leg)+leg*(legw+.014*ss(.5,.15,z)); inner=ss(.1,-.6,n[:,0]*np.sign(v[:,0]))*leg; d-=inner*.030*ss(.55,.78,z); return d*(1-arm)+arm*(armw-(armw-cuff)*ss(-.09,-.015,t))
    return off
w=V((.403,-.040,.925)); fd=V((.101,-.085,-.25)).normalized(); wm=V((-w.x,w.y,w.z)); fm=V((-fd.x,fd.y,fd.z))
arms=[(lambda c:c.x>.30 and c.z<1.12,w-fd*.012,fd),(lambda c:c.x<-.30 and c.z<1.12,wm-fm*.012,fm)]
neck=[(lambda c:abs(c.x)<.16 and c.z>1.42,(0,.03,1.525),(0,-.30,1))]
def hit(grow=0,lo=0,hi=0):
    keep=((abs(b[:,0])>.36)&(b[:,2]<1.0))|(b[:,2]<.12)|(b[:,2]>1.56); hb=smooth(torso(b),bed,130,.6,~keep)+normals(body.data)*(grow*ss(lo,lo+.05,b[:,2])*ss(hi,hi-.05,b[:,2])+(.016 if PL else .012)*ss(.14,.10,b[:,2]))[:,None]
    return still('HIT',carry(hb,W,B),body.data)
def drop(o,rest,pin,**k):
    v=co(o.data); ed=edges(o.data); wg=evenw(near(v,body,W),ed,int(.14/VOX)); fit(o,rest,carry(v,wg,B),pin); drape(o,end=END,**k); run(END); d=freeze(o); setco(d.data,smooth(co(d.data),edges(d.data),2,.5)); o.modifiers.clear(); bpy.data.objects.remove(o); [setattr(p,'use_smooth',True) for p in d.data.polygons]; setw(d,wg,names); return d
def top(v): x,y,z,arm,leg,t=parts(v); return np.maximum((x<.16)*ss(1.485,1.505,z-.30*(y-.03)),((x>.30)&(z<1.12))*ss(-.040,-.020,t))
if not PL:
    g=shell(fill,'coverall',suit(1.18,.046,.032),neck+arms+[(lambda c:c.z<.3,(0,0,.060),(0,0,-1))],VOX,45); v=co(g.data); H=hit(); add(drop(g,pattern(v,1.10,1.10,1.035,.96),top(v),bend=.9,tension=22),'suit')
else:
    seat=None
    if POSE=='seat': seat=tube('SEAT',[(0,.03,.30),(0,.03,.462),(0,.03,.470)],[.20,.20,.19],40); seat.hide_render=True; solid(seat,.003,10)
    H=hit(); g=shell(fill,'trousers',suit(1,.044,.028),[(lambda c:abs(c.x)<.26 and c.z>.9,(0,0,1.03),(0,0,1)),(lambda c:c.z<.3,(0,0,.050),(0,0,-1))],VOX,45); v=co(g.data)
    add(drop(g,pattern(v,1,1.09,1.0,1,1.0),ss(.99,1.02,v[:,2]),bend=1.5,tension=22),'trousers')
    bpy.data.objects.remove(H); H=hit(.010,.80,1.10); g=shell(fill,'jacket',suit(1.12,.03,.031,.016),neck+arms+[(lambda c:abs(c.x)<.29 and c.z<1.05,(0,0,.875),(0,0,-1))],VOX,45); v=co(g.data)
    add(drop(g,pattern(v,1.09,1,1.04,1,1.0),top(v),bend=3,tension=25,mass=.45),'jacket')
# head
def headshell(name,off,cut,vox,pre,post): return shell(body,name,off,[(lambda c:True,cut[0],cut[1])],vox,pre,post)
if PL:
    # mask: the head with its features smoothed away, then a nose ridge and a flat front added back
    def face(v,n):
        return .0125+.003*ss(1.62,1.56,v[:,2])
    m=headshell('mask',face,((0,0,1.50),(0,.35,-1)),.0036,170,3); v=co(m.data); x,y,z=v.T; fr=ss(-.03,-.075,y)
    nose=np.exp(-(x/.0135)**2)*ss(1.628,1.648,z)*ss(1.692,1.660,z)*.020; chin=np.exp(-(x/.040)**2)*np.exp(-((z-1.600)/.035)**2)*.012; brow=np.exp(-((z-1.712)/.014)**2)*np.exp(-(x/.055)**2)*.004
    v[:,1]-=(brow)*fr; pl=-.1335+(1.655-z).clip(0,.09)*.20+np.maximum(0,z-1.655)*2.2+7.0*x**2; k=fr*ss(1.565,1.585,z); v[:,1]=v[:,1]*(1-k)+np.minimum(v[:,1],pl)*k; v[:,1]-=nose*fr*.8; v[:,:]=smooth(v,edges(m.data),5); v[:,0]*=1-.05*ss(1.66,1.58,z)*fr; setco(m.data,v); m.data.attributes['rest'].data.foreach_set('vector',v.astype('f').ravel()); carried(m); add(m,'mask')
    # hood: over the skull, falling in soft folds onto the collar
    def hood(v,n): z,y,x=v[:,2],v[:,1],abs(v[:,0]); return .0185+.017*ss(1.64,1.53,z)+.004*ss(0,.08,y)
    h=headshell('hood',hood,((0,0,1.508),(0,.52,-1)),.0042,150,4); v=co(h.data); x,y,z=v.T; a=np.arctan2(x,y-.0); low=ss(1.66,1.55,z)
    fold=np.sin(a*5+1.3*np.sin((z-1.5)*38)+.8)*.0030+np.sin((z-1.5)*150+2.2*np.cos(a*1.0)+1.1*np.sin(a*3))*.0026; v+=normals(h.data)*(fold*low+.0011*np.sin(z*95+3*np.sin(a*2))*(1-low))[:,None]; setco(h.data,v); h.data.attributes['rest'].data.foreach_set('vector',v.astype('f').ravel())
    bm=bmesh.new(); bm.from_mesh(h.data); edge=lambda z:-.038-.62*max(0,z-1.70)-.30*max(0,1.60-z)
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if (lambda c:c.y<edge(c.z) and c.z<1.768)(f.calc_center_median())],context='FACES')
    rim=[(q,[e.other_vert(q) for e in q.link_edges if e.is_boundary]) for q in bm.verts if q.is_boundary]
    for _ in range(40):
        new=[(q,q.co*.4+sum((k.co for k in nb),V())/len(nb)*.6) for q,nb in rim if nb]
        for q,c in new: q.co=c
    for _ in range(3): bmesh.ops.smooth_vert(bm,verts=[q for q in bm.verts if not q.is_boundary and any(e.other_vert(q).is_boundary for e in q.link_edges)],factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
    bm.to_mesh(h.data); bm.free(); carried(h,14); add(thick(h,.0022,0),'hood')
    i=0
    for path in ([(.058,.045,1.560),(.094,.058,1.543),(.138,.066,1.533),(.186,.070,1.524),(.232,.072,1.508)],[(.052,.066,1.548),(.086,.088,1.530),(.126,.106,1.518),(.166,.122,1.500),(.196,.134,1.474)],[(.062,.026,1.552),(.100,.026,1.532),(.146,.020,1.522),(.186,.014,1.506)],[(.022,.086,1.548),(.034,.122,1.530),(.046,.156,1.506),(.056,.180,1.466),(.060,.194,1.420)]):
        for k in(1,-1):
            q=[(p[0]*k*(1 if k>0 else .96),p[1]+(.0 if k>0 else .006),p[2]+(.004 if k>0 else 0)) for p in path]; q=q if k>0 else q[:-1]+[(q[-1][0]*.95,q[-1][1],q[-1][2]+.010)]
            for s in braid('braid',q,.0084,i):
                hv=co(s.data); wh=np.tile(HEAD,(len(hv),1)); nk=np.eye(len(names))[names.index('neck')]; f=ss(1.55,1.47,hv[:,2])[:,None]*.5; setco(s.data,carry(hv,wh*(1-f)+nk*f,B)); setw(s,wh*(1-f)+nk*f,names); add(s,'hair')
            i+=1
else:
    def col(u,w):   # shirt collar, open at the front
        d=min(u,1-u); a=math.radians(-90+9+u*342); q=max(0,(w-.36)/.64); r=.004+.006*min(1,w/.36)+.034*q; h=.026*min(1,w/.36)-.046*q-.030*q*math.exp(-(d/.085)**2)
        x=math.cos(a)*(.078+r); y=.036+math.sin(a)*(.078+r)-.016*q*math.exp(-(d/.1)**2); return (x,y,1.492+.30*(y-.03)+h)
    c=grid('collar',col,120,12,False); carried(c,4); add(thick(c,.0022,1,0),'suit2')
    m=headshell('balaclava',lambda v,n:.0045+.004*ss(1.60,1.52,v[:,2]),((0,0,1.485),(0,.30,-1)),.0042,60,3); carried(m); add(m,'balaclava')
    for o,mat in helmet(): wh=np.tile(HEAD,(len(o.data.vertices),1)); setco(o.data,carry(co(o.data),wh,B)); setw(o,wh,names); add(o,mat)
if POSE=='clip':
    c=V((.035,-.375,1.165)); r=M.Rotation(math.radians(-38),3,'X')@M.Rotation(math.radians(8),3,'Z'); hl=lambda o:setw(o,np.ones((len(o.data.vertices),1)),['hand.L'])
    for o,mt in((box('board',c,(.230,.315,.004),.0015,r),'board'),(box('paper',c+r@V((0,-.006,.0028)),(.210,.285,.0012),.0003,r),'paper'),(box('clip',c+r@V((0,.142,.007)),(.095,.026,.009),.003,r),'metal')): hl(o); add(o,mt)
    p0=V((-.045,-.352,1.178)); o=tube('pen',[p0,p0+V((-.012,.012,.020)),p0+V((-.062,.058,.110))],[.0012,.0042,.0042],10); setw(o,np.ones((len(o.data.vertices),1)),['hand.R']); add(o,'black')
# feet
def foot(v,n): z=v[:,2]; return .0135+.004*ss(.05,.09,z)
f=shell(body,'shoes',foot,[(lambda c:True,(0,0,.165 if PL else .19),(0,0,1))],.0065,30,8)   # keeps one foot, mirrored below
v=co(f.data); s=1 if v[:,0].mean()>0 else -1; v[:,2]=np.maximum(v[:,2],.004)
if not PL: rg=np.random.default_rng(4); ph=rg.uniform(0,6.3,(14,)); fr=rg.normal(0,1,(14,3)); fr*=(rg.uniform(60,150,14)/np.linalg.norm(fr,axis=1))[:,None]; ns=sum((1-abs(np.sin(v@fr[i]+ph[i]+1.5*np.sin(v@fr[i-1]*.6))))**2 for i in range(14))/14; v+=normals(f.data)*((ns-.3)*.011)[:,None]*(v[:,2]>.006)[:,None]
setco(f.data,v); g=f.copy(); g.data=f.data.copy(); S.collection.objects.link(g); q=v.copy(); q[:,0]*=-1; setco(g.data,q); g.data.flip_normals()
for o in(f,g): add(carried(o),'boot' if PL else 'cover'); [setattr(p,'use_smooth',True) for p in o.data.polygons]
if PL:   # chunky soles
    import itertools
    lo=v[(v[:,2]<.03)][:,:2]; c=lo.mean(0)
    from mathutils.geometry import convex_hull_2d
    hull=np.array([lo[i] for i in convex_hull_2d([V(p) for p in lo])]); a=np.linspace(0,1,len(hull)+1)[:-1]; per=np.r_[0,np.cumsum(np.linalg.norm(np.roll(hull,-1,0)-hull,axis=1))]; T=np.linspace(0,per[-1],121)[:-1]; HX=np.r_[hull,hull[:1]]; ring=np.stack([np.interp(T,per,HX[:,0]),np.interp(T,per,HX[:,1])],1); 
    for _ in range(3): ring=(np.roll(ring,1,0)+ring*2+np.roll(ring,-1,0))/4
    for k in(1,-1):
        R=ring*[k*s if False else (1 if (k==s) else -1),1]; cc=R.mean(0); lug=np.where((np.arange(120)//4)%2,1.0,.955); vs=[]; 
        for z,sc,l in((.016,.99,0),(.014,1.055,0),(-.006,1.06,0),(-.007,1.06,1),(-.024,1.045,1)): e=(R-cc)*(sc*(lug if l else 1)[:,None] if l else sc)+cc; vs+=[(p[0],p[1],z) for p in e]
        fs=[(j*120+i,j*120+(i+1)%120,(j+1)*120+(i+1)%120,(j+1)*120+i) for j in range(4) for i in range(120)]+[tuple(range(120))[::-1],tuple(range(480,600))]; o=mesh('sole',vs,fs,False); w0=np.eye(len(names))[names.index('foot.'+('L' if cc[0]>0 else 'R'))]; setco(o.data,carry(co(o.data),np.tile(w0,(600,1)),B)); setw(o,np.tile(w0,(600,1)),names); add(o,'boot')
    if POSE=='seat':
        for o,mat in chair(): setw(o,np.ones((len(o.data.vertices),1)),['root']); add(o,mat)
# hands and the little skin that shows
def cutbody(name,sel,grow,mat,sm=0):
    o=body.copy(); o.data=body.data.copy(); o.name=name; o.parent=None; o.modifiers.clear(); S.collection.objects.link(o); u=b.copy(); 
    if sm: u=smooth(u,bed,sm,.5)
    u=u+normals(body.data)*grow; setco(o.data,carry(u,W,B)); a=o.data.attributes.new('rest','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',b.ravel()); bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[x for i,x in enumerate(list(bm.verts)) if not sel(b[i])],context='VERTS'); bm.to_mesh(o.data); bm.free(); return add(o,mat)
cutbody('hands',lambda p:abs(p[0])>.33 and p[2]<.985,0 if PL else .0022,'skin' if PL else 'glove',0 if PL else 3)
if not PL: cutbody('face',lambda p:p[2]>1.658 and p[1]<.0 and p[2]<1.735,.0025,'skin2')
for o in list(bpy.data.objects):
    if o not in done and o!=rig: bpy.data.objects.remove(o)
print('PARTS',len(done),'VERTS',sum(len(o.data.vertices) for o in done)); bpy.ops.wm.save_as_mainfile(filepath=P+'/'+TAG+'.blend')
shots(P+'/tests/'+TAG,{'a':(20,.08),'b':(-65,.08),'c':(150,.12)},(700,1000)); shots(P+'/tests/'+TAG+'_head',{'a':(15,.05),'b':(75,.05),'c':(160,.2)},(700,700),.62,1.14 if POSE=='seat' else 1.60)
