# bake.py TAG SIZE SAMPLES x,y,z,deg LIGHTEN   Bakes the room's light into one picture for this person and writes site-ready TAG.glb plus tex/TAG_baked.png
import sys,os,time,bmesh; P=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,P+'/build')
from stage import *
A=sys.argv[sys.argv.index('--')+1:]; TAG,N,SMP=A[0],int(A[1]),int(A[2]); X,Y,Z,DEG=map(float,A[3].split(',')); LITE=float(A[4]) if len(A)>4 else 1; PL=TAG.startswith('player'); T0=time.time()
S=room(); S.camera=bpy.data.objects['CAM_Photo_Match']; got=bring(TAG,[((X,Y,Z),DEG)],0); E=got[0].parent if got[0].parent else next(o for o in bpy.data.objects if o.name==TAG+'_0'); rig=next(o for o in got if o.type=='ARMATURE'); S.collection.objects.link(rig) if rig.name not in S.collection.objects else None
parts=[o for o in got if o.type=='MESH']; 
def tris(o): o.data.calc_loop_triangles(); return len(o.data.loop_triangles)
def tuck(J,T,hem=.875):   # the jacket hangs over the trousers: push it out where they poke through, drop what it hides, and let both move together at the hem
    from mathutils.bvhtree import BVHTree
    def rest(o): r=np.empty(len(o.data.vertices)*3,'f'); o.data.attributes['rest'].data.foreach_get('vector',r); return r.reshape(-1,3)
    def wts(o):
        w=np.zeros((len(o.data.vertices),len(NAMES)))
        for i,q in enumerate(o.data.vertices):
            for g in q.groups: w[i,NAMES.index(o.vertex_groups[g.group].name)]=g.weight
        return w
    NAMES=sorted({g.name for o in(J,T) for g in o.vertex_groups}); vj,vt=co(J.data).copy(),co(T.data).copy(); rj,rt=rest(J),rest(T); et=edges(T.data); soft=(abs(rt[:,0])<.085)&(rt[:,2]>.755)&(rt[:,2]<.95)&(rt[:,1]<.03); vt=smooth(vt,et,160,.6,~soft); vt=smooth(vt,et,6,.5,~((abs(rt[:,0])<.12)&(rt[:,2]>.72)&(rt[:,1]<.05))); setco(T.data,vt); bt=BVHTree.FromPolygons([V(p) for p in vt],[tuple(p.vertices) for p in T.data.polygons]); c=vt[(rt[:,2]>.9)][:,:2].mean(0)
    push=np.zeros(len(vj)); out=np.zeros_like(vj)
    for i in np.nonzero(rj[:,2]<1.10)[0]:
        q=V(vj[i]); at,n,_,_=bt.find_nearest(q); r=vj[i,:2]-c; r/=np.linalg.norm(r)+1e-9; out[i,:2]=r; n=np.array(n); n=n if n[:2]@r>0 else -n; push[i]=np.clip(.007-(vj[i]-np.array(at))@n,0,.05)*ss(1.07,1.02,rj[i,2])
    ed=edges(J.data); raw=push.copy()
    for _ in range(10): push=np.maximum(smooth(push[:,None].repeat(3,1),ed,2,.5)[:,0],raw*.98)
    push=smooth(push[:,None].repeat(3,1),ed,4,.5)[:,0]; vj+=out*push[:,None]; band=rj[:,2]<1.10; vj=smooth(vj,ed,5,.5,~band); setco(J.data,vj); print('TUCK pushed %d points, most %.1f cm'%((raw>0).sum(),100*push.max()))
    wj,wt=wts(J),wts(T); kd=__import__('mathutils').kdtree.KDTree(len(vj)); [kd.insert(V(p),i) for i,p in enumerate(vj)]; kd.balance(); f=ss(.80,.87,rt[:,2])
    for i in np.nonzero(f>0)[0]:
        k=kd.find_n(V(vt[i]),4); a=np.array([1/(d+1e-4) for _,_,d in k]); m=(wj[[j for _,j,_ in k]]*a[:,None]).sum(0)/a.sum(); w=wt[i]*(1-f[i])+m*f[i]; [g.remove([int(i)]) for g in T.vertex_groups]
        for g in np.nonzero(w>.002)[0]: (T.vertex_groups.get(NAMES[g]) or T.vertex_groups.new(name=NAMES[g])).add([int(i)],float(w[g]),'REPLACE')
    bm=bmesh.new(); bm.from_mesh(T.data); bm.verts.ensure_lookup_table(); lo=rt[:,2]; inn=ss(hem-.02,hem+.02,lo)*.006
    for q in bm.verts: r=np.array(q.co[:2])-c; r/=np.linalg.norm(r)+1e-9; q.co.x-=r[0]*inn[q.index]; q.co.y-=r[1]*inn[q.index]
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if min(lo[q.index] for q in f.verts)>hem+.06],context='FACES'); bm.to_mesh(T.data); bm.free(); T.data.update()
if TAG=='him': tuck(next(o for o in parts if o['mat']=='jacket'),next(o for o in parts if o['mat']=='trousers'))
if os.environ.get('LOOK'):   # a quick grey look at the clothes, then stop
    for o in list(bpy.data.objects):
        if o not in parts: o.hide_render=True
    for o in parts: o.parent=None; o.matrix_world=M(); [o.modifiers.remove(m) for m in list(o.modifiers) if m.type=='ARMATURE']
    shots(P+'/tests/'+TAG+'_tuck',{'a':(20,.08),'b':(-65,.08),'c':(150,.12)},(700,1000)); sys.exit()
