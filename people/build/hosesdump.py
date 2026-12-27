# hosesdump.py OUT   Where the floor hoses and cables run, as points along their middle line with their height. Read-only
import sys,os,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stage import *
out=sys.argv[sys.argv.index('--')+1]; S=room(); dg=bpy.context.evaluated_depsgraph_get(); R={}
for o in S.objects:
    if o.type!='MESH' or not o.name.startswith(('SM_Hose','SM_Cable_Floor','SM_Cable_Speaker')): continue
    me=o.evaluated_get(dg).to_mesh(); V_=co(me)@np.array(o.matrix_world)[:3,:3].T+np.array(o.matrix_world)[:3,3]; g=.05; k=np.unique(np.round(V_[:,:2]/g).astype(int),axis=0,return_inverse=True); idx=k[1].ravel(); P=[]
    for c in range(len(k[0])): m=idx==c; P.append([float(V_[m,0].mean()),float(V_[m,1].mean()),float(V_[m,2].max())])
    R[o.name]=P; print('HOSE:',o.name,len(P),'highest %.3f'%max(p[2] for p in P),'usual %.3f'%np.median([p[2] for p in P]))
json.dump(R,open(out,'w'))
