# bake.py SIZE SAMPLES [NAME]   Lights the gear on its table in the white room. Writes gear/raw/NAME_{lit,col,nor}.npy (linear light, plain colour, direction)
# What faces him is lit as seen from his eyes, what faces the room as seen from the wide spot, so every shine is where it belongs. In quarters, each kept as soon as it is done: a run that was stopped goes on where it was
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from set import *
N, SMP = int(ARG[0]), int(ARG[1]); NAME = ARG[2] if len(ARG) > 2 else 'full'; RAW = ROOT + '/gear/raw'; PD = RAW + '/parts'; os.makedirs(PD, exist_ok=True); T0 = time.time(); BORN = os.path.getmtime(ROOT + '/gear/gear.blend')
S, o, got = setup(); bpy.context.preferences.edit.use_global_undo = False
for q in got:   # its purple light comes and goes with the music: the site adds that itself
    for s in q.material_slots:
        for n in s.material.node_tree.nodes if s.material and s.material.node_tree else ():
            k = {'BSDF_PRINCIPLED': 'Emission Strength', 'EMISSION': 'Strength'}.get(n.type)
            if k: i = n.inputs[k]; [s.material.node_tree.links.remove(l) for l in list(i.links)]; i.default_value = 0
me = o.data; EYES, WIDE = [stage.b(p) for p in ((-.03, 1.6, -.44), (0, 1.12, 3.3))]; n = len(me.loops); uv = np.empty(n * 2, 'f'); me.uv_layers['atlas'].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); mine = np.zeros(n, bool)
for p in me.polygons: a, b = (EYES - p.center).normalized().dot(p.normal), (WIDE - p.center).normalized().dot(p.normal); mine[list(p.loop_indices)] = a >= b
t = me.uv_layers.new(name='tile'); me.uv_layers['atlas'].active_render = False; me.uv_layers.active = t; t.active_render = True; H = N // 2; E = 8; T = H + 2 * E
im = bpy.data.images.new('baked', T, T, float_buffer=True); im.colorspace_settings.name = 'Linear Rec.709'
for m in {m for m in me.materials if m}: q = m.node_tree.nodes.new('ShaderNodeTexImage'); q.image = im; m.node_tree.nodes.active = q
S.cycles.device = 'GPU'; C = S.cycles; C.use_adaptive_sampling = False; C.use_denoising = False; B = S.render.bake; B.use_selected_to_active = False; B.margin = 3; B.margin_type = 'EXTEND'; B.view_from = 'ACTIVE_CAMERA'; B.use_clear = True; bpy.ops.object.select_all(action='DESELECT'); o.hide_render = False; o.select_set(True); bpy.context.view_layer.objects.active = o
cams = []
for w in (EYES, WIDE): c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); S.collection.objects.link(c); c.location = w; c.rotation_euler = (V((0, 0, 1)) - w).to_track_quat('-Z', 'Y').to_euler(); cams.append(c)
bpy.context.view_layer.update(); print('READY %.0f s, bounces %d, %.0f%% of it faces him' % (time.time() - T0, C.max_bounces, mine.mean() * 100), flush=True)
def shoot(k, samples, **how):
    out = np.zeros((N, N, 3), 'f4')
    for side, who in enumerate((mine, ~mine) if k == 'lit' else (mine | True,)):
        S.camera = cams[side]
        for q in range(4):
            i, j = q % 2, q // 2; f = '%s/%s_%s_%d_%d_%d_%d.npy' % (PD, NAME, k, N, samples, side, q)
            if os.path.exists(f) and os.path.getmtime(f) > BORN: a = np.load(f)
            else:
                u = (uv * N - np.array([i * H - E, j * H - E])) / T; u[~who] = -9; t.data.foreach_set('uv', u.astype('f').ravel()); me.update(); C.samples = samples; C.seed = side * 4 + q; bpy.ops.object.bake(**how); px = np.empty(T * T * 4, 'f'); im.pixels.foreach_get(px); a = px.reshape(T, T, 4)[E:E + H, E:E + H, :3].astype('f2'); np.save(f + '.tmp.npy', a); os.replace(f + '.tmp.npy', f); print('BAKED', k, 'side %d quarter %d, %.0f s' % (side + 1, q + 1, time.time() - T0), flush=True)
            at = out[j * H:(j + 1) * H, i * H:(i + 1) * H]; new = (at.sum(2) == 0) & (a.sum(2) > 0); at[new] = a[new]
    np.save('%s/%s_%s.npy' % (RAW, NAME, k), out.astype('f2')); print('SAVED', k, 'mean %.3f where there is something, %.0f s' % (out[out.sum(2) > 0].mean(), time.time() - T0), flush=True)
shoot('nor', 4, type='NORMAL', normal_space='OBJECT'); shoot('col', 4, type='DIFFUSE', pass_filter={'COLOR'}); shoot('lit', SMP, type='COMBINED'); print('BAKE DONE')
