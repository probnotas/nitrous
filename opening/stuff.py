# What the sets are made of, the lamps in them, and the camera. Used by station.py, hall.py, passage.py and train.py
import os, sys, time
from kit import *
S = bpy.context.scene; HERE = os.path.dirname(os.path.abspath(__file__))
for o in list(bpy.data.objects): bpy.data.objects.remove(o)

def glaze():
    p = Paint('glaze'); x, y, z = p.xyz(); r = p.own('rnd'); big = p.noise(.55, 5, .6); cloud = p.noise(3.2, 6, .62)
    c = p.mix((.50, .545, .485), (.60, .62, .55), r); c = p.mix(c, (.47, .50, .41), p.step(p.math('FRACT', p.mul(r, 17.3)), .86, .90)); c = p.tint(c, p.step(cloud, .30, .72, .84, 1.06))
    runs = p.noise(1., 5, .7, p.at((11, 11, .42))); wet = p.mul(p.step(runs, .56, .74), p.step(z, .3, 2.1, .25, 1.)); foot = p.step(p.add(z, p.mul(big, .5)), .30, 1.05, 1., 0.); joint = p.math('MAXIMUM', p.joint(x, .2, 0., .011), p.joint(z, .1, .06, .011))
    dirt = p.math('MINIMUM', p.add(p.add(p.mul(wet, .62), p.mul(foot, .75)), p.mul(joint, .55)), .92); c = p.mix(c, (.085, .076, .058), p.mul(dirt, .80))
    chip = p.math('GREATER_THAN', p.mul(p.math('MAXIMUM', p.joint(x, .2, 0., .007), p.joint(z, .1, .06, .007)), p.noise(70, 2)), .53); c = p.mix(c, (.42, .37, .30), chip)
    rough = p.add(p.step(p.noise(5.5, 6, .7), .35, .75, .07, .26), p.add(p.mul(dirt, .42), p.mul(chip, .5))); hand = p.noise(21, 3, .5)
    return p.body(c, rough, p.bump(p.add(p.mul(hand, .75), p.mul(p.noise(260, 2), .05)), .0011), coat=0)
def grout(): p = Paint('grout'); return p.body(p.mix((.10, .095, .085), (.030, .027, .022), p.noise(9, 6, .7)), .95, p.bump(p.noise(420, 3, .7), .0012))
def enamel(name, base):
    p = Paint(name); x, y, z = p.xyz(); r = p.own('rnd'); c = p.tint(base, p.add(.90, p.mul(r, .16))); c = p.tint(c, p.step(p.noise(1.7, 6, .6), .3, .75, .82, 1.05)); rim = p.step(p.near(.03, True), .2, .9, 1., 0.)
    rust = p.math('GREATER_THAN', p.add(p.mul(rim, .33), p.noise(34, 6, .72)), .80); runs = p.mul(p.step(p.noise(1., 5, .7, p.at((16, 16, .5))), .57, .72), .55); c = p.mix(c, (.10, .055, .035), runs); c = p.mix(c, (.115, .040, .016), rust)
    return p.body(c, p.add(p.step(p.noise(7, 5, .65), .35, .75, .09, .24), p.add(p.mul(rust, .6), p.mul(runs, .3))), p.bump(p.add(p.mul(p.noise(2.1, 2), 1.), p.add(p.mul(p.noise(7., 2), .035), p.mul(p.noise(150, 2), .003))), .0013))
def stone(name, a, b, polish=(.06, .30), slabs=None):
    p = Paint(name); r = p.own('rnd'); bits = p.cells(165); fine = p.cells(420); g = p.n('ShaderNodeSeparateColor'); p.put(bits, g.inputs[0]); h = p.n('ShaderNodeSeparateColor'); p.put(fine, h.inputs[0])
    c = p.mix(a, b, p.step(g.outputs[0], .35, .62)); c = p.mix(c, (.43, .42, .39), p.math('GREATER_THAN', h.outputs[1], .83)); c = p.mix(c, (.020, .020, .020), p.math('GREATER_THAN', h.outputs[2], .85)); c = p.tint(c, p.add(.80, p.mul(r, .36)))
    worn = p.noise(.85, 7, .62, bend=.4); spill = p.step(p.noise(2.3, 6, .66, bend=.8), .57, .64); gum = p.math('LESS_THAN', p.cells(3.1, what='Distance'), .055); gum = p.mul(gum, p.math('GREATER_THAN', p.noise(1.4, 2), .47)); x, y, z = p.xyz(); edge = p.math('MAXIMUM', p.joint(x, slabs[0], slabs[1], .016), p.joint(y, slabs[2], slabs[3], .016)) if slabs else 0.; back = p.step(p.add(y, p.mul(p.noise(2, 5), .5)), 7.9, 8.5)
    dirt = p.math('MINIMUM', p.add(p.add(p.mul(p.step(worn, .42, .78), .50), p.mul(edge, .60)), p.add(p.mul(spill, .34), p.mul(back, .70))), .95); c = p.mix(c, (.046, .041, .033), dirt); c = p.mix(c, (.028, .026, .024), gum)
    smear = p.noise(1., 6, .7, p.at((2.3, 9, 9))); rough = p.add(p.step(p.add(p.mul(worn, .55), p.mul(smear, .45)), .38, .68, *polish), p.add(p.mul(edge, .22), p.add(p.mul(gum, .4), p.mul(spill, -.12))))
    return p.body(c, p.math('MAXIMUM', rough, .055), p.bump(p.add(p.mul(p.noise(2.6, 3), 1.), p.add(p.mul(p.noise(330, 2, .6), .0035), p.mul(gum, .5))), .0011))
