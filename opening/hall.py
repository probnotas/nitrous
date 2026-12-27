# hall.py OUT WIDE SAMPLES SHAPE HOW Z...   The long hall he walks through, photographed from the places the page's camera passes: Z, metres towards us. OUT-Z.npy each.
# SHAPE: wide, or tall (a phone). HOW: full, dull or relief, see Paint.how in kit.py. Where the rows of lamps hang is in lamps.json, which the page reads as well.
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from stuff import *
A = sys.argv[sys.argv.index('--') + 1:]; OUT, WIDE, SAMPLES, SHAPE, HOW, PLACES = A[0], int(A[1]), int(A[2]), A[3], A[4], A[5:]; T0 = time.time(); Paint.how = '' if HOW == 'full' else HOW
HALF, HIGH, FAR, NEAR = 5.6, 2.9, 48., -8.; L = json.load(open(HERE + '/lamps.json'))['hall']; M = common()
M.update(dark_panel=enamel('dark_panel', (.040, .052, .055)), blue=enamel('blue', (.022, .036, .080)), red=enamel('red', (.43, .010, .009)), pale=enamel('pale', (.42, .43, .39)), floor=stone('floor', (.026, .029, .029), (.060, .064, .062), (.05, .24), slabs=(1.2, .6, .6, 0.)), skirt=stone('skirt', (.022, .023, .023), (.040, .042, .041), (.10, .35)))
rows = [(L['from'] + i, a, b) for i, (a, b) in enumerate(L['ends'])]; every = L['every']   # row k hangs at z = k * 2.5 on the page, so at y = -k * 2.5 here

# the floor: big dark slabs, polished by many feet
box('slab', (-HALF, NEAR, -.3), (HALF, FAR, -.012), M['dark']); plates('stones', np.arange(-HALF + .2, HALF + .5, 1.2), -np.arange(NEAR + .3, FAR, .6)[::-1], .5985, .2985, 0, .012, M['floor'], tilt=.0010, out=.0006, edge=.003, up=True)
me = bpy.data.objects['stones'].data; v = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); v[:, 1] *= -1; me.vertices.foreach_set('co', v.ravel()); me.flip_normals(); me.update()

# the walls: enamel sheets in steel channels, a steel rail to hold on to, a kick plate, and lit boxes
def wall(side, colours):
    X = side * HALF; n = int((FAR - NEAR) / 1.25); face = lambda y, z, d: (X - side * d, y, z)
    for i in range(n):
        y = NEAR + 1.25 * (i + .5); m = M[colours(i)]; t = rng.normal(0, .0016, 2); q = [(-1, .20), (1, .20), (1, HIGH - .16), (-1, HIGH - .16)]; w = .615; e = .012; v = []
        for inn, d in ((e, .030), (e * .4, .0275), (0, .020), (0, .0)): v += [face(y + s * (w - inn), z + (inn if z < 1 else -inn), d + (s * t[0] + (z - 1.5) * t[1] if d > .01 else 0)) for s, z in q]
        f = [(0, 1, 2, 3)] + [(r_ * 4 + j, (r_ + 1) * 4 + j, (r_ + 1) * 4 + (j + 1) % 4, r_ * 4 + (j + 1) % 4) for r_ in range(3) for j in range(4)]; f = [q_[::-1] for q_ in f] if side < 0 else f; mesh('sheet', v, f, m, rnd=[rng.random()] * len(f))
        for z in (.26, 1.0, 1.9, HIGH - .22):
            for s in (-1, 1): o = pipe('screw', face(y + s * .585, z, .028), face(y + s * .585, z, .034), .0075, M['steel'], 10)
    box('kick', (min(X, X - side * .034), NEAR, 0), (max(X, X - side * .034), FAR, .185), M['brushed'], .004); box('gap', (min(X, X - side * .004), NEAR, 0), (max(X, X - side * .004), FAR, HIGH), M['black'])
    pipe('rail', face(NEAR, .92, .105), face(FAR, .92, .105), .021, M['steel'], 18); a = pipe('arm', face(0, .92, .105), face(0, .87, .02), .008, M['steel'], 10); copies(a, [(0, y, 0) for y in np.arange(NEAR + .6, FAR, 1.25)])
    box('cove', (min(X, X - side * .12), NEAR, HIGH - .13), (max(X, X - side * .12), FAR, HIGH), M['zinc'], .006)
    for d, z, r_, m in ((.17, HIGH - .06, .028, 'zinc'), (.235, HIGH - .05, .016, 'black'), (.275, HIGH - .05, .016, 'black')): pipe('pipe', face(NEAR, z, d), face(FAR, z, d), r_, M[m]); c = box('clamp', (X - side * d - r_ - .005, -.014, z - r_ - .005), (X - side * d + r_ + .005, .014, HIGH), M['steel'], .003); copies(c, [(0, y, 0) for y in np.arange(NEAR + .8, FAR, 1.25)])
