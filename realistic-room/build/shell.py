# Room shell, camera, lights, render settings
HC, YB, XR = 4.11, 7.30, 4.455                                      # ceiling height, back wall, right wall
LW = lambda y: XL if y < YL else -4.654 + (YB - y) * .2739                            # left wall leans in slightly, as in the photo
clear('Room'); clear('Lights'); clear('Cameras'); YL, YF = 2.2, -7.0; XL = -3.257
pl = [(XL, YF), (XR, YF), (XR, YB), (-4.654, YB), (XL, YL)]         # floor plan, counter-clockwise
g = G('Floor', 'Room'); g.add([(x, y, 0) for x, y in pl], [(0, 0, 1)] * 5, [(0, 1, 2, 3, 4)], 0., 'Floor'); g.done()
g = G('Ceiling', 'Room'); g.add([(x, y, HC) for x, y in pl], [(0, 0, -1)] * 5, [(4, 3, 2, 1, 0)], 0., 'Ceiling'); g.done()
g = G('Walls', 'Room'); sm = G('Wall_Seams', 'Room'); bb = G('Baseboard', 'Room')
for i in range(5):
    a, b = np.array(pl[i]), np.array(pl[(i + 1) % 5]); e = _norm(b - a); n = np.array([-e[1], e[0]]); L = np.linalg.norm(b - a)
    g.add([(*a, 0), (*b, 0), (*b, HC), (*a, HC)], [(*n, 0)] * 4, [(1, 0, 3, 2)], 0., 'Wall')
    rot = np.c_[np.r_[e, 0], np.r_[n, 0], (0, 0, 1)]
    if i != 2: bb.box((L, .014, .052), (*((a + b) / 2 + n * .007), .026), 'Baseboard', b=.003, rot=rot)
    if i == 2: at = [np.array([(x - VX) * (YB + D0) / F, YB]) for x in (449.5, 596.5, 735, 940, 1082, 1240)]
    elif i == 3: at = [np.array([LW(3.781), 3.781])]
    elif i == 4: at = [np.array([XL, y]) for y in (1.714, -.05, -1.81, -3.57, -5.33)]
    elif i == 1: at = [np.array([XR, y]) for y in (5.45, 3.69, 1.93, .17, -1.59, -3.35, -5.11)]
    else: at = [a + e * k for k in np.arange(1.2, L - .3, 1.76)]
    for q in at: sm.box((.0055, .002, HC), (*(q + n * .001), HC / 2), 'Wall_Seam', b=.0004, seg=1, rot=rot)
    sm.box((L, .003, .010), (*((a + b) / 2 + n * .0015), HC - .005), 'Wall_Seam', b=.0004, seg=1, rot=rot)
bb.box((9.1, .014, .052), (-.1, YB - .007, .026), 'Baseboard', b=.003); g.done(); sm.done(); bb.done()
# ceiling light panels: far edge touches the back wall, sizes read from the photo
fr = G('Ceiling_Frames', 'Room'); lp = G('Ceiling_Light_Panels', 'Room'); PAN = [(-3.063, -2.194), (-.889, .713), (2.065, 2.935)]; ROWS = [(4.35, 7.22), (.75, 3.55), (-2.9, -.1), (-6.5, -3.7)]
def alight(name, x, y, sx, sy, w):
    d = bpy.data.lights.new('LGT_' + name, 'AREA'); d.shape = 'RECTANGLE'; d.size, d.size_y, d.energy = sx, sy, w; d.color = (.985, .990, 1.); o = bpy.data.objects.new('LGT_' + name, d); o.location = (x, y, HC - .05); o.visible_camera = False; o.visible_glossy = False; coll('Lights').objects.link(o)
