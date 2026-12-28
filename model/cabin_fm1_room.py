"""Inside of the FM I cabin as command post. Run by cabin_fm1.py with its variables. After refs/ulrich_fm1 109 (walls, roof with rails, chair, cases and dark sets on the right, worktop on the left, front wall) and 101 (desk at the front, grey case on it).
The sets, their fronts and the helpers are those of the KAT1's radio cabin; radio_panels.py holds the layout of the drawn texture Radio, also for knobs and plugs. Guesses: which set stands where, desks and shelf, second chair, lamps switched on."""
IX, Y0, Y1, F0, F1 = W - TH, A_ + TH, B_ - TH, FL + .06, FL + H - TH
OLIVE = use('Kit_Olive', (.075, .08, .044)); BROWNISH = PLUG; CREAM = use('Cream', (.5, .47, .39), .45); GREY = use('Floor_Grey', (.13, .13, .12), .8); BLUE = use('Tape_Blue', (.02, .10, .32), .5); PADS = use('Pad', (.02, .021, .021)); CLOTH = use('Bag_Blue', (.012, .035, .16), .9); CASE = use('Cooler_Grey', (.2, .2, .2)); RADIO = use('Radio', (.1, .1, .1), .5); X_, Y_, Z_ = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))
rb = lambda n, rs, m, s=.5: boxes('Room_' + n, rs, m, s)
KNOB, METAL_, BOOT, SOCK, WIRE, WIRE2, FACE, BOLT = [], [], [], [], [], [], [], []; PK = {k: [] for k in ('olive', 'brown', 'grey', 'black', 'cream', 'bar', 'green')}      # round parts: (place, direction, radius); boxes per material


def spin(name, items, prof, m, n=12, s=.04):
    """many turned parts in one mesh: prof = (radius, height) in units of the part's radius"""
    v, f = [], []
    for c, d, r in items:
        q = V(d).to_track_quat('Z', 'Y'); k = len(v); v += [V(c) + q @ V((a * r * math.cos(2 * math.pi * i / n), a * r * math.sin(2 * math.pi * i / n), h * r)) for a, h in prof for i in range(n)]
        f += [(k + j * n + i, k + j * n + (i + 1) % n, k + (j + 1) * n + (i + 1) % n, k + (j + 1) * n + i) for j in range(len(prof) - 1) for i in range(n)] + [tuple(k + (len(prof) - 1) * n + i for i in range(n))]
    return small(mesh('Room_' + name, v, f, m), s)


def picture(key, o, eu, ev, w, h, shape=None):
    """part of the drawn texture as a face: o = lower left corner, eu to the right, ev upwards for whoever looks at it"""
    a = RP.fraction(key); FACE.append([(o + eu * (u * w) + ev * (t * h), (a[0] + u * a[2], a[1] + t * a[3])) for u, t in shape or ((0, 0), (1, 0), (1, 1), (0, 1))])


DISC = [(.5 + .5 * math.cos(2 * math.pi * i / 28), .5 + .5 * math.sin(2 * math.pi * i / 28)) for i in range(28)]
def cable(p, d, q, e, sag=.06, out=.05, n=10): a, b = p + d * out - Z_ * sag, q + e * out - Z_ * sag; return [p * (1 - t) ** 3 + a * 3 * t * (1 - t) ** 2 + b * 3 * t * t * (1 - t) + q * t ** 3 for t in (i / n for i in range(n + 1))]


