# Desk, speakers, records table, flight cases
rnd = random.Random(7)
def Fr(x, y, yaw=0., z=0.): return T4((x, y, z), Rz(yaw))
def screw(g, p, ax, m='Rust_Bolt', r=.0035, h=.0022): g.cyl(r, h, p, m, ax, b=.0006, seg=10)

# ------------------------------------------------------------ desk on a single post
clear('Desk'); g = G('Desk_Top', 'Desk'); zt = .77; yf, yb = -.43, .364; xf, xb = (-.598, .545), (-.639, .585)
M = T4((0, 0, 0)); g.prism([(xf[0], yf), (xf[1], yf), (xb[1], yb), (xb[0], yb)], zt - .0545, zt, 'Desk_Top', b=.0022, ins=.010, M=M); g.done()
g = G('Desk_Post', 'Desk'); cx, cy, R = -.0266, .0, .0638
g.cyl(R, .715 - .012, (cx, cy, (.715 + .012) / 2), 'Steel_Post', seg=72, b=.001); g.lathe([(R, .012), (R + .0035, .012), (R + .003, .0140), (R, .0165)], (cx, cy, 0), 'Steel_Post', seg=72)
g.box((.168, .150, .012), (cx, cy, .7095), 'Steel_Column', b=.004); g.lathe([(R, .682), (R + .010, .690), (R + .012, .7035), (R, .7035)], (cx, cy, 0), 'Steel_Column', seg=48)
for sx in (-1, 1):
    for sy in (-1, 1): g.cyl(.013, .012, (cx + sx * .070, cy + sy * .060, .698), 'Steel_Column', seg=20)
zc = .272; g.lathe([(R + .001, zc - .031), (R + .0065, zc - .031), (R + .0078, zc - .028), (R + .0078, zc + .025), (R + .0065, zc + .028), (R + .001, zc + .028)], (cx, cy, 0), 'Press_White', seg=72, wear=.8)
g.box((.030, .020, .050), (cx, cy - R - .014, zc), 'Press_White', b=.003); g.cyl(.0215, .008, (cx, cy - R - .026, zc - .006), 'Latch_Metal', '-y', b=.002, seg=32); g.cyl(.010, .010, (cx, cy - R - .033, zc - .006), 'Latch_Dark', '-y', seg=6)
for s_ in (-1, 1): g.box((.007, .020, .054), (cx + s_ * (R + .0075), cy - .012, zc - .002), 'Press_White', b=.002)
g.done()
g = G('Desk_Base_Plate', 'Desk'); g.boxp((-.326, -.248, 0), (.268, .150, .0125), 'Steel_Plate', b=.0014, ins=.006)
for x in (-.300, .242):
    for y in (-.222, .124): g.cyl(.0075, .003, (x, y, .0137), 'Latch_Dark', seg=16)
g.done()

