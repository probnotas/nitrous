# Tape machine, workbench, modular synth, mixer
# ------------------------------------------------------------ reel to reel tape machine
clear('Tape_Machine'); TW, TD, TZ0, TZ1 = .969, .639, .060, 2.032
TT = Fr(-2.421, 3.819, math.radians(43.04)); g = G('Tape_Machine_Body', 'Tape_Machine', TT)
def P(px, py, y=0.): p = g.px(px, py, 1, y); return p[0], p[2]
C, PG, PD = 'Cabinet_Cream', 'Panel_Grey', 'Panel_Dark'
xl, _ = P(440.5, 325); xr, _ = P(565.5, 325); _, zt1 = P(500, 235.6); _, zr = P(470, 420); _, zr2 = P(470, 430.5)
g.boxp((0, .055, TZ0), (TW, TD, TZ1), C, b=.008, ins=.016)
g.boxp((0, 0, TZ0), (xl, .060, TZ1), C, b=.005, ins=.012); g.boxp((xr, 0, TZ0), (TW, .060, TZ1), C, b=.005, ins=.012); g.boxp((xl, 0, zt1), (xr, .060, TZ1), C, b=.005, ins=.012); g.boxp((xl, -.004, zr2), (xr, .060, zr), C, b=.005, ins=.010)
x_, _ = P(430.5, 325)
for x in (x_ * .52, xr + (TW - xr) * .5): g.box((.0022, .002, TZ1 - TZ0 - .05), (x, -.0004, (TZ0 + TZ1) / 2), 'Rust_Bolt', b=.0004, seg=1)
# recessed electronics
yp = .034; Q = lambda px, py: P(px, py, yp)
g.boxp((xl, yp, zr), (xr, yp + .02, zt1), PG, b=.002, ins=.014); g.boxp((xl, .002, zt1 - .040), (xr, yp + .004, zt1), PD, b=.002)
def strip(py0, py1, m, y=yp - .006, px=(442, 564), pad=.0, b=.002):
    a, z1 = P(px[0], py0, y); c, z0 = P(px[1], py1, y); mid = P(sum(px) / 2, (py0 + py1) / 2, y); h = P(500, py0, y)[1] - P(500, py1, y)[1]; zc_ = P(500, (py0 + py1) / 2, y)[1]
    g.boxp((xl + pad, y, zc_ - h / 2), (xr - pad, yp + .004, zc_ + h / 2), m, b=b, ins=.008); return zc_, h, y
def knob(px, py, r, h=.022, body='Knob', cap=None, ring=None, y=yp - .006, col='Tape_Machine'):
    x, z = P(px, py, y - h * .6)
    if ring: g.cyl(r * 1.28, .004, (x, y - .001, z), ring, '-y', seg=28)
    g.lathe([(0, 0), (r * 1.08, 0), (r * 1.02, h * .25), (r * .86, h * .9), (r * .78, h), (0, h)], (x, y, z), body, '-y', 28)
    for a in np.arange(10) * pi / 5: g.box((r * .10, h * .7, r * .16), (x + math.cos(a) * r * .95, y - h * .48, z + math.sin(a) * r * .95), body, b=.0006, seg=1, rot=Ry(-a))
    if cap: g.cyl(r * .66, .004, (x, y - h - .001, z), cap, '-y', b=.001, seg=24)
    g.box((r * .09, .0015, r * .7), (x, y - h - (.0032 if cap else .0006), z + r * .38), 'Label' if not cap else 'Latch_Dark', b=.0003, seg=1)
def plate(px0, py0, px1, py1, m, y, t=.004, b=.0012):                # flat plate from its pixel corners
    a = P(px0, (py0 + py1) / 2, y); c = P(px1, (py0 + py1) / 2, y); xm = (px0 + px1) / 2; z1_ = P(xm, py0, y)[1]; z0_ = P(xm, py1, y)[1]; g.boxp((a[0], y, z0_), (c[0], y + t, z1_), m, b=b, ins=.004); return a[0], c[0], z0_, z1_