for o in parts:
    if o['mat']=='skin' and PL: handmarks(o,rig)
for o in parts:   # apply bevels and so on, then thin out what is denser than the site needs
    k=o['mat']; [o.modifiers.remove(m) for m in list(o.modifiers) if m.type in('ARMATURE','CLOTH','COLLISION')]
    for m in list(o.modifiers):
        if m.type=='BEVEL': m.segments=1
        if m.type=='SUBSURF' and k not in('plastic',): o.modifiers.remove(m)
    r={'skin':.9 if PL else .3,'glove':.22,'skin2':.12,'balaclava':.18,'hood':.5,'mask':.55,'boot':.5,'cover':.3,'plastic':.45,'metal':.6,'suit':.62,'jacket':.8,'trousers':.6,'black':.7,'chrome':.7}.get(k,1)*LITE
    if r<1: d=o.modifiers.new('d','DECIMATE'); d.ratio=min(1,r)
    only(o); vg=[g.name for g in o.vertex_groups]
    for m in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
    if not o.data.uv_layers: o.data.uv_layers.new(name='uv')
    a=o.data.attributes.new('size','FLOAT','POINT'); a.data.foreach_set('value',np.full(len(o.data.vertices),{'mask':1.7,'skin':1.7,'hood':1.25,'jacket':1.2,'hair':.8,'chrome':.5,'chairpad':.55,'black':.45,'boot':.7,'plastic':.9,'cover':.7,'glove':.9}.get(k,1.),'f'))
