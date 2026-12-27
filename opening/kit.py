# What station.py is built with: shapes from plain lists of points, and materials written as short lines instead of nodes on a canvas
import bpy, numpy as np, math
from mathutils import Matrix, Vector
rng = np.random.default_rng(156)

# ---------- shapes ----------
def mesh(name, v, f, mat, smooth=False, **per):
    """v: points, f: faces. per: a number for every face, which the paint can read by its name"""
    me = bpy.data.meshes.new(name); me.from_pydata(np.asarray(v, float).tolist(), [], [list(map(int, q)) for q in f]); me.update()
    for k, a in per.items(): at = me.attributes.new(k, 'FLOAT', 'FACE'); at.data.foreach_set('value', np.asarray(a, np.float32))
    if smooth: me.shade_smooth()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(mat); return o
CUBE_F = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
def box(name, lo, hi, mat, round_=0):
    (a, b, c), (d, e, g) = lo, hi; o = mesh(name, [(a, b, c), (d, b, c), (d, e, c), (a, e, c), (a, b, g), (d, b, g), (d, e, g), (a, e, g)], CUBE_F, mat)
    if round_: m = o.modifiers.new('r', 'BEVEL'); m.width = round_; m.segments = 3; o.data.shade_smooth(); w = o.modifiers.new('n', 'WEIGHTED_NORMAL')
    return o
def pipe(name, a, b, r, mat, n=20):
    a, b = Vector(a), Vector(b); d = b - a; q = d.to_track_quat('Z', 'Y').to_matrix(); v = []
    for e in (a, b): v += [e + q @ Vector((r * math.cos(t), r * math.sin(t), 0)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]; o = mesh(name, v, f + [tuple(range(n))[::-1], tuple(range(n, 2 * n))], mat, True); m = o.modifiers.new('e', 'EDGE_SPLIT'); return o
def copies(o, spots):
    """the same thing in many places. spots: (x, y, z, turn, size)"""
    out = [o]
    for i, (x, y, z, *r) in enumerate(spots):
        c = o if i == 0 else bpy.data.objects.new(o.name + str(i), o.data)
        if i: bpy.context.scene.collection.objects.link(c); [setattr(c.modifiers.new(m.name, m.type), 'width', m.width) for m in o.modifiers if m.type == 'BEVEL']; out.append(c)
        c.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(r[0] if r else 0, 4, 'Z') @ Matrix.Scale(r[1] if len(r) > 1 else 1, 4)
    return out
def plates(name, cx, cz, hx, hz, front, deep, mat, tilt=.0, out=.0, edge=.004, keep=None, up=False):
    """many small tiles in one shape, each a little crooked and with a soft edge. On a wall (x, z) that faces you, or, up, on the floor (x, y)"""
    X, Z = [a.ravel() for a in np.meshgrid(cx, cz)]
    if keep is not None: k = keep(X, Z); X, Z = X[k], Z[k]
    n = len(X); s = np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)], float); rings = [(edge, 0), (edge * .35, .16), (0, .5), (0, 1.0)]; V = np.zeros((n, 16, 3)); ax, az = rng.normal(0, tilt, (2, n)); d0 = rng.uniform(0, out, n)
    for r, (inn, dep) in enumerate(rings):
        px = s[:, 0] * (hx - inn); pz = s[:, 1] * (hz - inn); V[:, r * 4:r * 4 + 4, 0] = X[:, None] + px; V[:, r * 4:r * 4 + 4, 2] = Z[:, None] + pz; V[:, r * 4:r * 4 + 4, 1] = front + d0[:, None] + dep * deep + (px * ax[:, None] + pz * az[:, None]) * (r < 3)
    f = [(0, 1, 2, 3)] + [(r * 4 + i, (r + 1) * 4 + i, (r + 1) * 4 + (i + 1) % 4, r * 4 + (i + 1) % 4) for r in range(3) for i in range(4)]; F = (np.array(f)[None] + np.arange(n)[:, None, None] * 16).reshape(-1, 4); V = V.reshape(-1, 3); w = np.repeat(rng.random(n), 13)
    if up: V = np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1); 
    return mesh(name, V, F, mat, rnd=w)

