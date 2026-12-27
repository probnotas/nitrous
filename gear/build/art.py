# art.py [name ...]   Prints the panels, labels and boxes: flat pictures with the lettering, made with Blender's own text. Writes gear/art/NAME.png
import bpy, sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from plan import *
want = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True); Z = bpy.context.scene; FONT = {}; COL = {}; NOW = []; UP = [0.]
def lin(c): return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)
def ink(c):
    c = tuple(int(c[i:i + 2], 16) / 255 for i in (1, 3, 5))
    if c not in COL:
        m = bpy.data.materials.new('i'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); e = t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (*lin(c), 1); t.links.new(e.outputs[0], t.nodes.new('ShaderNodeOutputMaterial').inputs[0]); COL[c] = m
    return COL[c]
def add(o): Z.collection.objects.link(o); NOW.append(o); UP[0] += 1e-5; return o
def flat(pts, c): m = bpy.data.meshes.new('f'); m.from_pydata([(x, y, UP[0]) for x, y in pts], [], [tuple(range(len(pts)))]); m.materials.append(ink(c)); return add(bpy.data.objects.new('f', m))
def rect(x0, y0, x1, y1, c, r=0.):
    if r <= 0: return flat([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], c)
    return flat([(X + r * math.cos(a + k * math.pi / 16), Y + r * math.sin(a + k * math.pi / 16)) for X, Y, a in ((x1 - r, y0 + r, -math.pi / 2), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, math.pi / 2), (x0 + r, y0 + r, math.pi)) for k in range(9)], c)
def line(x0, y0, x1, y1, w, c): d = math.hypot(x1 - x0, y1 - y0); nx, ny = -(y1 - y0) / d * w / 2, (x1 - x0) / d * w / 2; return flat([(x0 + nx, y0 + ny), (x0 - nx, y0 - ny), (x1 - nx, y1 - ny), (x1 + nx, y1 + ny)], c)
def frame(x0, y0, x1, y1, w, c, r, back): rect(x0, y0, x1, y1, c, r); rect(x0 + w, y0 + w, x1 - w, y1 - w, back, max(r - w, 0))
def text(s, x, y, h=None, c='#111111', font=SMALL, at='c', wide=None, turn=0., space=1.):   # h: how tall the capitals are, or wide: how wide the whole word is
    if font not in FONT: FONT[font] = bpy.data.fonts.load(font)
    k = bpy.data.curves.new('t', 'FONT'); k.body = s; k.font = FONT[font]; k.size = 1; k.space_character = space; k.materials.append(ink(c)); o = add(bpy.data.objects.new('t', k)); bpy.context.view_layer.update(); b = [v[:] for v in o.bound_box]; x0, x1, y0, y1 = min(v[0] for v in b), max(v[0] for v in b), min(v[1] for v in b), max(v[1] for v in b)
    q = wide / (x1 - x0) if wide else h / (y1 - y0); o.scale = (q, q, 1); ax = {'c': (x0 + x1) / 2, 'l': x0, 'r': x1}[at] * q; ay = (y0 + y1) / 2 * q; ca, sa = math.cos(turn), math.sin(turn); o.location = (x - ax * ca + ay * sa, y - ax * sa - ay * ca, UP[0]); o.rotation_euler = (0, 0, turn); return (x1 - x0) * q, (y1 - y0) * q
def ticks(u, v, r, c, n=11, a0=-135, a1=135, w=.00022, l=.0013):
    for i in range(n): a = math.radians(a0 + (a1 - a0) * i / (n - 1)); s, k = math.sin(a), math.cos(a); line(u + s * r, v + k * r, u + s * (r + l), v + k * (r + l), w, c)
