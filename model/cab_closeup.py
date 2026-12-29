"""Close-up parts of the cab, only for the nearest detail level (issue 8). Run by build_unimog.py with its variables, after all other parts, in a namespace of its own. After the KAT1's script of the same name.
Every part here carries 'fine'; the part it takes the place of carries 'coarse' and stays in the farther levels, which stay as light as before. Only parts of the truck: roofs and rear walls of the cab, horns, blue lights and loads are models of their own.
Shapes after the full-size photos refs/commons u435, sanitet and u1300, colours after refs/ulrich_krkw 070 to 076, 188, 356, 384; what they do not show is listed in PLAN.md under Estimates."""
DRIVE = re.compile(r'(Frame|Cross|Engine|Oil_Pan|Gearbox|Radiator|Exhaust|Silencer|Tank|Battery|Portal|Brake|Caliper|Spring|Damper|Brace|Axle|Diff|Torque|Track_Rod|Drag|Panhard|Stabiliser|Spare|Rear_|Hitch|Mark_|Front_Plate|Plate|Sign|Emblem|In_|Door_In_|Room_|Steering_|Needle_|Windscreen$|Door_Glass|Door_Mirror_Glass)')
OLD = {o.name: o for o in col.objects if o.type != 'EMPTY' and o.get('part', 'truck') == 'truck'}


def near(o): return min((o.matrix_world @ Vector(c)).y for c in o.bound_box) > .37
def new_name(n): m = re.match(r'(.+)_([LR])$', n); return f'{m[1]}_Fine_{m[2]}' if m else n + '_Fine'      # the side stays at the end: it decides the bone
def fine(o, *old):
    o['fine'] = 1; o['size'] = 9
    for n in old: OLD[n]['coarse'] = 1
    return o


def smooth(o, angle=35):
    for p in o.data.polygons: p.use_smooth = True
    o.data.set_sharp_from_angle(angle=math.radians(angle)); return o


def join(name, parts, m, *old):
    """(corners, faces) of many pieces in one mesh"""
    v, f = [], []
    for a, b in parts: k = len(v); v += a; f += [tuple(k + i for i in q) for q in b]
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in v], [], f); me.materials.append(m); o = bpy.data.objects.new(name, me); col.objects.link(o)      # not mesh(): it would weld pieces that touch
    b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free(); return fine(smooth(o), *old)


def turned(prof, c, d, n=16):
    """turned piece about the direction d; prof: (radius, height)"""
    q = Vector(d).to_track_quat('Z', 'Y'); k = len(prof); v = [Vector(c) + q @ Vector((r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), h)) for i in range(n) for r, h in prof]
    return v, [(i * k + j, (i + 1) % n * k + j, (i + 1) % n * k + j + 1, i * k + j + 1) for i in range(n) for j in range(k - 1)] + [tuple(i * k for i in range(n)), tuple(i * k + k - 1 for i in range(n))]


def swept(pts, prof, out, closed=True):
    """profile along a line that lies in a plane; prof: (across, outwards)"""
    P = [Vector(p) for p in pts]; P = [p for i, p in enumerate(P) if (p - P[i - 1]).length > 1e-5]; n, k = len(P), len(prof); v = []; out = Vector(out).normalized()
    for i, p in enumerate(P):
        a, b = (P[i - 1], P[(i + 1) % n]) if closed else (P[max(i - 1, 0)], P[min(i + 1, n - 1)]); w = (b - a).normalized().cross(out).normalized(); v += [p + w * x + out * h for x, h in prof]
    f = [(i * k + j, (i + 1) % n * k + j, (i + 1) % n * k + (j + 1) % k, i * k + (j + 1) % k) for i in range(n if closed else n - 1) for j in range(k)]
    return v, f + ([] if closed else [tuple(range(k)), tuple(range((n - 1) * k, n * k))])


def slab(c, out, up, w, h, t, r=.004, edge=.0015):
    """plate with round corners and a broken edge, standing on a surface: w across, h along up, t along out"""
    out = Vector(out).normalized(); up = Vector(up); up = (up - out * up.dot(out)).normalized(); u = up.cross(out); c = Vector(c); v = []
    for d, z in ((0, t[0]), (0, t[1] - edge), (edge, t[1])): L = rect((w[0] + d, w[1] - d), (h[0] + d, h[1] - d), max(r - d, .0005)); v += [c + u * a + up * b + out * z for a, b in L]
    n = len(L); return v, [tuple(range(n)), tuple(range(2 * n, 3 * n))] + [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(2) for i in range(n)]


