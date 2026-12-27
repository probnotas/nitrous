# drape.py sim [frames]   The crew's overalls again, as thin cotton with a little more cloth than body: fine enough for real folds. Hangs from the shoulders, gathers at the belt, the elbows, the knees and above the shoes.
# drape.py hood [frames]  Their hood the same way: stretchy cotton with a little too much of it, bunched round the neck
# drape.py map            Puts both on the crew's picture: which way every spot faces, how deep in a fold it lies, how far it moved. film3.py and the page use that
# Run as  T=5 ./run.sh drape.py sim 40,  T=6 ./run.sh drape.py hood 24  and  T=4 ./run.sh drape.py map   (5 minutes, then half a minute each). Reads crew.blend, tex/crew-pos.bin and what points_() wrote. Writes tex/crew_drape.npz, tex/crew_drape_hood.npz, tex/crew_fold.npz, and tex/crew-drape.bin for the page
import bpy, sys, os, time, numpy as np
from mathutils import Vector as V
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; A = sys.argv[sys.argv.index('--') + 1:]; T0 = time.time()
co = lambda me: (lambda a: (me.vertices.foreach_get('co', a), a.reshape(-1, 3))[1])(np.empty(len(me.vertices) * 3, 'f'))
def setco(me, v): me.vertices.foreach_set('co', np.asarray(v, 'f').ravel()); me.update()
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def tris(me): me.calc_loop_triangles(); a = np.empty(len(me.loop_triangles) * 3, 'i'); me.loop_triangles.foreach_get('vertices', a); return a.reshape(-1, 3)
def normals(v, t): n = np.zeros_like(v); f = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); [np.add.at(n, t[:, i], f) for i in range(3)]; return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
if A[0] == 'sim':
    N = int(A[1]) if len(A) > 1 else 44; bpy.ops.wm.open_mainfile(filepath=P + 'crew.blend', use_scripts=False); S = bpy.context.scene; o = bpy.data.objects['coverall_done']
    for x in list(bpy.data.objects):
        if x is not o: bpy.data.objects.remove(x)
    for x in o.users_collection: x.hide_viewport = False
    if o.name not in S.collection.all_objects: S.collection.objects.link(o)
    o.parent = None; bpy.context.view_layer.objects.active = o; o.select_set(True); m = o.modifiers.new('s', 'SUBSURF'); m.levels = 1; m.subdivision_type = 'SIMPLE'; bpy.ops.object.modifier_apply(modifier='s')
    v = co(o.data).astype('f8'); t = tris(o.data); n = normals(v, t); print('CLOTH      %d points' % len(v), v.min(0).round(3), v.max(0).round(3))
    # what holds it up from inside: the same shape, a little smaller
    c = o.copy(); c.data = o.data.copy(); S.collection.objects.link(c); c.name = 'inside'; d = c.modifiers.new('d', 'DECIMATE'); d.ratio = .3; setco(c.data, v - n * .008); bpy.context.view_layer.objects.active = c; bpy.ops.object.modifier_apply(modifier='d'); c.modifiers.new('hit', 'COLLISION'); c.collision.thickness_outer = .002; c.collision.thickness_inner = .02; c.collision.cloth_friction = 12
    x, y, z = np.abs(v[:, 0]), v[:, 1], v[:, 2]; arm = ss(.02, -.02, np.minimum(1.44 - z, 9) * .36 + .135 - x) * ss(.72, .80, z)   # beside this slanted line hang the sleeves
    a, b = np.array([.185, 1.425]), np.array([.3703, .9097]); u = (b - a) / np.linalg.norm(b - a); down = (x - a[0]) * u[0] + (z - a[1]) * u[1]; L = np.linalg.norm(b - a)
    hold = np.maximum.reduce([ss(1.452, 1.475, z) * (x < .16), arm * ss(L - .035, L - .015, down), ss(.082, .062, z), .55 * np.exp(-((z - 1.035) / .011) ** 2) * (1 - arm)]); grow = .080 + .025 * ss(1.0, .9, z) * (1 - arm) + .035 * arm - .030 * ss(1.18, 1.32, z) * (1 - arm)
    for name, w in (('hold', hold), ('grow', grow / .14)):
        g = o.vertex_groups.new(name=name); q = np.round(np.clip(w, 0, 1), 2); [g.add(np.nonzero(q == k)[0].tolist(), float(k), 'REPLACE') for k in np.unique(q) if k > 0]
    print('HELD       %d points, extra cloth %.1f to %.1f %%' % ((hold > .5).sum(), 100 * grow.min(), 100 * grow.max()))
    # smooth cloth has no reason to fold anywhere: small dents all over, and a push from the air to begin with
    r = np.random.default_rng(7); q = sum(np.sin(v @ (d / np.linalg.norm(d) * 2 * np.pi / l) + p) for d, l, p in zip(r.normal(size=(14, 3)), r.uniform(.022, .07, 14), r.uniform(0, 6.28, 14))) / 14 ** .5; setco(o.data, v + n * (q * .0022 * (1 - hold))[:, None])
    bpy.ops.object.effector_add(type='TURBULENCE', location=(0, 0, 1)); g = bpy.context.object.field; g.size = .16; g.noise = 1; g.flow = .6; g.strength = 7; g.keyframe_insert('strength', frame=6); g.strength = 0; g.keyframe_insert('strength', frame=24); bpy.context.view_layer.objects.active = o
    m = o.modifiers.new('c', 'CLOTH'); s = m.settings; s.quality = 6; s.time_scale = 1; s.mass = .16; s.air_damping = 1.5; s.bending_model = 'ANGULAR'; s.tension_stiffness = s.compression_stiffness = 14; s.shear_stiffness = 6; s.bending_stiffness = .04; s.tension_damping = s.compression_damping = 6; s.shear_damping = 6; s.bending_damping = .4
    s.vertex_group_mass = 'hold'; s.pin_stiffness = 1; s.vertex_group_shrink = 'grow'; s.shrink_min = 0; s.shrink_max = 0; s.keyframe_insert('shrink_max', frame=2); s.shrink_max = -.14; s.keyframe_insert('shrink_max', frame=16)
    k = m.collision_settings; k.collision_quality = 3; k.distance_min = .0025; k.use_self_collision = False; m.point_cache.frame_start = 1; m.point_cache.frame_end = N; S.frame_start = 1; S.frame_end = N; dg = lambda: bpy.context.evaluated_depsgraph_get(); last = v
    for f in range(1, N + 1):
        S.frame_set(f)
        if f % 6 == 0 or f == N: e = o.evaluated_get(dg()); w = co(e.data).astype('f8'); dist = np.linalg.norm(w - v, axis=1); print('FRAME      %d after %.0f s: moved %.1f mm on average, %.1f at most, still moving %.2f mm' % (f, time.time() - T0, 1e3 * dist.mean(), 1e3 * dist.max(), 1e3 * np.linalg.norm(w - last, axis=1).mean() / 6)); last = w
    np.savez(P + 'tex/' + os.environ.get('AS', 'crew_drape') + '.npz', was=v.astype('f'), now=w.astype('f'), tri=t); print('DONE       %.0f s' % (time.time() - T0))
