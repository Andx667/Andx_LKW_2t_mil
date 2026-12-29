"""Close-up parts of the chassis, only for the nearest detail level (issue 8). Run by build_unimog.py after cab_closeup.py, whose helpers it uses, with a copy of the variables. After the KAT1's script of the same name.
As there: 'fine' takes the place of 'coarse', which stays in the farther levels. Places and sizes come from the coarse parts, shapes from refs/ulrich_krkw 062, 070, 384, 398 and refs/commons u435, u435_1.
What no photo shows (course of pipes and hoses, inside of the disc brakes, weld seams) is listed in PLAN.md under Estimates."""
BEFORE = {o.name for o in col.objects}; PARTS = {o.name: o for o in col.objects if o.type != 'EMPTY' and 'fine' not in o and 'coarse' not in o and o.get('part', 'truck') == 'truck'}; Z = Vector((0, 0, 1))


def span(n): P = [PARTS[n].matrix_world @ Vector(c) for c in PARTS[n].bound_box]; return [(min(p[i] for p in P), max(p[i] for p in P)) for i in range(3)]


def inset(pts, d):
    """outline moved inwards by d"""
    P = [Vector(p) for p in pts]; n = len(P); turn = sum(P[i - 1].x * P[i].y - P[i].x * P[i - 1].y for i in range(n)); out = []
    for i, p in enumerate(P):
        a, b = (p - P[i - 1]).normalized(), (P[(i + 1) % n] - p).normalized(); w = lambda t: Vector((-t.y, t.x)) * (1 if turn > 0 else -1); m = w(a) + w(b); m = m.normalized() if m.length > 1e-6 else w(a); out.append(p + m * d / max(m.dot(w(a)), .5))
    return out


def raised(at, pts, steps):
    """plate, rib or boss: outline lifted in steps (how far inwards, height); at: turns (u, v, height) into a place"""
    R = [[at(p.x, p.y, h) for p in inset(pts, d)] for d, h in steps]; n = len(pts); return sum(R, []), [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(R) - 1) for i in range(n)] + [tuple(range(n)), tuple(range((len(R) - 1) * n, len(R) * n))]


def block(x, y, z, c=.003):
    """box with chamfered edges"""
    lo, hi = Vector([min(q) for q in (x, y, z)]), Vector([max(q) for q in (x, y, z)])
    return raised(lambda u, v, h: Vector((u, v, h)), [(lo.x, lo.y), (hi.x, lo.y), (hi.x, hi.y), (lo.x, hi.y)], [(c, lo.z), (0, lo.z + c), (0, hi.z - c), (c, hi.z)])


def pipe(pts, r, w=8, closed=False):
    P = [Vector(p) for p in pts]; n = len(P); v = []; q = None
    for i, p in enumerate(P):
        t = (P[(i + 1) % n] - P[i - 1]) if closed else P[min(i + 1, n - 1)] - P[max(i - 1, 0)]; t.normalize(); e = (Vector((1, 0, 0)) if abs(t.x) < .9 else Z) if q is None else q; q = (e - t * e.dot(t)).normalized(); b = t.cross(q); v += [p + (q * math.cos(2 * math.pi * j / w) + b * math.sin(2 * math.pi * j / w)) * r for j in range(w)]
    return v, [(i * w + j, i * w + (j + 1) % w, (i + 1) % n * w + (j + 1) % w, (i + 1) % n * w + j) for i in range(n if closed else n - 1) for j in range(w)] + ([] if closed else [tuple(range(w)), tuple(range((n - 1) * w, n * w))])


hexa = lambda c, d, r=.011, h=.009: [turned([(r * 1.4, 0), (r * 1.4, h * .2), (r * 1.3, h * .25)], c, d, 8), turned([(r, h * .2), (r, h * .85), (r * .82, h)], c, d, 6)]      # bolt on its washer
rivet = lambda c, d, r=.005: turned([(r, 0), (r * .8, r * .45), (r * .35, r * .65)], c, d, 6)


