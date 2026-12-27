# clean3.py NAME   Takes the grain out of the light, guided by the clean paint and the shape. Writes him3/NAME_clean.npy (linear)
import bpy,sys,os,numpy as np,time
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'+os.environ.get('HIM','him3')+'/'; tag=sys.argv[-1]; t0=time.time(); lit=np.load(P+tag+'_lit.npy').astype('f'); N=lit.shape[0]; col=np.load(P+tag+'_col.npy').astype('f'); nor=np.load(P+tag+'_nor.npy').astype('f')*2-1; k=np.load(P+'ink.npz'); C=k['C'].astype('f'); hit=k['hit']
if C.shape[0]!=N: s=C.shape[0]//N; C=C[:N*s,:N*s].reshape(N,s,N,s,3).mean((1,3)); hit=hit[::s,::s]
al=np.where((hit>0)[...,None],C,col)
# where on the picture the jacket and the trousers are, for finish3.py
if os.path.exists(P+'flat.blend'):
    with bpy.data.libraries.load(P+'flat.blend') as (x,y): y.objects=[n for n in x.objects if n!='RIG']
    T=[]
    for o in y.objects:
        if not o or o.type!='MESH' or o.get('ink') not in('jacket','trousers'): continue
        me=o.data; me.calc_loop_triangles(); l=np.empty(len(me.loop_triangles)*3,'i'); me.loop_triangles.foreach_get('loops',l); u=np.empty(len(me.loops)*2,'f'); me.uv_layers['bake'].data.foreach_get('uv',u); T.append(u.reshape(-1,2)[l].reshape(-1,3,2))
    np.save(P+'cloth.npy',np.concatenate(T).astype('f')); print('CLOTH',sum(len(t) for t in T),'triangles')
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
def im(n,a): i=bpy.data.images.new(n,N,N,float_buffer=True); i.colorspace_settings.name='Linear Rec.709' if n=='b' else 'Non-Color'; i.pixels.foreach_set(np.dstack([a,np.ones((N,N),'f')]).astype('f').ravel()); i.update(); return i
g=bpy.data.node_groups.new('c','CompositorNodeTree'); S.compositing_node_group=g; g.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor'); d=g.nodes.new('CompositorNodeDenoise'); o=g.nodes.new('NodeGroupOutput'); print('SOCKETS',[(s.name,s.type,getattr(s,'default_value',None) if s.type in('MENU','BOOLEAN') else '') for s in d.inputs])
for n,a,s in(('b',lit,'Image'),('a',al,'Albedo'),('n',nor,'Normal')): i=g.nodes.new('CompositorNodeImage'); i.image=im(n,a); g.links.new(i.outputs[0],d.inputs[s])
for s,v in(('HDR',True),('Prefilter','None'),('Quality','High')):
    try: d.inputs[s].default_value=v
    except Exception as e: print('NOTE',s,e)
g.links.new(d.outputs[0],o.inputs[0]); c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); S.collection.objects.link(c); S.camera=c; S.render.engine='BLENDER_WORKBENCH'; S.render.resolution_x=S.render.resolution_y=N; S.render.use_compositing=True; S.view_settings.view_transform='Standard'; S.render.image_settings.file_format='OPEN_EXR'; S.render.image_settings.color_depth='16'; S.render.filepath=P+tag+'_clean.exr'; bpy.ops.render.render(write_still=True)
i=bpy.data.images.load(P+tag+'_clean.exr'); i.colorspace_settings.name='Linear Rec.709'; q=np.empty(N*N*4,'f'); i.pixels.foreach_get(q); q=q.reshape(N,N,4)[...,:3]; np.save(P+tag+'_clean.npy',q.astype('f2')); print('CLEANED',tag,'%.0f s, mean %.3f before, %.3f after'%(time.time()-t0,lit[hit>0].mean(),q[hit>0].mean()))