def rough_stone(name, a, b, scale=8., deep=.004, rough=.9):
    p = Paint(name); n = p.noise(scale, 9, .66); c = p.mix(a, b, p.step(n, .33, .70)); c = p.tint(c, p.step(p.near(.12), .2, 1., .45, 1.)); return p.body(c, rough, p.bump(p.add(p.noise(scale * 5, 8, .7), p.mul(p.noise(scale * .6, 4), 2)), deep))
def steel(name, c=(.52, .53, .52), r=(.16, .42)): p = Paint(name); return p.body(p.tint(c, p.step(p.noise(12, 5, .6), .3, .7, .82, 1.04)), p.step(p.noise(1., 6, .7, p.at((90, 6, 60))), .3, .75, *r), p.bump(p.noise(1., 3, .6, p.at((700, 14, 500))), .0002), metal=1.)
def brushed(name, c=(.40, .41, .40), r=(.20, .40)): p = Paint(name); return p.body(p.tint(c, p.step(p.noise(6, 6, .65), .3, .7, .78, 1.05)), p.step(p.noise(1., 6, .7, p.at((60, 3, 60))), .3, .75, *r), p.bump(p.noise(3.2, 3), .0012), metal=1.)   # sheets along the wall, scuffed by many shoes
def coated(name, c, r=(.28, .55), dust=.35): p = Paint(name); n = p.noise(8, 7, .68); k = p.mix(p.tint(c, p.step(n, .3, .7, .88, 1.05)), (.10, .088, .066), p.mul(p.step(p.near(.03), .2, .95, 1., .12), dust * 2)); return p.body(k, p.step(p.noise(14, 5, .6), .35, .7, *r), p.bump(p.noise(120, 3), .0003))

GLOW = {}   # what each light is made of: (socket, how bright)
def shining(p, sock, bright, light): GLOW.setdefault(light, []).append((sock, bright)); return p
def lamp(name, color, bright, light): p = Paint(name); m = p.light(color, bright); q = next(n for n in m.node_tree.nodes if n.type == 'EMISSION'); GLOW.setdefault(light, []).append((q.inputs[1], bright)); return m

def common(): return dict(concrete=rough_stone('concrete', (.155, .152, .142), (.26, .255, .24), 3., .003), dark=rough_stone('dark', (.030, .029, .027), (.066, .062, .056), 5., .006), white=coated('white', (.66, .67, .64)), steel=steel('steel'), brushed=brushed('brushed'), black=coated('black', (.022, .022, .024), (.32, .5)), hydrant=coated('hydrant', (.40, .018, .012), (.22, .42)), paper=plain('paper', (.62, .60, .55), .8), zinc=coated('zinc', (.34, .35, .35), (.32, .5)))
font = bpy.data.fonts.load(os.path.join(HERE, '../site/public/fonts/911porschav3.ttf'))
def word(text, wide, at, mat, deep=.004, turn=0.):
    c = bpy.data.curves.new(text, 'FONT'); c.body = text; c.font = font; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.extrude = deep; o = bpy.data.objects.new(text, c); S.collection.objects.link(o); c.materials.append(mat); bpy.context.view_layer.update(); k = wide / o.dimensions.x; q = o.bound_box; mid = [(max(v[i] for v in q) + min(v[i] for v in q)) / 2 * k for i in (0, 1)]
    o.matrix_world = Matrix.Translation(at) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X') @ Matrix.Translation((-mid[0], -mid[1], 0)) @ Matrix.Scale(k, 4); return o
