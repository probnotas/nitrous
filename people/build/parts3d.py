# parts3d.py   Finds every knob, jack and lever on the gear (three.js metres), so the crew's hands really land on them -> people/mocap/plan/parts.json
import bpy,os,json,numpy as np
P=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); bpy.ops.wm.open_mainfile(filepath=P+'/realistic-room/realistic-room.blend',use_scripts=False); out={}
def isles(o):
    n=len(o.data.vertices); e=np.empty(len(o.data.edges)*2,'i'); o.data.edges.foreach_get('vertices',e); e=e.reshape(-1,2); lab=np.arange(n)
    while True:
        m=np.minimum(lab[e[:,0]],lab[e[:,1]]); new=lab.copy(); np.minimum.at(new,e[:,0],m); np.minimum.at(new,e[:,1],m); new=new[new]
        if (new==lab).all(): return lab
        lab=new
for name in('SM_Synth_Knobs','SM_Mixer_Knobs','SM_Patch_Leads','SM_Press_Control_Box','SM_Synth_Panels','SM_Speaker_Right_Cabinet','SM_Speaker_Left_Cabinet','SM_Press_Tooling','SM_Press_Hand_Wheel','SM_Press_Columns','SM_Press_Pipes'):
    o=bpy.data.objects[name]; v=np.empty(len(o.data.vertices)*3,'f'); o.data.vertices.foreach_get('co',v); v=v.reshape(-1,3); m=np.array(o.matrix_world); v=v@m[:3,:3].T+m[:3,3]; v=np.stack([v[:,0],v[:,2],-v[:,1]],1); L=isles(o); r=[]
    for k in np.unique(L):
        q=v[L==k]
        if len(q)<6: continue
        c=(q.min(0)+q.max(0))/2; u,s,w=np.linalg.svd(q-q.mean(0),full_matrices=False); r.append(dict(c=c.round(4).tolist(),size=(q.max(0)-q.min(0)).round(3).tolist(),thin=w[2].round(3).tolist(),n=int(len(q))))
    out[name]=r; print('PARTS',name,len(r))
    for x in r[:14] if name not in('SM_Synth_Knobs','SM_Patch_Leads') else r[:4]: print('ISLE ',x)
json.dump(out,open(P+'/people/mocap/plan/parts.json','w'))
