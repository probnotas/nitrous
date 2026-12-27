# passage.py OUT WIDE SAMPLES dull|relief [left right floor lid]   The red passage you race down. It repeats itself every three rows of lamps, so one such piece is enough, seen flat from the front without perspective: both walls, the floor and the ceiling.
# The page puts them together again and adds the shine itself, because that depends on where you look from. dull: how they look without it. relief: which way each spot leans and how rough it is.
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from stuff import *
A = sys.argv[sys.argv.index('--') + 1:]; OUT, WIDE, SAMPLES, HOW, WHICH = A[0], int(A[1]), int(A[2]), A[3], A[4:] or ['left', 'right', 'floor', 'lid']; T0 = time.time(); Paint.how = HOW
HALF, HIGH = 3.3, 2.75; L = json.load(open(HERE + '/lamps.json'))['run']; every = L['every']; LONG = every * 3; Y0, Y1 = -LONG, 2 * LONG; M = common()
M.update(red=enamel('red', (.40, .0085, .0075)), deep=enamel('deep', (.028, .030, .031)), floor=stone('floor', (.016, .017, .017), (.040, .042, .041), (.04, .22), slabs=(1.1, 0., .725, 0.)), fin=coated('fin', (.095, .10, .098), (.25, .5)))
again = lambda y: [y - LONG, y, y + LONG]

box('slab', (-HALF, Y0, -.3), (HALF, Y1, -.012), M['dark'])
one = plates('stones', np.arange(-HALF + .55, HALF, 1.1), -(np.arange(6) + .5 + 0)[::-1] * .725, .5485, .361, 0, .012, M['floor'], tilt=.0012, out=.0006, edge=.003, up=True)
def turned(o):   # plates() lays them the other way round
    me = o.data; v = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); v[:, 1] *= -1; me.vertices.foreach_set('co', v.ravel()); me.flip_normals(); me.update()
turned(one); two = plates('stones2', np.arange(-HALF + .55, HALF, 1.1), -(np.arange(6, 12) + .5)[::-1] * .725, .5485, .361, 0, .012, M['floor'], tilt=.0012, out=.0006, edge=.003, up=True); turned(two)
for o in (one, two): copies(o, [(0, 0, 0), (0, -LONG, 0), (0, LONG, 0)])

def wall(side, colours):
    X = side * HALF; face = lambda y, z, d: (X - side * d, y, z)
    for i in range(6):
        t = rng.normal(0, .0022, 2); rn = rng.random(); m = M[colours[i]]
        for y in again(1.45 * (i + .5)):
            q = [(-1, .22), (1, .22), (1, HIGH - .14), (-1, HIGH - .14)]; w = .716; e = .014; v = []
            for inn, d in ((e, .034), (e * .4, .031), (0, .022), (0, .0)): v += [face(y + s * (w - inn), z + (inn if z < 1 else -inn), d + (s * t[0] + (z - 1.4) * t[1] if d > .01 else 0)) for s, z in q]
            f = [(0, 1, 2, 3)] + [(r_ * 4 + j, (r_ + 1) * 4 + j, (r_ + 1) * 4 + (j + 1) % 4, r_ * 4 + (j + 1) % 4) for r_ in range(3) for j in range(4)]; f = [q_[::-1] for q_ in f] if side < 0 else f; mesh('sheet', v, f, m, rnd=[rn] * len(f))
            for z in (.30, 1.05, 1.80, HIGH - .22):
                for s in (-1, 1): pipe('screw', face(y + s * .682, z, .032), face(y + s * .682, z, .040), .009, M['steel'], 10)
    box('gap', (min(X, X - side * .004), Y0, 0), (max(X, X - side * .004), Y1, HIGH), M['black']); box('kick', (min(X, X - side * .040), Y0, 0), (max(X, X - side * .040), Y1, .205), M['brushed'], .004); box('cove', (min(X, X - side * .07), Y0, HIGH - .11), (max(X, X - side * .07), Y1, HIGH), M['zinc'], .005)
    box('line', (min(X, X - side * .046), Y0, .092), (max(X, X - side * .046), Y1, .112), lamp('line%d' % side, (1., .80, .66), 7., 'all'))   # a thin line of light along the foot of the wall
    pipe('rail', face(Y0, .96, .095), face(Y1, .96, .095), .019, M['steel'], 18)
    for y0 in (.35, 1.80, 3.25, 4.70, 6.15, 7.60):
        for y in again(y0): pipe('arm', face(y, .96, .095), face(y, .915, .03), .008, M['steel'], 10)