def perspex(name, size, middle, color, bright, light, every=.755, turned=False):
    """a lit box from the front: tubes behind coloured plastic. size, middle: across and up"""
    p = Paint(name); x, y, z = p.xyz(); u = y if turned else x; across = p.math('ABSOLUTE', p.math('SUBTRACT', p.math('FRACT', p.add(p.mul(p.math('SUBTRACT', u, middle[0]), 1 / every), .5)), .5)); hot = p.math('POWER', 2.718, p.mul(p.math('POWER', p.mul(p.math('SUBTRACT', z, middle[1]), 3.1 / size[1]), 2), -1.)); s = p.mul(p.add(.38, p.mul(hot, .62)), p.step(across, .40, .5, 1., .74)); s = p.mul(s, p.step(p.noise(3, 5), .3, .7, .88, 1.06)); s = p.mul(s, p.step(p.near(.05), 0, 1., .5, 1.))
    b = p.n('ShaderNodeMath', operation='MULTIPLY'); p.put(s, b.inputs[0]); b.inputs[1].default_value = bright; GLOW.setdefault(light, []).append((b.inputs[1], bright)); m = max(color); return p.body(tuple(.30 * c / m for c in color), p.step(p.noise(9, 5), .3, .75, .06, .17), glow=color, bright=b.outputs[0], normal=p.bump(p.noise(2.6, 2), .0012))
def area(name, at, to, size, watt, color, light): l = bpy.data.lights.new(name, 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = size; l.color = color; l.energy = watt; o = bpy.data.objects.new(name, l); S.collection.objects.link(o); o.location = at; o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler(); o.visible_glossy = False; o.visible_camera = False; GLOW.setdefault(light, []).append((l, watt)); return o

# ---------- the camera ----------
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs[1].default_value = 0
c_ = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', c_); S.collection.objects.link(cam); S.camera = cam; r = S.render; y_ = S.cycles
def look(at, tx, ty, wide, turn=(math.pi / 2, 0, 0)):   # a camera that sees this far to the side and up, one metre ahead
    cam.location = at; cam.rotation_euler = turn; c_.type = 'PERSP'; c_.sensor_fit = 'HORIZONTAL'; c_.sensor_width = 36; c_.lens = 18 / tx; c_.clip_start = .05; c_.clip_end = 90; r.resolution_x = wide; r.resolution_y = round(wide * ty / tx)
def flat_on(at, turn, across, up, wide, reach=30.):   # a camera without perspective, for a surface that the page puts together itself
    cam.location = at; cam.rotation_euler = turn; c_.type = 'ORTHO'; c_.sensor_fit = 'HORIZONTAL'; c_.ortho_scale = across; c_.clip_start = .001; c_.clip_end = reach; r.resolution_x = wide; r.resolution_y = round(wide * up / across)
def ready(samples, clean=.015):
    r.resolution_percentage = 100; r.engine = 'CYCLES'; r.use_persistent_data = True; r.film_transparent = False; y_.samples = samples; y_.use_adaptive_sampling = True; y_.adaptive_threshold = clean; y_.use_denoising = True; y_.denoiser = 'OPENIMAGEDENOISE'; y_.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; y_.denoising_prefilter = 'ACCURATE'; y_.max_bounces = 7; y_.diffuse_bounces = 4; y_.glossy_bounces = 4; y_.sample_clamp_indirect = 6; y_.sample_clamp_direct = 0; y_.caustics_reflective = False; y_.caustics_refractive = False; y_.blur_glossy = .6
    P = bpy.context.preferences.addons['cycles'].preferences
    try: P.compute_device_type = 'METAL'; P.get_devices(); [setattr(d, 'use', d.type == 'METAL') for d in P.devices]; y_.device = 'GPU'
    except Exception as e: print('ERROR no GPU', e)
    r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_depth = '16'
def switch(lit):
    for k, l in GLOW.items():
        for sock, v in l:
            if hasattr(sock, 'energy'): sock.energy = v if k in lit else 0
            else: sock.default_value = v if k in lit else 0
def take(out, note=''):   # out.npy, light as numbers, 16 bit
    t = time.time(); f = out + '.exr'; r.filepath = f; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(f); a = np.empty(im.size[0] * im.size[1] * im.channels, 'f'); im.pixels.foreach_get(a); a = a.reshape(im.size[1], im.size[0], -1)[::-1, :, :3]; np.save(out + '.npy', a.astype(np.float16)); bpy.data.images.remove(im); os.remove(f)
    print('RENDERED  %s %dx%d in %.0f s, middle %.3f, brightest %.1f' % (note or os.path.basename(out), r.resolution_x, r.resolution_y, time.time() - t, float(np.median(a)), float(a.max())))
