# crewfilm.py   For the opening: which way every spot of the crew faces, with the seams, the weave and the wrinkles of their overalls. Same steps as bake.py up to the picture, but without the room, so it is quick.
# Run it as  ./run.sh crewfilm.py crew 2048 1 .62,3.3,.004,0 .8   (the numbers bake.py was given). Writes people/tex/crew_nor.npy. Then PY film3.py makes the files for the page
import os; HERE_=os.path.dirname(os.path.abspath(__file__)); t=open(HERE_+'/bake.py',encoding='utf8').read()
def sub(a,b):
    global t
    assert t.count(a)==1,(t.count(a),a); t=t.replace(a,b)
sub("S=room(); S.camera=bpy.data.objects['CAM_Photo_Match'];","bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.render.engine='CYCLES';")
sub("S.render.bake.view_from='ACTIVE_CAMERA';","S.render.bake.view_from='ABOVE_SURFACE';")
a=t.index("LOW=os.environ.get('LOWONLY')"); t=t[:a]+"""
S.cycles.device='CPU'; flat=lambda: (lambda px:(im.pixels.foreach_get(px),px.reshape(N,N,4)[::-1,:,:3].copy())[1])(np.empty(N*N*4,'f'))
S.cycles.samples=1; bpy.ops.object.bake(type='DIFFUSE',pass_filter={'COLOR'}); c=flat(); old=np.load(P+'/tex/%s_color.npy'%TAG).astype('f'); on=(c.sum(2)>0); print('SAME AS BEFORE %.2f%% of the picture is off, covered %.1f%% now and %.1f%% then'%(100*(np.abs(c-old).max(2)>.05).mean(),100*on.mean(),100*(old.sum(2)>0).mean()))
S.cycles.samples=SMP; bpy.ops.object.bake(type='NORMAL',normal_space='OBJECT'); np.save(P+'/tex/%s_nor.npy'%TAG,flat().astype('f2')); print('NORMALS %.0f s'%(time.time()-t))
"""
exec(compile(t,HERE_+'/bake.py','exec'),dict(__name__='__main__',__file__=HERE_+'/bake.py'))