# ------------------------------------------------------------ studio monitors on stands
clear('Speakers')
def speaker(name, x, y, yaw, w, dep, z0, z1, bx, by, pole_px, cable_side):
    T = Fr(x, y, yaw, z0); h = z1 - z0; g = G(name + '_Cabinet', 'Speakers', T); r = .016
    g.box((w, dep, h), (w / 2, dep / 2, h / 2), 'Speaker_White', b=r, seg=5, ins=.0015, open={(1, -1)})
    c = 'Speaker_White'; L = lambda px, py: g.px(px, py, 1, 0.)
    zt_, zw = h * .775, h * .335; X = w / 2
    e = r + .0015; zm = h * .60; g.holed(e, w - e, e, zm, X, zw, .0830, 'Speaker_White', lip=.012); g.holed(e, w - e, zm, h - e, X, zt_, .0385, 'Speaker_White', lip=.012); g.boxp((.02, .026, .02), (w - .02, .030, h - .02), 'Black_Gap', b=.001)
    # woofer: trim ring, rubber surround, white cone, dust cap
    g.lathe([(.0835, 0), (.0870, .0015), (.0870, .0045), (.0840, .0060), (.0800, .0055)], (X, 0, zw), 'Rubber', '-y', 64)
    g.lathe([(.0555, .0010), (.0590, .0052), (.0650, .0078), (.0710, .0070), (.0765, .0030), (.0800, .0055)][::-1], (X, 0, zw), 'Rubber', '-y', 64, sharp=80)
    g.lathe([(.0555, .0010), (.0400, -.0090), (.0215, -.0180)], (X, 0, zw), 'Cone_White', '-y', 64, sharp=80); g.lathe([(.0215, -.0180), (.0200, -.0130), (.0140, -.0075), (.0070, -.0048), (0, -.0040)], (X, 0, zw), 'Cone_White', '-y', 48, sharp=80)
    # tweeter in a shallow wave guide
    g.lathe([(.0420, 0), (.0405, .0010), (.0385, .0008)], (X, 0, zt_), 'Cone_White', '-y', 56, sharp=80); g.lathe([(.0385, .0008), (.0360, .0004), (.0260, -.0050), (.0170, -.0085)], (X, 0, zt_), 'Tweeter', '-y', 56, sharp=80)
    g.lathe([(.0170, -.0085), (.0155, -.0045), (.0110, -.0010), (.0050, .0008), (0, .0012)], (X, 0, zt_), 'Rubber', '-y', 40, sharp=80)
    for sx, sz in ((.022, .022), (w - .022, .022), (.022, h - .018), (w - .022, h - .018)): g.cyl(.0032, .0016, (sx, -.0003, sz), 'Latch_Dark' if sz < .1 else 'Latch_Metal', '-y', seg=14)
    g.torus(.0068, .0014, (X, -.0008, h - .020), 'Latch_Dark', '-y', 28, 8); g.cyl(.0025, .0012, (X, -.0004, h * .565), 'Latch_Metal', '-y', seg=12)
    g.box((w * .82, .006, h * .8), (w / 2, dep + .001, h / 2), 'Latch_Dark', b=.002); g.done()
    g = G(name + '_Stand', 'Speakers'); pz = z0 - .003
    ct = (T @ np.array([w / 2, dep / 2, 0, 1]))[:3]; g.box((.190, .095, .011), (-.890 if cable_side < 0 else .803, .800, pz - .006), 'Black_Satin', b=.004); g.box((.090, .070, .010), (bx, .860, pz - .007), 'Black_Satin', b=.003)
    g.box((.0575, .0575, pz - .034), (bx, by, (pz - .012 + .022) / 2), 'Stand_Black', b=.012, seg=4, ins=.02)
    sq = .86 if cable_side < 0 else 1.; n = 44; ring = [(.136 * (abs(math.cos(a)) ** sq) * (1 if math.cos(a) >= 0 else -1), .112 * (abs(math.sin(a)) ** sq) * (1 if math.sin(a) >= 0 else -1)) for a in np.linspace(0, 2 * pi, n, endpoint=False)]
    g.prism([(bx + u, by + v) for u, v in ring], 0, .0195, 'Stand_Black', b=.0030, ins=.01)
    s_ = cable_side; kz = 1.12 - (579 - HY) * (by + D0) / F; g.cyl(.010, .016, (bx + s_ * .036, by, kz + .004), 'Latch_Dark', 'x'); g.box((.007, .010, .036), (bx + s_ * .046, by, kz - .008), 'Latch_Metal', b=.002)
    g.box((.010, .010, .045), (bx + s_ * .047, by - .03, pz - .030), 'Cable_Black', b=.002); g.done()
speaker('Speaker_Left', -.980, .794, math.radians(33.3), .209, .254, .780, 1.113, -.930, .902, 0, -1)
speaker('Speaker_Right', .697, .802, math.radians(-30.1), .200, .249, .775, 1.103, .847, .882, 0, 1)

