"""The medical box (Zeppelin cabin, 3.24 x 2.24 m), run by build_unimog.py after cab_interior.py with its functions and measures. After refs/ulrich_krkw, numbers in brackets; places on the outside measured with measure.at() in 036, 070 and 046, the room after 212 to 220, 266 to 276, 298, 334.
Property 'part': krkw = fixed; krkw_door_l, krkw_door_r (rear), krkw_door_side, krkw_step_rear, krkw_step_side = models of their own that turn about a bone of the truck (KP). All stand closed here.
Names: Room_ = seen only from near by, falls away earlier. K... = variables of this file."""
old = names()
BY, BZ, BX = (-2.900, .340), (1.127, 2.500), 1.120; BFLOOR = 1.172; STRETCHER = {'low': BFLOOR + .36, 'high': BFLOOR + .92}      # surface of the stretchers [212]
CREAM = mat('Inside', (.62, .57, .44), .6); FRAME_W = mat('Frame_White', (.70, .68, .60), .45); KFLOOR = mat('Floor_Grey', (.20, .21, .21), .8); VINYL = mat('Vinyl_Brown', (.055, .045, .036), .55); CLOTH = mat('Stretcher_Cloth', (.050, .052, .036), .85); BLANKET = mat('Blanket', (.115, .078, .045), .95)
TAPE = mat('Tape_Blue', (.01, .16, .50), .4); KORANGE = mat('Lever_Orange', (.70, .20, .02), .45); ALU = mat('Alu', (.42, .43, .43), .4); REDX = mat('Extinguisher', (.45, .012, .010), .3); BLIND = mat('Blind', (.72, .76, .76), .4); SIGN_W = mat('Emblem_White', (.75, .75, .73), .6)
BLUE = bpy.data.materials['Glass_Blue']; KS = ((-1, 'L'), (1, 'R'))
# ---- shell: sloping hood behind, small bevel in front [070, 036, 160]
KROOF = lambda x, a=.50, z=2.757: z if abs(x) < a else 2.5 + (BX - abs(x)) / (BX - a) * (z - 2.5)
kv = [(x, y, z) for y, a, r in ((BY[0], .50, 2.757), (-2.72, .54, 2.830), (.22, .54, 2.830), (BY[1], .50, 2.765)) for x, z in ((BX, BZ[0]), (BX, BZ[1]), (a, r), (-a, r), (-BX, BZ[1]), (-BX, BZ[0]))]
kf = [tuple(range(6)), tuple(range(18, 24))]
for i in range(3):
    for j in range(6): a, b, c, d = 6 * i + j, 6 * i + (j + 1) % 6, 6 * i + 6 + (j + 1) % 6, 6 * i + 6 + j; kf += [(a, b, c), (a, c, d)]
b = mesh('Body', kv, kf, GREEN); b.data.materials.append(CREAM); b.data.materials.append(KFLOOR)
mirrored = lambda half: half + [(-x, z) for x, z in reversed(half)]
KROOM = mirrored([(1.060, BFLOOR), (1.060, 2.455), (.52, 2.752)]); KRY = (-2.800, .280); cut(b, prism('t', KROOM, 'y', *KRY), 'DIFFERENCE')
KREAR = mirrored([(0, 1.148), (1.065, 1.148), (1.065, KROOF(1.065) - .028), (.488, 2.729), (0, 2.729)][1:4]); cut(b, prism('t', KREAR, 'y', -3.0, -2.852), 'DIFFERENCE')      # rebate of the doors, then the opening [276, 334]
KOPEN = fillet(mirrored([(1.020, BFLOOR), (1.020, 2.430), (.465, 2.670)]), [.07, .06, .06, .06, .06, .07]); cut(b, prism('t', KOPEN, 'y', -3.0, -2.75), 'DIFFERENCE')
KSIDE = rect((-.540, .252), (1.148, 2.488), .012); KSOPEN = rect((-.500, .212), (BFLOOR, 2.445), .07); cut(b, prism('t', KSIDE, 'x', 1.074, 1.3), 'DIFFERENCE'); cut(b, prism('t', KSOPEN, 'x', 1.0, 1.3), 'DIFFERENCE')
KWL = rect((-.743, -.055), (2.095, 2.398), .07); cut(b, prism('t', KWL, 'x', -1.3, -1.0), 'DIFFERENCE'); KWF = rect((-.54, .04), (2.02, 2.32), .06); cut(b, prism('t', KWF, 'y', .2, .5), 'DIFFERENCE')      # window left, window to the cab [070, 298, 376]
KHATCH = ((-2.02, -1.56), (-.92, -.54))
for a, c in KHATCH: cut(b, prism('t', rect((-.27, .27), (a, c), .05), 'z_', 2.6, 2.9), 'DIFFERENCE')
for p in b.data.polygons:
    c, n = p.center, p.normal
    if abs(c.x) < 1.075 and KRY[0] - .001 <= c.y <= KRY[1] + .001 and BFLOOR - .001 <= c.z < 2.79 and n.dot(Vector((0, -1.25, 1.95)) - c) > 0: p.material_index = 2 if n.z > .9 else 1
q = b.modifiers.new('Bevel', 'BEVEL'); q.width = .006; q.segments = 2; q.limit_method = 'ANGLE'; q.angle_limit = math.radians(50)


def ring(name, a, c, axis, lo, hi, m, bev=0):
    """flat ring between two outlines with the same number of points"""
    n = len(a); at = lambda p, h: (h, *p) if axis == 'x' else (*p, h) if axis == 'z_' else (p[0], h, p[1]); v = [at(p, h) for h in (lo, hi) for o_ in (a, c) for p in o_]; f = []
    for i in range(n): j = (i + 1) % n; f += [(i, j, n + j, n + i), (2 * n + i, 2 * n + j, 3 * n + j, 3 * n + i), (i, j, 2 * n + j, 2 * n + i), (n + i, n + j, 3 * n + j, 3 * n + i)]
    return mesh(name, v, f, m, bev)


