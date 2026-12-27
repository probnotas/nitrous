import bpy,sys,os; P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tag=sys.argv[-1]; bpy.ops.wm.open_mainfile(filepath=P+'/%s.blend'%tag)
for o in bpy.data.objects:
    if o.type=='MESH': b=[o.matrix_world@__import__('mathutils').Vector(c) for c in o.bound_box]; print('PART: %-22s %-10s v%6d f%6d  z %.2f..%.2f  x %.2f..%.2f  mods %s'%(o.name,o.get('mat'),len(o.data.vertices),len(o.data.polygons),min(c.z for c in b),max(c.z for c in b),min(c.x for c in b),max(c.x for c in b),[m.type for m in o.modifiers]))