# ------------------------------------------------------------ records table
clear('Records'); g = G('Records_Table', 'Records'); x0, x1, y0, y1, zt = 1.918, 2.655, 1.140, 2.594, .648; m = 'Enamel_Table'
g.boxp((x0, y0, zt - .016), (x1, y1, zt), m, b=.003, ins=.010); q = .012
g.boxp((x0 + q, y0 + q, zt - .083), (x1 - q, y0 + q + .022, zt - .016), m, b=.002); g.boxp((x0 + q, y1 - q - .022, zt - .083), (x1 - q, y1 - q, zt - .016), m, b=.002)
for x in (x0 + q, x1 - q - .022): g.boxp((x, y0 + q, zt - .083), (x + .022, y1 - q, zt - .016), m, b=.002)
LY = (1.158, 1.90, 2.49); s_ = .052
LG_ = [(1.935, 1.158, .0455), (2.611, 1.158, .042), (1.894, 1.905, .048), (2.554, 1.905, .044), (1.884, 2.470, .048), (2.505, 2.470, .050)]
for x, y, s_ in LG_: g.boxp((x, y, 0), (x + s_, y + s_, zt - .016), m, b=.0025, ins=.007); g.boxp((x - .001, y - .001, 0), (x + s_ + .001, y + s_ + .001, .006), 'Rust_Bolt', b=.001)
g.beam((1.912, 2.470, .101), (2.135, 1.583, .101), .014, .034, m, ins=.006); g.boxp((2.129, 1.577, .084), (2.141, 1.589, zt - .016), m, b=.001, ins=.003)
for y, z in ((1.180, .044), (1.925, .070), (2.495, .038)): g.boxp((1.935, y, z - .006), (2.60, y + .010, z + .006), m, b=.0015, ins=.004)
g.done()
def stack(name, x, y, n, r, H_):
    g = G(name, 'Records'); z = zt; t = H_ / n
    for i in range(n):
        dx, dy = rnd.uniform(-.0016, .0016), rnd.uniform(-.0016, .0016); rr = r + rnd.uniform(-.0016, .0008); k = t * .86
        g.lathe([(0, 0), (rr - .002, 0), (rr, .0008), (rr, k - .0012), (rr - .0016, k), (0, k)], (x + dx, y + dy, z), 'Vinyl', seg=72)
        if i % 5 == 3: g.lathe([(rr - .004, k), (rr - .001, k), (rr - .001, t), (rr - .004, t)], (x + dx, y + dy, z), 'Tape_Pack', seg=72)
        z += t
    g.lathe([(r * .34, 0), (r * .34, .0006), (0, .0006)], (x, y, z - t * .14), 'Label', seg=56); g.cyl(.0035, .001, (x, y, z), 'Black_Gap', seg=14)
    for q_ in np.linspace(.40, .94, 9): g.torus(r * q_, .0005, (x, y, z - t * .14), 'Vinyl', seg=72, ring=6)
    g.done()
stack('Records_Stack_A', 2.113, 1.840, 17, .1775, .112); stack('Records_Stack_B', 2.497, 1.700, 17, .1775, .114)

# ------------------------------------------------------------ flight cases
clear('Cases')
def recess(g, c, w, h, ax_rot, deep=.02):                          # butterfly handle in a steel dish. c on the face, rot maps -y to outward
    R3 = ax_rot; P = lambda x, y, z: np.asarray(c) + R3 @ np.array([x, y, z]); fr_ = .010
    for sx in (-1, 1): g.box((fr_, .006, h), P(sx * (w / 2 - fr_ / 2), -.002, 0), 'Latch_Metal', b=.0018, rot=R3)
    for sz in (-1, 1): g.box((w - 2 * fr_, .006, fr_), P(0, -.002, sz * (h / 2 - fr_ / 2)), 'Latch_Metal', b=.0018, rot=R3)
    g.box((w - 2 * fr_, .002, h - 2 * fr_), P(0, .0005, 0), 'Latch_Metal', b=.0005, rot=R3); g.box((w * .62, .005, h * .56), P(0, -.0022, .002), 'Steel_Dark', b=.002, rot=R3); g.box((w * .62, .006, h * .13), P(0, -.003, -h * .26), 'Black_Satin', b=.002, rot=R3)