for px in (456.5, 483, 503, 519, 543.5): x, _ = Q(px, 300); g.box((.0016, .0015, .36), (x, yp - .0006, P(px, 280, yp)[1]), 'Latch_Dark', b=.0003, seg=1)
z, h, y1 = strip(325.5, 346, PD); g.box((xr - xl - .004, .010, .009), ((xl + xr) / 2, y1 - .002, z + h / 2), PG, b=.002); g.box((xr - xl - .004, .010, .008), ((xl + xr) / 2, y1 - .002, z - h / 2), PG, b=.002)
plate(448.5, 331, 465, 340.5, 'Reel_Metal', y1 - .004); plate(454, 335.5, 459, 339, 'Copper', y1 - .006, .003); knob(476.5, 336, .023, .012, 'Latch_Metal', y=y1); plate(467.8, 332, 471, 338.5, 'Rust_Bolt', y1 - .004)
plate(488.5, 328, 517.5, 343, 'Panel_Dark', y1 - .003); x, z_ = P(496, 337, y1 - .01); g.lathe([(.009, 0), (.019, 0), (.019, .008), (.009, .008)], (x, y1 - .003, z_), 'Knob_Cream', '-y', 28); g.cyl(.009, .012, (x, y1 - .006, z_), 'Black_Satin', '-y')
for px in (486.3, 519): x, z_ = P(px, 336, y1); g.box((.012, .014, h * 1.02), (x, y1 - .005, z_), 'Steel_Dark', b=.002); [screw(g, (x, y1 - .012, z_ + s_ * h * .38), '-y', r=.0045) for s_ in (-1, 1)]
for px, py in ((536.5, 335.2), (543.3, 335.2), (555.2, 336.5)): knob(px, py, .014, .026, 'Knob', 'Knob_Cream', y=y1)
z, h, y2 = strip(348, 374.5, PG)
def meter(px0, py0, px1, py1, lit):
    a, c, zb, zt_ = plate(px0, py0, px1, py1, 'Black_Satin', y2 - .010, .012, .002); w = c - a; hh = zt_ - zb
    if lit:
        g.boxp((a + w * .05, y2 - .0125, zb + hh * .30), (c - w * .05, y2 - .009, zt_ - hh * .06), 'VU_Face', b=.001); cx_, cz_ = (a + c) / 2, zb + hh * .33
        g.box((.0014, .001, hh * .5), (cx_ - w * .10, y2 - .0132, cz_ + hh * .22), 'Black_Satin', b=.0002, seg=1, rot=Ry(-.45))
        for k in range(9): t = -.75 + k * .1875; R_ = hh * .52; g.box((.0012, .001, .006 if k % 2 else .010), (cx_ + math.sin(t) * R_ * 1.25, y2 - .0131, cz_ + math.cos(t) * R_ - hh * .03), 'Black_Satin' if k < 6 else 'Rust_Bolt', b=.0002, seg=1, rot=Ry(t))
        g.cyl(.006, .003, (cx_, y2 - .0125, zb + hh * .15), 'Latch_Dark', '-y', seg=16)
    else: g.boxp((a + w * .28, y2 - .0122, zb + hh * .42), (c - w * .08, y2 - .009, zt_ - hh * .18), 'Reel_Metal', b=.001)
    g.boxp((a - .003, y2 - .012, zt_ - .002), (c + .003, y2 - .002, zt_ + .004), 'Latch_Metal', b=.001)
