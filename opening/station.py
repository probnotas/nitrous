# station.py OUT WIDE SAMPLES SHAPE LIGHTS...   The station of the opening, built and lit like a film set, and photographed from where the page's camera stands.
# SHAPE: wide (for a screen) or tall (for a phone). LIGHTS: tubes, key, sign, or any of them with "alone" at the end (without the shadows of the four people). Each light gets a picture of its own (OUT-tubes.npy ...), so the page can still switch them.
# Metres. x: right, y: away from the camera, z: up. On the page that is x, -z, y.
import sys, os, json, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stuff import *
A = sys.argv[sys.argv.index('--') + 1:]; OUT, WIDE, SAMPLES, SHAPE, LIGHTS = A[0], int(A[1]), int(A[2]), A[3], A[4:]; T0 = time.time()
W, WALL, EDGE, HIGH, BED = 11., 8.2, 4.5, 3.35, -1.15

M = dict(glaze=glaze(), grout=grout(), red=enamel('red', (.43, .010, .009)), floor=stone('floor', (.130, .138, .130), (.215, .222, .206), slabs=(.6, 0., .58, 5.302)), kerb=stone('kerb', (.26, .262, .245), (.37, .368, .345), (.24, .60)), base=stone('base', (.030, .032, .032), (.055, .057, .055), (.12, .40)),
    concrete=rough_stone('concrete', (.155, .152, .142), (.26, .255, .24), 3., .003), dark=rough_stone('dark', (.030, .029, .027), (.066, .062, .056), 5., .006), ballast=rough_stone('ballast', (.040, .036, .031), (.095, .086, .075), 30., .02), white=coated('white', (.66, .67, .64)), steel=steel('steel'), rail=steel('rail', (.58, .56, .53), (.10, .22)), rust=coated('rust', (.085, .042, .022), (.6, .85)), black=coated('black', (.022, .022, .024), (.32, .5)),
    hydrant=coated('hydrant', (.40, .018, .012), (.22, .42)), paper=plain('paper', (.62, .60, .55), .8), zinc=coated('zinc', (.34, .35, .35), (.32, .5)))

# ---------- the wall ----------
half = np.arange(-W + .1, W, .2); mesh('behind', [(-W, WALL, 0), (W, WALL, 0), (W, WALL, HIGH), (-W, WALL, HIGH)], [(0, 1, 2, 3)], M['grout'])
gone = lambda x, z: ((z < 2.06) | (z > 2.74)) & ~((np.abs(x - 6.7) < .11) & (np.abs(z - .92) < .06)) & ~((np.abs(x + 3.1) < .11) & (np.abs(z - 2.93) < .06))   # two have fallen off
plates('tiles', half, np.arange(.21, HIGH - .02, .1), .0986, .0486, WALL - .0065, .0065, M['glaze'], tilt=.0042, out=.0007, keep=gone); box('plinth', (-W, WALL - .035, 0), (W, WALL, .152), M['base'], .004)
plates('band', np.array([-10.2, -8.16, -6.12, -4.08 + .01, 4.08 - .01, 6.12, 8.16, 10.2]) + np.array([0, 0, 0, .0, .0, 0, 0, 0]), [2.40], 1.0165, .322, WALL - .042, .04, M['red'], tilt=.0008, edge=.010)
b = pipe('bolt', (0, 0, 0), (0, -.006, 0), .011, M['steel'], 14); copies(b, [(c + sx * .97, WALL - .042, 2.40 + sz * .282) for c in (-10.2, -8.16, -6.12, -4.07, 4.07, 6.12, 8.16, 10.2) for sx in (-1, 0, 1) for sz in (-1, 1)])