for i,h in enumerate([o for o in parts if o['mat']=='hair']): a=h.data.attributes.new('strandid','FLOAT','POINT'); a.data.foreach_set('value',np.full(len(h.data.vertices),i,'f'))
def outward(o):   # baking shoots light from the outside of a surface, so inside-out pieces would come out black
    me=o.data; bm=bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); seen=set(); n=0
    for f0 in bm.faces:
        if f0.index in seen: continue
        isl=[]; st=[f0]; seen.add(f0.index)
        while st:
            f=st.pop(); isl.append(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g.index not in seen: seen.add(g.index); st.append(g)
        edge=sum(1 for f in isl for e in f.edges if e.is_boundary)
        if edge>len(isl)*(.12 if o['mat'] in('cover','hood','mask','skin','suit','jacket','trousers') else .35): continue   # an open sheet, not a solid piece
        c=sum((f.calc_center_median() for f in isl),V())/len(isl); vol=sum(f.normal.dot(f.calc_center_median()-c)*f.calc_area() for f in isl)
        if vol<0: bmesh.ops.reverse_faces(bm,faces=isl); n+=1
    if n: bm.to_mesh(me); print('TURNED',o.name,o['mat'],n)
    bm.free()
for o in parts: outward(o)
vis=[o for o in parts if o['mat']=='visor']; parts=[o for o in parts if o not in vis]; bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in parts]; bpy.context.view_layer.objects.active=parts[0]; bpy.ops.object.join(); o=parts[0]; o.name=TAG; me=o.data; print('TRIANGLES',tris(o))
def limbs(o):   # arms and legs come loose from the rest, so none of them lands on top of another part in the picture
    me=o.data; nm=[g.name for g in o.vertex_groups]; side=lambda k:(1 if k.split('.')[0] in('arm','fore','hand') or k[:-3] in('thumb','index','middle','ring','pinky') else 3)+(k[-1]=='R') if k[-2:] in('.L','.R') and not k.startswith('clav') else 0
    R=np.array([side(k) for k in nm]); w=np.zeros((len(me.vertices),5))
    for i,q in enumerate(me.vertices):
        for g in q.groups: w[i,R[g.group]]+=g.weight
    top=w.argmax(1); bm=bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); F=[int(np.bincount([top[q.index] for q in f.verts]).argmax()) for f in bm.faces]; e=[e for e in bm.edges if len(e.link_faces)==2 and F[e.link_faces[0].index]!=F[e.link_faces[1].index]]; bmesh.ops.split_edges(bm,edges=e); bm.to_mesh(me); bm.free(); print('LIMBS cut along',len(e),'edges')
if TAG=='him': limbs(o)
v=co(me).copy(); s=np.empty(len(v),'f'); me.attributes['size'].data.foreach_get('value',s); setco(me,v*s[:,None]); bk=me.uv_layers.new(name='bake'); me.uv_layers.active=bk; only(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.object.mode_set(mode='OBJECT'); hm=[i for i,m in enumerate(me.materials) if m.name.startswith('P_hair')]; mi=np.empty(len(me.polygons),'i'); me.polygons.foreach_get('material_index',mi); hair=np.isin(mi,hm); me.polygons.foreach_set('select',~hair); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=.0015,area_weight=.2); bpy.ops.object.mode_set(mode='OBJECT'); setco(me,v)
if hair.any():   # each braid strand gets its own thin strip along the bottom
    U=np.empty(len(me.loops)*2,'f'); me.uv_layers['bake'].data.foreach_get('uv',U); U=U.reshape(-1,2); T=np.empty_like(U).ravel(); me.uv_layers['strand'].data.foreach_get('uv',T); T=T.reshape(-1,2); lp=np.repeat(hair,[p.loop_total for p in me.polygons]); sid=np.zeros(len(me.vertices)); me.attributes['strandid'].data.foreach_get('value',sid); lv=np.empty(len(me.loops),'i'); me.loops.foreach_get('vertex_index',lv); s_=sid[lv]
    U[~lp,1]=.055+U[~lp,1]*.945; col=np.floor(s_/12); row=s_%12; U[lp,0]=((col+.02+T[:,0]*.96)/2)[lp]; U[lp,1]=((row+.1+T[:,1]*.8)/12*.052)[lp]; me.uv_layers['bake'].data.foreach_set('uv',U.ravel())
