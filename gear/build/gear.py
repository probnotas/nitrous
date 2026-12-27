# gear.py: everything that stands on the table besides the synth. Writes gear/gear.blend (one object, "GEAR") and gear/spots.json (the places the site needs)
# He stands behind the table (Blender: at +Y) and looks towards -Y. Both machines face him, so their own frame is turned round
import json, os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from parts import *
A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; bpy.ops.wm.read_factory_settings(use_empty=True)
TOP = .7728; b3 = lambda x, y, z: V((x, -z, y)); SPOT = {}   # b3: three.js to Blender
# what a part is, for the site: 1-16 the pads, 20 the recorder's meters, 21 the sampler's screen, 22 and 23 the turning hubs, 24 small lights that are always on, 25-28 the lit mute buttons.
# And what his hands can move. On the sampler: 29 play, 30 record, 31-34 the knobs, 35 the wheel, 36-38 dub, stop, start. On the recorder: 43-47 the faders, 48-67 the knobs of the four tracks, row by row from the far one, 68-70 tape, pitch, phones, 71-76 the keys under the cassette
def knob(x, y, r, k, turn_=0., h=.0105, id=0):
    turn([(r * 1.12, 0), (r * 1.12, .0012), (r * .97, .0018), (r * .92, h - .0012), (r * .86, h - .0003), (r * .70, h)], k, 20, x, y, dens=1.1, id=id)
    a = turn_; s, c = math.sin(a), math.cos(a)
    with at(T(x, y, 0) @ Rz(-a)): slab(.0013, r * .92, .0005, 'dark' if k in ('white', 'grey', 'blue', 'orange') else 'line', .0003, .0001, 1, 0, r * .42, h - .0001, steps=1, id=id)
def screw(x, y, r=.0022, z=0.):
    turn([(r, 0), (r, .0005), (r * .8, .0009)], 'screw', 12, x, y, z)
    with at(T(x, y, z + .0009) @ Rz(x * 90 + y * 70)): [slab(q, p, .00012, 'hole', .0002, .00005, 1, steps=1) for p, q in ((r * 1.1, r * .26), (r * .26, r * 1.1))]
def jack(s, t, plug=None, r=.0062):   # a socket in a back. s to the right as seen from behind, t up. Gives the spot and the way out for a cable
    turn([(r, 0), (r, .0016), (r * .84, .0022), (r * .62, .0022), (r * .56, .0004)], 'steel', 18, s, t); turn([(r * .58, .0003)], 'hole', 14, s, t)
    if plug:
        turn([(.0036, .002), (.0036, .006), (.0056, .0062), (.0058, .0075), (.0058, .025), (.0050, .0262), (.0036, .0268), (.0034, .034), (.0027, .040)], plug, 16, s, t, dens=.8); m = F[-1]; return m @ V((s, t, .038)), (m.to_3x3() @ V((0, 0, 1))).normalized()
def din(s, t): turn([(.0092, 0), (.0092, .0012), (.0084, .0018), (.0074, .0018), (.0072, .0002)], 'black', 22, s, t); turn([(.0073, .0002)], 'hole', 18, s, t); [turn([(.0009, .0003), (.0009, .0009)], 'screw', 8, s + .0046 * math.cos(a), t - .0046 * math.sin(a)) for a in (.35, .98, 1.57, 2.16, 2.79)]
def mains(s, t, plug=False):
    slab(.030, .0235, .0022, 'black', .002, .0006, 2, s, t); slab(.0235, .0165, .0001, 'hole', .0022, .00005, 2, s, t, .0022, steps=1)
    if plug: slab(.0225, .0160, .026, 'black', .003, .003, 3, s, t, .001, dens=.7); turn([(.0052, .027), (.0046, .031), (.0040, .042), (.0036, .046)], 'black', 12, s, t, dens=.7); m = F[-1]; return m @ V((s, t, .044)), (m.to_3x3() @ V((0, 0, 1))).normalized()