def shoot(name, x0, y0, x1, y1, px=3072):
    if want and name not in want: [bpy.data.objects.remove(o) for o in NOW]; NOW.clear(); return
    cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cd.ortho_scale = max(x1 - x0, y1 - y0); o = bpy.data.objects.new('c', cd); Z.collection.objects.link(o); o.location = ((x0 + x1) / 2, (y0 + y1) / 2, 1); cd.clip_end = 3; Z.camera = o; r = Z.render; r.engine = 'CYCLES'; Z.cycles.samples = 5; Z.cycles.use_denoising = False; Z.cycles.max_bounces = 0
    w, h = x1 - x0, y1 - y0; r.resolution_x, r.resolution_y, r.resolution_percentage = round(px * w / max(w, h)), round(px * h / max(w, h)), 100; Z.view_settings.view_transform = 'Standard'; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.filepath = ART + name + '.png'; bpy.ops.render.render(write_still=True); print('PRINTED', name, r.resolution_x, r.resolution_y, flush=True); [bpy.data.objects.remove(q) for q in NOW + [o]]; NOW.clear()
os.makedirs(ART, exist_ok=True); K, G, W_ = '#17181a', '#6d7074', '#e9e7e2'
# ---- the sampler, from above
BODY = '#c4c2bc'; rect(-S.W / 2 - .01, -.01, S.W / 2 + .01, S.L + .01, BODY); u, v, w, h = S.LCD
rect(u - w / 2 - .009, v - h / 2 - .008, u + w / 2 + .009, v + h / 2 + .008, '#2a2b2e', .004)
text('NITROUS', (S.COL[0] + S.COL[3]) / 2, .2135, c='#3a1466', font=NITROUS, wide=.1335); line(-.0045, .2035, .1305, .2035, .0004, '#9b9994')
for x, y, r, k, t in S.KNOBS: ticks(x, y, r + .0018, K); text(t, x, y - .0117, .0017, K)
for (x, y), t in zip(S.BANKS, 'ABCD'): text(t, x - .0113, y, .0021, K)
for i, x in enumerate(S.COL):
    for j, y in enumerate(S.ROW): text('PAD %d' % (1 + i + 4 * j), x - .0150, y + .01635, .0014, G, at='l')
for i, (x, y) in enumerate(S.SOFT): text('F%d' % (i + 1), x, y - .0049, .0014, G)
x, y, r = S.WHEEL; ticks(x, y, r + .0022, G, 33, -165, 165, .0002, .0011); text('DATA', x, y - r - .0062, .0018, K)
for x, y, t in S.KEYS: text(t, x, y + .0077, .0015, K)
for x, y, k, t in S.PLAY: text(t, x, y + .0118, .0016, '#a01c14' if t == 'REC' else K)
rect(-.1305, .0508, -.0145, .0512, '#9b9994'); text('16 BIT STEREO', -.1305, .0565, .0017, G, at='l'); text('PAD SAMPLER', -.0145, .0565, .0017, G, at='r')
shoot('sampler', -S.W / 2, 0, S.W / 2, S.L)
# ---- the recorder, from above
BODY = '#2b2d31'; P = '#c9ccd0'; Q = '#7d8288'; rect(-R.W / 2 - .01, -.01, R.W / 2 + .01, R.L + .01, BODY)
rect(-.1515, .0055, -.0165, .2165, '#232529', .003)
for i, x in enumerate(R.CH):
    if i: line(x - .013, .010, x - .013, .212, .0003, '#4b4f55')
    for y, k, t in R.ROWS: ticks(x, y, .0074, P, 11, -140, 140, .0002, .0011); text(t, x, y - .0099, .0014, P)
    text('MUTE', x, R.MUTE - .0056, .0013, Q); text(str(i + 1), x, .0118, .0036, P)
    for j in range(9): y = R.SLOT[0] + .004 + (R.SLOT[1] - R.SLOT[0] - .008) * j / 8; line(x - .0077, y, x - .0052, y, .0003, P); line(x + .0052, y, x + .0077, y, .0003, P)
