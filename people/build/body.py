# Takes the free CC0 body (Blender Studio human base meshes 1.4.1) and saves it alone, 1.80 m tall, feet on the ground, facing -Y
import bpy,sys,numpy as np
src,out=sys.argv[sys.argv.index('--')+1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(src) as (a,b): b.objects=[n for n in a.objects if n in('GEO-body_male_realistic','GEO-body_male_realistic.eye.L','GEO-body_male_realistic.eye.R')]
for o in b.objects: bpy.context.scene.collection.objects.link(o)
body=bpy.data.objects['GEO-body_male_realistic']; bpy.context.view_layer.update()
m=body.modifiers['Multires']; print('LEVELS',m.total_levels); m.levels=min(1,m.total_levels)
dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(body.evaluated_get(dg)); me.transform(body.matrix_world)
v=np.empty(len(me.vertices)*3,'f'); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); lo,hi=v.min(0),v.max(0); s=1.8/(hi[2]-lo[2])
v=(v-[(lo[0]+hi[0])/2,(lo[1]+hi[1])/2,lo[2]])*s; me.vertices.foreach_set('co',v.ravel().astype('f')); me.update()
o=bpy.data.objects.new('BODY',me); bpy.context.scene.collection.objects.link(o)
for x in list(b.objects): bpy.data.objects.remove(x)
print('VERTS',len(me.vertices),v.min(0).round(3),v.max(0).round(3))
R=v[v[:,0]>0]
for z in np.arange(.04,1.8,.06):
    q=R[abs(R[:,2]-z)<.012]
    if len(q): 
        xs=np.sort(q[:,0]); g=np.where(np.diff(xs)>.02)[0]; parts=np.split(xs,g+1)
        print('Z %.2f'%z,' | '.join('x %.3f..%.3f y %.3f..%.3f'%(p[0],p[-1],q[(q[:,0]>=p[0])&(q[:,0]<=p[-1]),1].min(),q[(q[:,0]>=p[0])&(q[:,0]<=p[-1]),1].max()) for p in parts))
bpy.ops.wm.save_as_mainfile(filepath=out)
S=bpy.context.scene; S.render.engine='BLENDER_WORKBENCH'; S.render.resolution_x=S.render.resolution_y=1000; S.display.shading.light='MATCAP'
c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); S.collection.objects.link(c); S.camera=c; c.data.type='ORTHO'; c.data.ortho_scale=1.9
for n,p,r in(('front',(0,-4,.9),(1.5708,0,0)),('side',(4,0,.9),(1.5708,0,1.5708))):
    c.location=p; c.rotation_euler=r; S.render.filepath=out.replace('body.blend','tests/body_%s.png'%n); bpy.ops.render.render(write_still=True)
