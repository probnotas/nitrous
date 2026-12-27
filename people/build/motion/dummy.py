# dummy.py   A light copy of the body for quick checks of the movement: people/mocap/dummy.npz
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import *
bpy.ops.wm.open_mainfile(filepath=P_+'/rig.blend'); o=bpy.data.objects['BODY']; [o.modifiers.remove(m) for m in list(o.modifiers)]; o.data=o.data.copy(); only(o); m=o.modifiers.new('d','DECIMATE'); o.data.calc_loop_triangles(); m.ratio=3600/len(o.data.loop_triangles); bpy.ops.object.modifier_apply(modifier='d'); me=o.data; me.calc_loop_triangles()
T=np.empty(len(me.loop_triangles)*3,'i'); me.loop_triangles.foreach_get('vertices',T); W=weights(o); n=[g.name for g in o.vertex_groups]; rn=[str(x) for x in np.load(P_+'/mocap/rig.npz')['names']]; WW=np.zeros((len(W),len(rn)),'f'); WW[:,[rn.index(k) for k in n]]=W; v=co(me); np.savez(P_+'/mocap/dummy.npz',v=np.stack([v[:,0],v[:,2],-v[:,1]],1),t=T.reshape(-1,3),w=WW); print('DUMMY:',len(v),len(T)//3)
