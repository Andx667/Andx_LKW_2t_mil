"""Flatbed (Pritsche) of the Unimog, run by build_unimog.py with its functions and measures. Sizes from measure_flatbed.py, details after refs/ulrich_flatbed, numbers in brackets.
The empty truck of the photos stands higher at the rear than the model: heights are taken from the bed's lower edge, not from the ground.
Parts: flatbed = floor, frame, front wall, corner posts, boxes below; flatbed_board_l/r = side boards with their rails, turn about their lower edge [151]; flatbed_gate; flatbed_bows; flatbed_seats = eight seats back to back [397-423]."""
BL, BR = (-2.815, .335), 1.100      # rear and front end, half the width
Z0, ZS, ZF, ZT = 1.150, 1.226, 1.236, 1.715      # lower edge, seam below the boards, floor, top of the boards
TH = .034      # thickness of the boards
FLOORB = mat('Bed_Floor', (.075, .055, .042), .85); FOAM = mat('Seat_Foam', (.040, .041, .043), .85); STRAP = mat('Strap_Olive', (.105, .110, .070), .9); LABEL = mat('Label_White', (.70, .70, .68), .5); REFLECT = mat('Reflector_Orange', (.62, .20, .02), .4)
KSL = ((-1, 'L'), (1, 'R'))


GROOVES = (1.303, 1.357, 1.430, 1.495, 1.562, 1.645)      # six narrow grooves between flush plates; above and below them a plain band [311, 677 straightened]


def ribs(z0, z1, deep=.011):
    """outline of a pressed board (depth, height), the same on both faces: every groove has a steep upper and a sloping lower edge"""
    f = [(0, z0)]
    for z in GROOVES: f += [(0, z - .015), (-deep, z - .003), (-deep, z + .008), (-.001, z + .011)]
    f += [(0, z1 - .006), (-.006, z1)]; return f + [(-TH - d, z) for d, z in reversed(f)]


def board(name, axis, at, k, lo, hi):
    """at = outer face, k = direction to the outside; axis = the one it runs along"""
    o = prism(name, [(at + k * d, z) for d, z in ribs(ZS + .004, ZT)], axis, lo, hi, GREEN); q = o.modifiers.new('Bevel', 'BEVEL'); q.width = .0025; q.segments = 2; q.limit_method = 'ANGLE'; q.angle_limit = math.radians(25); return o


def channel(name, a, b, w, d, out, m=GREEN, t=.005):
    """C profile along y or z from a to b: w = height of the web, d = depth, out = side the hollow faces [417]"""
    a, b = Vector(a), Vector(b); along = (b - a).normalized(); o = Vector(out); u = along.cross(o); v, f = [], []
    S = [(-w / 2, 0), (w / 2, 0), (w / 2, d), (w / 2 - t, d), (w / 2 - t, t), (-w / 2 + t, t), (-w / 2 + t, d), (-w / 2, d)]
    for p in (a, b): v += [p + u * i + o * j for i, j in S]
    n = len(S); return mesh(name, v, [(0, 1, 2, 3, 4, 5, 6, 7), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], m)


def chain(name, a, b, sag, n=9):
    a, b = Vector(a), Vector(b); q = []
    for i in range(n):
        t = (i + .5) / n; p = a.lerp(b, t) - Vector((0, 0, sag * 4 * t * (1 - t))); e = Vector((0, 0, 1)) if i % 2 else (b - a).normalized().cross(Vector((0, 0, 1))) if (b - a).xy.length > .01 else Vector((1, 0, 0)); g = ((b - a) / n + Vector((0, 0, -sag * 4 * (1 - 2 * t) / n))) * .62; q += [(p - g + e * .005, p + g + e * .005), (p - g - e * .005, p + g - e * .005)]
    v, f = [], []
    for c, d in q:
        t = (d - c).normalized(); s1 = t.orthogonal().normalized() * .0022; s2 = t.cross(s1); k = len(v); v += [p + w for p in (c, d) for w in (s1, s2, -s1, -s2)]; f += [(k + i, k + (i + 1) % 4, k + 4 + (i + 1) % 4, k + 4 + i) for i in range(4)]
    return small(mesh(name, v, f, DARK), .11)


