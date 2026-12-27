# Materials. Colours are sampled from room.png, wear and rust are procedural.
MAT = {}
class NT:
    def __init__(s, name):
        m = bpy.data.materials.get('MAT_' + name) or bpy.data.materials.new('MAT_' + name)
        m.use_nodes = True; s.t = m.node_tree; s.t.nodes.clear(); s.m = m; MAT[name] = m
        s.out = s.t.nodes.new('ShaderNodeOutputMaterial'); s.b = s.t.nodes.new('ShaderNodeBsdfPrincipled'); s.t.links.new(s.b.outputs[0], s.out.inputs[0])
    def set(s, sock, v):
        if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, sock)
        elif isinstance(v, (tuple, list)) and len(v) == 3 and sock.type == 'RGBA': sock.default_value = (*v, 1)
        else: sock.default_value = v
    def n(s, kind, props={}, out=0, **inp):
        x = s.t.nodes.new('ShaderNode' + kind)
        for k, v in props.items(): setattr(x, k, v)
        for k, v in inp.items(): s.set(x.inputs[int(k[1:])] if k[0] == 'i' and k[1:].isdigit() else x.inputs[k.replace('_', ' ')], v)
        return x.outputs[out]
    def ma(s, op, a, b=0., c=0.): x = s.t.nodes.new('ShaderNodeMath'); x.operation = op; [s.set(x.inputs[i], v) for i, v in enumerate((a, b, c))]; return x.outputs[0]
    def mix(s, f, a, b): x = s.t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; s.set(x.inputs[0], f); s.set(x.inputs[6], a); s.set(x.inputs[7], b); return x.outputs[2]
    def ss(s, v, lo, hi, a=0., b=1.): return s.n('MapRange', {'interpolation_type': 'SMOOTHSTEP'}, i0=v, i1=lo, i2=hi, i3=a, i4=b)
    def pos(s, sc=(1, 1, 1), obj=False):
        p = s.n('TexCoord', out=3) if obj else s.n('NewGeometry', out=0)
        return s.n('Mapping', i0=p, i3=sc)
    def noise(s, v, sc, det=4., ro=.55): return s.n('TexNoise', i0=v, Scale=sc, Detail=det, Roughness=ro)
    def attr(s, name='wear', out=2): return s.n('Attribute', {'attribute_name': name}, out=out)
    def bsdf(s, **k):
        for a, v in k.items(): s.set(s.b.inputs[a.replace('_', ' ')], v)
    def bump(s, h, st, dist=.002): s.set(s.b.inputs['Normal'], s.n('Bump', Height=h, Strength=st, Distance=dist))

RUST, STAIN = (.27, .105, .04), (.60, .40, .27)
def enamel(name, base, rust=.5, specks=.8, grime=.5, rough=.36, metal=0., obj=False, streak=0., rcol=RUST, scol=STAIN, coat=0., bump=.35, rvar=.18):
    """Painted metal: dull patches, rust creeping in from worn edges, scattered rust specks."""
    t = NT(name); t.m['base'] = tuple(base); p = t.pos(obj=obj); a = t.noise(p, 2.6, 5., .6); c = t.noise(p, 15., 4.); f = t.noise(p, 75., 5., .7); w = t.ma('POWER', t.attr(), .7)
    f2 = t.noise(p, 190., 4., .65); v = t.ma('ADD', t.ma('MULTIPLY', w, .345), t.ma('ADD', t.ma('ADD', t.ma('MULTIPLY', f, .40), t.ma('MULTIPLY', f2, .34)), t.ma('MULTIPLY', c, .28)))
    th = .985 - .055 * rust; edge = t.ss(v, th, th + .05); halo = t.ss(v, th - .05, th + .05)
    vo = t.t.nodes.new('ShaderNodeTexVoronoi'); t.set(vo.inputs[0], p); vo.inputs['Scale'].default_value = 27.
    rnd = t.n('SeparateColor', i0=vo.outputs[1]); pick = t.ma('GREATER_THAN', rnd, 1 - .17 * specks); sp = t.ma('MULTIPLY', pick, t.ss(vo.outputs[0], .085, .035)); sph = t.ma('MULTIPLY', pick, t.ss(vo.outputs[0], .17, .05))
    if streak:                                                      # rust runs down from the specks
        r = t.noise(t.pos((38, 38, 1.1), obj), 1., 3.); sph = t.ma('MAXIMUM', sph, t.ma('MULTIPLY', t.ss(r, .63, .74), streak))
    m = t.ma('MAXIMUM', edge, sp) if rust else 0.; h = t.ma('MULTIPLY', t.ma('MAXIMUM', halo, sph), .55) if rust else 0.
    g = t.ma('MULTIPLY', t.ss(a, .42, .68), .16 * grime); col = t.mix(g, base, tuple(x * k for x, k in zip(base, (.62, .60, .56)))); col = t.mix(h, col, scol)
    col = t.mix(m, col, t.mix(t.ss(f, .35, .65), rcol, tuple(min(1, x * 1.9) for x in rcol)))
    t.bsdf(Base_Color=col, Metallic=metal, Roughness=t.ma('ADD', t.ma('MULTIPLY', m, .4), t.ma('ADD', rough, t.ma('MULTIPLY', t.ma('SUBTRACT', c, .5), rvar))), Coat_Weight=coat, Coat_Roughness=.12)
    t.bump(t.ma('ADD', t.ma('MULTIPLY', m, -.6), t.ma('MULTIPLY', f, .10)), bump); return t
