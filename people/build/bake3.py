# bake3.py SIZE SAMPLES [name]   Lights him in the room. Writes him3/NAME_{lit,col,nor}.npy (linear light, plain colour, direction)
# DESK=1: he is put in the pose he plays in (mocap/desk.npz, from motion/desk.py) at the synth, with the table and the speakers as tall as on the site. Same body, second light picture: call it `desk`
# Made for a Mac with 8 GB, so run it with bake3.sh: that first builds a lean copy of the room with him in it (him3/lit.blend, no hoses, small pictures), then lights the picture in quarters,
# a fresh Blender for each few of them. Every quarter is kept in him3/parts/ as soon as it is done, so a run that was stopped goes on where it was
import sys,os,time,importlib.util; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from atlas import *; import stage
bpy.context.preferences.edit.use_global_undo=False
A=sys.argv[sys.argv.index('--')+1:]; N,SMP=int(A[0]),int(A[1]); NAME=A[2] if len(A)>2 else 'full'; D_=P_+'/'+os.environ.get('HIM','him3'); T0=time.time(); AT=tuple(float(q) for q in os.environ.get('AT','-.03,.52,0').split(','))   # HIM: which body. AT: where in the room it stands
ONLY=os.environ.get('ONLY'); DESK=bool(os.environ.get('DESK')); READY,LEAN=D_+'/ready.blend',D_+'/lit%s%s.blend'%('-desk' if DESK else '','-'+ONLY if ONLY else ''); PREP=SMP==0   # ONLY: just one piece again, laid into the pictures that are there
if PREP:
 S=stage.room(); S.camera=bpy.data.objects['CAM_Photo_Match']
 for i in bpy.data.images:
     if i.name.startswith('TX_Photo'): i.scale(i.size[0]//4,i.size[1]//4); i.pack()
 for o in [o for o in S.objects if o.type=='MESH' and any(k in o.name.lower() for k in('hose','cable','wire','patch','cord'))]: bpy.data.objects.remove(o)
 with bpy.data.libraries.load(D_+'/ready.blend') as (a,b): b.objects=[n for n in a.objects if DESK or n!='RIG']
 parts=[o for o in b.objects if o and o.type=='MESH']
 for o in parts: S.collection.objects.link(o); o.parent=None; o.modifiers.clear(); o.matrix_world=M.Translation(AT); o.hide_render=False
 UP=0.
 if DESK:
     import re; tall=open(os.path.dirname(P_)+'/site/src/tall.js').read(); UP,SPEAK=(float(re.search(k+r' = ([\d.]+)',tall)[1]) for k in('TABLE','SPEAKERS')); K=M(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))   # K: from three.js to Blender
     for o in [o for o in S.objects if o.type=='MESH' and ('Desk' in o.name or 'Speaker' in o.name)]:
         by,foot,top=(UP,.37,.71) if 'Desk' in o.name else (SPEAK,.02,.75); o.data=o.data.copy(); W=np.array(o.matrix_world); v=co(o.data).astype('d')@W[:3,:3].T+W[:3,3]; v[:,2]+=by*np.clip((v[:,2]-foot)/(top-foot),0,1); setco(o.data,(v-W[:3,3])@np.linalg.inv(W[:3,:3]).T); print('RAISED',o.name,'to %.3f'%v[:,2].max())
     rig=next(o for o in b.objects if o and o.type=='ARMATURE'); S.collection.objects.link(rig); rig.matrix_world=M(); rig.hide_set(False); rig.hide_viewport=False; S.frame_set(40); only(rig); bpy.ops.object.mode_set(mode='POSE'); bpy.ops.pose.select_all(action='SELECT'); bpy.ops.pose.armature_apply(selected=False); bpy.ops.object.mode_set(mode='OBJECT'); rig.animation_data_clear()
     for q in rig.pose.bones: q.rotation_mode='QUATERNION'; q.matrix_basis=M()
     upd(); z=np.load(P_+'/mocap/desk.npz'); BODY='hips spine1 spine2 spine3 neck head clav.L arm.L fore.L hand.L clav.R arm.R fore.R hand.R leg.L shin.L foot.L toe.L leg.R shin.R foot.R toe.R'.split()
     for n,R in zip(BODY,z['R']): q=rig.pose.bones[n]; h=K@V(z['hip']) if n=='hips' else q.head.copy(); q.matrix=M.Translation(h)@K@M(R.tolist()).to_4x4(); upd()
     for s_,k,x,y_ in(('L',1,.14,.12),('R',-1,-.142,.125)): e=rig.pose.bones['fore.'+s_].head.copy(); reach(rig,'arm.'+s_,'fore.'+s_,(x,y_,.874+UP),e); orient(rig.pose.bones['hand.'+s_],(-k*.22,-.95,-.16),(k*.18,-.12,.97)); flex(rig,s_,{'index':22,'middle':26,'ring':29,'pinky':32,'thumb':0},thumb=17)
     print('POSED hips',[round(q,3) for q in rig.pose.bones['hips'].head],'hands',[[round(q,3) for q in rig.pose.bones[n].head] for n in('hand.L','hand.R')],'feet',[[round(q,3) for q in rig.pose.bones[n].head] for n in('foot.L','foot.R')])
     # what lies hidden under the cloth would come through it when he bends forward, and shade it: the top of the trousers, the shirt and the locks under the neck of the mask
     from mathutils.bvhtree import BVHTree
     def leave(o,gone): bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); f=[f for f in bm.faces if all(gone[q.index] for q in f.verts)]; bmesh.ops.delete(bm,geom=f,context='FACES'); bm.to_mesh(o.data); bm.free(); print('LEFT OUT',o.name,len(f),'faces')
     o=next(q for q in parts if q.name=='trousers'); leave(o,co(o.data)[:,2]>.925); o=next(q for q in parts if q.name=='shirt'); print('SHIRT from',co(o.data).min(0).round(2),'to',co(o.data).max(0).round(2)); leave(o,co(o.data)[:,2]<1.36); g=np.arange(28)+.5; z_=1-2*g/28; way=np.stack([np.sqrt(1-z_*z_)*np.cos(g*2.399963),np.sqrt(1-z_*z_)*np.sin(g*2.399963),z_],1); cover=[]
     for q in parts:
         if q.name in('mask','jacket'): q.data.calc_loop_triangles(); t=np.empty(len(q.data.loop_triangles)*3,'i'); q.data.loop_triangles.foreach_get('vertices',t); cover.append(BVHTree.FromPolygons([tuple(p_) for p_ in co(q.data).tolist()],t.reshape(-1,3).tolist()))
     for o in [q for q in parts if q.name.startswith('lock')]: v=co(o.data); leave(o,np.array([sum(all(c.ray_cast(V(p_),V(w),.6)[0] is None for c in cover) for w in way)<2 for p_ in v]))
     from soft import soften   # the jacket holds on to the bones as it does on the site
     o=next(q for q in parts if q.name=='jacket'); names=[g.name for g in o.vertex_groups]; names+=[k for k in('hips','spine1','spine2','spine3') if k not in names]; x=co(o.data).astype('d'); H=np.zeros((len(x),len(names)),'f')
     for q in o.data.vertices:
         for g in q.groups: H[q.index,g.group]=g.weight
     H=soften(x[:,2],H/np.maximum(H.sum(1,keepdims=True),1e-9),names); y=np.concatenate([x,np.ones((len(x),1))],1); setco(o.data,sum(H[:,i:i+1]*(y@np.array(rig.pose.bones[n].matrix@rig.data.bones[n].matrix_local.inverted())[:3].T) for i,n in enumerate(names)))
     for o in parts: o.matrix_world=M(); m=o.modifiers.new('arm','ARMATURE') if o.name!='jacket' else None; m and (setattr(m,'object',rig),only(o),bpy.ops.object.modifier_apply(modifier='arm'))
 [bpy.data.objects.remove(o) for o in b.objects if o and o not in parts]
 sp=importlib.util.spec_from_file_location('synth_stage',os.path.dirname(P_)+'/synth/build/stage.py'); sy=importlib.util.module_from_spec(sp); sp.loader.exec_module(sy); e,got=sy.synth(S,(sy.AT[0],sy.AT[1],sy.AT[2]+UP))   # his synth stands there too, so it shades his hands
 for o in got:
     for s in o.material_slots:
         if not s.material or not s.material.node_tree: continue
         for n in s.material.node_tree.nodes:
             if n.type=='BSDF_PRINCIPLED': i=n.inputs['Emission Strength']; [s.material.node_tree.links.remove(l) for l in list(i.links)]; i.default_value=0
             if n.type=='EMISSION': i=n.inputs['Strength']; [s.material.node_tree.links.remove(l) for l in list(i.links)]; i.default_value=0
 if ONLY: o=next(q for q in parts if q.name==ONLY); only(o)
 else: only(parts[0]); [o.select_set(True) for o in parts]; bpy.context.view_layer.objects.active=parts[0]; bpy.ops.object.join(); o=parts[0]
 for i in bpy.data.images: i.use_half_precision=True
 for q in list(bpy.data.objects):
     if q.type=='MESH' and q.hide_render: bpy.data.objects.remove(q)   # what no light falls on
 o.name='HIM'; bpy.data.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=LEAN,compress=False); print('PREPARED %.0f s, %d meshes'%(time.time()-T0,len([q for q in S.objects if q.type=='MESH']))); sys.exit()
