# front.py OUT PCT x,y,z tx,ty,tz fovV aspect shiftx [bare]   Tries out the music camera: him, the table and the wall. Never saves the room
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stage import *
A=sys.argv[sys.argv.index('--')+1:]; out,pct=A[0],int(A[1]); p=[float(v) for v in A[2].split(',')]; t=[float(v) for v in A[3].split(',')]; fov,asp,shx=float(A[4]),float(A[5]),float(A[6])
S=room(); KEEP=('SM_Desk','SM_Floor','SM_Wall','SM_Ceiling','SM_Baseboard')
for o in S.objects:
    if o.type=='MESH' and not o.name.startswith(KEEP): o.hide_render=True
if 'bare' not in A:
    bring('player1',[((-.03,.52,0),0)],1)
    bpy.ops.mesh.primitive_cube_add(size=1,location=(-.03,.12,.77+.038)); b=bpy.context.object; b.scale=(.45,.22,.066); bpy.ops.object.transform_apply(scale=True); m=b.modifiers.new('b','BEVEL'); m.width=.012; m.segments=5; b.data.materials.append(mat('box',(.80,.80,.80),.35)[0]); [setattr(f,'use_smooth',True) for f in b.data.polygons]
B=lambda v:V((v[0],-v[2],v[1])); cd=bpy.data.cameras.new('front'); c=bpy.data.objects.new('front',cd); S.collection.objects.link(c); c.location=B(p); c.rotation_euler=(B(t)-B(p)).to_track_quat('-Z','Y').to_euler(); cd.sensor_fit='VERTICAL'; cd.angle=math.radians(fov); cd.shift_x=shx; cd.clip_start=.02; S.camera=c
r=S.render; H=1080; r.resolution_x,r.resolution_y=int(H*asp),H; r.resolution_percentage=pct; r.use_border=False; S.cycles.samples=20; S.cycles.use_denoising=True
pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='METAL'; pr.get_devices(); [setattr(d,'use',d.type=='METAL') for d in pr.devices]; S.cycles.device='GPU'
r.image_settings.file_format='JPEG'; r.filepath=out; bpy.ops.render.render(write_still=True); print('RENDERED:',out)
