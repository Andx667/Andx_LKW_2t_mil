"""Command post: cabin FM I on the flatbed, run by build_unimog.py after body_flatbed.py with a copy of its variables. The cabin's style and many helpers come from the KAT1's FM2 (shelter.py), all sizes measured again.
Outer size 2.99 x 2.05 x 1.825 m over the castings (maker's data for the FM 1), places on the rear from refs/ulrich_fm1 085 and 020 (straight views, 536 px/m), on the side from 008, chains and stands from ulrich_fm1_sea 121 to 124, front from 037, 121, 131, set up from 070, 107, 109, 110.
Built 7 cm narrower than the real one: the bed of the model leaves less room beside it than the photos show, and the chains have to fit between wall and side board.
Parts: fm1 = shell with everything fixed; fm1_door; fm1_ladder and fm1_rail (its handrail); fm1_masts, fm1_mast_1 to 4, _rods, _cable = whips and telescopic masts, fm1_legs and fm1_feet = supports, all only while set up; fm1_room = inside (cabin_fm1_room.py). Names: Room_ = inside."""
import ast
import radio_panels as RP
V = Vector; W, H, A_, B_, FL, TH = .990, 1.825, -2.720, .270, 1.290, .050; K_ = W / 1.025
use = lambda n, c, r=.6: bpy.data.materials.get(n) or mat(n, c, r)
MINT = use('Mint', (.33, .47, .33)); YELLOW = use('Button_Yellow', (.7, .5, .02)); PLUG = use('Panel_Brown', (.08, .078, .052), .55); ALU = use('Alu', (.45, .45, .43), .4); STEEL = use('Gun_Steel', (.15, .148, .143), .4); KSD = ((-1, 'L'), (1, 'R'))
since = names()


def plates(name, items, m=DARK, s=None):
    """flat shapes in one mesh: (corner points, thickness as a vector)"""
    v, f = [], []
    for pts, d in items:
        n = len(pts); k = len(v); v += [V(p) for p in pts] + [V(p) + V(d) for p in pts]; f += [tuple(range(k, k + n)), tuple(range(k + n, k + 2 * n))] + [(k + i, k + (i + 1) % n, k + n + (i + 1) % n, k + n + i) for i in range(n)]
    o = mesh(name, v, f, m); return small(o, s) if s else o


def wires(name, lines, r, m=DARK, s=.1, n=4):
    """thin bars, chains and loops in one mesh, n-sided"""
    v, f = [], []
    for pts in lines:
        P = [V(p) for p in pts]; k = len(v)
        for i, p in enumerate(P):
            q = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized().to_track_quat('Z', 'Y'); v += [p + q @ V((r * math.cos(2 * math.pi * j / n), r * math.sin(2 * math.pi * j / n), 0)) for j in range(n)]
        f += [(k + i * n + j, k + i * n + (j + 1) % n, k + (i + 1) * n + (j + 1) % n, k + (i + 1) * n + j) for i in range(len(P) - 1) for j in range(n)] + [tuple(range(k, k + n)), tuple(range(k + (len(P) - 1) * n, k + len(P) * n))]
    o = small(mesh(name, v, f, m), s)
    if n > 5:
        for p in o.data.polygons: p.use_smooth = len(p.vertices) == 4
    return o


wires = noted(wires)


def flat(name, v, f, m, s):
    """faces as given: mesh() would turn single faces at will"""
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in v], [], f); me.materials.append(m); o = bpy.data.objects.new(name, me); col.objects.link(o); o['size'] = s; return o


def carve(o, tool):
    """cut away, the new faces take the material of the tool"""
    q = o.modifiers.new('b', 'BOOLEAN'); q.operation = 'DIFFERENCE'; q.object = tool; q.solver = 'EXACT'; q.material_mode = 'TRANSFER'
    if len(o.modifiers) > 1: bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_move_to_index(modifier='b', index=0)
    bpy.context.view_layer.update(); bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='b'); bpy.data.objects.remove(tool)


ux = lambda u: u * K_ - W                                      # u: metres from the left edge of the rear photo
at = lambda u, z, d=0.: (ux(u), A_ - d, FL + z)                # z above the cabin's lower edge, d: how far it stands out
def panel(name, u, z, d, r=.02, m=GREEN, bevel=.006, base=0.):
    """plate with round corners on the rear"""
    return prism(name, rect([ux(k) for k in u], [FL + k for k in z], r), 'y', A_ - d, A_ - base + .01, m, bevel)


def opening(k, r, m, y0=.3, y1=.3): return prism('Tool', rect([ux(v) for v in k[0]], [FL + v for v in k[1]], r), 'y', A_ - y0, A_ + y1, m)
def seam(name, u, z, r, d, m=BLACK, rad=.0035): return tube(name, [(x, A_ - d, y) for x, y in rect([ux(k) for k in u], [FL + k for k in z], r)], rad, m, True, 1)


# ---- shell: sandwich panels, edge profiles, rivets, corner castings with one opening each side and four sunk bolts [085, sea 121, 124]
DOOR, PANE = ((.510, 1.494), (.105, 1.748)), ((.800, 1.233), (1.240, 1.474))      # openings of door and window
shell = box('Fm1_Shell', (-W, W), (A_, B_), (FL + .01, FL + H), GREEN, 0)
carve(shell, box('Tool', (-W + TH, W - TH), (A_ + TH, B_ - TH), (FL + .06, FL + H - TH), MINT, 0)); carve(shell, opening(DOOR, .11, DARK, .3, .2)); E_ = .032
for s, n in KSD:
    X = (min(s * (W - .01), s * (W + .003)), max(s * (W - .01), s * (W + .003))); boxes(f'Fm1_Edges_{n}', [(X, (A_ + .12, B_ - .12), (FL + z, FL + z + E_)) for z in (H - E_ - .001, .011)] + [(X, (y, y + E_), (FL + .13, FL + H - .13)) for y in (A_ + .001, B_ - E_ - .001)], GREEN, .8)
    ys = [A_ + .20 + i * (2.59 / 22) for i in range(23)]
    studs(f'Fm1_Rivets_{n}', [((s * (W + .003), y, FL + z), (s, 0, 0)) for y in ys for z in (H - .016, .027)] + [((s * (W + .003), y, FL + .20 + i * .118), (s, 0, 0)) for y in (A_ + .017, B_ - .017) for i in range(13)] + [((s * W, y + (i % 2) * .012, FL + .10 + i * .0775), (s, 0, 0)) for y in (A_ + .98, A_ + 1.02, A_ + 1.97, A_ + 2.01) for i in range(22)], .0055, .0025, GREEN, 6, .09)
    # lashing rings low on the side, sunk into a round plate, and one small eye [sea 122]
    for i, y in enumerate((A_ + .74, B_ - .66)):
        lathe(f'Fm1_Lash_{n}{i}', [(.062, 0), (.062, s * .004), (.050, s * .005), (.047, s * .001), (.004, s * .001)], (s * W, y, FL + .30), GREEN, 28, 'x')['size'] = .3; wires(f'Fm1_Lash_Bar_{n}{i}', [bend([(s * (W + .002), y - .030, FL + .292), (s * (W + .010), y - .026, FL + .278), (s * (W + .010), y + .026, FL + .278), (s * (W + .002), y + .030, FL + .292)], .01)], .005, DARK, .15, 6)
        studs(f'Fm1_Lash_Bolts_{n}{i}', [((s * (W + .004), y + .055 * math.cos(a), FL + .30 + .055 * math.sin(a)), (s, 0, 0)) for a in (math.pi * (.25 + k / 2) for k in range(4))], .005, .003, DARK, 6, .08)