def clip(P, z, above):
    """part of a convex outline above or below a height"""
    out = []; keep = lambda p: (p[1] >= z) == above
    for p, q in zip(P, P[1:] + P[:1]):
        if keep(p): out.append(p)
        if keep(p) != keep(q): t = (z - p[1]) / (q[1] - p[1]); out.append((p[0] + (q[0] - p[0]) * t, z))
    return out


def window(name, r, axis, face, back, bars=True, share=.66):
    """rubber frame, clear glass above, white film below [046, 036, 070]; r = (from, to), (from, to), radius; face, back = outer and inner side of the wall"""
    (a0, a1), (z0, z1), ra = r; k = 1 if back > face else -1; grow = lambda d: rect((a0 - d, a1 + d), (z0 - d, z1 + d), ra + d); ring(name + '_Rubber', grow(.018), grow(-.014), axis, face - k * .010, back + k * .008, BLACK, .003); mid = (face + back) / 2; w = grow(-.012); z = z0 + (z1 - z0) * share
    for t, up, m, d in (('_Glass', True, GLASS, 1.2), ('_Film', False, BLIND, 1.5)):
        c = clip(w, z, up) if share else w if up else []
        if c: prism(name + t, c, axis, mid - .002, mid + .002, m)['size'] = d
    if bars: m = (a0 + a1) / 2; prism(name + '_Bar', [(m - .010, z0), (m + .010, z0), (m + .010, z1), (m - .010, z1)], axis, mid - .008, mid + .008, DARK)['size'] = .3


window('Body_Window_L', ((-.743, -.055), (2.095, 2.398), .07), 'x', -1.120, -1.060); window('Body_Window_F', ((-.54, .04), (2.02, 2.32), .06), 'y', .340, .280, share=0)


def strap(name, axis, at, out, lo, hi, z):
    """cast hinge: long tapered leaf on the door, three bolts [162]; from the knuckle at lo to hi"""
    d = 1 if hi > lo else -1; P = fillet([(lo, z - .034), (lo + d * .10, z - .034), (hi, z - .012), (hi, z + .012), (lo + d * .10, z + .034), (lo, z + .034)], [0, .03, .012, .012, .03, 0], 3); prism(name, P, axis, at, at + out * .014, DARK, .003)['size'] = .4
    v = (out, 0, 0) if axis == 'x' else (0, out, 0); studs(name + '_Bolts', [((at + out * .014, u, z) if axis == 'x' else (u, at + out * .014, z), v) for u in (lo + d * .05, lo + d * .11, hi - d * .04)], .009, .006)


gutter = [(-2.895, 2.493), (.335, 2.493)]
for s, n in KS:
    boxes('Body_Gutter_' + n, [((s * 1.119, s * 1.130), (BY[0], BY[1]), (2.488, 2.500))], GREEN); boxes('Body_Sill_' + n, [((s * 1.119, s * 1.124), (BY[0], BY[1]), (1.128, 1.146))], GREEN)
    for z in (1.235, 2.445): lathe(f'Body_Knuckle_{n}_{z}', [(.004, z - .055), (.016, z - .055), (.016, z - .020), (.004, z - .020)], (s * 1.140, -2.915, 0), DARK, 14, 'z'); lathe(f'Body_Knuckle_Top_{n}_{z}', [(.004, z + .020), (.016, z + .020), (.016, z + .055), (.004, z + .055)], (s * 1.140, -2.915, 0), DARK, 14, 'z'); boxes(f'Body_Hinge_{n}_{z}', [((s * 1.118, s * 1.140), (-2.905, -2.80), (z + a, z + a + .035)) for a in (-.055, .020)], DARK, .12)
    tube('Body_Hook_' + n, bend([(s * 1.105, -2.905, 1.150), (s * 1.105, -2.925, 1.110), (s * 1.105, -2.950, 1.090), (s * 1.105, -2.965, 1.115)], .02), .007, DARK, res=1)
    # rail along the roof [036, 070, 160]
    tube('Body_Rail_' + n, bend([(s * .575, -2.28, 2.815), (s * .575, -2.02, 2.900), (s * .575, -.12, 2.900), (s * .575, .16, 2.815)], .05), .013, GREEN, res=1); boxes('Body_Rail_Feet_' + n, [((s * .565, s * .585), (y, y + .05), (2.805, 2.900)) for y in (-1.98, -1.08, -.20)], GREEN, .3)
tube('Body_Seal_Rear', [(x, -2.856, z) for x, z in KOPEN], .011, BLACK, True, 1); tube('Body_Seal_Side', [(1.079, y, z) for y, z in KSOPEN], .010, BLACK, True, 1)
for z in (1.245, 2.440): lathe(f'Body_Knuckle_Side_{z}', [(.004, z - .050), (.014, z - .050), (.014, z + .050), (.004, z + .050)], (1.138, .290, 0), DARK, 14, 'z'); boxes(f'Body_Hinge_Side_{z}', [((1.118, 1.138), (.285, .330), (z - .04, z + .04))], DARK, .12)
# roof hatches: flat lids with a lip [070, 288]
for i, (a, c) in enumerate(KHATCH):
    prism(f'Body_Hatch_{i}', rect((-.31, .31), (a - .04, c + .04), .06), 'z_', 2.826, 2.862, GREEN, .010)['size'] = 2; ring(f'Room_Hatch_Frame_{i}', rect((-.30, .30), (a - .03, c + .03), .06), rect((-.235, .235), (a + .035, c - .035), .04), 'z_', 2.735, 2.825, BLACK, .006); prism(f'Room_Hatch_Glass_{i}', rect((-.24, .24), (a + .03, c - .03), .04), 'z_', 2.800, 2.806, BLIND); box(f'Room_Hatch_Grip_{i}', (-.05, .05), (c - .075, c - .055), (2.775, 2.79), BLACK, .003)
