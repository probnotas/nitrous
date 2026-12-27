# rigdump.py   Writes our skeleton's bones (standing with arms out, metres, Y up, facing +Z) to people/mocap/rig.npz
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import *
bpy.ops.wm.open_mainfile(filepath=P_+'/rig.blend'); rig=bpy.data.objects['RIG']; C=np.array([[1,0,0],[0,0,1],[0,-1,0]],'d')
n=[b.name for b in rig.data.bones]; par=[n.index(b.parent.name) if b.parent else -1 for b in rig.data.bones]; R=np.array([np.array(b.matrix_local)[:3,:3] for b in rig.data.bones],'d'); H=np.array([b.head_local[:] for b in rig.data.bones],'d'); T=np.array([b.tail_local[:] for b in rig.data.bones],'d')
np.savez(P_+'/mocap/rig.npz',names=n,par=par,R=C@R,H=H@C.T,T=T@C.T); print('RIG BONES:',len(n)); [print('BONE:',k,p,h.round(3),t.round(3)) for k,p,h,t in zip(n,par,H@C.T,T@C.T) if not any(q in k for q in('index','middle','ring','pinky'))]
