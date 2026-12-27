# Photo detail. Every object gets its own patch of room.png, laid on from the photo's camera, with the lighting divided out,
# so the surfaces carry the real dirt, rust and labels while the 3D lights still light them.
import json, time
SKIP = ('SM_Cable', 'SM_Patch', 'SM_Mixer', 'SM_Records_Stack', 'SM_Tape_Reel', 'SM_Press_Hand_Wheel', 'SM_Synth_Knobs', 'SM_Press_Pipes', 'SM_Case_Back_E_Handle', 'SM_Ceiling_Light', 'SM_Ceiling_Frames', 'SM_Wall_Seams')
AW = 4096
def _exr(path):
    im = bpy.data.images.load(path, check_existing=False); w, h = im.size; a = np.empty(w * h * 4, 'f'); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(h, w, 4)[::-1]
def _override():
    m = bpy.data.materials.get('MAT_ID_Pass') or bpy.data.materials.new('MAT_ID_Pass'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N = t.nodes.new
    oi, ge, sp_, cb, em, out = N('ShaderNodeObjectInfo'), N('ShaderNodeNewGeometry'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeCombineColor'), N('ShaderNodeEmission'), N('ShaderNodeOutputMaterial')
    vt = N('ShaderNodeVectorMath'); vt.operation = 'DOT_PRODUCT'; L = t.links.new
    L(oi.outputs['Object Index'], cb.inputs[0]); L(ge.outputs['Position'], sp_.inputs[0]); L(sp_.outputs['Y'], cb.inputs[1]); L(ge.outputs['Normal'], vt.inputs[0]); L(ge.outputs['Incoming'], vt.inputs[1]); L(vt.outputs['Value'], cb.inputs[2])
    sl = N('ShaderNodeAttribute'); sl.attribute_name = 'slot'; mm = N('ShaderNodeMath'); mm.operation = 'MULTIPLY_ADD'; L(sl.outputs['Fac'], mm.inputs[0]); mm.inputs[1].default_value = 10.; L(vt.outputs['Value'], mm.inputs[2]); L(mm.outputs[0], cb.inputs[2])
    L(cb.outputs[0], em.inputs['Color']); L(em.outputs[0], out.inputs[0]); return m
def meshes(): return [o for o in S.objects if o.type == 'MESH' and not o.hide_render]
def idmap(save=True):
    obs = meshes(); names = ['-']
    for i, o in enumerate(obs): o.pass_index = i + 1; names.append(o.name)
    r, c, vl = S.render, S.cycles, S.view_layers[0]; keep = (c.samples, c.use_denoising, c.pixel_filter_type, c.filter_width, r.resolution_percentage, r.filepath, c.use_adaptive_sampling)
    S.camera = bpy.data.objects['CAM_Photo_Match']; vl.material_override = _override(); r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_depth = '32'
    c.samples = 1; c.use_denoising = False; c.pixel_filter_type = 'BOX'; c.filter_width = .01; r.resolution_percentage = 100; r.filepath = ROOT + '/renders/_id.exr'; r.use_border = False
    bpy.ops.render.render(write_still=True, scene=S.name)
    vl.material_override = None; c.samples, c.use_denoising, c.pixel_filter_type, c.filter_width, r.resolution_percentage, r.filepath, c.use_adaptive_sampling = keep; r.image_settings.file_format = 'PNG'; r.image_settings.color_depth = '8'
    a = _exr(ROOT + '/renders/_id.exr'); ID = np.rint(a[..., 0]).astype('i2'); Z = a[..., 1] + D0; SL = np.floor((a[..., 2] + 1.5) / 10); C = a[..., 2] - 10 * SL
    if save: np.savez_compressed(ROOT + '/renders/_id.npz', id=ID, z=Z.astype('f4'), c=C.astype('f2'), slot=SL.astype('i1'), names=np.array(names))
    return ID, Z, C, names
def layout():
    """Patch size and place on the sheet for each object."""
    bpy.context.view_layer.update(); L = {}
    for o in meshes():
        if o.name.startswith(SKIP): o['ph_off'] = (0., 0., 0.); continue
        n = len(o.data.vertices); v = np.empty(n * 3, 'f'); o.data.vertices.foreach_get('co', v); M = np.array(o.matrix_world); v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; d = v[:, 1] + D0
        if o.name in ('SM_Floor', 'SM_Walls', 'SM_Ceiling', 'SM_Baseboard'): b = (-64, -64, IW + 64, IH + 64) if o.name != 'SM_Ceiling' else (-64, -64, IW + 64, 60)
        else:
            k = d > .3; px, py = VX + F * v[k, 0] / d[k], HY + F * (H - v[k, 2]) / d[k]; pad = 10
            b = (max(-64, int(px.min()) - pad), max(-64, int(py.min()) - pad), min(IW + 64, int(px.max()) + pad), min(IH + 64, int(py.max()) + pad))
        if b[2] - b[0] < 4 or b[3] - b[1] < 4: o['ph_off'] = (0., 0., 0.); continue
        L[o.name] = [b[0], b[1], b[2] - b[0], b[3] - b[1], 0, 0]
    x = y = hh = 0
    for n in sorted(L, key=lambda n: -L[n][3]):
        w, h = L[n][2:4]
        if x + w > AW: x, y, hh = 0, y + hh + 2, 0
        L[n][4:] = [x, y]; x += w + 2; hh = max(hh, h)
    AH = int(np.ceil((y + hh) / 16) * 16)
    for n, (x0, y0, w, h, ax, ay) in L.items(): o = bpy.data.objects[n]; big = n in ('SM_Floor', 'SM_Walls', 'SM_Ceiling', 'SM_Baseboard'); o['ph_off'] = (float(ax - x0), float(ay - y0), 1.); o['ph_par'] = (-.02 if big else 0., 99. if big else .13, 0.); o['ph_lo'] = (x0 + 1., y0 + 1., 0.); o['ph_hi'] = (x0 + w - 1., y0 + h - 1., 0.)
    mt = {o.name: [m.name[4:] for m in o.data.materials] for o in meshes()}
    json.dump({'AW': AW, 'AH': AH, 'items': L, 'mats': mt, 'F': F, 'VX': VX, 'HY': HY, 'H': H, 'D0': D0}, open(ROOT + '/renders/_layout.json', 'w')); print('sheet', AW, AH, len(L), 'patches'); return AH
def _img(name, a, path=None):                                       # numpy (top row first) to a Blender float image
    h, w = a.shape[:2]; im = bpy.data.images.get(name)
    if im and tuple(im.size) != (w, h): bpy.data.images.remove(im); im = None
    if not im: im = bpy.data.images.new(name, w, h, alpha=True, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; im.alpha_mode = 'CHANNEL_PACKED'
    b = np.ones((h, w, 4), 'f'); b[..., :a.shape[2]] = a; im.pixels.foreach_set(b[::-1].ravel()); im.update(); im.use_fake_user = True; return im
def sheet(a=None, z=None):
    """Load the photo sheet written by layer.py, or start from a flat grey one."""
    AH = json.load(open(ROOT + '/renders/_layout.json'))['AH']
    if a is None: a = np.load(ROOT + '/renders/_A.npy').astype('f'); z = np.load(ROOT + '/renders/_Z.npy').astype('f')
    tones(); A = _img('TX_Photo_Detail', a); Z = _img('TX_Photo_Depth', np.dstack([z, np.load(ROOT + '/renders/_F.npy').astype('f'), z * 0])); node_group(A, Z, AH); return A, Z
TONE_FIX = {('SM_Mixer', 'Synth_Shell'): (.050, .051, .052), ('SM_Workbench', 'Steel_Dark'): (.115, .12, .125), ('SM_Workbench', 'Latch_Dark'): (.035, .042, .044), ('SM_Case_Under_Bench', 'Caster'): (.50, .515, .53)}
def tones():
    """Tell every object the photo's average colour for each of its materials, so sides the photo never saw still match."""
    import os; f = ROOT + '/renders/_tones.json'; T = json.load(open(f)) if os.path.exists(f) else {'obj': {}, 'mat': {}}
    for o in meshes():
        for m in o.data.materials:
            if 'base' not in m: continue
            n = m.name[4:]; v = TONE_FIX[o.name, n] if (o.name, n) in TONE_FIX else tuple(m['base']) if o.name.startswith(SKIP) or n == 'Caster' else T['obj'].get(o.name, {}).get(n) or T['mat'].get(n) or tuple(m['base']); o['tn_' + n] = tuple(float(x) for x in v)
def node_group(A, Z, AH):
    g = bpy.data.node_groups.get('NG_Photo_Detail')
    if not g:
        g = bpy.data.node_groups.new('NG_Photo_Detail', 'ShaderNodeTree'); g.interface.new_socket('Color', in_out='OUTPUT', socket_type='NodeSocketColor'); g.interface.new_socket('Mask', in_out='OUTPUT', socket_type='NodeSocketFloat'); g.interface.new_socket('Graze', in_out='OUTPUT', socket_type='NodeSocketFloat')
    if not any(getattr(i, 'name', '') == 'Graze' for i in g.interface.items_tree): g.interface.new_socket('Graze', in_out='OUTPUT', socket_type='NodeSocketFloat')
    if not any(getattr(i, 'name', '') == 'Fill' for i in g.interface.items_tree): g.interface.new_socket('Fill', in_out='OUTPUT', socket_type='NodeSocketFloat')
    g.nodes.clear(); t = NT.__new__(NT); t.t = g; out = g.nodes.new('NodeGroupOutput'); ge = g.nodes.new('ShaderNodeNewGeometry'); s = g.nodes.new('ShaderNodeSeparateXYZ'); g.links.new(ge.outputs['Position'], s.inputs[0])
    def ob(name): x = g.nodes.new('ShaderNodeAttribute'); x.attribute_type = 'OBJECT'; x.attribute_name = name; q = g.nodes.new('ShaderNodeSeparateXYZ'); g.links.new(x.outputs['Vector'], q.inputs[0]); return q.outputs
    off, par, lo, hi = ob('ph_off'), ob('ph_par'), ob('ph_lo'), ob('ph_hi'); d = t.ma('ADD', s.outputs[1], D0); px = t.ma('ADD', t.ma('MULTIPLY', t.ma('DIVIDE', s.outputs[0], d), F), VX); py = t.ma('ADD', t.ma('MULTIPLY', t.ma('DIVIDE', t.ma('SUBTRACT', H, s.outputs[2]), d), F), HY)
    u = t.ma('DIVIDE', t.ma('ADD', px, off[0]), AW); v = t.ma('SUBTRACT', 1., t.ma('DIVIDE', t.ma('ADD', py, off[1]), AH)); uv = t.n('CombineXYZ', i0=u, i1=v)
    def tex(im, ip): x = g.nodes.new('ShaderNodeTexImage'); x.image = im; x.interpolation = ip; x.extension = 'CLIP'; g.links.new(uv, x.inputs[0]); return x.outputs
    a, zc = tex(A, 'Linear'), tex(Z, 'Closest'); zs = g.nodes.new('ShaderNodeSeparateColor'); g.links.new(zc[0], zs.inputs[0]); z = zs.outputs
    sb = g.nodes.new('ShaderNodeVectorMath'); sb.operation = 'SUBTRACT'; sb.inputs[0].default_value = tuple(CAM); g.links.new(ge.outputs['Position'], sb.inputs[1]); nm = g.nodes.new('ShaderNodeVectorMath'); nm.operation = 'NORMALIZE'; g.links.new(sb.outputs[0], nm.inputs[0]); dt = g.nodes.new('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'; g.links.new(nm.outputs[0], dt.inputs[0]); g.links.new(ge.outputs['Normal'], dt.inputs[1])
    face = t.n('MapRange', {'interpolation_type': 'SMOOTHSTEP'}, i0=dt.outputs['Value'], i1=par[0], i2=t.ma('ADD', par[0], .025), i3=0., i4=1.)
    front = t.ma('MULTIPLY', t.ma('GREATER_THAN', d, .3), t.ma('MULTIPLY', t.ma('MULTIPLY', t.ma('GREATER_THAN', px, lo[0]), t.ma('LESS_THAN', px, hi[0])), t.ma('MULTIPLY', t.ma('GREATER_THAN', py, lo[1]), t.ma('LESS_THAN', py, hi[1])))); seen = t.ma('MAXIMUM', t.ma('LESS_THAN', z[0], .01), t.ma('LESS_THAN', t.ma('SUBTRACT', d, z[0]), par[1]))
    m = t.ma('MULTIPLY', t.ma('MULTIPLY', a[1], off[2]), t.ma('MULTIPLY', face, t.ma('MULTIPLY', front, seen))); g.links.new(a[0], out.inputs[0]); g.links.new(m, out.inputs[1]); g.links.new(t.ss(dt.outputs['Value'], .55, .25), out.inputs[2]); g.links.new(t.ma('MULTIPLY', zs.outputs[1], m), out.inputs[3]); return g
def attach(skip=('Light_Panel', 'Wall_Seam', 'ID_Pass'), keep_metal=.45):
    """Put the photo colour in front of each material's own colour wherever the photo can see that spot."""
    g = bpy.data.node_groups['NG_Photo_Detail']
    for n, m in MAT.items():
        t = m.node_tree; b = next((x for x in t.nodes if x.type == 'BSDF_PRINCIPLED'), None)
        if n in skip or b is None or any(x.type == 'GROUP' and x.node_tree == g for x in t.nodes): continue
        gn = t.nodes.new('ShaderNodeGroup'); gn.node_tree = g; T = NT.__new__(NT); T.t = t; old = lambda k: b.inputs[k].links[0].from_socket if b.inputs[k].links else (tuple(b.inputs[k].default_value)[:3] if b.inputs[k].type == 'RGBA' else b.inputs[k].default_value)
        c0, ph = old('Base Color'), gn.outputs[0]
        if 'base' in m:
            def vm(op, a, c): x = t.nodes.new('ShaderNodeVectorMath'); x.operation = op; T.set(x.inputs[0], a) if isinstance(a, bpy.types.NodeSocket) else setattr(x.inputs[0], 'default_value', a); T.set(x.inputs[1], c) if isinstance(c, bpy.types.NodeSocket) else setattr(x.inputs[1], 'default_value', c); return x.outputs[0]
            ra = vm('DIVIDE', c0, tuple(max(v, 1e-3) for v in m['base'])); at = t.nodes.new('ShaderNodeAttribute'); at.attribute_type = 'OBJECT'; at.attribute_name = 'tn_' + n; c0 = vm('MULTIPLY', ra, at.outputs['Vector'])
            if n != 'Ceiling': ph = vm('MULTIPLY', ph, ra if n in ('Hose', 'Floor', 'Wall') else T.mix(gn.outputs[2], (1., 1., 1.), ra))
        t.links.new(T.mix(gn.outputs[1], c0, ph), b.inputs['Base Color'])
        q = old('Metallic')
        if isinstance(q, bpy.types.NodeSocket) or q > 0: t.links.new(T.ma('MULTIPLY', q, T.ma('SUBTRACT', 1., T.ma('MULTIPLY', gn.outputs[1], 1 - keep_metal))), b.inputs['Metallic'])
        e = old('Emission Strength')
        if not isinstance(e, bpy.types.NodeSocket) and e == 0: b.inputs['Emission Color'].default_value = (1, 1, 1, 1); t.links.new(gn.outputs[3], b.inputs['Emission Strength'])
        if n in ('VU_Face', 'Screen_Blue'): t.links.new(T.ma('MULTIPLY', e, T.ma('SUBTRACT', 1., gn.outputs[1])), b.inputs['Emission Strength'])
def grab(name, pct=50, samples=32):
    r, c = S.render, S.cycles; S.camera = bpy.data.objects['CAM_Photo_Match']; r.use_border = False; r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_depth = '32'; k = c.samples; c.samples = samples; r.resolution_percentage = pct; r.filepath = ROOT + '/renders/_r.exr'; t = time.time()
    bpy.ops.render.render(write_still=True, scene=S.name); r.image_settings.file_format = 'PNG'; r.image_settings.color_depth = '8'; c.samples = k; r.resolution_percentage = 100; np.save(ROOT + '/renders/' + name + '.npy', _exr(ROOT + '/renders/_r.exr')[..., :3].astype('f2')); print('grab', name, round(time.time() - t, 1), 's')
def begin():
    """Fresh start: outline map, sheet layout, flat starting colours."""
    idmap(); AH = layout(); a = np.full((AH, AW, 4), .55, 'f'); a[..., 3] = 1; L = json.load(open(ROOT + '/renders/_layout.json'))['items']
    for n in ('SM_Floor', 'SM_Walls', 'SM_Ceiling'): x0, y0, w, h, ax, ay = L[n]; a[ay:ay + h, ax:ax + w, :3] = .72
    np.save(ROOT + '/renders/_A.npy', a.astype('f2')); np.save(ROOT + '/renders/_Z.npy', np.zeros((AH, AW), 'f2')); np.save(ROOT + '/renders/_F.npy', np.zeros((AH, AW), 'f2')); sheet(); attach()
def later(fn):                                                      # run a long render after this call has returned, then leave a note on disk
    f = ROOT + '/renders/_done.txt'; open(f, 'w').write('')
    def go():
        try: fn(); open(f, 'w').write('ok')
        except Exception as e: open(f, 'w').write('error ' + repr(e))
    bpy.app.timers.register(go, first_interval=.3)
print('photo tools ready')
