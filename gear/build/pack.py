# pack.py SITE [NAME]   Puts the finished pictures into the site: public/gear3d/{gear,table}.webp and scripts/gear/gear.json
import numpy as np, cv2, json, os, sys
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); SITE = os.path.abspath(sys.argv[1]); tag = sys.argv[2] if len(sys.argv) > 2 else 'full'; RAW = R + '/gear/raw/'; OUT = SITE + '/public/gear3d/'; os.makedirs(OUT, exist_ok=True); os.makedirs(SITE + '/scripts/gear', exist_ok=True)
srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - .055)
def fill(a, m):   # what lies between the pieces takes the colour of what is next to it, so no dark lines creep in from far away
    if min(a.shape[:2]) < 4: return a
    h, w = a.shape[:2]; k = m[..., None].astype('f'); s = cv2.resize(a * k, ((w + 1) // 2, (h + 1) // 2), interpolation=cv2.INTER_AREA); c = cv2.resize(m.astype('f'), ((w + 1) // 2, (h + 1) // 2), interpolation=cv2.INTER_AREA); s = fill(s / np.maximum(c, 1e-5)[..., None], c > 1e-4); return a * k + cv2.resize(s, (w, h), interpolation=cv2.INTER_LINEAR) * (1 - k)
f = RAW + tag + '_clean.npy'; a = np.maximum(np.load(f if os.path.exists(f) else RAW + tag + '_lit.npy').astype('f'), 0); on = np.load(RAW + tag + '_nor.npy').astype('f').sum(2) > 0; a = fill(a, on)
TOP = .62; Y = a.max(2); a = a * np.where(Y > TOP, (TOP + (.97 - TOP) * (1 - np.exp(-(Y - TOP) / (.97 - TOP)))) / np.maximum(Y, 1e-6), 1)[..., None]   # the brightest white rolls off gently and keeps its shape
import plan; spots = json.load(open(R + '/gear/spots.json')); K = np.array(spots['panel']); C = plan.R   # plan.py: where everything sits on the two machines
# The faders can move, so what their caps have hidden or shaded on the panel must look like the rest of it. The scale beside a fader repeats, so each spot takes the picture from a few marks further up or down, where no cap was
h_ = len(a); step = (C.SLOT[1] - C.SLOT[0] - .008) / 8; old = a[::-1].astype('f'); b = old.copy(); look = lambda u, v: cv2.remap(old, ((np.stack([u, v, np.ones_like(u)], -1) @ K)[..., 0] * h_ - .5).astype('f'), ((1 - (np.stack([u, v, np.ones_like(u)], -1) @ K)[..., 1]) * h_ - .5).astype('f'), cv2.INTER_LINEAR); back = np.linalg.inv(np.c_[K, [0, 0, 1]])
for u0, y0 in zip(C.CH + [C.MASTER], C.FADE):
    c = np.array([[u0 + p, y0 + q, 1] for p in (-.012, .012) for q in (-.015, .015)]) @ K * h_; x0, x1, y1, y2 = int(c[:, 0].min()), int(c[:, 0].max()) + 1, int(h_ - c[:, 1].max()), int(h_ - c[:, 1].min()) + 1; X_, Y_ = np.meshgrid(np.arange(x0, x1), np.arange(y1, y2)); q = np.stack([(X_ + .5) / h_, 1 - (Y_ + .5) / h_, np.ones(X_.shape)], -1) @ back; u, v = q[..., 0], q[..., 1]
    s_ = np.zeros(X_.shape + (3,)); n = np.zeros(X_.shape)
    for k in range(-9, 10):
        w = v + k * step; ok = (np.abs(w - y0) > .0145) & (w > C.SLOT[0] + .0015) & (w < C.SLOT[1] - .0015); s_ += look(u, w) * ok[..., None]; n += ok
    m = np.clip((.0118 - np.abs(u - u0)) / .0015, 0, 1) * np.clip((.0142 - np.abs(v - y0)) / .0012, 0, 1) * np.clip((C.SLOT[1] - .0008 - v) / .0008, 0, 1) * (n > 0); b[y1:y2, x0:x1] = b[y1:y2, x0:x1] * (1 - m[..., None]) + s_ / np.maximum(n, 1)[..., None] * m[..., None]
a = b[::-1]
cv2.imwrite(OUT + 'gear.webp', (np.clip(srgb(a[::-1]), 0, 1) * 255 + .5).astype('u1')[..., ::-1], [cv2.IMWRITE_WEBP_QUALITY, 90]); print('gear.webp', a.shape[1], os.path.getsize(OUT + 'gear.webp') // 1024, 'KB')
info = dict(hubs=[spots[k] for k in ('hub22', 'hub23')])
# what his hands need: each machine's panel (the middle of its front edge, to the right, away from him, straight up), and on it, as [to the right, away, number] in metres, everything he can touch. r, h: how thick and how high
P = plan.S; at = lambda l, first: [[u, v, first + i] for i, (u, v) in enumerate(l)]; info |= dict(sampler=dict(frame=spots['sampler'], pads=at([(u, v) for v in P.ROW for u in P.COL], 1), knobs=at([k[:2] for k in P.KNOBS], 31), r=.0064, h=.0105, wheel=[*P.WHEEL[:2], 35], wheelr=P.WHEEL[2], keys={t: [u, v, i] for (u, v, _, t), i in zip(P.PLAY, (30, 36, 37, 29, 38))}),
    recorder=dict(frame=spots['recorder'], faders=at(list(zip(C.CH + [C.MASTER], C.FADE)), 43), slot=C.SLOT, knobs=at([(u, r[0]) for r in C.ROWS for u in C.CH] + [(C.MASTER, .120), (C.MASTER, .141), (C.MASTER, .171)], 48), r=.0055, h=.0105, keys={t: [u, v, 71 + i] for i, (u, v, t) in enumerate(C.PIANO)}))
if os.path.exists(RAW + 'table_with.npy'):
    a, b = [np.load(RAW + 'table_%s.npy' % k)[..., :3] for k in ('with', 'without')]; r = np.clip(cv2.GaussianBlur(a, (0, 0), 1.) / np.maximum(cv2.GaussianBlur(b, (0, 0), 1.), 1e-3), 0, 1) ** 1.7;   # a little stronger than measured: the table's own picture is close to pure white, which swallows a soft shadow
    cv2.imwrite(OUT + 'table.webp', (r ** (1 / 2.2) * 255 + .5).astype('u1')[..., ::-1], [cv2.IMWRITE_WEBP_QUALITY, 94]); print('table.webp', r.shape, os.path.getsize(OUT + 'table.webp') // 1024, 'KB', 'darkest %.2f middle %.2f' % (r.min(), np.median(r))); info['table'] = json.load(open(RAW + 'table.json'))
json.dump(info, open(SITE + '/scripts/gear/gear.json', 'w'))