if A[0] == 'hood':   # the hood under the helmet is tight on the head and hangs in the collar. In between there is a little more of it than it needs, and it is turned round the neck like when somebody looks aside, so it lies in slanting folds
    N = int(A[1]) if len(A) > 1 else 40; bpy.ops.wm.open_mainfile(filepath=P + 'crew.blend', use_scripts=False); S = bpy.context.scene; o = bpy.data.objects['balaclava']; M = np.array(o.matrix_world)
    for x in list(bpy.data.objects):
        if x is not o: bpy.data.objects.remove(x)
    if o.name not in S.collection.all_objects: S.collection.objects.link(o)
    o.parent = None; o.hide_set(False); o.hide_viewport = False; [o.modifiers.remove(k) for k in list(o.modifiers)]; v = co(o.data).astype('f8') @ M[:3, :3].T + M[:3, 3]; o.matrix_world = __import__('mathutils').Matrix(); setco(o.data, v); t = tris(o.data); n = normals(v, t); n *= np.sign((n * (v - [0, -.01, 1.62])).sum(1).mean()); bpy.context.view_layer.objects.active = o; o.select_set(True)
    c = o.copy(); c.data = o.data.copy(); S.collection.objects.link(c); setco(c.data, v - n * .006); c.modifiers.new('hit', 'COLLISION'); c.collision.thickness_outer = .001; c.collision.thickness_inner = .02; c.collision.cloth_friction = 14
    x, y, z = v.T; low, top = 1.487, 1.600 + .34 * y; u = np.clip((z - low) / (top - low), 0, 1); hold = np.maximum(ss(.90, 1.02, (z - low) / (top - low)), ss(low + .010, low, z)); a = .30 * u; r = v.copy(); r[:, 0] = x * np.cos(a) - y * np.sin(a); r[:, 1] = x * np.sin(a) + y * np.cos(a);
    g = o.vertex_groups.new(name='hold'); q = np.round(np.clip(hold, 0, 1), 2); [g.add(np.nonzero(q == k)[0].tolist(), float(k), 'REPLACE') for k in np.unique(q) if k > 0]; print('HOOD       %d points, %d of them loose' % (len(v), (hold < .5).sum()), v.min(0).round(3), v.max(0).round(3))
    R = np.random.default_rng(3); q = sum(np.sin(v @ (d / np.linalg.norm(d) * 2 * np.pi / l) + p) for d, l, p in zip(R.normal(size=(12, 3)) * [.6, .6, 1.4], R.uniform(.016, .045, 12), R.uniform(0, 6.28, 12))) / 12 ** .5; dent = n * (np.maximum(q, -.4) * .0025 * (1 - hold))[:, None]; setco(o.data, r + dent)
    o.shape_key_add(name='Basis'); k = o.shape_key_add(name='worn'); k.data.foreach_set('co', (v + dent).astype('f').ravel()); k.value = 0; k.keyframe_insert('value', frame=1); k.value = 1; k.keyframe_insert('value', frame=12)
    m = o.modifiers.new('c', 'CLOTH'); s = m.settings; s.quality = 8; s.mass = .12; s.air_damping = 1.5; s.bending_model = 'ANGULAR'; s.tension_stiffness = s.compression_stiffness = 15; s.shear_stiffness = 7.5; s.bending_stiffness = .05; s.tension_damping = s.compression_damping = 6; s.shear_damping = 6; s.bending_damping = .4; s.vertex_group_mass = 'hold'; s.pin_stiffness = 1; s.shrink_min = -.05
    b = m.collision_settings; b.collision_quality = 3; b.distance_min = .0015; b.use_self_collision = False; m.point_cache.frame_start = 1; m.point_cache.frame_end = N; S.frame_start = 1; S.frame_end = N; last = v
    for f in range(1, N + 1):
        S.frame_set(f)
        if f % 8 == 0 or f == N: e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); w = co(e.data).astype('f8'); d = np.linalg.norm(w - v, axis=1); print('FRAME      %d after %.0f s: moved %.1f mm on average where it is loose, %.1f at most, still moving %.2f mm' % (f, time.time() - T0, 1e3 * d[hold < .5].mean(), 1e3 * d.max(), 1e3 * np.linalg.norm(w - last, axis=1).mean() / 8)); last = w
    # jersey is too soft for crumples as small as its own threads: those are evened out
    e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]); e = np.concatenate([e, e[:, ::-1]]); near = np.maximum(np.bincount(e[:, 0], minlength=len(v)), 1)[:, None]
    for _ in range(4): w += (np.stack([np.bincount(e[:, 0], w[e[:, 1], k], len(v)) for k in range(3)], 1) / near - w) * (.5 * (1 - hold))[:, None]
    np.savez(P + 'tex/crew_drape_hood' + '.npz', was=v.astype('f'), now=w.astype('f'), tri=t); print('DONE       %.0f s' % (time.time() - T0))