# ---------- paint ----------
class Paint:
    """p = Paint('name'); every method gives back a socket, and numbers, colours and sockets can be mixed freely"""
    how = ''   # '': as it is. 'dull': the camera sees everything without its shine, because the page adds that itself. 'relief': instead of its colour, which way each spot leans (red: x or y, green: z or y) and how rough it is (blue)
    def __init__(s, name):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.t.nodes.clear(); s.o = s.n('ShaderNodeOutputMaterial'); s.geo = s.n('ShaderNodeNewGeometry'); s.p = s.geo.outputs['Position']
    def n(s, kind, **k):
        q = s.t.nodes.new(kind); [setattr(q, a, b) for a, b in k.items()]; return q
    def put(s, v, to):
        if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, to)
        elif v is not None: to.default_value = ((*v, 1) if len(v) == 3 and len(to.default_value) == 4 else v) if isinstance(v, (tuple, list)) else v
    def math(s, op, a, b=0, c=0, clamp=False):
        q = s.n('ShaderNodeMath', operation=op, use_clamp=clamp); [s.put(v, q.inputs[i]) for i, v in enumerate((a, b, c))]; return q.outputs[0]
    def add(s, a, b): return s.math('ADD', a, b)
    def mul(s, a, b): return s.math('MULTIPLY', a, b)
    def step(s, x, lo, hi, a=0., b=1.):
        q = s.n('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); [s.put(v, q.inputs[i]) for i, v in enumerate((x, lo, hi, a, b))]; return q.outputs[0]
    def mix(s, a, b, f, how='MIX'):
        q = s.n('ShaderNodeMix', data_type='RGBA', blend_type=how); i = [x for x in q.inputs if x.enabled]; s.put(f, i[0]); s.put(a, i[1]); s.put(b, i[2]); return [x for x in q.outputs if x.enabled][0]
    def tint(s, c, k): return s.mix(c, s.grey(k), 1., 'MULTIPLY')
    def grey(s, k):
        q = s.n('ShaderNodeCombineColor'); [s.put(k, q.inputs[i]) for i in range(3)]; return q.outputs[0]
    def at(s, scale=(1, 1, 1), move=(0, 0, 0)):
        q = s.n('ShaderNodeMapping'); s.put(s.p, q.inputs[0]); s.put(move, q.inputs[1]); s.put(scale, q.inputs[3]); return q.outputs[0]
    def noise(s, size, detail=4, rough=.55, at=None, bend=0):
        q = s.n('ShaderNodeTexNoise'); s.put(at or s.p, q.inputs['Vector']); s.put(size, q.inputs['Scale']); s.put(detail, q.inputs['Detail']); s.put(rough, q.inputs['Roughness']); s.put(bend, q.inputs['Distortion']); return q.outputs[0]
    def cells(s, size, at=None, what='Color', kind='F1'):
        q = s.n('ShaderNodeTexVoronoi', feature=kind); s.put(at or s.p, q.inputs['Vector']); s.put(size, q.inputs['Scale']); return q.outputs[what]
    def own(s, name): return s.n('ShaderNodeAttribute', attribute_name=name).outputs['Fac']
    def xyz(s): q = s.n('ShaderNodeSeparateXYZ'); s.put(s.p, q.inputs[0]); return q.outputs
    def near(s, far=.05, inside=False): q = s.n('ShaderNodeAmbientOcclusion', samples=8, inside=inside); s.put(far, q.inputs['Distance']); return q.outputs['AO']   # 0 in corners, 1 in the open
    def joint(s, x, every, start, soft):   # 1 on the line between two tiles, 0 further than `soft` away from it. Far quicker than looking for corners
        q = s.math('FRACT', s.mul(s.math('SUBTRACT', x, start), 1 / every)); d = s.mul(s.math('MINIMUM', q, s.math('SUBTRACT', 1., q)), every); return s.step(d, 0., soft, 1., 0.)
    def bump(s, h, deep=.001, on=None, strength=1.): q = s.n('ShaderNodeBump'); s.put(strength, q.inputs['Strength']); s.put(deep, q.inputs['Distance']); s.put(h, q.inputs['Height']); on and s.put(on, q.inputs['Normal']); return q.outputs[0]
    def body(s, color, rough=.5, normal=None, metal=0., glow=None, bright=0., coat=0., spec=.5):
        q = s.n('ShaderNodeBsdfPrincipled'); s.put(color, q.inputs['Base Color']); s.put(rough, q.inputs['Roughness']); s.put(metal, q.inputs['Metallic']); s.put(spec, q.inputs['Specular IOR Level']); normal and s.put(normal, q.inputs['Normal']); s.put(coat, q.inputs['Coat Weight'])
        if glow: s.put(glow, q.inputs['Emission Color']); s.put(bright, q.inputs['Emission Strength'])
        last = q.outputs[0]
        if s.how == 'dull':
            d = s.n('ShaderNodeBsdfDiffuse'); s.put(s.tint(color, .30) if metal else color, d.inputs[0]); normal and s.put(normal, d.inputs['Normal']); e = s.n('ShaderNodeEmission'); s.put(glow or (0, 0, 0), e.inputs[0]); s.put(bright if glow else 0., e.inputs[1]); a = s.n('ShaderNodeAddShader'); s.t.links.new(d.outputs[0], a.inputs[0]); s.t.links.new(e.outputs[0], a.inputs[1])
            m = s.n('ShaderNodeMixShader'); s.t.links.new(s.n('ShaderNodeLightPath').outputs['Is Camera Ray'], m.inputs[0]); s.t.links.new(last, m.inputs[1]); s.t.links.new(a.outputs[0], m.inputs[2]); last = m.outputs[0]
        if s.how == 'relief':   # how far each spot leans, next to the wall or the floor it belongs to: along the way (red), and up a wall or across a floor (green). 0 is .5, and all of it is four times as much as it is
            g = s.n('ShaderNodeSeparateXYZ'); s.put(normal or s.geo.outputs['Normal'], g.inputs[0]); h = s.n('ShaderNodeSeparateXYZ'); s.put(s.geo.outputs['True Normal'], h.inputs[0]); side = s.math('GREATER_THAN', s.math('ABSOLUTE', h.outputs[0]), .7)
            c = s.n('ShaderNodeCombineColor'); lean = lambda v: s.math('ADD', s.mul(v, 2.), .5, clamp=True); s.put(lean(g.outputs[1]), c.inputs[0]); s.put(lean(s.add(s.mul(g.outputs[2], side), s.mul(g.outputs[0], s.math('SUBTRACT', 1., side)))), c.inputs[1]); s.put(rough, c.inputs[2]); e = s.n('ShaderNodeEmission'); s.put(c.outputs[0], e.inputs[0]); last = e.outputs[0]
        s.t.links.new(last, s.o.inputs[0]); return s.m
    def light(s, color, bright): q = s.n('ShaderNodeEmission'); s.put(color, q.inputs[0]); s.put(bright, q.inputs[1]); s.t.links.new(q.outputs[0], s.o.inputs[0]); return s.m
def plain(name, color, rough=.5, metal=0., **k): return Paint(name).body(color, rough, metal=metal, **k)