def case(P, m, top, back, tray='tray'):   # the two halves of a machine, with a shadow line between them, feet, and a printed plate on its back
    lo, mid = .0055, .0145; w, d, a, z = P.W, P.D, P.ZF, P.ZR; body([(.0015, lo), (d - .0015, lo), (d - .0015, mid + .002), (.0015, mid + .002)], w - .003, tray, .002, 2, dens=.5)
    body([(0, mid), (d, mid), (d, z), (0, a)], w, 'print:' + top, .0032, 3, print_=(-w / 2, 0, w / 2, d)); [turn([(.0085, 0), (.0085, lo + .001)], 'rubber', 14, sx * (w / 2 - .022), y, dens=.4) for sx in (1, -1) for y in (.020, d - .020)]
def panel(P): return T(0, 0, P.ZF) @ Rx(math.atan2(P.ZR - P.ZF, P.D))
def frame(): return [F[-1] @ V(), *[(F[-1].to_3x3() @ V(e)).normalized() for e in ((1, 0, 0), (0, 1, 0), (0, 0, 1))]]   # for the site: the middle of a panel's front edge, then to the right, away from him, and straight up out of it
def back(P, t): return T(0, P.D, t) @ M(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))   # s to the right as seen from behind, t up, the third way out
def cassette(z=0., turned=None):
    w, h, th = TAPE; slab(w, h, .0088, 'print:cassette', .0028, .0007, 3, z=z, bottom=True, print_=(-w / 2, -h / 2, w / 2, h / 2)); body([(-h / 2 + .0002, z + .0006), (-h / 2 + .0170, z + .0006), (-h / 2 + .0150, z + .0105), (-h / 2 + .0016, z + .0105)], .066, 'black', .0007, 2)
    [screw(x, y, .0014, z + .0086) for x in (-.0465, .0465) for y in (-.0285, .0285)]
    slab(.0560, .0112, .0002, 'glass', .0028, .0001, 3, 0, -.0005, z + .0088, steps=1); [turn([(.0140, 0), (.0140, .0002)], 'tape', 30, sx * HUB, -.0005, z + .0088) for sx in ()]
    for i, sx in enumerate((-1, 1)):
        x = sx * HUB; k = dict(id=(turned or (0, 0))[i]); turn([(.0062, .0002), (.0062, .0007), (.0056, .0009), (.0046, .0009), (.0043, .0001)], 'hub', 26, x, -.0005, z + .0088, **k); turn([(.0044, .00035)], 'hole', 20, x, -.0005, z + .0088)
        for q in range(6):
            with at(T(x, -.0005, z + .0088) @ Rz(q * math.pi / 3 + i * .3)): slab(.0011, .0021, .0007, 'hub', .0002, .0001, 1, 0, .0034, 0, steps=1, **k)
        if turned: SPOT['hub%d' % k['id']] = [F[-1] @ V((x, -.0005, z + .0088)), (F[-1].to_3x3() @ V((0, 0, 1))).normalized()]
