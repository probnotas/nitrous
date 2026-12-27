# number.py   Gives the parts of the finished, already lit gear (gear.blend) the numbers they have in gear.py, and writes spots.json again. For when only the numbers have changed: nothing has to be lit again.
# Finds the parts by building everything once more and comparing spots, like cut.py. Afterwards: export.py and pack.py
import os, sys, re, json; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import numpy as np
src = open(HERE + '/gear.py').read().split('# ---------------------------------------------------------------- one piece')[0]; __file__ = HERE + '/gear.py'; exec(compile(src, 'gear.py', 'exec'))
from mathutils import kdtree
UP = float(re.search(r'TABLE = ([\d.]+)', open(ROOT + '/site/src/tall.js').read())[1]); lift = lambda z: z + UP * min(max(z / .60, 0), 1)
bpy.context.view_layer.update(); all_ = []
for o in PARTS:
    a = o.data.attributes['id'].data
    for v in o.data.vertices: p = o.matrix_world @ v.co; all_.append(((p.x, p.y, lift(p.z)), a[v.index].value))
tree = kdtree.KDTree(len(all_)); [tree.insert(p, i) for i, (p, _) in enumerate(all_)]; tree.balance()
with bpy.data.libraries.load(ROOT + '/gear/gear.blend') as (a, b): b.objects = ['GEAR']
G = b.objects[0]; me = G.data; at_ = me.attributes['id'].data; n = {}; lost = 0; odd = 0
for v in me.vertices:
    near = [(d, all_[i][1]) for _, i, d in tree.find_range(v.co, 2e-5)]
    if not near: lost += 1; continue
    ids = {int(k) for _, k in near}; odd += len(ids) > 1; k = max(ids); at_[v.index].value = k; n[k] = n.get(k, 0) + 1
print('NUMBERED %d points, %d not found, %d at a spot that two parts share: %s' % (len(me.vertices), lost, odd, dict(sorted(n.items()))))
for o in list(bpy.data.objects):
    if o != G: bpy.data.objects.remove(o)
if G.name not in bpy.context.scene.collection.objects: bpy.context.scene.collection.objects.link(G)
for v in SPOT.values(): v[0].z = lift(v[0].z)
t3 = lambda v: [round(v.x, 5), round(v.z, 5), round(-v.y, 5)]; json.dump({k: [t3(q) for q in v] for k, v in SPOT.items()}, open(ROOT + '/gear/spots.json', 'w'), indent=0)
bpy.data.orphans_purge(do_recursive=True); new = ROOT + '/gear/numbered.blend'; bpy.ops.wm.save_as_mainfile(filepath=new, compress=True); os.replace(new, ROOT + '/gear/gear.blend'); print('SAVED gear.blend and spots.json')