me.uv_layers['uv'].active_render=True; me.uv_layers.active=me.uv_layers['bake']
im=bpy.data.images.new('baked',N,N,float_buffer=True); im.colorspace_settings.name='Linear Rec.709'
for m in me.materials: n=m.node_tree.nodes.new('ShaderNodeTexImage'); n.image=im; m.node_tree.nodes.active=n
S.cycles.samples=SMP; S.cycles.use_adaptive_sampling=False; S.cycles.use_denoising=False; S.render.bake.use_selected_to_active=False; S.render.bake.margin=6; S.render.bake.view_from='ACTIVE_CAMERA'; S.render.bake.use_clear=True; only(o)
if os.environ.get('GPU'):
    pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='METAL'; pr.get_devices(); [setattr(d,'use',d.type=='METAL') for d in pr.devices]; S.cycles.device='GPU'
print('DEVICE',S.cycles.device); print('READY %.0f s'%(time.time()-T0)); t=time.time()
LOW=os.environ.get('LOWONLY')   # the picture is already baked: only write the shapes again
if not LOW: S.cycles.samples=1; bpy.ops.object.bake(type='DIFFUSE',pass_filter={'COLOR'}); px=np.empty(N*N*4,'f'); im.pixels.foreach_get(px); np.save(P+'/tex/%s_color.npy'%TAG,px.reshape(N,N,4)[::-1,:,:3].astype('f2')); S.cycles.samples=SMP; print('COLOR %.0f s'%(time.time()-t))
if os.environ.get('COLORONLY'): sys.exit()
if not LOW: bpy.ops.object.bake(type='COMBINED'); print('BAKED %.0f s'%(time.time()-t))
if os.environ.get('TRY'): sys.exit()
if not LOW: px=np.empty(N*N*4,'f'); im.pixels.foreach_get(px); np.save(P+'/tex/%s_baked.npy'%TAG,px.reshape(N,N,4)[::-1,:,:3].astype('f2'))
# skeleton: this pose becomes the resting pose
for q in [o]+vis: q.parent=None; q.matrix_world=M()
rig.parent=None; rig.matrix_world=M(); S.frame_set(40); only(rig); rig.animation_data_clear() if False else None; bpy.ops.object.mode_set(mode='POSE'); bpy.ops.pose.select_all(action='SELECT'); bpy.ops.pose.armature_apply(selected=False); bpy.ops.object.mode_set(mode='OBJECT'); rig.animation_data_clear()
for pb in rig.pose.bones: pb.matrix_basis=M()
[me.uv_layers.remove(me.uv_layers[n]) for n in [u.name for u in me.uv_layers] if n!='bake']; me.materials.clear(); me.materials.append(bpy.data.materials.new(TAG))
for a in('rest','size','strandid','nail','joint'): 
    if a in me.attributes: me.attributes.remove(me.attributes[a])
lo=o.copy(); lo.data=me.copy(); lo.name=TAG+'_low'; S.collection.objects.link(lo); d=lo.modifiers.new('d','DECIMATE'); d.ratio=8000/tris(o); only(lo); bpy.ops.object.modifier_apply(modifier='d'); print('LOW',tris(lo))   # a light stand-in for shadows and reflections
for q in vis: q.name=TAG+'_visor'; q.data.materials.clear(); q.data.materials.append(bpy.data.materials.new('visor'))
for q in [o,lo]+vis: m=q.modifiers.new('arm','ARMATURE'); m.object=rig; q.parent=rig
bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in [o,lo,rig]+vis]; bpy.context.view_layer.objects.active=rig
bpy.ops.export_scene.gltf(filepath=P+'/'+TAG+'.glb',export_format='GLB',use_selection=True,export_animations=False,export_skins=True,export_normals=False,export_tangents=False,export_materials='EXPORT',export_draco_mesh_compression_enable=True,export_draco_mesh_compression_level=6,export_draco_position_quantization=14,export_draco_texcoord_quantization=13,export_yup=True)
print('SAVED %d KB'%(os.path.getsize(P+'/'+TAG+'.glb')//1024))