# left: brackets and catches of the pioneer tool board [070, 178, 360]
for i, (y, d) in enumerate(((.180, -1), (-1.200, 1))):
    for z in (1.285, 1.490): prism(f'Body_Bracket_{i}{z}', [(y, z + .115), (y + d * .012, z + .115), (y + d * .115, z + .012), (y + d * .115, z), (y, z)], 'x', -1.150, -1.120, DARK, .003); prism(f'Body_Bracket_Hole_{i}{z}', [(y + d * .022, z + .080), (y + d * .080, z + .022), (y + d * .022, z + .022)], 'x', -1.1512, -1.1500, BLACK)['size'] = .1
    y = (-.102, -.917)[i]; boxes(f'Body_Catch_{i}', [((-1.132, -1.120), (y - .014, y + .014), (z, z + .125)) for z in (1.270, 1.470)] + [((-1.150, -1.132), (y - .008, y + .008), (z + .02, z + .10)) for z in (1.270, 1.470)] + [((-1.145, -1.120), (y - .026, y + .026), (z + .100, z + .114)) for z in (1.270, 1.470)], DARK, .25)
for s in (-1, 1): box(f'Body_Socket_{s}', (s * 1.119, s * 1.136), (-1.855, -1.775), (1.700, 1.750), SIGN_W, .005); lathe(f'Body_Socket_Hole_{s}', [(.016, s * 1.1362), (.001, s * 1.1362)], (0, -1.835, 1.725), DARK, 14)['size'] = .06      # power sockets beside the emblem


# blue light on the hood [148, 340]
prism('Body_Blue_Foot', [(-2.87, 2.765), (-2.73, 2.822), (-2.73, 2.845), (-2.87, 2.845)], 'x', -.075, .075, DARK, .004); lathe('Body_Blue_Base', [(.062, 0), (.062, .030), (.056, .036)], (0, -2.80, 2.845), DARK, 28, 'z'); lathe('Body_Blue_Light', [(.054, .036), (.055, .05), (.050, .145), (.040, .158), (.005, .162)], (0, -2.80, 2.845), BLUE, 28, 'z')
for k, d in enumerate((-.075, .075)): tube(f'Body_Blue_Guard_{k}', bend([(d, -2.875, 2.84), (d, -2.875, 3.030), (d, -2.725, 3.030), (d, -2.725, 2.84)], .025), .0065, DARK, res=1)
tube('Body_Blue_Guard_2', [(-.075, -2.80, 3.030), (.075, -2.80, 3.030)], .0065, DARK, res=1); tube('Body_Blue_Guard_3', [(-.075, -2.875, 2.95), (.075, -2.875, 2.95)], .0065, DARK, res=1)
# jerrycans in their rack and the frame of the side step, right [206, 208]
for i, y in enumerate((-.930, -.785)):
    prism(f'Body_Can_{i}', fillet([(.72, .690), (1.075, .690), (1.075, 1.040), (1.030, 1.085), (.72, 1.085)], .03), 'y', y, y + .135, GREEN, .018); boxes(f'Body_Can_Grips_{i}', [((.80, .97), (y + a, y + a + .015), (1.095, 1.110)) for a in (.02, .06, .10)] + [((x, x + .02), (y + .02, y + .115), (1.08, 1.108)) for x in (.80, .95)], GREEN, .12); prism(f'Body_Can_Dent_{i}', rect((y + .03, y + .105), (.74, 1.0), .02), 'x', 1.074, 1.080, GREEN, .004)
boxes('Body_Can_Rack', [((1.080, 1.090), (-.965, -.625), (.850, .885)), ((.70, 1.085), (-.975, -.965), (.68, .885)), ((.70, 1.085), (-.625, -.615), (.68, .885)), ((.70, 1.090), (-.975, -.615), (.672, .682))], GREEN)


def perforated(name, y, x, z, m=GREEN):
    """step plate with raised rims round two rows of holes [358]"""
    lo, hi = min(x), max(x); box(name, x, y, (z - .022, z), m, .004); k = int((y[1] - y[0] - .04) / .048); P = [(lo + (hi - lo) * a, y[0] + .044 + i * (y[1] - y[0] - .088) / (k - 1)) for a in (.28, .74) for i in range(k)]
    studs(name + '_Rims', [((a, c, z - .001), (0, 0, 1)) for a, c in P], .015, .004, m, 10, .12); studs(name + '_Holes', [((a, c, z + .0031), (0, 0, 1)) for a, c in P], .010, .0004, BLACK, 10, .12)


KSY = (-.600, -.190)
boxes('Body_Step_Frame', [((1.040, 1.075), (y - .008, y + .008), (.775, 1.120)) for y in (KSY[0] - .014, KSY[1] + .014)] + [((1.036, 1.046), KSY, (.780, .800)), ((1.036, 1.046), KSY, (1.100, 1.120))], GREEN); perforated('Body_Step_Fixed', KSY, (1.036, 1.128), .930)
part('krkw', old)


# ---- doors. leaf(): slab 45 mm thick, window, pressed fields inside [324, 328, 360]
def leaf(name, outline, win, field, axis, face, k):
    o = prism(name, outline, axis, face, face + k * .046, GREEN); r = lambda q, d=0: rect((q[0][0] - d, q[0][1] + d), (q[1][0] - d, q[1][1] + d), q[2])
    cut(o, prism('t', r(win), axis, face - k * .1, face + k * .2), 'DIFFERENCE'); cut(o, prism('t', r(field), axis, face + k * .022, face + k * .2), 'DIFFERENCE')
    q = o.modifiers.new('Bevel', 'BEVEL'); q.width = .005; q.segments = 2; q.limit_method = 'ANGLE'; q.angle_limit = math.radians(50); window(name + '_Window', win, axis, face, face + k * .046, axis == 'x'); return o