meter(446, 352, 461.5, 373, 0); meter(464, 352, 483.5, 373, 0); meter(487, 351.5, 511, 373, 1); meter(513, 351.5, 538, 373, 1)
knob(461.5, 368, .011, .020, 'Knob', 'Knob_Cream', y=y2 - .010); knob(474, 367, .011, .020, 'Knob', 'Knob_Cream', y=y2 - .010); knob(553, 363, .021, .022, 'Latch_Metal', y=y2); knob(543.5, 366.5, .007, .010, 'Rust_Bolt', y=y2); knob(560.5, 367, .009, .012, 'Knob_Cream', y=y2)
z, h, y3 = strip(376, 412.5, PG)
for i, px in enumerate((458.5, 475.8, 490.3, 507, 523, 538.5, 553.5)): knob(px, (395.3, 394.6, 394.5, 394.4, 394.1, 393.8, 393.4)[i], .028, .046 if i < 2 else .034, 'Knob', 'Knob_Cream' if i < 2 else ('Latch_Metal' if i == 2 else None), ring='Panel_Dark', y=y3)
for px, py in ((443.5, 380), (456, 384), (470, 383), (487, 383), (509, 404), (495, 405), (471, 407), (456, 410), (562, 379), (562, 409)): x, z_ = P(px, py, y3); screw(g, (x, y3, z_), '-y', r=.005)
strip(414, 420.5, 'Black_Satin', y=yp - .004)
# head cover between the reels
a, c, zb, zt_ = plate(492, 315.2, 517.5, 323.5, 'Reel_Metal', yp - .030, .032, .004)
for x in (a - .010, c + .006): g.cyl(.013, .036, (x, yp - .016, (zb + zt_) / 2), 'Black_Satin', '-y', seg=20)
for px, py in ((442, 236), (516.5, 244), (556, 243), (442, 324.5), (463, 325), (544, 325), (560, 326), (441.5, 346), (485, 345.5), (561, 347.5)): x, z_ = P(px, py, .02); g.cyl(.006, .004, (x, .022 if py < 300 else y1 - .008, z_), 'Rust_Bolt', '-y', seg=10)
# lower door: woven grille made of real bars over a dark back
gx0, _ = P(450.5, 480); gx1, _ = P(566.5, 480); gz1 = P(480, 432.4)[1]; gz0 = P(480, 528)[1]
g.boxp((xl, .046, .20), (xr, .060, zr2), 'Black_Gap', b=.001); fr_ = [((xl, 0, TZ0), (gx0, .052, zr2 + .004)), ((gx1, 0, TZ0), (xr, .052, zr2 + .004)), ((gx0, 0, gz1), (gx1, .052, zr2 + .004)), ((gx0, 0, TZ0), (gx1, .052, gz0))]
for lo, hi in fr_: g.boxp(lo, hi, C, b=.003, ins=.010)
for z_ in (gz0 - .055, gz0 - .098, gz0 - .150): g.boxp((xl + .02, -.003, z_ - .003), (xr - .01, .002, z_ + .003), 'Rust_Bolt' if z_ < gz0 - .09 else C, b=.001, ins=.004)
for x in (xl + .012, xl + .034, gx1 + .012): g.box((.003, .003, zr2 - TZ0 - .03), (x, -.0008, (zr2 + TZ0) / 2), 'Rust_Bolt' if x < gx0 and x > xl + .02 else C, b=.0008, seg=1)
x, z_ = P(456, 549.5); g.box((.075, .003, .006), (x, -.001, z_), 'Rust_Bolt', b=.001, seg=1)
xm, _ = P(514, 480); g.boxp((xm - .006, .004, gz0), (xm + .006, .030, gz1), C, b=.002, ins=.004); g.done()
gr = G('Tape_Machine_Grille', 'Tape_Machine', TT); p_ = .0192; n = int((gx1 - gx0) / p_); mz = int((gz1 - gz0) / p_)
for i in range(1, n): gr.box((.0082, .0040, gz1 - gz0), (gx0 + i * (gx1 - gx0) / n, .015, (gz0 + gz1) / 2), C, b=.0010, seg=1, ins=9)
for j in range(1, mz): gr.box((gx1 - gx0, .0040, .0082), ((gx0 + gx1) / 2, .0125, gz0 + j * (gz1 - gz0) / mz), C, b=.0010, seg=1, ins=9)
gr.done()
# left side: seams, latch, vents, corner strips
g = G('Tape_Machine_Side', 'Tape_Machine', TT); SP = lambda px, py: g.px(px, py, 0, 0.)
for px in (392.5, 399, 410.5): y = SP(px, 330)[1]; g.box((.003, .0025, TZ1 - TZ0 - .06), (-.0006, y, (TZ0 + TZ1) / 2), 'Rust_Bolt' if px < 395 else C, b=.0006, seg=1)
q = SP(413.5, 241.5); g.box((.008, .040, .062), (-.003, q[1], q[2]), 'Latch_Metal', b=.002); g.box((.012, .018, .030), (-.006, q[1], q[2] + .010), 'Latch_Dark', b=.002)
for px in (416.3, 418.3):
    for py in (366.5, 370, 373.5): q = SP(px, py); g.cyl(.0045, .004, (-.001, q[1], q[2]), 'Latch_Dark', '-x', seg=12)
