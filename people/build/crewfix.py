# crewfix.py   Clean trouser hems and proper shoes for the crew. Reads people/crew-before-hems.blend, writes people/crew.blend
import sys,os; P_=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,P_+'/build')
from lib import *; import bmesh; from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath=P_+'/crew-before-hems.blend',use_scripts=False); S=bpy.context.scene; S.frame_set(40); upd(); rig=bpy.data.objects['RIG']; suit=bpy.data.objects['coverall_done']
def rest(me): r=np.empty(len(me.vertices)*3,'f'); me.attributes['rest'].data.foreach_get('vector',r); return r.reshape(-1,3).astype('d')
def move(names): return np.array([rig.pose.bones[n].matrix@rig.data.bones[n].matrix_local.inverted() for n in names],'d')
# ---- his shoes, brought onto their feet
for n in('shoes','shoes.001'): bpy.data.objects.remove(bpy.data.objects[n])
with bpy.data.libraries.load(P_+'/him3/him3.blend') as (a,b): b.objects=[n for n in a.objects if n.split('.')[0] in('boot','sole')]
shoes=[]
for o in b.objects:
    S.collection.objects.link(o); o.parent=None; o.modifiers.clear(); names=[g.name for g in o.vertex_groups]; W=np.zeros((len(o.data.vertices),len(names)))
    for i,q in enumerate(o.data.vertices):
        for g in q.groups: W[i,g.group]=g.weight
    W/=W.sum(1,keepdims=True); r=rest(o.data); r[:,2]=(r[:,2]+.024)*.62+.0006 if o.name.startswith('sole') else r[:,2]+.0035; setco(o.data,carry(r,W,move(names))); u=co(o.data).astype('d')
    if o.name.startswith('boot'): u=smooth(u,edges(o.data),45,.5,~((r[:,1]<.0)&(r[:,2]>.012)&(r[:,2]<.075)))+normals(o.data)*(.0035*ss(.02,-.04,r[:,1])*ss(.004,.016,r[:,2])*ss(.085,.06,r[:,2]))[:,None]
    setco(o.data,u); o['mat']='sole' if o.name.startswith('sole') else 'boot'; o['person']='crew'; o.data.materials.clear(); [setattr(p,'use_smooth',True) for p in o.data.polygons]; shoes.append(o); print('SHOE   ',o.name,co(o.data).min(0).round(3),co(o.data).max(0).round(3))
def spread(i,leg):   # 0 at the top of the piece, 1 at its open edge, evenly in between whatever the pattern did there
    at=-np.ones(len(r),int); at[i]=np.arange(len(i)); n=len(i); A_=np.zeros((n,n)); y=np.zeros(n); L=np.linalg.norm(r[ed[:,0]]-r[ed[:,1]],axis=1)+1e-4
    for (p,q),l in zip(ed,L):
        for u_,w_ in((p,q),(q,p)):
            if at[u_]<0 or bd[u_]: continue
            A_[at[u_],at[u_]]+=1/l
            if at[w_]>=0: A_[at[u_],at[w_]]-=1/l
    for j in np.nonzero(bd[i])[0]: A_[j]=0; A_[j,j]=1; y[j]=1
    return np.clip(np.linalg.solve(A_,y),0,1)
# ---- the last 24 cm of each trouser leg, hung again: from the drape above down to a clean edge that rests on the shoe
v,r=co(suit.data).astype('d').copy(),rest(suit.data); ed=edges(suit.data); TOP=.25; EK=np.array([e.vertices for e in suit.data.edges]); cnt={}
for p in suit.data.polygons:
    for k_ in p.edge_keys: cnt[k_]=cnt.get(k_,0)+1