def chain(a, b, sag, n):
    """links that stand across each other in turns"""
    a, b = Vector(a), Vector(b); P = [a.lerp(b, i / n) - Z * sag * 4 * (i / n) * (1 - i / n) for i in range(n + 1)]; out = []
    for i, (p, q) in enumerate(zip(P, P[1:])):
        t = (q - p).normalized(); u = t.cross(Vector((.3, .9, .3)) if abs(t.y) < .8 else Z).normalized(); u = u if i % 2 else t.cross(u); m, h = (p + q) / 2, (q - p).length * .62; out.append(pipe([m + t * h * x + u * h * .52 * y for x, y in ((-1, .4), (-.6, 1), (.6, 1), (1, .4), (1, -.4), (.6, -1), (-.6, -1), (-1, -.4))], .0017, 4, True))
    return out


def soft(names, width=0, seg=3, angle=30):
    """copy of a part with rounder edges (boxes) or more sides (tubes)"""
    for n in names:
        o = PARTS[n]; q = o.copy(); q.data = o.data.copy(); q.name = new_name(n); col.objects.link(q); fine(q); o['coarse'] = 1; b = [m for m in q.modifiers if m.type == 'BEVEL']
        if o.type == 'CURVE': q.data.bevel_resolution += 2 if q.data.bevel_depth >= .02 else 1; continue
        if b: b[0].segments = seg
        elif width: m = q.modifiers.new('Bevel', 'BEVEL'); m.width = width; m.segments = 2; m.limit_method = 'ANGLE'
        smooth(q, angle)


def bead(pts, r=.004, closed=False, pitch=.006):
    """weld: a round bead whose thickness goes up and down like laid drops"""
    P = [Vector(p) for p in pts] + ([Vector(pts[0])] if closed else []); q = []
    for a, b in zip(P, P[1:]): m = max(1, round((b - a).length / pitch)); q += [a.lerp(b, i / m) for i in range(m)]
    q += [] if closed else [P[-1]]; n = len(q); v, f = [], []
    for i, p in enumerate(q):
        t = (q[(i + 1) % n] - q[i - 1] if closed else q[min(i + 1, n - 1)] - q[max(i - 1, 0)]).normalized(); k = t.to_track_quat('Z', 'Y'); e = r * (1 if i % 2 else .72); v += [p + k @ Vector((e * math.cos(j * math.pi / 3), e * math.sin(j * math.pi / 3), 0)) for j in range(6)]
    f = [(i * 6 + j, i * 6 + (j + 1) % 6, (i + 1) % n * 6 + (j + 1) % 6, (i + 1) % n * 6 + j) for i in range(n if closed else n - 1) for j in range(6)]; return v, f + ([] if closed else [tuple(range(6)), tuple(range((n - 1) * 6, n * 6))])


def mark(*names):
    for n in names: PARTS[n]['coarse'] = 1


def put(name, parts, m, *old, angle=35):
    o = join(name, parts, m); smooth(o, angle)
    for n in old: PARTS[n]['coarse'] = 1
    return o


names = lambda r: [n for n in PARTS if re.match(r + '$', n)]
Y1, Y2 = AXLE, -AXLE; AZ_ = WR + .105
# ---- frame: channels with round corners, bolts, air and fuel pipes with clips, flanges of the cross tubes
for s in (-1, 1):
    y0, y1 = span(f'Frame_{s}')[1]; C = fillet([(.41, .86), (.41, 1.02), (.33, 1.02), (.33, 1.012), (.402, 1.012), (.402, .868), (.33, .868), (.33, .86)], [.012, .012, .002, .002, .006, .006, .002, .002], 3)
    fine(smooth(prism(f'Frame_Fine_{s}', [(s * x, z) for x, z in C], 'y', y0, y1, DARK), 40)); mark(f'Frame_{s}', f'Frame_Flanges_{s}'); ys = [k * .39 - 2.6 for k in range(13)]
    put(f'Frame_Bolts_Fine_{s}', [p for y in ys for z in (.90, .98) for p in hexa((s * .41, y, z), (s, 0, 0), .012, .011)], DARK, f'Frame_Bolts_{s}')
    R = [pipe([(s * .419, -2.70, z), (s * .419, 1.05, z)], .0052, 6) for z in (.932, .947)[:1 if s < 0 else 2]]; y = -2.45
    while y < 1.0: R += [block((s * .410, s * .427), (y - .009, y + .009), (.922, .957), .002), rivet((s * .427, y, .940), (s, 0, 0), .005)]; y += .58
    put(f'Frame_Pipes_Fine_{s}', R, BLACK)