class Front:
    """front of a set: picture, and the solid parts at the places radio_panels.py names"""
    def __init__(s, key, o, eu, ev, w, h):
        s.o, s.u, s.v, s.n, s.w, s.h = V(o), eu, ev, eu.cross(ev), w, h; s.pw, s.ph = RP.AREA[key][2:]; s.k = w / s.pw; s.parts = RP.PARTS.get(key, ()); picture(key, s.o + s.n * .002, eu, ev, w, h)
        for kind, x, y, r in s.parts:
            i = (s.at(x, y), s.n, r * s.k)
            if kind == 'knob': KNOB.append(i)
            elif kind == 'cap': SOCK.append(i)
            else: METAL_.append(i); kind == 'plug' and BOOT.append(i)
    def at(s, x, y, d=.002): return s.o + s.u * (x * s.k) + s.v * (s.h * (1 - y / s.ph)) + s.n * d
    def block(s, kind, x0, y0, x1, y1, d, back=0.): a, b = s.at(x0, y0, -back), s.at(x1, y1, d); PK[kind].append(tuple((min(a[i], b[i]), max(a[i], b[i])) for i in range(3)))
    def tip(s, i): _, x, y, r = s.parts[i]; return s.at(x, y, r * s.k * 2.3)
    def away(s, i, up, thick=True):
        """cable that leaves the front to the nearer side, up or down, and disappears behind the set"""
        p = s.tip(i); left = s.parts[i][1] < s.pw / 2; (WIRE if thick else WIRE2).append(cable(p, s.n, s.o + s.u * (-.028 if left else s.w + .028) + s.v * (s.h + .10 if up else -.07) - s.n * .06, s.n, -.05 if up else .10, .07))
    def loop(s, i, j, sag=.08, thick=False): (WIRE if thick else WIRE2).append(cable(s.tip(i), s.n, s.tip(j), s.n, sag, .06))


def unit(kind, s, y0, y1, z0, z1, x):
    """one set in a rack. s: side, x: distance of its front from the middle"""
    eu = Y_ * -s; o = V((s * x, y1 if s > 0 else y0, z0)); w, h = y1 - y0, z1 - z0; lo, hi = sorted((s * x, s * (x + .30)))
    if kind == 'case':      # transport box: ribs, catches, handle, label
        PK['olive'].append(((lo, hi), (y0 + .01, y1 - .01), (z0, z1))); at = lambda a, b, c, e, d0, d1: tuple(sorted(p) for p in ((s * (x - d1), s * (x - d0)), ((o + eu * (a * w)).y, (o + eu * (b * w)).y), (z0 + c * h, z0 + e * h)))
        PK['olive'] += [at(.03, .97, a, a + .05, 0, .010) for a in (.10, .28, .84)] + [at(a, a + .035, .10, .89, 0, .008) for a in (.05, .915)]; PK['bar'] += [at(a, a + .07, .62, .86, 0, .016) for a in (.16, .77)] + [at(.40, .60, .52, .57, .022, .032), at(.40, .42, .46, .60, 0, .030), at(.58, .60, .46, .60, 0, .030)]; picture('tag11' if s > 0 else 'tag6', o + eu * (.42 * w) + Z_ * (.34 * h) - X_ * (s * .003), eu, Z_, .10, .0265); return
    PK['grey' if kind in ('mux', 'leo', 'cards') else 'brown' if kind == 'ctm' else 'olive'].append(((lo, hi), (y0, y1), (z0, z1))); f = Front(kind, o, eu, Z_, w, h); rim = lambda *q: f.block('bar', *q)
    for a in (-34, f.pw - 6): rim(a, f.ph * .05, a + 40, f.ph * .95, .036); BOLT.extend((f.at(a + 20, f.ph * t, .036), f.n) for t in (.14, .86))
    if kind == 'ctm':
        for i in range(12): f.block('brown', 966 + i * 44, 236, 980 + i * 44, 684, .034)
        for i in (0, 1): f.block('olive', 92 + i * 155, 204, 232 + i * 155, 488, .016)
        f.loop(8 + 1, 11, .05); f.away(3, False, False); f.away(4, False); f.away(5, False); f.away(7, True, False)
    elif kind == 'oa': f.away(0, True, False); f.away(1, True); f.away(3, False)
    elif kind == 'oe': f.loop(1, 2, .10, True)
    elif kind in ('mux', 'leo'):
        for i in range(7): f.block('grey', 1276 + i * 30, 70, 1286 + i * 30, 392, .026)
        f.block('black', 1150, 300, 1172, 410, .02)