def loft(loops, cap=(False, True)):
    """skin over outlines with the same number of corners"""
    n = len(loops[0]); return [Vector(p) for q in loops for p in q], [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(loops) - 1) for i in range(n)] + ([tuple(range(n))] if cap[0] else []) + ([tuple(range((len(loops) - 1) * n, len(loops) * n))] if cap[1] else [])


screw = lambda c, d, r=.005: turned([(r, 0), (r, r * .45), (r * .82, r * .8), (r * .45, r * .8), (r * .38, r * .45)], c, d, 14)
hexed = lambda c, d, r=.008, h=.006: [turned([(r * 1.45, 0), (r * 1.45, h * .16), (r * 1.36, h * .24), (r * .6, h * .24)], c, d, 18), turned([(r, h * .2), (r, h * .86), (r * .86, h * 1.05), (r * .5, h * 1.05)], c, d, 6)]
skin = lambda s, y, z, out=0: Vector((s * (min(sx(z), plan(y)) + out), y, z))
CHROME = bpy.data.materials.get('Chrome') or mat('Chrome', (.5, .5, .5), .3)


def refine_studs(o, m=None, flat=False):
    """bolt heads of studs(): hexagon with chamfer on a washer, or a round head"""
    par = list(range(len(o.data.vertices)))
    def find(a):
        while par[a] != a: a = par[a]
        return a
    for e in o.data.edges: a, b = (find(i) for i in e.vertices); par[max(a, b)] = min(a, b)
    G, parts = {}, []
    for v in o.data.vertices: G.setdefault(find(v.index), []).append(v.co.copy())
    for p in G.values():
        c = sum(p, Vector()) / len(p); n = len(p) // 2; a, b = sum(p[:n], Vector()) / n, sum(p[n:], Vector()) / n; d = (b - a).normalized(); r = (p[0] - a).length
        parts += [turned([(r * 1.5, 0), (r * 1.5, .0025), (r * 1.4, .0035), (r, .0035), (r * .9, .0075), (r * .5, .0085)], a, d, 20)] if flat else hexed(a, d, r, (b - a).length)
    return join(new_name(o.name), parts, m or o.data.materials[0], o.name)


for n in ('Flap_Bolts_L1', 'Flap_Bolts_R1', 'Bumper_Bolts_L', 'Bumper_Bolts_R'): refine_studs(OLD[n])
refine_studs(OLD['Snorkel_Bolts'], flat=True)
# ---- shells of doors and cab: bowl behind the handle, slots in the lip of the bonnet
BOWL = lambda d: rect((.775 + d, .850 - d), (1.622 + d, 1.698 - d), .034 - d); up = lambda s, y, z: Vector((s, 0, .02))
shell_ = {}
for n in ('Cab', 'Door_L', 'Door_R'): q = OLD[n].copy(); q.data = OLD[n].data.copy(); q.name = new_name(n); col.objects.link(q); shell_[n] = fine(q, n)
def cut_(o, t):
    """like cut(), but the bevel of the door comes last"""
    k = [(m.width, m.segments) for m in o.modifiers]; o.modifiers.clear(); cut(o, t, 'DIFFERENCE')
    for w, g in k: m = o.modifiers.new('Bevel', 'BEVEL'); m.width = w; m.segments = g; m.limit_method = 'ANGLE'


SLOTS = [(z, a, b) for z in (1.545, 1.580, 1.615) for a, b in ((-.86, -.60), (-.46, -.22))]; LIPN = Vector((0, 1, .613)).normalized(); W = []; B = []
for z, a, b in SLOTS:
    L = [Vector((x, lip(z), z)) + Vector((0, -.613, 1)).normalized() * h for x, h in rect((a, b), (-.0085, .0085), .008)]
    cut_(shell_['Cab'], mesh('t', *loft([[p + LIPN * e for p in L] for e in (-.016, .02)], (True, True)), BLACK)); W.append(([p - LIPN * .0145 for p in L], [tuple(range(len(L)))])); B.append(swept(L, [(-.0045, -.002), (-.0035, .0012), (-.0005, .0022), (.0012, .0010), (.0012, -.004)], LIPN))