ENDS = {}
# ---------------------------------------------------------------- the sampler
P = S
with at(T(-.422, .152, TOP) @ Rz(math.pi + math.radians(-7))):
    case(P, 'white', 'sampler', 'sampler-back')
    with at(panel(P)):
        SPOT['sampler'] = frame()
        for i, u in enumerate(P.COL):
            for j, v in enumerate(P.ROW): slab(P.PAD, P.PAD, .0046, 'pad', .0032, .0016, 4, u, v, id=1 + i + 4 * j, taper=.0004, steps=3, face=(u - .015, v - .015, u + .015, v + .015), dens=1.15); slab(P.PAD + .0016, P.PAD + .0016, .0004, 'hole', .0036, .0001, 4, u, v, steps=1)
        [slab(.0165, .0068, .0022, 'key', .0012, .0005, 2, u, v) for u, v in P.BANKS]; [knob(u, v, r, k, (.9, -.4, .3, 1.6)[i], id=31 + i) for i, (u, v, r, k, _) in enumerate(P.KNOBS)]
        u, v, w, h = P.LCD; body([(v - h / 2 - .0055, -.001), (v + h / 2 + .0055, -.001), (v + h / 2 + .0055, .0062), (v - h / 2 - .0055, .0030)], w + .012, 'dark', .0012, 2, x=u)
        with at(T(u, v, .0047) @ Rx(math.atan2(.0032, h + .011))): slab(w, h, .0004, 'glass', .0012, .0002, 2, id=21, face=(-w / 2, -h / 2, w / 2, h / 2), steps=1)
        [slab(.0155, .0062, .0020, 'keydark', .001, .0005, 2, u, v) for u, v in P.SOFT]; u, v, r = P.WHEEL
        turn([(r * 1.07, 0), (r * 1.07, .0008), (r * 1.0, .0010), (r * .985, .0085), (r * .95, .0098), (r * .88, .0102), (r * .80, .0094), (r * .3, .0090)], 'dark', 56, u, v, flute=.02, nf=28, id=35); turn([(.0052, .0068), (.0050, .0072), (.0044, .0074)], 'black', 18, u + r * .52, v + r * .25, .0024, id=35)
        [slab(.0150, .0105, .0030, 'key', .0014, .0007, 2, u, v, taper=.0004) for u, v, _ in P.NUM]; [slab(.0190, .0100, .0030, 'key', .0014, .0007, 2, u, v, taper=.0004) for u, v, _ in P.KEYS]
        [slab(.0205, .0172, .0042, 'red' if k == 'red' else 'keydark', .0016, .0009, 3, u, v, taper=.0005, id={'REC': 30, 'DUB': 36, 'STOP': 37, 'PLAY': 29, 'START': 38}[t], face=(u - .0102, v - .0086, u + .0102, v + .0086)) for u, v, k, t in P.PLAY]
        [screw(sx * (P.W / 2 - .0062), y, .0021) for sx in (1, -1) for y in (.0062, P.L - .0066)]
    with at(back(P, .0373)):
        slab(.262, .041, .0006, 'print:sampler-back', .0016, .0002, 2, print_=(-.131, -.0205, .131, .0205)); J = [-.110 + .0185 * i for i in range(6)]; ENDS['s_out'] = jack(J[0], -.0090, 'black'); ENDS['s_out2'] = jack(J[1], -.0090, 'black'); [jack(q, -.0090) for q in J[2:]]; [din(q, -.0072) for q in (.021, .046)]; ENDS['s_mains'] = mains(.0835, -.0020, True); slab(.0125, .0200, .0024, 'black', .0012, .0006, 2, .1130, 0); slab(.0088, .0150, .0016, 'keydark', .0008, .0006, 2, .1130, 0, .0024); [screw(sx * .1265, y, .0017, .0006) for sx in (1, -1) for y in (-.0160, .0160)]