for s, n in KS:
    old = names(); D = [(s * .003, 1.152), (s * 1.060, 1.152), (s * 1.060, KROOF(1.060) - .034), (s * .486, 2.723), (s * .003, 2.723)]; W_ = ((-.950, -.110), (2.020, 2.400), .075) if s < 0 else ((.110, .950), (2.020, 2.400), .075); F_ = ((-.980, -.080), (1.235, 1.790), .085) if s < 0 else ((.080, .980), (1.235, 1.790), .085)
    leaf(f'KDoor_{n}', D, W_, F_, 'y', -2.900, 1); ring(f'KDoor_Lip_{n}', rect((F_[0][0] - .012, F_[0][1] + .012), (1.223, 1.802), .095), rect(*F_), 'y', -2.856, -2.848, GREEN, .003)
    for z in (1.235, 2.445): strap(f'KDoor_Strap_{n}{z}', 'y', -2.900, -1, s * 1.140, s * .800, z); lathe(f'KDoor_Knuckle_{n}{z}', [(.004, z - .018), (.016, z - .018), (.016, z + .018), (.004, z + .018)], (s * 1.140, -2.915, 0), DARK, 14, 'z')
    boxes(f'KDoor_Clips_{n}', [((s * x, s * (x + .055)), (-2.912, -2.900), (2.430, 2.440)) for x in (.185, .830)] + [((s * x, s * (x + .016)), (-2.914, -2.900), (1.950, 1.985)) for x in (.140, .905)], DARK, .11)
    # inside: bolts at the free edge with their rods, socket lamp and its flex [360, 328]
    tube(f'KDoor_Rod_{n}', [(s * .040, -2.838, 1.20), (s * .040, -2.838, 2.68)], .008, DARK, res=1); boxes(f'KDoor_Rod_Guides_{n}', [((s * .022, s * .058), (-2.856, -2.832), (z, z + .03)) for z in (1.22, 1.62, 2.06, 2.62)], DARK, .12); tube(f'KDoor_Lever_{n}', bend([(s * .040, -2.836, 1.88), (s * .060, -2.815, 1.88), (s * .200, -2.810, 1.88)], .02), .009, BLACK, res=1); box(f'KDoor_Lever_Boss_{n}', (s * .020, s * .070), (-2.856, -2.828), (1.850, 1.910), DARK, .005)
    if s > 0: lathe('KDoor_Handle_Boss', [(.026, 0), (.026, -.012), (.014, -.014), (.014, -.026)], (.055, -2.900, 1.830), DARK, 18, 'y'); tube('KDoor_Handle', bend([(.055, -2.920, 1.830), (.085, -2.926, 1.838), (.200, -2.926, 1.834)], .02), .009, DARK, res=1); box('KDoor_Label', (.70, .82), (-2.854, -2.8525), (1.85, 1.94), SIGN_W, 0); boxes('KDoor_Overlap', [((-.022, .022), (-2.9035, -2.8995), (1.153, 2.722))], GREEN)
    else: prism('KDoor_Boards', rect((-.90, -.32), (1.275, 1.70), .02), 'y', -2.876, -2.862, GREEN, .004); prism('KDoor_Boards_2', rect((-.66, -.15), (1.265, 1.72), .02), 'y', -2.868, -2.852, GREEN, .004); boxes('KDoor_Boards_Hooks', [((x, x + .022), (-2.872, -2.846), (1.69, 1.765)) for x in (-.86, -.62, -.40, -.19)], GREEN, .12)
    x = [s * u for u in (.055, .085)]
    part('krkw_door_' + n.lower(), old)
old = names(); leaf('KDoor_Side', rect((-.536, .248), (1.152, 2.484), .010), ((-.414, .125), (2.050, 2.400), .075), ((-.455, .165), (1.235, 1.800), .085), 'x', 1.120, -1)
for z in (1.245, 2.440): strap(f'KDoor_Side_Strap_{z}', 'x', 1.120, 1, .290, -.020, z)
boxes('KDoor_Side_Clips', [((1.120, 1.132), (y, y + .055), (2.425, 2.435)) for y in (-.36, .03)] + [((1.120, 1.134), (y, y + .016), (1.960, 1.995)) for y in (-.42, .13)], DARK, .11); lathe('KDoor_Side_Boss', [(.026, 1.120), (.026, 1.132), (.014, 1.134), (.014, 1.146)], (0, -.485, 1.856), DARK, 18); tube('KDoor_Side_Handle', bend([(1.140, -.485, 1.856), (1.146, -.455, 1.864), (1.146, -.330, 1.858)], .02), .009, DARK, res=1)
tube('KDoor_Side_Grip', bend([(1.074, -.47, 1.86), (1.030, -.47, 1.86), (1.030, -.36, 1.90), (1.074, -.36, 1.90)], .015), .008, BLACK, res=1); boxes('KDoor_Side_Basket', [((1.030, 1.038), (y, y + .009), (1.43, 1.664)) for y in [-.30 + .045 * i for i in range(8)]] + [((1.030, 1.038), (-.30, .024), (z, z + .009)) for z in (1.43, 1.655)] + [((1.036, 1.080), (y, y + .009), (z, z + .009)) for y in (-.30, .015) for z in (1.43, 1.655)], FRAME_W, .25); box('KDoor_Side_Label', (1.0725, 1.074), (-.08, .06), (1.87, 1.96), SIGN_W, 0)
part('krkw_door_side', old)
# ---- steps, stowed. Rear: three treads, lies between floor and frame [046, 146, 436]. Side: a frame that turns down [208, 290, 358]
old = names(); KX = (.130, .500)
boxes('KStep_Rails', [((x, x + .028), (-2.885, -2.100), (1.050, 1.096)) for x in (KX[0], KX[1] - .028)], GREEN)
for i, y in enumerate((-2.62, -2.37, -2.125)): box(f'KStep_Tread_{i}', (KX[0] + .02, KX[1] - .02), (y - .010, y + .010), (1.030, 1.110), ALU, .003)['size'] = .5
small(bpy.data.objects['KStep_Rails'], 2); part('krkw_step_rear', old)
old = names(); boxes('KSide_Arms', [((1.128, 1.140), (y - .012, y + .012), (.785, 1.100)) for y in (KSY[0] + .012, KSY[1] - .012)], GREEN, 2); box('KSide_Tread', (1.050, 1.140), KSY, (1.078, 1.100), GREEN, .004)['size'] = 2; q = []
for a in (1.075, 1.113): q += [((a, KSY[0] + .044 + i * .046, 1.0785), (0, 0, -1)) for i in range(8)]
studs('KSide_Rims', q, .015, .004, GREEN, 10, .12); studs('KSide_Holes', [((a, c, z - .0038), n) for (a, c, z), n in q], .010, .0004, BLACK, 10, .12); part('krkw_step_side', old)
KP = {f'krkw_{k}_{n.lower()}': (s * (.95 if k == 'carrier' else .70), -1.70, STRETCHER['high'] - .135 if k == 'carrier' else BFLOOR) for s, n in KS for k in ('carrier', 'lying', 'seats')}      # upper carrier with its hinge at the wall; what is there while lying, while seated
KP.update(krkw_floor=(0, 0, BFLOOR), krkw_door_l=(-1.140, -2.915, 1.15), krkw_door_r=(1.140, -2.915, 1.15), krkw_door_side=(1.138, .290, 1.15), krkw_step_rear=(.315, -2.870, 1.073), krkw_step_side=(1.134, -.395, .795))