join('Lip_Slot_Fine', W, BLACK, *[f'Lip_Slot_{i}{j}' for i in range(3) for j in range(2)]); join('Lip_Slot_Rims', B, GREEN)
BEAD = [(-.0055, -.002), (-.0045, .0004), (-.0015, .0022), (.0015, .0022), (.0045, .0004), (.0055, -.002)]; CREASE = [(-.016, -.002), (-.014, .0003), (-.003, .0032), (.0012, .0032), (.005, .0003), (.006, -.002)]
line = lambda s, a, b, z, k=9: [skin(s, a + (b - a) * i / k, z) for i in range(k + 1)]
for s, n in ((-1, 'L'), (1, 'R')):
    side = Vector((s, 0, .02)); front = Vector((s, .125, 0)).normalized()
    cut_(shell_['Door_' + n], mesh('t', *loft([[(s * (1.0265 + e), y, z) for y, z in BOWL(d)] for e, d in ((-.016, .012), (-.012, .004), (.0, 0), (.04, -.004))], (True, True)), GREEN))
    # pressed lines: panel around the handle, crease along the whole side
    join('Door_Press_' + n, [swept([skin(s, y, z) for y, z in fillet([(.668, 1.585), (1.612, 1.585), (1.612, 1.745), (.668, 1.745)], .035, 8)], BEAD, side), swept(line(s, .642, 1.658, 1.475), CREASE if s < 0 else [(-a, b) for a, b in CREASE], side, False)], GREEN)
    join('Cab_Press_' + n, [swept(P, CREASE if s < 0 else [(-a, b) for a, b in CREASE], d, False) for P, d in ((line(s, CB + .012, .628, 1.475), side), (line(s, 1.705, 2.335, 1.475), front))], GREEN)
    # handle: bar across the bowl with its feet, push button at the rear, lock
    X = 1.0265; H = [slab((s * X, .885, 1.660), side, (0, 0, 1), (-.013, .013), (-.013, .013), (0, .007), .005), slab((s * X, .752, 1.660), side, (0, 0, 1), (-.024, .024), (-.015, .015), (0, .010), .006)]
    H += [slab((s * (X + .012), .820, 1.660), side, (0, 0, 1), (-.082, .082), (-.0115, .0115), (0, .017), .0085, .005), slab((s * X, .880, 1.660), side, (0, 0, 1), (-.010, .010), (-.009, .009), (0, .016), .004), slab((s * X, .752, 1.660), side, (0, 0, 1), (-.018, .018), (-.0095, .0095), (0, .018), .004)]
    H += [turned([(.0095, 0), (.0095, .005), (.008, .0065), (.004, .0065), (.0035, .004)], (s * (X + .029), .752, 1.660), side, 20)]; join('Door_Handle_Fine_' + n, H, DARK, 'Door_Handle_' + n, 'Door_Handle_Bowl_' + n, 'Door_Lock_' + n)
    # hinges: rolled leaves on a pin
    K_ = [(.004, -.056), (.0072, -.055), (.0072, -.051), (.0115, -.050), (.0115, -.0018), (.0085, -.001), (.0085, .001), (.0115, .0018), (.0115, .050), (.0072, .051), (.0072, .055), (.004, .056)]; W = []
    for z in (1.785, 1.468): c = Vector((s * (sx(z) + .005), 1.682, z)); W += [turned(K_, c, (0, 0, 1), 20), slab((s * (sx(z) - .001), 1.682, z), side, (0, 0, 1), (-.034, .010) if s < 0 else (-.010, .034), (-.049, .049), (0, .005), .004)]
    join('Hinge_Pins_' + n, W, GREEN, 'Hinges_' + n)
    # windows: rubber with its lip, channel between the panes
    LIP = [(-.019, -.010), (-.019, .004), (-.015, .012), (-.008, .0155), (-.003, .014), (-.001, .008), (.002, .008), (.004, .014), (.010, .0155), (.016, .011), (.0185, .002), (.0185, -.010)]; lean_ = Vector((s, 0, .322 / 1.8)).normalized()
    WIN2 = fillet([(.700, 1.885), (1.555, 1.885), (WS(2.44) - .135, 2.44), (.680, 2.44)], .055, 12); join('Door_Seal_Fine_' + n, [swept([(s * (sx(z) - .004), y, z) for y, z in WIN2], [(a * .62, h * .62) for a, h in LIP], lean_)], BLACK, 'Door_Seal_' + n)
    join('Door_Divider_Fine_' + n, [swept([(s * (sx(k) - .020), 1.215, k) for k in (1.892, 2.435)], [(-.013, -.008), (-.013, .008), (-.010, .011), (-.004, .011), (-.0035, .007), (.0035, .007), (.004, .011), (.010, .011), (.013, .008), (.013, -.008)], lean_, False)], BLACK, 'Door_Divider_' + n)
    # ---- mirror: shell with a rim and a domed back, clamp with two screws on the arm, feet on the door
    c = Vector((s * 1.115, 1.49, 2.185)); M = Matrix.Translation(c) @ Matrix.Rotation(s * math.radians(-8), 4, 'Z'); at = lambda d, y: [M @ Vector((x, y, z)) for x, z in fillet([(-.092 + d, -.184 + d), (.092 - d, -.184 + d), (.092 - d, .184 - d), (-.092 + d, .184 - d)], max(.034 - d, .004), 8)]
    join('Door_Mirror_Fine_' + n, [loft([at(.0165, -.028), at(.015, -.0365), at(.010, -.0385), (at(.003, -.036)), at(0, -.030), at(0, -.012), at(.004, -.008), at(.0055, -.006), at(.0065, .004), at(.014, .019), at(.028, .028), at(.050, .033), at(.075, .035)]), ([M @ Vector((x, -.0285, z)) for x, z in ((-.085, -.176), (.085, -.176), (.085, .176), (-.085, .176))], [(0, 1, 2, 3)])], DARK, 'Door_Mirror_' + n)
    p, a = M @ Vector((0, .034, 0)), Vector((s * 1.115, 1.555, 2.185)); d = (a - p); d.z = 0; e = d.normalized(); u = Vector((-e.y, e.x, 0)); q = p + e * (d.length - .012)
    join('Door_Mirror_Joint_Fine_' + n, [turned([(.030, -.004), (.030, .004), (.026, .010), (.018, .016), (.016, d.length - .014)], p, e, 28), slab(q, e, (0, 0, 1), (-.034, .034), (-.017, .017), (0, .012), .016, .003), slab(q + e * .013, e, (0, 0, 1), (-.034, .034), (-.017, .017), (0, .016), .016, .006)] + [turned([(.0058, 0), (.0058, .003), (.0042, .0035), (.0035, .001)], q + e * .0285 + u * w, e, 12) for w in (-.022, .022)], DARK, 'Door_Mirror_Joint_' + n); W = []
    for y, z, w, h, tip in ((1.55, 1.850, .030, .024, Vector((s * 1.005, 1.55, 1.855)) + Vector((0, 0, .004))), (1.420, 2.470, .026, .021, Vector((s * .885, 1.42, 2.47)))):
        out = Vector((s, 0, .02 if z < 1.866 else .18)).normalized(); f0 = Vector((s * (sx(z) - .001), y, z)); W += [slab(f0, out, (0, 0, 1), (-w, w), (-h, h), (0, .007), .006, .002), slab(f0, out, (0, 0, 1), (-.013, .013), (-h * .8, h * .8), (.006, .030), .004, .003), turned([(.0155, -.020), (.0170, -.018), (.0170, .018), (.0155, .020)], f0 + out * .034, (0, 0, 1), 22), turned([(.006, .019), (.006, .024), (.004, .025)], f0 + out * .034, (0, 0, 1), 6)]
        W += [screw(f0 + out * .007 + Vector((0, x * w * .72, 0)), out, .0052) for x in (-1, 1)]
    join('Door_Mirror_Feet_Fine_' + n, W, DARK, 'Door_Mirror_Feet_' + n)
    # ---- headlamp: frame in the opening of the bumper, bowl, bulb with its shade, fluted lens. The lens lies behind the old one, whose copy is the glow in the game
    L_ = lambda k, d=0: [(s * LAMPX + x * k, LAMPZ + .002 + z * k) for x, z in fillet([(-.132 + d, -.064 + d), (.132 - d, -.064 + d), (.132 - d, .064 - d), (-.132 + d, .064 - d)], [.052 - d] * 4, 12)]; ring = lambda pts, y: [(x, y, z) for x, z in pts]; R_ = lambda d: [(s * LAMPX + x, LAMPZ + z) for x, z in fillet([(-.164 + d, -.082 + d), (.164 - d, -.082 + d), (.164 - d, .089 - d), (-.164 + d, .089 - d)], [.030] * 4, 12)]
    join('Headlamp_Frame_' + n, [loft([ring(R_(0), 2.535), ring(R_(0), 2.548), ring(R_(.012), 2.550), ring(R_(.015), 2.567), ring(R_(.018), 2.570), ring(L_(1, -.006), 2.570), ring(L_(1, -.002), 2.5685), ring(L_(1), 2.564), ring(L_(1), 2.556)], (False, False))] + [screw((s * LAMPX + x, 2.569, LAMPZ + .002), (0, 1, 0), .0055) for x in (-.1405, .1405)], BLACK, 'Lamp_Panel_' + n)
    j = [(1.0, 2.558), (.97, 2.545), (.88, 2.526), (.74, 2.507), (.56, 2.493), (.36, 2.484), (.14, 2.481)]; join('Headlamp_Bowl_' + n, [loft([ring(L_(k), y) for k, y in j] + [ring(L_(k), y - .003) for k, y in reversed(j)], (False, False)), ([(s * LAMPX + a, 2.470, LAMPZ + b) for a, b in ((-.05, -.03), (.05, -.03), (.05, .03), (-.05, .03))], [(0, 1, 2, 3)])], CHROME, 'Headlamp_' + n, 'Headlamp_Ribs_' + n)
    b_ = (s * LAMPX, 2.482, LAMPZ + .002); join('Headlamp_Bulb_' + n, [turned([(.010, 0), (.010, .028), (.0085, .036), (.004, .040), (.001, .0405)], b_, (0, 1, 0), 18)], LAMP); join('Headlamp_Shade_' + n, [turned([(.0145, .040), (.0145, .050), (.010, .054), (.001, .055), (.001, .0535), (.009, .0525), (.013, .049), (.013, .040)], b_, (0, 1, 0), 20)], CHROME)
    gx = [-.1315 + .263 * i / 94 for i in range(95)]; gz = lambda x: .0635 if abs(x) <= .0795 else .0115 + math.sqrt(max(.052 ** 2 - (abs(x) - .0795) ** 2, 0)); rows = 8; v = []      # a grid, so that the flutes stand upright
    for x in gx:
        for j in range(rows + 1): w = 2 * j / rows - 1; e = (1 - (x / .1315) ** 4) * (1 - w ** 4); v.append((s * LAMPX + x, 2.563 + .017 * e + .0007 * math.cos(x * 2 * math.pi / .0112) * min(1, e * 4), LAMPZ + .002 + w * gz(x)))
    join('Headlamp_Lens_' + n, [(v, [(i * (rows + 1) + j, (i + 1) * (rows + 1) + j, (i + 1) * (rows + 1) + j + 1, i * (rows + 1) + j + 1) for i in range(94) for j in range(rows)])], GLASS)
    # ---- indicators: screws of the lens and a seam; pins that lock the cab, above the corners of the bumper
    e = plan(2.44); a, b = Vector((s * (e + .012), 2.485, 0)), Vector((s * (e + .030), 2.355, 0)); g = Vector((s * (e - .075), 2.468, 0)); nr = Vector((s * .99, .137, 0)); nf = Vector((-s * .19, .98, 0))
    join('Indicator_Screws_' + n, [screw(b.lerp(a, .13) + Vector((0, 0, z)), nr, .0048) for z in (1.396, 1.454)] + [screw(g.lerp(a, .16) + Vector((0, 0, z)), nf, .0048) for z in (1.396, 1.454)] + [screw((s * (plan(1.79) + .0335), y, 1.4225), (s, .125, 0), .0042) for y in (1.757, 1.828)], DARK)
    P_ = Vector((s * .978, 2.330, 1.108)); W = [turned([(.013, 0), (.013, .040), (.026, .041), (.028, .044), (.028, .060), (.026, .064), (.0215, .065), (.0205, .062), (.0145, .062), (.0135, .066), (.006, .067)], P_, (0, 1, 0), 30), slab((s * (plan(2.35) - .002), 2.358, 1.118), front, (0, 0, 1), (-.040, .040), (-.022, .030), (0, .012), .010, .003), turned([(.022, -.012), (.022, .012), (.018, .014)], P_ + Vector((0, .016, 0)), (0, 1, 0), 24)]
    x = s * 1.012; W += [slab((x, 2.378, 1.079), (s, 0, 0), (0, 0, 1), (-.013, .013), (0, .046), (-.0025, .0025), .012, .001), turned([(.0032, -.018), (.0032, .018)], (x, 2.378, 1.112), (1, 0, 0), 8)]; W.append(swept([(x + s * .017 + .010 * math.cos(q), 2.378 + .010 * math.sin(q), 1.103) for q in (k * math.pi / 7 for k in range(14))], [(.0011 * math.cos(q * math.pi / 3), .0011 * math.sin(q * math.pi / 3)) for q in range(6)], (0, 0, 1))); join('Cab_Lock_Pin_' + n, W, GREEN)
    # screws in the corners of the frame around the windscreen
    dg = bpy.context.evaluated_depsgraph_get(); hit, p, d, _ = cab.evaluated_get(dg).ray_cast(Vector((s * .948, 3, 1.925)), Vector((0, -1, 0))); join('Screen_Screw_' + n, [turned([(.012, -.002), (.012, .003), (.009, .0065), (.005, .0075), (.004, .005)], p, d, 20)], GREEN)
