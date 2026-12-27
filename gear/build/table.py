# table.py PX SAMPLES   How the table changes when the gear stands on it: straight down, with the gear and without, the synth there both times. Writes gear/raw/table_{with,without}.exr. A third word, `with`: only the first of the two
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from set import *
S, G, got = setup(); X0, X1, Z0, Z1 = -.60, .55, -.364, .43; W, H = X1 - X0, Z1 - Z0; cd = bpy.data.cameras.new('top'); cd.type = 'ORTHO'; cd.ortho_scale = W; o = bpy.data.objects.new('top', cd); S.collection.objects.link(o); o.location = ((X0 + X1) / 2, -(Z0 + Z1) / 2, 2.6); S.camera = o; r = S.render; r.resolution_x, r.resolution_y, r.resolution_percentage = int(ARG[0]), round(int(ARG[0]) * H / W), 100
for m in got + [G]: m.visible_camera = False
f = r.image_settings; f.file_format = 'OPEN_EXR'; f.color_mode = 'RGBA'; f.color_depth = '16'; os.makedirs(ROOT + '/gear/raw', exist_ok=True); stage.shoot(S, ROOT + '/gear/raw/table_with.exr', int(ARG[1]), 'OPEN_EXR'); G.hide_render = True
if 'with' not in ARG: stage.shoot(S, ROOT + '/gear/raw/table_without.exr', int(ARG[1]), 'OPEN_EXR')   # the table without the gear only changes when the room does
json.dump(dict(center=[(X0 + X1) / 2, (Z0 + Z1) / 2], size=[W, H], top=stage.AT[2] + UP), open(ROOT + '/gear/raw/table.json', 'w'))
