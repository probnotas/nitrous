# set.py: the gear on its table in the white room, with the synth, as tall as on the site. Opens the room and copies, saves none of them
import sys, os, re, importlib.util; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sp = importlib.util.spec_from_file_location('stage', os.path.dirname(os.path.dirname(HERE)) + '/synth/build/stage.py'); stage = importlib.util.module_from_spec(sp); sp.loader.exec_module(stage); from mathutils import Vector as V, Matrix as M; import bpy, json, time, numpy as np
ROOT = stage.ROOT; UP = float(re.search(r'TABLE = ([\d.]+)', open(ROOT + '/site/src/tall.js').read())[1]); ARG = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def setup(gear=True, synth=True, him=False):
    S = stage.room()
    for o in [o for o in S.objects if o.type == 'MESH' and 'Desk' in o.name]:   # the table, raised the way the site and the bake of his body raise it
        o.data = o.data.copy(); m = o.matrix_world; i = m.inverted()
        for v in o.data.vertices: p = m @ v.co; p.z += UP * min(max((p.z - .37) / .34, 0), 1); v.co = i @ p
    for o in list(bpy.data.objects):
        if o.type == 'MESH' and o.hide_render: bpy.data.objects.remove(o)
    got = stage.synth(S, (stage.AT[0], stage.AT[1], stage.AT[2] + UP))[1] if synth else []
    G = None
    if gear:
        with bpy.data.libraries.load(ROOT + '/gear/gear.blend') as (a, b): b.objects = ['GEAR']
        G = b.objects[0]; S.collection.objects.link(G)
    if him:
        with bpy.data.libraries.load(ROOT + '/people/him3/lit-desk.blend') as (a, b): b.objects = ['HIM']
        S.collection.objects.link(b.objects[0])
    bpy.data.orphans_purge(do_recursive=True); return S, G, got