if A[0] == 'map':
    from mathutils.bvhtree import BVHTree
    d, h = [np.load(P + 'tex/' + k + '.npz') for k in (os.environ.get('AS', 'crew_drape'), 'crew_drape_hood')]; was, now = [np.concatenate([d[k], h[k]]) for k in ('was', 'now')]; t = np.concatenate([d['tri'], h['tri'] + len(d['was'])]); 
    # what every piece of the page's shape is: the thing in crew.blend that most of its points lie on. 1: the overalls, 2: the hood, 3: the collar, 0: helmet, ear cups, strap, face, shoes. tex/crew-kind.bin, for film3.py
    bpy.ops.wm.open_mainfile(filepath=P + 'crew.blend', use_scripts=False); KIND = {'coverall_done': 1, 'balaclava': 2, 'collar': 3}; p = np.fromfile(P + 'tex/crew-verts.bin', '<f4').reshape(-1, 3); idx = np.fromfile(P + 'tex/crew-tris.bin', '<u4').reshape(-1, 3).astype('i8'); n = idx.max() + 1; q = np.stack([p[:n, 0], -p[:n, 2], p[:n, 1]], 1).astype('f8')
    best = np.full(n, 9.); what = np.zeros(n, 'i'); names = []
    for o in bpy.data.objects:
        if o.type != 'MESH' or o.name == 'hands': continue
        M = np.array(o.matrix_world); b = BVHTree.FromPolygons((co(o.data).astype('f8') @ M[:3, :3].T + M[:3, 3]).tolist(), tris(o.data).tolist()); names.append(o.name); d_ = np.array([(lambda r: 9. if r[0] is None else r[3])(b.find_nearest(k, .01)) for k in q.tolist()]); near_ = d_ < best; best[near_] = d_[near_]; what[near_] = len(names) - 1
    w_ = np.unique(np.round(q, 5), axis=0, return_inverse=True)[1].ravel(); lab = np.arange(w_.max() + 1); e = np.concatenate([w_[idx[:, [0, 1]]], w_[idx[:, [1, 2]]]])
    while True:   # pieces that hang together get the same number
        m_ = np.minimum(lab[e[:, 0]], lab[e[:, 1]]); new = lab.copy(); np.minimum.at(new, lab[e[:, 0]], m_); np.minimum.at(new, lab[e[:, 1]], m_); np.minimum.at(new, e[:, 0], m_); np.minimum.at(new, e[:, 1], m_); new = new[new]
        if (new == lab).all(): break
        lab = new
    piece = lab[w_]; kind = np.zeros(n, 'u1'); told = {}
    for k in np.unique(piece): i = np.nonzero(piece == k)[0]; name = names[np.bincount(what[i]).argmax()]; kind[i] = KIND.get(name, 0); told[name] = told.get(name, 0) + 1
    kind.tofile(P + 'tex/crew-kind.bin'); print('PIECES     %d:' % len(np.unique(piece)), told, 'after %.0f s' % (time.time() - T0))
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = 48
    W = bpy.data.worlds.new('w'); S.world = W; W.light_settings.distance = .11; S.render.bake.target = 'VERTEX_COLORS'
    def shade(v, name):   # how open each point lies, 0 to 1, as far as the cloth itself is in the way
        me = bpy.data.meshes.new(name); me.from_pydata(v.tolist(), [], t.tolist()); me.update(); [setattr(p, 'use_smooth', True) for p in me.polygons]; o = bpy.data.objects.new(name, me); S.collection.objects.link(o); a = me.color_attributes.new('ao', 'FLOAT_COLOR', 'POINT'); me.color_attributes.active_color = a; [x.select_set(False) for x in bpy.data.objects]; o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.object.bake(type='AO', target='VERTEX_COLORS'); c = np.empty(len(v) * 4, 'f'); a.data.foreach_get('color', c); bpy.data.objects.remove(o); return c.reshape(-1, 4)[:, 0]
    open_, before = shade(now, 'now'), shade(was, 'was'); print('OPEN       %.2f with the new folds, %.2f before, after %.0f s' % (open_.mean(), before.mean(), time.time() - T0))
    page = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1); R = lambda k: (lambda a: a.reshape(int((len(a) / 4) ** .5), -1, 4)[::-1])(np.fromfile(P + 'tex/crew-%s.bin' % k, '<f4')); pos, face = R('pos'), R('face'); N = pos.shape[0]; on = np.nonzero(pos[..., 3].ravel() > .5)[0]
    q = pos.reshape(-1, 4)[on, :3]; q = np.stack([q[:, 0], -q[:, 2], q[:, 1]], 1); f = face.reshape(-1, 4)[on, :3]; tree = BVHTree.FromPolygons(was.tolist(), t.tolist()); hit = np.zeros(len(on), 'i') - 1; at = np.zeros((len(on), 3)); near = tree.find_nearest
    for i, k in enumerate(q.tolist()):
        r = near(k, .006)
        if r[0] is not None: hit[i] = r[2]; at[i] = r[0]
    ok = hit >= 0; T = t[hit[ok]]; a, b, c = [was[T[:, i]].astype('f8') for i in range(3)]; e0, e1, e2 = b - a, c - a, at[ok] - a; d00, d01, d11, d20, d21 = [(x * y).sum(1) for x, y in ((e0, e0), (e0, e1), (e1, e1), (e2, e0), (e2, e1))]; den = np.maximum(d00 * d11 - d01 * d01, 1e-18); v_ = (d11 * d20 - d01 * d21) / den; w_ = (d00 * d21 - d01 * d20) / den; w = np.clip(np.stack([1 - v_ - w_, v_, w_], 1), 0, 1); w /= w.sum(1, keepdims=True)
    put = lambda x: (x[T] * w[..., None]).sum(1) if x.ndim > 1 else (x[T] * w).sum(1); nn, wn = page(normals(now.astype('f8'), t)), page(normals(was.astype('f8'), t)); far = np.linalg.norm(at[ok] - q[ok], axis=1); same = (put(wn) * f[ok]).sum(1) / np.maximum(np.linalg.norm(put(wn), axis=1) * np.linalg.norm(f[ok], axis=1), 1e-6); good = (far < .0045) & (same > .55)
    out = lambda x, n: (lambda o: (o.reshape(-1, n).__setitem__(on[ok][good], x[good].reshape(-1, n)), o)[1])(np.zeros((N, N, n), 'f')); n_ = put(nn); n_ /= np.linalg.norm(n_, axis=1, keepdims=True); np.savez(P + 'tex/crew_fold.npz', nor=out(n_, 3).astype('f2'), move=out(put(page(now - was)), 3).astype('f2'), open=out(np.clip(put(open_ / np.maximum(before, .05)), .2, 1.3), 1)[..., 0].astype('f2'), on=out(np.ones(len(T)), 1)[..., 0] > 0)
    print('MAPPED     %.1f%% of the picture is overalls, %.1f mm off at most, after %.0f s' % (100 * good.sum() / N / N, 1e3 * far[good].max(), time.time() - T0))
    # and how far each point of the shape on the page moved: tex/crew-verts.bin has them in the page's own order (points_ in site/scripts/clip/_real.js)
    p = np.fromfile(P + 'tex/crew-verts.bin', '<f4').reshape(-1, 3); q = np.stack([p[:, 0], -p[:, 2], p[:, 1]], 1); step = np.zeros((len(p), 3)); mv = (now - was).astype('f8')
    for i, k in enumerate(q.tolist()):
        r = near(k, .006)
        if r[0] is None: continue
        T = t[r[2]]; a, b, c = was[T].astype('f8'); e0, e1, e2 = b - a, c - a, np.array(r[0]) - a; d00, d01, d11, d20, d21 = e0 @ e0, e0 @ e1, e1 @ e1, e2 @ e0, e2 @ e1; g = max(d00 * d11 - d01 * d01, 1e-18); v_, w_ = (d11 * d20 - d01 * d21) / g, (d00 * d21 - d01 * d20) / g; step[i] = (mv[T] * np.clip([1 - v_ - w_, v_, w_], 0, 1)[:, None]).sum(0) * (1 - ss(.003, .0055, r[3]))
    np.clip(np.round(page(step) / .0003), -127, 127).astype('i1').tofile(P + 'tex/crew-drape.bin'); print('POINTS     %d of %d moved, %.1f mm at most, after %.0f s' % ((np.abs(step).sum(1) > 0).sum(), len(p), 1e3 * np.linalg.norm(step, axis=1).max(), time.time() - T0))
