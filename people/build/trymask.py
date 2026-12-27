# trymask.py OUT SIZE   Paints the mask on the standing head and photographs it
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from atlas import *; import mask
A=sys.argv[sys.argv.index('--')+1:]; OUT,N=A[0],int(A[1]); bpy.ops.wm.open_mainfile(filepath=P_+'/rig.blend'); body=bpy.data.objects['BODY']; body.modifiers.clear(); m=mask.build(body); objs=[]
def cut(F,n): b=F[:,1]-ink.BAND(F[:,2]); return np.where(b<0,0,np.where((abs(F[:,0])<.0012)|False,1,1)+(F[:,0]>0)*((F[:,2]<1.79)&(F[:,1]>.0)))
for o,k in((m['shell'],'shell'),(m['plate'],'plate'),(m['face'],'face'),(m['balls'],'ball'),(m['rims'][0],'rim'),(m['rims'][1],'rim')):
    only(o); [bpy.ops.object.modifier_apply(modifier=q.name) for q in list(o.modifiers)]; restof(o) if False else mask.restof(o); o['ink']=k; [setattr(q,'use_smooth',True) for q in o.data.polygons]; flatten(o,cut if k=='shell' else (lambda F,n:np.zeros(len(F)))); objs.append(o)
pack(objs,{'shell':1,'plate':1.15,'rim':1.1,'face':.9}); C,H,R,M,hit=paint(objs,N); big=lowpass(H,hit,2.2*N/2048); mt=cloth(C,H,R,M,hit,big)
for o in objs:
    if o['ink'] in('shell',): only(o); s=o.modifiers.new('s','SUBSURF'); s.levels=1; bpy.ops.object.modifier_apply(modifier='s')
    lift(o,big); o.data.materials.clear(); o.data.materials.append(mt)
bpy.data.objects.remove(body); print('USED %.0f%%'%(100*(hit==2).mean())); bpy.ops.wm.save_as_mainfile(filepath=P_+'/tests/trymask.blend')
studio({'a':((.0,-1.05,1.62),(0,-.02,1.645),18),'b':((.62,-.80,1.66),(0,-.015,1.64),18.5),'c':((.42,.95,1.78),(0,-.0,1.64),18),'e':((.0372,-.60,1.690),(.0372,-.10,1.682),9)},OUT)
