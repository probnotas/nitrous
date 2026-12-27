import bpy,bmesh,math,heapq,numpy as np
from mathutils import Vector as V, Matrix as M, Quaternion as Q
def co(me):
    v=np.empty(len(me.vertices)*3,'f'); me.vertices.foreach_get('co',v); return v.reshape(-1,3)
def setco(me,v): me.vertices.foreach_set('co',np.asarray(v,'f').ravel()); me.update()
def upd(): bpy.context.view_layer.update()
def only(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
# ---- posing, everything in world space ----
def turn(pb,axis,deg):
    h=pb.head.copy(); pb.matrix=M.Translation(h)@M.Rotation(math.radians(deg),4,V(axis))@M.Translation(-h)@pb.matrix; upd()
def aim(pb,to):
    h=pb.head.copy(); q=(pb.tail-pb.head).rotation_difference(V(to)-h); pb.matrix=M.Translation(h)@q.to_matrix().to_4x4()@M.Translation(-h)@pb.matrix; upd()
def reach(rig,a,b,to,pole):
    A,B=rig.pose.bones[a],rig.pose.bones[b]; h=A.head.copy(); to=V(to); la,lb=A.length,B.length; d=to-h; D=min(d.length,(la+lb)*.998); d.normalize()
    x=(la*la-lb*lb+D*D)/(2*D); y=math.sqrt(max(la*la-x*x,0)); p=V(pole)-h; p=(p-d*p.dot(d)).normalized(); mid=h+d*x+p*y; aim(A,mid); aim(B,h+d*D)
def orient(pb,y,z):
    h=pb.head.copy(); y=V(y).normalized(); z=V(z); z=(z-y*z.dot(y)).normalized(); x=y.cross(z); m=M((x,y,z)).transposed().to_4x4(); pb.matrix=M.Translation(h)@m; upd()
def flex(rig,s,amount,spread=0,thumb=None):
    for f in('index','middle','ring','pinky','thumb'):
        for i in(1,2,3):
            pb=rig.pose.bones['%s%d.%s'%(f,i,s)]; pb.rotation_mode='QUATERNION'
            a=(amount[f] if isinstance(amount,dict) else amount)*(.7 if i==1 else 1); 
            if f=='thumb': a=(thumb if thumb is not None else a*.5)
            pb.rotation_quaternion=Q((1,0,0),-math.radians(a))
    upd()
def bench(rig):   # a worker leaning over a bench, hands busy
    b=rig.pose.bones
    for n,a in(('hips',4),('spine1',5),('spine2',6),('spine3',5),('neck',12),('head',14)): turn(b[n],(1,0,0),a)
    for s,k in(('L',1),('R',-1)):
        turn(b['clav.'+s],(1,0,0),6)
        reach(rig,'arm.'+s,'fore.'+s,(k*.16,-.46,1.07) if k>0 else (k*.13,-.40,1.03),(k*.7,.25,.7))
        orient(b['hand.'+s],(-k*.25,-.9,-.28),(k*.35,-.1,.9)); flex(rig,s,{'index':22,'middle':30,'ring':36,'pinky':40,'thumb':0},thumb=12)
        reach(rig,'leg.'+s,'shin.'+s,(k*.125,.10 if k>0 else .02,.095),(k*.25,-1,.5)); orient(b['foot.'+s],(k*.24,-.84,-.47),(0,0,1))
def seat(rig,seat_z=.47):   # him at the player: sitting, both hands on the controls, looking down at them
    b=rig.pose.bones; d=V((0,.0,seat_z+.115-b['hips'].head.z)); b['hips'].matrix=M.Translation(d)@b['hips'].matrix; upd()
    for n,a in(('hips',-4),('spine1',8),('spine2',8),('spine3',7),('neck',8),('head',12)): turn(b[n],(1,0,0),a)
    for s,k in(('L',1),('R',-1)):
        reach(rig,'arm.'+s,'fore.'+s,(k*.17,-.40,.875),(k*.75,.15,.55))
        orient(b['hand.'+s],(-k*.22,-.95,-.16),(k*.18,-.12,.97)); flex(rig,s,{'index':20,'middle':24,'ring':27,'pinky':30,'thumb':0},thumb=8)
        reach(rig,'leg.'+s,'shin.'+s,(k*.20,-.36 if k>0 else -.42,.095),(k*.32,-1.2,.9)); orient(b['foot.'+s],(k*.24,-.84,-.47),(0,0,1))
POSES={'bench':bench,'seat':seat}
def pose(rig,name,f0=1,f1=40):
    for pb in rig.pose.bones: pb.rotation_mode='QUATERNION'; pb.matrix_basis=M()
    upd(); S=bpy.context.scene; S.frame_set(f0)
    for pb in rig.pose.bones: pb.keyframe_insert('rotation_quaternion',frame=f0); pb.keyframe_insert('location',frame=f0)
    POSES[name](rig)
    for pb in rig.pose.bones: pb.keyframe_insert('rotation_quaternion',frame=f1); pb.keyframe_insert('location',frame=f1)
def shots(prefix,views,res=(900,1100),scale=1.95,z=.9,shade='MATCAP'):
    S=bpy.context.scene; S.render.engine='BLENDER_WORKBENCH'; S.render.resolution_x,S.render.resolution_y=res; S.display.shading.light=shade; S.display.shading.show_cavity=True
    S.display.shading.show_object_outline=False
    c=bpy.data.objects.get('_c') or bpy.data.objects.new('_c',bpy.data.cameras.new('_c')); 
    if c.name not in S.collection.objects: S.collection.objects.link(c)
    S.camera=c; c.data.type='ORTHO'; c.data.ortho_scale=scale
    for n,(ax,ez) in views.items():
        a=math.radians(ax); d=V((math.sin(a)*math.cos(ez),-math.cos(a)*math.cos(ez),math.sin(ez))); c.location=V((0,0,z))+d*5; c.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); S.render.filepath='%s_%s.png'%(prefix,n); bpy.ops.render.render(write_still=True)