g.boxp((-.004, 0, TZ0), (.002, .034, TZ1), C, b=.0018, ins=.008); g.boxp((-.004, TD - .034, TZ0), (.002, TD, TZ1), C, b=.0018, ins=.008); g.boxp((-.004, .034, TZ1 - .040), (.002, TD - .034, TZ1), C, b=.0018, ins=.008); g.boxp((-.004, .034, TZ0), (.002, TD - .034, TZ0 + .050), C, b=.0018, ins=.008)
for py in np.linspace(236, 552, 15): q = SP(422.5, py); screw(g, (-.0045, .017, q[2]), '-x', r=.0042)
for x in np.linspace(.03, TW - .03, 9): screw(g, (x, -.0004, TZ1 - .018), '-y', r=.0042)
for z_ in np.linspace(.12, TZ1 - .06, 13): screw(g, (TW - .022, -.0004, z_), '-y', r=.0040)
g.done(); g = G('Tape_Machine_Base', 'Tape_Machine', TT); g.boxp((.05, .05, .012), (TW - .05, TD - .05, TZ0 + .002), 'Black_Satin', b=.004)
g.boxp((.035, .015, .006), (.155, .12, TZ0), 'Steel_Dark', b=.010, seg=3); g.cyl(.028, .02, (.105, .006, .030), 'Black_Satin', '-y'); g.cyl(.017, .012, (.105, -.008, .030), 'Knob_Cream', '-y', seg=20); g.cyl(.006, .006, (.105, -.015, .030), 'Rust_Bolt', '-y', seg=12); g.boxp((TW - .16, .015, .006), (TW - .04, .12, TZ0), 'Steel_Dark', b=.010, seg=3); g.done()
# reels, separate so they can spin
def reel(name, pxl, pxr, pyt, pyb, windows, holes, y0=.012):
    g = G('tmp', 'Tape_Machine', TT); a = g.px(pxl, (pyt + pyb) / 2, 1, -.004); b = g.px(pxr, (pyt + pyb) / 2, 1, -.004); cx_ = (a[0] + b[0]) / 2; t = g.px((pxl + pxr) / 2, pyt, 1, -.004)[2]; u = g.px((pxl + pxr) / 2, pyb, 1, -.004)[2]; R_ = ((b[0] - a[0]) + (t - u)) / 4
    g = G(name, 'Tape_Machine', TT @ T4((cx_, y0, (t + u) / 2))); m = 'Reel_Metal'; N_ = 120; A_ = np.arange(N_) * 2 * pi / N_; hw = math.radians(25)
    solid = [min(abs((x + pi / N_ - math.radians(w) + pi) % (2 * pi) - pi) for w in windows) > hw for x in A_]
    for y, sg, th in ((-.016, 1, .003), (.012, 1, .003)):            # front and back flange
        for r0, r1, cond in ((R_ * .34, R_ * .44, None), (R_ * .44, R_ * .79, solid), (R_ * .79, R_, None)):
            for i in range(N_):
                if cond and not cond[i]: continue
                a0, a1 = A_[i], A_[i] + 2 * pi / N_; q = [(r0 * math.cos(a0), r0 * math.sin(a0)), (r1 * math.cos(a0), r1 * math.sin(a0)), (r1 * math.cos(a1), r1 * math.sin(a1)), (r0 * math.cos(a1), r0 * math.sin(a1))]
                g.add([(x, y, z) for x, z in q], [(0, -1, 0)] * 4, [(0, 1, 2, 3)], 0., m); g.add([(x, y + th, z) for x, z in q], [(0, 1, 0)] * 4, [(3, 2, 1, 0)], 0., m)
                if cond:                                             # window side walls
                    for e, nb in ((0, (i - 1) % N_), (1, (i + 1) % N_)):
                        if not cond[nb]: k = (0, 1) if e == 0 else (3, 2); s1, s2 = q[k[0]], q[k[1]]; aa = a0 if e == 0 else a1; nn = (math.sin(aa), 0, -math.cos(aa)) if e == 0 else (-math.sin(aa), 0, math.cos(aa)); f = [(s1[0], y, s1[1]), (s2[0], y, s2[1]), (s2[0], y + th, s2[1]), (s1[0], y + th, s1[1])]; g.add(f, [nn] * 4, [(0, 1, 2, 3) if e else (3, 2, 1, 0)], 0., m)
        g.lathe([(R_, 0), (R_ + .0012, th * .5), (R_, th)], (0, y + th, 0), m, '-y', N_, sharp=80); g.lathe([(R_ * .79, th), (R_ * .79, 0)], (0, y + th, 0), m, '-y', N_); g.lathe([(R_ * .44, 0), (R_ * .44, th)], (0, y + th, 0), m, '-y', N_)
    g.lathe([(0, 0), (R_ * .82, 0), (R_ * .82, .024), (0, .024)], (0, .0115, 0), 'Tape_Pack', '-y', 72); g.lathe([(R_ * .90, .0), (R_ * .915, .0008), (R_ * .93, 0)], (0, -.016, 0), m, '-y', N_)
    g.lathe([(R_ * .362, 0), (R_ * .370, .004), (R_ * .347, .0065), (R_ * .300, .0065), (R_ * .292, .0045), (R_ * .272, .0045), (R_ * .264, .0065), (R_ * .245, .0065), (R_ * .235, .004)], (0, -.016, 0), 'Hub_Ring', '-y', 64); g.lathe([(R_ * .245, .0), (R_ * .23, .010), (R_ * .165, .018), (R_ * .09, .021), (0, .022)], (0, -.016, 0), 'Knob', '-y', 48, sharp=80)
    g.lathe([(R_ * .10, .017), (R_ * .092, .026), (R_ * .052, .027), (R_ * .042, .022), (0, .022)], (0, -.016, 0), 'Latch_Metal', '-y', 32)
    for ang, rr, r_, mm in holes: g.cyl(r_, .0012, (math.cos(math.radians(ang)) * R_ * rr, -.0164, math.sin(math.radians(ang)) * R_ * rr), mm, '-y', b=.0003, seg=20)
    o = g.done(); return o
