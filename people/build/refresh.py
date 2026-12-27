# refresh.py   New positions from him3.blend into the pieces that are already laid flat (flat.blend), so small changes of shape need no new packing
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from flat import *
D_=P_+'/him3'; bpy.ops.wm.open_mainfile(filepath=D_+'/flat.blend'); have={o.name:o for o in bpy.data.objects if o.type=='MESH'}; n=0
with bpy.data.libraries.load(D_+'/him3.blend') as (a,b): names=[q for q in a.objects if q in have]; b.objects=list(names)
for q,o in zip(names,b.objects):
    t=have[q]; assert o.type=='MESH' and len(o.data.vertices)==len(t.data.vertices),(q,len(o.data.vertices),len(t.data.vertices)); v=co(o.data).copy(); d=np.abs(v-co(t.data)).max(); setco(t.data,v); n+=1
    if d>1e-5: print('MOVED',q,'up to %.1f mm'%(1000*d))
    if len(o.data.polygons)==len(t.data.polygons):   # faces that were turned round
        g=lambda m:np.array([p.normal for p in m.polygons]); way=(g(o.data)*g(t.data)).sum(1).mean()
        if way<-.5: import bmesh; bm=bmesh.new(); bm.from_mesh(t.data); [f.normal_flip() for f in bm.faces]; bm.to_mesh(t.data); bm.free(); t.data.update(); print('TURNED',q)
assert n==len(have),(n,len(have)); [bpy.data.objects.remove(o) for o in list(b.objects)]; bpy.ops.wm.save_as_mainfile(filepath=D_+'/flat.blend'); print('SAVED',n,'pieces')