def rack(name, s, y0, y1, units, tags, z=F0 + .09, x=.560, deep=.345):
    """four posts, bearers with labels and the sets from below upwards: (kind, height)"""
    top = F0 + 1.64; sp = lambda a, b: tuple(sorted((s * a, s * b))); q = [(sp(a, a + .035), (b, b + .035), (F0, top)) for a in (x, x + deep) for b in (y0, y1 - .035)] + [(sp(x, x + deep + .035), (b, b + .035), (top - .035, top)) for b in (y0, y1 - .035)] + [(sp(x + a, x + a + .035), (y0, y1), (top - .035, top)) for a in (0, deep)]; eu = Y_ * -s
    for i, (k, h) in enumerate(units):
        q.append((sp(x + .003, x + deep), (y0 + .035, y1 - .035), (z - .024, z))); k and unit(k, s, y0 + .047, y1 - .047, z + .004, z + h - .032, x); BOLT.extend((V((s * x, b, z - .012)), -X_ * s) for b in (y0 + .017, y1 - .017)); o = V((s * (x + .001), y1 - .05 if s > 0 else y0 + .05, z - .0215))
        if k and k != 'case': picture(f'tag{tags[i % len(tags)]}', o + eu * .20, eu, Z_, .070, .0185); picture('tag6', o + eu * .36, eu, Z_, .070, .0185)
        z += h
    rb(name + '_Frame', q, GREEN, 1)


# ---- floor with rails, walls with rails for the equipment, roof with four rails, lamps and a round detector [109]
box('Room_Floor', (-IX, IX), (Y0, Y1), (F0 - .004, F0 + .004), GREY, 0); RF = (-.80, -.34, .34, .80); rb('Floor_Rails', [((x + a, x + a + .007), (Y0, Y1), (F0 + .004, F0 + .009)) for x in RF for a in (-.018, .011)] + [((x - .011, x + .011), (Y0, Y1), (F0 + .004, F0 + .0055)) for x in RF], STEEL, 1)
RW = lambda z: [(.016, 0, .010), (.016, .028, .010), (.006, .010, .018)]
rb('Wall_Rails', [((min(s * (IX - d), s * IX), max(s * (IX - d), s * IX)), (Y0, Y1), (F0 + z + a, F0 + z + a + b)) for s in (-1, 1) for z in (.46, .88, 1.30) for d, a, b in RW(z)] + [((-IX, IX), (Y1 - d, Y1), (F0 + z + a, F0 + z + a + b)) for z in (.88, 1.30) for d, a, b in RW(z)] + [((x + a, x + a + .012), (Y0, Y1), (F1 - .034, F1)) for x in (-.60, -.24, .24, .60) for a in (-.024, .012)] + [((x - .012, x + .012), (Y0, Y1), (F1 - .012, F1)) for x in (-.60, -.24, .24, .60)], ALU, 1)
LY_ = (Y0 + .42, Y0 + 1.86)
for s in (-1, 1):
    for y in LY_:
        x0, x1, zl, zh = s * .42 - .040, s * .42 + .040, F1 - .086, F1 - .035; picture('lamp', V((x0, y + .55, zl)), X_, -Y_, .080, .55); picture('lamp', V((x1, y, zl)), Y_, Z_, .55, zh - zl); picture('lamp', V((x0, y + .55, zl)), -Y_, Z_, .55, zh - zl); PK['cream'].append(((x0 - .010, x1 + .010), (y - .012, y + .562), (zh, zh + .016)))
        for a in (-.050, .550): o = box(f'Room_Lamp_End_{s}{y:.1f}{a:.1f}', (s * .42 - .050, s * .42 + .050), (y + a, y + a + .050), (F1 - .096, F1 - .03), CREAM, .007); o['size'] = .4