boxes('Fm1_Edges_Top', [((min(s * (W - E_), s * (W - .001)), max(s * (W - E_), s * (W - .001))), (A_ + .12, B_ - .12), (FL + H - .01, FL + H + .003)) for s in (-1, 1)] + [((-W + .12, W - .12), (y, y + E_), (FL + H - .01, FL + H + .003)) for y in (A_ + .001, B_ - E_ - .001)], GREEN, .8)
boxes('Fm1_Edges_Rear', [((-W + .12, W - .12), (A_ - .003, A_ + .01), (FL + H - E_ - .001, FL + H - .001)), ((-W + .001, -W + E_), (A_ - .003, A_ + .01), (FL + .13, FL + H - .13)), ((W - E_, W - .001), (A_ - .003, A_ + .01), (FL + .13, FL + H - .13))], GREEN, .8)
studs('Fm1_Rivets_Rear', [((x, A_ - .003, FL + H - .016), (0, -1, 0)) for x in [-.80 + i * .1 for i in range(17)]] + [((s * (W - .016), A_ - .003, FL + .20 + i * .118), (0, -1, 0)) for s in (-1, 1) for i in range(13)], .0055, .0025, GREEN, 6, .09)
studs('Fm1_Rivets_Top', [((s * (W - .016), y, FL + H + .003), (0, 0, 1)) for s in (-1, 1) for y in ys[::2]] + [((x, y, FL + H), (0, 0, 1)) for y in (A_ + 1.0, A_ + 1.99) for x in [-.85 + i * .1 for i in range(18)]], .0055, .0025, GREEN, 6, .09)
castings, slots, bolts = [], [], []
for s in (-1, 1):
    for y, e in ((A_, -1), (B_, 1)):
        for z in (0, 1):
            zz = (FL + H - .130, FL + H + .010) if z else (FL - .004, FL + .130); castings.append(((min(s * (W - .165), s * (W + .010)), max(s * (W - .165), s * (W + .010))), (min(y + e * .010, y - e * .165), max(y + e * .010, y - e * .165)), zz)); m = sum(zz) / 2 - .008
            slots += [((s * (W - .078), y + e * .0112, m), (0, e, 0)), ((s * (W + .0112), y - e * .078, m), (s, 0, 0))] + [((s * (W - .078), y - e * .078, FL + H + .0112), (0, 0, 1))] * z
            bolts += [((s * (W - .150 + k * .048), y + e * .010, zz[1] - .016), (0, e, 0)) for k in range(4)] + [((s * (W + .010), y - e * (.150 - k * .048), zz[1] - .016), (s, 0, 0)) for k in range(4)]
for i, (x, y, z) in enumerate(castings): box(f'Fm1_Corner_{i}', x, y, z, DARK, .009)['size'] = .6
v, f, rims = [], [], []
for c, d in slots:
    q = V(d).to_track_quat('Z', 'Y'); k = len(v); ring = [V((.021 * math.cos(t), .021 * math.sin(t) + (.018 if math.sin(t) >= 0 else -.018), 0)) for t in (2 * math.pi * (i + .5) / 20 for i in range(20))]; v += [V(c) + q @ p for p in ring]; f.append(tuple(range(k, k + 20))); rims.append([V(c) + q @ (p * 1.10) for p in ring + ring[:1]])
flat('Fm1_Corner_Openings', v, f, BLACK, .3); wires('Fm1_Corner_Rims', rims, .003, DARK, .2, 4); studs('Fm1_Corner_Bolts', bolts, .0085, .002, ALU, 10, .09)
# roof: two handles and dark tread plates [008, 035; plates are a guess]
for i, y in enumerate((A_ + .78, B_ - .55)): wires(f'Fm1_Roof_Handle_{i}', [bend([(W - .07, y - .10, FL + H), (W - .07, y - .09, FL + H + .055), (W - .07, y + .09, FL + H + .055), (W - .07, y + .10, FL + H)], .035)], .008, DARK, .3, 6)
boxes('Fm1_Roof_Tread', [((W - .42, W - .12), (A_ + .25 + i * .34, A_ + .53 + i * .34), (FL + H, FL + H + .002)) for i in range(7)], BLACK, .5)
# ---- side boards of the bed without the rails that carry the canvas elsewhere [008, 022]
for s, n in KSD:
    for o in [o for o in col.objects if o.get('part') == f'flatbed_board_{n.lower()}' and not re.search('Rail|Post|Foot|Tape', o.name)]: c = o.copy(); c.data = o.data.copy(); c.name = 'Fm1_' + o.name; c['part'] = f'fm1_board_{n.lower()}'; col.objects.link(c)