# ---------------------------------------------------------------- the cassette recorder
P = R
with at(T(.362, .150, TOP) @ Rz(math.pi + math.radians(7))):
    case(P, 'graphite', 'recorder', 'recorder-back', 'black')
    with at(panel(P)):
        SPOT['recorder'] = frame()
        for i, u in enumerate(P.CH):
            for j, (v, k, _) in enumerate(P.ROWS): knob(u, v, .0055, k, P.TURN[j][i], id=48 + j * 4 + i)
            slab(.0085, .0050, .0018, 'keydark', .0010, .0005, 2, u, P.MUTE, id=25 + i, face=(u - .0042, P.MUTE - .0025, u + .0042, P.MUTE + .0025))
        for i, (u, y) in enumerate(zip(P.CH + [P.MASTER], P.FADE)):
            slab(.0026, P.SLOT[1] - P.SLOT[0], .0003, 'hole', .0012, .0001, 2, u, sum(P.SLOT) / 2, steps=1); m = 'orange' if u == P.MASTER else 'white'
            body([(y - .0095, .0014), (y + .0095, .0014), (y + .0082, .0088), (y + .0022, .0074), (y - .0022, .0074), (y - .0082, .0088)], .0112, m, .0006, 2, x=u, id=43 + i); slab(.0114, .0008, .0003, 'dark', .0002, .0001, 1, u, y, .0073, steps=1, id=43 + i); slab(.0016, .0040, .003, 'screw', .0003, .0002, 1, u, y, dens=.5, id=43 + i)
        u = P.MASTER; knob(u, .120, .0055, 'white', -.3, id=68); knob(u, .141, .0055, 'white', 0, id=69); knob(u, .171, .0086, 'grey', .7, .012, id=70); turn([(.0021, 0), (.0021, .0008), (.0016, .0016), (.0007, .0020)], 'red', 12, u, .2055, id=24)
        # the well with a cassette in it: a low frame, a dark floor, two spindles that carry the hubs round
        u, v, w, h = P.WELL; RO, RI = ring(w + .012, h + .012, .0060, 4), ring(w, h, .0040, 4); q = lambda R_, z: [(u + x, v + y, z) for x, y in R_]; obj(*loft([q(RO, 0), q(RO, .0040), q(ring(w + .0104, h + .0104, .0054, 4), .0050), q(ring(w + .0012, h + .0012, .0044, 4), .0050), q(RI, .0040), q(RI, .0001)], top=False), 'dark'); slab(w + .001, h + .001, .0003, 'hole', .004, .0001, 3, u, v, steps=1)
        with at(T(u, v - .0035, .0012)): cassette(0., (22, 23))
        [slab(.0030, .0120, .0072, 'steel', .0006, .0004, 1, u + sx * (w / 2 - .0040), v + .020, .0002) for sx in (1, -1)]; slab(.040, .0050, .0060, 'screw', .0010, .0005, 1, u, v + h / 2 - .0048, .0002)
        u, v, w, h = P.GLASS; slab(w + .008, h + .008, .0030, 'dark', .0036, .0010, 3, u, v); slab(w, h, .0004, 'glass', .0016, .0002, 2, u, v, .0030, id=20, face=(u - w / 2, v - h / 2, u + w / 2, v + h / 2), steps=1)
        for i, (u, v, t) in enumerate(P.PIANO):
            f = .0030 if t == 'PLAY' else 0.; body([(v - .0140, .0002), (v + .0130, .0002), (v + .0130, .0062 - f * .4), (v - .0040, .0070 - f), (v - .0140, .0048 - f)], .0212, 'red' if t == 'REC' else 'key', .0010, 2, x=u, id=71 + i)
        [screw(sx * (P.W / 2 - .0058), y, .0021) for sx in (1, -1) for y in (.0060, P.L - .0062)]
    with at(back(P, .0385)):
        slab(.288, .040, .0006, 'print:recorder-back', .0016, .0002, 2, print_=(-.144, -.020, .144, .020)); J = [-.122 + .0205 * i for i in range(8)]; ENDS['r_1'] = jack(J[0], -.0070, 'black'); ENDS['r_2'] = jack(J[1], -.0070, 'black'); ENDS['r_3'] = jack(J[2], -.0070, 'steel'); jack(J[3], -.0070); jack(J[4], -.0070); ENDS['r_out'] = jack(J[5], -.0070, 'black'); PLUG = PARTS[-1]; jack(J[6], -.0070); jack(J[7], -.0070); turn([(.0065, 0), (.0065, .004), (.0058, .0052)], 'black', 16, .062, .0035); ENDS['r_mains'] = mains(.0905, .0015, True); [screw(sx * .1395, y, .0018, .0006) for sx in (1, -1) for y in (-.0155, .0155)]
GROUP = {}; FROM_ = len(PARTS)   # what can be left out (OFF in plan.py)
# ---------------------------------------------------------------- the microphone on its arm, clamped to the edge on his right
with at(T(-.592, -.150, TOP)):
    slab(.052, .044, .0060, 'black', .0030, .0010, 2, x=-.002, bottom=True, dens=.6); slab(.0070, .044, .078, 'black', .0015, .0010, 2, x=-.031, z=-.072, bottom=True, dens=.5); slab(.046, .034, .0060, 'black', .0030, .0010, 2, x=-.010, z=-.074, bottom=True, dens=.4); turn([(.0050, -.1000), (.0050, -.068)], 'screw', 12, -.004, 0, dens=.4); turn([(.0125, -.0615), (.0125, -.0580), (.006, -.0560)], 'black', 16, -.004, 0, dens=.4); turn([(.014, .006), (.014, .044), (.0125, .0465), (.0085, .0465)], 'black', 22); turn([(.0045, 0), (.0045, .012)], 'chrome', 10, dens=.6); rod((.0125, 0, .026), (.0270, 0, .026), .0030, 'screw', 10); rod((.0265, 0, .026), (.0310, 0, .026), .0085, 'black', 14)