for i, y in enumerate((-2.05, -1.15, -.55, .85, 2.30)): put(f'Cross_{i}_Fine', [turned([(.055, -.40), (.055, .40)], (0, y, .94), (1, 0, 0), 28)] + [turned([(.055, e - .016 * k), (.066, e - .014 * k), (.066, e - .002 * k), (.055, e)], (0, y, .94), (1, 0, 0), 28) for e, k in ((-.392, -1), (.392, 1))], DARK, f'Cross_{i}')
# ---- portal axles: housing with weld seams, cover with flange, gear boxes at the wheels with bolted lids, vented discs, calipers with hoses
for i, y in enumerate((Y1, Y2), 1):
    q = 1 if i == 2 else -1; half = [(.075, .72), (.075, .64), (.070, .615), (.066, .58), (.0665, .42), (.070, .30), (.078, .245), (.098, .195), (.125, .150), (.150, .100), (.163, .050), (.167, 0)]
    put(f'Axle_{i}_Fine', [turned([(r, -x) for r, x in half] + [(r, x) for r, x in half[-2::-1]], (0, y, AZ_), (1, 0, 0), 32)] + [turned([(.066, x - .010), (.088, x - .008), (.088, x + .008), (.066, x + .010)], (0, y, AZ_), (s, 0, 0), 24) for s in (-1, 1) for x in (.595,)] + [raised(lambda u, v, h: Vector((s * u, y + h, AZ_ + v)), [(.10, -.13), (.36, -.062), (.36, -.078), (.20, -.140)], [(0, -.005), (0, .005)]) for s in (-1, 1)], DARK, f'Axle_{i}')
    c = (0, y, AZ_); put(f'Diff_{i}_Fine', [turned([(.03, -.203), (.070, -.200), (.104, -.182), (.128, -.150), (.128, -.146), (.143, -.143), (.143, -.120), (.150, -.112), (.150, .112), (.143, .120), (.143, .143), (.128, .146), (.128, .150), (.104, .182), (.070, .200), (.03, .203)], c, (0, 1, 0), 36), turned([(.015, 0), (.015, .008), (.011, .010)], (.05, y - q * .192, AZ_ - .055), (0, -q, -.3), 6)], DARK, f'Diff_{i}')
    put(f'Diff_Bolts_{i}_Fine', [p for k in range(12) for p in hexa((.136 * math.cos(k * math.pi / 6 + .1), y - q * .143, AZ_ + .136 * math.sin(k * math.pi / 6 + .1)), (0, -q, 0), .007, .007)], DARK, f'Diff_Bolts_{i}')
    y0, y1 = span(f'Torque_Tube_{i}')[1]; e = .30 if i == 1 else -.42; m = q; lathe_ = [(.100, .16), (.100, .176), (.086, .180), (.070, .23), (.062, .32), (.062, abs(y - e) - .20), (.072, abs(y - e) - .175), (.092, abs(y - e) - .16), (.095, abs(y - e) - .15), (.095, abs(y - e))]
    put(f'Torque_Tube_{i}_Fine', [turned(lathe_, (0, y, WR + .175), (0, q, 0), 32)] + [p for k in range(8) for p in hexa((.086 * math.cos(k * math.pi / 4), y + q * .176, WR + .175 + .086 * math.sin(k * math.pi / 4)), (0, q, 0), .006, .006)], DARK, f'Torque_Tube_{i}')
    for s, n in ((-1, 'L'), (1, 'R')):
        k = f'{n}{i}'; at = lambda u, v, h: Vector((s * h, u, v)); out = fillet([(y - .12, WR - .13), (y + .12, WR - .13), (y + .10, AZ_ + .13), (y - .10, AZ_ + .13)], .07, 6)
        A = [raised(at, out, [(.012, .700), (.003, .706), (0, .716), (0, .738), (-.010, .740), (-.010, .762), (0, .764), (0, .790), (.010, .800)])]; I = inset(out, -.001); A += [p for u, v in [I[j] for j in range(3, len(I), 6)] for p in hexa(at(u, v, .741), (-s, 0, 0), .0065, .007)] + [turned([(.014, 0), (.014, .008), (.010, .010)], at(y - .03, WR - .095, .704), (-s, 0, 0), 6)]
        put(f'Portal_{k}_Fine', A, DARK, f'Portal_{k}')
        put(f'Brake_Disc_{k}_Fine', [turned([(.09, .775), (.115, .775), (.120, .782), (.203, .782), (.205, .784), (.205, .790), (.196, .791), (.196, .796), (.205, .797), (.205, .803), (.203, .805), (.12, .805), (.115, .81), (.09, .81)], (0, y, WR), (s, 0, 0), 48)], DARK, f'Brake_Disc_{k}')
        C = [raised(lambda u, v, h: Vector((s * h, y + u, WR + v)), fillet([(-.074, .125), (.074, .125), (.060, .228), (-.060, .228)], .018, 3), [(.006, .752), (0, .758), (0, .838), (.008, .846)])] + [turned([(.026, 0), (.026, .010), (.020, .014)], (s * .752, y + u, WR + .172), (-s, 0, 0), 16) for u in (-.032, .032)] + [turned([(.006, 0), (.006, .014), (.004, .018)], (s * .77, y, WR + .228), (0, 0, 1), 8)]
        put(f'Caliper_{k}_Fine', C, DARK, f'Caliper_{k}'); put(f'Brake_Hose_{k}', [pipe(bend([(s * .752, y + .012, WR + .185), (s * .70, y + .02, WR + .20), (s * .62, y + q * .10, WR + .33), (s * .419, y + q * .16, .932)], .05, 5), .0065, 8)], BLACK)
        for r in (f'Damper_Eye_{k}',): c = [sum(v) / 2 for v in span(r)]; put(r + '_Fine', [turned([(.024, -.047), (.024, -.041), (.036, -.040), (.040, -.034), (.040, .034), (.036, .040), (.024, .041), (.024, .047)], c, (1, 0, 0), 20)] + hexa((c[0] - s * .047, c[1], c[2]), (-s, 0, 0), .013, .010), DARK, r)
        c = [sum(v) / 2 for v in span(f'Spring_Seat_{k}')]; put(f'Spring_Seat_{k}_Fine', [turned([(.05, -.012), (.103, -.010), (.106, -.004), (.106, .006), (.101, .010), (.070, .010), (.066, .030), (.03, .034)], c, (0, 0, 1), 28)], DARK, f'Spring_Seat_{k}')
    ends = [(-.62, y - q * .22, WR + .04), (.62, y - q * .22, WR + .04)] if i == 1 else [(-.55, y + .20, AZ_ + .02), (.40, y + .22, AZ_ + .27)]      # ball joints of the track rod
    put(f'Track_Rod_Joints_{i}', [p for e in ends for p in (turned([(.012, -.036), (.024, -.030), (.031, -.012), (.031, .010), (.022, .022), (.014, .026), (.014, .040)], e, (0, 0, 1), 16), turned([(.012, .040), (.012, .052), (.009, .054)], e, (0, 0, 1), 6))], DARK)
