# folds.py   The folds in what they wear, as real cloth lays them when somebody stands in it: tight ones across at the elbows, behind the knees and above the shoes, long slanting ones down the legs and sleeves, a fan of them from the armpits and from between the legs, gathers at the waist.
# Used by film3.py. Works out how high the cloth lies at every spot of the body (metres, y up, as three.js counts them) and leans the spot's own direction by that.
# tex/him-*.bin, tex/crew-*.bin: where each spot of the picture is on the body, which part it belongs to and which way the plain shape faces there. They come from the page itself (maps_ in site/scripts/clip/_real.js), joints.json too
import os, json, numpy as np, cv2
H = os.path.dirname(os.path.abspath(__file__)); TEX = os.path.dirname(H) + '/tex/'
def maps(who, n):   # (n, n, 3) each, first row at the bottom of the picture like everything in film3.py after it has been read
    out = []
    for k in ('pos', 'part', 'face'):
        a = np.fromfile(TEX + who + '-' + k + '.bin', '<f4'); s = int(round((len(a) / 4) ** .5)); out.append(a.reshape(s, s, 4)[::-1].copy())   # the page reads its pictures from the top
    m = out[0][..., 3] > .5; from_ = lambda a: grow(a[..., :3], m); return [cv2.resize(from_(a), (n, n), interpolation=cv2.INTER_LINEAR) for a in out], cv2.resize(m.astype('f'), (n, n)) > .02
def grow(a, m):   # spread every piece a little over its edge
    a, k = a * m[..., None], m.astype('f')
    for _ in range(6): b = cv2.blur(a, (3, 3)); c = cv2.blur(k, (3, 3)); new = (k < .5) & (c > 1e-4); a[new] = b[new] / c[new][:, None]; k[new] = 1
    return a
def noise(p, size, seed, n=7):   # smooth and never the same, about -1 to 1. size: metres from one hump to the next
    r = np.random.default_rng(seed); d = r.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); f = 2 * np.pi / size * r.uniform(.65, 1.45, n); s = 0
    for i in range(n): s = s + np.sin(p @ (d[i] * f[i]) + r.uniform(0, 6.28))
    return s * (1.35 / n ** .5 / 1.41)
def crest(a): return 1 - np.sqrt(np.sin(a / 2) ** 2 + .025)   # a fold: narrow on top, wide between two of them
step = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); bell = lambda x, w: np.exp(-(x / w) ** 2)
def some(p, size, seed, lo=-.35, hi=.55): return step(noise(p, size, seed), lo, hi)   # not every fold runs all the way
def limb(p, joints):   # along: metres down the limb, turn: how far round it, 0 in front
    a = np.array(joints[0]); along = np.zeros(len(p)); q = np.zeros((len(p), 3)); done = 0; best = np.full(len(p), 1e9); T = np.zeros(len(p))
    for a, b in zip(joints, joints[1:]):
        a, b = np.array(a), np.array(b); L = np.linalg.norm(b - a); u = (b - a) / L; t = np.clip((p - a) @ u, -.25 if done == 0 else 0, L if b is not joints[-1] else L + .2); c = p - a - t[:, None] * u; d = np.linalg.norm(c, axis=1); new = d < best; best[new] = d[new]; along[new] = (done + t)[new]; e1 = np.array([0, 0, 1.]) - u * u[2]; e1 /= np.linalg.norm(e1); e2 = np.cross(u, e1); T[new] = np.arctan2(c @ e2, c @ e1)[new]; done += L
    return along, T