wall(-1, lambda i: 'red' if i % 8 in (3, 4) else 'dark_panel' if i % 8 != 7 else 'pale'); wall(1, lambda i: 'red' if i % 8 in (0, 1) else 'dark_panel' if i % 8 != 5 else 'blue')
def lightbox(side, y, w=1.5, h=1.72, z=1.44, letter='N', color=(1., .050, .028), bright=1.15):
    X = side * HALF; f = lambda y_, z_, d: (X - side * d, y_, z_); a = [(y - w / 2, z - h / 2), (y + w / 2, z - h / 2), (y + w / 2, z + h / 2), (y - w / 2, z + h / 2)]
    box('case', (min(X, X - side * .14), y - w / 2 - .035, z - h / 2 - .035), (max(X, X - side * .14), y + w / 2 + .035, z + h / 2 + .035), M['zinc'], .008); mesh('front', [f(p, q, .1425) for p, q in a], [(0, 1, 2, 3)] if side > 0 else [(3, 2, 1, 0)], perspex('front%.0f%d' % (y, side), (w, h), (y, z), color, bright, 'all', .5, True))
    if letter: word(letter, .80, (X - side * .1445, y, z), lamp('ink%.0f%d' % (y, side), (1., .95, .90), 2.6, 'all'), .001, turn=-side * math.pi / 2)
for side, y in ((-1, 5.6), (1, 9.4), (-1, 15.6), (1, 20.6), (-1, 25.6), (1, 31.6), (-1, 37.6), (1, .6), (-1, -3.4)): lightbox(side, y)

# the ceiling: thin steel fins along the way, and across them long lamps in trays
box('lid', (-HALF, NEAR, HIGH + .32), (HALF, FAR, HIGH + .5), M['black']); fin = np.arange(-HALF + .30, HALF - .28, .115); X_ = fin + rng.normal(0, .0012, len(fin)); v = []; f = []
for i, x in enumerate(X_): b = [(x - .006, NEAR, HIGH), (x + .006, NEAR, HIGH), (x + .006, NEAR, HIGH + .085), (x - .006, NEAR, HIGH + .085)]; k = len(v); v += b + [(p, FAR, q) for p, _, q in b]; f += [(k, k + 1, k + 5, k + 4), (k + 1, k + 2, k + 6, k + 5), (k + 2, k + 3, k + 7, k + 6), (k + 3, k, k + 4, k + 7)]
mesh('fins', v, f, coated('fin', (.115, .125, .122), (.25, .5)), rnd=np.zeros(len(f)))
for y in (.9, 11.7, 24.2): pipe('duct', (-HALF, y, HIGH + .19), (HALF, y, HIGH + .19), .085, M['zinc'], 24)
for k, a, b in rows:
    y = -k * every; box('tray', (a - .03, y - .056, HIGH - .058), (b + .03, y + .056, HIGH + .004), M['white'], .005); n = max(1, round((b - a) / 1.5)); w_ = (b - a) / n
    for i in range(n): m = lamp('lamp%d.%d' % (k, i), (1., .985, .925) if (k + i) % 7 else (1., .955, .86), 21. * (1 if (k * 3 + i) % 11 else .72), 'all'); u = a + w_ * i; box('glow', (u + .022, y - .034, HIGH - .064), (u + w_ - .022, y + .034, HIGH - .054), m, .004)