# the name: a box of red perspex with tubes in it, and white letters
X = 3.02; box('case', (-X, WALL - .135, 2.075), (X, WALL, 2.725), M['zinc'], .006)
mesh('perspex', [(-X + .03, WALL - .137, 2.103), (X - .03, WALL - .137, 2.103), (X - .03, WALL - .137, 2.697), (-X + .03, WALL - .137, 2.697)], [(0, 1, 2, 3)], perspex('perspex', (6, .6), (0, 2.40), (1., .030, .016), .62, 'sign'))
for a, c in (((-X, WALL - .150, 2.075), (X, WALL - .12, 2.106)), ((-X, WALL - .150, 2.694), (X, WALL - .12, 2.725)), ((-X, WALL - .150, 2.075), (-X + .031, WALL - .12, 2.725)), ((X - .031, WALL - .150, 2.075), (X, WALL - .12, 2.725))): box('trim', a, c, M['steel'], .003)
word('NITROUS', 3.05, (0, WALL - .140, 2.40), lamp('letters', (1., .955, .90), 3.4, 'sign'))

# ---------- the lamps along the wall, the pipes and the ceiling ----------
LZ = 2.985; spots = sorted([s * (.86 + 1.72 * i) for i in range(6) for s in (-1, 1)]); dead = {-6.02, 5.5}   # one row along the wall, and one over the heads of those who wait at the edge
for i, (x, LY) in enumerate([(x, 7.50) for x in spots] + [(x + .34, 4.75) for x in spots]):
    box('case%d' % i, (x - .80, LY - .036, LZ + .022), (x + .80, LY + .036, LZ + .078), M['white'], .008)
    for e in (-1, 1): box('end', (x + e * .775 - .014, LY - .017, LZ - .020), (x + e * .775 + .014, LY + .017, LZ + .026), M['white'], .003); pipe('rod', (x + e * .55, LY, LZ + .07), (x + e * .55, LY, HIGH), .0045, M['steel'], 8)
    off = any(abs(x - d) < .1 for d in dead); pipe('tube', (x - .755, LY, LZ), (x + .755, LY, LZ), .013, M['white'] if off else lamp('tube%d' % i, (1., .985, .905) if i % 5 else (1., .95, .84), 46. * (1 if i % 5 else .82), 'tubes'), 16)
box('ceiling', (-W, EDGE - .35, HIGH), (W, WALL + .1, HIGH + .2), M['concrete']); box('beam', (-W, EDGE - .35, HIGH - .16), (W, EDGE - .05, HIGH), M['concrete'], .01)
for y, z, r, m, gap in ((7.98, 3.255, .030, 'zinc', 1.25), (7.90, 3.275, .017, 'zinc', 1.25), (7.05, 3.255, .050, 'hydrant', 2.1), (6.62, 3.30, .022, 'black', 1.25), (6.56, 3.30, .022, 'black', 1.25)):
    pipe('pipe', (-W, y, z), (W, y, z), r, M[m]); c = box('clamp', (-.016, -r - .006, -r - .006), (.016, r + .006, HIGH - z), M['steel'], .003); copies(c, [(x, y, z) for x in np.arange(-W + .4, W, gap)])
h = pipe('head', (0, 0, 0), (0, 0, -.055), .012, M['steel'], 12); copies(h, [(x, 7.05, 3.21) for x in np.arange(-W + 1.1, W, 3.1)])
for x, z in ((-5.35, 3.12), (3.35, 3.12), (8.3, 3.12)): box('junction', (x - .07, WALL - .062, z - .055), (x + .07, WALL - .005, z + .055), M['zinc'], .006); pipe('drop', (x, WALL - .025, z + .05), (x, WALL - .025, HIGH), .011, M['zinc'], 10)

# ---------- the floor ----------
box('slab', (-W, EDGE + .02, -.25), (W, WALL, -.012), M['dark']); plates('stones', np.arange(-W + .3, W, .6), -np.arange(5.302 + .29, WALL, .58)[::-1], .2985, .2885, 0, .012, M['floor'], tilt=.0011, out=.0008, edge=.003, up=True)
for o in [bpy.data.objects['stones']]: me = o.data; v = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); v[:, 1] *= -1; me.vertices.foreach_set('co', v.ravel()); me.flip_normals(); me.update()
def kerb(y0, y1, way):   # the edge: light stone with a white line, then the knobbly strip
    n = int(2 * W / 1.2); lo, hi = sorted((y0, y1)); xs = -W + 1.2 * (np.arange(n) + .5)
    for x in xs: box('kerb', (x - .598, lo, -.10), (x + .598, hi, rng.uniform(-.0008, .0008)), M['kerb'], .007)
