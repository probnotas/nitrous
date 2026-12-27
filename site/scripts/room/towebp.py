# Packs the rendered pictures for the site. Needs numpy and opencv:  uv run --no-project --with numpy --with opencv-python-headless python towebp.py <in folder> <out folder> name...
# The name "way" puts all the pictures of the camera's flight on one sheet (way.webp) and notes in views.json where on it each one is. The last of them, "seat", stays a file of its own.
import sys, cv2, os, json, numpy as np
src, out, *names = sys.argv[1:]; VIEWS = os.environ.get('VIEWS', os.path.dirname(os.path.abspath(__file__)) + '/views.json')
def save(n, im, q): p = f'{out}/{n}.webp'; cv2.imwrite(p, im, [cv2.IMWRITE_WEBP_QUALITY, q]); print(n, im.shape[1], 'x', im.shape[0], os.path.getsize(p) // 1024, 'KB')
def dump(J): row = lambda L: ',\n'.join('    ' + json.dumps(v) for v in L); return '{\n  "note": ' + json.dumps(J['note']) + ',\n  "views": [\n' + row(J['views']) + '\n  ],\n  "way": [\n' + row(J['way']) + '\n  ],\n  "sheet": ' + json.dumps(J['sheet']) + ',\n  "empty": ' + json.dumps(J['empty']) + '\n}\n'
for n in names:
    if n != 'way': save(n, cv2.imread(f'{src}/{n}.png'), 90); continue
    J = json.load(open(VIEWS)); W, GAP = 4096, 8; todo = [v for v in J['way'] if v['name'] != 'seat']; ims = {v['name']: cv2.imread(f"{src}/{v['name']}.png") for v in todo}; todo.sort(key=lambda v: -v['size'][1]); rows = []
    for v in todo:                                                    # tallest first, each on the first row with room left
        w, h = v['size']; r = next((r for r in rows if r[1] + w + 2 * GAP <= W), None)
        if r is None: r = [sum(q[0] for q in rows), 0]; r[:] = [h + 2 * GAP, 0, sum(q[0] for q in rows)]; rows.append(r)
        v['place'] = [r[1] + GAP, r[2] + GAP, w, h]; r[1] += w + 2 * GAP
    H = sum(r[0] for r in rows); H += -H % 32; big = np.full((H, W, 3), 238, 'u1')
    for v in todo:                                                    # a rim of repeated edge pixels, so nothing bleeds in from a neighbour
        x, y, w, h = v['place']; big[y - GAP:y + h + GAP, x - GAP:x + w + GAP] = cv2.copyMakeBorder(ims[v['name']], GAP, GAP, GAP, GAP, cv2.BORDER_REPLICATE)
    J['sheet'] = [W, H]; open(VIEWS, 'w').write(dump(J)); save('way', big, 86)
