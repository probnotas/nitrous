# Shared tools for the photo-matched room. Everything is placed from pixels in room.png.
import bpy, math, random
import numpy as np
from mathutils import Matrix, Vector
pi = math.pi
ROOT = '/Users/armaansharma/Downloads/mcp-for-blender-main/music-room/realistic-room'
PHOTO = '/Users/armaansharma/Downloads/mcp-for-blender-main/music-room/room.png'
# camera solved from the floor tiles, desk and wall corners
F, VX, HY, H, D0, IW, IH = 1230.0, 846.0, 378.0, 1.12, 3.30, 1672, 941
CAM = np.array([0.0, -D0, H])

def ray(px, py): return np.array([(px - VX) / F, 1.0, -(py - HY) / F])
def on_z(px, py, z=0.0):            # where a pixel meets a horizontal plane
    r = ray(px, py); return CAM + r * ((z - H) / r[2])
def on_y(px, py, y):                # where a pixel meets a plane facing the camera
    r = ray(px, py); return CAM + r * (y + D0)
def on_plane(px, py, p0, n):
    r = ray(px, py); return CAM + r * (np.dot(np.asarray(p0) - CAM, n) / np.dot(r, n))
def proj(p): d = p[1] + D0; return (VX + F * p[0] / d, HY + F * (H - p[2]) / d)