# ---- stands with three fins on the bed at every corner [sea 121, 124]
for s, n in KSD:
    for y, e, k in ((A_, -1, 'A'), (B_, 1, 'F')):
        c = V((s * (W - .055), y - e * .060, 0)); o_ = [(-.125, -.105), (.095, -.105), (.095, .040), (.055, .080), (-.125, .080)]
        if e > 0: o_ = [(a, min(b, .058)) for a, b in o_]
        prism(f'Fm1_Stand_{n}{k}', [(c.x + s * a, c.y + e * b) for a, b in o_], 'z_', ZF + .002, ZF + .024, GREEN, .005); fins = []
        fin = lambda p, t, up: [V((*p, ZF + .022)), V((*(V(p) + V(t) * .040), ZF + .022)), V((*(V(p) + V(t) * .034), ZF + up * .7)), V((*(V(p) + V(t) * .010), ZF + up)), V((*p, ZF + up * .93))]
        for d in (-.085, .035): p = V((c.x + s * .072, c.y + e * d)); fins.append((fin(p, (s, 0), .150), (0, e * .010, 0)))
        if e < 0: p = V((c.x - s * .040, c.y + e * .073)); fins.append((fin(p, (0, e), .150), (s * .010, 0, 0)))
        plates(f'Fm1_Stand_Fins_{n}{k}', fins, GREEN, .5); lathe(f'Fm1_Stand_Pin_{n}{k}', [(.024, 0), (.024, .006), (.010, .008)], (c.x - s * .09, c.y - e * .06, ZF + .024), DARK, 12, 'z')['size'] = .15
# ---- chains from the upper castings to the bed: chain, rubber block, tensioner, long coil spring, hook [sea 122, 096, 136]
def tie(name, a, b):
    a, b = V(a), V(b); d = (b - a).normalized(); up = d.to_track_quat('Z', 'Y'); L_ = []; full = (b - a).length; put = lambda o, t: (o.data.transform(Matrix.Translation(a + d * (full * t)) @ up.to_matrix().to_4x4()), o)[1]
    for t0, t1 in ((.01, .345), (.395, .56), (.905, .985)):
        n = max(2, round((t1 - t0) * full / .040))
        for i in range(n): c = a + d * (full * (t0 + (t1 - t0) * (i + .5) / n)); e = up @ (V((.012, 0, 0)) if i % 2 else V((0, .012, 0))); L_.append([c - d * .025, c - d * .012 + e, c + d * .012 + e, c + d * .025, c + d * .012 - e, c - d * .012 - e, c - d * .025])
    wires(name, L_, .0048, DARK, .45, 5); q = box(name + '_Block', (-.019, .019), (-.034, .034), (-.062, .062), BLACK, .007); put(q, .37)['size'] = .4
    q = lathe(name + '_Tensioner', [(.008, -.075), (.014, -.070), (.014, -.030), (.010, -.026), (.010, .026), (.014, .030), (.014, .070), (.008, .075)], (0, 0, 0), DARK, 12, 'z'); put(q, .60)['size'] = .4; put(wires(name + '_Bar', [[(0, -.050, 0), (0, .050, 0)]], .006, DARK, .2, 6), .60); put(lathe(name + '_Knobs', [(.001, -.056), (.011, -.054), (.011, -.044), (.005, -.042), (.005, .042), (.011, .044), (.011, .054), (.001, .056)], (0, 0, 0), DARK, 10, 'y'), .60)['size'] = .12
    wires(name + '_Rod', [[a + d * (full * .60 + .070), a + d * (full * .665 + .004)]], .0075, DARK, .5, 8)      # thread between tensioner and spring
    t0, t1, N = .665, .885, 20; h = (t1 - t0) * full / 2; prof = [(.004, -h)]
    for i in range(N): z = -h + (i + .5) * 2 * h / N; w = h / N; r = .0205 + .003 * math.sin(math.pi * (i + .5) / N); prof += [(r - .008, z - w * .95), (r, z - w * .45), (r, z + w * .45), (r - .008, z + w * .95)]
    put(lathe(name + '_Spring', prof + [(.004, h)], (0, 0, 0), DARK, 14, 'z'), (t0 + t1) / 2)['size'] = .5; put(lathe(name + '_Caps', [(.004, -h - .012), (.021, -h - .010), (.021, -h + .012), (.018, -h + .014), (.018, h - .014), (.021, h - .012), (.021, h + .010), (.004, h + .012)], (0, 0, 0), BLACK, 14, 'z'), (t0 + t1) / 2)['size'] = .35
    wires(name + '_Hook', [bend([b - d * .03, b + V((0, 0, .022)), b + V((0, .018, .008)), b + V((0, .026, .020))], .012)], .007, DARK, .2, 6)


XC = W + .034
for s, n in KSD:
    for k, y0, y1 in (('A', A_ + .078, -1.780), ('F', B_ - .078, -.700)):
        tie(f'Fm1_Chain_{n}{k}', (s * (W + .020), y0, FL + H - .080), (s * XC, y1, ZF + .010)); boxes(f'Fm1_Chain_Eye_{n}{k}', [((min(s * (XC - .018), s * (XC + .018)), max(s * (XC - .018), s * (XC + .018))), (y1 - .045, y1 + .045), (ZF + .001, ZF + .005))], DARK, .15); wires(f'Fm1_Chain_Shackle_{n}{k}', [[(s * (W + .008), y0, FL + H - .062), (s * (W + .028), y0, FL + H - .070), (s * (W + .028), y0, FL + H - .096), (s * (W + .008), y0, FL + H - .104)]], .007, DARK, .2, 6)
# ---- right side: four steps to the roof that fold out [008: 10 cm wide, 15 cm high]
for i, (y, z) in enumerate(((A_ + .42, 1.54), (A_ + .19, 1.14), (A_ + .42, .74), (A_ + .19, .34))):
    boxes(f'Fm1_Step_Back_{i}', [((W, W + .010), (y - .072, y + .072), (FL + z - .085, FL + z + .085)), ((W + .010, W + .052), (y - .072, y - .064), (FL + z - .080, FL + z + .030)), ((W + .010, W + .052), (y + .064, y + .072), (FL + z - .080, FL + z + .030))], GREEN, .4)
    boxes(f'Fm1_Step_Tread_{i}', [((W + .020, W + .032), (y - .060, y + .060), (FL + z - .075, FL + z + .042))], GREEN, .4); boxes(f'Fm1_Step_Gap_{i}', [((W + .009, W + .0115), (y - .046, y + .046), (FL + z + .046, FL + z + .074))], BLACK, .2); studs(f'Fm1_Step_Bolts_{i}', [((W + .010, y + a, FL + z + .077), (1, 0, 0)) for a in (-.058, .058)], .007, .005)