LO, EL, TI = b3(-.592, TOP + .062, .150), b3(-.570, 1.226, .135), b3(-.378, 1.282, -.066)
def arm(a, b, spring):   # two thin rods side by side, a spring along them, a joint at each end
    a, b = V(a), V(b); m = look(a, b); L = (b - a).length
    with at(m):
        for s in (-1, 1): rod((s * .0085, 0, .010), (s * .0085, 0, L - .010), .0042, 'black', 10, dens=.7)
        if spring: n = 26; z0, z1 = L * .16, L * .60; tube([(.0058 * math.cos(i * .9), .0125 + .0058 * math.sin(i * .9), z0 + (z1 - z0) * i / (n * 7)) for i in range(n * 7 + 1)], .0011, 'screw', 5, raw=True, dens=.5); rod((0, .0125, L * .08), (0, .0125, z0), .0016, 'screw', 6, dens=.5); rod((0, .0125, z1), (0, .0125, L * .72), .0016, 'screw', 6, dens=.5); [slab(.0230, .0180, .0060, 'black', .003, .001, 2, 0, .0045, q, bottom=True, dens=.6) for q in (L * .075, L * .715)]
def joint(p, r=.0135, w=.034):
    with at(T(*p) @ Ry(math.pi / 2)): turn([(r * .86, -w / 2), (r, -w / 2 + .002), (r, w / 2 - .002), (r * .86, w / 2)], 'black', 20, bottom_=None) if False else turn([(1e-7, -w / 2), (r * .86, -w / 2), (r, -w / 2 + .002), (r, w / 2 - .002), (r * .86, w / 2)], 'black', 20, dens=.8); turn([(.0050, w / 2), (.0050, w / 2 + .0030), (.0040, w / 2 + .0040)], 'screw', 12)
rod(b3(-.592, TOP + .040, .150), LO, .0075, 'black', 14); joint(LO); arm(LO, EL, True); joint(EL); arm(EL, TI, True); joint(TI, .011, .028)
MIC = b3(-.352, 1.240, -.092); MOUTH = b3(-.035, 1.300, -.400); d = (MOUTH - MIC).normalized()
rod(TI, TI + V((0, 0, -.026)), .0052, 'black', 12)
with at(look(MIC, MOUTH)):   # z: to his mouth. A broadcast microphone: a dark tube, a band, a foam cap, held in a yoke
    turn([(1e-7, -.0720), (.0190, -.0720), (.0215, -.0700), (.0225, -.0640), (.0225, .0060), (.0215, .0080), (.0215, .0100), (.0232, .0110), (.0232, .0170)], 'dark', 30); turn([(.0226, -.0100), (.0232, -.0095), (.0232, -.0055), (.0226, -.0050)], 'steel', 30); turn([(.0225, .0160), (.0275, .0190), (.0292, .0260), (.0296, .0420), (.0290, .0620), (.0268, .0740), (.0215, .0830), (.0120, .0880), (1e-7, .0895)], 'foam', 30, dens=.9)
    turn([(.0075, -.0720), (.0075, -.0890), (.0062, -.0905)][::-1], 'steel', 16); [rod((s * .0240, 0, -.030), (s * .0320, 0, -.030), .0085, 'black', 16) for s in (1, -1)]
