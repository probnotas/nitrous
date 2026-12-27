# turn.py TAG x,y OUT [head]   Looks at one person from the front, the side and the back, standing in the room. Never saves anything
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stage import *
A=sys.argv[sys.argv.index('--')+1:]; tag=A[0]; x,y=map(float,A[1].split(',')); out=A[2]; close='head' in A
S=room(); got=bring(tag,[((x,y,.0),0)],1); B=bounds=[o for o in got if o.type=='MESH']; hi=max((o.matrix_world@V(c)).z for o in B for c in o.bound_box); lo=min((o.matrix_world@V(c)).z for o in B for c in o.bound_box); print('HEIGHT:',tag,round(lo,3),round(hi,3),'PARTS',sorted({o['mat'] for o in B}))
pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='METAL'; pr.get_devices(); [setattr(d,'use',d.type=='METAL') for d in pr.devices]; S.cycles.device='GPU'; S.cycles.samples=24; S.cycles.use_denoising=True; S.render.use_persistent_data=True
S.render.resolution_x,S.render.resolution_y=(420,760) if not close else (560,560); S.render.resolution_percentage=100; S.render.use_border=False; S.render.image_settings.file_format='PNG'
for i,(dx,dy) in enumerate(((.35,-3.),(3.,-.2),(-.9,2.9))):
    k=.42 if close else 1; c=bpy.data.objects.new('c%d'%i,bpy.data.cameras.new('c%d'%i)); S.collection.objects.link(c); t=V((x,y,1.55 if close else .92)); c.location=t+V((dx*k,dy*k,.28*k)); c.rotation_euler=(t-c.location).to_track_quat('-Z','Y').to_euler(); c.data.sensor_fit='VERTICAL'; c.data.angle=math.radians(24 if close else 36); S.camera=c; S.render.filepath='%s_%d.png'%(out,i); bpy.ops.render.render(write_still=True); print('RENDERED:',i)
