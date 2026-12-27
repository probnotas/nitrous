# Makes the light version of the room's shapes for the site. Opens the room read-only and never saves it.
# The desk and the speakers are pieces of their own, because the site stands them taller than they are here (src/tall.js).
#   Blender -b --disable-autoexec ../../../realistic-room/realistic-room.blend --python shapes.py -- ../../public/room3d/shapes.glb
import bpy, bmesh, sys
import numpy as np
out = sys.argv[sys.argv.index('--') + 1]
S = bpy.data.scenes['Realistic Room']; dg = bpy.context.evaluated_depsgraph_get()
ROUND = {'SM_Hose': .10, 'SM_Patch': .22, 'SM_Cable': .30, 'SM_Mixer_Lead': .4, 'SM_Synth_Knobs': .30, 'SM_Records_Stack': .35, 'SM_Tape_Reel': .5, 'SM_Press_Pipes': .5}
SKIP = ('SM_Wall_Seams',)                                             # hairlines, already in the pictures
def slim(me, ratio, angle):
    o = bpy.data.objects.new('tmp', me); S.collection.objects.link(o)
    if angle: m = o.modifiers.new('p', 'DECIMATE'); m.decimate_type = 'DISSOLVE'; m.angle_limit = angle; m.delimit = {'MATERIAL'}
    m = o.modifiers.new('t', 'TRIANGULATE')
    if ratio < 1: m = o.modifiers.new('c', 'DECIMATE'); m.ratio = ratio
    d = bpy.context.evaluated_depsgraph_get(); res = bpy.data.meshes.new_from_object(o.evaluated_get(d), depsgraph=d); bpy.data.objects.remove(o); return res
parts = {'gear': [], 'speakers': [], 'desk': [], 'floor': [], 'shell': []}; before = after = 0; rows = []
for o in [o for o in S.objects if o.type == 'MESH' and not o.hide_render and not o.name.startswith(SKIP)]:
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg); me.transform(o.matrix_world)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5); bm.to_mesh(me); bm.free()
    me.calc_loop_triangles(); n0 = len(me.loop_triangles); k = next((v for p, v in ROUND.items() if o.name.startswith(p)), None)
    if k: q = slim(me, k, 0)
    elif n0 > 300:
        q = slim(me, 1, .045); q.calc_loop_triangles(); n1 = len(q.loop_triangles)
        if n1 > 5000: q = slim(q, max(.45, 5000 / n1), 0)
    else: q = slim(me, 1, 0)
    q.calc_loop_triangles(); n = len(q.loop_triangles); V = np.empty(len(q.vertices) * 3, 'f'); q.vertices.foreach_get('co', V)
    T = np.empty(n * 3, 'i'); q.loop_triangles.foreach_get('vertices', T); M = np.empty(n, 'i'); q.loop_triangles.foreach_get('material_index', M)
    tone = np.array([list(o.get('tn_' + (m.name[4:] if m else ''), m.get('base', (.8, .8, .8)) if m else (.8, .8, .8)))[:3] for m in (o.data.materials or [None])], 'f')
    if o.name == 'SM_Ceiling_Light_Panels': tone[:] = 1
    parts['floor' if o.name == 'SM_Floor' else 'shell' if o.name in ('SM_Walls', 'SM_Ceiling', 'SM_Baseboard') else 'desk' if o.name.startswith('SM_Desk') else 'speakers' if 'Speaker' in o.name else 'gear'].append((V.reshape(-1, 3), T.reshape(-1, 3), tone[np.clip(M, 0, len(tone) - 1)])); before += n0; after += n; rows.append((n, n0, o.name))
for r in sorted(rows, reverse=True)[:14]: print('SHAPE', *r)
print('SHAPE total', before, '->', after)
bpy.ops.object.select_all(action='DESELECT') if bpy.context.object and bpy.context.object.mode == 'OBJECT' else None
for o in S.objects: o.select_set(False)
for name, L in parts.items():
    P, F, C, base = [], [], [], 0
    for V, T, col in L:                                               # one vertex per position and colour
        key = np.concatenate([T.reshape(-1, 1).astype('f8'), np.repeat(col, 3, 0).round(3)], 1); u, inv = np.unique(key, axis=0, return_inverse=True)
        P.append(V[u[:, 0].astype(int)]); C.append(u[:, 1:]); F.append(inv.reshape(-1, 3) + base); base += len(u)
    P, F, C = np.concatenate(P), np.concatenate(F), np.concatenate(C); me = bpy.data.meshes.new(name); me.from_pydata(P.tolist(), [], F.tolist())
    a = me.color_attributes.new('tone', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[C, np.ones(len(C))].astype('f').ravel()); me.color_attributes.active_color = a
    o = bpy.data.objects.new(name, me); S.collection.objects.link(o); o.select_set(True); print('SHAPE', name, len(P), 'points', len(F), 'triangles')
bpy.context.view_layer.update()
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_selection=True, export_apply=False, export_normals=False, export_texcoords=False, export_materials='NONE', export_animations=False, export_yup=True,
    export_vertex_color='ACTIVE', export_active_vertex_color_when_no_material=True, export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=7, export_draco_position_quantization=16, export_draco_color_quantization=8)
print('SHAPE saved', out)