# ---- clothes: a loose shell around the body, cut open, then dropped onto him as real cloth ----
def smooth(v,ed,n,f=.5,keep=None):
    v=v.astype('d'); c=np.bincount(ed.ravel(),minlength=len(v)).clip(1)[:,None]
    for _ in range(n):
        s=np.zeros_like(v); np.add.at(s,ed[:,0],v[ed[:,1]]); np.add.at(s,ed[:,1],v[ed[:,0]]); w=v+f*(s/c-v); v=w if keep is None else np.where(keep[:,None],v,w)
    return v
def edges(me):
    e=np.empty(len(me.edges)*2,'i'); me.edges.foreach_get('vertices',e); return e.reshape(-1,2)
def normals(me):
    n=np.empty(len(me.vertices)*3,'f'); me.vertex_normals.foreach_get('vector',n); return n.reshape(-1,3)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def shell(body,name,off,cuts,voxel=.011,pre=12,post=6):
    me=body.data.copy(); me.name=name; o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); o.vertex_groups.clear()
    v,n,ed=co(me),normals(me),edges(me); w=v+n*off(v,n)[:,None]; w=smooth(w,ed,pre); setco(me,w)
    r=o.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=voxel; r.use_smooth_shade=True; only(o); bpy.ops.object.modifier_apply(modifier='r'); me=o.data; setco(me,smooth(co(me),edges(me),post))
    bm=bmesh.new(); bm.from_mesh(me)
    for sel,p,no in cuts:   # everything on the arrow side of the plane goes
        g=[f for f in bm.faces if sel(f.calc_center_median())]; g+=list({e for f in g for e in f.edges})+list({x for f in g for x in f.verts}); bmesh.ops.bisect_plane(bm,geom=g,plane_co=p,plane_no=no,clear_outer=True,dist=1e-4)
    # keep the biggest piece
    seen,best=set(),[]
    for x in bm.verts:
        if x in seen: continue
        st,part=[x],[]; seen.add(x)
        while st:
            y=st.pop(); part.append(y)
            for e in y.link_edges:
                z=e.other_vert(y)
                if z not in seen: seen.add(z); st.append(z)
        if len(part)>len(best): best=part
    best=set(best); bmesh.ops.delete(bm,geom=[x for x in bm.verts if x not in best],context='VERTS')
    bmesh.ops.dissolve_degenerate(bm,dist=voxel*.12,edges=bm.edges); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]); bm.to_mesh(me); bm.free(); me.materials.clear()
    a=me.attributes.new('rest','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',co(me).ravel()); return o
def weigh(o,body,rig):
    from mathutils.kdtree import KDTree
    me=body.data; v=co(me); kd=KDTree(len(v)); [kd.insert(p,i) for i,p in enumerate(v)]; kd.balance(); names=[g.name for g in body.vertex_groups]; gs=[o.vertex_groups.new(name=n) for n in names]
    W=[{g.group:g.weight for g in x.groups} for x in me.vertices]
    for i,p in enumerate(co(o.data)):
        t={}; tot=0
        for _,j,d in kd.find_n(p,6):
            k=1/(d+.004); tot+=k
            for g,w in W[j].items(): t[g]=t.get(g,0)+w*k
        for g,w in t.items():
            if w/tot>.01: gs[g].add([i],w/tot,'REPLACE')
    m=o.modifiers.new('arm','ARMATURE'); m.object=rig