fd = bpy.data.lights.new('LGT_Fill_Under_Bench', 'AREA'); fd.shape = 'RECTANGLE'; fd.size, fd.size_y, fd.energy = .55, .30, 1.6; fo = bpy.data.objects.new('LGT_Fill_Under_Bench', fd); fo.location = (-1.80, .35, .42); fo.rotation_euler = (Vector((-2.55, 1.5, .34)) - Vector(fo.location)).to_track_quat('-Z', 'Y').to_euler(); fo.visible_camera = fo.visible_glossy = False; coll('Lights').objects.link(fo)   # the photo is brighter under the bench than real bounce light would be
fd = bpy.data.lights.new('LGT_Fill_Under_Desk', 'AREA'); fd.shape = 'RECTANGLE'; fd.size, fd.size_y, fd.energy = 1.0, .25, 2.2; fo = bpy.data.objects.new('LGT_Fill_Under_Desk', fd); fo.location = (0, -.80, .50); fo.rotation_euler = (Vector((0, .1, .12)) - Vector(fo.location)).to_track_quat('-Z', 'Y').to_euler(); fo.visible_camera = fo.visible_glossy = False; coll('Lights').objects.link(fo)
WATT = 9.7; ROWK = (.98, 1.22, .62, .50); LY0 = (4.20, .75, -2.9, -6.5); LY1 = (6.35, 3.55, -.1, -3.7)   # watts per square metre, per row
for r, (y0, y1) in enumerate(ROWS):
    for k, (x0, x1) in enumerate(PAN):
        if r == 3 and False: continue
        lp.quad([(x0, y1, HC - .012), (x1, y1, HC - .012), (x1, y0, HC - .012), (x0, y0, HC - .012)], 'Light_Panel'); alight(f'Panel_{r}{k}', (x0 + x1) / 2, (LY0[r] + LY1[r]) / 2, x1 - x0, LY1[r] - LY0[r], WATT * ROWK[r] * (x1 - x0) * (LY1[r] - LY0[r]))
        for x in (x0 - .009, x1 + .009): fr.box((.018, y1 - y0 + .036, .022), (x, (y0 + y1) / 2, HC - .012), 'Ceiling_Frame', b=.004)
        for y in (y0 - .009, y1 + .009): fr.box((x1 - x0, .018, .022), ((x0 + x1) / 2, y, HC - .012), 'Ceiling_Frame', b=.004)
fr.done(); lp.done()
cd = bpy.data.cameras.new('CAM_Photo_Match'); cd.sensor_width = 36; cd.sensor_fit = 'HORIZONTAL'; cd.lens = F / IW * 36; cd.shift_x = (IW / 2 - VX) / IW; cd.shift_y = (HY - IH / 2) / IW; cd.clip_end = 60
co = bpy.data.objects.new('CAM_Photo_Match', cd); co.location = CAM; co.rotation_euler = (pi / 2, 0, 0); coll('Cameras').objects.link(co); S.camera = co
def cam(name, loc, to, lens):                                       # extra cameras for checking the room from other sides
    d = bpy.data.cameras.new(name); d.lens = lens; d.sensor_width = 36; d.clip_end = 60; o = bpy.data.objects.new(name, d); o.location = loc; o.rotation_euler = (Vector(to) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); coll('Cameras').objects.link(o); return o
cam('CAM_Desk_Close', (-.03, -1.75, 1.42), (-.03, .05, .82), 30); cam('CAM_Look_Left', (1.10, -2.10, 1.55), (-1.75, 2.0, .80), 28); cam('CAM_Look_Right', (-1.10, -2.10, 1.55), (1.95, 2.4, .80), 28); cam('CAM_High', (0., -2.9, 2.75), (0., 1.6, .55), 26); cam('CAM_Behind', (.3, 5.2, 1.65), (-.1, 0., .85), 26)
bi = bpy.data.images.get('room.png') or bpy.data.images.load(PHOTO); cd.show_background_images = True; cd.background_images.clear(); b = cd.background_images.new(); b.image = bi; b.alpha = .5; b.display_depth = 'FRONT'; b.show_background_image = False
w = bpy.data.worlds.get('Studio') or bpy.data.worlds.new('Studio'); S.world = w; w.use_nodes = True; bg = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND'); bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = .0
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = IW, IH, 100; S.unit_settings.system = 'METRIC'
S.render.engine = 'CYCLES'; c = S.cycles; c.device = 'GPU'; c.samples = 96; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.use_denoising = True; c.filter_width = 1.05; c.max_bounces = 8; c.diffuse_bounces = 5; c.glossy_bounces = 4; c.transmission_bounces = 4; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 6
S.view_settings.view_transform = 'Standard'; S.view_settings.look = 'None'; S.view_settings.exposure = 0.
def test():
    from bpy_extras.object_utils import world_to_camera_view as wv
    bpy.context.view_layer.update()
    return [(round(v.x * IW, 1), round((1 - v.y) * IH, 1)) for v in (wv(S, co, Vector(p)) for p in ((0, 0, 0), (4.455, 7.3, HC), (-4.654, 7.3, HC)))], [tuple(round(x, 1) for x in proj(p)) for p in ((0, 0, 0), (4.455, 7.3, HC), (-4.654, 7.3, HC))]
