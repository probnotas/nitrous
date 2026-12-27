# export3.py   Writes him3/player1.glb: his light shape for the website, this pose as the resting pose, plus an even lighter copy for shadows
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from flat import *
D_=P_+'/'+os.environ.get('HIM','him3'); bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
with bpy.data.libraries.load(D_+'/site.blend') as (a,b): b.objects=list(a.objects)
for o in b.objects: S.collection.objects.link(o)
rig=next(o for o in b.objects if o.type=='ARMATURE'); o=next(o for o in b.objects if o.type=='MESH'); me=o.data; o.name='player1'; o.parent=None; o.matrix_world=M(); rig.parent=None; rig.matrix_world=M(); rig.hide_set(False); rig.hide_viewport=False; o.modifiers.clear(); S.frame_set(40)
bones_=[p.name for p in rig.pose.bones]; miss=[g.name for g in o.vertex_groups if g.name not in bones_]; print('GROUPS',len(o.vertex_groups),'no bone for',miss)
only(rig); bpy.ops.object.mode_set(mode='POSE'); bpy.ops.pose.select_all(action='SELECT'); bpy.ops.pose.armature_apply(selected=False); bpy.ops.object.mode_set(mode='OBJECT'); rig.animation_data_clear()
for pb in rig.pose.bones: pb.matrix_basis=M()
gr=o.vertex_groups.get('root')   # the chair is a piece of its own now (chair3.py): whatever only follows the ground is left out
if gr:
    bm=bmesh.new(); bm.from_mesh(me); dl=bm.verts.layers.deform.active; gone=[q for q in bm.verts if q[dl].get(gr.index,0)>.5]; print('WITHOUT THE CHAIR',len(gone),'of',len(bm.verts),'points'); bmesh.ops.delete(bm,geom=gone,context='VERTS'); bm.to_mesh(me); bm.free()
# ---- two things that only show once he moves
from mathutils.bvhtree import BVHTree
from soft import pieces,soften
v=co(me).astype('d'); n=normals(me).astype('d'); E=edges(me); lab=pieces(len(v),E); T=[tuple(p.vertices) for p in me.polygons]; W=np.zeros((len(v),len(o.vertex_groups)))
for p in me.vertices:
    for g in p.groups: W[p.index,g.group]=g.weight
W/=np.maximum(W.sum(1,keepdims=True),1e-9); names_=[g.name for g in o.vertex_groups]; G=lambda k:W[:,o.vertex_groups[k].index]; count_=lambda m:np.bincount(lab[m],minlength=len(v)); jac=lab==np.argmax(np.minimum(np.minimum(count_(G('arm.L')>.3),count_(G('arm.R')>.3)),count_(G('spine3')>.3))); W[jac]=soften(v[jac,2],W[jac],names_); tree=lambda F:BVHTree.FromPolygons([tuple(q) for q in v],F)
# 1. the lining of a cuff goes along with the sleeve around it and stays well inside, or it would come through the sleeve when he bends his wrist
used=np.zeros(len(E),'i'); key={tuple(sorted(e)):i for i,e in enumerate(E.tolist())}
for f in T:
    for a_,b_ in zip(f,f[1:]+f[:1]): used[key[tuple(sorted((a_,b_)))]]+=1
near_=[[] for _ in v]; [(near_[a_].append(b_),near_[b_].append(a_)) for a_,b_ in E.tolist()]; moved=jac.copy()
for s_ in 'LRH':   # H: and the hem of the jacket, the same way
    if s_=='H': h0=np.array([0,0,1.2]); ax=np.array([0,0,-1.]); long=.35; t=(v-h0)@ax; trunk=jac&(sum(G(k+x) for k in('arm.','fore.','hand.') for x in 'LR')<.25); zone=trunk&(t>t[trunk].max()-.085)
    else: B=rig.data.bones['fore.'+s_]; h0=np.array(B.head_local); ax=np.array(B.tail_local)-h0; long=np.linalg.norm(ax); ax/=long; t=(v-h0)@ax; zone=jac&(G('fore.'+s_)+G('hand.'+s_)>.4)&(t>long*.45)
    end=t[zone].max(); at_=np.linspace(t[zone].min(),end,24); mid=np.array([v[zone&(abs(t-a_)<.016)].mean(0) for a_ in at_]); c=np.stack([np.interp(t,at_,mid[:,i]) for i in range(3)],1); r=v-c; r-=np.outer(r@ax,ax); r/=np.linalg.norm(r,axis=1,keepdims=True)+1e-9; inw=(n*r).sum(1)
    rim=np.unique(E[(used==1)&zone[E].all(1)]); todo=list(rim); lin=np.zeros(len(v),bool); lin[rim]=True
    while todo:
        i=todo.pop()
        for j in near_[i]:
            if not lin[j] and zone[j] and inw[j]<.12: lin[j]=True; todo.append(j)
    F=[f for f in T if zone[list(f)].all() and not lin[list(f)].any()]; sl=tree(F); fold=v[[i for i in np.nonzero(zone&~lin)[0] if any(lin[j] for j in near_[i])]]; k=np.nonzero(lin)[0]; deep=0; new=v.copy(); nw=W.copy()
    for i in k:
        q,m_,f,d=sl.find_nearest(V(v[i])); h=np.linalg.norm(fold-v[i],axis=1).min(); q,m_=np.array(q),np.array(m_); gap=np.interp(h,(0,.006,.020,.040),(.0012,.0028,.0065,.0085)); ins=-(v[i]-q)@m_
        if ins<gap: new[i]=q-m_*gap; deep+=1
        f=F[f]; g=1/np.maximum(np.linalg.norm(v[list(f)]-q,axis=1),1e-4); u=np.interp(h,(.002,.010),(0,1)); nw[i]=W[i]*(1-u)+u*(W[list(f)]*(g/g.sum())[:,None]).sum(0)
    v=new; W=nw; moved|=lin; print('LINING',s_,len(k),'points,',deep,'moved in, sleeve ends at %.3f of %.3f'%(end,long))