def group(o,name,w):
    g=o.vertex_groups.new(name=name)
    for i,x in enumerate(w):
        if x>.001: g.add([i],float(x),'REPLACE')
def cloth(o,grow=-.05,tight=0.,bend=.5,tension=15,mass=.3,quality=8,selfc=True,gap=.004,end=80,damp=5):
    m=o.modifiers.new('cloth','CLOTH'); s=m.settings; s.quality=quality; s.mass=mass; s.tension_stiffness=s.compression_stiffness=tension; s.shear_stiffness=tension*.4; s.bending_stiffness=bend; s.tension_damping=s.compression_damping=damp; s.bending_damping=.5
    s.vertex_group_mass='pin'; s.pin_stiffness=1; s.shrink_min=grow
    if 'tight' in o.vertex_groups: s.vertex_group_shrink='tight'; s.shrink_max=tight
    c=m.collision_settings; c.collision_quality=3; c.distance_min=gap; c.use_self_collision=selfc; c.self_distance_min=gap*.8; c.self_friction=5; c.friction=8; m.point_cache.frame_start=1; m.point_cache.frame_end=end
def solid(o,out=.004,fr=8):
    m=o.modifiers.new('hit','COLLISION'); o.collision.thickness_outer=out; o.collision.thickness_inner=.02; o.collision.cloth_friction=fr
def run(end):
    import time; S=bpy.context.scene; S.frame_start=1; S.frame_end=end; t=time.time()
    for f in range(1,end+1): S.frame_set(f)
    print('SIM %d frames %.0f s'%(end,time.time()-t))
def freeze(o):   # keep the draped shape as a plain mesh
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); n=bpy.data.objects.new(o.name+'_done',me); bpy.context.scene.collection.objects.link(n); n.matrix_world=o.matrix_world; o.hide_render=o.hide_viewport=True; return n

def hitbody(body,rig):   # what the cloth lies on: the same body without muscle detail
    h=body.copy(); h.data=body.data.copy(); h.name='HIT'; bpy.context.scene.collection.objects.link(h); v,ed=co(h.data),edges(h.data)
    keep=((abs(v[:,0])>.36)&(v[:,2]<1.0))|(v[:,2]<.12)|(v[:,2]>1.56); a=smooth(v,ed,60,.6,~keep); setco(h.data,a+normals(h.data)*.004*(~keep)[:,None]); h.hide_render=True; return h
# ---- start already in the pose: cut pattern = the A-pose shell (a bit longer in sleeves and legs), start shape = that shell carried into the pose ----
def weights(body):
    W=np.zeros((len(body.data.vertices),len(body.vertex_groups)),'f')
    for x in body.data.vertices:
        for g in x.groups: W[x.index,g.group]=g.weight
    return W/W.sum(1,keepdims=True).clip(1e-6)
def bones(body,rig): return np.array([rig.pose.bones[g.name].matrix@rig.data.bones[g.name].matrix_local.inverted() for g in body.vertex_groups],'d')
def carry(v,W,B):
    h=np.concatenate([v,np.ones((len(v),1))],1); return np.einsum('vb,bij,vj->vi',W,B[:,:3,:],h)
def near(v,body,W,k=8):
    from mathutils.kdtree import KDTree
    b=co(body.data); kd=KDTree(len(b)); [kd.insert(p,i) for i,p in enumerate(b)]; kd.balance(); out=np.zeros((len(v),W.shape[1]),'f')
    for i,p in enumerate(v):
        for _,j,d in kd.find_n(p,k): out[i]+=W[j]/(d+.004)
    return out/out.sum(1,keepdims=True)
def evenw(W,ed,n=12):   # soft joints, so elbows and knees fold instead of crease
    return smooth(W,ed,n)
def pattern(v,sleeve=1.05,leg=1.06,body=1.015,waist=.95,band=1.09):
    r=v.copy(); x,y,z=v[:,0],v[:,1],v[:,2]; s=np.sign(x); arm=ss(0,.05,abs(x)-(.19+(1.42-z)*.33))*(z>.7); a=np.array([.215,-.09,-.50]); a/=np.linalg.norm(a)
    t=((abs(x)-.20)*a[0]+(y-.05)*a[1]+(z-1.40)*a[2]).clip(0)*(sleeve-1)*arm; r+=np.stack([s*a[0]*t,a[1]*t,a[2]*t],1)
    r[:,2]-=(1-arm)*((1.40-z).clip(0,.55)*(body-1)+(.85-z).clip(0)*(leg-1)); w=1-(1-waist)*np.exp(-((z-band)/.025)**2)*(1-arm); r[:,0]*=w; r[:,1]=.02+(r[:,1]-.02)*w; return r