reel('Tape_Reel_Left', 443.5, 502, 233, 302, (17, 180, 270), [(96, .50, .016, 'Knob_Green'), (96, .70, .008, 'Rust_Bolt')]); reel('Tape_Reel_Right', 511.5, 568, 238, 303.5, (114, 352, 240), [(180, .52, .013, 'Knob_Green'), (75, .60, .011, 'Latch_Metal')])

# ------------------------------------------------------------ workbench, second bench behind it, small side table
clear('Workbench'); BT = T4((-2.603, .553, 0), Rz(math.radians(-8.1))); g = G('Workbench', 'Workbench', BT); m = 'Enamel_White'; bw, bl, bz = .571, 2.096, .730
def bench(g, x0, y0, x1, y1, z, legs, m, lt=.050, ap=.066, bulge=None, far=0.):
    q = .020; P4 = [(x0, y0), (x1, y0), (x1 + far, y1), (x0, y1)]
    if bulge: P4 = P4[:2] + [bulge] + P4[2:]                          # clipped front corner, as in the photo
    P4 = np.array(P4, float); n = len(P4); g.prism(P4, z - .029, z, m, b=.0028, ins=.010); I4 = []
    for i in range(n):
        a, p, c = P4[i - 1], P4[i], P4[(i + 1) % n]; e1, e2 = _norm(p - a), _norm(c - p); n1, n2 = np.array([-e1[1], e1[0]]), np.array([-e2[1], e2[0]]); I4.append(p + (n1 + n2) * q / max(1 + np.dot(n1, n2), .3))
    for i in range(n):                                              # apron boards
        a, c = np.array(I4[i]), np.array(I4[(i + 1) % n]); e = _norm(c - a); w_ = np.array([-e[1], e[0]]) * .010; zz = z - .029 - ap / 2; g.beam((*(a + w_), zz), (*(c + w_), zz), .020, ap, m, ins=.009)
    for l in legs:
        x, y = l[:2]; t_ = l[2] if len(l) > 2 else lt
        g.boxp((x, y, .032), (x + t_, y + t_, z - .029), m, b=.0026, ins=.008); g.prism([(x + t_ / 2 + math.cos(a) * t_ * .62, y + t_ / 2 + math.sin(a) * t_ * .62) for a in np.arange(8) * pi / 4 + pi / 8], .004, .032, 'Steel_Dark', b=.004, ins=.006); g.cyl(t_ * .70, .006, (x + t_ / 2, y + t_ / 2, .003), 'Latch_Dark', seg=24)
        for dz in (.10, .30, .52): screw(g, (x + t_ * .5 + rnd.uniform(-.01, .01), y - .0004, dz + rnd.uniform(-.04, .04)), '-y', r=.0032)
LG = [(.018, .041, .044), (.593, .128, .048), (.528, 1.985), (.226, 1.985, .046), (.022, 1.985)]; bench(g, 0, 0, bw, bl, bz, LG, m, bulge=(.646, .110), far=.020)
g.beam((.050, .066, .121), (.610, .152, .090), .018, .045, m); g.beam((.470, .140, .148), (.556, 1.99, .148), .018, .060, m); g.beam((.250, 2.008, .1415), (.545, 2.008, .1415), .020, .047, m)
g.done(); g = G('Workbench_Rear', 'Workbench', BT); bench(g, -.545, .700, -.006, 2.30, .728, [(-.556, .725), (-.250, .725), (-.193, 2.115), (-.545, 2.20)], m, ap=.055, lt=.040); g.boxp((-.500, .80, .728), (-.030, 2.27, .764), m, b=.003, ins=.010)
g.done(); g = G('Side_Cabinet', 'Workbench', BT); g.boxp((-.62, 2.42, .765), (-.128, 3.02, .800), m, b=.003, ins=.010); g.boxp((-.598, 2.445, .004), (-.150, 3.00, .766), 'Enamel_White_Light', b=.004, ins=.012); g.done()

