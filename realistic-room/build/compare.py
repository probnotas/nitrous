# The photo above a render, same crop, saved as renders/compare.png:  python compare.py test 600,380,1080,640 2
import sys, os, cv2, numpy as np
n = sys.argv[1]; f = n if os.path.exists(n) else '../renders/' + n + '.png'; k = float(sys.argv[3]) if len(sys.argv) > 3 else 1.
x0, y0, x1, y1 = [int(v) for v in sys.argv[2].split(',')] if len(sys.argv) > 2 else (0, 0, 1672, 941)
p, r = cv2.imread('../../room.png'), cv2.resize(cv2.imread(f), (1672, 941), interpolation=cv2.INTER_AREA)
print('typical difference %.0f, average %.1f, out of 255' % (np.median(abs(p[y0:y1, x0:x1].astype(int) - r[y0:y1, x0:x1])), abs(p[y0:y1, x0:x1].astype(int) - r[y0:y1, x0:x1]).mean()))
a, b = (cv2.resize(i[y0:y1, x0:x1], None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC) for i in (p, r)); cv2.imwrite('../renders/compare.png', np.vstack([a, np.full((6, a.shape[1], 3), (0, 0, 255), 'u1'), b]))