old = names()
# ---- frame around the floor, floor plates with a lengthwise seam and sunk lashing points [645, 151]
b = prism('Bed_Frame', [(-BR, Z0), (BR, Z0), (BR, ZS), (-BR, ZS)], 'y', *BL, GREEN, .004); cut(b, box('t', (-BR + .045, BR - .045), (BL[0] + .045, BL[1] - .045), (1.0, 1.4), bevel=0), 'DIFFERENCE')
box('Bed_Plate_Edge', (-BR + .010, BR - .010), (BL[0] + .010, BL[1] - .010), (ZF - .028, ZF - .003), GREEN, .002)
for i, (a, c) in enumerate(((-1.052, -.004), (.004, 1.052))): box(f'Bed_Floor_{i}', (a, c), (BL[0] + .045, BL[1] - .045), (ZF - .020, ZF), FLOORB, .003)
RINGS = [(s * x, y) for s in (-1, 1) for x, y in ((.96, -2.52), (.96, -1.74), (.96, -.62), (.96, .06), (.36, -2.24), (.36, .10))]
boxes('Bed_Lash_Plates', [((x - .058, x + .058), (y - .038, y + .038), (ZF - .001, ZF + .003)) for x, y in RINGS], GREEN, .25); boxes('Bed_Lash_Holes', [((x - .034, x + .034), (y - .017, y + .017), (ZF + .0025, ZF + .0034)) for x, y in RINGS], BLACK, .2); boxes('Bed_Lash_Bars', [((x - .040, x + .040), (y - .005, y + .005), (ZF + .003, ZF + .010)) for x, y in RINGS], DARK, .15)
studs('Bed_Floor_Screws', [((s * x, y, ZF), (0, 0, 1)) for s in (-1, 1) for x in (.05, .52, 1.02) for y in [BL[0] + .12 + .324 * i for i in range(10)]], .009, .0015, ALU, 10, .11)
for s, n in KSL: studs(f'Bed_Frame_Rivets_{n}', [((s * BR, y, Z0 + .020), (s, 0, 0)) for y in [BL[0] + .10 + .1475 * i for i in range(21)]], .007, .004, GREEN, 8, .11)
studs('Bed_Frame_Rivets_Rear', [((x, BL[0], Z0 + .020), (0, -1, 0)) for x in [-1.0 + .1428 * i for i in range(15)]], .007, .004, GREEN, 8, .11)
# below: two long beams on the truck's frame, cross bearers, mountings with springs [677, 295]
boxes('Bed_Beams', [((s * .335, s * .405), (-2.79, .30), (1.022, 1.084)) for s in (-1, 1)], GREEN); boxes('Bed_Bearers', [((-1.055, 1.055), (y - .028, y + .028), (1.084, ZF - .028)) for y in (-2.60, -2.10, -1.62, -1.14, -.62, -.12, .24)], GREEN); boxes('Bed_Under', [((-1.055, 1.055), (BL[0] + .045, BL[1] - .045), (ZF - .029, ZF - .0275))], GREEN)
for s, n in KSL:
    for i, y in enumerate((-2.42, -1.38, -.36)): prism(f'Bed_Mount_{n}{i}', fillet([(y - .055, .90), (y + .055, .90), (y + .075, 1.08), (y - .075, 1.08)], .02), 'x', s * .412, s * .424, DARK, .003); studs(f'Bed_Mount_Bolts_{n}{i}', [((s * .424, y + a, z), (s, 0, 0)) for a in (-.032, .032) for z in (.935, 1.045)], .012, .010)