# ---- rear: frame of the door, a thick round bar, open for a hand's breadth at the bottom [085, 101]
far = rect([ux(.463), ux(1.578)], [FL + .035, FL + 1.795], .15)      # 6 points a corner, the first one lower left
line_ = [(ux(1.40), FL + .035)] + far[6:] + far[:6] + [(ux(.64), FL + .035)]; tube('Fm1_Frame_Bar', [(x, A_ - .010, z) for x, z in line_], .016, GREEN, False, 3)['size'] = 1.5
panel('Fm1_Frame', (.452, 1.588), (.022, 1.806), .008, .16); carve(bpy.data.objects['Fm1_Frame'], opening(DOOR, .11, DARK))
panel('Fm1_Drip', (.80, 1.24), (1.800, 1.812), .030, .004, BLACK, .003)['size'] = .4
# row of eyes along the lower edge
EYES = (.47, .81, 1.14, 1.40, 1.74); boxes('Fm1_Eyes', [((ux(u) - .026, ux(u) + .026), (A_ - .016, A_ + .01), (FL + .018, FL + .058)) for u in EYES], DARK, .25); wires('Fm1_Eye_Bars', [[at(u + a, .022, .016), at(u + a, .026, .034), at(u + a, .052, .034), at(u + a, .054, .016)] for u in EYES for a in (-.013, .013)], .0045, DARK, .15, 5); studs('Fm1_Eye_Bolts', [(at(u, .040, .008), (0, -1, 0)) for u in (.64, .96, 1.26)], .013, .010, DARK, 8, .12)
# left: riveted plate with its drip bar, junction box, flap of the cable entry, two rings of the mast [085]
panel('Fm1_Plate_L', (.086, .420), (1.185, 1.600), .006, .008); studs('Fm1_Plate_L_Rivets', [(at(u, z, .006), (0, -1, 0)) for u in (.100, .406) for z in [1.205 + i * .042 for i in range(10)]] + [(at(.100 + i * .038, 1.200, .006), (0, -1, 0)) for i in range(1, 8)], .0055, .003, GREEN, 6, .09); box('Fm1_Drip_L', (ux(.045), ux(.262)), (A_ - .028, A_ + .005), (FL + 1.616, FL + 1.632), GREEN, .004)['size'] = .3
def flap(n, u, z, d=.050, cross=False, locks=2):
    """cover of the cable entries: case, lid with a pressed edge, hinge above, locks below"""
    panel(n + '_Case', (u[0] + .012, u[1] - .012), (z[0] + .010, z[1] - .004), d - .016, .010); panel(n + '_Lid', u, z, d, .014, bevel=.007, base=d - .022); tube(n + '_Hinge', [at(u[0] + .01, z[1] + .002, d - .010), at(u[1] - .01, z[1] + .002, d - .010)], .007, GREEN)['size'] = .4; c, q = sum(u) / 2, (z[0] + z[1]) / 2; a, b = (u[1] - u[0]) * .36, (z[1] - z[0]) * .36
    if cross: wires(n + '_Cross', [[at(c - e * a, q - b, d - .0015), at(c + e * a, q + b, d - .0015)] for e in (-1, 1)], .0075, GREEN, .5, 6)
    else: wires(n + '_Rib', [[at(c, z[0] + .02, d - .001), at(c, z[1] - .02, d - .001)]], .005, GREEN, .4, 6)
    studs(n + '_Rivets', [(at(e, z[0] + .03 + i * (z[1] - z[0] - .06) / 4, d), (0, -1, 0)) for e in (u[0] + .016, u[1] - .016) for i in range(5)], .0055, .003, GREEN, 6, .09)
    for i in range(locks): x = u[0] + (u[1] - u[0]) * ((i + .5) / locks if locks > 1 else .5); lathe(f'{n}_Lock_{i}', [(.018, .006), (.018, -.006), (.012, -.010), (.002, -.010)], at(x, z[0] + .032, d), ALU, 16, 'y')['size'] = .12
    boxes(n + '_Stay', [((ux(u[1]) - .002, ux(u[1]) + .012), (A_ - d + .004, A_ - .005), (FL + q - .10, FL + q + .10))], DARK, .2)


flap('Fm1_Flap_L', (.020, .432), (.224, .634)); box('Fm1_Socket_L', (ux(.272), ux(.382)), (A_ - .062, A_), (FL + 1.278, FL + 1.388), GREEN, .010)['size'] = .4; studs('Fm1_Socket_L_Bolts', [(at(u, z, .062), (0, -1, 0)) for u in (.286, .368) for z in (1.292, 1.374)], .006, .003, ALU, 8, .08); lathe('Fm1_Socket_L_Plug', [(.018, .004), (.018, -.026), (.014, -.030)], (ux(.327), A_ - .032, FL + 1.278), DARK, 14, 'z')['size'] = .12
MX, MY = ux(.114), A_ - .150      # axis of the left mast
def clamp(n, x, y, z, wall):
    """ring that holds a mast, with its arm to the wall at y = wall"""
    e = 1 if wall > y else -1; lathe(n + '_Ring', [(.050, -.024), (.062, -.024), (.062, .024), (.050, .024), (.050, -.024)], (x, y, z), GREEN, 28, 'z', caps=False)['size'] = .5; boxes(n + '_Arm', [((x - .028, x + .028), (min(y + e * .056, wall), max(y + e * .056, wall)), (z - .020, z + .020)), ((x - .058, x + .058), (min(wall - e * .010, wall), max(wall - e * .010, wall)), (z - .045, z + .045))], GREEN, .4)
    lathe(n + '_Screw', [(.009, -.095), (.009, -.060), (.004, -.058)], (x, y, z), DARK, 10, 'x')['size'] = .12; wires(n + '_Wing', [[(x - .092, y - .030, z), (x - .092, y + .030, z)]], .006, DARK, .12, 6)