line = Paint('line'); wear = line.noise(26, 8, .72); M['line'] = line.body(line.mix((.60, .59, .54), (.20, .20, .185), line.step(wear, .50, .62)), .7); worn = Paint('strip'); w = worn.noise(17, 8, .7); x, y, z = worn.xyz(); top = worn.step(z, .0005, .0045); k = worn.mix((.44, .335, .115), (.185, .150, .075), worn.step(w, .42, .68)); k = worn.mix(worn.tint(k, worn.step(worn.near(.03), .25, 1., .35, 1.)), (.50, .455, .34), worn.mul(top, worn.step(w, .40, .60, .75, .1))); M['strip'] = worn.body(k, worn.step(w, .35, .7, .42, .75), worn.bump(worn.noise(260, 4, .7), .0008))
def strip(y0, name):
    xs = np.arange(-W + .2, W, .4); 
    for x in xs: box(name, (x - .1985, y0, -.05), (x + .1985, y0 + .397, -.0012), M['strip'], .002)
    g = np.arange(6) * .0667 + .0333; X, Y = np.meshgrid(np.concatenate([x - .2 + g for x in xs]), y0 + g); X, Y = X.ravel(), Y.ravel(); a = np.linspace(0, 2 * math.pi, 12, endpoint=False); ring = lambda r, z: np.stack([X[:, None] + r * np.cos(a), Y[:, None] + r * np.sin(a), np.full((len(X), 12), z)], 2); V = np.concatenate([ring(.0148, -.0014), ring(.0125, .0032), ring(.0088, .0045)], 1); f = [(r * 12 + i, r * 12 + (i + 1) % 12, (r + 1) * 12 + (i + 1) % 12, (r + 1) * 12 + i) for r in range(2) for i in range(12)]; n = len(X)
    F = (np.array(f)[None] + np.arange(n)[:, None, None] * 36).reshape(-1, 4).tolist() + (np.arange(24, 36)[None] + np.arange(n)[:, None] * 36).tolist(); o = mesh(name + 'knobs', V.reshape(-1, 3), F, M['strip'], True)
kerb(EDGE, 4.898, 1); strip(4.901, 'strip'); mesh('line', [(-W, 4.60, .0014), (W, 4.60, .0014), (W, 4.70, .0014), (-W, 4.70, .0014)], [(0, 1, 2, 3)], M['line'])
kerb(1.15, .752, -1); strip(.352, 'strip2'); mesh('line2', [(-W, 1.0, .0014), (W, 1.0, .0014), (W, 1.10, .0014), (-W, 1.10, .0014)], [(0, 1, 2, 3)], M['line']); box('own', (-W, -4, -.3), (W, .35, 0), M['floor'])
box('under', (-W, EDGE + .16, BED - .2), (W, EDGE + .3, -.10), M['dark']); box('under2', (-W, .9, BED - .2), (W, 1.02, -.10), M['dark']); pipe('cable', (-W, EDGE + .13, -.42), (W, EDGE + .13, -.42), .024, M['black'], 10); pipe('cable2', (-W, EDGE + .13, -.50), (W, EDGE + .13, -.50), .018, M['black'], 10)