# ------------------------------------------------------------ modular synth
clear('Synth'); SL, SDp, SZ = 1.264, .200, .810; ST = T4((-2.559, 1.350, SZ), Rz(math.radians(81.6))); g = G('Synth_Case', 'Synth', ST); y1_, z1_ = .115, .432; za = .098
def Wp(V): V = np.asarray(V, float); f = V[..., 0] / SL * np.clip(V[..., 2] / z1_, 0, 1.3); return V + np.stack([0 * f, .028 * f, .040 * f], -1)   # far end sits a touch higher, as drawn in the photo
g.warp = Wp
prof = [(0, 0), (0, za), (y1_, z1_), (y1_ + .094, z1_ - .004), (SDp, 0)]                 # side outline (depth, height)
Mx = np.eye(4); Mx[:3, :3] = np.array([[0, 0, 1], [1, 0, 0], [0, 1, 0]])                    # prism along the length
for a, b in ((0, .020), (SL - .020, SL)): g.prism([(y, z) for y, z in prof][::-1] if False else [(p[0], p[1]) for p in reversed(prof)], a, b, 'Synth_Shell', b=.0022, ins=.006, M=Mx)
sl = math.atan2(z1_ - za, y1_); L_ = math.hypot(y1_, z1_ - za); un = np.array([0, math.cos(sl), math.sin(sl)]); nn = np.array([0, -math.sin(sl), math.cos(sl)]); Rf = np.c_[(1, 0, 0), -nn, un]; on = lambda x, s_, h=0.: np.array([x, 0, za]) + un * s_ + nn * h
g.box((SL - .04, .012, za - .004), (SL / 2, .008, za / 2), 'Synth_Black', b=.002); g.boxp((.02, .004, 0), (SL - .02, SDp - .006, .012), 'Synth_Black', b=.002); g.box((SL - .04, .092, .012), (SL / 2, y1_ + .047, z1_ - .008), 'Synth_Black', b=.003); g.boxp((.02, SDp - .014, .01), (SL - .02, SDp - .004, z1_ - .01), 'Synth_Black', b=.002)
g.box((SL - .04, .010, .030), on(SL / 2, L_ - .015, -.004), 'Synth_Black', b=.002, rot=Rf); g.box((SL - .036, .008, .006), on(SL / 2, .004, .002), 'Copper', b=.0015, rot=Rf); g.box((SL - .036, .006, .005), on(SL / 2, L_ - .032, .002), 'Copper', b=.0012, rot=Rf)
for a, b in ((123, 145.5), (176, 197.3)): xa, xb_ = (g.px(p_, 466, 1, .004)[0] for p_ in (a, b)); g.boxp((xa, .004, -SZ + .764), (xb_, .050, .002), 'Black_Satin', b=.003)
for x, y in ((SL - .12, .02), (SL - .05, .12)): g.boxp((x - .03, y - .015, -SZ + .764), (x + .03, y + .035, .002), 'Black_Satin', b=.003)
g.done(); pn = G('Synth_Panels', 'Synth', ST); kn = G('Synth_Knobs', 'Synth', ST); pn.warp = kn.warp = Wp
plain('Panel_Alu', (.60, .60, .595), .42, .35, bump=.05, bs=500., vary=.18); hp0, hp1 = .008, L_ - .036; cuts = [.026, .245, .395, .560, .690, .905, 1.080, SL - .026]
for a, b in zip(cuts, cuts[1:]): pn.box((b - a - .0025, .004, hp1 - hp0), on((a + b) / 2, (hp0 + hp1) / 2, .000), 'Panel_Alu', b=.0008, seg=1, ins=.004, rot=Rf)
pn.box((cuts[3] - cuts[0], .0012, .0014), on((cuts[0] + cuts[3]) / 2, .098, .0024), 'Latch_Dark', b=.0002, seg=1, rot=Rf)
Pn = np.linalg.inv(ST); wn_ = ST[:3, :3] @ nn; wp = (ST @ np.r_[on(0, 0, .002), 1])[:3]
w3 = lambda x, s_, h=.002: (ST @ np.r_[Wp(on(x, s_, h)), 1])[:3]
def sp(px, py, h=.002):                                             # pixel to panel position (length, up the slope)
    q = (Pn @ np.r_[on_plane(px, py, wp, wn_), 1])[:3] - np.array([0, 0, za]); a = np.array([q[0], float(np.dot(q, un))])
    for _ in range(5): f0 = np.array(proj(w3(*a, h))); J = np.c_[(np.array(proj(w3(a[0] + 1e-3, a[1], h))) - f0) / 1e-3, (np.array(proj(w3(a[0], a[1] + 1e-3, h))) - f0) / 1e-3]; a = a + np.linalg.solve(J, np.array([px, py]) - f0)
    return float(a[0]), float(a[1])