def fit(o,rest,start,pin):
    setco(o.data,start); o.shape_key_add(name='Basis'); k=o.shape_key_add(name='pattern'); k.data.foreach_set('co',np.asarray(rest,'f').ravel()); k.value=0; group(o,'pin',pin)
def still(name,v,me,out=.004,fr=8):
    m=me.copy(); setco(m,v); h=bpy.data.objects.new(name,m); bpy.context.scene.collection.objects.link(h); h.hide_render=True; solid(h,out,fr); return h
def drape(o,bend=5,tension=20,mass=.3,quality=6,gap=.005,end=45,selfc=True):
    cloth(o,0,0,bend,tension,mass,quality,selfc,gap,end); o.modifiers['cloth'].settings.rest_shape_key=o.data.shape_keys.key_blocks['pattern']; o.modifiers['cloth'].settings.air_damping=2
def looks(tag,views,hide=(),**k):
    for h in hide: h.hide_viewport=True
    shots(P_+'/tests/'+tag,views,**k)
import os; P_=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def setw(o,w,names):   # remember which bones move this piece
    o.vertex_groups.clear(); w=np.asarray(w); 
    for j,n in enumerate(names):
        k=np.where(w[:,j]>.02)[0]
        if len(k):
            g=o.vertex_groups.new(name=n)
            for i in k: g.add([int(i)],float(w[i,j]),'REPLACE')
def torso(b):   # fill the hollows of the seat and crotch, clothes hang straight over them
    b=b.copy(); x,y,z=abs(b[:,0]),b[:,1].copy(),b[:,2]
    for q in np.arange(.76,1.06,.01):
        k=(abs(z-q)<=.0051)&(x<.20)
        for s,op in((1,np.max),(-1,np.min)):
            h=k&(y*s>0)&(x<.085); r=k&(y*s>0)&(x>.055)&(x<.105)
            if h.any() and r.any(): t=op(y[r]); b[h,1]=np.where(s*(t-y[h])>0,t,y[h]) if s>0 else np.maximum(y[h],t-.002)
    return b

def clip(rig):   # standing, reading a clipboard and writing on it
    b=rig.pose.bones
    for n,a in(('hips',1),('spine1',2),('spine2',3),('spine3',3),('neck',10),('head',13)): turn(b[n],(1,0,0),a)
    turn(b['head'],(0,0,1),-6)
    reach(rig,'arm.L','fore.L',(.155,-.285,1.085),(.55,.35,.75)); orient(b['hand.L'],(-.62,-.74,.10),(.55,-.35,-.62)); flex(rig,'L',{'index':34,'middle':36,'ring':38,'pinky':40,'thumb':0},thumb=6)
    reach(rig,'arm.R','fore.R',(-.105,-.275,1.195),(-.62,.30,.80)); orient(b['hand.R'],(.42,-.80,-.42),(-.42,-.42,.80)); flex(rig,'R',{'index':34,'middle':42,'ring':48,'pinky':50,'thumb':0},thumb=22)
    for s,k,y,x in(('L',1,.09,.125),('R',-1,-.02,.150)): reach(rig,'leg.'+s,'shin.'+s,(k*x,y,.095),(k*.25,-1,.5)); orient(b['foot.'+s],(k*(.24 if k>0 else .42),-.84,-.47),(0,0,1))
POSES['clip']=clip

def stand(rig):   # at ease on both feet, arms a little away from the clothes. Everything that walks starts from this one
    b=rig.pose.bones; turn(b['neck'],(1,0,0),3)
    for s,k in(('L',1),('R',-1)):
        reach(rig,'arm.'+s,'fore.'+s,(k*.372,-.052,.905),(k*.75,.55,1.10)); orient(b['hand.'+s],(k*.20,-.20,-.96),(k*.93,-.30,.12)); flex(rig,s,{'index':13,'middle':18,'ring':22,'pinky':25,'thumb':0},thumb=7)
        reach(rig,'leg.'+s,'shin.'+s,(k*.142,.078,.095),(k*.22,-1,.5)); orient(b['foot.'+s],(k*.24,-.84,-.47),(0,0,1))
POSES['stand']=stand
