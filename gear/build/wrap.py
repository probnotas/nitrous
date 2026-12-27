# wrap.py: what no camera ever sees is left out, and every surface gets its spot on the one picture, as sharp as it is ever looked at
import bpy, json, math, os, time, numpy as np; from mathutils import Vector as V; from mathutils.bvhtree import BVHTree; from plan import ROOT
b3 = lambda p: V((p[0], -p[2], p[1])); C = json.load(open(ROOT + '/site/src/config.json'))
# every place the site's camera can be: the wide spot and how far it floats, the way in, and his eyes with his nods. The number: how much detail it shows, compared with his eyes
def cameras():
    way = [(0, 1.12, 3.3), *C['around'], C['seat']['position']]; e = C['seat']['position']; out = [((x, y, 3.3), 1.1) for x, y in ((0, 1.12), (-.3, 1.03), (.3, 1.03), (-.3, 1.22), (.3, 1.22))]
    for a, b in zip(way, way[1:]): out += [([(p + q) / 2 for p, q in zip(a, b)], .5), (b, .5)]
    return [(b3(p), w) for p, w in out[:-1]] + [(b3((e[0] + x, e[1] + y, e[2] + z)), 1.) for x, y, z in ((0, 0, 0), (-.09, 0, .02), (.09, 0, .02), (0, -.07, .08), (0, .06, -.04), (-.07, -.05, .10), (.07, -.05, .10))]
def box(x0, x1, y0, y1, z0, z1, V_, F_): n = len(V_); V_ += [(x, -z, y) for y in (y0, y1) for z in (z0, z1) for x in (x0, x1)]; F_ += [tuple(n + i for i in q) for q in ((0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5))]
def seen(parts, UP):   # gives every face how much detail it needs, 0: nobody sees it. Turns faces that look the wrong way
    V_, F_ = [], []
    for o in parts: n = len(V_); V_ += [v.co[:] for v in o.data.vertices]; F_ += [tuple(n + i for i in p.vertices) for p in o.data.polygons]
    box(-.60, .55, .69 + UP, .7722 + UP, -.364, .43, V_, F_); box(-.205, .145, .7722 + UP, .808 + UP, -.066, .130, V_, F_); T = BVHTree.FromPolygons(V_, F_); cams = cameras()[::-1]; gone = turned = 0
    for o in parts:
        me = o.data; need = []; bad = []
        for p in me.polygons:
            c = p.center; n = p.normal; k = [me.vertices[i].co for i in p.vertices]; k = k if len(k) <= 4 else k[::max(1, len(k) // 5)]; at = [c] + [c.lerp(q, .86) for q in k]; best = 0; way = 0
            for q, w in cams:
                d = q - c; L = d.length; g = w * .65 / L
                if g <= best * 1.02: continue
                s = n.dot(d) / L
                if abs(s) < .015: continue
                off = n * (3e-4 if s > 0 else -3e-4)
                for a in at:
                    h = q - a; l = h.length
                    if T.ray_cast(a + off, h / l, l - .002)[0] is None: best = g; way += 1 if s > 0 else -1; break
            if best and me.materials[p.material_index].name.startswith('print:'): best = max(best, .62)   # lettering stays sharp on the backs too: the camera flies past them
            need.append(best); bad.append(best > 0 and way < 0)
        for p, b in zip(me.polygons, bad):
            if b: p.flip(); turned += 1
        a = me.attributes.new('need', 'FLOAT', 'FACE'); a.data.foreach_set('value', np.array(need, 'f')); gone += sum(q == 0 for q in need)
    return gone, turned, len(F_)
def drop(parts):   # takes out what nobody sees
    import bmesh
    for o in list(parts):
        bm = bmesh.new(); bm.from_mesh(o.data); L = bm.faces.layers.float['need']; f = [q for q in bm.faces if q[L] == 0]; bmesh.ops.delete(bm, geom=f, context='FACES'); n = len(bm.faces); bm.to_mesh(o.data); bm.free()
        if not n: parts.remove(o); bpy.data.objects.remove(o)
def islands(me, uv):
    n = len(me.polygons); up = list(range(n)); at = {}
    def top(i):
        while up[i] != i: up[i] = up[up[i]]; i = up[i]
        return i
    for p in me.polygons:
        l = list(p.loop_indices)
        for i, j in zip(l, l[1:] + l[:1]):
            a, b = (me.loops[i].vertex_index, *np.round(uv[i], 5)), (me.loops[j].vertex_index, *np.round(uv[j], 5)); k = (a, b) if a < b else (b, a)
            if k in at: up[top(p.index)] = top(at[k])
            else: at[k] = p.index
    return np.array([top(i) for i in range(n)])
def unwrap(o, low=.24):
    me = o.data
    if not o.get('strip'):
        u = me.uv_layers.new(name='atlas'); me.uv_layers.active = u; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(58), island_margin=0, area_weight=.4, correct_aspect=False, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
    u = me.uv_layers['atlas']; uv = np.empty(len(me.loops) * 2, 'f'); u.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); need = np.empty(len(me.polygons), 'f'); me.attributes['need'].data.foreach_get('value', need); area = np.empty(len(me.polygons), 'f'); me.polygons.foreach_get('area', area); me.calc_loop_triangles()
    t = np.array([q.loops[:] for q in me.loop_triangles]); a, b, c = uv[t[:, 0]], uv[t[:, 1]], uv[t[:, 2]]; d2 = np.abs((b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])).sum() / 2; uv *= (area.sum() / max(d2, 1e-12)) ** .5; lab = islands(me, uv); of = np.empty(len(me.loops), 'i')
    for p in me.polygons: of[list(p.loop_indices)] = lab[p.index]
    for i in np.unique(lab): f = lab == i; k = np.sort(need[f])[int(f.sum() * .8)]; uv[of == i] *= max(low, min(k, 1.05))
    u.data.foreach_set('uv', uv.ravel()); me.uv_layers.active = u; return len(np.unique(lab))