def height(p, part, J, who):
    x = np.abs(p[:, 0]); side = np.where(p[:, 0] < 0, 1, 0); m = np.stack([x, p[:, 1], p[:, 2]], 1); w = p + side[:, None] * np.array([3.1, 1.7, .9])   # left and right share their joints, but no fold is the same on both sides
    arm, leg, head = part[:, 0], part[:, 1], part[:, 2]; y = p[:, 1]; z = p[:, 2]; two = 2 * np.pi; k = {'crew': (1., 1., 1.), 'him': (.62, .50, 0.)}[who]; h = np.zeros(len(p))
    # legs
    L = step(leg, .35, .75) * step(y, .115, .15); s, t = limb(m, [J['legL'], J['shinL'], J['footL']]); back = .5 - .5 * np.cos(t); knee = 1 - 0 * y
    g = .0052 * bell(y - .50, .085) * (.35 + .65 * back) * crest(two * y / .052 + 1.3 * np.sin(t + .6) + 1.5 * noise(w, .13, 1)) * some(w, .10, 2)
    g = g + .0068 * step(y, .36, .17) * crest(two * y / .062 + 1.6 * np.sin(t * 1. + 1.1) + 1.9 * noise(w, .12, 3)) * some(w, .11, 4)
    g = g + .0060 * step(y, .16, .30) * crest(2 * t + two * y / .37 + 2.1 * noise(w, .22, 5)) * some(w, .17, 6) + .0050 * step(y, .2, .4) * crest(2 * t - two * y / .30 + 2.2 * noise(w, .2, 7)) * some(w, .16, 8, -.1, .7)
    d = np.stack([m[:, 0] - .005, y - .845], 1); far = np.hypot(d[:, 0], d[:, 1]); fan = np.arctan2(d[:, 0], -d[:, 1]); g = g + .0062 * step(far, .02, .07) * step(far, .26, .10) * crest(5.2 * fan + 1.7 * noise(w, .12, 9)) * some(w, .12, 10, -.5, .4)
    h += L * g * k[0]
    # sleeves
    A = step(arm, .45, .85); s, t = limb(m, [J['armL'], J['foreL'], J['handL']]); in_ = .5 + .5 * np.cos(t - .5); el = np.linalg.norm(np.array(J['foreL']) - J['armL']); wr = el + np.linalg.norm(np.array(J['handL']) - J['foreL'])
    g = .0050 * bell(s - el, .065) * (.30 + .70 * in_) * crest(two * s / .041 + 1.5 * np.sin(t - .5) + 1.6 * noise(w, .10, 21)) * some(w, .08, 22, -.6, .3)
    g = g + .0040 * step(s, wr - .13, wr - .05) * crest(two * s / .036 + 1.4 * np.sin(t + 2) + 1.7 * noise(w, .09, 23)) * some(w, .08, 24)
    g = g + .0046 * crest(2 * t + two * s / .24 + 2.1 * noise(w, .16, 25)) * some(w, .12, 26) + .0036 * crest(2 * t - two * s / .20 + 2. * noise(w, .15, 27)) * some(w, .12, 28, -.1, .7)
    h += A * g * k[1]
    # body
    B = np.clip(1 - step(leg, .35, .75) - A, 0, 1) * (1 - step(head, .15, .5)) * step(y, 1.50, 1.44); t = np.arctan2(p[:, 0], z + .03); front = .55 + .45 * step(z, -.08, .04); waist = 1.035
    g = .0046 * np.exp(-np.abs(y - waist) / .055) * crest(12 * t + 1.6 * noise(w, .10, 41)) * some(w, .06, 42, -.7, .3)
    g = g + .0060 * bell(y - (waist + .105), .065) * crest(two * y / .066 + 1.5 * np.sin(1.5 * t + 1) + 1.8 * noise(w, .14, 43)) * some(w, .13, 44, -.4, .4)
    d = np.stack([x - (J['armL'][0] - .005), y - 1.335], 1); far = np.hypot(d[:, 0], d[:, 1]); fan = np.arctan2(-d[:, 0], -d[:, 1]); g = g + .0066 * step(far, .01, .05) * step(far, .27, .08) * crest(5. * fan + 1.6 * noise(w, .13, 45)) * some(w, .13, 46, -.5, .4)
    g = g + .0044 * step(y, 1.02, 1.1) * crest(5 * t + two * y / .5 * np.sign(p[:, 0]) + 2.2 * noise(w, .24, 47)) * some(w, .18, 48)
    h += B * g * front * k[2]; return h
# nor: which way each spot faces, on: which spots there are, cloth: which of them are cloth, 0 to 1. Gives the new directions and how deep in a fold each spot lies, 0 to 1
def lay(who, nor, on, cloth, strong=1.):
    n = nor.shape[0]; (pos, part, face), m = maps(who, n); J = json.load(open(H + '/joints.json'))[who]; use = on & m & (cloth > .02); print('FOLDS %s: the two pictures cover the same %.1f%% of spots' % (who, 100 * (on & m).sum() / max((on | m).sum(), 1)))
    P, F, W, C = pos[use].astype('f8'), face[use].astype('f8'), part[use].astype('f8'), cloth[use]; F /= np.maximum(np.linalg.norm(F, axis=1, keepdims=True), 1e-6); up = np.where(np.abs(F[:, 1:2]) < .9, np.array([[0, 1., 0]]), np.array([[1., 0, 0]])); T = np.cross(up, F); T /= np.linalg.norm(T, axis=1, keepdims=True); B = np.cross(F, T); e = .0012
    h = height(P, W, J, who); dT, dB = [(height(P + D * e, W, J, who) - h) / e for D in (T, B)]; k = (strong * C)[:, None]; v = nor[use] - (T * dT[:, None] + B * dB[:, None]) * k; v /= np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-6); out = nor.copy(); out[use] = v; deep = np.zeros(on.shape, 'f'); low = cv2.GaussianBlur
    hi = np.zeros(on.shape, 'f'); hi[use] = h; a = on.astype('f'); mean = low(hi * a, (0, 0), n / 90) / np.maximum(low(a, (0, 0), n / 90), 1e-3); deep[use] = np.clip((mean - hi)[use] / .0032 * C, 0, 1); return out, deep