for i, z in enumerate((1.147, .186)): clamp(f'Fm1_Clamp_{i}', MX, MY, FL + z, A_)
# right: three pressed covers behind the ladder, a box with a socket above, type plates below [020, 110]
panel('Fm1_Cover_0', (1.640, 2.010), (1.300, 1.640), .024, .014, bevel=.006); wires('Fm1_Cover_0_Cross', [[at(1.70, 1.35, .0235), at(1.95, 1.59, .0235)], [at(1.95, 1.35, .0235), at(1.70, 1.59, .0235)]], .007, GREEN, .5, 6); panel('Fm1_Cover_1', (1.640, 2.010), (.760, 1.230), .024, .014, bevel=.006); wires('Fm1_Cover_1_Cross', [[at(1.70, .82, .0235), at(1.95, 1.17, .0235)], [at(1.95, .82, .0235), at(1.70, 1.17, .0235)]], .007, GREEN, .5, 6)
flap('Fm1_Flap_R', (1.622, 2.030), (.224, .690), .050, True); studs('Fm1_Cover_Rivets', [(at(u, z, .024), (0, -1, 0)) for u in (1.655, 1.995) for z in (1.32, 1.42, 1.52, 1.62, .78, .89, 1.0, 1.11, 1.21)], .0055, .003, GREEN, 6, .09); boxes('Fm1_Type_Plates', [((ux(a), ux(a + .115)), (A_ - .003, A_), (FL + .145, FL + .195)) for a in (1.655, 1.790)], ALU, .15); boxes('Fm1_Type_Lines', [((ux(a + .010), ux(a + .010 + w)), (A_ - .0036, A_ - .002), (FL + z, FL + z + .003)) for a in (1.655, 1.790) for z, w in ((.183, .06), (.173, .09), (.163, .075), (.153, .09))], BLACK, .1)
box('Fm1_Drip_R', (ux(1.595), ux(2.030)), (A_ - .024, A_ + .005), (FL + 1.652, FL + 1.668), GREEN, .004)['size'] = .3
# angled feet of the two whip antennas on the upper corners: they stay, the whips only stand while set up [085]
FEET = (.318, 1.882)
for i, u in enumerate(FEET): x = ux(u); prism(f'Fm1_Antenna_Box_{i}', [(A_, FL + 1.800), (A_ - .135, FL + 1.800), (A_ - .135, FL + 1.545), (A_ - .070, FL + 1.450), (A_, FL + 1.450)], 'x', x - .054, x + .054, GREEN, .008); studs(f'Fm1_Antenna_Box_Bolts_{i}', [((x + s * .054, A_ - .03, FL + z), (s, 0, 0)) for s in (-1, 1) for z in (1.49, 1.76)], .006, .004); lathe(f'Fm1_Antenna_Foot_{i}', [(.040, 0), (.040, .016), (.031, .022), (.031, .040), (.036, .045), (.031, .055), (.024, .060), (.020, .072), (.004, .074)], (x, A_ - .078, FL + 1.800), BLACK, 20, 'z')['size'] = .3
# ---- front wall, seen above and behind the cab: louvre, black hinged cover, riveted plates, post of the second mast, antenna box, holders [037, 121, 131, sea 008]
plate_ = lambda n, x, z, d, m=GREEN: box(n, x, (B_ - .01, B_ + d), (FL + z[0], FL + z[1]), m, .003)
plate_('Fm1_Louvre_Plate', (.22, .74), (1.42, 1.70), .006); plates('Fm1_Louvre_Slats', [([(.27, B_ + .006, FL + z), (.69, B_ + .006, FL + z), (.69, B_ + .026, FL + z - .014), (.27, B_ + .026, FL + z - .014)], (0, 0, .003)) for z in (1.470 + i * .025 for i in range(9))], GREEN, .4); boxes('Fm1_Louvre_Dark', [((.27, .69), (B_ + .005, B_ + .0075), (FL + 1.455, FL + 1.680))], BLACK, .4)
plate_('Fm1_Front_Plate', (-.62, -.30), (1.42, 1.70), .006); plate_('Fm1_Front_Plate_Low', (-.36, .02), (.76, 1.36), .005); plate_('Fm1_Front_Cover', (-.24, -.03), (1.44, 1.69), .028, BLACK)['size'] = .4; tube('Fm1_Front_Cover_Hinge', [(-.23, B_ + .022, FL + 1.695), (-.04, B_ + .022, FL + 1.695)], .007, DARK)['size'] = .2
plate_('Fm1_Heater', (-.35, -.01), (.44, .72), .030, BLACK)['size'] = .5; plates('Fm1_Heater_Slats', [([(-.30, B_ + .030, FL + z), (-.20, B_ + .030, FL + z), (-.20, B_ + .042, FL + z - .012), (-.30, B_ + .042, FL + z - .012)], (0, 0, .002)) for z in (.50, .53, .56, .59)], DARK, .2)
studs('Fm1_Front_Bolts', [((x, B_ + .006, FL + z), (0, 1, 0)) for x0, x1, z0, z1 in ((.235, .725, 1.435, 1.685), (-.605, -.315, 1.435, 1.685)) for x in [x0 + (x1 - x0) * i / 5 for i in range(6)] for z in (z0, z1)] + [((x, B_ + .005, FL + z), (0, 1, 0)) for x in (-.345, .005) for z in [.79 + i * .09 for i in range(7)]], .006, .003, GREEN, 6, .09)
box('Fm1_Front_Drip', (-W + .19, W - .19), (B_ - .005, B_ + .022), (FL + H - .052, FL + H - .032), GREEN, .004); box('Fm1_Post', (.045, .135), (B_, B_ + .028), (FL + .50, FL + H + .115), GREEN, .006); box('Fm1_Post_Head', (.030, .150), (B_ - .02, B_ + .040), (FL + H + .100, FL + H + .170), GREEN, .008)['size'] = .5
FX = -.815; box('Fm1_Front_Box', (FX - .052, FX + .052), (B_, B_ + .055), (FL + 1.44, FL + 1.76), GREEN, .010)['size'] = .5
for s in (-1, 1):
    for z in (.95, 1.33): boxes(f'Fm1_Holder_{s}{z}', [((s * .90 - .030, s * .90 + .030), (B_, B_ + .008), (FL + z - .035, FL + z + .035)), ((s * .90 - .022, s * .90 + .022), (B_ + .008, B_ + .040), (FL + z - .006, FL + z + .006))], GREEN, .3)
wires('Fm1_Front_Cables', [bend([(-.02, B_ + .012, FL + .70), (.015, B_ + .012, FL + .80), (.018, B_ + .012, FL + 1.30), (.022 + i * .006, B_ + .014, FL + 1.70), (.040, B_ + .018, FL + H + .06)], .05) for i in range(2)], .0055, BLACK, .5, 6)
for o in col.objects:
    if o.name not in since and not o.name.startswith(('Fm1_Board', 'Fm1_Latch')) and o.get('part') is None: o['part'] = 'fm1'