# ==== the room. fz = height above its floor
old = names(); fz = lambda h: BFLOOR + h; slope = lambda x: 2.455 + (1.060 - abs(x)) / .54 * .297 if abs(x) > .52 else 2.752
boxes('Room_Sill', [((-1.0, 1.0), (-2.852, -2.795), (fz(-.001), fz(.003)))], FRAME_W); boxes('Room_Floor_Strips', [((x - .006, x + .006), (-2.79, .27), (fz(-.001), fz(.002))) for x in (-.37, .37)], ALU, .4)
for s, n in KS:
    boxes('Room_Joints_' + n, [((s * 1.060, s * 1.054), (y - .018, y + .018), (fz(0), 2.45)) for y in ((-2.72, -1.62, -.86, .20) if s < 0 else (-2.72, -1.62, -.62))], CREAM, .5); boxes('Room_Rivets_' + n, [((s * 1.060, s * 1.050), (y - .004, y + .004), (fz(.12 + .16 * i), fz(.128 + .16 * i))) for y in ((-2.72, -1.62, -.86) if s < 0 else (-2.72, -1.62, -.62)) for i in range(8)], ALU, .06)
    boxes('Room_Wall_Rail_' + n, [((s * 1.060, s * 1.046), (-2.78, (-.05, -.56)[s > 0]), (fz(h), fz(h + .030))) for h in (.45, .84)], ALU, .7)
    a, c = Vector((s * 1.055, 2.440)), Vector((s * .90, slope(.90) - .004)); mesh('Room_Band_' + n, [(p.x, y, p.y) for y in (-2.79, .27) for p in (a, c)], [(0, 1, 3, 2)], ALU)['size'] = .8      # grey strip between wall and roof [276]
    # rails under the roof with grab handles and infusion holders [276, 216]
    boxes('Room_Roof_Rail_' + n, [((s * .345, s * .385), (-2.70, .22), (2.738, 2.753))], ALU, .8)
    for i, y in enumerate((-2.30, -1.55, -.80)): tube(f'Room_Grab_{n}{i}', bend([(s * .42, y - .14, 2.750), (s * .42, y - .12, 2.700), (s * .42, y + .12, 2.700), (s * .42, y + .14, 2.750)], .03), .010, BLACK, res=1)['size'] = .3
    for i, y in enumerate((-1.92, -1.12)): box(f'Room_Holder_{n}{i}', (s * .335, s * .395), (y - .035, y + .035), (2.665, 2.740), CREAM, .008); lathe(f'Room_Holder_Knob_{n}{i}', [(.014, 2.655), (.018, 2.650), (.018, 2.635), (.010, 2.630)], (s * .365, y, 0), BLACK, 12, 'z')
for i, y in enumerate((-2.42, -1.24, -.15)): lathe(f'Room_Lamp_{i}', [(.105, 2.752), (.105, 2.740), (.092, 2.728), (.078, 2.724)], (0, y, 0), ALU, 28, 'z', False); lathe(f'Room_Lamp_Glass_{i}', [(.080, 2.728), (.070, 2.716), (.040, 2.708), (.002, 2.706)], (0, y, 0), LAMP, 28, 'z', False)      # ceiling lamps [334]


