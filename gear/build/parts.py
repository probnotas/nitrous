# parts.py: small tools to build things out of: plates, turned pieces, cables, prints. Everything lands where the frame F says, in metres, Z up
import bpy, math, sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector as V, Matrix as M; from plan import *
F = [M()]; PARTS = []; MATS = {}
class at:   # with at(matrix): everything inside is built in that frame
    def __init__(s, m): s.m = m
    def __enter__(s): F.append(F[-1] @ s.m); return F[-1]
    def __exit__(s, *a): F.pop()
def T(x, y=0, z=0): return M.Translation((x, y, z))
def Rx(a): return M.Rotation(a, 4, 'X')
def Ry(a): return M.Rotation(a, 4, 'Y')
def Rz(a): return M.Rotation(a, 4, 'Z')
def hexa(c): c = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]; return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)
#            colour     rough  metal
LOOK = {'white': ('#c4c2bc', .42, 0), 'tray': ('#54565a', .6, 0), 'pad': ('#3a3c41', .72, 0), 'key': ('#a19f9a', .5, 0), 'keydark': ('#4a4d53', .5, 0), 'red': ('#b8322a', .42, 0), 'dark': ('#26282b', .38, 0), 'black': ('#1b1c1e', .42, 0), 'graphite': ('#2b2d31', .5, 0), 'grey': ('#8d9196', .4, 0),
        'orange': ('#e0773a', .4, 0), 'blue': ('#7f9dbb', .4, 0), 'steel': ('#aeb0b3', .30, 1), 'chrome': ('#d8dadc', .14, 1), 'screw': ('#9a9c9f', .35, 1), 'hole': ('#050506', .6, 0), 'glass': ('#0b0c0e', .06, 0), 'foam': ('#17181a', .95, 0), 'leather': ('#1d1e20', .55, 0), 'cable': ('#1c1d1f', .5, 0), 'bluecable': ('#8fb0d0', .45, 0), 'tape': ('#3c2a20', .28, 0), 'cream': ('#d0cabb', .7, 0), 'line': ('#dcdad4', .5, 0), 'hub': ('#d2d0ca', .45, 0), 'rubber': ('#202124', .8, 0)}
def mat(n):   # a name from LOOK, or print:NAME for a printed face (laid on by the uv map "print")
    if n in MATS: return MATS[n]
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; b = next(q for q in t.nodes if q.type == 'BSDF_PRINCIPLED'); MATS[n] = m
    if n.startswith('print:'):
        _, f, r = (n + ':.45').split(':')[:3]; i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(ART + f + '.png', check_existing=True); i.extension = 'EXTEND'; u = t.nodes.new('ShaderNodeUVMap'); u.uv_map = 'print'; t.links.new(u.outputs[0], i.inputs[0]); t.links.new(i.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = float(r)
    else: c, r, k = LOOK[n]; b.inputs['Base Color'].default_value = (*hexa(c), 1); b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = k
    return m
def obj(verts, faces, m, id=0, dens=1., smooth=38, face=None, print_=None):
    # id: which part it is for the site (see NAMES in gear.py). dens: how sharp its picture gets. face: (x0, y0, x1, y1) in its own frame, for parts the site draws on. print_: the same for a printed face
    me = bpy.data.meshes.new('part'); me.from_pydata([tuple(v) for v in verts], [], faces); me.validate(); me.update(); o = bpy.data.objects.new('part', me); bpy.context.scene.collection.objects.link(o); me.materials.append(mat(m))
    for name, box in (('print', print_), ('part', face)):
        u = me.uv_layers.new(name=name); x0, y0, x1, y1 = box or (0, 0, 1, 1)
        for l in me.loops: c = me.vertices[l.vertex_index].co; u.data[l.index].uv = ((c.x - x0) / (x1 - x0), (c.y - y0) / (y1 - y0)) if box else (0, 0)
    me.transform(F[-1]); a = me.attributes.new('id', 'FLOAT', 'POINT')
    for q in a.data: q.value = id
    d = me.attributes.new('dens', 'FLOAT', 'FACE')
    for q in d.data: q.value = dens
    for p in me.polygons: p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(smooth)); PARTS.append(o); return o
def loft(rings, bottom=False, top=True):
    n = len(rings[0]); v = [p for r in rings for p in r]; f = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(rings) - 1) for i in range(n)]
    if top: f.append(tuple((len(rings) - 1) * n + i for i in range(n)))
    if bottom: f.append(tuple(range(n))[::-1])
    return v, f
def ring(w, d, r, n=3):   # a rectangle with round corners
    r = max(min(r, w / 2, d / 2), 1e-5); return [(sx * (w / 2 - r) + r * math.cos(a0 + k * math.pi / 2 / n), sy * (d / 2 - r) + r * math.sin(a0 + k * math.pi / 2 / n)) for sx, sy, a0 in ((1, 1, 0), (-1, 1, math.pi / 2), (-1, -1, math.pi), (1, -1, -math.pi / 2)) for k in range(n + 1)]
