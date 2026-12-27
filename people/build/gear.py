# gear.py   Lists every thing in the room with its size, in three.js metres (x right, y up, z to the wide camera)
import bpy,os,json,numpy as np
P=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); bpy.ops.wm.open_mainfile(filepath=P+'/realistic-room/realistic-room.blend',use_scripts=False); out={}
for o in bpy.data.objects:
    if o.type!='MESH': continue
    v=np.empty(len(o.data.vertices)*3,'f'); o.data.vertices.foreach_get('co',v); v=v.reshape(-1,3); m=np.array(o.matrix_world); v=v@m[:3,:3].T+m[:3,3]; v=np.stack([v[:,0],v[:,2],-v[:,1]],1); out[o.name]=[v.min(0).round(3).tolist(),v.max(0).round(3).tolist()]
json.dump(out,open(P+'/people/mocap/plan/gear.json','w'),indent=0)
for k,(a,b) in sorted(out.items(),key=lambda q:q[1][0][2]): print('THING %-34s x %6.2f..%5.2f  y %5.2f..%4.2f  z %6.2f..%5.2f'%(k[:34],a[0],b[0],a[1],b[1],a[2],b[2]))