wall(-1, ['red', 'red', 'red', 'red', 'deep', 'red']); wall(1, ['red', 'deep', 'red', 'red', 'red', 'red'])
def grille(side, y0):   # a vent, with its slats
    X = side * HALF
    for y in again(y0):
        for i in range(9): box('slat', (min(X - side * .034, X - side * .046), y - .30, .42 + i * .035), (max(X - side * .034, X - side * .046), y + .30, .442 + i * .035), M['zinc'], .002)
        box('hole', (min(X - side * .033, X - side * .036), y - .32, .40), (max(X - side * .033, X - side * .036), y + .32, .75), M['black'])
grille(-1, 1.45 * 4.5); grille(1, 1.45 * 1.5)
for side, y0 in ((-1, 1.45 * 1.5), (1, 1.45 * 4.5)):
    for y in again(y0): word('N', .52, (side * (HALF - .0352), y, 1.62), plain('ink', (.62, .61, .57), .35), .0004, turn=-side * math.pi / 2)

box('top', (-HALF, Y0, HIGH + .30), (HALF, Y1, HIGH + .5), M['black']); v = []; f = []
for x in np.arange(-HALF + .20, HALF - .15, .115): b = [(x - .006, Y0, HIGH), (x + .006, Y0, HIGH), (x + .006, Y0, HIGH + .085), (x - .006, Y0, HIGH + .085)]; k = len(v); v += b + [(p, Y1, q) for p, _, q in b]; f += [(k, k + 1, k + 5, k + 4), (k + 1, k + 2, k + 6, k + 5), (k + 2, k + 3, k + 7, k + 6), (k + 3, k, k + 4, k + 7)]
mesh('fins', v, f, M['fin'], rnd=np.zeros(len(f)))
for k in range(-6, 4):   # row k hangs at z = k * 2.9 on the page, so at y = -k * 2.9 here
    a, b = L['ends'][k % 3]; y = -k * every; box('tray', (a - .03, y - .056, HIGH - .058), (b + .03, y + .056, HIGH + .004), M['white'], .005); n = max(1, round((b - a) / 1.5)); w_ = (b - a) / n
    for i in range(n): u = a + w_ * i; g = box('glow', (u + .022, y - .034, HIGH - .064), (u + w_ - .022, y + .034, HIGH - .054), lamp('lamp%d.%d' % (k, i), (1., .985, .925), 24., 'all'), .004)

ready(SAMPLES, .02)
if HOW == 'relief': y_.use_denoising = False; y_.use_adaptive_sampling = False; y_.max_bounces = 0
print('BUILT  %d things, %.0f s' % (len(S.objects), time.time() - T0)); up = math.pi / 2
VIEW = dict(left=((-HALF + .45, LONG / 2, HIGH / 2), (up, 0, up), LONG, HIGH), right=((HALF - .45, LONG / 2, HIGH / 2), (up, 0, -up), LONG, HIGH), floor=((0, LONG / 2, .5), (0, 0, 0), HALF * 2, LONG), lid=((0, LONG / 2, HIGH - .45), (math.pi, 0, 0), HALF * 2, LONG))   # both walls: y runs along the picture. The floor and the ceiling: x does
for n in WHICH: at, turn, across, high = VIEW[n]; flat_on(at, turn, across, high, WIDE if n in ('left', 'right') else round(WIDE * HALF * 2 / LONG), .75); take(OUT + '-' + HOW + '-' + n)
