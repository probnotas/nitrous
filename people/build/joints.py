import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
bpy.ops.wm.open_mainfile(filepath=P_+'/rig.blend'); r=bpy.data.objects['RIG']
for b in r.data.bones:
    if not b.name.endswith('.R') and not any(k in b.name for k in('index','middle','ring','pinky')): print('BONE',b.name,[round(x,3) for x in b.head_local],[round(x,3) for x in b.tail_local],b.parent.name if b.parent else '')
b=bpy.data.objects['BODY']; v=co(b.data)
for z in np.arange(1.60,.70,-.05):
    k=(abs(v[:,2]-z)<.006)&(abs(v[:,0])<.20-.0*z); q=v[k]; print('TORSO z %.2f'%z,'x %.3f y %.3f..%.3f'%(abs(q[:,0]).max(),q[:,1].min(),q[:,1].max()))