# ---- windscreen: rubber; wipers: shaft with its cap, arm that narrows, blade held by yokes
SN = Vector((0, 1, .305)).normalized(); SCREEN2 = fillet([(-.875, 1.955), (.875, 1.955), (.812, 2.545), (-.812, 2.545)], [.06, .06, .08, .08], 16)
join('Windscreen_Seal_Fine', [swept([(x, WS(z) + .002, z) for x, z in SCREEN2], LIP, SN)], BLACK, 'Windscreen_Seal'); W = []
for i, px in enumerate((.12, -.60)):
    pt = lambda x, z, h: Vector((px + x, WS(z), z)) + SN * h; b0, b1 = pt(.24, 1.990, 0), pt(.78, 2.050, 0); L_ = b1 - b0; m_ = b0 + L_ * .5; root = Vector((px, 1.752, 1.936)); ax = SN
    W += [turned([(.021, -.030), (.021, -.022), (.014, -.018), (.0125, -.008)], root, ax, 24), turned([(.0165, -.008), (.0175, -.005), (.0175, .012), (.015, .017), (.008, .019)], root, ax, 24)]; tip = m_ + SN * .034; d = (tip - root).normalized(); k = root + d * .150 + SN * .006
    W += [swept([root + d * .008, root + d * .070, k], [(-.0115, -.006), (-.0115, .006), (-.008, .011), (.008, .011), (.0115, .006), (.0115, -.006)], SN, False), turned([(.0045, -.012), (.0045, .012)], root + d * .055 + SN * .002, d.cross(SN), 10), swept([k - d * .012, tip - d * .02], [(-.0062, -.0028), (-.0062, .0028), (-.0045, .004), (.0045, .004), (.0062, .0028), (.0062, -.0028)], SN, False), swept([tip - d * .028, tip + d * .012], [(-.0085, -.0045), (-.0085, .0045), (-.006, .006), (.006, .006), (.0085, .0045), (.0085, -.0045)], SN, False)]
    W += [swept([b0, b1], [(-.0008, .003), (-.0016, .009), (-.0045, .012), (-.0045, .016), (.0045, .016), (.0045, .012), (.0016, .009), (.0008, .003)], SN, False), swept([b0 + L_ * .01, b1 - L_ * .01], [(-.0058, .0155), (-.0058, .0195), (-.003, .0215), (.003, .0215), (.0058, .0195), (.0058, .0155)], SN, False)]
    for a, b, h in ((.03, .30, .029), (.70, .97, .029), (.16, .84, .037)): W.append(swept([b0 + L_ * a + SN * .019, b0 + L_ * (a + .05) + SN * h, b0 + L_ * (b - .05) + SN * h, b0 + L_ * b + SN * .019], [(-.0045, -.0016), (-.0045, .0016), (.0045, .0016), (.0045, -.0016)], SN, False))
    W.append(turned([(.006, -.013), (.006, .013)], m_ + SN * .033, L_.normalized().cross(SN), 12))