# ---- front wall: fixed, with the label and the socket of the lamp [421, 145]
board('Bed_Front', 'x', BL[1], 1, -1.058, 1.058); IN = BL[1] - TH
box('Bed_Label', (.15, .41), (IN - .0012, IN + .001), (1.628, 1.690), LABEL, 0); boxes('Bed_Label_Print', [((.160, .160 + w), (IN - .0016, IN - .0010), (z, z + .0035)) for z, w in ((1.678, .19), (1.669, .235), (1.660, .13), (1.651, .225), (1.642, .20), (1.634, .15))], DARK, .11)
box('Bed_Socket_Plate', (.300, .360), (IN - .006, IN), (1.690, 1.800), BLACK, .003); box('Bed_Socket_Case', (.302, .358), (IN - .044, IN - .006), (1.735, 1.812), BLACK, .006); tube('Bed_Socket_Lever', [(.330, IN - .025, 1.812), (.330, IN - .025, 1.848)], .006, BLACK, res=1); lathe('Bed_Socket', [(.015, .358), (.015, .378), (.020, .380), (.020, .412), (.015, .416), (.012, .446)], (0, IN - .026, 1.768), DARK, 16)['size'] = .12; chain('Bed_Socket_Chain', (.395, IN - .03, 1.752), (.385, IN - .006, 1.655), 0, 7)
# ---- corner posts. The rear ones hold boards and gate with a toggle and its chain [409, 413, 403]
for s, n in KSL:
    prism(f'Bed_Post_R_{n}', fillet([(s * 1.062, BL[0]), (s * BR, BL[0]), (s * BR, BL[0] + .052), (s * 1.062, BL[0] + .052)], .005, 2), 'z_', ZS, ZT + .010, GREEN); prism(f'Bed_Post_F_{n}', fillet([(s * 1.060, BL[1]), (s * BR, BL[1]), (s * BR, BL[1] - .046), (s * 1.060, BL[1] - .046)], .005, 2), 'z_', ZS, ZT + .010, GREEN)
    for t, y, d in (('R', BL[0], -1), ('F', BL[1], 1)):
        lathe(f'Bed_Bow_Socket_{t}{n}', [(.0215, ZF), (.027, ZF), (.027, ZF + .16), (.0215, ZF + .16)], (s * 1.034, y - d * .066, 0), GREEN, 20, 'z', False)
        yo = y - d * .026; prism(f'Bed_Toggle_{t}{n}', fillet([(yo - .030, ZT - .012), (yo + .030, ZT - .012), (yo + .042, ZT - .034), (yo + .014, ZT - .042), (yo + .010, ZT - .105), (yo - .010, ZT - .105), (yo - .014, ZT - .042), (yo - .042, ZT - .034)], .008, 2), 'x', s * (BR + .003), s * (BR + .021), GREEN, .003)['size'] = .3
        lathe(f'Bed_Toggle_Pin_{t}{n}', [(.010, s * (BR - .002)), (.010, s * (BR + .026)), (.015, s * (BR + .027)), (.015, s * (BR + .034))], (0, yo, ZT - .030), DARK, 14)['size'] = .12; chain(f'Bed_Toggle_Chain_{t}{n}', (s * (BR + .024), yo, ZT - .040), (s * (BR + .006), yo + d * .012, ZT - .20), .0, 11)


def latch(name, M):
    """toggle on the seam: plate on the frame, two arms, oval lever across [311, 413]. M: x along the edge, y up, z out"""
    a = [box(name + '_Plate', (-.052, .052), (-.066, -.006), (0, .007), GREEN, .003), boxes(name + '_Arms', [((e * .030 - .007, e * .030 + .007), (-.046, .034), (.006, .026)) for e in (-1, 1)], GREEN), prism(name + '_Lever', fillet([(-.095, -.034), (.095, -.034), (.095, -.004), (-.095, -.004)], .0148, 4), 'z_', .024, .040, GREEN, .005), box(name + '_Hook', (-.020, .020), (.004, .056), (.002, .020), GREEN, .004)]
    for o in a: o.matrix_world = M; small(o, .25)
    q = studs(name + '_Bolts', [((e * .040, -.052, .007), (0, 0, 1)) for e in (-1, 1)], .008, .005, DARK, 6, .11); q.matrix_world = M


frameL = lambda s, y, z, x=BR: Matrix(((0, 0, s, s * x), (1, 0, 0, y), (0, 1, 0, z), (0, 0, 0, 1))); frameR = lambda x, z, y=BL[0]: Matrix(((1, 0, 0, x), (0, 0, -1, y), (0, 1, 0, z), (0, 0, 0, 1)))
for s, n in KSL:
    for i, y in enumerate((-2.60, -1.28, .13)): latch(f'Bed_Latch_{n}{i}', frameL(s, y, ZS)); chain(f'Bed_Latch_Chain_{n}{i}', (s * (BR + .012), y - .05, Z0 + .012), (s * (BR + .020), y + .06, ZS - .025), .045, 9)
