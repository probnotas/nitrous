# see.py OUT.jpg PREFIX [light=strength ...]   puts the lights' pictures together and develops them like the page does, to look at
import sys, numpy as np, cv2
def film(c, ex=1.):
    c = np.maximum(c * ex, 0); l = c @ np.array([.2126, .7152, .0722], np.float32); a, b, cc, d, e = 2.51, .03, 2.43, .59, .14; c = np.clip(c * .62, 0, None); return np.clip((c * (a * c + b)) / (c * (cc * c + d) + e), 0, 1)
out, pre = sys.argv[1:3]; s = None
for a in sys.argv[3:]:
    k, v = a.split('='); p = np.load(pre + '-' + k + '.npy').astype(np.float32) * float(v); s = p if s is None else s + p
h, w = s.shape[:2]; glow = np.zeros_like(s)
for k, m in ((.004, .5), (.012, .3), (.04, .2)): glow += m * cv2.GaussianBlur(s, (0, 0), k * h)
s = s * .94 + glow * .06; c = film(s); cv2.imwrite(out, (np.power(c, 1 / 2.2) * 255).astype(np.uint8)[..., ::-1], [1, 93]); print(s.shape, [round(float(np.percentile(s, q)), 3) for q in (5, 25, 50, 75, 95, 99.5)])
