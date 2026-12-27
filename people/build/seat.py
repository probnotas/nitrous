# seat.py OUT PCT x,y,z pitch fovV aspect shiftx wallY[,wallY...] [bare]   Tries out his own point of view: hands, music player, table, wall. Never saves the room
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stage import *
A=sys.argv[sys.argv.index('--')+1:]; out,pct=A[0],int(A[1]); p=[float(v) for v in A[2].split(',')]; pitch,fov,asp,shx=map(float,A[3:7]); W=[float(v) for v in A[7].split(',')]
S=room(); KEEP=('SM_Desk','SM_Floor','SM_Wall','SM_Ceiling','SM_Baseboard')
for o in S.objects:
    if o.type=='MESH' and not o.name.startswith(KEEP): o.hide_render=True
    if o.type=='MESH' and o.name.startswith(('SM_Floor','SM_Wall','SM_Ceiling','SM_Baseboard')): b=[o.matrix_world@V(c) for c in o.bound_box]; print('WALLS:',o.name,[round(min(q[i] for q in b),2) for i in range(3)],[round(max(q[i] for q in b),2) for i in range(3)])
    if o.type=='LIGHT': print('LIGHTS:',o.name,o.data.type,round(o.data.energy,1),[round(v,2) for v in o.matrix_world.translation],getattr(o.data,'size',None),getattr(o.data,'size_y',None))
if 'bare' not in A:
    bring('player1',[((-.03,.52,0),0)],1)
    bpy.ops.mesh.primitive_cube_add(size=1,location=(-.03,-.05,.77+.04)); b=bpy.context.object; b.scale=(.45,.22,.066); bpy.ops.object.transform_apply(scale=True); m=b.modifiers.new('b','BEVEL'); m.width=.012; m.segments=5; b.data.materials.append(mat('box',(.80,.80,.80),.35)[0]); [setattr(f,'use_smooth',True) for f in b.data.polygons]
cd=bpy.data.cameras.new('seat'); c=bpy.data.objects.new('seat',cd); S.collection.objects.link(c); c.location=(p[0],-p[2],p[1]); a=math.radians(pitch); c.rotation_euler=V((0,-math.cos(a),math.sin(a))).to_track_quat('-Z','Z').to_euler(); cd.sensor_fit='VERTICAL'; cd.angle=math.radians(fov); cd.shift_x=shx; cd.clip_start=.02 if 'bare' in A else .25; S.camera=c
r=S.render; H=1080; r.resolution_x,r.resolution_y=int(H*asp),H; r.resolution_percentage=pct; r.use_border=False; S.cycles.samples=16; S.cycles.use_denoising=True
pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='METAL'; pr.get_devices(); [setattr(d,'use',d.type=='METAL') for d in pr.devices]; S.cycles.device='GPU'; r.image_settings.file_format='JPEG'
for w in W:
    if w<0:
        bpy.ops.mesh.primitive_plane_add(size=1,location=(-.1,w,2.06),rotation=(math.radians(90),0,0)); q=bpy.context.object; q.scale=(9.1,4.11,1); src=next(o for o in S.objects if o.name.startswith('SM_Wall')); q.data.materials.append(mat('wall',(.80,.80,.80),.6)[0]); q.visible_diffuse=True
    r.filepath=out+('_%g'%-w if w<0 else '')+'.jpg'; bpy.ops.render.render(write_still=True); print('RENDERED:',r.filepath)
    if w<0: q.hide_render=True
