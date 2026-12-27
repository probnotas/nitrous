# film3.py OUTDIR [size]   HIM=him4up   What the opening needs of him, where the light is worked out live and not baked in: his paint alone, which way every thread of him faces (as three.js counts it), and how much light gets into each fold.
# Run with PY, see README. Reads NAME_{col,nor,clean,lit}.npy, writes player-paint.webp, player-relief.webp, player-shade.webp
# CREW=1: the same for the crew, from people/tex/ (crewfilm.py makes the part that bake.py did not)
import sys, os, numpy as np, cv2
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/' + os.environ.get('HIM', 'him4up') + '/'; out = sys.argv[1] + '/'; size = int(sys.argv[2]) if len(sys.argv) > 2 else 2048; tag = os.environ.get('TAG', 'full'); name = os.environ.get('AS', 'player')
G = lambda a: np.where(a < .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-6) ** (1 / 2.4) - .055)
def fill(a, m):   # what lies between the pieces, from what is around it
    if min(a.shape[:2]) < 4: return a
    h, w = a.shape[:2]; k = m[..., None].astype('f'); s = cv2.resize(a * k, ((w + 1) // 2, (h + 1) // 2), interpolation=cv2.INTER_AREA).reshape((h + 1) // 2, (w + 1) // 2, -1); c = cv2.resize(m.astype('f'), ((w + 1) // 2, (h + 1) // 2), interpolation=cv2.INTER_AREA); s = fill(s / np.maximum(c, 1e-5)[..., None], c > 1e-4); return a * k + cv2.resize(s, (w, h), interpolation=cv2.INTER_LINEAR).reshape(h, w, -1) * (1 - k)
def save(n, a, s, q): a = a[::-1]; a = cv2.resize(a, (s, s), interpolation=cv2.INTER_AREA); a = a if a.ndim == 3 and a.shape[2] == 3 else np.repeat(a.reshape(s, s, 1), 3, 2); f = out + name + '-' + n + '.webp'; cv2.imwrite(f, (a[..., ::-1].clip(0, 1) * 255 + .5).astype('u1'), [cv2.IMWRITE_WEBP_QUALITY, q]); print(n, s, os.path.getsize(f) // 1024, 'kB')
if os.environ.get('CREW'):
    T = os.path.dirname(os.path.dirname(P)) + '/tex/crew_'; name = 'crew'; col, nor, clean = [np.load(T + k + '.npy')[::-1].astype('f') for k in ('color', 'nor', 'baked')]; nor = nor * 2 - 1; clean = np.maximum(clean, 0); on = (col.sum(2) > 0) & (np.abs(nor).sum(2) > .3)
    m = (col.sum(2) > 0).astype('f'); b = lambda x: cv2.GaussianBlur(x, (0, 0), 1.6); L = b(clean.mean(2) / np.maximum(col.mean(2), .03) * m) / np.maximum(b(m), 1e-3); clean = col * L[..., None]   # its light was baked with fewer samples: without the grain
else: col = np.load(P + tag + '_col.npy').astype('f'); nor = np.load(P + tag + '_nor.npy').astype('f') * 2 - 1; clean = np.maximum(np.load(P + tag + '_clean.npy').astype('f'), 0); on = (np.load(P + tag + '_lit.npy').sum(2) > 0) & (np.abs(nor).sum(2) > .3)
on = cv2.erode(on.astype('u1'), np.ones((3, 3)), iterations=1 if os.environ.get('CREW') else 2) > 0
nor /= np.maximum(np.linalg.norm(nor, axis=2, keepdims=True), 1e-3)
# how much light a spot got, next to what it would have got out in the open facing the same way: that is worked out from the best lit spots of each direction
L = clean.mean(2) / np.maximum(col.mean(2), .03); x, y, z = nor[..., 0], nor[..., 1], nor[..., 2]; use = on & (col.mean(2) > .35); i = np.flatnonzero(use)[::37]; B = lambda x, y, z: np.stack([np.ones_like(x), x, y, z, x * y, y * z, x * z, x * x - y * y, 3 * z * z - 1], -1); b = B(*[k.ravel()[i] for k in (x, y, z)]); l = L.ravel()[i]; w = np.ones(len(l))
for _ in range(14): c = np.linalg.lstsq(b * w[:, None], l * w, rcond=None)[0]; d = l - b @ c; w = np.where(d > 0, 1., .22)
open_ = np.maximum((B(x.ravel(), y.ravel(), z.ravel()) @ c).reshape(L.shape), .12); shade = np.clip(L / open_, 0, 1.15) / 1.15; print('OPEN from above %.2f, from the side %.2f, from below %.2f, a spot gets %.2f of it' % (*[float(B(*[np.array(v, float) for v in k]) @ c) for k in ((0, 0, 1), (0, -1, 0), (0, 0, -1))], float((shade * 1.15)[use].mean())))
save('paint', G(fill(col, on)), size, 90); 
# the folds of what they wear (folds.py), on the cloth only: not on the mask, the shoes, the helmet
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from folds import lay
nor = np.stack([nor[..., 0], nor[..., 2], -nor[..., 1]], 2); lo = col.min(2); cloth = cv2.GaussianBlur((np.where(on, lo, 0) > .42).astype('f'), (0, 0), 3 * nor.shape[0] / 2048); cloth = np.clip((cloth - .45) / .4, 0, 1)
if os.environ.get('CREW'):   # their overalls: the folds that drape.py laid. Of what was drawn on them before only the seams and the pockets stay
    N = nor.shape[0]; F = np.load(T + 'fold.npz'); big = lambda a, how=cv2.INTER_LINEAR: cv2.resize(a.astype('f'), (N, N), interpolation=how); g = lambda x, s: cv2.GaussianBlur(x, (0, 0), s); m = F['on'].astype('f'); k = big(fill(np.concatenate([F['nor'], F['open'][..., None]], 2).astype('f'), m > 0)); w = np.clip((g(big(m), 1.5) - .5) / .4, 0, 1)[..., None]
    # what every spot is: piece by piece, as drape.py found out (crew-kind.bin). 1: overalls, 2: hood, 3: collar, 0: helmet, ear cups, strap, face, shoes
    X = T[:-5] + 'crew-'; uv, tri, kind = np.fromfile(X + 'uv.bin', '<f4').reshape(-1, 2), np.fromfile(X + 'tris.bin', '<u4').reshape(-1, 3), np.fromfile(X + 'kind.bin', 'u1'); what = np.full((N, N), 255, 'u1'); q = np.round((np.stack([uv[:, 0], 1 - uv[:, 1]], 1) * N - .5) * 16).astype('i4')
    for c in (0, 3, 1, 2): cv2.fillPoly(what, list(q[tri[kind[tri[:, 0]] == c]]), c, shift=4)
    there = what < 255; full = lambda a: fill(a.astype('f')[..., None], there)[..., 0]; wear = np.clip((full((what > 0) & there) - .35) / .3, 0, 1); hood = np.clip((full(what == 2) - .35) / .3, 0, 1)
    a = on.astype('f'); low = g(nor * a[..., None], 4.) / np.maximum(g(a, 4.), 1e-3)[..., None]; low /= np.maximum(np.linalg.norm(low, axis=2, keepdims=True), 1e-3); new = k[..., :3] / np.maximum(np.linalg.norm(k[..., :3], axis=2, keepdims=True), 1e-3) + (nor - low) * float(os.environ.get('SEAMS', .9)); new /= np.maximum(np.linalg.norm(new, axis=2, keepdims=True), 1e-3); w = w * wear[..., None]; nor = nor * (1 - w) + new * w; nor /= np.maximum(np.linalg.norm(nor, axis=2, keepdims=True), 1e-3)
    # how much light gets in: into the overalls as deep as their folds are, the rest is worked out live. On the hood also the shadow of the helmet, as it was baked, but without its grain
    b = on * (what == 2) + 1e-6; under = g(shade * b, 15) / g(b, 15); even = float(np.median(shade[on & (what == 1)])); shade = shade + ((even + (under - even) * hood) * k[..., 3] ** float(os.environ.get('DEEP', .55)) - shade) * wear; print('CLOTH      %.0f%% of what is there, evenly %.2f' % (100 * (wear * there).sum() / there.sum(), even))
else: nor, deep = lay('him', nor, on, cloth, float(os.environ.get('FOLDS', 1))); shade = shade * (1 - .38 * deep); wear = shade
n = fill(nor, on); n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-3); save('relief', n * .5 + .5, size, 93); shade = fill(shade[..., None], on)[..., 0]; save('shade', np.stack([shade, wear if os.environ.get('CREW') else shade, shade], 2), size // 2, 92)   # green, for the crew: what is cloth. Their helmet, ear cups and shoes are not