join('Wiper_Fine', W, BLACK, *[f'Wiper_{k}_{i}' for k in ('Pivot', 'Arm', 'Blade') for i in range(2)])
# ---- vent on the left: black frame with its slats and a rib, screw at the top [070, u435]
VN = Vector((-1, .125, 0)).normalized(); V2 = fillet(VENT, .035, 8); vp = lambda y, z, h=0: Vector((-plan(y), y, z)) + VN * h; W = [swept([vp(y, z) for y, z in V2], [(-.019, -.008), (-.019, .001), (-.016, .0055), (-.010, .0065), (.004, .0065), (.0095, .003), (.0115, -.004), (.0115, -.0105), (.009, -.0105), (.006, -.008)], VN)]
for i in range(14):
    z = 1.514 + i * .0142; y1, y0 = 2.150 - (z - 1.5) * .317, 1.905 - (z - 1.5) * .157
    if z > 1.700: y1 = min(y1, 2.085 - (z - 1.705) / .030 * .217 - .012)
    if y1 - y0 < .05: continue
    a, b = vp(y0 + .004, z), vp(y1 - .004, z); q = VN; f4 = [(.000, .0045), (.0015, .0030), (-.0075, -.0060), (-.0085, -.0045)]; v = [p + q * h + Vector((0, 0, w)) for p in (a, b) for h, w in f4]; W.append((v, [(0, 1, 2, 3), (4, 5, 6, 7)] + [(k, (k + 1) % 4, (k + 1) % 4 + 4, k + 4) for k in range(4)]))