bpy.ops.wm.open_mainfile(filepath=LEAN,use_scripts=False); S=bpy.context.scene; o=bpy.data.objects['HIM']; me=o.data; me.uv_layers['bake'].active_render=True; uv=getuv(me,'bake').copy(); me.uv_layers.new(name='part'); me.uv_layers.active=me.uv_layers['part']
H=N//2; E=8; T=H+2*E   # a quarter, with a few dots of its neighbours round it
im=bpy.data.images.new('baked',T,T,float_buffer=True); im.colorspace_settings.name='Linear Rec.709'
for m in {m for m in me.materials if m}: n=m.node_tree.nodes.new('ShaderNodeTexImage'); n.image=im; m.node_tree.nodes.active=n
pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='METAL'; pr.get_devices(); [setattr(d,'use',d.type=='METAL') for d in pr.devices]; S.cycles.device='GPU'
C=S.cycles; C.use_adaptive_sampling=False; C.use_denoising=False; B=S.render.bake; B.use_selected_to_active=False; B.margin=4; B.margin_type='EXTEND'; B.view_from='ACTIVE_CAMERA'; B.use_clear=True; only(o); me.calc_loop_triangles(); print('READY %.0f s, %d triangles, bounces %d, room %d'%(time.time()-T0,len(me.loop_triangles),C.max_bounces,len([q for q in S.objects if q.type=='MESH'])),flush=True)
PD=D_+'/parts'; os.makedirs(PD,exist_ok=True); BORN=os.path.getmtime(READY); LEFT=int(os.environ.get('PARTS','4'))   # so many quarters before it hands over to a fresh one
def shoot(k,samples,seed=0,**how):
    global LEFT
    out=np.zeros((N,N,3),'f2')
    for q in range(4):
        i,j=q%2,q//2; f='%s/%s%s_%s_%d_%d_%d.npy'%(PD,NAME,'_'+ONLY if ONLY else '',k,N,seed,q)
        if os.path.exists(f) and os.path.getmtime(f)>BORN and not ONLY: a=np.load(f)
        else:
            if LEFT<=0: print('MORE to do, %.0f s'%(time.time()-T0)); sys.exit()
            LEFT-=1; setuv(me,'part',(uv*N-np.array([i*H-E,j*H-E]))/T); C.samples=samples; C.seed=seed*4+q; bpy.ops.object.bake(**how); px=np.empty(T*T*4,'f'); im.pixels.foreach_get(px); a=px.reshape(T,T,4)[E:E+H,E:E+H,:3].astype('f2'); np.save(f+'.tmp.npy',a); os.replace(f+'.tmp.npy',f); print('BAKED',k,'pass %d quarter %d, %.0f s'%(seed+1,q+1,time.time()-T0),flush=True); time.sleep(2)   # a moment for the rest of the Mac
        out[j*H:(j+1)*H,i*H:(i+1)*H]=a
    return out
here=None
def save(k,px):
    global here
    f='%s/%s_%s.npy'%(D_,NAME,k)
    if ONLY: here=(np.abs(px).sum(2)>0) if here is None else here; old=np.load(f); old[here]=px[here]; px=old; print('PIECE',ONLY,'%.2f%% of the picture, mean %.2f'%(100*here.mean(),px[here].mean()))
    np.save(f,px); print('SAVED',k,'%.0f s'%(time.time()-T0),flush=True)
save('nor',shoot('nor',4,type='NORMAL',normal_space='OBJECT')); old=D_+'/full_col.npy'
if DESK and os.path.exists(old) and len(np.load(old,mmap_mode='r'))==N: save('col',np.load(old))   # the paint is the same in every pose
else: save('col',shoot('col',4,type='DIFFUSE',pass_filter={'COLOR'}))
two=[shoot('lit',max(1,SMP//2),p,type='COMBINED').astype('f') for p in(0,1)]; on=two[0].sum(2)>0; d=(two[0]-two[1])[on]; print('GRAIN DONE %.1f%% of the light, before cleaning'%(100*np.sqrt((d**2).mean())/2/two[0][on].mean())); save('lit',((two[0]+two[1])/2).astype('f2'))