def steel(name, lo, hi, rough=.28, sc=(70, 70, 1.2), rust=.25, obj=False, metal=1., spread=.16):
    """Brushed metal with streaks along one direction."""
    t = NT(name); t.m['base'] = tuple((x + y) / 2 for x, y in zip(lo, hi)); s_ = t.noise(t.pos(sc, obj), 1., 5., .62); p = t.pos(obj=obj); c = t.noise(p, 13., 4.); f = t.noise(p, 80., 5., .7); w = t.attr()
    col = t.mix(t.ss(s_, .5 - spread, .5 + spread), lo, hi); v = t.ma('ADD', t.ma('MULTIPLY', w, .26), t.ma('ADD', t.ma('MULTIPLY', f, .62), t.ma('MULTIPLY', c, .42))); th = 1.0 - .12 * rust
    vo = t.t.nodes.new('ShaderNodeTexVoronoi'); t.set(vo.inputs[0], p); vo.inputs['Scale'].default_value = 21.; pick = t.ma('GREATER_THAN', t.n('SeparateColor', i0=vo.outputs[1]), 1 - .3 * rust)
    m = t.ma('MAXIMUM', t.ss(v, th, th + .05), t.ma('MULTIPLY', pick, t.ss(vo.outputs[0], .10, .04))) if rust else 0.
    t.bsdf(Base_Color=t.mix(m, col, (.20, .085, .035)), Metallic=t.ma('MULTIPLY', metal, t.ma('SUBTRACT', 1., m)), Roughness=t.ma('ADD', rough, t.ma('ADD', t.ma('MULTIPLY', t.ma('SUBTRACT', s_, .5), .22), t.ma('MULTIPLY', m, .45)))); t.bump(s_, .12, .0006); return t
def plain(name, col, rough=.5, metal=0., bump=0., bs=160., coat=0., spec=.5, vary=0., obj=False, sheen=0.):
    t = NT(name); t.m['base'] = tuple(col); c = col
    if vary or bump: q = t.noise(t.pos(obj=obj), bs, 4.)
    if vary: c = t.mix(t.ss(t.noise(t.pos(obj=obj), 9., 5., .65), .35, .7), col, tuple(x * (1 - vary) for x in col))
    t.bsdf(Base_Color=c, Roughness=rough, Metallic=metal, Coat_Weight=coat, Coat_Roughness=.08, Specular_IOR_Level=spec, Sheen_Weight=sheen)
    if bump: t.bump(q, bump, .0008)
    return t
def glow(name, col, st):
    t = NT(name); t.bsdf(Base_Color=(.02, .02, .02), Emission_Color=col, Emission_Strength=st, Roughness=.25); return t