def latch(g, c, w, h, R3, warm=True):
    P = lambda x, y, z: np.asarray(c) + R3 @ np.array([x, y, z])
    g.box((w, .005, h * .55), P(0, -.002, -h * .22), 'Latch_Metal', b=.002, rot=R3); g.box((w * .92, .007, h * .36), P(0, -.003, h * .28), 'Latch_Metal', b=.002, rot=R3); g.box((w * .56, .008, h * .34), P(0, -.004, -h * .20), 'Steel_Dark', b=.002, rot=R3); g.box((w * .5, .009, .006), P(0, -.004, -h * .40), 'Black_Satin', b=.001, rot=R3)
    if warm: g.cyl(w * .09, .006, P(0, -.006, h * .28), 'Rust_Bolt', rot=R3 @ AX['-y'], seg=14)
def case(name, T, w, d, z0, z1, lid=.16, wheels=True, e=.026, latches=(), handles=(), side_handles=(), feet=False, corner=.030):
    g = G(name, 'Cases', T); A, E, MM = 'Enamel_White_Light', 'Press_White', 'Latch_Metal'; g.boxp((.006, .006, z0 + .004), (w - .006, d - .006, z1 - .005), A, b=.003)
    zl = z1 - lid
    for x in (0, w - e):                                            # aluminium edge extrusions
        for y in (0, d - e): g.boxp((x, y, z0), (x + e, y + e, z1), E, b=.0035, ins=.007)
    for z in (z0, z1 - e):
        for y in (0, d - e): g.boxp((0, y, z), (w, y + e, z + e), E, b=.0035, ins=.007)
        for x in (0, w - e): g.boxp((x, 0, z), (x + e, d, z + e), E, b=.0035, ins=.007)
    for z, k in ((zl, .018), (zl - .0155, .015)):                    # lid split: two rails with a dark gap
        for y in (-.002, d - .010): g.boxp((e, y, z), (w - e, y + .012, z + k), E, b=.002, ins=.005)
        for x in (-.002, w - .010): g.boxp((x, e, z), (x + .012, d - e, z + k), E, b=.002, ins=.005)
    for x in (0, w):
        for y in (0, d):
            sx, sy = (1 if x else -1), (1 if y else -1)
            for z, sz in ((z1, 1), (z0, -1)):
                g.ball(corner, (x - sx * corner * .72, y - sy * corner * .72, z - sz * corner * .72), 'Chrome' if sz > 0 else MM, 18); g.box((corner * 1.5, .003, corner * .9), (x - sx * corner * 1.35, y + sy * .0005, z - sz * corner * 1.15), MM, b=.001, rot=Ry(sx * sz * .55)); g.box((.003, corner * 1.5, corner * .9), (x + sx * .0005, y - sy * corner * 1.35, z - sz * corner * 1.15), MM, b=.001)
            g.box((e + .008, e + .008, .034), (x - sx * e / 2, y - sy * e / 2, zl), MM, b=.003)
            if wheels: wheel(g, (x - sx * .045, y - sy * .045, 0), z0)
            if feet: g.box((.05, .05, z0), (x - sx * .06, y - sy * .06, z0 / 2), 'Black_Satin', b=.006)
    F0 = np.eye(3); FS = Rz(-pi / 2)                                # front faces -y, left side faces -x
    for x, z, lw, lh in latches: latch(g, (x, 0, z), lw, lh, F0)
    for x, z, lw, lh in handles: recess(g, (x, 0, z), lw, lh, F0)
    for y, z, lw, lh, kind in side_handles: (recess if kind == 'h' else latch)(g, (0, y, z), lw, lh, FS)
    return g