def sk(px, py, r=.0155, h=.020, m='Knob', dot=True):
    x, s_ = sp(px, py); c = on(x, s_, .002); Rk = np.c_[(1, 0, 0), un, nn]; a = rnd.uniform(-2.4, 2.4)
    kn.lathe([(0, 0), (r * 1.18, 0), (r * 1.15, .003), (r, .005), (r * .84, h), (r * .74, h + .0015), (0, h + .0015)], c, m, rot=Rk, seg=20)
    for k in np.arange(8) * pi / 4 + a: kn.box((r * .16, r * .22, h * .7), c + nn * h * .5 + Rk @ np.array([math.cos(k), math.sin(k), 0]) * r * .93, m, b=.0008, seg=1, rot=Rk @ Rz(k))
    if dot: kn.box((r * .14, r * .85, .001), c + nn * (h + .002) + Rk @ np.array([-math.sin(a), math.cos(a), 0]) * r * .38, 'Label', b=.0002, seg=1, rot=Rk @ Rz(a))
rows = [[(155, 370), (167, 369), (181.5, 369), (195.5, 368.5), (228, 374), (242.5, 373.5), (257, 372.5), (267.5, 370), (282, 370.5)], [(224.5, 363), (236, 363), (248.5, 362)], [(159, 386.5), (171, 386), (185.5, 385.5), (200.5, 385), (234, 384), (251.5, 384)], [(237, 393.5), (249.5, 394), (264, 392.5)], [(165, 401), (176.5, 399.5), (190, 398.5), (204, 397.5), (218.5, 396.5)], [(171, 422), (182.5, 420.5), (195, 419.5), (211.5, 417.5), (224, 417), (235, 415.5), (242.5, 416), (256, 415), (270, 413), (287.5, 413), (299, 412), (310, 411), (318.5, 410), (326, 409.5), (333, 408.5)], [(315.5, 367), (318, 389), (330.5, 398), (322, 398.5)]]
small = {(159, 386.5), (165, 401), (171, 422), (224.5, 363), (236, 363), (248.5, 362), (234, 384), (251.5, 384), (326, 409.5), (333, 408.5), (322, 398.5)}
for r_ in rows:
    for p_ in r_: sk(*p_, r=.0108 if p_ in small else .0142)
def sbox(px0, py0, px1, py1, m, t=.006): a = sp(px0, (py0 + py1) / 2); b = sp(px1, (py0 + py1) / 2); u = sp((px0 + px1) / 2, py0); v = sp((px0 + px1) / 2, py1); pn.box((b[0] - a[0], t, u[1] - v[1]), on((a[0] + b[0]) / 2, (u[1] + v[1]) / 2, t / 2 + .001), m, b=.0012, ins=.004, rot=Rf); return a[0], b[0], v[1], u[1]
sbox(271, 377.5, 306, 403.5, 'Synth_Black', .008); sbox(281, 378.5, 293, 387.5, 'Panel_Dark', .012); sbox(294, 380, 304, 390, 'Panel_Dark', .012); sbox(274, 390, 292, 392.5, 'Latch_Metal', .011)
for p_ in ((275, 383), (287, 396), (300.5, 397), (277.5, 398)): sk(*p_, r=.011, m='Knob')
for p_ in ((301.5, 386.5), (300, 401)): x, s_ = sp(*p_); kn.cyl(.006, .004, on(x, s_, .012), 'Label', rot=np.c_[(1, 0, 0), un, nn], seg=14)
Rk = np.c_[(1, 0, 0), un, nn]                                       # rows of patch sockets, screws and small print
for a, b in zip(cuts, cuts[1:]):
    for x in (a + .009, b - .009):
        for s_ in (hp0 + .010, hp1 - .010): pn.cyl(.0038, .0022, on(x, s_, .0028), 'Latch_Dark', rot=Rk, seg=10)
    nx = max(2, int((b - a) / .034))
    for s_ in (.052, .128, .176, .222, .262):
        for k in range(nx):
            if rnd.random() < .62: x = a + (k + .5) * (b - a) / nx + rnd.uniform(-.004, .004); q = s_ + rnd.uniform(-.006, .006); pn.lathe([(.0022, .0006), (.0022, .0026), (.0052, .0026), (.0056, 0)], on(x, q, .002), 'Latch_Metal', rot=Rk, seg=14); pn.cyl(.0024, .0008, on(x, q, .0024), 'Black_Gap', rot=Rk, seg=10)
        for k in range(nx * 2):
            if rnd.random() < .6: pn.box((rnd.uniform(.006, .016), .0004, .0014), on(a + rnd.uniform(.012, b - a - .012), s_ + .012 + rnd.uniform(-.002, .003), .0022), 'Latch_Dark', b=.0001, seg=1, rot=Rf)