for s, n in KSL: latch(f'Bed_Latch_Rear_{n}', frameR(s * .65, ZS)); chain(f'Bed_Latch_Chain_Rear_{n}', (s * .60, BL[0] - .012, Z0 + .012), (s * .71, BL[0] - .020, ZS - .025), .045, 9)
boxes('Bed_Stops', [((s * .476 - .022, s * .476 + .022), (BL[0] - .014, BL[0] + .010), (1.075, ZS - .012)) for s in (-1, 1)], GREEN, .3)
# ---- below the bed: cabinet behind the spare wheel, box at the rear on both sides, rack on the right [293, 677, 311, 423]
def chest(name, s, y, z, x0, doors=1):
    box(name, (s * x0, s * 1.062), y, z, GREEN, .008); w = (y[1] - y[0]) / doors
    for i in range(doors):
        a, c = y[0] + i * w + .008, y[0] + (i + 1) * w - .008; prism(f'{name}_Door_{i}', rect((a, c), (z[0] + .012, z[1] - .012), .012), 'x', s * 1.060, s * 1.072, GREEN, .003); prism(f'{name}_Field_{i}', rect((a + .035, c - .035), (z[0] + .045, z[1] - .045), .02), 'x', s * 1.0715, s * 1.0765, GREEN, .003)['size'] = .3
        lathe(f'{name}_Lock_{i}', [(.017, s * 1.072), (.017, s * 1.079), (.011, s * 1.081), (.011, s * 1.088)], (0, c - .022, (z[0] + z[1]) / 2), DARK, 16)['size'] = .1; box(f'{name}_Wing_{i}', (s * 1.086, s * 1.092), (c - .038, c - .006), ((z[0] + z[1]) / 2 - .005, (z[0] + z[1]) / 2 + .005), DARK, .002)['size'] = .1
        boxes(f'{name}_Hinges_{i}', [((s * 1.066, s * 1.080), (a - .004, a + .010), (h - .022, h + .022)) for h in (z[0] + .055, z[1] - .055)], DARK, .11)
    boxes(name + '_Hangers', [((s * (x0 + .03), s * (x0 + .07)), (q - .02, q + .02), (z[1] - .01, Z0 + .01)) for q in (y[0] + .06, y[1] - .06)] + [((s * .98, s * 1.02), (q - .02, q + .02), (z[1] - .01, Z0 + .01)) for q in (y[0] + .06, y[1] - .06)], GREEN, .3)


chest('Bed_Cabinet', -1, (-.915, -.320), (.800, 1.128), .80, 2); chest('Bed_Box_L', -1, (-2.700, -2.330), (.962, 1.134), .72); chest('Bed_Box_R', 1, (-2.700, -2.330), (.962, 1.134), .72)
box('Bed_Sign_Fire', (1.0765, 1.0780), (-2.565, -2.465), (.998, 1.098), RED, 0)['size'] = .3; boxes('Bed_Sign_Fire_Picture', [((1.0780, 1.0786), (-2.530, -2.502), (1.010, 1.066)), ((1.0780, 1.0786), (-2.522, -2.510), (1.066, 1.078)), ((1.0780, 1.0786), (-2.510, -2.484), (1.072, 1.078)), ((1.0780, 1.0786), (-2.490, -2.484), (1.030, 1.072))], LABEL, .15)
tube('Bed_Rack', bend([(1.02, -.700, 1.13), (1.02, -.700, .860), (1.02, -.945, .860), (1.02, -.945, 1.13)], .03), .009, GREEN, res=1); tube('Bed_Rack_2', bend([(.76, -.700, 1.13), (.76, -.700, .860), (.76, -.945, .860), (.76, -.945, 1.13)], .03), .009, GREEN, res=1)
boxes('Bed_Rack_Bars', [((.755, 1.030), (y - .013, y + .013), (.846, .852)) for y in (-.720, -.822, -.925)] + [((1.016, 1.024), (-.955, -.690), (z, z + .024)) for z in (.930, 1.030)], GREEN, .5)
part('flatbed', old)

# ==== side boards. pocket(): cast stake pocket; hook(): rope hook [413, 423, 403]
def pocket(name, M, k):
    """cast hood, bevelled on the side k, with a lug on the other [311]"""
    a = prism(name, [(k * x, y) for x, y in fillet([(-.060, -.048), (.056, -.048), (.060, -.030), (.060, .010), (.018, .060), (-.050, .060), (-.060, .048)], .008, 2)], 'z_', 0, .030, GREEN, .006); b = box(name + '_Lug', tuple(sorted((-k * .084, -k * .052))), (-.042, -.012), (0, .020), GREEN, .005); c = box(name + '_Lip', tuple(sorted((-k * .056, k * .054))), (-.056, -.044), (0, .024), GREEN, .003)
    for o in (a, b, c): o.matrix_world = M; small(o, .2)