W.append(swept([vp(2.0185, 1.505, -.006), vp(1.985, 1.716, -.006)], [(-.0035, -.009), (-.0035, .0055), (.0035, .0055), (.0035, -.009)], VN, False)); W.append(turned([(.0075, 0), (.0075, .003), (.006, .005), (.003, .005), (.0025, .003)], vp(1.892, 1.7215, .006), VN, 16)); join('Vent_Slats_Fine', W, BLACK, 'Vent_Slats'); p = [vp(y, z, -.0098) for y, z in V2]; join('Vent_Fine', [(p, [tuple(range(len(p)))])], BLACK, 'Vent')      # the recess is shallow at its front end
join('Lip_Badge_Fine', [turned([(.028, -.004), (.028, .003), (.026, .005), (.022, .0045), (.020, .003), (.001, .003)], (0, lip(1.60), 1.60), LIPN, 36)], BLACK, 'Lip_Badge')
# ---- snorkel: raised field on its box; grille with round edges
join('Snorkel_Field', [slab((1.1045, 1.885, 1.672), (1, 0, 0), (0, 0, 1), (-.115, .085), (-.058, .058), (0, .005), .018, .003)], DARK)
for n, w, g in (('Grille', .0022, 2), ('Grille_Ribs', .0035, 3), ('Emblem_Plate', .001, 1)):
    if n in OLD: q = OLD[n].copy(); q.data = OLD[n].data.copy(); q.name = new_name(n); col.objects.link(q); m = q.modifiers.new('Bevel', 'BEVEL'); m.width = w; m.segments = g; m.limit_method = 'ANGLE'; smooth(fine(q, n), 40)