pn.done(); kn.done()
g = G('Synth_Top_Screen', 'Synth', ST); q0 = g.px(177, 345, 1, .15); q1 = g.px(196.5, 327, 1, .15); g.boxp((q0[0], .115, z1_ - .002), (q1[0], .165, q1[2]), 'Synth_Shell', b=.004); g.boxp((q0[0] + .016, .1125, z1_ + .012), (q1[0] - .014, .118, q1[2] - .020), 'Screen_Blue', b=.002); g.done()

# ------------------------------------------------------------ small mixer
clear('Mixer'); T = T4((-2.292, .622, bz), Rz(math.radians(79.2))); g = G('Mixer', 'Mixer', T); w_, d_ = .240, .209
Mx = np.eye(4); Mx[:3, :3] = np.array([[0, 0, 1], [1, 0, 0], [0, 1, 0]]); pr = [(0, .004), (d_, .004), (d_, .078), (d_ * .56, .074), (0, .034)]
g.prism(pr, 0, w_, 'Synth_Shell', b=.0028, ins=.006, M=Mx); a_ = math.atan2(.040, d_ * .56); Rm = Rx(a_); f = lambda x, y: np.array([x, y, .034 + y * .040 / (d_ * .56)])
g.box((w_ - .02, .125, .003), f(w_ / 2, d_ * .28) + (0, 0, .001), 'Black_Satin', b=.001, rot=Rm)
for i in range(9):
    for j in range(5):
        x, y = .022 + i * (w_ - .044) / 8, .018 + j * .024; k = (i * 3 + j * 5) % 7
        if k < 4: g.cyl(.0062, .011, f(x, y) + (0, 0, .008), 'Knob' if k else 'Latch_Metal', rot=Rm, r2=.005, seg=12)
        else: g.box((.012, .010, .006), f(x, y) + (0, 0, .005), ('Latch_Dark', 'Latch_Metal', 'Knob')[k - 4], b=.001, seg=1, rot=Rm)
kg = G('Mixer_Knobs', 'Mixer', T)
for px, py, h_ in ((92.3, 473.6, .030), (103, 473.6, .030), (112.3, 472.4, .029), (120.4, 471.2, .028), (127.3, 470, .027)): q_ = kg.px(px, py, 2, .077); kg.lathe([(0, 0), (.0135, 0), (.0135, .004), (.0115, .006), (.0115, h_ - .006), (.0085, h_ - .001), (0, h_)], (q_[0], q_[1], .076), 'Knob_Green', seg=22)
kg.done()
for x in (.03, w_ - .03): screw(g, (x, -.0006, .018), '-y', 'Latch_Dark')
g.done(); g = G('Mixer_Lead', 'Mixer'); g.tube([on_z(180, 488, bz + .02), on_z(195, 489.3, bz + .006), on_z(210, 490.6, bz + .004)], .0035, 'Copper'); g.tube([on_z(209, 490.6, bz + .004), on_z(216, 491.6, bz + .004), on_z(219, 489.8, bz + .004)], .0045, 'Cable_Dark'); g.tube([on_z(200, 494.6, bz + .003), on_z(185, 497, bz + .003), on_z(160, 498, bz + .003)], .002, 'Cable_Black'); g.done()
print('objects B', [len(coll(n).objects) for n in ('Tape_Machine', 'Workbench', 'Synth', 'Mixer')])
