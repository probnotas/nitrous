# pack.py OUTDIR [which ...]   makes the page's files out of raw/. Light is kept squeezed: the root of x / (1 + x), so that a lamp can be many times brighter than white (RANGE in site/src/light.js)
# run: uv run --no-project --with numpy --with opencv-python-headless python -I pack.py ../site/public/under
import os, sys, json, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); RAW = os.environ.get('RAW', HERE + '/raw') + '/'; OUT = sys.argv[1]; WHICH = sys.argv[2:] or ['station', 'hall', 'passage']; os.makedirs(OUT, exist_ok=True); rng = np.random.default_rng(1); LUM = np.array([.2126, .7152, .0722], np.float32)
load = lambda n: np.maximum(np.nan_to_num(np.load(RAW + n + '.npy').astype(np.float32), nan=0, posinf=60), 0); squeeze = lambda c: np.sqrt(np.maximum(c, 0) / (1 + np.maximum(c, 0)))
def save(name, v, q=90):   # v: 0 to 1
    v = np.clip(v * 255 + rng.uniform(-.5, .5, v.shape), 0, 255).round().astype(np.uint8); v = v[..., ::-1] if v.ndim == 3 else np.repeat(v[..., None], 3, 2); f = '%s/%s.webp' % (OUT, name); cv2.imwrite(f, v, [cv2.IMWRITE_WEBP_QUALITY, q]); print('%-26s %4d x %4d  %4d kB' % (name, v.shape[1], v.shape[0], os.path.getsize(f) // 1024))
def small(a, w): return cv2.resize(a, (w, round(a.shape[0] * w / a.shape[1])), interpolation=cv2.INTER_AREA)

if 'station' in WHICH:
    for t in ('', '-tall'):
        n = RAW + 'station%s-tubes+key+sign.npy' % t
        if not os.path.exists(n): continue
        save('station' + t, squeeze(load('station%s-tubes+key+sign' % t)), 91); a, b = load('station%s-small-tubes+key+sign' % t) @ LUM, load('station%s-small-tubes' % t) @ LUM; s = cv2.GaussianBlur(b, (0, 0), .8) / (cv2.GaussianBlur(a, (0, 0), .8) + 1e-4); save('station-tubes' + t, small(np.clip(s, 0, 1), 160 if t else 320), 80)   # how much of the light is the tubes', for when they flicker

if 'hall' in WHICH:
    HALF, HIGH, EYE = 5.6, 2.9, (.06, 1.16)
    for t, TX, TY, Z in (('', .72, .40, '4.9'), ('-tall', .40, .80, '5.4')):
        if not os.path.exists(RAW + 'hall%s-relief-%s.npy' % (t, Z)): continue
        full, dull, lean = [load('hall%s-%s-%s' % (t, k, Z)) for k in ('full', 'dull', 'relief')]; h, w = full.shape[:2]; x = ((np.arange(w) + .5) / w * 2 - 1) * TX; y = (1 - (np.arange(h) + .5) / h * 2) * TY
        # the floor is without its shine, the page adds that. Everything else is as it was photographed
        down = np.maximum(-y, 1e-5)[:, None]; at = EYE[0] + x[None] / down * EYE[1]; px = 2 * TX / w; edge = np.minimum(at + HALF, HALF - at) * down / EYE[1] / px; floor = np.clip(edge + .5, 0, 1) * (y[:, None] < 0); save('hall' + t, squeeze(full + (dull - full) * floor[..., None]), 90); save('hall-relief' + t, np.clip(lean[h // 2:], 0, 1), 90)

if 'passage' in WHICH:
    wall, floor, lid = [load('passage-dull-' + k) for k in ('left', 'floor', 'lid')]; save('passage-wall', squeeze(wall), 89); save('passage-floor', squeeze(floor), 87); save('passage-lid', squeeze(lid), 87); save('passage-wall-relief', np.clip(load('passage-relief-left'), 0, 1), 88); save('passage-floor-relief', np.clip(load('passage-relief-floor'), 0, 1), 86)
    # what is left of all that at speed: drawn out along the way, over half a metre, one, two, and over all of it. The way runs across the picture, and what stays apart is on top of each other
    LONG = 8.7; rows = []
    along = [cv2.resize(wall, (512, 320), interpolation=cv2.INTER_AREA), cv2.rotate(cv2.resize(floor, (256, 512), interpolation=cv2.INTER_AREA), cv2.ROTATE_90_CLOCKWISE), cv2.rotate(cv2.resize(lid, (256, 512), interpolation=cv2.INTER_AREA), cv2.ROTATE_90_CLOCKWISE)]
    for wide in (.5, 1., 2., LONG):
        n = max(1, round(wide / LONG * 512))
        for a in along: c = np.concatenate([a[:, -n:], a, a[:, :n]], 1); c = cv2.blur(c, (n, 1), borderType=cv2.BORDER_REPLICATE)[:, n:-n] if n < 512 else np.repeat(a.mean(1, keepdims=True), 512, 1); rows.append(cv2.resize(c, (64, a.shape[0]), interpolation=cv2.INTER_AREA))
    save('passage-streak', squeeze(np.concatenate(rows, 0)), 96)