since = names()
# ---- door: leaf, raised upper field, window with its frame, louvres, handle, lock, loops, three hinges [085]
KEEP = (PANE, .055, BLACK)
panel('Fm1_Door_Leaf', (.500, 1.504), (.093, 1.758), .024, .11, bevel=.006); seam('Fm1_Door_Seam', (.497, 1.507), (.090, 1.761), .112, .010); panel('Fm1_Door_Field', (.630, 1.386), (1.035, 1.600), .030, .09, bevel=.005); panel('Fm1_Door_Window_Frame', (.744, 1.267), (1.207, 1.526), .050, .095, use('Panel_Brown', (0, 0, 0)), .010); panel('Fm1_Door_Window_Rubber', (.775, 1.255), (1.222, 1.500), .055, .080, BLACK, .005)
panel('Fm1_Door_Lining', (.522, 1.482), (.115, 1.736), -.020, .10, PLUG, .006, -.052)
for n in ('Leaf', 'Field', 'Window_Frame', 'Window_Rubber', 'Lining'): carve(bpy.data.objects['Fm1_Door_' + n], opening(*KEEP))
prism('Fm1_Door_Pane', rect([ux(k) for k in (.795, 1.238)], [FL + k for k in (1.235, 1.479)], .055), 'y', A_ - .030, A_ - .0295, GLASS, 0); boxes('Fm1_Door_Window_Bar', [((ux(1.008), ux(1.022)), (A_ - .052, A_ - .020), (FL + 1.236, FL + 1.478))], GREEN, .3); boxes('Fm1_Door_Window_Clips', [((ux(u) - .012, ux(u) + .012), (A_ - .042, A_ - .028), (FL + 1.36, FL + 1.40)) for u in (.722, 1.289)], DARK, .15); lathe('Fm1_Door_Window_Knob', [(.012, 0), (.012, -.012), (.002, -.014)], at(.825, 1.345, .030), DARK, 12, 'y')['size'] = .1
panel('Fm1_Door_Louvre', (.832, 1.183), (1.082, 1.194), .034, .006, bevel=.002); plates('Fm1_Door_Louvre_Slats', [([at(a, z, .034), at(a + .122, z, .034), at(a + .122, z - .010, .044), at(a, z - .010, .044)], (0, 0, .003)) for a in (.862, 1.028) for z in (1.168, 1.146, 1.124)], GREEN, .25); boxes('Fm1_Door_Louvre_Dark', [((ux(a), ux(a + .122)), (A_ - .0355, A_ - .033), (FL + z - .009, FL + z - .002)) for a in (.862, 1.028) for z in (1.168, 1.146, 1.124)], BLACK, .15); studs('Fm1_Door_Louvre_Bolts', [(at(u, z, .034), (0, -1, 0)) for u in (.845, .93, 1.008, 1.085, 1.170) for z in (1.092, 1.184)], .005, .003, GREEN, 6, .07)
lathe('Fm1_Door_Handle_Hub', [(.020, .004), (.020, -.020), (.014, -.026)], at(.600, .860, .024), DARK, 16, 'y')['size'] = .2; wires('Fm1_Door_Handle', [bend([at(.600, .860, .046), at(.600, .860, .062), at(.585, .915, .066)], .015)], .008, DARK, .4, 8); tube('Fm1_Door_Handle_Grip', [at(.586, .905, .066), at(.570, 1.035, .066)], .013, BLACK, res=3)['size'] = .4; box('Fm1_Door_Lock', (ux(.662), ux(.700)), (A_ - .044, A_ - .02), (FL + .580, FL + .648), DARK, .010)['size'] = .25
wires('Fm1_Door_Loops', [bend([at(u - .032, z, .022), at(u - .030, z, .040), at(u + .030, z, .040), at(u + .032, z, .022)], .01) for u in (.888, 1.168) for z in (.694, .149)], .006, DARK, .2, 6); boxes('Fm1_Door_Catches', [((ux(u) - .011, ux(u) + .011), (A_ - .034, A_ - .02), (FL + .695, FL + .765)) for u in (.715, 1.345)], DARK, .2); studs('Fm1_Door_Catch_Bolts', [(at(u, z, .034), (0, -1, 0)) for u in (.715, 1.345) for z in (.708, .752)], .006, .004, ALU, 8, .07)
for i, z in enumerate((1.524, .946, .349)): plates(f'Fm1_Door_Hinge_{i}', [([at(1.405, z + .012, .024), at(1.425, z + .034, .024), at(1.545, z + .040, .024), at(1.545, z - .040, .024), at(1.425, z - .034, .024), at(1.405, z - .012, .024)], (0, -.012, 0))], DARK, .4); tube(f'Fm1_Door_Hinge_Pin_{i}', [at(1.548, z - .050, .030), at(1.548, z + .050, .030)], .012, DARK)['size'] = .3; studs(f'Fm1_Door_Hinge_Bolts_{i}', [(at(u, z + e, .036), (0, -1, 0)) for u in (1.432, 1.500) for e in (-.020, .020)], .008, .005, DARK, 6, .08)
# its inner side: grey-brown lining with rubber, plates, bar across, papers [109, 101, 070]
i0 = A_ + .052; tube('Fm1_Door_In_Rubber', [(x, i0 - .012, z) for x, z in rect([ux(.517), ux(1.487)], [FL + .110, FL + 1.741], .10)], .010, BLACK, True, 2)['size'] = 1; sides_ = lambda u, z, y, r=.05: [(x, y, k) for x, k in rect([ux(a) for a in u], [FL + a for a in z], r)]
tube('Fm1_Door_In_Frame', sides_((.76, 1.27), (1.20, 1.515), i0 + .004, .07), .011, PLUG, True, 2)['size'] = .6; prism('Fm1_Door_In_Vent', rect([ux(.86), ux(1.16)], [FL + 1.06, FL + 1.17], .01), 'y', i0 - .01, i0 + .014, PLUG, .003)['size'] = .4; boxes('Fm1_Door_In_Vent_Slots', [((ux(.88), ux(1.14)), (i0 + .0135, i0 + .015), (FL + z, FL + z + .007)) for z in (1.078, 1.096, 1.114, 1.132, 1.150)], BLACK, .15)
boxes('Fm1_Door_In_Yellow', [((ux(.98), ux(1.20)), (i0 - .001, i0 + .0015), (FL + .66, FL + .86))], YELLOW, .3); boxes('Fm1_Door_In_Yellow_Text', [((ux(1.00), ux(1.00 + w)), (i0 + .001, i0 + .0022), (FL + z, FL + z + .005)) for z, w in ((.838, .15), (.820, .17), (.802, .12), (.784, .16), (.766, .17), (.748, .09), (.725, .16), (.707, .14), (.689, .17))], BLACK, .1); boxes('Fm1_Door_In_White', [((ux(.70), ux(.80)), (i0 - .001, i0 + .0015), (FL + .74, FL + .87))], WHITE, .2)
wires('Fm1_Door_In_Bar', [bend([(ux(1.40), i0, FL + .20), (ux(1.38), i0 + .040, FL + .24), (ux(.68), i0 + .040, FL + .97), (ux(.66), i0, FL + .99)], .03)], .011, PLUG, .6, 8); lathe('Fm1_Door_In_Hub', [(.026, 0), (.026, .014), (.012, .018), (.012, .040), (.004, .042)], (ux(.600), i0, FL + .860), DARK, 18, 'y')['size'] = .2; wires('Fm1_Door_In_Handle', [[(ux(.600), i0 + .034, FL + .860), (ux(.600), i0 + .040, FL + 1.00)]], .009, BLACK, .3, 8); wires('Fm1_Door_In_Rods', [[(ux(.600), i0 + .010, FL + .88), (ux(.600), i0 + .010, FL + 1.66)], [(ux(.600), i0 + .010, FL + .84), (ux(.600), i0 + .010, FL + .19)]], .006, ALU, .3, 6)
part('fm1_door', since); since = names()
# ---- ladder with six steps, stowed in front of the covers on the right; set up it hooks over the bed's edge and leans, its steps are level then and slope while stowed [085, 109]
LX, LY, LZ, LEAN = (ux(1.600), ux(2.090)), .100, (-.010, 1.660), 34.0; ST = [.115 + i * .297 for i in range(6)]
for i, (x, e) in enumerate(zip(LX, (1, -1))):
    prism(f'Ladder_Post_{i}', [(A_ - LY, FL + LZ[0]), (A_ - LY - .052, FL + LZ[0]), (A_ - LY - .052, FL + LZ[1]), (A_ - LY, FL + LZ[1] - .02)], 'x', x - .006, x + .006, GREEN, .002); boxes(f'Ladder_Flanges_{i}', [((min(x, x + e * .022), max(x, x + e * .022)), (A_ - LY - k - .005, A_ - LY - k), (FL + LZ[0], FL + LZ[1] - .02)) for k in (0, .047)], GREEN, 1)
    studs(f'Ladder_Bolts_{i}', [((x - e * .006, A_ - LY - .026 + a, FL + z + .03), (-e, 0, 0)) for z in ST for a in (-.013, .013)], .007, .005, DARK, 6, .09); boxes(f'Ladder_Feet_{i}', [((x - .012, x + .012), (A_ - LY - .056, A_ - LY + .004), (FL + LZ[0] - .012, FL + LZ[0] + .010))], BLACK, .2)