def stretcher(name, x, z):
    """German field stretcher: two poles with round ends, sagging cloth, pillow, belts. The patient's head lies in front"""
    y0, y1 = -2.735, -.565; w = .245
    for k, a in enumerate((-w, w)):
        tube(f'Room_{name}_Pole_{k}', [(x + a, y0 + .10, z - .012), (x + a, y1 - .10, z - .012)], .0165, DARK, res=1)
        for y, d in ((y0, 1), (y1, -1)): lathe(f'Room_{name}_Grip_{k}{d}', [(.004, y), (.018, y + d * .004), (.021, y + d * .016), (.018, y + d * .03), (.018, y + d * .11), (.012, y + d * .115)], (x + a, 0, z - .012), FRAME_W if d > 0 else BLACK, 14, 'y')
    U = [(-w - .018, -.012), (-w, .006), (-w + .06, -.004), (0, -.016), (w - .06, -.004), (w, .006), (w + .018, -.012)]; v = [(x + a, y, z + h) for y in (y0 + .16, y1 - .16) for a, h in U]; n = len(U); o = mesh(f'Room_{name}_Cloth', v, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], CLOTH); q = o.modifiers.new('t', 'SOLIDIFY'); q.thickness = .006; q.offset = 0
    o = box(f'Room_{name}_Pillow', (x - .17, x + .17), (-.98, -.74), (z - .012, z + .030), CLOTH, .018); boxes(f'Room_{name}_Legs', [((x + a - .012, x + a + .012), (y, y + .03), (z - .075, z - .02)) for a in (-w, w) for y in (-2.36, -.98)] + [((x - w, x + w), (y + .008, y + .022), (z - .040, z - .028)) for y in (-2.36, -.98)], DARK, .3)
    for k, y in enumerate((-2.06, -1.32)):
        for a in (-1, 1): ribbon(f'Room_{name}_Belt_{k}{a}', [(x + a * (w + .020), y, z + .010), (x + a * (w + .030), y, z - .03), (x + a * (w + .034), y + .01, z - .17)], .042, (0, 1, 0), BLACK)['size'] = .2


for s, n in KS:
    x = s * .70; lo, hi = STRETCHER['low'], STRETCHER['high']; stretcher(f'Low_{n}', x, lo); stretcher(f'High_{n}', x, hi)
    # upright rails at the wall, bent tubes at the gangway [212, 276, 334]
    for y in (-2.70, -.68):
        box(f'Room_Post_{n}{y}', (s * .985, s * 1.030), (y - .030, y + .030), (fz(0), fz(.98)), FRAME_W, .006); boxes(f'Room_Post_Slot_{n}{y}', [((s * .984, s * .986), (y - .008, y + .008), (fz(a), fz(a + .20))) for a in (.12, .42, .70)], DARK, .2); boxes(f'Room_Post_Block_{n}{y}', [((s * .965, s * 1.035), (y - .042, y + .042), (fz(a), fz(a + .10))) for a in (.38, .80)], FRAME_W); box(f'Room_Post_Clamp_{n}{y}', (s * .950, s * .985), (y - .024, y + .024), (fz(.42), fz(.47)), BLACK, .004)
        lathe(f'Room_Post_Knob_{n}{y}', [(.010, y - .042), (.014, y - .050), (.014, y - .072), (.006, y - .076)], (s * 1.005, 0, fz(.85)), KORANGE, 12, 'y')
        tube(f'Room_Tube_{n}{y}', bend([(s * .52, y, hi - .115), (s * .455, y, hi - .115), (s * .375, y, fz(.60)), (s * .375, y, fz(.04))], .07), .0185, FRAME_W, res=2); box(f'Room_Tube_Foot_{n}{y}', (s * .345, s * .405), (y - .04, y + .04), (fz(0), fz(.055)), FRAME_W, .006); box(f'Room_Tube_Lock_{n}{y}', (s * .365, s * .385), (y - .055, y - .035), (fz(.05), fz(.10)), KORANGE, .003)
    # carriers: two rails, cross bars, blue handle at the rear, orange releases
    for k, z in (('Low', lo), ('High', hi)):
        for j, (h, a, y0) in enumerate(((-.075, .215, -2.775), (-.135, .265, -2.745))):
            boxes(f'Room_Rails_{k}{j}{n}', [((x + e * a - .014, x + e * a + .014), (y0 + .02, -.66), (z + h - .020, z + h + .020)) for e in (-1, 1)] + [((x - a, x + a), (y - .012, y + .012), (z + h - .012, z + h + .012)) for y in (-2.40, -1.90, -1.40, -.90, -.672)], FRAME_W)
            tube(f'Room_Bar_{k}{j}{n}', [(x - a - .014, y0, z + h), (x + a + .014, y0, z + h)], .019, FRAME_W, res=2); tube(f'Room_Tape_{k}{j}{n}', [(x - .11, y0, z + h), (x + .11, y0, z + h)] if j else [(x - .17, y0, z + h), (x + .17, y0, z + h)], .0198, TAPE, res=2)
        o = box(f'Room_Release_{k}{n}', (-.075, .075), (-.006, .006), (-.010, .010), KORANGE, .004); o.data.transform(Matrix.Translation((x + s * .05, -2.785, z - .105)) @ Matrix.Rotation(s * .35, 4, 'Y'))
        for y in (-2.62, -.80): boxes(f'Room_Rest_{k}{n}{y}', [((x + e * .245 - .022, x + e * .245 + .022), (y - .03, y + .03), (z - .058, z - .028)) for e in (-1, 1)], BLACK, .25)
        boxes(f'Room_Arm_{k}{n}', [((x + s * .25, s * .99), (y - .018, y + .018), (z - .155, z - .115)) for y in (-2.70, -.68)] + ([((s * .375, x - s * .25), (y - .018, y + .018), (z - .155, z - .115)) for y in (-2.70, -.68)] if k == 'Low' else []), FRAME_W)
    # spring links under the lower carrier [276]
    for i, y in enumerate((-2.45, -1.95, -1.45, -.95)):
        for e in (-1, 1): boxes(f'Room_Link_{n}{i}{e}', [((-.006, .006), (-.17, .17), (-.011, .011))], ALU, .3).data.transform(Matrix.Translation((x + e * .16, y, fz(.135))) @ Matrix.Rotation(.50 * (1 if i % 2 else -1), 4, 'X'))
    boxes(f'Room_Base_{n}', [((x + e * .24 - .018, x + e * .24 + .018), (-2.74, -.66), (fz(.020), fz(.055))) for e in (-1, 1)] + [((x - .24, x + .24), (y - .015, y + .015), (fz(.024), fz(.050))) for y in (-2.70, -1.70, -.68)], FRAME_W)
    # folded bench: brown cushions under the upper stretcher, backrests at the wall [220, 334]
    for i, (a, c) in enumerate(((.455, .690), (.705, .945))): soft(box(f'Room_Cushion_{n}{i}', (s * a, s * c), (-2.55, -.86), (hi - .225, hi - .160), VINYL, .02), .022)
    box(f'Room_Backboard_{n}', (s * 1.052, s * 1.036), (-2.58, -.88), (fz(.47), fz(.83)), VINYL, .006)
    for i, y in enumerate((-2.50, -1.93, -1.36)): soft(box(f'Room_Backrest_{n}{i}', (s * 1.036, s * .996), (y, y + .40), (fz(.475), fz(.80)), PAD, .018), .020)
    for i, y in enumerate((-2.42, -2.02, -1.62, -1.22)): box(f'Room_Reel_{n}{i}', (s * 1.055, s * .995), (y - .045, y + .045), (fz(.30), fz(.37)), BLACK, .020); ribbon(f'Room_Reel_Belt_{n}{i}', [(s * 1.01, y, fz(.31)), (s * 1.02, y, fz(.20)), (s * 1.035, y + .01, fz(.13))], .045, (0, 1, 0), BLACK)['size'] = .2; box(f'Room_Reel_Tongue_{n}{i}', (s * 1.040, s * 1.022), (y - .016, y + .036), (fz(.10), fz(.15)), DARK, .004)
