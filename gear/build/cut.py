# cut.py   Takes what is OFF in plan.py out of the finished, already lit gear (gear.blend), so nothing has to be lit again. Finds it by building it once more and comparing spots
import os, sys, re; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import numpy as np
src = open(HERE + '/gear.py').read().split('# ---------------------------------------------------------------- one piece')[0]; __file__ = HERE + '/gear.py'; exec(compile(src, 'gear.py', 'exec'))
from mathutils import kdtree; import bmesh
UP = float(re.search(r'TABLE = ([\d.]+)', open(ROOT + '/site/src/tall.js').read())[1]); lift = lambda z: z + UP * min(max(z / .60, 0), 1)
bpy.context.view_layer.update(); W = [(o, k) for k in GROUP for o in GROUP[k]]; n = sum(len(o.data.vertices) for o, k in W if k in OFF); tree = kdtree.KDTree(n); i = 0
for o, k in W:
    if k in OFF:
        for v in o.data.vertices: p = o.matrix_world @ v.co; tree.insert((p.x, p.y, lift(p.z)), i); i += 1
tree.balance()
with bpy.data.libraries.load(ROOT + '/gear/gear-with-mic-and-headphones.blend') as (a, b): b.objects = ['GEAR']
G = b.objects[0]; b = bmesh.new(); b.from_mesh(G.data); f0 = len(b.faces); gone = {v for v in b.verts if tree.find(v.co)[2] < 2e-5}; half = [f for f in b.faces if 0 < sum(v in gone for v in f.verts) < len(f.verts)]
bmesh.ops.delete(b, geom=list(gone), context='VERTS'); b.to_mesh(G.data); G.data.update(); c = [v.co for v in G.data.vertices]
print('CUT %d of %d faces, %d vertices, half caught %d; now x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f' % (f0 - len(b.faces), f0, len(gone), len(half), min(v.x for v in c), max(v.x for v in c), min(v.y for v in c), max(v.y for v in c), min(v.z for v in c), max(v.z for v in c)))
for o in list(bpy.data.objects):
    if o != G: bpy.data.objects.remove(o)
bpy.context.scene.collection.objects.link(G); bpy.data.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=ROOT + '/gear/gear.blend', compress=True); print('SAVED gear.blend')