# ---------- the track ----------
box('bed', (-W, 1.0, BED - .3), (W, EDGE + .2, BED), M['ballast']); sl = box('sleeper', (-.12, 1.55, BED - .1), (.12, 4.15, BED + .035), M['dark'], .012); copies(sl, [(x, 0, 0) for x in np.arange(-W, W, .62)])
for y in (2.13, 3.57): box('foot', (-W, y - .062, BED + .035), (W, y + .062, BED + .05), M['rust'], .004); box('web', (-W, y - .010, BED + .05), (W, y + .010, BED + .16), M['rust']); box('rail', (-W, y - .034, BED + .155), (W, y + .034, BED + .195), M['rail'], .008)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=.030); peb = bpy.context.object; peb.data.materials.append(M['ballast']); co = np.empty(len(peb.data.vertices) * 3, 'f'); peb.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3) * (1 + .28 * rng.standard_normal((len(co) // 3, 1))) * (1.25, 1., .75); peb.data.vertices.foreach_set('co', co.ravel()); peb.data.update()
V0 = co; F0 = np.array([list(q.vertices) for q in peb.data.polygons]); n = 9000; px, py = rng.uniform(-W, W, n), rng.uniform(1.1, 4.4, n); a, s = rng.uniform(0, 6.28, n), rng.uniform(.5, 1.25, n); R = np.stack([np.stack([np.cos(a), -np.sin(a), a * 0], 1), np.stack([np.sin(a), np.cos(a), a * 0], 1), np.stack([a * 0, a * 0, a * 0 + 1], 1)], 1); P = np.einsum('nij,vj->nvi', R, V0) * s[:, None, None] + np.stack([px, py, np.full(n, BED + .012)], 1)[:, None]; mesh('pebbles', P.reshape(-1, 3), (F0[None] + np.arange(n)[:, None, None] * len(V0)).reshape(-1, 3), M['ballast'], rnd=np.repeat(rng.random(n), len(F0))); bpy.data.objects.remove(peb)

# ---------- things that stand and lie around ----------
def bench(x0, x1, y):
    for i, (dy, z) in enumerate([(-.42, .438), (-.375, .446), (-.33, .448), (-.285, .446), (-.24, .442), (-.195, .438), (-.15, .436), (-.105, .446), (-.072, .478), (-.055, .520), (-.042, .565), (-.030, .610), (-.018, .655), (-.006, .700)]): pipe('bar%d' % i, (x0, y + dy, z), (x1, y + dy, z), .0125, M['steel'], 14)
    for x in (x0 + .10, (x0 + x1) / 2, x1 - .10): box('leg', (x - .018, y - .30, 0), (x + .018, y - .22, .43), M['black'], .006); box('arm', (x - .018, y - .43, .405), (x + .018, y - .07, .430), M['black'], .006); box('back', (x - .018, y - .085, .405), (x + .018, y - .030, .70), M['black'], .006); box('plate', (x - .06, y - .34, 0), (x + .06, y - .18, .010), M['black'], .003)
bench(-5.55, -3.55, 8.02)
def frame(x, z, wx, wz, inside):
    for a, c in (((x - wx, WALL - .055, z - wz), (x + wx, WALL - .01, z - wz + .04)), ((x - wx, WALL - .055, z + wz - .04), (x + wx, WALL - .01, z + wz)), ((x - wx, WALL - .055, z - wz), (x - wx + .04, WALL - .01, z + wz)), ((x + wx - .04, WALL - .055, z - wz), (x + wx, WALL - .01, z + wz))): box('frame', a, c, M['zinc'], .004)
    q = inside; q_ = mesh('poster', [(x - wx, WALL - .022, z - wz), (x + wx, WALL - .022, z - wz), (x + wx, WALL - .022, z + wz), (x - wx, WALL - .022, z + wz)], [(0, 1, 2, 3)], q)
p = Paint('poster'); x, y, z = p.xyz(); g = p.step(p.add(z, p.mul(p.noise(1.6, 4), .55)), .85, 2.05); c = p.mix((.012, .008, .020), (.42, .014, .020), g); c = p.mix(c, (.55, .19, .10), p.step(p.add(z, p.mul(p.noise(2.4, 6, .6), .8)), 1.95, 2.35)); frame(4.55, 1.30, .60, .60, p.body(p.tint(c, p.step(p.noise(6, 6), .3, .7, .8, 1.05)), .32, coat=1.))
word('N', .50, (4.55, WALL - .0235, 1.30), plain('ink', (.60, .58, .54), .45), .0003)
def bin_(x, y): pipe('bin', (x, y, .05), (x, y, .74), .185, M['steel'], 40); pipe('lid', (x, y, .74), (x, y, .775), .198, M['black'], 40); pipe('foot', (x, y, 0), (x, y, .05), .165, M['black'], 40)
bin_(5.78, 7.86); box('hose', (-6.98, WALL - .16, .82), (-6.42, WALL - .01, 1.52), M['hydrant'], .010); box('glass', (-6.93, WALL - .166, .87), (-6.47, WALL - .158, 1.47), M['black'], .004)
def cam_(x): box('mount', (x - .025, 7.62, 3.10), (x + .025, 7.67, HIGH), M['white'], .004); box('eye', (x - .045, 7.42, 3.05), (x + .045, 7.66, 3.13), M['white'], .012)
cam_(-2.62)
def scraps(n):   # small litter, most of it against the wall and in the corners
    for i in range(n):
        x = rng.uniform(-8, 8); y = 8.12 - abs(rng.normal(0, .35)) if i % 4 else rng.uniform(5.4, 8.); s = rng.uniform(.010, .030)
        if i % 3 == 0: a = rng.uniform(0, 6.28); u, v = np.array([math.cos(a), math.sin(a)]) * s, np.array([-math.sin(a), math.cos(a)]) * s * rng.uniform(.4, 1.6); mesh('slip', [(x + u[0] * i_ + v[0] * j, y + u[1] * i_ + v[1] * j, .0012 + rng.uniform(0, .006)) for i_, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)], M['paper'])
        else: bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=s * .6, location=(x, y, s * .32)); o = bpy.context.object; c = np.empty(len(o.data.vertices) * 3, 'f'); o.data.vertices.foreach_get('co', c); o.data.vertices.foreach_set('co', (c.reshape(-1, 3) * (1 + .30 * rng.standard_normal((len(c) // 3, 1))) * (1.3, 1, .62)).ravel()); o.data.materials.append(M['paper'] if i % 2 else M['black'])
scraps(64)

# ---------- the four of them, only as shadows ----------
crowd = []
def limb(a, b, r0, r1):
    a, b = [Vector((p[0], -p[2], p[1])) for p in (a, b)]; o = pipe('limb', a, b, 1, M['white'], 14); v = o.data.vertices
    for i, q in enumerate(v): c = a if i < 14 else b; q.co = c + (q.co - c) * (r0 if i < 14 else r1)
    crowd.append(o)
    for c, r in ((a, r0), (b, r1)): bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=r, location=c); bpy.context.object.data.materials.append(M['white']); crowd.append(bpy.context.object)
for i, j in enumerate(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'people.json')))):
    for s in 'LR': limb(j['leg' + s], j['shin' + s], .092, .066); limb(j['shin' + s], j['foot' + s], .066, .056); limb(j['foot' + s], j['toe' + s], .050, .040); limb([j['foot' + s][0], .036, j['foot' + s][2] - .05], j['toe' + s], .036, .032); limb(j['arm' + s], j['fore' + s], .058, .046); limb(j['fore' + s], j['hand' + s], .046, .036); h, f = j['hand' + s], j['fore' + s]; limb(h, [h[k] + (h[k] - f[k]) * .42 for k in range(3)], .036, .020); limb([j['arm' + s][0], 1.42, j['arm' + s][2]], j['spine3'], .070, .13)
    limb(j['hips'], j['spine1'], .150, .140); limb(j['spine1'], j['spine3'], .140, .160); limb(j['spine3'], j['neck'], .150, .062); limb(j['neck'], [j['head'][0], j['head'][1] + .10, j['head'][2]], .062, .108 if i == 0 else .140)
for o in crowd: o.visible_camera = False; o.visible_glossy = False

# ---------- the softbox and what little comes from our side ----------
area('softbox', (-3.5, 4.3, 2.6), (.3, 5.8, 1.0), (1.8, 1.0), 49, (1., .965, .915), 'key'); area('fill', (3.4, -.4, 2.3), (0, 6.2, .9), (2.6, 1.8), 14, (.80, .90, 1.), 'key')

# ---------- the picture ----------
TX, TY = {'wide': (.72, .40), 'tall': (.40, .80)}[SHAPE]; look((0, -1.05, 1.18), TX, TY, WIDE); ready(SAMPLES); print('BUILT  %d things, %.0f s' % (len(S.objects), time.time() - T0))
if os.environ.get('SAVE'): bpy.ops.wm.save_as_mainfile(filepath=os.environ['SAVE'], compress=True)
for name in LIGHTS:
    lit = name.split('+'); switch(lit)
    for o in crowd: o.hide_render = 'alone' in lit
    take(OUT + '-' + name)
