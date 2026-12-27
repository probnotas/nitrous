# Takes the pictures the site lays over the room. Opens the room read-only and never saves it.
#   Blender -b --disable-autoexec ../../../realistic-room/realistic-room.blend --python pictures.py -- <out folder> <percent> [view ...]
import bpy, json, os, sys, time
from mathutils import Vector
here = os.path.dirname(os.path.abspath(__file__)); out, pct, *only = sys.argv[sys.argv.index('--') + 1:]
os.makedirs(out, exist_ok=True); pct = int(pct)
S = bpy.data.scenes['Realistic Room']; r, c = S.render, S.cycles
try:
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
    for d in p.devices: d.use = d.type != 'CPU'
except Exception as e: print('PIC no GPU:', e)
b = lambda v: Vector((v[0], -v[2], v[1]))                             # three.js to Blender
J = json.load(open(os.environ.get('VIEWS', here + '/views.json'))); SHELL = ('SM_Floor', 'SM_Wall', 'SM_Ceiling', 'SM_Baseboard')
PH = {o.name: {k: o[k] for k in o.keys() if k.startswith('ph_')} for o in S.objects if o.type == 'MESH' and o.name.startswith(SHELL) and not o.name.startswith('SM_Ceiling_Light')}
WAY = {v['name'] for v in J.get('way', [])}
for v in J['views'] + J.get('way', []) + [J['empty']]:
    if only and v['name'] not in only: continue
    for m in S.objects:                                               # the last one shows only walls and floor, still lit and shaded by everything
        if m.type == 'MESH' and v['name'] == 'empty' and not m.name.startswith(SHELL): m.visible_camera = False
        if m.type == 'MESH' and v.get('bare') and not m.name.startswith(SHELL + ('SM_Desk',)): m.hide_render = True   # really gone, shadows too. These come last in the list
    # On the way round, walls and floor are photographed bare white: the photo laid on them was taken from the front, and from the side its light streaks look smeared
    for n, ks in PH.items():
        for k, x in ks.items():
            if v['name'] in WAY: bpy.data.objects[n].pop(k, None)
            else: bpy.data.objects[n][k] = x
    cd = bpy.data.cameras.new('site_' + v['name']); o = bpy.data.objects.new(cd.name, cd); S.collection.objects.link(o)
    w = v['r'] - v['l']; cd.sensor_fit = 'HORIZONTAL'; cd.sensor_width = 36; cd.lens = 36 / w; cd.shift_x = (v['r'] + v['l']) / 2 / w; cd.shift_y = (v['t'] + v['b']) / 2 / w; cd.clip_start = .02; cd.clip_end = 60
    o.location = b(v['position']); o.rotation_euler = (b(v['target']) - b(v['position'])).to_track_quat('-Z', 'Y').to_euler()
    S.camera = o; r.resolution_x, r.resolution_y = v['size']; r.resolution_percentage = pct; r.use_border = False
    c.samples = v['samples'] if pct >= 100 else 12; c.use_denoising = True
    r.image_settings.file_format = 'PNG'; r.image_settings.color_depth = '8'; r.filepath = os.path.join(out, v['name'] + '.png')
    t = time.time(); bpy.ops.render.render(write_still=True, scene=S.name); print('PIC', v['name'], round(time.time() - t), 's', flush=True)