open_=np.array([k_ for k_,n_ in cnt.items() if n_==1]); bd=np.zeros(len(v),bool); bd[open_.ravel()]=True; low=r[:,2].min(); rng=np.random.default_rng(5)
for s in(1,-1):
    leg=(r[:,0]*s>0)&(r[:,2]<TOP+.03); i=np.nonzero(leg&(r[:,2]<TOP))[0]; c=r[leg&(abs(r[:,2]-TOP)<.02)].mean(0)[:2]; th=np.arctan2(r[:,1]-c[1],(r[:,0]-c[0])*s)   # 0 outside, -90 front, 90 back
    k=np.nonzero(leg&(abs(r[:,2]-TOP)<.018))[0]; A=np.linspace(-np.pi,np.pi,73)[:-1]; w=np.exp(-((th[k][None]-A[:,None]+np.pi)%(2*np.pi)-np.pi)**2/(2*.12**2)); ring=(w[:,:,None]*v[k][None]).sum(1)/w.sum(1)[:,None]; ct=ring.mean(0)
    pick=lambda T,a:np.stack([np.interp(a,A,T[:,j],period=2*np.pi) for j in range(T.shape[1])],1)
    foot=[o for o in shoes if co(o.data)[:,0].mean()*s>0]; trees=[BVHTree.FromPolygons([V(p) for p in co(o.data)],[tuple(p.vertices) for p in o.data.polygons]) for o in foot]; an=np.array(rig.pose.bones['foot.'+('L' if s>0 else 'R')].head); ax=np.array([an[0],an[1]+.012])
    toe=np.concatenate([co(o.data) for o in foot]).astype('d'); far=toe[np.argmax(((toe[:,:2]-ax)**2).sum(1))]; T0=np.arctan2(far[1]-ax[1],(far[0]-ax[0])*s); D=np.stack([np.cos(A)*s,np.sin(A)],1); wrapd=lambda x:(x+np.pi)%(2*np.pi)-np.pi
    q=np.linalg.norm(ring[:,:2]-ct[:2],axis=1)*1.03; side=np.zeros(72)
    for j in range(72):   # wide enough for the shoe everywhere but over the instep
        for dz in(.045,.060):
            for t in trees: h=t.ray_cast(V((ax[0]+D[j,0]*.4,ax[1]+D[j,1]*.4,dz)),V((-D[j,0],-D[j,1],0)),.4); side[j]=max(side[j],.4-h[3] if h[0] is not None else 0)
    over=np.exp(-(wrapd(A-T0)/.95)**4); q=np.maximum(q,(side+.011)*(1-over)); q=np.where(over>.5,np.clip(q,.066,.076),q); sm=lambda x,n:[x:=(np.roll(x,1)+2*x+np.roll(x,-1))/4 for _ in range(n)][-1]; q=sm(q,10)
    def rests(q):   # the cloth hangs down until it lies on the shoe
        z=np.full(72,.041)
        for j in range(72):
            for t in trees:
                for dq in(-.006,0,.004): h=t.ray_cast(V((ax[0]+D[j,0]*(q[j]+dq),ax[1]+D[j,1]*(q[j]+dq),.3)),V((0,0,-1)),.3); z[j]=max(z[j],h[0].z+.0075 if h[0] is not None and h[0].z>.034 else 0)
        return z
    zh=rests(q); zh=sm(np.maximum(sm(zh,34),zh),4); print('HEM    ','side',s,'toe at %.0f deg'%np.degrees(T0),'radius %.3f to %.3f'%(q.min(),q.max()),'height %.3f to %.3f'%(zh.min(),zh.max()))
    hem=np.stack([ax[0]+np.cos(A)*s*q,ax[1]+np.sin(A)*q,zh],1); a=th[i]; t=spread(i,leg); up3,dn=pick(ring,a),pick(hem,a); f=ss(0,1,t); new=np.stack([up3[:,0]*(1-f)+dn[:,0]*f,up3[:,1]*(1-f)+dn[:,1]*f,up3[:,2]*(1-t)+dn[:,2]*t],1)
    out=np.stack([np.cos(a)*s,np.sin(a),0*a],1); fr=np.clip(np.cos(wrapd(a-T0)),0,1); z=new[:,2]; ph=rng.uniform(0,6.3,6)   # the break: cloth that is a little too long folds over the instep
    br=-.0085*np.exp(-((z-.128+.012*np.sin(a*2+ph[0]))/.013)**2)+.0075*np.exp(-((z-.158+.014*np.sin(a*2+ph[1]))/.017)**2)-.0045*np.exp(-((z-.190+.010*np.sin(a*3+ph[2]))/.013)**2); pl=(.0026*np.sin(4*a+ph[3])+.0016*np.sin(7*a+ph[4]))*ss(.25,.9,t)
    new+=out*(br*(.35+.65*fr)+pl)[:,None]; keep=ss(.165,TOP-.004,r[i,2])[:,None]; v[i]=v[i]*keep+new*(1-keep)
    for o in foot:   # what is hidden inside the leg gets slimmer, so it never shows through
        if not o.name.startswith('boot'): continue
        u=co(o.data).astype('d').copy(); e_=np.arctan2(u[:,1]-ax[1],(u[:,0]-ax[0])*s); top=np.interp(e_,A,zh,period=2*np.pi); g=ss(-.004,.030,u[:,2]-top)*.24; u[:,:2]=ax+(u[:,:2]-ax)*(1-g)[:,None]; setco(o.data,u)
    trees=[BVHTree.FromPolygons([V(p) for p in co(o.data)],[tuple(p.vertices) for p in o.data.polygons]) for o in foot]
    for n_ in range(3):   # nothing goes through the shoe
        for t_ in trees:
            for j in i[r[i,2]<.17]:
                h=t_.find_nearest(V(v[j]),.06)
                if h[0] is not None: g=(v[j]-np.array(h[0]))@np.array(h[1]); v[j]+=np.array(h[1])*max(0,.0065-g)*(g>-.035)
        if n_<2: v=smooth(v,ed,3,.5,~(leg&(r[:,2]<.19)&(r[:,2]>low+.004)))
    lp=open_[(r[open_[:,0],2]<.1)&(r[open_[:,0],0]*s>0)]; on=np.zeros(len(v),bool); on[lp.ravel()]=True; v=smooth(v,lp,26,.5,~on); near_=on.copy()
    for _ in range(2): near_[ed[near_[ed[:,0]],1]]=True; near_[ed[near_[ed[:,1]],0]]=True
    v=smooth(v,ed,2,.4,~(near_&~on))