soft(names(r'(Damper|Damper_Rod|Spring|Brace)_[LR]\d') + names(r'(Track_Rod|Stabiliser|Panhard)_\d') + names('Drag_Link')); soft(names(r'Spring_Top_[LR]\d') + names('Engine|Gearbox|Oil_Pan|Radiator_Guard|Battery_Box')); soft(names('Gearbox_Ribs'), .003)
o = PARTS['Gearbox_Bolts']; V = [o.matrix_world @ v.co for v in o.data.vertices]; put('Gearbox_Bolts_Fine', [p for i in range(0, len(V), 12) for p in hexa((sum(v.x for v in V[i:i + 12]) / 12, sum(v.y for v in V[i:i + 12]) / 12, max(v.z for v in V[i:i + 12])), (0, 0, -1), .011, .016)], DARK, 'Gearbox_Bolts')
# ---- exhaust: silencer with rolled rims, straps, end pipe with a wall
c = (-.68, -.405, .68); H = .315; at = lambda u, v, h: Vector((u, v, h))
put('Silencer_Fine', [turned([(.03, -H), (.088, -H + .003), (.107, -H + .010), (.117, -H + .018), (.119, -H + .025), (.117, -H + .032), (.115, -H + .037), (.115, H - .037), (.117, H - .032), (.119, H - .025), (.117, H - .018), (.107, H - .010), (.088, H - .003), (.03, H)], c, (0, 1, 0), 44)] + [turned([(.1145, e - .016), (.1185, e - .015), (.1185, e + .015), (.1145, e + .016)], c, (0, 1, 0), 44) for e in (-.17, .17)] + [bead([(-.68 + .0815, c[1] + e, .68 + .0815) for e in (-H + .04, H - .04)], .0028, pitch=.012)], DARK, 'Silencer')
put('Silencer_Hangers_Fine', [p for e in (-.17, .17) for p in [block((-.60, -.42), (c[1] + e - .014, c[1] + e + .014), (.868, .876)), block((-.61, -.60), (c[1] + e - .014, c[1] + e + .014), (.755, .876))] + hexa((-.57, c[1] + e, .868), (0, 0, -1), .008, .007)], DARK)
q = PARTS['Exhaust_End']; P = [q.matrix_world @ Vector(p.co[:3]) for p in q.data.splines[0].points]; d = (P[-1] - P[-2]).normalized(); v, f = pipe(P, .038, 24); a, b = pipe([P[-1], P[-1] - d * .06], .0345, 24); k = len(v); n = len(P); f = f[:-2] + [tuple(k + i for i in g) for g in b[:-2]] + [((n - 1) * 24 + j, (n - 1) * 24 + (j + 1) % 24, k + (j + 1) % 24, k + j) for j in range(24)]
put('Exhaust_End_Fine', [(v + a, f)], DARK, 'Exhaust_End', 'Exhaust_Hole'); put('Exhaust_Hole_Fine', [turned([(.0345, 0), (.0345, .001)], P[-1] - d * .058, d, 24)], BLACK); soft(names('Exhaust_Pipe'))
# ---- fuel tank: pressed ends with a seam, bands with tensioners, cap with grips on a chain
OUT = fillet([(.50, .66), (.86, .60), (1.02, .72), (1.02, .98), (.94, 1.055), (.50, 1.055)], [.03, .06, .05, .06, .05, .03], 6); at = lambda u, v, h: Vector((u, h, v))
put('Tank_Fine', [raised(at, OUT, [(.034, -.664), (.018, -.660), (.006, -.650), (0, -.634), (0, -.622), (-.0025, -.620), (-.0025, -.612), (0, -.610), (0, .085), (-.0025, .087), (-.0025, .095), (0, .097), (0, .109), (.006, .125), (.018, .135), (.034, .139)])], DARK, 'Tank')
for i, y in enumerate((-.50, -.06)): put(f'Tank_Band_{i}_Fine', [raised(at, inset(OUT, -.0005), [(-.0005, y - .022), (-.0045, y - .021), (-.0045, y - .015), (-.003, y - .014), (-.003, y + .014), (-.0045, y + .015), (-.0045, y + .021), (-.0005, y + .022)]), turned([(.006, 0), (.006, .085), (.0045, .087)], (1.032, y, .86), (0, 0, 1), 8), turned([(.011, .052), (.011, .062)], (1.032, y, .86), (0, 0, 1), 6)] + [block((1.018, 1.044), (y - .017, y + .017), (z, z + .014), .002) for z in (.868, .925)], DARK, f'Tank_Band_{i}')
c = (.965, .045, 0); n = 48; ring = [(.0585 + (.0025 if j % 4 < 2 else 0)) for j in range(n)]; v = [Vector((c[0] + r * k * math.cos(2 * math.pi * j / n), c[1] + r * k * math.sin(2 * math.pi * j / n), z)) for k, z in ((.93, 1.040), (1, 1.044), (1, 1.072), (.94, 1.079), (.70, 1.083), (.66, 1.080)) for j, r in enumerate(ring)]
put('Tank_Neck_Fine', [turned([(.050, .98), (.050, 1.020), (.054, 1.022), (.054, 1.030), (.050, 1.032), (.050, 1.042)], c, (0, 0, 1), 32), (v, [(k * n + j, k * n + (j + 1) % n, (k + 1) * n + (j + 1) % n, (k + 1) * n + j) for k in range(5) for j in range(n)] + [tuple(range(n)), tuple(range(5 * n, 6 * n))])] + chain((.905, .045, 1.062), (.875, -.010, 1.060), .004, 6), DARK, 'Tank_Neck', 'Tank_Knurl')
# ---- battery box: pressed cover with three sunk beads, locks in dished places
at = lambda u, v, h: Vector((1.0 + h, u, v)); L_ = [raised(at, fillet([(.155, .755), (.785, .755), (.785, 1.058), (.155, 1.058)], .020, 4), [(.002, 0), (0, .003), (0, .024), (.002, .0285), (.006, .030)])]
for z in (.840, .890, .940): L_.append(raised(at, fillet([(.215, z - .012), (.725, z - .012), (.725, z + .012), (.215, z + .012)], .0118, 5), [(0, .0298), (.004, .0335), (.009, .0350)]))
put('Battery_Lid_Fine', L_, GREEN, 'Battery_Lid', 'Battery_Ribs')
for i, y in ((1, .205), (2, .735)): put(f'Battery_Lock_{i}_Fine', [turned([(.031, .0295), (.029, .0325), (.025, .0325), (.022, .0305), (.019, .0305), (.018, .036), (.014, .0385), (.004, .0385)], (1.0, y, 1.015), (1, 0, 0), 24), block((1.037, 1.042), (y - .012, y + .012), (1.0125, 1.0175), .001)], DARK, f'Battery_Lock_{i}')
soft(names('Battery_Bracket')); soft(names('Battery_Rails|Spare_Carrier'), .003)
# ---- mudflaps: grooved rubber under a metal strip with bolts; rolled edge on the rear mudguards
for n, s in (('L', -1), ('R', 1)):
    for i in (2,):      # those in front came with the cab
        k = f'Mud_Flap_{n}{i}'; o = PARTS[k]; V = [o.matrix_world @ v.co for v in o.data.vertices]; z0, z1 = min(v.z for v in V), max(v.z for v in V); xs = sorted(abs(v.x) for v in V); xa, xb = xs[0], xs[-1]; up = [v.y for v in V if v.z > z1 - .03]; dn = [v.y for v in V if v.z < z0 + .03]; yu, yd = (min(up) + max(up)) / 2, (min(dn) + max(dn)) / 2; y = lambda z: yd + (yu - yd) * (z - z0) / (z1 - z0); g = round((xb - xa) / .021); w = (xb - xa) / g; back = -1
        pts = [(xb, -.004)] + [(xb - (j + e) * w, h) for j in range(g) for e, h in ((.12, .0035), (.28, .0085), (.72, .0085), (.88, .0035))] + [(xa, -.004)]; m = len(pts); ZS = (z0, z1 - .055, z1 - .048, z1)
        v = [Vector((s * x, y(z) + back * (h if h < .004 or z < ZS[1] + .001 else .0035), z)) for z in ZS for x, h in pts]; f = [(r * m + j, r * m + (j + 1) % m, (r + 1) * m + (j + 1) % m, (r + 1) * m + j) for r in range(3) for j in range(m)] + [tuple(range(m)), tuple(range(3 * m, 4 * m))]; put(f'{k}_Fine', [(v, f)], BLACK, k)
        at = lambda u, v, h: Vector((s * u, y(v) + back * (.0035 + h), v)); zs = z1 - .030; put(f'Mud_Flap_Strip_{n}{i}', [raised(at, [(xa + .008, zs - .016), (xb - .008, zs - .016), (xb - .008, zs + .016), (xa + .008, zs + .016)], [(0, 0), (0, .0025), (.001, .0035)])] + [p for j in range(5) for p in hexa(at(xa + .03 + j * (xb - xa - .06) / 4, zs, .0035), (0, back, 0), .006, .006)], DARK)