spin('Detector', [(V((.44, Y0 + 1.42, F1)), -Z_, .060)], [(1, 0), (1, .35), (.80, .45), (.74, .75), (.40, .85)], CREAM, 24, .3)
tube('Room_Bar', [(-IX, Y0 + 1.12, F1 - .120), (IX, Y0 + 1.12, F1 - .120)], .014, ALU); wires('Room_Roof_Cables', [[V((s * (.74 + i * .017), Y0 + .1 + k * (Y1 - Y0 - .3) / 10, F1 - .018 - .008 * abs(math.sin(k * 1.57 + i)))) for k in range(11)] for s in (-1, 1) for i in range(3)], .0065, BLACK, .6, 6); rb('Roof_Clips', [((min(s * .725, s * .79), max(s * .725, s * .79)), (Y0 + .1 + k * (Y1 - Y0 - .3) / 5, Y0 + .118 + k * (Y1 - Y0 - .3) / 5), (F1 - .036, F1 - .006)) for s in (-1, 1) for k in range(1, 5)], ALU, .3)
# ---- right: cases and sets in three racks [109]
rack('Rack_R1', 1, Y0 + .10, Y0 + .72, (('case', .34), ('case', .30), ('ctm', .42), ('oa', .235), ('oe', .235)), (5, 2, 1, 2)); rack('Rack_R2', 1, Y0 + .74, Y0 + 1.36, (('case', .20), ('ctm', .42), ('oa', .235), ('oe', .235), ('ctm', .42)), (0, 2, 5, 1)); rack('Rack_R3', 1, Y0 + 1.40, Y0 + 1.96, tuple([('mux', .165)] * 6 + [('leo', .165)] * 2), (4, 4, 4, 4, 4, 4, 3, 3), F0 + .20)
# ---- left behind the door: distribution board, coat hooks, two cases on the floor under a strap
yb = Y0 + .30; box('Room_Distribution', (-IX, -IX + .11), (yb, yb + .39), (F0 + .92, F0 + 1.42), OLIVE, .008); f = Front('dist', (-IX + .1105, yb + .008, F0 + .928), Y_, Z_, .374, .479); wires('Room_Pipes', [[V((-IX + .025, yb + a, F0 + 1.42)), V((-IX + .025, yb + a, F1 - .03))] for a in (.08, .13, .18)] + [bend([(-IX + .025, yb + .30, F0 + .92), (-IX + .025, yb + .30, F0 + .80), (-IX + .025, Y1 - .60, F0 + .80)], .05)], .010, CREAM, 1, 8)
for i, (z, h, d) in enumerate(((.012, .30, .40), (.318, .26, .36))):
    q = (-IX + .02, -IX + .02 + d); w = (Y0 + .12, Y0 + .80); box(f'Room_Case_{i}', q, w, (F0 + z, F0 + z + h), OLIVE, .010); x = q[1]; rb(f'Case_Ribs_{i}', [((x, x + .009), (w[0] + .02, w[1] - .02), (F0 + z + h * t, F0 + z + h * t + .016)) for t in (.12, .30, .84)] + [((x, x + .008), (y, y + .02), (F0 + z + .02, F0 + z + h - .02)) for y in (w[0] + .05, w[1] - .07)], OLIVE, .4); rb(f'Case_Locks_{i}', [((x, x + .018), (y, y + .05), (F0 + z + h * .60, F0 + z + h * .88)) for y in (w[0] + .13, w[1] - .18)], PADS, .2); wires(f'Room_Case_Grip_{i}', [bend([(x, yb + .06, F0 + z + h * .55), (x + .035, yb + .06, F0 + z + h * .50), (x + .035, yb + .22, F0 + z + h * .50), (x, yb + .22, F0 + z + h * .55)], .02)], .008, BLACK, .2, 6); picture('tag6', V((x + .0095, w[0] + .30, F0 + z + h * .36)), Y_, Z_, .11, .029)