up = look(MIC, MOUTH); A0, A1 = up @ V((.0300, 0, -.030)), up @ V((-.0300, 0, -.030)); C = TI + V((0, 0, -.028)); tube([A0, A0.lerp(C, .55) + V((0, 0, .004)) + (A0 - A1) * .20, C + (A0 - A1) * .12, C, C + (A1 - A0) * .12, A1.lerp(C, .55) + V((0, 0, .004)) + (A1 - A0) * .20, A1], .0032, 'black', 8, .006)
ENDS['mic'] = (up @ V((0, 0, -.0900)), (up.to_3x3() @ V((0, 0, -1))).normalized())
GROUP['mic'] = PARTS[FROM_:]; FROM_ = len(PARTS)
# ---------------------------------------------------------------- headphones on a stand, at the front on his left
with at(T(.496, -.240, TOP) @ Rz(math.radians(28))):
    turn([(.0500, 0), (.0520, .0012), (.0520, .0065), (.0500, .0085), (.0100, .0100)], 'steel', 48, dens=.7); rod((0, 0, .008), (0, 0, .232), .0050, 'steel', 14, dens=.7); tube([(-.030, 0, .2285), (-.018, 0, .2345), (0, 0, .2365), (.018, 0, .2345), (.030, 0, .2285)], .0062, 'black', 10, .006)
    RB = .0835; Z0 = .2425 - RB; arc = [(RB * math.sin(a), 0, Z0 + RB * math.cos(a)) for a in (math.radians(q) for q in range(-84, 85, 7))]
    def band(r0, w, t, m, a0, a1, n=22):   # a flat strip bent over the head
        v, f = [], []
        for i in range(n + 1):
            a = math.radians(a0 + (a1 - a0) * i / n); s, c = math.sin(a), math.cos(a); v += [((r0 + q) * s, y, Z0 + (r0 + q) * c) for q, y in ((0, -w / 2 + .002), (0, w / 2 - .002), (t * .3, w / 2), (t * .7, w / 2), (t, w / 2 - .002), (t, -w / 2 + .002), (t * .7, -w / 2), (t * .3, -w / 2))]
        f = [(i * 8 + j, (i + 1) * 8 + j, (i + 1) * 8 + (j + 1) % 8, i * 8 + (j + 1) % 8) for i in range(n) for j in range(8)] + [tuple(range(8)), tuple(n * 8 + j for j in range(8))[::-1]]; return obj(v, [tuple(reversed(q)) for q in f], m)
    band(RB + .0045, .030, .0035, 'white', -78, 78); band(RB - .0060, .026, .0105, 'leather', -52, 52)
    for s in (-1, 1):
        x = s * (RB + .0045); zc = Z0 - .060; [rod((x + s * .001, y, Z0 + .020), (x + s * .004, y * 1.15, zc + .030), .0016, 'steel', 8) for y in (-.0085, .0085)]
        tube([(x + s * .004, .0415 * math.cos(a), zc + .0415 * math.sin(a)) for a in (math.radians(q) for q in range(-8, 189, 14))], .0028, 'steel', 8, .006)
        with at(T(x + s * .002, 0, zc) @ Ry(s * math.pi / 2) @ Rx(0)):   # z: away from the head
            turn([(.0300, -.0050), (.0400, -.0040), (.0415, 0), (.0415, .0130), (.0385, .0190), (.0300, .0220), (.0210, .0228), (.0200, .0212), (1e-7, .0212)], 'white', 40); turn([(.0212, .0222), (.0222, .0234), (.0235, .0226)], 'steel', 32); turn([(.0180, -.0230), (.0215, -.0262), (.0310, -.0262), (.0385, -.0225), (.0405, -.0150), (.0395, -.0060), (.0330, -.0045)], 'leather', 36, dens=.8); turn([(1e-7, -.0150), (.0200, -.0150)], 'foam', 24, dens=.4)
        if s < 0: ENDS['ear'] = (F[-1] @ V((x + s * .004, 0, zc - .043)), V((0, 0, -1)))