soft(names(r'Rear_Fender_[LR]') + names(r'Step_Case_[LR]') + names(r'Step_Low_[LR]') + names(r'Bumper_Arm_[LR]'), .002); soft(names(r'Step_Arm_[LR]') + names(r'Rear_Fender_Stay\w*'))
# ---- rear: cross member with bolts, jaw of the coupling, shackles, lamps with rounded lenses and screws, sockets with lids
soft(names(r'Rear_Cross|Hitch_(Plate|Jaw)|Rear_Arm_[LR]|Rear_Lamp_Case_[LR]|Shackle_[LR]|Reflector_Arm_[LR]|Rear_Panel_[LR]|Reverse_Lamp')); soft(names('Rear_Plate_Stays'), .002)
put('Rear_Cross_Bolts', [p for x in (-.55, -.47, .47, .55) for z in (.79, .93) for p in hexa((x, -2.845, z), (0, -1, 0), .011, .010)] + [p for x in (-.115, .115) for z in (.80, .93) for p in hexa((x, -2.885, z), (0, -1, 0), .010, .010)], DARK)
c = (0, 0, .865); put('Hitch_Shaft_Fine', [turned([(.040, 2.985), (.050, 2.982), (.055, 2.972), (.055, 2.925), (.068, 2.922), (.070, 2.912), (.070, 2.890), (.066, 2.884)], c, (0, -1, 0), 32)], DARK, 'Hitch_Shaft'); put('Hitch_Pin_Fine', [turned([(.012, .790), (.018, .796), (.018, .968), (.029, .970), (.031, .974), (.031, .984), (.027, .988), (.012, .988), (.010, 1.004), (.006, 1.006)], (0, -3.030, 0), (0, 0, 1), 20)] + [pipe([(.031 + .020 * math.cos(a) - .020, -3.030 + .024 * math.sin(a), 1.000 + .010 * math.cos(a)) for a in (j * math.pi / 6 for j in range(12))], .0028, 5, True)] + chain((.020, -3.022, .992), (.10, -2.888, .930), .045, 12), DARK, 'Hitch_Pin')
for s, n in ((-1, 'L'), (1, 'R')):
    at = lambda u, v, h: Vector((s * u, -2.843 - h, v)); W = []
    for nm, a, b, m in (('Rear_Indicator', .800, .878, ORANGE), ('Rear_Brake', .722, .797, RED), ('Rear_Tail', .648, .719, RED)): put(f'{nm}_Fine_{n}', [raised(at, fillet([(a, .978), (b, .978), (b, 1.062), (a, 1.062)], .008, 3), [(0, -.004), (0, .0125), (.002, .0165), (.006, .019)])], m, f'{nm}_{n}')
    put(f'Rear_Lamp_Screws_{n}', [turned([(.0042, 0), (.0042, .0012), (.0018, .0008)], at(x, z, .019), (0, -1, 0), 10) for x in (.660, .866) for z in (.989, 1.051)] , DARK)
    c = (s * .84, -2.80, .74); put(f'Reflector_Fine_{n}', [turned([(.034, .004), (.034, .0105), (.026, .0125), (.008, .0135)], c, (0, -1, 0), 32)], RED, f'Reflector_{n}'); put(f'Reflector_Rim_{n}', [turned([(.041, 0), (.042, .003), (.042, .011), (.039, .0135), (.0335, .012), (.0335, .004)], c, (0, -1, 0), 32)], BLACK)
    for i, x in enumerate((.828, .548)):
        c = (s * x, -2.810, .928); put(f'Rear_Socket_{n}{i}_Fine', [turned([(.022, 0), (.0265, .001), (.0265, .030), (.030, .032), (.0315, .035), (.0315, .045), (.029, .049), (.016, .052), (.004, .052)], c, (0, -1, 0), 28), turned([(.0055, -.028), (.0055, .028)], (s * x, -2.848, .963), (1, 0, 0), 10), block((s * x - .012, s * x + .012), (-2.858, -2.835), (.948, .966), .002)] + [turned([(.005, 0), (.005, .003), (.002, .004)], (s * x + u, -2.812, .928 + v), (0, -1, 0), 8) for u, v in ((-.030, 0), (.030, 0), (0, -.0285))], DARK, f'Rear_Socket_{n}{i}')
    c = (s * .562, -2.805, 1.016); put(f'Rear_Button_Fine_{n}', [turned([(.027, 0), (.0275, .004), (.0245, .017), (.020, .0205), (.011, .021), (.010, .0245), (.002, .025)], c, (0, -1, 0), 24)], BLACK, f'Rear_Button_{n}'); c = (0, -2.905, .87); put(f'Shackle_Ring_Fine_{n}', [turned([(.013, .346), (.019, .349), (.019, .411), (.013, .414)], c, (s, 0, 0), 20)], BLACK, f'Shackle_Ring_{n}')
for i, (x, m) in enumerate(((-.30, RED), (-.24, ORANGE))): put(f'Air_Coupling_{i}_Fine', [turned([(.022, 0), (.026, .002), (.026, .024), (.029, .026), (.029, .034), (.024, .037), (.022, .046), (.014, .049), (.004, .049)], (x, -2.845, .925), (0, -1, 0), 24), block((x - .008, x + .008), (-2.892, -2.862), (.950, .957), .0015)], m, f'Air_Coupling_{i}')
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); count = lambda o: sum(len(p.vertices) - 2 for p in o.evaluated_get(dg).to_mesh().polygons)
NEW = [o for o in col.objects if 'fine' in o and o.name not in BEFORE]; print('CHASSIS new', sum(map(count, NEW)), 'in place of', sum(count(o) for o in PARTS.values() if 'coarse' in o), sorted(((count(o), o.name) for o in NEW), reverse=True)[:14])