# ---- desks: left along the wall, front across the whole width; sets, field telephone, papers
DZ = F0 + .73; D0 = Y0 + .98; box('Room_Desk_Front', (-IX, IX), (Y1 - .52, Y1), (DZ - .028, DZ), CREAM, .003); box('Room_Desk_Left', (-IX, -IX + .44), (D0, Y1 - .52), (DZ - .028, DZ), CREAM, .003); rb('Desk_Edges', [((-IX + .44, IX), (Y1 - .524, Y1 - .519), (DZ - .030, DZ + .001)), ((-IX + .439, -IX + .444), (D0, Y1 - .52), (DZ - .030, DZ + .001)), ((-IX, -IX + .44), (D0 - .004, D0 + .001), (DZ - .030, DZ + .001))], BLACK, .5)
rb('Desk_Legs', [((a, a + .035), (b, b + .035), (F0, DZ - .028)) for a, b in ((-IX + .01, D0 + .02), (-IX + .39, D0 + .02), (-IX + .39, Y1 - .515), (IX - .05, Y1 - .515))] + [((-IX + .01, -IX + .425), (D0 + .025, D0 + .045), (DZ - .068, DZ - .028)), ((-IX + .425, IX - .02), (Y1 - .512, Y1 - .495), (DZ - .068, DZ - .028))], OLIVE, 1)
box('Room_Cabinet', (.36, IX - .02), (Y1 - .46, Y1), (F0, DZ - .030), MINT, .006); picture('vent', V((.46, Y1 - .4635, F0 + .06)), X_, Z_, .30, .17); picture('tag10', V((.55, Y1 - .4635, F0 + .56)), X_, Z_, .13, .034); rb('Cabinet_Gap', [((.37, IX - .03), (Y1 - .463, Y1 - .459), (F0 + .30, F0 + .306))], DARK, .3); PK['bar'] += [((.60, .72), (Y1 - .485, Y1 - .475), (F0 + .47, F0 + .482))] + [((x, x + .012), (Y1 - .485, Y1 - .458), (F0 + .47, F0 + .482)) for x in (.60, .708)]
# grey case with handles and round sets on the right half of the front desk [101]
box('Room_Grey_Case', (.34, .86), (Y1 - .36, Y1 - .03), (DZ + .010, DZ + .40), CASE, .012); rb('Grey_Case_Trim', [((.35, .85), (Y1 - .364, Y1 - .359), (DZ + z, DZ + z + .006)) for z in (.14, .27)] + [((x, x + .05), (Y1 - .372, Y1 - .359), (DZ + z, DZ + z + .04)) for x in (.40, .75) for z in (.12, .25)], PADS, .2); wires('Room_Grey_Case_Grips', [bend([(x, Y1 - .36, DZ + z), (x, Y1 - .395, DZ + z), (x + .12, Y1 - .395, DZ + z), (x + .12, Y1 - .36, DZ + z)], .02) for x, z in ((.54, .335), (.54, .205), (.54, .075))], .006, BLACK, .2, 6); picture('tag7', V((.70, Y1 - .3605, DZ + .35)), X_, Z_, .11, .029)
box('Room_Set_1', (-.36, .06), (Y1 - .36, Y1 - .04), (DZ + .012, DZ + .212), OLIVE, .006); box('Room_Set_2', (-.34, .04), (Y1 - .34, Y1 - .04), (DZ + .216, DZ + .372), OLIVE, .006); f = Front('set1', (-.354, Y1 - .3605, DZ + .014), X_, Z_, .408, .196); g_ = Front('set2', (-.335, Y1 - .3405, DZ + .219), X_, Z_, .37, .1517); WIRE.append(cable(f.tip(3), f.n, V((-.38, Y1 - .20, DZ + .03)), -X_, .05, .05)); f.block('bar', -30, 40, -6, 440, .03); f.block('bar', 1006, 40, 1030, 440, .03)
xp = .10; box('Room_Phone', (xp, xp + .20), (Y1 - .36, Y1 - .14), (DZ, DZ + .080), PADS, .016); tube('Room_Phone_Receiver', bend([(xp - .015, Y1 - .30, DZ + .080), (xp - .01, Y1 - .30, DZ + .120), (xp + .21, Y1 - .30, DZ + .120), (xp + .215, Y1 - .30, DZ + .080)], .03), .014, BLACK); spin('Phone_Cups', [(V((x, Y1 - .30, DZ + .072)), Z_, .028) for x in (xp - .012, xp + .212)], [(1, 0), (1, .5), (.7, 1.1)], BLACK, 14, .1); spin('Phone_Dial', [(V((xp + .10, Y1 - .21, DZ + .080)), Z_, .036)], [(1, 0), (1, .15), (.55, .22), (.5, .12)], CREAM, 18, .1)
picture('form', V((-.24, Y1 - .505, DZ + .002)), X_, Y_, .085, .120); picture('list', V((-.12, Y1 - .505, DZ + .003)), X_, Y_, .095, .134)
xl = -IX; picture('list', V((xl + .40, D0 + .62, DZ + .002)), Y_, -X_, .21, .297); picture('form', V((xl + .38, D0 + .86, DZ + .002)), Y_, -X_, .19, .269); spin('Pens', [(V((xl + .20, D0 + .80, DZ + .007)), V((.8, .3, 0)), .0045), (V((.02, Y1 - .47, DZ + .007)), V((.2, .9, 0)), .0045)], [(1, 0), (1, 28), (.3, 31)], BLUE, 6, .1); spin('Cup', [(V((xl + .11, D0 + .60, DZ)), Z_, .038)], [(.9, 0), (1, .2), (1, 2.3), (.88, 2.3), (.85, .3)], CREAM, 18, .1)
# computer on the left desk: flat monitor for LOST with a dark keyboard. Picture 40 x 30 cm, the shape of the layout model/desk_screen.py lays over it, leaning back 6 degrees [guesses]
yc, MON_W, MON_H, MON_TILT = D0 + .30, .402, .3003, math.radians(6); m_ = 1; mon_ = V((xl + .20, yc, DZ + .226)); mu, mv, mn = V((0, m_, 0)), V((-m_ * math.sin(MON_TILT), 0, math.cos(MON_TILT))), V((m_ * math.cos(MON_TILT), 0, math.sin(MON_TILT)))      # middle of the picture; right, up and forward of the monitor
def mon_turn(o): o.data.transform(Matrix((mu, mv, mn)).transposed().to_4x4()); o.data.transform(Matrix.Translation(mon_)); o.data.update(); return o
o = mon_turn(box('Room_Monitor', (-.219, .219), (-.176, .167), (-.030, 0), PADS, .005)); o['picture'] = [*(mon_ + mn * .002), *mu, *mv, MON_W, MON_H]; mon_turn(box('Room_Monitor_Back', (-.150, .150), (-.125, .105), (-.054, -.028), PADS, .010))
mon_turn(rb('Monitor_Frame', [((-.219, .219), (-.176, -.151), (0, .006)), ((-.219, .219), (.151, .167), (0, .006)), ((-.219, -.202), (-.151, .151), (0, .006)), ((.202, .219), (-.151, .151), (0, .006))], PADS, .5)); mon_turn(rb('Monitor_Fins', [((-.12 + i * .03, -.108 + i * .03), (.045, .095), (-.057, -.053)) for i in range(9)], BLACK, .05)); mon_turn(rb('Monitor_Keys', [((.095 + i * .022, .109 + i * .022), (-.168, -.161), (.005, .008)) for i in range(5)], CASE, .05))
picture('screen', mon_ + mn * .002 - mu * MON_W / 2 - mv * MON_H / 2, mu, mv, MON_W, MON_H)
box('Room_Monitor_Foot', sorted((mon_.x - m_ * .115, mon_.x + m_ * .042)), (yc - .120, yc + .120), (DZ, DZ + .012), PADS, .005); box('Room_Monitor_Post', sorted((mon_.x - m_ * .082, mon_.x - m_ * .052)), (yc - .036, yc + .036), (DZ + .010, DZ + .250), PADS, .004)
wires('Room_Monitor_Leads', [cable(mon_ - mn * .052 + mu * u - mv * .10, -mn, V((mon_.x - m_ * .197, yc + e, DZ - .010)), V((-m_, 0, 0)), .05, .03) for u, e in ((-.06, -.10), (.05, .09))], .0035, BLACK, .1, 5)
prism('Room_Keyboard', rect((xl + .245, xl + .405), (yc - .205, yc + .205), .01), 'z_', DZ, DZ + .020, PADS, .004); picture('keys', V((xl + .397, yc - .198, DZ + .0212)), Y_, -X_, .396, .1426)
# walls: white board on the left, shelf with folders above the front desk, sign, clock, switches [guesses]
rb('Map', [((xl + .002, xl + .014), (D0 + .06, D0 + 1.24), (F0 + 1.12, F0 + 1.60))], WHITE, 1); rb('Map_Frame', [((xl + .002, xl + .022), (a, b), (F0 + c, F0 + e)) for a, b, c, e in ((D0 + .04, D0 + 1.26, 1.10, 1.125), (D0 + .04, D0 + 1.26, 1.595, 1.62), (D0 + .04, D0 + .065, 1.10, 1.62), (D0 + 1.235, D0 + 1.26, 1.10, 1.62))] + [((xl + .01, xl + .05), (D0 + .2, D0 + .9), (F0 + 1.088, F0 + 1.10))], ALU, 1)
box('Room_Shelf', (-.92, -.30), (Y1 - .24, Y1), (F0 + 1.22, F0 + 1.24), GREEN, .004); rb('Shelf_Ends', [((x, x + .012), (Y1 - .24, Y1), (F0 + 1.24, F0 + 1.32)) for x in (-.92, -.312)], GREEN, .5)
for i in range(7): x = -.90 + i * .0785; t = .012 if i in (3, 6) else 0; o = box(f'Room_Folder_{i}', (x, x + .072), (Y1 - .235 + t, Y1 - .02), (F0 + 1.242, F0 + 1.545), BLUE, .003); o['size'] = .4; picture(f'spine{i * 3 % 4}', V((x + .001, Y1 - .2365 + t, F0 + 1.245)), X_, Z_, .070, .296)
picture('sign', V((-.12, Y1 - .004, F0 + 1.36)), X_, Z_, .16, .16, DISC); spin('Sign_Plate', [(V((-.04, Y1, F0 + 1.44)), -Y_, .082)], [(1, 0), (1, .035)], CREAM, 28, .3); picture('clock', V((.52, Y1 - .034, F0 + 1.33)), X_, Z_, .22, .22, DISC); spin('Clock_Case', [(V((.63, Y1, F0 + 1.44)), -Y_, .118)], [(1, 0), (1, .29), (.95, .31), (.93, .255)], PADS, 32, .3)
box('Room_Switches', (.16, .31), (Y1 - .07, Y1), (F0 + 1.28, F0 + 1.57), PADS, .006); picture('switch', V((.164, Y1 - .0715, F0 + 1.285)), X_, Z_, .142, .278)
q = V((-.62, D0 + .74, F0 + 1.30)); wires('Room_Work_Lamp_Arm', [bend([V((xl, D0 + .70, F0 + 1.66)), V((xl + .16, D0 + .71, F0 + 1.66)), q + V((-.03, 0, .16))], .05)], .008, STEEL, .3, 8); spin('Work_Lamp', [(q, V((-.25, .1, 1)), .058)], [(1.0, 0), (.98, .1), (.72, 1.1), (.55, 1.5), (.42, 1.6), (.42, 2.5), (.2, 2.6)], OLIVE, 24, .3)
# ---- chairs: high blue back, armrests, pedestal on a frame over the floor rails [109]
OP = ((-.08, Y1 - .80, F0 + .45), (-.18, D0 + .26, F0 + .45))
for i, (c, turn) in enumerate(zip(OP, (0, 90))):
    q = Matrix.Translation((c[0], c[1], F0)) @ Matrix.Rotation(math.radians(turn), 4, 'Z'); n = f'Room_Chair_{i}_'
    back = prism(n + 'Back', fillet([(-.205, .50), (.205, .50), (.225, .72), (.175, 1.10), (-.175, 1.10), (-.225, .72)], .07), 'y', -.300, -.215, CLOTH, .030); back.modifiers['Bevel'].segments = 4; seat = prism(n + 'Seat', rect((-.235, .235), (-.225, .225), .08), 'z_', .380, .465, CLOTH, .032); seat.modifiers['Bevel'].segments = 4
    o = [back, seat, prism(n + 'Shell', rect((-.225, .225), (-.215, .215), .08), 'z_', .340, .392, PADS, .008), prism(n + 'Back_Shell', fillet([(-.190, .52), (.190, .52), (.205, .72), (.160, 1.07), (-.160, 1.07), (-.205, .72)], .06), 'y', -.318, -.290, PADS, .008), prism(n + 'Bar', fillet([(-.10, .345), (-.335, .345), (-.335, .75), (-.305, .75), (-.305, .372), (-.10, .372)], .03, 3), 'x', -.035, .035, STEEL, .002),
         lathe(n + 'Stem', [(.095, .034), (.095, .046), (.045, .060), (.045, .20), (.036, .205), (.036, .29), (.090, .30), (.090, .340)], (0, 0, 0), PADS, 20, 'z'), boxes(n + 'Frame', [((-.30, .30), (y, y + .035), (.009, .036)) for y in (-.155, .120)] + [((-.06, .06), (-.13, .13), (.012, .034))], STEEL, .4), boxes(n + 'Slide', [((-.14, .14), (y, y + .03), (.290, .345)) for y in (-.12, .09)], STEEL, .4),
         boxes(n + 'Arms', [((s * .262 - .012, s * .262 + .012), (-.285, -.255), (.40, .635)) for s in (-1, 1)] + [((min(s * .20, s * .274), max(s * .20, s * .274)), (-.285, -.255), (.40, .43)) for s in (-1, 1)], PADS, .3), wires(n + 'Lever', [[(.12, .05, .325), (.25, .08, .315)], [(.12, -.05, .325), (.24, -.04, .315)]], .007, BLACK, .15, 6)]
    for s in (-1, 1): r = prism(f'{n}Arm_{s}', rect((s * .262 - .028, s * .262 + .028), (-.285, .035), .02), 'z_', .625, .660, PADS, .010); r['size'] = .4; o.append(r)
    for k in o: k.data.transform(q)