def slab(w, d, h, m, r=.001, b=.0006, n=3, x=0, y=0, z=0, taper=0., bottom=False, steps=2, **k):   # a block with round corners and a rounded upper edge. taper: how much narrower on top
    R = [[(x + p, y + q, z) for p, q in ring(w, d, r, n)]]
    for i in range(steps + 1): a = i / steps * math.pi / 2; g = b * (1 - math.cos(a)); zz = h - b + b * math.sin(a); t = taper * zz / h; R.append([(x + p, y + q, z + zz) for p, q in ring(w - 2 * g - 2 * t, d - 2 * g - 2 * t, max(r - g, 1e-4), n)])
    return obj(*loft(R, bottom), m, **k)
def turn(prof, m, seg=24, x=0, y=0, z=0, flute=0., nf=0, **k):   # a turned piece: prof = [(radius, height), ...] from the bottom up. flute: grips round it
    v, f = [], []; n = seg
    for j, (r, h) in enumerate(prof):
        for i in range(n): a = 2 * math.pi * i / n; q = r * (1 - (flute if nf and (i * nf // n * 2) % 2 == 0 and i % 2 and 0 < j < len(prof) - 1 else 0)); v.append((x + q * math.cos(a), y + q * math.sin(a), z + h))
    f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(prof) - 1) for i in range(n)]
    if prof[-1][0] > 1e-6: f.append(tuple((len(prof) - 1) * n + i for i in range(n)))
    return obj(v, f, m, **k)
def smoothline(P, step=.012):   # a smooth line through the points
    P = [V(p) for p in P]; Q = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; out = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]; n = max(2, int((c - b).length / step))
        for k in range(n): t = k / n; out.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [P[-1]]
def tube(P, r, m, seg=7, step=.012, cap=True, raw=False, soft=0, **k):   # a cable or a bent rod. soft: how much its bends are eased, the ends stay straight
    P = [V(p) for p in P] if raw else smoothline(P, step); v = []; up = None
    for _ in range(soft): P = P[:2] + [(P[i - 1] + P[i] * 2 + P[i + 1]) / 4 for i in range(2, len(P) - 2)] + P[-2:]
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); up = (V((0, 0, 1)) if abs(t.z) < .9 else V((1, 0, 0))) if up is None else up; s = t.cross(up).normalized(); up = s.cross(t).normalized(); q = r[i] if isinstance(r, list) else r
        v += [p + (s * math.cos(a) + up * math.sin(a)) * q for a in (2 * math.pi * j / seg for j in range(seg))]
    n = seg; f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(P) - 1) for j in range(n)]
    if cap: f += [tuple(range(n))[::-1], tuple((len(P) - 1) * n + j for j in range(n))]
    o = obj(v, [tuple(reversed(q)) for q in f], m, **k)
    if len(P) > 8:   # a long one is unrolled into strips, so its picture takes little room
        L = [0.]
        for i in range(1, len(P)): L.append(L[-1] + (P[i] - P[i - 1]).length)
        cut = .30; u = o.data.uv_layers.new(name='atlas'); w = 2 * math.pi * (sum(r) / len(r) if isinstance(r, list) else r); o['strip'] = 1; vi = [l.vertex_index for l in o.data.loops]
        for p in o.data.polygons:
            q = [(vi[l] // n, vi[l] % n) for l in p.loop_indices]; ring_ = {a for a, _ in q}
            if len(ring_) == 1:
                for l, (a, b_) in zip(p.loop_indices, q): u.data[l].uv = (-.1 - a * .05 + w / 6.3 * math.cos(2 * math.pi * b_ / n), w / 6.3 * math.sin(2 * math.pi * b_ / n))
                continue
            part = int(L[min(ring_)] / cut); wrap = {b_ for _, b_ in q} == {0, n - 1}
            for l, (a, b_) in zip(p.loop_indices, q): u.data[l].uv = (part * 1. + L[a], (n if wrap and b_ == 0 else b_) * w / n)
    return o
def rod(a, b, r, m, seg=12, **k): return tube([a, b], r, m, seg, raw=True, **k)
def look(a, b, roll=0.):   # a frame at a whose z points to b
    z = (V(b) - V(a)).normalized(); x = V((0, 0, 1)).cross(z); x = V((1, 0, 0)) if x.length < 1e-4 else x.normalized(); y = z.cross(x); return M.Translation(a) @ M((x, y, z)).transposed().to_4x4() @ Rz(roll)
def body(prof, w, m, b=.003, seg=3, x=0., **k):   # the case of a machine: its outline from the side (y, z), as wide as w, all edges rounded
    import bmesh
    bm = bmesh.new(); A = [bm.verts.new((-w / 2, y, z)) for y, z in prof]; B = [bm.verts.new((w / 2, y, z)) for y, z in prof]; n = len(prof); bm.faces.new(A); bm.faces.new(B[::-1]); [bm.faces.new((A[i], B[i], B[(i + 1) % n], A[(i + 1) % n])[::-1]) for i in range(n)]; bm.normal_update(); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=b, segments=seg, profile=.5, affect='EDGES', clamp_overlap=True); bm.verts.index_update(); v = [(q.co.x + x, q.co.y, q.co.z) for q in bm.verts]; f = [tuple(q.index for q in p.verts) for p in bm.faces]; bm.free(); return obj(v, f, m, **k)