GROUP['headphones'] = PARTS[FROM_:]
# ---------------------------------------------------------------- a tape box with a reel on it, at the front
B = .183
with at(T(.246, -.322, TOP) @ Rz(math.radians(9))):
    slab(B, B, .0164, 'print:box:.6', .0012, .0006, 2, print_=(B / 2, B / 2, -B / 2, -B / 2))
    with at(T(0, -B / 2 - .00005, .0082) @ Rx(math.pi / 2)): obj([(-B / 2 + .001, -.0076, 0), (B / 2 - .001, -.0076, 0), (B / 2 - .001, .0072, 0), (-B / 2 + .001, .0072, 0)], [(0, 1, 2, 3)], 'print:spine:.6', print_=(-B / 2, -.0082, B / 2, .0082))
    with at(T(-.012, .026, .0168) @ Rz(.5)):   # the reel: two thin flanges with three openings, and the tape between them
        def flange(z, m='steel'):
            R0, R1, r0, r1 = .0635, .0545, .0260, .0150; n = 72; v = []; f = []
            for zz in (z, z + .0010):
                for r in (R0, R1, r0, r1): v += [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), zz) for i in range(n)]
            q = lambda l, r, i: l * 4 * n + r * n + i % n
            for i in range(n):
                solid = (i % 24) in range(0, 5)
                for l in (0, 1):
                    for r in range(3):
                        if r == 1 and not solid: continue
                        a = (q(l, r, i), q(l, r, i + 1), q(l, r + 1, i + 1), q(l, r + 1, i)); f.append(a[::-1] if l else a)
                f.append((q(0, 0, i), q(0, 0, i + 1), q(1, 0, i + 1), q(1, 0, i))); f.append((q(1, 3, i), q(1, 3, i + 1), q(0, 3, i + 1), q(0, 3, i)))
                if not solid: f += [(q(1, 1, i), q(1, 1, i + 1), q(0, 1, i + 1), q(0, 1, i)), (q(0, 2, i), q(0, 2, i + 1), q(1, 2, i + 1), q(1, 2, i))]
                if not solid and (i + 1) % 24 in range(0, 5) or solid and not (i + 1) % 24 in range(0, 5): j = i + 1; f.append((q(0, 1, j), q(0, 2, j), q(1, 2, j), q(1, 1, j)) if solid else (q(1, 1, j), q(1, 2, j), q(0, 2, j), q(0, 1, j)))
            return obj(v, f, m, smooth=30)
        flange(0.); turn([(.0490, .0012), (.0490, .0076)], 'tape', 64); turn([(.0240, .0010), (.0240, .0086)], 'grey', 40); flange(.0080); turn([(.0152, .0092), (.0120, .0092), (.0110, .0040)], 'steel', 30); turn([(.0112, .0040)], 'hole', 20)
# ---------------------------------------------------------------- two cassettes, at the front on his right
with at(T(-.395, -.335, TOP) @ Rz(math.radians(-16))): cassette()
with at(T(-.372, -.322, TOP + .0106) @ Rz(math.pi + math.radians(21))): cassette()
# ---------------------------------------------------------------- cables. On the table they lie on its top, and over its edge they fall to the floor
Y = TOP + .0031
def lead(a, pts, z=None, r=.0029, m='cable', step=.012, seg=7, **k):   # from a plug (spot, way out) along pts (three.js x, height over the table, z), to another plug or to a loose end
    p, d = a; L = [p - d * .004, p + d * .016, p + d * .034 + V((0, 0, (Y - p.z) * .55))] + [b3(x, Y + h, w) for x, h, w in pts]
    if z: q, e = z; L += [q + e * .034 + V((0, 0, (Y - q.z) * .55)), q + e * .016, q - e * .004]
    return tube(L, r, m, seg, step, soft=9, dens=.45, **k)
SY = lambda x: (b3(x, TOP + .018, .147), V((0, -1, 0)))   # the synth's back edge
for x in (-.085, .060): rod(b3(x, TOP + .018, .134), b3(x, TOP + .018, .156), .0052, 'black', 14, dens=.7)
lead(SY(.060), [(.078, 0, .176), (.130, 0, .190), (.190, 0, .172)], ENDS['r_1']); lead(SY(-.085), [(-.070, 0, .180), (.02, 0, .197), (.13, 0, .206), (.215, 0, .180)], ENDS['r_2'], m='bluecable')
lead(ENDS['s_out'], [(-.300, 0, .160), (-.235, 0, .184), (-.12, 0, .192), (.03, 0, .182), (.16, 0, .199), (.236, 0, .186)], ENDS['r_3'], m='bluecable'); E_ = ENDS['s_mains']
lead(E_, [(-.535, 0, .150), (-.575, 0, .195), (-.603, .002, .230), (-.624, -.020, .244), (-.630, -.120, .250), (-.634, -.45, .262), (-.640, -.735, .280), (-.668, -.7690, .330), (-.75, -.7710, .40)], r=.0034); lead(ENDS['r_mains'], [(.480, 0, .146), (.522, 0, .152), (.554, .002, .160), (.574, -.020, .166), (.580, -.12, .172), (.586, -.45, .195), (.596, -.735, .225), (.64, -.7690, .28), (.72, -.7710, .31)], r=.0034)
p, d = ENDS['mic']; GROUP['mic'].append(tube([p - d * .004, p + d * .020, p + d * .045 + V((0, 0, -.022)), b3(-.455, 1.212, .015), b3(-.515, 1.222, .080), b3(-.560, 1.190, .143), b3(-.584, 1.05, .164), b3(-.598, .90, .176), b3(-.612, .812, .186), b3(-.624, .765, .192), b3(-.629, .66, .196), b3(-.632, .32, .205), b3(-.636, .040, .22), b3(-.665, .0045, .27), b3(-.73, .0035, .34)], .0031, 'cable', 7, .014, soft=6, dens=.45))
GROUP['headphones'].append(PLUG); p, d = ENDS['ear']; q, e = ENDS['r_out']; GROUP['headphones'].append(tube([p, p + V((.001, 0, -.028)), b3(.424, Y + .008, .286), b3(.436, Y, .322), b3(.424, Y, .352), b3(.396, Y, .342), b3(.386, Y, .290), b3(.384, Y, .235), b3(.376, Y, .185), q + e * .034 + V((0, 0, (Y - q.z) * .55)), q + e * .016, q - e * .004], .0021, 'cable', 7, .010, soft=6, dens=.45))
# ---------------------------------------------------------------- one piece, and the places the site needs
for n in OFF:
    for o in GROUP[n]: PARTS.remove(o); bpy.data.objects.remove(o)