def hooks(name, Ms):
    v, f = [], []
    for M in Ms:
        P = bend([(0, .018, .002), (0, .018, .016), (0, -.024, .018), (0, -.024, .034), (0, -.002, .036)], .008, 3)
        for i, p in enumerate(P):
            t = (Vector(P[min(i + 1, len(P) - 1)]) - Vector(P[max(i - 1, 0)])).normalized(); e = Vector((1, 0, 0)); g = t.cross(e); k = len(v); v += [M @ (Vector(p) + (e * math.cos(a) + g * math.sin(a)) * .0042) for a in (math.pi * j / 3 for j in range(6))]
            if i: f += [(k - 6 + j, k - 6 + (j + 1) % 6, k + (j + 1) % 6, k + j) for j in range(6)]
        f.append(tuple(range(len(v) - 6, len(v))))
    small(mesh(name, v, f, DARK), .12); small(mesh(name + '_Plates', [M @ Vector((x, y, z)) for M in Ms for z in (0, .003) for x, y in ((-.010, .004), (.010, .004), (.010, .034), (-.010, .034))], [tuple(8 * i + q for q in g) for i in range(len(Ms)) for g in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))], GREEN), .12)


YB = (BL[0] + .054, BL[1] - .048); RAIL = (1.872, 2.092); XR = 1.074      # ends of the board; heights of the two rails
for s, n in KSL:
    old = names(); t = f'Board_{n}'; board(t, 'y', s * BR, s, *YB)
    boxes(t + '_Ends', [((s * (BR - TH - .001), s * (BR + .001)), y, (ZS + .004, ZT - .004)) for y in ((YB[0], YB[0] + .052), (YB[1] - .052, YB[1]))], GREEN)
    for i, (y, k) in enumerate(((-2.615, 1), (-1.440, -1), (-1.150, 1), (.120, -1))): pocket(f'{t}_Pocket_{i}', frameL(s, y, 1.337), k)
    boxes(t + '_Pads', [((s * (BR - .004), s * (BR + .005)), (y - .034, y + .034), (1.272, 1.326)) for y in (-.520, -2.030)], GREEN, .2)
    hooks(t + '_Hooks', [frameL(s, .08 - .38 * i, 1.440) for i in range(8)])
    studs(t + '_Rivets', [((s * (BR + .001), y, z), (s, 0, 0)) for y in (YB[0] + .026, YB[1] - .026) for z in [ZS + .05 + .085 * i for i in range(5)]], .006, .003, GREEN, 8, .11)
    # rail: two C profiles, end posts, a pair in the middle, feet on the board [403, 417]
    for h, w in ((RAIL[1], .056), (RAIL[0], .046)):
        for j, (a, c) in enumerate(((YB[0] - .020, -1.345), (-1.215, YB[1] + .018))): channel(f'{t}_Rail_{j}{h}', (s * XR, a, h), (s * XR, c, h), w, .026, (s, 0, 0))
    for j, y in enumerate((YB[0], -1.330, -1.230, YB[1])):
        channel(f'{t}_Post_{j}', (s * (XR - .003), y, ZT - .001), (s * (XR - .003), y, RAIL[1] + .024), .046, .026, (s, 0, 0)); box(f'{t}_Foot_{j}', (s * (BR + .0005), s * (BR + .006)), (y - .036, y + .036), (ZT - .058, ZT + .002), GREEN, .002)['size'] = .3; boxes(f'{t}_Foot_Top_{j}', [((s * (BR - TH - .004), s * (BR + .006)), (y - .036, y + .036), (ZT, ZT + .005))], GREEN, .3)
        studs(f'{t}_Foot_Bolts_{j}', [((s * (BR + .006), y + e * .022, ZT - .040), (s, 0, 0)) for e in (-1, 1)], .006, .003, GREEN, 8, .11)
    box(f'{t}_Rail_Joint', (s * (XR - .008), s * XR), (-1.375, -1.185), (RAIL[1] - .024, RAIL[1] + .024), GREEN, .002)['size'] = .3; boxes(f'{t}_Rail_Tape', [((s * (XR + .0005), s * (XR + .0065)), (-1.700, -1.560), (RAIL[1] - .014, RAIL[1] + .014))], LABEL, .3)
    part('flatbed_board_' + n.lower(), old)