def wheel(g, p, h, r=None, m='Latch_Metal'):                        # ball caster: two half shells with a dark gap
    r = r or min(.036, h * .48); x, y, _ = p
    for s_ in (-1, 1): q = np.arcsin(np.linspace(.09, 1, 9)); g.lathe([(0, .09 * r)] + [(r * math.cos(t) if t < 1.57 else 0, r * math.sin(t)) for t in q], (x, y, r), 'Caster', 'x' if s_ > 0 else '-x', 26, sharp=60)
    g.cyl(r * .80, r * .2, (x, y, r), 'Black_Gap', 'x', seg=24); t_ = max(.008, h - 2 * r + .010); g.box((.046, .046, t_), (x, y, h - t_ / 2), m, b=.003)
def at(g, px, py): p = g.px(px, py, 1, 0.); return p[0], p[2]
def sat(g, px, py): p = g.px(px, py, 0, 0.); return p[1], p[2]
def K(T): return G('tmp', 'Cases', T)
# back wall, left of centre
Y1 = 5.62; X = lambda px, y=Y1: (px - VX) * (y + D0) / F; Zp = lambda py, y=Y1: H - (py - HY) * (y + D0) / F
T = Fr(X(664), Y1); k = K(T); g = case('Case_Back_A', T, X(827.5) - X(664), .62, .035, Zp(409), lid=Zp(409) - Zp(427), feet=True, wheels=False, latches=[(*at(k, 694.5, 431.5), .118, .125), (*at(k, 793, 431.5), .112, .125)], handles=[(*at(k, 696.5, 486), .165, .125), (*at(k, 794.5, 486), .165, .125)])
for px in (680, 810.5): x, _ = at(k, px, 460); g.boxp((x - .012, -.004, .06), (x + .012, .008, Zp(429)), 'Press_White', b=.002, ins=.006); g.cyl(.018, .004, (x, -.004, Zp(425.5)), 'Latch_Metal', '-y')
g.done(); Y2 = 5.72; X2 = lambda px: X(px, Y2); Z2 = lambda py: Zp(py, Y2)
T = Fr(X2(839.5), Y2); k = K(T); case('Case_Back_B', T, X2(935) - X2(839.5), .52, .035, Z2(445), lid=Z2(445) - Z2(460), feet=True, wheels=False, latches=[(*at(k, 862.5, 461), .090, .090)], handles=[(*at(k, 906, 502), .155, .115)], corner=.027).done()
T = Fr(1.386, 5.70, math.radians(1.2)); k = K(T); case('Case_Back_C', T, 1.086, .60, .032, .722, lid=.085, feet=True, wheels=False, latches=[(*at(k, 1150, 439.5), .092, .092)], side_handles=[(*sat(k, 1030, 455), .16, .15, 'h')]).done()
T = Fr(2.52, 6.10); k = K(T); case('Case_Back_D', T, .95, .60, .035, .74, lid=.13, feet=True, wheels=False, handles=[(*at(k, 1190.5, 457), .15, .15)]).done()
# behind the left speaker, behind the synth, behind the press
T = Fr(-2.62, 6.18); case('Case_Back_E', T, .76, .55, .07, .98, lid=.2, latches=[(.18, .80, .10, .10), (.58, .80, .10, .10)]).done(); g = G('Case_Back_E_Handle', 'Cases'); p = on_y(612.4, 406, 6.40); q = on_y(612.4, 438, 6.40); g.tube([(-1.86, 6.40, p[2]), (p[0], 6.40, p[2]), (q[0], 6.40, q[2]), (-1.86, 6.40, q[2])], .010, 'Latch_Metal', smooth=False); g.done()
T = Fr(-3.131, 4.85); case('Case_Tall_Left', T, .62, .60, .10, 1.087, lid=.25).done()
T = Fr(3.40, 4.95); case('Case_Behind_Press', T, .78, .60, .08, .78, lid=.13, latches=[(.2, .62, .10, .10)]).done()
# right side, close
T = Fr(3.142, 2.72, math.radians(7.6)); k = K(T)
g = case('Case_Right', T, .570, .600, .085, .929, lid=.125, wheels=False, latches=[(*at(k, 1510, 441), .070, .088), (*at(k, 1571, 440.5), .068, .088)], side_handles=[(*sat(k, 1471, 556), .125, .125, 'h'), (*sat(k, 1461.5, 434.5), .085, .078, 'l')]); x, z = at(k, 1534.5, 535); recess(g, (x, 0, z), .055, .075, np.eye(3)); x, z = at(k, 1505, 566); latch(g, (x, 0, z), .058, .070, np.eye(3)); [wheel(g, (x, y, 0), .085) for x, y in ((.045, .045), (.525, .045), (-.004, .555), (.500, .555))]; g.done()
T = T4((3.287, 2.93, .930), Rz(math.radians(12))); g = case('Case_Small_On_Top', T, .150, .165, 0, .134, lid=.016, wheels=False, e=.012, corner=.012); g.cyl(.012, .006, (.085, -.002, .092), 'Latch_Dark', '-y'); g.cyl(.012, .006, (.085, -.002, .036), 'Latch_Dark', '-y'); g.box((.030, .004, .022), (.038, -.002, .098), 'Latch_Metal', b=.001); g.done()
# two cases under the workbench, the front one on ball feet
T = T4((-2.697, 1.178, 0), Rz(math.radians(-1.6))); g = case('Case_Under_Bench', T, .165, .447, .088, .625, lid=.10, e=.028, wheels=False, corner=.014); RS = Rz(pi / 2)
p = on_plane(190.5, 545, (T @ np.array([.165, 0, 0, 1]))[:3], T[:3, 0]); q = (np.linalg.inv(T) @ np.r_[p, 1])[:3]; g.box((.004, .100, .050), (.1665, q[1], q[2]), 'Latch_Metal', b=.0015); g.box((.007, .030, .022), (.1675, q[1] + .015, q[2] + .004), 'Latch_Dark', b=.002)
p = on_plane(190.5, 633.5, (T @ np.array([.165, 0, 0, 1]))[:3], T[:3, 0]); q = (np.linalg.inv(T) @ np.r_[p, 1])[:3]; g.box((.004, .100, .032), (.1665, q[1], q[2]), 'Latch_Dark', b=.001); g.box((.005, .035, .016), (.167, q[1] + .022, q[2] + .004), 'Label', b=.001)
g.cyl(.029, .088, (.136, .372, .0295), 'Black_Satin', 'x', b=.004, seg=28); g.box((.05, .04, .034), (.120, .372, .072), 'Steel_Dark', b=.003)
g.box((.05, .05, .09), (.05, .39, .045), 'Black_Satin', b=.006)
for x, y in ((.151, .022),): g.ball(.034, (x, y, .055), 'Caster', 26); g.lathe([(0, 0), (.029, 0), (.031, .004), (.031, .016), (.022, .028), (0, .028)], (x, y, 0), 'Steel_Dark', seg=28)
g.done(); T2 = T @ T4((0, .52, 0)); g = case('Case_Under_Bench_Rear', T2, .165, 1.0, .085, .625, lid=.10, e=.028, wheels=False, corner=.014)
for x, y in ((.140, .975), (.030, .975), (.030, .03)): g.box((.052, .052, .030), (x, y, .100), 'Press_White', b=.006); g.ball(.030, (x, y, .056), 'Caster', 22); g.lathe([(0, 0), (.028, 0), (.028, .010), (.018, .020), (0, .020)], (x, y, 0), 'Steel_Dark', seg=24)
g.done()
print('objects A', len(coll('Desk').objects), len(coll('Speakers').objects), len(coll('Records').objects), len(coll('Cases').objects))