for i, z in enumerate(ST):
    d = .150; x = (LX[0] + .006, LX[1] - .006); q = Matrix.Translation(V((0, A_ - LY + .010, FL + z + .03))) @ Matrix.Rotation(math.radians(LEAN), 4, 'X'); n = 13; w = (x[1] - x[0]) / n; teeth = []
    for k in range(n): teeth += [((x[0] + (k + .18) * w, x[0] + (k + .82) * w), (y0, y0 + .008), (.004, .012)) for y0 in (-d + .004, -.012)]
    parts_ = (boxes(f'Ladder_Step_{i}', [(x, (-d, .0), (-.004, .004)), (x, (-d, -d + .005), (-.034, .004)), (x, (-.005, 0), (-.034, .004))], GREEN, 1), boxes(f'Ladder_Teeth_{i}', teeth, GREEN, .12), boxes(f'Ladder_Slots_{i}', [((x[0] + (k + .28) * w, x[0] + (k + .72) * w), (-d + .024, -.024), (.0038, .0052)) for k in range(n)], BLACK, .25))
    for o in parts_: o.data.transform(q)
boxes('Ladder_Hooks', [((x - .012, x + .012), (A_ - LY - .010, A_ - LY + .070), (FL + LZ[1] - .030, FL + LZ[1] - .014)) for x in LX], DARK, .3); boxes('Ladder_Rail_Brackets', [((LX[1] + .006, LX[1] + .036), (A_ - LY - .075, A_ - LY - .010), (FL + z - .022, FL + z + .022)) for z in (1.50, 1.09)], DARK, .3)
part('fm1_ladder', since); since = names()
RX, RY_ = LX[1] + .022, A_ - LY - .066; z0, z1 = FL + 1.50, FL + 1.09
wires('Rail_Bar', [bend([(RX, RY_, z0), (RX - .06, RY_ - .02, z0 + .012), (ux(1.665), RY_ - .02, FL + 1.335), (ux(1.615), RY_ - .02, FL + 1.26), (ux(1.615), RY_ - .02, FL + 1.17), (ux(1.68), RY_ - .02, z1 + .008), (RX - .06, RY_ - .02, z1), (RX, RY_, z1)], .05, 6), [(ux(1.886), RY_ - .02, FL + 1.44), (ux(1.886), RY_ - .02, z1 + .004)]], .013, GREEN, 1, 10); boxes('Rail_Joints', [((RX - .016, RX + .016), (RY_ - .016, RY_ + .016), (z - .030, z + .030)) for z in (z0, z1)], DARK, .2)
part('fm1_rail', since); since = names()
# holders on the wall that keep the ladder while it is stowed
boxes('Fm1_Ladder_Holders', [((x - .018, x + .018), (A_ - LY - .004, A_ + .004), (FL + z, FL + z + .012)) for x in LX for z in (.50, 1.48)] + [((x - .018, x + .018), (A_ - LY - .004, A_ - LY + .006), (FL + z, FL + z + .040)) for x in LX for z in (.50, 1.48)], DARK, .3); part('fm1', since); since = names()
# ---- masts and whips, only while set up: tubes that slide into each other, crank, head with four slanting rods and a whip [107, 109, 110]
def mast(n, x, y, z, winch):
    """from z upwards"""
    r, h, T_ = .046, 1.90, []
    for i in range(5): T_.append((r - i * .0065, z + (0 if i == 0 else h * 1.0 * i * .80), z + h + i * h * .80))
    for i, (q, a, b) in enumerate(T_):
        lathe(f'Mast_{n}_Tube_{i}', [(q, 0), (q, b - a)], (x, y, a), GREEN if i == 0 else DARK, 20, 'z'); lathe(f'Mast_{n}_Collar_{i}', [(q + .001, -.05), (q + .011, -.045), (q + .011, .010), (q + .001, .015)], (x, y, b), DARK, 20, 'z')['size'] = .4; boxes(f'Mast_{n}_Clip_{i}', [((x - .012, x + .012), (y - q - .032, y - q), (b - .040, b))], DARK, .15)
    top = T_[-1][2]; lathe(f'Mast_{n}_Head', [(.020, 0), (.034, .02), (.034, .10), (.024, .13), (.014, .17), (.010, .25)], (x, y, top), BLACK, 16, 'z')['size'] = .6
    o = tube(f'Mast_{n}_Whip', [(x, y, top + .22), (x, y, top + 1.05)], .007, DARK, res=1); o['size'] = 1.6; o = tube(f'Mast_{n}_Tip', [(x, y, top + 1.04), (x, y, top + 1.95)], .0045, DARK, res=1); o['size'] = 1.6
    o = wires(f'Mast_{n}_Rods', [[(x, y, top + .08), (x + 1.0 * math.cos(a), y + 1.0 * math.sin(a), top - .92)] for a in (math.pi * (.25 + k / 2) for k in range(4))], .0045, DARK, 1.6, 5)
    if winch: e = -1; box(f'Mast_{n}_Winch', (x - .062, x + .062), (y - .150, y - .040), (z + .32, z + .60), GREEN, .016); lathe(f'Mast_{n}_Hub', [(.026, 0), (.026, -.022), (.012, -.026), (.012, -.050)], (x - .062, y - .10, z + .50), DARK, 16, 'x')['size'] = .2; wires(f'Mast_{n}_Crank', [bend([(x - .110, y - .10, z + .50), (x - .118, y - .16, z + .53), (x - .200, y - .17, z + .535)], .02)], .009, DARK, .3, 8); lathe(f'Mast_{n}_Foot', [(.050, -.03), (.050, 0), (.046, .01)], (x, y, z), DARK, 20, 'z')['size'] = .3
    wires(f'Mast_{n}_Cable', [[V((x + (T_[0][0] + .012) * math.cos(t * 9), y + (T_[0][0] + .012) * math.sin(t * 9), z + .9 + t * (top - z - .9) )) for t in (i / 60 for i in range(61))]], .0045, BLACK, .5, 5)


