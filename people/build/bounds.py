import bpy,numpy as np
bpy.ops.wm.open_mainfile(filepath='/Users/armaansharma/Downloads/mcp-for-blender-main/music-room/realistic-room/realistic-room.blend',use_scripts=False)
for o in bpy.data.objects:
    if o.type=='MESH' and any(k in o.name.lower() for k in('bench','table','desk','synth','modular','press','case','mixer','rack','tape','record','vinyl','stand')):
        c=np.array([o.matrix_world@__import__('mathutils').Vector(q) for q in o.bound_box]); print('BOUND',o.name,c.min(0).round(2),c.max(0).round(2))
S=bpy.context.scene; print('SCENE',S.render.engine,S.cycles.device,S.cycles.samples,S.cycles.use_denoising,S.view_settings.view_transform,S.render.resolution_x,S.render.resolution_y,S.render.film_transparent)
for l in bpy.data.lights: print('LIGHT',l.name,l.type,round(l.energy,1))