setco(suit.data,v)
# ---- a folded edge at the bottom of both legs
bm=bmesh.new(); bm.from_mesh(suit.data); bm.normal_update(); uv=bm.loops.layers.uv['uv']; rs=bm.verts.layers.float_vector['rest']; E=[e for e in bm.edges if e.is_boundary and e.verts[0][rs][2]<.09 and e.verts[1][rs][2]<.09]
edge={q for e in E for q in e.verts}; nb={q:[e.other_vert(q) for e in q.link_edges if e.other_vert(q) in edge and e.is_boundary] for q in edge}; mid={k:sum((q.co for q in edge if (q.co.x>0)==k),V())/sum((q.co.x>0)==k for q in edge) for k in(True,False)}
def loopy(D,n):   # smooth directions along the hem
    for _ in range(n): D={q:(D[q]*2+sum((D[k] for k in nb[q]),V())).normalized() for q in edge}
    return D
def out_(q): d=q.co-mid[q.co.x>0]; d.z=0; return d.normalized()
N0={}
for q in edge:   # the way the cloth faces, taken a little above the edge where it is even
    u_=[k for k in(e.other_vert(q) for e in q.link_edges) if k not in edge]; n=sum((k.normal*(1 if k.normal.dot(out_(q))>0 else -1) for k in u_),V()); N0[q]=(n.normalized()*.6+out_(q)*.4).normalized() if n.length>.1 else out_(q)
N0=loopy(N0,10); T0={}
for q in edge: a_,b_=(nb[q]+nb[q])[:2]; t_=(a_.co-b_.co); d=N0[q].cross(t_) if t_.length>1e-6 else V((0,0,1)); d=d if d.z>0 else -d; T0[q]=d.normalized() if d.length>1e-7 else V((0,0,1))
T0=loopy(T0,12); print('FOLD   ','least up %.2f'%min(d.z for d in T0.values()),'least out %.2f'%min(N0[q].dot(out_(q)) for q in edge),'odd corners',sum(len(k)!=2 for k in nb.values()))
at={}; org={q:q for q in edge}; base={q:q.co.copy() for q in edge}
for thick,back in((.0026,.0),(.0034,.0130)):   # over the edge, then a little way up inside, always along the cloth
    for e in E:
        for l in e.link_loops: at[l.vert]=l[uv].uv.copy(); at[l.link_loop_next.vert]=l.link_loop_next[uv].uv.copy()
    prev={q for e in E for q in e.verts}; g=bmesh.ops.extrude_edge_only(bm,edges=E)['geom']; vs=[q for q in g if isinstance(q,bmesh.types.BMVert)]; old={q:next(e.other_vert(q) for e in q.link_edges if e.other_vert(q) in prev) for q in vs}
    for q in vs: o_=org[old[q]]; org[q]=o_; q.co=base[o_]-N0[o_]*thick+T0[o_]*back; at[q]=at[old[q]]
    for f in [f for f in g if isinstance(f,bmesh.types.BMFace)]:
        f.smooth=True
        for l in f.loops: l[uv].uv=at[l.vert]
    new_=set(vs); E=[e for e in g if isinstance(e,bmesh.types.BMEdge) and e.verts[0] in new_ and e.verts[1] in new_]
bm.to_mesh(suit.data); bm.free(); suit.data.update(); v=co(suit.data); print('HEMS   ',len(v),'points, lowest %.3f'%v[:,2].min())
bpy.ops.wm.save_as_mainfile(filepath=P_+'/crew.blend')
S.render.engine='BLENDER_WORKBENCH'; S.render.resolution_x=S.render.resolution_y=700; S.display.shading.light='MATCAP'; S.display.shading.show_cavity=True
for x in bpy.data.objects: x.hide_render=not(x==suit or x in shoes)
c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); S.collection.objects.link(c); S.camera=c; c.data.type='ORTHO'; c.data.ortho_scale=.62; OUT=sys.argv[sys.argv.index('--')+1]
for k,az in enumerate((0,60,180,-90)):
    a,b_=math.radians(az),math.radians(8); d=V((math.sin(a)*math.cos(b_),-math.cos(a)*math.cos(b_),math.sin(b_))); c.location=V((0,0,.2))+d*3; c.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); S.render.filepath=OUT+'/hem_%d.png'%k; bpy.ops.render.render(write_still=True)