import re, time, numpy as np, wrap; UP = float(re.search(r'TABLE = ([\d.]+)', open(ROOT + '/site/src/tall.js').read())[1]); lift = lambda z: z + UP * min(max(z / .60, 0), 1); T0 = time.time()   # the site's table is taller: all of it goes up too, and what hangs to the floor gets longer
for o in PARTS:
    for v in o.data.vertices: v.co.z = lift(v.co.z)
    o.data.update()
for v in SPOT.values(): v[0].z = lift(v[0].z)
print('SEEN: %d faces out of sight, %d turned, of %d' % wrap.seen(PARTS, UP)); wrap.drop(PARTS); n = sum(wrap.unwrap(o) for o in PARTS); print('UNWRAPPED into %d pieces, %.0f s' % (n, time.time() - T0))
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in PARTS]; bpy.context.view_layer.objects.active = PARTS[0]; bpy.ops.object.join(); o = PARTS[0]; o.name = 'GEAR'; me = o.data
me.uv_layers.active = me.uv_layers['atlas']; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.context.scene.tool_settings.use_uv_select_sync = True; bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, rotate_method='CARDINAL', scale=True, margin_method='ADD', margin=float(os.environ.get('GAP', '.0011')), shape_method='CONVEX'); bpy.ops.object.mode_set(mode='OBJECT')
def dots():   # how many dots of a 2048 picture each millimetre gets, for the sharpest things and for the middle one
    uv = np.empty(len(me.loops) * 2, 'f'); me.uv_layers['atlas'].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); me.calc_loop_triangles(); t = np.array([q.loops[:] for q in me.loop_triangles]); a, b, c = uv[t[:, 0]], uv[t[:, 1]], uv[t[:, 2]]; d2 = np.abs((b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])) / 2; d3 = np.array([q.area for q in me.loop_triangles]); k = (d2 / np.maximum(d3, 1e-12)) ** .5 * 2.048; i = np.argsort(k); w = np.cumsum(d3[i]) / d3.sum()
    return d2.sum() * 100, k[i][np.searchsorted(w, .5)], k[i][np.searchsorted(w, .95)], uv.min(), uv.max()
print('PACKED %.0f s, ' % (time.time() - T0) + 'full to %.0f%%, dots for each mm at 2048: middle %.2f, sharpest %.2f, from %.3f to %.3f' % dots())
t3 = lambda v: [round(v.x, 5), round(v.z, 5), round(-v.y, 5)]
json.dump({k: [t3(q) for q in v] for k, v in SPOT.items()}, open(ROOT + '/gear/spots.json', 'w'), indent=0); bpy.ops.wm.save_as_mainfile(filepath=ROOT + '/gear/gear.blend', compress=True); c = [v.co for v in me.vertices]; print('BUILT %d parts, %d triangles, x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f' % (len(PARTS), len(me.loop_triangles), min(v.x for v in c), max(v.x for v in c), min(v.y for v in c), max(v.y for v in c), min(v.z for v in c), max(v.z for v in c)))