# ---- tubes rounder, bevelled boxes with rounder edges, sharp plates with an edge
SHARP = re.compile(r'(Mud_Flap_[LR]1|Step_Low|Step_Arm|Lip_Handle|Bumper_Top|Horn_Bar)')
for n, o in OLD.items():
    if not near(o) or DRIVE.match(n) or 'coarse' in o or n in ('Cab', 'Door_L', 'Door_R', 'Headlamp_L', 'Headlamp_R') or 'fine' in o: continue
    bev = [m for m in o.modifiers if m.type == 'BEVEL']
    if o.type == 'CURVE' or bev or SHARP.match(n):
        q = o.copy(); q.data = o.data.copy(); q.name = new_name(n); col.objects.link(q); fine(q, n)
        if o.type == 'CURVE': q.data.bevel_resolution += 2 if q.data.bevel_depth >= .009 else 1
        elif bev: q.modifiers[bev[0].name].segments = 4
        else: m = q.modifiers.new('Bevel', 'BEVEL'); m.width = .0015; m.segments = 2; m.limit_method = 'ANGLE'
        if o.type == 'MESH': smooth(q, 30)
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); count = lambda o: sum(len(p.vertices) - 2 for p in o.evaluated_get(dg).to_mesh().polygons); N_ = sorted(((count(o), o.name) for o in col.objects if 'fine' in o), reverse=True)
print('CLOSE-UP new', sum(a for a, _ in N_), 'in place of', sum(count(o) for o in col.objects if 'coarse' in o), N_[:14], 'untouched', sorted(n for n, o in OLD.items() if near(o) and not DRIVE.match(n) and 'coarse' not in o))