setco(me,v); [[g.add([int(i)],float(W[i,g.index]),'REPLACE') for g in o.vertex_groups] for i in np.nonzero(moved)[0]]
# he is taken in at the chest and the waist
from trim import trim,hem
if gr: v=hem(v,W,names_,T,jac)   # only the sitting one needs it
v=trim(v,W,names_,rig,lab,T,jac); setco(me,v)
# 2. what nobody can see is left out, or it would come through the cloth when he bends forward or looks down
hid=np.zeros(len(v),bool)
if not gr:   # the top of the trousers and the shirt, under the jacket. bake3.py leaves out the same
    hid|=(lab==np.argmax(np.minimum(count_(G('leg.L')>.3),count_(G('leg.R')>.3))))&(v[:,2]>.925)
    for q in np.unique(lab[~jac]):
        if G('spine1')[lab==q].mean()>.2: hid|=lab==q
    tr=lab==np.argmax(np.minimum(count_(G('leg.L')>.3),count_(G('leg.R')>.3))); m=tr&(v[:,2]>.9); c=v[m].mean(0)[:2]; r=v[:,:2]-c; r/=np.linalg.norm(r,axis=1,keepdims=True)+1e-9; v[:,:2]-=r*(ss(.897,.932,v[:,2])*tr*.015)[:,None]; setco(me,v)   # what is left of the waist under the jacket is drawn in, or it comes through the front of it when he walks
    print('UNDER THE JACKET',int(hid.sum()),'points hidden')
if os.path.exists(D_+'/full_col.npy'):   # his locks, which start deep under the neck of the mask
    P=np.load(D_+'/full_col.npy',mmap_mode='r'); N=len(P); u=np.empty(len(me.loops)*2,'f'); me.uv_layers['bake'].data.foreach_get('uv',u); u=(u.reshape(-1,2)*N).astype('i').clip(0,N-1); dark=np.zeros(len(v)); l=np.empty(len(me.loops),'i'); me.loops.foreach_get('vertex_index',l); dark[l]=P[u[:,1],u[:,0]].astype('f').mean(1)
    hair=[q for q in np.unique(lab) if (lab==q).sum()>200 and np.median(dark[lab==q])<.05]; ishair=np.isin(lab,hair); cover=tree([f for f in T if not ishair[f[0]]]); g=np.arange(90)+.5; z_=1-2*g/90; a_=g*2.399963; way=np.stack([np.sqrt(1-z_*z_)*np.cos(a_),np.sqrt(1-z_*z_)*np.sin(a_),z_],1)
    out=np.array([sum(cover.ray_cast(V(q),V(w),.6)[0] is None for w in way) for q in v[ishair]]);hid[np.nonzero(ishair)[0][out<=5]]=True; print('LOCKS',len(hair),'with',int(ishair.sum()),'points,',int((hid&ishair).sum()),'hidden')
fing=[i for i,k in enumerate(names_) if k.split('.')[0].rstrip('123') in('thumb','index','middle','ring','pinky')]; bare=np.isin(lab,np.unique(lab[W[:,fing].sum(1)>.9]))&~jac; hid|=bare; print('BARE HANDS',int(bare.sum()),'points left out, the website has better ones (people/hand)')
bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); gone=[f for f in bm.faces if all(hid[q.index] for q in f.verts)]; bmesh.ops.delete(bm,geom=gone,context='FACES'); bm.to_mesh(me); bm.free(); print('LEFT OUT',len(gone),'faces')
def tri(o): o.data.calc_loop_triangles(); return len(o.data.loop_triangles)
me.materials.clear(); me.materials.append(bpy.data.materials.new('player1')); lo=o.copy(); lo.data=me.copy(); lo.name='player1_low'; S.collection.objects.link(lo); d=lo.modifiers.new('d','DECIMATE'); d.ratio=8000/tri(o); only(lo); bpy.ops.object.modifier_apply(modifier='d')
for q in(o,lo): m=q.modifiers.new('arm','ARMATURE'); m.object=rig; q.parent=rig
v=co(me); print('SHAPE',tri(o),'triangles, light copy',tri(lo),'from',v.min(0).round(3),'to',v.max(0).round(3),'uv',[u.name for u in me.uv_layers]); bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in(o,lo,rig)]; bpy.context.view_layer.objects.active=rig
bpy.ops.export_scene.gltf(filepath=D_+'/player1.glb',export_format='GLB',use_selection=True,export_animations=False,export_skins=True,export_normals=False,export_tangents=False,export_materials='EXPORT',export_draco_mesh_compression_enable=True,export_draco_mesh_compression_level=6,export_draco_position_quantization=14,export_draco_texcoord_quantization=14,export_yup=True); print('SAVED %d KB'%(os.path.getsize(D_+'/player1.glb')//1024))