# ==== gate with grab rails, steps and reflectors [295, 409, 413, 153]
old = names(); XG = (-1.058, 1.058); board('Gate', 'x', BL[0], -1, *XG); boxes('Gate_Ends', [(x, (BL[0] - .001, BL[0] + TH + .001), (ZS + .004, ZT - .004)) for x in ((XG[0], XG[0] + .046), (XG[1] - .046, XG[1]))], GREEN)
hooks('Gate_Hooks', [frameR(x, 1.440) for x in (-.76, -.38, 0, .38, .76)]); studs('Gate_Rivets', [((x, BL[0] - .001, z), (0, -1, 0)) for x in (XG[0] + .023, XG[1] - .023) for z in [ZS + .05 + .085 * i for i in range(5)]], .006, .003, GREEN, 8, .11)
for s, n in KSL:
    tube(f'Gate_Grab_{n}', bend([(s * .575, BL[0] + .017, ZT - .02), (s * .575, BL[0] + .017, ZT + .185), (s * .835, BL[0] + .017, ZT + .185), (s * .835, BL[0] + .017, ZT - .02)], .06), .0145, GREEN, res=2); boxes(f'Gate_Grab_Grip_{n}', [((s * .640, s * .770), (BL[0] + .001, BL[0] + .033), (ZT + .196, ZT + .203))], GREEN, .2)
    box(f'Gate_Step_{n}', (s * .476 - .030, s * .476 + .030), (BL[0] - .038, BL[0]), (1.310, 1.358), GREEN, .005)['size'] = .3; boxes(f'Gate_Step_Strap_{n}', [((s * .476 - .038, s * .476 + .038), (BL[0] - .006, BL[0] + .012), (1.262, 1.398))], GREEN, .3)
    boxes(f'Gate_Tread_{n}', [((s * .205 - .092, s * .205 + .092), (BL[0] - .013, BL[0]), (z - .006, z + .006)) for z in (1.394, 1.529)], GREEN, .25); boxes(f'Gate_Reflector_{n}', [((s * .60, s * .83), (BL[0] + TH - .0005, BL[0] + TH + .0015), (ZT - .070, ZT - .028))], REFLECT, .4)
part('flatbed_gate', old)
# ==== bows: two hoops, five poles, cross rails at the front [295, 677, 421, 145]
old = names(); HOOP = lambda y: bend([(-1.034, y, ZF + .01), (-1.034, y, 2.340), (-.985, y, 2.565), (0, y, 2.680), (.985, y, 2.565), (1.034, y, 2.340), (1.034, y, ZF + .01)], .10, 6); YH = (BL[0] + .066, BL[1] - .066); arcz = lambda x: 2.680 - .1168 * abs(x)
for i, y in enumerate(YH): tube(f'Bow_{i}', HOOP(y), .0200, GREEN, res=3)
for i, (x, z) in enumerate(((0, 2.672), (-.52, arcz(.52) - .010), (.52, arcz(.52) - .010), (-.965, 2.535), (.965, 2.535))):
    tube(f'Bow_Pole_{i}', [(x, YH[0], z), (x, YH[1], z)], .0145, GREEN, res=2)
    for j, y in enumerate(YH): d = 1 if j == 0 else -1; lathe(f'Bow_Clamp_{i}{j}', [(.015, y), (.021, y + d * .010), (.021, y + d * .058), (.015, y + d * .062)], (x, 0, z), GREEN, 16, 'y')['size'] = .3
for k, z in enumerate((1.90, 2.09)): box(f'Bow_Front_Rail_{k}', (-1.020, 1.020), (YH[1] - .034, YH[1] - .020), (z - .022, z + .022), GREEN, .003)
part('flatbed_bows', old)
# ==== seats: two frames, each with two seats to either side; pads of foam with a skin, belts over both shoulders [397, 403, 409, 413, 417]
old = names(); SEATY = ((-.30, -.80), (-1.42, -1.92)); SH = ZF + .430      # places along the bed; top of the cushion
def bar(p, q, w=.040, up=(0, 1, 0)):
    """square tube between two points"""
    p, q = Vector(p), Vector(q); t = (q - p).normalized(); a = Vector(up); a = (a - t * a.dot(t)).normalized() * w / 2; c = t.cross(a); return [r + e * a + g * c for r in (p, q) for e, g in ((1, 1), (1, -1), (-1, -1), (-1, 1))]