for x, y in [(-2.35, 3.4), (2.35, 8.4), (-2.35, 13.4), (2.35, 18.4), (-2.35, 28.4), (2.35, 38.4)]: pipe('sprinkler', (x, y, HIGH + .02), (x, y, HIGH - .05), .012, M['steel'], 12); pipe('rose', (x, y, HIGH - .002), (x, y, HIGH - .010), .038, M['white'], 24)
def sign(x, y, w, text): box('sign', (x - w / 2, y - .05, 2.33), (x + w / 2, y + .05, 2.62), M['zinc'], .006); mesh('signfront', [(x - w / 2 + .012, y - .0515, 2.342), (x + w / 2 - .012, y - .0515, 2.342), (x + w / 2 - .012, y - .0515, 2.608), (x - w / 2 + .012, y - .0515, 2.608)], [(0, 1, 2, 3)], perspex('sign%.0f' % y, (w, .27), (x, 2.475), (1., .035, .020), .85, 'all', .62)); word(text, w * .72, (x, y - .0535, 2.475), lamp('text%.0f' % y, (1., .96, .91), 3.2, 'all'), .001); [pipe('hang', (x + s * w * .36, y, 2.62), (x + s * w * .36, y, HIGH + .05), .007, M['steel'], 8) for s in (-1, 1)]
sign(-2.55, 8.75, 1.75, 'NITROUS'); sign(2.4, 23.75, 1.75, 'NITROUS')

# the far end: glass doors with daylight-white behind them
box('end', (-HALF, FAR, 0), (HALF, FAR + .2, HIGH + .4), M['concrete']); mesh('day', [(-2.3, FAR - .02, .02), (2.3, FAR - .02, .02), (2.3, FAR - .02, 2.45), (-2.3, FAR - .02, 2.45)], [(0, 1, 2, 3)], lamp('day', (.86, .94, 1.), 4.6, 'all'))
for x in np.linspace(-2.3, 2.3, 5): box('post', (x - .04, FAR - .10, 0), (x + .04, FAR - .015, 2.5), M['black'], .005)
box('head', (-2.36, FAR - .10, 2.42), (2.36, FAR - .015, 2.52), M['black'], .005); box('push', (-2.3, FAR - .09, .98), (2.3, FAR - .03, 1.06), M['black'], .005)
def scraps(n):
    for i in range(n):
        y = rng.uniform(-3, 26); x = rng.choice([-1, 1]) * (HALF - .08 - abs(rng.normal(0, .5))) if i % 3 else rng.uniform(-5, 5); s = rng.uniform(.010, .028); a = rng.uniform(0, 6.28); u, v = np.array([math.cos(a), math.sin(a)]) * s, np.array([-math.sin(a), math.cos(a)]) * s * rng.uniform(.4, 1.6); mesh('slip', [(x + u[0] * i_ + v[0] * j, y + u[1] * i_ + v[1] * j, .0012 + rng.uniform(0, .006)) for i_, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)], M['paper'])
scraps(60); switch(['all']); area('softbox', (-1.6, -5.2, 2.7), (0, 1.5, .8), (2.4, 1.2), 34, (1., .965, .915), 'all')

ready(SAMPLES, .02)
if HOW == 'relief': y_.use_denoising = False; y_.use_adaptive_sampling = False; y_.max_bounces = 0
print('BUILT  %d things, %.0f s' % (len(S.objects), time.time() - T0))
if os.environ.get('SAVE'): bpy.ops.wm.save_as_mainfile(filepath=os.environ['SAVE'], compress=True)
for z in PLACES: look((.06, -float(z), 1.16), *{'wide': (.72, .40), 'tall': (.40, .80)}[SHAPE], WIDE); take('%s-%s-%s' % (OUT, HOW, z))
