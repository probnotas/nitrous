import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stage import *
S=room(); dg=bpy.context.evaluated_depsgraph_get()
for o in S.objects:
    if o.type!='MESH': continue
    e=o.evaluated_get(dg); c=[o.matrix_world@V(p) for p in e.bound_box]; lo=[min(p[i] for p in c) for i in range(3)]; hi=[max(p[i] for p in c) for i in range(3)]
    if hi[0]<-.95 and lo[1]<2.6 and hi[2]>.3 and hi[0]-lo[0]<2.5: print('WHERE:',o.name,[round(v,2) for v in lo],[round(v,2) for v in hi])