# ---- bench for three, set up while the upper carrier is folded up: tray over the lower carrier, cushion, a pad at each end, the bent tubes hang at the roof [276, 298, 334, 340]
for s, n in KS:
    TRAY = fz(.395); q = lambda a, c: (s * a, s * c)
    boxes(f'Room_Bench_Tray_{n}', [(q(.475, .505), (-2.66, -.74), (TRAY, TRAY + .035)), (q(.930, .960), (-2.66, -.74), (TRAY, TRAY + .035)), *((q(.505, .930), (y - .016, y + .016), (TRAY + .003, TRAY + .030)) for y in (-2.64, -2.0, -1.38, -.76))], ALU)
    soft(box(f'Room_Bench_Cushion_{n}', q(.470, .945), (-2.60, -.80), (TRAY + .030, TRAY + .095), VINYL, .02), .022)
    for k, y in enumerate((-2.66, -.74)):
        soft(prism(f'Room_Bench_Pad_{n}{k}', rect(q(.500, .900), (fz(.53), fz(.98)), .07), 'y', y - .022, y + .022, PAD, .01), .018)
        for x in (.56, .84): tube(f'Room_Bench_Rod_{n}{k}{x}', [(s * x, y, TRAY + .01), (s * x, y, fz(.56))], .010, ALU, res=1)
        tube(f'Room_Bench_Leg_{n}{k}', [(s * .490, y * .97 - .03, TRAY + .01), (s * .475, y * .97 - .03, fz(.23))], .009, ALU, res=1)
    for i, y in enumerate((-2.25, -1.70, -1.15)):
        for e in (-1, 1): ribbon(f'Room_Bench_Belt_{n}{i}{e}', [(s * .930, y + e * .20, TRAY + .10), (s * .80, y + e * .20, TRAY + .104), (s * .62, y + e * .16, TRAY + .106)], .045, (0, 1, 0), BLACK)['size'] = .2
    for y in (-2.70, -.68): tube(f'Room_Hung_{n}{y}', bend([(s * .790, y, 2.46), (s * .700, y, 2.62), (s * .560, y, 2.700), (s * .375, y, 2.715)], .05), .0185, FRAME_W, res=2); box(f'Room_Hung_Hook_{n}{y}', q(.355, .395), (y - .03, y + .03), (2.690, 2.742), FRAME_W, .005)