for n, k, m, s in (('Sets', 'olive', OLIVE, 1), ('Sets_Brown', 'brown', BROWNISH, 1), ('Units', 'grey', CREAM, 1), ('Bars', 'bar', PADS, .3), ('Dark', 'black', BLACK, .05), ('Trays', 'cream', CREAM, .6)): rb(n, PK[k], m, s)
spin('Knobs', KNOB, [(1.12, 0), (1.12, .38), (.78, .46), (.66, 1.45)], BLACK, 10); boxes('Room_Knob_Marks', [tuple((a - e, a + e) for a, e in zip(c + d * (r * 1.46) + Z_ * (r * .38), (.0008 if abs(d.x) > .5 else r * .07, .0008 if abs(d.y) > .5 else r * .07, r * .30))) for c, d, r in KNOB if r > .006], WHITE, .02)
spin('Plugs', METAL_, [(1.2, 0), (1.2, .32), (1.0, .36), (.90, 1.18)], STEEL, 10); spin('Boots', BOOT, [(.86, 1.0), (.84, 1.7), (.50, 2.4)], BLACK, 8); spin('Sockets', SOCK, [(1, 0), (1, .5), (.62, .55), (.56, .12)], BLACK, 10); wires('Room_Cables', WIRE, .0075, BLACK, .4, 6); wires('Room_Cables_Thin', WIRE2, .0048, BLACK, .3, 5); studs('Room_Bolts', BOLT, .0065, .005, STEEL, 6, .02)
me = bpy.data.meshes.new('Room_Fronts'); me.from_pydata([tuple(p) for q in FACE for p, _ in q], [], [tuple(range(k, k + len(q))) for k, q in zip([sum(len(a) for a in FACE[:i]) for i in range(len(FACE))], FACE)]); me.materials.append(RADIO); me.uv_layers.new(name='dial').data.foreach_set('uv', [c for q in FACE for _, uv in q for c in uv]); o = bpy.data.objects.new('Room_Fronts', me); col.objects.link(o); o['size'] = 2