RAISE = 1.90 * .80      # every section slides this far out of the one below
mast('L', MX, MY, FL + .110, True); mast('F', .090, B_ + .080, FL + .62, False)
clamp('Mast_F_Clamp_0', .090, B_ + .080, FL + 1.735, B_ + .028); clamp('Mast_F_Clamp_1', .090, B_ + .080, FL + 1.10, B_ + .028)
for i, u in enumerate(FEET):
    x, y, z = ux(u), A_ - .078, FL + 1.872; lathe(f'Whip_{i}_Base', [(.012, 0), (.014, .02), (.012, .10), (.009, .13), (.009, .17)], (x, y, z), BLACK, 14, 'z')['size'] = .3
    for k, (a, b, r) in enumerate(((.16, 1.10, .0065), (1.09, 2.10, .0045))): o = tube(f'Whip_{i}_{k}', [(x, y, z + a), (x, y, z + b)], r, DARK, res=1); o['size'] = 1.6
wires('Mast_Lead', [bend([(ux(.327), A_ - .032, FL + 1.250), (ux(.335), A_ - .036, FL + .98), (ux(.21), A_ - .075, FL + .82), (MX + .055, MY, FL + .74), (MX + .058, MY, FL + 1.05)], .08)], .006, BLACK, .4, 6)
for o in [o for o in col.objects if o.name not in since]:      # sections, so that the masts can rise
    k = re.match(r'Mast_[LF]_(?:(?:Tube|Collar|Clip)_(\d)|(Head)|(Whip|Tip|Rods)|(Cable))', o.name); o['part'] = 'fm1_masts' if not k or k[1] == '0' else f'fm1_mast_{k[1]}' if k[1] else 'fm1_mast_4' if k[2] else 'fm1_mast_rods' if k[3] else 'fm1_mast_cable'
since = names()
# ---- four supports under the bed, only while set up: square tube, inner tube with holes, round foot, spindle [070, 077, 078]
for s, n in KSD:
    for k, y in (('A', -2.700), ('F', .235)):
        x = s * 1.005; boxes(f'Leg_{n}{k}_Outer', [((x - .035, x + .035), (y - .035, y + .035), (.62, 1.150))], GREEN); boxes(f'Leg_{n}{k}_Inner', [((x - .026, x + .026), (y - .026, y + .026), (.030, .64))], DARK); boxes(f'Leg_{n}{k}_Holes', [((x + s * .0255, x + s * .0268) if s > 0 else (x - .0268, x - .0255), (y - .007, y + .007), (z, z + .014)) for z in (.12, .22, .32, .42, .52)], BLACK, .12)
        lathe(f'Leg_{n}{k}_Foot', [(.004, 0), (.085, 0), (.085, .008), (.030, .022), (.030, .034), (.004, .036)], (x, y, 0), GREEN, 24, 'z'); wires(f'Leg_{n}{k}_Pin', [bend([(x - .055, y, .70), (x + .055, y, .70), (x + .055, y - .03, .67)], .01)], .007, DARK, .2, 6); boxes(f'Leg_{n}{k}_Plate', [((x - .06, x + .06), (y - .05, y + .05), (1.140, 1.150))], GREEN, .4)
for o in [o for o in col.objects if o.name not in since]: o['part'] = 'fm1_feet' if re.search('Inner|Holes|Foot', o.name) else 'fm1_legs'
since = names()
exec(compile(open(os.path.join(HERE, 'cabin_fm1_room.py'), encoding='utf8').read(), 'cabin_fm1_room.py', 'exec')); part('fm1_room', since)
KP.update(fm1_board_l=KP['flatbed_board_l'], fm1_board_r=KP['flatbed_board_r'], fm1=(0, 0, FL), fm1_room=(0, 0, FL), **{'fm1_' + k: (0, 0, FL) for k in ('masts', 'mast_1', 'mast_2', 'mast_3', 'mast_4', 'mast_rods', 'mast_cable', 'legs', 'feet')}, fm1_raise=(0, 0, RAISE), fm1_door=(ux(1.548), A_ - .030, FL + .90), fm1_ladder=((LX[0] + LX[1]) / 2, A_ - LY, FL + LZ[1]), fm1_rail=(RX, RY_, FL + LZ[1]), fm1_ladder_set=(ux(1.0), A_ - .078, 1.394), fm1_lamp_1=(0, A_ + .95, FL + H - .22), fm1_lamp_2=(0, B_ - .80, FL + H - .22), **{f'fm1_op{i + 1}': p for i, p in enumerate(OP)})
