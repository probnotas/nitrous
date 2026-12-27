# Turns room.png into surface colour for every object:  python3 layer.py <render.npy> <blur px> [first]
import json, sys, numpy as np, cv2
R_ = '../renders/'; lay = json.load(open(R_ + '_layout.json')); d = np.load(R_ + '_id.npz'); ID, ZZ, CC, SL, names = d['id'], d['z'], d['c'].astype('f4'), d['slot'], list(d['names'])
IH, IW = ID.shape; AW, AH = lay['AW'], lay['AH']; sig = float(sys.argv[2]); first = len(sys.argv) > 3
s = cv2.imread('../../room.png')[..., ::-1].astype('f4') / 255; P = np.where(s <= .04045, s / 12.92, ((s + .055) / 1.055) ** 2.4).astype('f4')
R = np.load(R_ + sys.argv[1]).astype('f4'); R = R if R.shape[:2] == (IH, IW) else cv2.resize(R, (IW, IH), interpolation=cv2.INTER_LINEAR); R = np.maximum(R, 1e-3)
old = np.load(R_ + '_A.npy').astype('f4'); A = np.zeros((AH, AW, 4), 'f4'); Z = np.zeros((AH, AW), 'f4'); F0 = np.load(R_ + '_F.npy').astype('f4'); F = np.zeros((AH, AW), 'f4')
GM = float(np.exp(np.median(np.log(np.maximum(P.mean(2), 1e-3) / R.mean(2).clip(1e-3)))))
lum = lambda c: c @ np.array([.2126, .7152, .0722], 'f4')
def fill(C, W):                                                     # spread known colour into the gaps, coarse to fine
    cs, ws = [C * W[..., None]], [W.astype('f4')]
    while min(ws[-1].shape) > 2: h, w = ws[-1].shape; sz = ((w + 1) // 2, (h + 1) // 2); cs.append(cv2.resize(cs[-1], sz, interpolation=cv2.INTER_AREA)); ws.append(cv2.resize(ws[-1], sz, interpolation=cv2.INTER_AREA))
    tot = ws[-1].sum(); v = np.broadcast_to(cs[-1].reshape(-1, 3).sum(0) / max(tot, 1e-6), cs[-1].shape).astype('f4')
    for c, w in zip(cs[::-1], ws[::-1]):
        up = v if v.shape == c.shape else cv2.resize(v, (c.shape[1], c.shape[0]), interpolation=cv2.INTER_LINEAR); a = np.clip(w * 4, 0, 1)[..., None] if c is not cs[0] else w[..., None]; v = c / np.maximum(w, 1e-6)[..., None] * a + up * (1 - a)
    return v
def nblur(X, W, sg): k = lambda a: cv2.GaussianBlur(a, (0, 0), sg); w = k(W.astype('f4')); return k(X * W[..., None]) / np.maximum(w, 1e-4)[..., None]
cab = np.isin(ID, [i for i, n in enumerate(names) if n.startswith(('SM_Cable', 'SM_Patch', 'SM_Mixer_Lead'))]); cab = cv2.distanceTransform((~cab).astype('u1'), cv2.DIST_L2, 5) < 2.6
BIG = {'SM_Floor': (6., .09, 15.), 'SM_Walls': (7., .05, 20.), 'SM_Ceiling': (4., .08, 10.)}      # distance kept from objects, what counts as a stranger, how smooth
SOFT = {'SM_Hose': 5., 'SM_Tape_Machine_Grille': 7.}
own = np.zeros(ID.shape, bool)                                      # small parts that keep their own paint: casters, bench feet
for n, ms in lay['mats'].items():
    for i, mt in enumerate(ms):
        if mt == 'Caster' or (n == 'SM_Workbench' and mt in ('Steel_Dark', 'Latch_Dark')): own |= (ID == names.index(n)) & (SL == i)
for n, (x0, y0, w, h, ax, ay) in lay['items'].items():
    k = names.index(n); m = ID == k
    fx0, fy0, fx1, fy1 = max(x0, 0), max(y0, 0), min(x0 + w, IW), min(y0 + h, IH); sl = (slice(fy0, fy1), slice(fx0, fx1)); dst = (slice(fy0 - y0, fy1 - y0), slice(fx0 - x0, fx1 - x0))
    if m[sl].sum() < 6: continue
    big = BIG.get(n); soft = next((v for q, v in SOFT.items() if n.startswith(q)), 0); e = big[0] if big else (2.0 if soft else 2.3 if n in ('SM_Records_Table', 'SM_Synth_Case', 'SM_Mixer', 'SM_Speaker_Left_Stand', 'SM_Speaker_Right_Stand') else 1.7)
    D = cv2.distanceTransform(m.astype('u1'), cv2.DIST_L2, 5)[sl]; T = D > np.minimum(e, cv2.dilate(D, np.ones((7, 7), 'u1')) * .55); T &= m[sl]
    if not big:                                                     # stay further away from things standing in front
        zd = cv2.dilate(np.where(m, ZZ, 0).astype('f4'), np.ones((9, 9), 'u1')); occ = ~m & (zd > 0) & (ZZ < zd - .06); Do = cv2.distanceTransform((~occ).astype('u1'), cv2.DIST_L2, 5)[sl]; T &= Do > np.minimum(1.1 if n.startswith('SM_Desk') else 2.8, cv2.dilate(D, np.ones((11, 11), 'u1')) * .75)
    if (T & ~cab[sl]).sum() > 20: T &= ~cab[sl]
    T &= ~own[sl]
    if n.endswith('_Stand'): T &= lum(P[sl]) < .14                  # black parts: ignore the bright floor right beside them
    if n == 'SM_Synth_Case': T &= lum(P[sl]) < .42
    if n == 'SM_Synth_Case': yy, xx = np.mgrid[fy0:fy1, fx0:fx1]; T &= ~((xx > 292) & (yy > 414))      # the photo is all cables here
    if n == 'SM_Synth_Panels': T &= (np.arange(fx0, fx1) < 251)[None]
    p, r = P[sl], R[sl]; a = old[ay + fy0 - y0:ay + fy1 - y0, ax + fx0 - x0:ax + fx1 - x0, :3]
    sg = soft or (0 if first else sig)
    if big and not first: T &= np.load(R_ + '_ok_' + n + '.npy'); sg = big[2]
    if sg: q = fill(np.where(T[..., None], nblur(p, T, sg) / np.maximum(nblur(r, T, sg), 1e-4), 1.), T)
    else: q = p / r
    if not first: q = np.maximum(q / GM, 1e-4) ** .85 * GM ** .43     # light bounces around the room, so shift the overall level only part way
    if sig < 1 and not first and not big and not soft: q = np.clip(q, .6, 1.6)
    C = np.clip(a * q, .0025, .95)
    if n.startswith('SM_Hose'): C = C * np.minimum(1, .74 / C.max(2, keepdims=True))     # keep the blue where the hose sits in shade
    gz = T & (CC[sl] < .42)
    if not big and not soft and gz.sum() > 60: b4 = nblur(C, gz, 16. if n == 'SM_Desk_Top' else 4.); C = np.where((m[sl] & (CC[sl] < .42))[..., None], np.where(np.isfinite(b4), b4, C), C)   # seen edge on: keep the tone, not stretched pixels
    if big and first:                                               # drop things the photo shows but this surface isn't
        L = np.log(np.maximum(lum(C), 1e-3)); L = fill(np.dstack([L] * 3), T)[..., 0]; c0 = np.median(L[T]); u = np.clip((L - c0) * 160 + 128, 0, 255).astype('u1'); med = cv2.medianBlur(cv2.medianBlur(u, 61), 61).astype('f4'); bad = np.abs(u - med) / 160 > big[1]
        T &= cv2.dilate(bad.astype('u1'), np.ones((5, 5), 'u1')) == 0
    if big and first: np.save(R_ + '_ok_' + n + '.npy', T)
    if big and first: b4 = nblur(C, T, big[2]); T = T & np.isfinite(b4).all(2); C = np.where(T[..., None], b4, C)      # plain surfaces only take the tone from the photo, reflections come from the real floor
    if big and not first: T = np.ones_like(T)                       # already filled in
    if not first:                                                   # where paint can't get bright enough, add a little glow
        f = F0[ay + fy0 - y0:ay + fy1 - y0, ax + fx0 - x0:ax + fx1 - x0] + .8 * np.where((lum(C) > .90) | (F0[ay + fy0 - y0:ay + fy1 - y0, ax + fx0 - x0:ax + fx1 - x0] > .002), lum(p) - lum(r), 0) * m[sl]; f = nblur(np.dstack([f] * 3), T, 12. if big else 4.)[..., 0]; F[ay + fy0 - y0:ay + fy1 - y0, ax + fx0 - x0:ax + fx1 - x0] = np.nan_to_num(np.clip(f, 0, .6)) * cv2.dilate(m[sl].astype('u1'), np.ones((3, 3), 'u1'))
    full = np.zeros((h, w, 3), 'f4'); W = np.zeros((h, w), bool); full[dst] = C; W[dst] = T; v = fill(full, W)
    if big: v = cv2.GaussianBlur(v, (0, 0), big[2] / 2)
    dist = cv2.distanceTransform((~W).astype('u1'), cv2.DIST_L2, 5)
    if big: fr = np.ones((h, w), 'u1'); fr[dst] = 0; al = np.clip(1 - (cv2.distanceTransform(fr, cv2.DIST_L2, 5) - 2) / 56, 0, 1)
    else: al = np.clip(1 - (dist - 4) / 9, 0, 1)
    if n == 'SM_Synth_Panels': al = al * np.clip((256 - (np.arange(w) + x0)) / 8, 0, 1)[None]
    if own[sl].any(): al = al.copy(); al[dst] = np.where(cv2.dilate((own & m)[sl].astype('u1'), np.ones((3, 3), 'u1')) > 0, 0, al[dst])
    A[ay:ay + h, ax:ax + w, :3] = v; A[ay:ay + h, ax:ax + w, 3] = al
    if not big: z = np.zeros((h, w), 'f4'); z[dst] = np.where(m[sl], ZZ[sl], 0); Z[ay:ay + h, ax:ax + w] = z
tn = {'obj': {}, 'mat': {}}; acc = {}
for n, (x0, y0, w, h, ax, ay) in lay['items'].items():
    k = names.index(n); fx0, fy0, fx1, fy1 = max(x0, 0), max(y0, 0), min(x0 + w, IW), min(y0 + h, IH); sl = (slice(fy0, fy1), slice(fx0, fx1)); a = A[ay + fy0 - y0:ay + fy1 - y0, ax + fx0 - x0:ax + fx1 - x0]
    for i, mt in enumerate(lay['mats'][n]):
        q = (ID[sl] == k) & (SL[sl] == i) & (a[..., 3] > .9)
        if n == 'SM_Floor': q &= (np.arange(fy0, fy1) > IH - 130)[:, None]
        if q.sum() >= 25: v = np.median(a[q][:, :3], 0); tn['obj'].setdefault(n, {})[mt] = [float(x) for x in v]; s_ = acc.setdefault(mt, [np.zeros(3), 0]); s_[0] += v * q.sum(); s_[1] += int(q.sum())
tn['mat'] = {k: [float(x) for x in v[0] / v[1]] for k, v in acc.items()}; json.dump(tn, open(R_ + '_tones.json', 'w'))
np.save(R_ + '_A.npy', A.astype('f2')); np.save(R_ + '_Z.npy', Z.astype('f2')); np.save(R_ + '_F.npy', F.astype('f2'))
err = np.abs(np.log(np.maximum(lum(R), 1e-3) / np.maximum(lum(P), 1e-3))); print('sheet done; before this pass: off by median %.3f, 90%% %.3f, overall %+.3f' % (np.median(err), np.percentile(err, 90), np.median(np.log(np.maximum(lum(R), 1e-3) / np.maximum(lum(P), 1e-3)))))