# ---- front wall: cabinet with the switches, the medic's seat on it, facing the patients [272, 274, 298]
box('Room_Cabinet', (-.42, .50), (-.170, .278), (fz(0), fz(.355)), FRAME_W, .010); boxes('Room_Cabinet_Lid', [((-.425, .505), (-.176, .278), (fz(.357), fz(.370)))], FRAME_W); boxes('Room_Cabinet_Gaps', [((x, x + .003), (-.1712, -.169), (fz(.03), fz(.35))) for x in (-.14, .20)], BLACK, .3); box('Room_Panel', (.500, .506), (-.150, .010), (fz(.05), fz(.33)), CREAM, .003)
for i, (h, m) in enumerate(((.285, BLACK), (.235, REDX), (.180, BLACK), (.125, BLACK))): lathe(f'Room_Switch_{i}', [(.017, .506), (.017, .512), (.011, .514), (.010, .526)], (0, -.07, fz(h)), m, 14)
boxes('Room_Cabinet_Locks', [((x, x + .05), (-.186, -.170), (fz(.30), fz(.335))) for x in (-.27, .02, .34)], ALU, .1); box('Room_Cabinet_Label', (.505, .5065), (.05, .20), (fz(.27), fz(.31)), SIGN_W, 0)
KSEAT = fz(.370); box('Room_Seat_Plate', (-.20, .20), (-.13, .25), (KSEAT, KSEAT + .022), DARK, .004); soft(loft('Room_Seat_Cushion', 0, [(KSEAT + .020, .215, -.225, .235), (KSEAT + .060, .235, -.245, .240), (KSEAT + .105, .225, -.235, .235)], PAD), .025)
soft(loft('Room_Seat_Back', 0, [(KSEAT + .115, .215, .150, .225), (KSEAT + .30, .225, .160, .240), (KSEAT + .56, .215, .185, .262), (KSEAT + .60, .190, .195, .262)], PAD), .025); soft(loft('Room_Seat_Head', 0, [(KSEAT + .665, .100, .185, .255), (KSEAT + .74, .125, .180, .262), (KSEAT + .83, .105, .190, .262)], PAD), .022)
for x in (-.06, .06): tube(f'Room_Seat_Rod_{x}', [(x, .225, KSEAT + .57), (x, .225, KSEAT + .69)], .007, ALU, res=1)
for s in (-1, 1): ribbon(f'Room_Seat_Belt_{s}', [(s * .235, .16, KSEAT + .03), (s * .245, .02, KSEAT + .10), (s * .243, -.10, KSEAT + .06), (s * .24, -.13, KSEAT - .05)], .045, (0, .3, 1), BLACK)['size'] = .25
box('Room_Seat_Buckle', (.225, .260), (.10, .15), (KSEAT + .03, KSEAT + .12), BLACK, .006)
box('Room_Locker_L', (-1.055, -.425), (-.02, .278), (fz(0), fz(.355)), CREAM, .008); boxes('Room_Locker_L_Lid', [((-1.057, -.425), (-.026, .278), (fz(.357), fz(.370)))], CREAM)
# cases on the locker, extinguisher, cupboard, shelf, nets [220, 274, 268, 298]
def case(name, x, y, z, m): box(name, x, y, z, m, .012); h = z[1] - z[0]; boxes(name + '_Bands', [((x[0] - .003, x[1] + .003), (y[0] - .003, y[1] + .003), (z[0] + h * .66, z[0] + h * .70))], DARK, .3); boxes(name + '_Locks', [((x[0] + (x[1] - x[0]) * a - .02, x[0] + (x[1] - x[0]) * a + .02), (y[0] - .012, y[0]), (z[0] + h * .56, z[0] + h * .78)) for a in (.22, .78)], ALU, .11)
case('Room_Case_1', (-1.03, -.47), (.015, .270), (fz(.372), fz(.560)), GREEN); case('Room_Case_2', (-1.02, -.50), (.025, .270), (fz(.562), fz(.735)), GREEN)
lathe('Room_Extinguisher', [(.010, 0), (.052, .004), (.058, .020), (.058, .30), (.045, .345), (.020, .360), (.020, .385)], (.345, .205, fz(.372)), REDX, 24, 'z'); box('Room_Extinguisher_Valve', (.320, .370), (.12, .235), (fz(.755), fz(.790)), BLACK, .008); boxes('Room_Extinguisher_Strap', [((.284, .406), (.144, .275), (fz(h), fz(h + .022))) for h in (.46, .64)], DARK, .2); tube('Room_Extinguisher_Hose', bend([(.345, .13, fz(.77)), (.345, .085, fz(.74)), (.345, .115, fz(.50))], .04), .009, BLACK, res=1); box('Room_Extinguisher_Label', (.315, .375), (.1455, .160), (fz(.52), fz(.62)), SIGN_W, 0)
box('Room_Cupboard', (-1.055, -.62), (.020, .278), (fz(.80), 2.440), CREAM, .012); boxes('Room_Cupboard_Gap', [((-.839, -.836), (.0185, .021), (fz(.82), 2.42)), ], BLACK, .3); boxes('Room_Cupboard_Knobs', [((x, x + .02), (.005, .020), (fz(.98), fz(1.04))) for x in (-.875, -.822)], ALU, .1)
boxes('Room_Shelf', [((.640, 1.055), (.262, .278), (fz(.62), 2.440)), ((.640, .652), (.10, .278), (fz(.62), 2.440)), *(((.640, 1.055), (.10, .278), (fz(h), fz(h + .012))) for h in (.62, .86, 1.06)), *(((.640, 1.055), (.10, .108), (fz(h + .012), fz(h + .055))) for h in (.62, .86, 1.06))], FRAME_W)
for i, (x, w, h0, h1, m) in enumerate(((.67, .14, .634, .76, CLOTH), (.82, .10, .634, .80, SIGN_W), (.94, .09, .634, .74, GREEN), (.67, .20, .874, .99, SIGN_W), (.89, .13, .874, .97, CLOTH), (.68, .30, 1.074, 1.17, BLANKET))): soft(box(f'Room_Store_{i}', (x, x + w), (.13, .255), (fz(h0), fz(h1)), m, .01), .012)
for s, x in ((-1, -.52), (1, .22)):
    tube(f'Room_Net_Rim_{s}', [(a, .232, z) for a, z in rect((x, x + .30), (2.40, 2.56), .01)], .004, BLACK, True, 0); soft(box(f'Room_Net_Load_{s}', (x + .03, x + .27), (.240, .275), (2.405, 2.49), BLANKET if s < 0 else CLOTH, .01), .014)
part('krkw', old)
for o in col.objects:      # what moves or changes with the seating
    for s, n in KS:
        if re.match(rf'Room_(Rails|Bar|Tape)_High\d{n}$|Room_(Release_High|Arm_High){"_"}?{n}$|Room_Rest_High{n}|Room_Cushion_{n}', o.name): o['part'] = 'krkw_carrier_' + n.lower()
        elif re.match(rf'Room_High_{n}_|Room_Tube_{n}', o.name): o['part'] = 'krkw_lying_' + n.lower()
        elif re.match(rf'Room_(Bench_\w+|Hung|Hung_Hook)_{n}', o.name): o['part'] = 'krkw_seats_' + n.lower()
        elif re.match(rf'Room_(Low|Tube_Foot|Tube_Lock|Link|Base|Backboard|Backrest|Reel|Reel_Belt|Reel_Tongue|Post|Post_\w+)_{n}|Room_(Rails|Bar|Tape)_Low\d{n}$|Room_(Release|Arm|Rest)_Low{n}', o.name) and s > 0: o['part'] = 'krkw_kit'
    if re.match(r'Room_(Cabinet|Panel|Switch|Seat|Locker|Case|Extinguisher|Cupboard|Shelf|Store|Net)', o.name): o['part'] = 'krkw_kit'      # what the BAT has otherwise: right side and front wall
KP['krkw_kit'] = (0, 0, BFLOOR)