W = (.735, .73, .72)
enamel('Enamel_White', W, rust=.62, specks=.9); enamel('Enamel_White_Light', (.77, .768, .765), rust=.25, specks=.35, grime=.35)
enamel('Enamel_Table', (.74, .735, .73), rust=.45, specks=.6, rough=.30, rvar=.06, bump=.18); enamel('Desk_Top', (.70, .70, .70), rust=.9, specks=0., grime=.08, rough=.26, bump=.03, rvar=.015)
enamel('Cabinet_Cream', (.69, .665, .595), rust=.75, specks=1.3, grime=1.1, rough=.45, streak=.7, rcol=(.33, .15, .06), scol=(.55, .36, .20))
enamel('Panel_Grey', (.255, .25, .238), rust=.35, specks=.7, grime=.9, rough=.42, metal=.35, streak=.45); enamel('Panel_Dark', (.062, .062, .061), rust=.45, specks=.3, rough=.38, metal=.3)
enamel('Press_Grey', (.50, .498, .49), rust=.55, specks=1.5, grime=1.2, rough=.36, metal=.35); enamel('Press_White', (.60, .598, .588), rust=.6, specks=1.3, grime=1.2, rough=.38, metal=.1)
steel('Steel_Post', (.42, .43, .44), (.74, .74, .735), .22, (26, 26, .35), rust=.35, spread=.22); steel('Steel_Column', (.40, .41, .42), (.62, .63, .635), .26, (40, 40, .5), rust=.55, spread=.26); steel('Steel_Plate', (.58, .58, .58), (.70, .70, .695), .30, (2.5, 14, 3), rust=.15)
steel('Steel_Dark', (.15, .155, .16), (.24, .25, .255), .34, (30, 30, 4), rust=.35, spread=.26); plain('Reel_Metal', (.40, .415, .43), .36, .55, vary=.10, obj=True); plain('Chrome', (.72, .74, .75), .12, 1.)
plain('Latch_Metal', (.36, .385, .39), .30, .9, vary=.35); plain('Latch_Dark', (.035, .042, .044), .45, .3); plain('Rust_Bolt', (.36, .20, .105), .65, .2, vary=.55)
plain('Speaker_White', (.83, .83, .83), .42, bump=.05, bs=420.); plain('Cone_White', (.80, .80, .79), .55, bump=.05, bs=900.); plain('Rubber', (.012, .013, .013), .50, spec=.22); plain('Tweeter', (.045, .045, .046), .45, spec=.25)
plain('Stand_Black', (.030, .029, .028), .52, .1, bump=.10, bs=260., vary=.25); plain('Black_Satin', (.014, .016, .016), .42); plain('Black_Gap', (.006, .006, .006), .9)
enamel('Synth_Shell', (.078, .078, .077), rust=.75, specks=.15, grime=.6, rough=.40, metal=.25, rcol=(.50, .25, .13), scol=(.20, .12, .08)); enamel('Synth_Black', (.018, .019, .019), rust=.3, specks=.4, rough=.40, metal=.2, rcol=(.5, .28, .15), scol=(.06, .04, .03))
plain('Knob', (.045, .056, .060), .36, vary=.4, obj=True); plain('Knob_Green', (.012, .035, .036), .30, coat=.3); plain('Knob_Cream', (.80, .60, .43), .42); plain('Copper', (.62, .30, .16), .35, .9, vary=.4)
plain('Vinyl', (.0085, .0095, .0105), .22, coat=.2); plain('Caster', (.27, .29, .31), .38, .2, vary=.3); plain('Label', (.66, .58, .48), .65); plain('Hub_Ring', (.60, .59, .57), .45); plain('Tape_Pack', (.030, .034, .034), .5)
t = NT('Hose'); t.m['base'] = (.40, .478, .56); gv = t.attr(); t.bsdf(Base_Color=t.mix(gv, (.47, .56, .655), (.29, .355, .43)), Roughness=.40, Subsurface_Weight=.12, Subsurface_Radius=(.01, .012, .015), Coat_Weight=.12, Coat_Roughness=.25)
plain('Cable_Blue', (.062, .120, .168), .34, coat=.3); plain('Cable_Dark', (.013, .034, .045), .32, coat=.3); plain('Cable_Black', (.019, .024, .025), .38)
glow('VU_Face', (1., .77, .57), .80); glow('Screen_Blue', (.28, .40, .52), .35)
# room
t = NT('Wall'); t.m['base'] = (.80, .80, .797); q = t.noise(t.pos(), 1.1, 4.); t.bsdf(Base_Color=t.mix(t.ss(q, .3, .7), (.815, .815, .812), (.785, .785, .782)), Roughness=.62); t.bump(t.noise(t.pos(), 240., 3.), .05, .0006)
plain('Ceiling', (.90, .90, .90), .75); MAT['Ceiling'].node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (1, 1, 1, 1); MAT['Ceiling'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .10; plain('Wall_Seam', (.70, .70, .695), .8); plain('Baseboard', (.50, .495, .485), .55, vary=.08); plain('Ceiling_Frame', (.74, .745, .75), .6)
t = NT('Floor'); t.m['base'] = (.66, .66, .66); g = t.n('NewGeometry'); xyz = t.t.nodes.new('ShaderNodeSeparateXYZ'); t.set(xyz.inputs[0], g); TILE = .2798
def seam(v, o):
    f = t.ma('FRACT', t.ma('DIVIDE', t.ma('ADD', v, o), TILE)); return t.ma('MULTIPLY', t.ma('MINIMUM', f, t.ma('SUBTRACT', 1., f)), TILE)
d = t.ma('MINIMUM', seam(xyz.outputs[0], .2053 + 20 * TILE), seam(xyz.outputs[1], .661 + 40 * TILE)); br = t.noise(t.pos(), 34., 3.)
ln = t.ma('MULTIPLY', t.ss(d, .0019, .0005), t.ss(br, .36, .56, .25, 1.)); tid = t.n('CombineXYZ', i0=t.ma('FLOOR', t.ma('DIVIDE', t.ma('ADD', xyz.outputs[0], .2053), TILE)), i1=t.ma('FLOOR', t.ma('DIVIDE', t.ma('ADD', xyz.outputs[1], .661), TILE)))
wn = t.n('TexWhiteNoise', i0=tid); st = t.noise(t.pos((2.2, 26, 1)), 1., 5., .6); big = t.noise(t.pos(), .9, 4.)
c = t.mix(t.ma('MULTIPLY', wn, .35), (.70, .70, .70), (.66, .66, .66)); c = t.mix(t.ma('MULTIPLY', t.ss(big, .45, .75), .25), c, (.60, .60, .60)); c = t.mix(t.ma('MULTIPLY', ln, .40), c, (.20, .195, .185))
# polished vinyl: soft mirror, each tile laid at a hair different angle, faint wax marks
fk = t.t.nodes.new('ShaderNodeTexVoronoi'); t.set(fk.inputs[0], t.pos()); fk.inputs['Scale'].default_value = 26.; fs = t.ma('MULTIPLY', t.ma('GREATER_THAN', t.n('SeparateColor', i0=fk.outputs[1]), .80), t.ss(fk.outputs[0], .11, .04)); c = t.mix(t.ma('MULTIPLY', fs, .22), c, (.36, .35, .34))   # tiny scuffs
gl = t.noise(t.pos(), 1.6, 5., .6); sc = t.noise(t.pos((9, 9, 1)), 1., 6., .7); t.bsdf(Base_Color=c, Roughness=t.ma('ADD', .085, t.ma('ADD', t.ma('MULTIPLY', t.ss(gl, .35, .75), .075), t.ma('ADD', t.ma('MULTIPLY', t.ss(sc, .45, .8), .05), t.ma('MULTIPLY', ln, .08)))), Specular_IOR_Level=.85)
wv = t.noise(t.pos(), 3.2, 2., .5); t.bump(t.ma('ADD', t.ma('MULTIPLY', wv, 1.6), t.ma('ADD', t.ma('MULTIPLY', sc, .10), t.ma('MULTIPLY', ln, -.25))), .06, .0012)
def lamp(name, cam, other):                                         # looks bright, while the area lights do the lighting
    m = bpy.data.materials.get('MAT_' + name) or bpy.data.materials.new('MAT_' + name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); MAT[name] = m
    o = t.nodes.new('ShaderNodeOutputMaterial'); e = t.nodes.new('ShaderNodeEmission'); lp = t.nodes.new('ShaderNodeLightPath'); mr = t.nodes.new('ShaderNodeMapRange')
    t.links.new(lp.outputs[0], mr.inputs[0]); mr.inputs[3].default_value = other; mr.inputs[4].default_value = cam; t.links.new(mr.outputs[0], e.inputs[1]); t.links.new(e.outputs[0], o.inputs[0])
lamp('Light_Panel', 1.6, 1.1)