def Rx(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def Ry(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def Rz(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
AX = {'z': np.eye(3), '-z': Rx(pi), 'y': Rx(-pi / 2), '-y': Rx(pi / 2), 'x': Ry(pi / 2), '-x': Ry(-pi / 2)}
def T4(loc=(0, 0, 0), rot=None):
    m = np.eye(4); m[:3, :3] = np.eye(3) if rot is None else rot; m[:3, 3] = loc; return m

# ---------------------------------------------------------------- scene
S = bpy.data.scenes.get('Realistic Room') or bpy.data.scenes.new('Realistic Room')
if bpy.context.window: bpy.context.window.scene = S
def coll(n):
    c = bpy.data.collections.get('COL_' + n)
    if not c: c = bpy.data.collections.new('COL_' + n)
    if c.name not in S.collection.children: S.collection.children.link(c)
    return c
def clear(n):
    c = coll(n)
    for o in list(c.objects):
        d = o.data; bpy.data.objects.remove(o)
        if d is not None and d.users == 0 and isinstance(d, bpy.types.Mesh): bpy.data.meshes.remove(d)
def empty(name, col, T=None, parent=None):
    o = bpy.data.objects.new(name, None); o.empty_display_size = .08; coll(col).objects.link(o)
    if parent: o.parent = parent
    if T is not None: o.matrix_local = Matrix(T.tolist())
    return o

# ---------------------------------------------------------------- geometry
_jit = np.random.default_rng(5)
def _norm(v): l = np.linalg.norm(v, axis=-1, keepdims=True); return v / np.where(l < 1e-12, 1, l)
class G:
    """Collects primitives with exact normals and an edge-wear value, then makes one mesh."""
    def __init__(s, name, col, T=None, parent=None):
        s.name, s.col, s.T, s.parent = name, col, np.eye(4) if T is None else T, parent
        s.V, s.N, s.W, s.U, s.Fc, s.Mi, s.mats, s.n = [], [], [], [], [], [], [], 0; s.warp = None
    def inv(s): return np.linalg.inv(s.T)
    def loc(s, p): return (s.inv() @ np.r_[p, 1])[:3]               # world to local
    def px(s, px, py, axis, val):                                   # pixel to a local plane axis=val
        n = s.T[:3, axis]; p0 = s.T[:3, 3] + n * val; return s.loc(on_plane(px, py, p0, n))
    def _mi(s, m):
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def add(s, V, N, Fc, W, m, M=None, U=None):
        V = np.asarray(V, float); N = np.asarray(N, float); W = np.broadcast_to(np.asarray(W, float), (len(V),))
        if M is not None:
            V = V @ M[:3, :3].T + M[:3, 3]; N = _norm(N @ np.linalg.inv(M[:3, :3]))
            if np.linalg.det(M[:3, :3]) < 0: Fc = [tuple(reversed(f)) for f in Fc]
        s.V.append(V); s.N.append(N); s.W.append(W); s.U.append(np.zeros((len(V), 2)) if U is None else np.asarray(U, float))
        mi = s._mi(m); s.Fc += [tuple(i + s.n for i in f) for f in Fc]; s.Mi += [mi] * len(Fc); s.n += len(V)
    # rounded box with a worn band along every edge
    def box(s, size, c, m, b=.004, seg=2, ins=.012, rot=None, open=()):
        h = np.asarray(size, float) / 2; h = h + (_jit.random(3) * .00028 if h.min() > .002 else 0); b = min(b, h.min() * .98); inn = h - b
        t = [b * math.tan(i * pi / 4 / seg) for i in range(seg + 1)]
        def pos(k):
            i = inn[k]; e = [(i + x, 1.) for x in t]
            if i > ins * 1.6: e = [(i - ins, 0.)] + e
            return [(-p, w) for p, w in reversed(e)] + e
        M = T4(c, rot)
        for a in range(3):
            u, v = (a + 1) % 3, (a + 2) % 3; pu, pv = pos(u), pos(v)
            for sg in (1, -1):
                Q = np.zeros((len(pu) * len(pv), 3)); W = np.zeros(len(Q)); k = 0
                for x, wx in pu:
                    for y, wy in pv: Q[k, a], Q[k, u], Q[k, v] = sg * h[a], x, y; W[k] = max(wx, wy); k += 1
                C = np.clip(Q, -inn, inn); C[:, a] = sg * inn[a]; N = _norm(Q - C) if b > 1e-9 else np.eye(3)[[a] * len(Q)] * sg
                nv = len(pv); Fc = [(i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1) for i in range(len(pu) - 1) for j in range(nv - 1) if not ((a, sg) in open and i == len(pu) // 2 - 1 and j == nv // 2 - 1)]
                if sg < 0: Fc = [f[::-1] for f in Fc]
                s.add(C + N * b, N, Fc, W, m, M)
    def beam(s, p, q, w, h, m, b=.002, ins=.008):                    # straight bar between two points, w wide and h tall
        p, q = np.asarray(p, float), np.asarray(q, float); x = _norm(q - p); y = _norm(np.cross((0, 0, 1.), x)); s.box((np.linalg.norm(q - p), w, h), (p + q) / 2, m, b=b, ins=ins, rot=np.c_[x, y, np.cross(x, y)])
    def boxp(s, lo, hi, m, **k):                                    # box from two corners
        lo, hi = np.asarray(lo, float), np.asarray(hi, float); s.box(np.abs(hi - lo), (lo + hi) / 2, m, **k)
    # turned shape: profile runs bottom centre, out, up, back to the top centre
    def lathe(s, prof, c, m, ax='z', seg=32, sharp=38, wear=0., a0=0, a1=2 * pi, rot=None):
        P = np.asarray(prof, float); d = P[1:] - P[:-1]; n = _norm(np.c_[d[:, 1], -d[:, 0]]); V, N, Fc, W = [], [], [], []
        full = abs(a1 - a0 - 2 * pi) < 1e-6; k = seg if full else seg + 1; A = a0 + (a1 - a0) * np.arange(k) / seg; ca, sa = np.cos(A), np.sin(A)
        for j in range(len(d)):
            if np.linalg.norm(d[j]) < 1e-9: continue
            na = nb = n[j]
            if j > 0 and np.dot(n[j], n[j - 1]) > math.cos(math.radians(sharp)): na = _norm(n[j] + n[j - 1])
            if j < len(d) - 1 and np.dot(n[j], n[j + 1]) > math.cos(math.radians(sharp)): nb = _norm(n[j] + n[j + 1])
            o = sum(len(x) for x in V)
            for (r, z), q in ((P[j], na), (P[j + 1], nb)):
                V.append(np.c_[r * ca, r * sa, np.full(k, z)]); N.append(np.c_[q[0] * ca, q[0] * sa, np.full(k, q[1])]); W += [wear] * k
            for i in range(seg):
                i2 = (i + 1) % k
                f = (o + i, o + i2, o + k + i2, o + k + i)
                if P[j, 0] < 1e-7: f = (o + i, o + k + i2, o + k + i)
                elif P[j + 1, 0] < 1e-7: f = (o + i, o + i2, o + k + i)
                Fc.append(f)
        s.add(np.concatenate(V), np.concatenate(N), Fc, W, m, T4(c, AX[ax] if rot is None else rot))
    def cyl(s, r, h, c, m, ax='z', b=.0015, seg=28, r2=None, wear=0., rot=None):   # centred on c
        r2 = r if r2 is None else r2; b = min(b, h * .45, r * .45, r2 * .9)
        s.lathe([(0, -h / 2), (r - b, -h / 2), (r, -h / 2 + b), (r2, h / 2 - b), (r2 - b, h / 2), (0, h / 2)], c, m, ax, seg, wear=wear, rot=rot)
    def ball(s, r, c, m, seg=20, sc=(1, 1, 1), z0=-1., z1=1.):
        a = np.linspace(math.asin(z0), math.asin(z1), 11); g = G('t', 't'); g.lathe([(r * math.cos(x) if abs(math.cos(x)) > 1e-6 else 0, r * math.sin(x)) for x in a], (0, 0, 0), m, 'z', seg, sharp=80)
        V = np.concatenate(g.V) * sc; N = _norm(np.concatenate(g.N) / np.asarray(sc)); s.add(V + np.asarray(c), N, g.Fc, 0., m)
    def torus(s, R, r, c, m, ax='z', seg=48, ring=12, rot=None):
        a = np.arange(seg) * 2 * pi / seg; b = np.arange(ring) * 2 * pi / ring; V, N, Fc = [], [], []
        for x in a:
            for y in b: V.append(((R + r * math.cos(y)) * math.cos(x), (R + r * math.cos(y)) * math.sin(x), r * math.sin(y))); N.append((math.cos(y) * math.cos(x), math.cos(y) * math.sin(x), math.sin(y)))
        for i in range(seg):
            for j in range(ring): i2, j2 = (i + 1) % seg, (j + 1) % ring; Fc.append((i * ring + j, i2 * ring + j, i2 * ring + j2, i * ring + j2))
        s.add(V, N, Fc, 0., m, T4(c, AX[ax] if rot is None else rot))
    # extruded polygon (counter-clockwise) with chamfers and worn edges
    def prism(s, poly, z0, z1, m, b=.004, ins=.012, M=None):
        P = np.asarray(poly, float); n = len(P)
        def off(d):
            out = []
            for i in range(n):
                a, p, q = P[i - 1], P[i], P[(i + 1) % n]; e1, e2 = _norm(p - a), _norm(q - p); n1, n2 = np.array([-e1[1], e1[0]]), np.array([-e2[1], e2[0]])
                k = 1 + np.dot(n1, n2); out.append(p + (n1 + n2) * d / max(k, .3))
            return np.array(out)
        A, B, C = P, off(b), off(b + ins)
        for z, sg in ((z1, 1), (z0, -1)):
            V = np.r_[np.c_[B, np.full(n, z)], np.c_[C, np.full(n, z)]]; Fc = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n, 2 * n))]
            s.add(V, [(0, 0, sg)] * (2 * n), Fc if sg > 0 else [f[::-1] for f in Fc], [1] * n + [0] * n, m, M)
        for i in range(n):
            j = (i + 1) % n; e = P[j] - P[i]; L = np.linalg.norm(e); e = e / max(L, 1e-9); nn = np.array([e[1], -e[0]])
            us = [0, ins, L - ins, L] if L > 3 * ins else [0, L]; hh = z1 - z0 - 2 * b; zs = [0, ins, hh - ins, hh] if hh > 3 * ins else [0, hh]
            V = [(*(P[i] + e * u), z0 + b + z) for u in us for z in zs]; W = [1. if u in (us[0], us[-1]) or z in (zs[0], zs[-1]) else 0. for u in us for z in zs]
            k = len(zs); Fc = [(a * k + c, (a + 1) * k + c, (a + 1) * k + c + 1, a * k + c + 1) for a in range(len(us) - 1) for c in range(k - 1)]
            s.add(V, [(nn[0], nn[1], 0)] * len(V), Fc, W, m, M)
            for za, zb, sg in ((z1 - b, z1, 1), (z0, z0 + b, -1)):
                lo, hi = (A, B) if sg > 0 else (B, A); V = [(*lo[i], za), (*lo[j], za), (*hi[j], zb), (*hi[i], zb)]
                s.add(V, [_norm(np.array([nn[0], nn[1], sg]))] * 4, [(0, 1, 2, 3)], 1., m, M)
    # tube along points; ribs > 0 makes corrugated hose
    def tube(s, pts, r, m, seg=10, step=None, ribs=0., depth=.14, cap=True, smooth=True):
        P = np.asarray(pts, float); P = curve(P, step or max(r * 1.2, .006)) if smooth else P
        if ribs:
            P = resample(P, ribs / 4)
        T = _norm(np.gradient(P, axis=0)); u = np.cross(T[0], (0, 0, 1.)); u = np.cross(T[0], (1., 0, 0)) if np.linalg.norm(u) < 1e-3 else u; u = _norm(u); a = np.arange(seg) * 2 * pi / seg; V, N, Wv = [], [], []
        for i in range(len(P)):
            u = _norm(u - T[i] * np.dot(u, T[i])); w = np.cross(T[i], u); d = np.outer(np.cos(a), u) + np.outer(np.sin(a), w); rr, tl = r, 0.
            if ribs: k = i % 4; rr = r * (1 - depth * (.5, 1, .5, 0)[k]); tl = (.75, 0, -.75, 0)[k]
            Wv += [(.5, 1., .5, 0.)[i % 4] if ribs else 0.] * seg; V.append(P[i] + d * rr); N.append(_norm(d + T[i] * tl))
        Fc = [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(len(P) - 1) for j in range(seg)]
        s.add(np.concatenate(V), np.concatenate(N), [f for f in Fc], Wv, m)
        if cap:
            for i, sg in ((0, -1), (len(P) - 1, 1)): f = tuple(range(seg)); s.add(V[i], [T[i] * sg] * seg, [f if sg > 0 else f[::-1]], 0., m)
    def quad(s, p, m, uv=((0, 0), (1, 0), (1, 1), (0, 1))):         # flat card with its own texture space
        p = np.asarray(p, float); n = _norm(np.cross(p[1] - p[0], p[3] - p[0])); s.add(p, [n] * 4, [(0, 1, 2, 3)], 0., m, None, uv)
    def holed(s, x0, x1, z0, z1, cx, cz, r, m, y=0., seg=64, lip=.004):
        A = sorted(set([round(k * 2 * pi / seg, 6) for k in range(seg)] + [round(math.atan2(z - cz, x - cx) % (2 * pi), 6) for x in (x0, x1) for z in (z0, z1)])); I, O = [], []
        for a in A:
            c, q = math.cos(a), math.sin(a); t = min(((x1 - cx) / c if c > 1e-9 else (x0 - cx) / c if c < -1e-9 else 9e9), ((z1 - cz) / q if q > 1e-9 else (z0 - cz) / q if q < -1e-9 else 9e9))
            I.append((cx + r * c, y, cz + r * q)); O.append((cx + t * c, y, cz + t * q))
        n = len(A); s.add(I + O, [(0, -1, 0)] * (2 * n), [(i, (i + 1) % n, n + (i + 1) % n, n + i)[::-1] for i in range(n)][::1], 0., m)
        B = [(p[0], y + lip, p[2]) for p in I]; N = [(-(p[0] - cx) / r, 0, -(p[2] - cz) / r) for p in I]; s.add(I + B, N + N, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], 0., m)
    def done(s):
        me = bpy.data.meshes.new('SM_' + s.name); V = np.concatenate(s.V); N = np.concatenate(s.N); V = s.warp(V) if s.warp else V
        me.from_pydata(V.tolist(), [], s.Fc); me.polygons.foreach_set('material_index', np.array(s.Mi, 'i')); me.polygons.foreach_set('use_smooth', np.ones(len(s.Fc), bool))
        a = me.attributes.new('wear', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.concatenate(s.W).astype('f'))
        a = me.attributes.new('slot', 'FLOAT', 'FACE'); a.data.foreach_set('value', np.array(s.Mi, 'f'))
        U = np.concatenate(s.U)
        if np.abs(U).max() > 0:
            uv = me.uv_layers.new(name='UVMap'); li = np.empty(len(me.loops), 'i'); me.loops.foreach_get('vertex_index', li); uv.data.foreach_set('uv', U[li].astype('f').ravel())
        me.update(); me.normals_split_custom_set_from_vertices(N.tolist())
        for m in s.mats: me.materials.append(MAT[m])
        o = bpy.data.objects.new('SM_' + s.name, me); coll(s.col).objects.link(o)
        if s.parent: o.parent = s.parent
        o.matrix_local = Matrix(s.T.tolist()); return o

def curve(P, step):                                                 # smooth curve through points, even spacing
    P = np.asarray(P, float)
    if len(P) < 3: return resample(P, step)
    Q = np.r_[[2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]]]; out = []
    for i in range(1, len(Q) - 2):
        p0, p1, p2, p3 = Q[i - 1:i + 3]; a = [np.linalg.norm(p1 - p0) ** .5, np.linalg.norm(p2 - p1) ** .5, np.linalg.norm(p3 - p2) ** .5]; a = [max(x, 1e-4) for x in a]
        t0, t1, t2, t3 = 0, a[0], a[0] + a[1], a[0] + a[1] + a[2]
        for t in np.linspace(t1, t2, 12, endpoint=False):
            A1 = (t1 - t) / (t1 - t0) * p0 + (t - t0) / (t1 - t0) * p1; A2 = (t2 - t) / (t2 - t1) * p1 + (t - t1) / (t2 - t1) * p2; A3 = (t3 - t) / (t3 - t2) * p2 + (t - t2) / (t3 - t2) * p3
            B1 = (t2 - t) / (t2 - t0) * A1 + (t - t0) / (t2 - t0) * A2; B2 = (t3 - t) / (t3 - t1) * A2 + (t - t1) / (t3 - t1) * A3; out.append((t2 - t) / (t2 - t1) * B1 + (t - t1) / (t2 - t1) * B2)
    return resample(np.array(out + [P[-1]]), step)
def resample(P, step):
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(2, int(d[-1] / step) + 1); s = np.linspace(0, d[-1], n)
    return np.c_[[np.interp(s, d, P[:, i]) for i in range(3)]].T