def bars(name, B, m=GREEN, s=None):
    v, f = [], []
    for b in B: k = len(v); v += b; f += [tuple(k + i for i in q) for q in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
    o = mesh(name, v, f, m, .003); return small(o, s) if s else o


def padded(name, M, rows, m, r=.022):
    """body from outlines: rows of (height, [(across, depth), ...]), rounded"""
    n = len(rows[0][1]); v = [M @ Vector((a, d, z)) for z, P in rows for a, d in P]; k = len(rows)
    o = mesh(name, v, [tuple(range(n)), tuple(range(n * (k - 1), n * k))] + [(n * i + j, n * i + (j + 1) % n, n * i + n + (j + 1) % n, n * i + n + j) for i in range(k - 1) for j in range(n)], m, r); q = o.modifiers['Bevel']; q.segments = 3; q.angle_limit = math.radians(25); return o


for g, ys in enumerate(SEATY):
    e0, e1 = min(ys) - .235, max(ys) + .235; mid_ = sum(ys) / 2; B = []; T0 = SH - .072      # upper edge of the frame
    for y in (e0, e1):
        B += [bar((-.455, y, ZF + .045), (.455, y, ZF + .045), .050), bar((0, y, ZF + .06), (0, y, ZF + 1.27), .040)]
        for s in (-1, 1): B += [bar((s * .400, y, ZF + .06), (s * .400, y, T0 - .035), .044), bar((s * .085, y, T0 - .018), (s * .560, y, T0 - .018), .036), bar((s * .375, y, ZF + .075), (s * .018, y, ZF + .47), .036)]
    B += [bar((s * x, e0, z), (s * x, e1, z), w, (0, 0, 1)) for s in (-1, 1) for x, z, w in ((.430, ZF + .045, .046), (.150, T0 - .018, .034), (.510, T0 - .018, .034))] + [bar((0, e0, ZF + h), (0, e1, ZF + h), .036, (0, 0, 1)) for h in (.60, 1.02)]; bars(f'BSeat_Frame_{g}', B)
    studs(f'BSeat_Bolts_{g}', [((s * x, y + d * .0205, z), (0, d, 0)) for y, d in ((e0, -1), (e1, 1)) for s in (-1, 1) for x, z in ((.022, ZF + .44), (.40, T0 - .06), (.36, ZF + .10))], .011, .008, DARK, 6, .11)
    for s in (-1, 1):
        for y in (e0 + .10, e1 - .10): k = f'{g}{s}{y:.2f}'; tube(f'BSeat_Screw_{k}', [(s * .430, y, ZF + .004), (s * .430, y, ZF + .150)], .008, ALU, res=1)['size'] = .2; lathe(f'BSeat_Foot_{k}', [(.034, ZF), (.034, ZF + .006), (.014, ZF + .012)], (s * .430, y, 0), ALU, 16, 'z')['size'] = .15; lathe(f'BSeat_Nut_{k}', [(.016, ZF + .072), (.016, ZF + .086)], (s * .430, y, 0), ALU, 6, 'z')['size'] = .11
        for y in ys:
            k = f'{g}{y:.2f}{"R" if s > 0 else "L"}'; M = Matrix(((0, s, 0, 0), (-s, 0, 0, y), (0, 0, 1, 0), (0, 0, 0, 1)))      # across the seat, away from the middle, up
            # cushion: high sides that step down in front of the back [397]
            padded(f'BSeat_Cushion_{k}', M, [(T0, [(-.200, .110), (.200, .110), (.200, .560), (-.200, .560)]), (T0 + .020, [(-.222, .100), (.222, .100), (.222, .585), (-.222, .585)]), (SH - .012, [(-.222, .100), (.222, .100), (.218, .580), (-.218, .580)]), (SH, [(-.212, .105), (.212, .105), (.205, .555), (-.205, .555)])], FOAM, .014)
            for e in (-1, 1): padded(f'BSeat_Side_{k}{e}', M, [(SH - .030, [(e * .150, .225), (e * .224, .225), (e * .224, .565), (e * .165, .565)]), (SH + .014, [(e * .160, .245), (e * .222, .240), (e * .222, .545), (e * .172, .540)]), (SH + .036, [(e * .176, .275), (e * .216, .270), (e * .216, .500), (e * .182, .495)])], FOAM, .016)
            # back: slab that leans a little, wings at the height of the ribs, narrower above
            lean_ = lambda h: .125 - h * .075; back_ = lambda h, w, t: (SH + h, [(-w, lean_(h) - .055), (w, lean_(h) - .055), (w, lean_(h) + t), (-w, lean_(h) + t)])
            padded(f'BSeat_Back_{k}', M, [back_(-.030, .195, .030), back_(.020, .208, .046), back_(.300, .208, .046), back_(.420, .176, .044), back_(.530, .172, .040), back_(.545, .160, .030)], FOAM, .014)
            for e in (-1, 1): padded(f'BSeat_Wing_{k}{e}', M, [(SH + h, [(e * .166, lean_(h) + .02), (e * .226, lean_(h) - .02), (e * .226, lean_(h) + t), (e * .184, lean_(h) + t)]) for h, t in ((.115, .070), (.150, .098), (.330, .094), (.395, .062))], FOAM, .014)
            studs(f'BSeat_Back_Screws_{k}', [(M @ Vector((e * .105, lean_(.50) + .0415, SH + .500)), M.to_3x3() @ Vector((0, 1, .07))) for e in (-1, 1)], .011, .003, ALU, 12, .11)
            # head pad on its slide [409, 405]
            H0 = SH + .650; padded(f'BSeat_Head_{k}', M, [(H0, [(-.118, .040), (.118, .040), (.108, .090), (-.108, .090)]), (H0 + .030, [(-.150, .034), (.150, .034), (.140, .112), (-.140, .112)]), (H0 + .135, [(-.178, .034), (.178, .034), (.166, .112), (-.166, .112)]), (H0 + .165, [(-.166, .040), (.166, .040), (.152, .092), (-.152, .092)])], FOAM, .014)
            for e in (-1, 1): padded(f'BSeat_Head_Wing_{k}{e}', M, [(H0 + .020, [(e * .112, .085), (e * .158, .060), (e * .162, .150), (e * .138, .150)]), (H0 + .150, [(e * .124, .085), (e * .180, .060), (e * .182, .150), (e * .150, .150)])], FOAM, .012)
            studs(f'BSeat_Head_Screws_{k}', [(M @ Vector((e * .070, .112, H0 + .085)), M.to_3x3() @ Vector((0, 1, 0))) for e in (-1, 1)], .010, .003, ALU, 12, .11); boxes(f'BSeat_Head_Slide_{k}', [((-.028, .028), (.014, .036), (SH + .560, H0 + .150)), ((-.235, .235), (.006, .022), (H0 + .050, H0 + .085))], GREEN).matrix_world = M; lathe(f'BSeat_Head_Knob_{k}', [(.014, 0), (.017, .004), (.017, .022), (.012, .026)], (0, 0, 0), BLACK, 14, 'y').matrix_world = M @ Matrix.Translation((.052, .012, SH + .600)); bpy.data.objects[f'BSeat_Head_Knob_{k}']['size'] = .11
            # belts: from the shoulder down the back, buckle hanging at the side, lap belt across the cushion
            for e in (-1, 1): ribbon(f'BSeat_Belt_{k}{e}', [M @ Vector(p) for p in ((e * .150, .030, SH + .575), (e * .150, lean_(.545) + .036, SH + .556), (e * .148, lean_(.42) + .050, SH + .420), (e * .150, lean_(.20) + .052, SH + .200), (e * .158, .175, SH + .030), (e * .170, .240, SH + .012))], .044, M.to_3x3() @ Vector((1, 0, 0)), BLACK)['size'] = .3; ribbon(f'BSeat_Lap_{k}{e}', [M @ Vector(p) for p in ((e * .232, .115, SH - .060), (e * .228, .150, SH + .010), (e * .200, .215, SH + .032), (e * .120, .270, SH + .006))], .044, M.to_3x3() @ Vector((0, 1, 0)), BLACK)['size'] = .3
            o = box(f'BSeat_Buckle_{k}', (-.022, .022), (-.036, .036), (-.009, .009), BLACK, .005); o.matrix_world = M @ Matrix.Translation((.115, .275, SH + .016)); small(o, .11); o = box(f'BSeat_Button_{k}', (-.015, .015), (.018, .040), (-.006, .0105), RED, .002); o.matrix_world = M @ Matrix.Translation((.115, .275, SH + .016)); small(o, .11)
# webbing strap across the rear, hung in at the ends of the rails [409, 295]
ribbon('BSeat_Rear_Strap', [(x, BL[0] + .010, RAIL[1] - .012 - .020 * (1 - (x / 1.02) ** 2)) for x in [-1.02 + .17 * i for i in range(13)]], .062, (0, 0, 1), STRAP); boxes('BSeat_Rear_Strap_Ends', [((s * .985, s * 1.066), (BL[0] - .002, BL[0] + .022), (RAIL[1] - .046, RAIL[1] + .026)) for s in (-1, 1)], GREEN, .4)
part('flatbed_seats', old)
KP.update(flatbed_floor=(0, 0, ZF), flatbed_bows=(0, -1.24, ZF), flatbed_seats=(0, -1.24, ZF), flatbed_board_l=(-BR, -1.24, ZS), flatbed_board_r=(BR, -1.24, ZS), flatbed_gate=(0, BL[0], ZS), **{f'flatbed_seat_{n.lower()}{i + 1}': (s * .24, y, SH) for s, n in KSL for i, y in enumerate(q for p in SEATY for q in p)})