x = R.MASTER; line(x - .013, .010, x - .013, .212, .0006, Q); text('MASTER', x, .0118, .0021, P)
for j in range(9): y = R.SLOT[0] + .004 + (R.SLOT[1] - R.SLOT[0] - .008) * j / 8; line(x - .0077, y, x - .0052, y, .0003, P); line(x + .0052, y, x + .0077, y, .0003, P)
ticks(x, .171, .0106, P, 11, -140, 140, .00025, .0013); text('PHONES', x, .1565, .0015, P); text('POWER', x + .001, .1975, .0014, Q)
for y, t in ((.120, 'TAPE'), (.141, 'PITCH')): ticks(x, y, .0074, P, 11, -140, 140, .0002, .0011); text(t, x, y - .0099, .0014, P)
u, v, w, h = R.GLASS; text('NITROUS', u, .2215, c='#e4e2dc', font=NITROUS, wide=.0720); u, v, w, h = R.WELL
text('4 TRACK CASSETTE RECORDER', u, .0655, .0017, Q, space=1.1)
for x, y, t in R.PIANO: text(t, x, .0555, .0016, '#e2604e' if t == 'REC' else P)
shoot('recorder', -R.W / 2, 0, R.W / 2, R.L)
# ---- the backs of both. s to the right as seen from behind, t up
def plugs(L, y, c): [text(t, x, y, .0016, c) for x, t in L]
rect(-.2, -.1, .2, .1, '#b9b7b1'); text('NITROUS', -.0325, .0098, c='#3a1466', font=NITROUS, wide=.185); plugs([(-.110 + .0185 * i, t) for i, t in enumerate(('OUT L', 'OUT R', 'IN L', 'IN R', 'PHONES', 'FOOT'))], -.0182, K); plugs([(.021, 'MIDI IN'), (.046, 'MIDI OUT'), (.0835, 'POWER')], -.0182, K); shoot('sampler-back', -.131, -.0205, .131, .0205)
rect(-.2, -.1, .2, .1, '#26282b'); plugs([(-.122 + .0205 * i, t) for i, t in enumerate(('LINE 1', 'LINE 2', 'LINE 3', 'LINE 4', 'SEND', 'OUT L', 'OUT R', 'SYNC'))], -.0165, P); plugs([(.062, 'FUSE'), (.0905, 'POWER')], .0150, P); text('NITROUS', -.0540, .0105, c='#dcdee1', font=NITROUS, wide=.158); text('CASSETTE RECORDER', .118, -.0165, .0015, Q, at='r'); shoot('recorder-back', -.144, -.020, .144, .020)
# ---- a cassette's label, the tape box: its lid and its spine
w, h, _ = TAPE; rect(-w, -h, w, h, '#1c1d20'); rect(-.0445, -.0105, .0445, .0255, '#d6d3cb', .0022); rect(-.0445, .0118, .0445, .0150, '#4a1d80'); text('NITROUS', 0, .0199, c='#17181a', font=NITROUS, wide=.0640); text('A', -.0395, .0090, .0030, K); text('60', .0385, .0090, .0026, K)
rect(-.0290, -.0062, .0290, .0052, '#0d0d0f', .0030)
for i, a in enumerate((-.0080,)): line(-.0405, a, -.0320, a, .0002, G); line(.0320, a, .0405, a, .0002, G)
shoot('cassette', -w / 2, -h / 2, w / 2, h / 2, 2048)
B = .183; rect(-B, -B, B, B, '#d0cabb'); rect(-B, .050, B, B, '#4a1d80'); text('NITROUS', 0, .0705, c='#f3efe6', font=NITROUS, wide=.1560); text('STUDIO MASTER', -.0780, .0375, .0036, K, at='l'); text('1/4 IN  ·  15 IPS', .0780, .0375, .0030, G, at='r')
for i in range(8): line(-.0780, .0255 - .0135 * i, .0780, .0255 - .0135 * i, .0003, '#8f8a7d'); text(str(i + 1), -.0745, .0290 - .0135 * i, .0024, G)
shoot('box', -B / 2, -B / 2, B / 2, B / 2, 2048)
rect(-.1, -.02, .1, .02, '#d0cabb'); rect(-.1, -.02, -.0790, .02, '#4a1d80'); text('NITROUS', -.0705, 0, c='#17181a', font=NITROUS, wide=.0900, at='l'); text('MASTER 01', .0840, 0, .0032, K, at='r'); shoot('spine', -B / 2, -.0082, B / 2, .0082, 2048)
