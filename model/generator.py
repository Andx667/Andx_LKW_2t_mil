"""Generator on a tray in front of the grille, for BAT, command post and maintenance truck. Run by build_unimog.py with its variables, after winch.py.
Places from refs/ulrich_bat 048, 056, 058 (open, closed), 002, 003 (cover) and refs/ulrich_fm1_sea 017 to 019 (closed, exhaust hose), 001, 008, 037 (cover); it ends 0.51 m ahead of the bumper, from the data (6.25 instead of 5.74 m).
Parts: generator = tray, set and second number plate; generator_cover = the padded cover, comes off; generator_hose = exhaust hose, only while it runs. Names: Gen_..."""
from mathutils import noise
since = names(); GX, GY, GZ = (-.560, .420), (2.625, 3.075), (1.215, 1.560); COVER = mat('Cover_Green', (.060, .072, .044), .9); GM = (GX[0] + GX[1]) / 2; FACE = GY[1]
CGREY = mat('Cooler_Grey', (.22, .24, .25), .6)
# ---- tray with its lip on two arms over the bumper [058]
prism('Gen_Tray', fillet([(GX[0] - .040, GY[0] - .03), (GX[1] + .040, GY[0] - .03), (GX[1] + .040, GY[1] + .012), (GX[1] + .010, GY[1] + .045), (GX[0] - .010, GY[1] + .045), (GX[0] - .040, GY[1] + .012)], .012), 'z_', 1.092, 1.104, GREEN, .003)
boxes('Gen_Tray_Lip', [((GX[0] - .040, GX[1] + .040), (GY[1] + .036, GY[1] + .045), (1.092, 1.128)), ((GX[0] - .040, GX[0] - .034), (GY[0], GY[1] + .01), (1.092, 1.122)), ((GX[1] + .034, GX[1] + .040), (GY[0], GY[1] + .01), (1.092, 1.122))], GREEN, 1)
for x in (GM - .30, GM + .30): prism(f'Gen_Arm_{x:.2f}', fillet([(2.50, 1.083), (2.50, 1.093), (3.06, 1.093), (3.06, 1.070), (2.66, 1.010), (2.606, 1.010), (2.606, 1.083)], .008), 'x', x - .022, x + .022, GREEN, .003); studs(f'Gen_Arm_Bolts_{x:.2f}', [((x, 2.63, 1.0118), (0, -.2, -1)), ((x, 2.72, 1.0195), (0, -.2, -1))], .009, .007)
box('Gen_Base', GX, GY, (1.112, 1.212), GREEN, .010); boxes('Gen_Feet', [((x - .03, x + .03), (y, y + .05), (1.103, 1.114)) for x in (GX[0] + .10, GX[1] - .10) for y in (GY[0] + .04, GY[1] - .09)], BLACK, .1)
for i, x in enumerate((GX[0] + .22, GX[1] - .20)):      # catches that hold the set on the tray
    boxes(f'Gen_Catch_{i}', [((x - .030, x + .030), (FACE - .002, FACE + .012), (1.140, 1.176)), ((x - .010, x + .010), (FACE + .010, FACE + .030), (1.100, 1.170)), ((x - .038, x + .038), (FACE + .008, FACE + .020), (1.100, 1.112))], GREEN, .13); studs(f'Gen_Catch_Bolts_{i}', [((x + a, FACE + .012, 1.158), (0, 1, 0)) for a in (-.021, .021)], .006, .005)
# ---- housing: instruments and lower panel, narrow louvres, engine hood [058, 017]
XP, XL = GX[0] + .375, GX[0] + .545; Zp = 1.335
prism('Gen_House', fillet([(GX[0], GZ[0]), (XL, GZ[0]), (XL, GZ[1]), (GX[0], GZ[1])], .010), 'y', GY[0], FACE - .004, GREEN, .004); box('Gen_Panel_Low', (GX[0] + .004, XP - .003), (FACE - .010, FACE + .001), (GZ[0] + .006, Zp - .004), GREEN, .003)
box('Gen_Panel_Side', (XP + .003, XL - .003), (FACE - .010, FACE + .001), (GZ[0] + .006, GZ[1] - .006), GREEN, .003); box('Gen_Hood', (XL + .003, GX[1]), (GY[0], FACE), (GZ[0], GZ[1]), GREEN, .016); box('Gen_Hood_Lip', (XL + .010, GX[1] + .004), (GY[0] + .01, FACE + .004), (GZ[0] + .002, GZ[0] + .012), GREEN, .003)
def louvres(name, axis, at, out, u, zs, h=.020, d=.012):
    """pressed louvres, open below"""
    v, f = [], []
    for z in zs:
        k = len(v); P = [(u[0], 0, z), (u[1], 0, z), (u[1], 0, z + h), (u[0], 0, z + h), (u[0] + .006, d, z), (u[1] - .006, d, z), (u[1] - .006, d * .55, z + h * .55), (u[0] + .006, d * .55, z + h * .55)]
        v += [(a, at + out * b, c) if axis == 'y' else (at + out * b, a, c) for a, b, c in P]; f += [tuple(k + i for i in q) for q in ((4, 5, 6, 7), (7, 6, 2, 3), (0, 4, 7, 3), (5, 1, 2, 6), (0, 1, 5, 4))]
    return small(mesh(name, v, f, GREEN), .4)


louvres('Gen_Louvre_Front', 'y', FACE + .001, 1, (XP + .030, XL - .030), [1.435 + .028 * i for i in range(4)]); louvres('Gen_Louvre_L', 'x', GX[1], 1, (GY[0] + .06, FACE - .06), [1.232 + .026 * i for i in range(3)]); [louvres(f'Gen_Louvre_R{k}', 'x', GX[0], -1, (GY[0] + a, GY[0] + a + .155), [1.236 + .034 * i for i in range(5)], .022) for k, a in enumerate((.055, .245))]; boxes('Gen_Side_Gap', [((GX[0] - .0008, GX[0] + .001), (GY[0] + .012, FACE - .012), (1.424, 1.427)), ((GX[0] - .0008, GX[0] + .001), (2.878, 2.881), (1.427, GZ[1] - .008))], BLACK, .3); boxes('Gen_Side_Plate', [((GX[0] - .0014, GX[0]), (2.895, 3.055), (1.485, 1.540)), ((GX[0] - .0014, GX[0]), (2.905, 2.945), (1.448, 1.462)), ((GX[0] - .0014, GX[0]), (2.985, 3.020), (1.448, 1.462))], BLACK, .15); boxes('Gen_Side_Text', [((GX[0] - .0019, GX[0] - .0013), (2.903 + .052 * j, 2.945 + .052 * j), (1.492 + .008 * i, 1.4945 + .008 * i)) for j in range(3) for i in range(5)], WHITE, .1); studs('Gen_Side_Bolts', [((GX[0], y, z), (-1, 0, 0)) for y in (GY[0] + .02, 2.85, FACE - .02) for z in (1.226, 1.412)], .006, .004)
# instrument panel, sunk into a frame: two gauges, hour counter, two lamps with rings, red + and blue -, round socket, fuse
box('Gen_Panel', (GX[0] + .010, XP - .006), (FACE - .010, FACE - .001), (Zp + .006, GZ[1] - .010), GREEN, .002); boxes('Gen_Panel_Frame', [((GX[0] + .002, XP), (FACE - .01, FACE + .010), z) for z in ((Zp, Zp + .008), (GZ[1] - .012, GZ[1] - .004))] + [(x, (FACE - .01, FACE + .010), (Zp, GZ[1] - .004)) for x in ((GX[0] + .002, GX[0] + .010), (XP - .008, XP))], GREEN, .3)
u = lambda k: GX[0] + .010 + k; w = lambda k: Zp + .006 + k
for i, a in enumerate((.048, .108)): box(f'Gen_Gauge_{i}', (u(a - .025), u(a + .025)), (FACE - .002, FACE + .010), (w(.140), w(.190)), BLACK, .003); box(f'Gen_Gauge_Face_{i}', (u(a - .020), u(a + .020)), (FACE + .009, FACE + .0112), (w(.147), w(.185)), WHITE, 0); boxes(f'Gen_Gauge_Needle_{i}', [((u(a - .001), u(a + .001)), (FACE + .011, FACE + .0118), (w(.150), w(.176))), ((u(a - .015), u(a + .015)), (FACE + .011, FACE + .0116), (w(.176), w(.178)))], BLACK, .08)
box('Gen_Counter', (u(.030), u(.075)), (FACE - .002, FACE + .008), (w(.085), w(.115)), DARK, .003); box('Gen_Counter_Face', (u(.036), u(.069)), (FACE + .007, FACE + .0088), (w(.093), w(.107)), WHITE, 0); lathe('Gen_Fuse', [(.013, 0), (.013, .010), (.009, .013)], (u(.110), FACE - .002, w(.102)), BLACK, 16, 'y')
for i, a in enumerate((.045, .108)): lathe(f'Gen_Knob_Ring_{i}', [(.019, 0), (.019, .004), (.015, .006)], (u(a), FACE - .002, w(.040)), ALU, 22, 'y'); lathe(f'Gen_Knob_{i}', [(.013, .002), (.012, .020), (.010, .022), (.001, .022)], (u(a), FACE - .002, w(.040)), WHITE, 18, 'y'); boxes(f'Gen_Knob_Mark_{i}', [((u(a - .001), u(a + .001)), (FACE + .0195, FACE + .0206), (w(.040), w(.051)))], BLACK, .08); boxes(f'Gen_Knob_Label_{i}', [((u(a - .021), u(a + .021)), (FACE - .001, FACE - .0002), (w(.006), w(.018)))], BLACK, .1); boxes(f'Gen_Knob_Text_{i}', [((u(a - .017), u(a + .017)), (FACE - .0003, FACE + .0002), (w(z), w(z + .002))) for z in (.0090, .0130)], WHITE, .08)
ring('Gen_Cluster', rect((u(.014), u(.140)), (w(.066), w(.200)), .010), rect((u(.019), u(.135)), (w(.071), w(.195)), .008), 'y', FACE - .001, FACE + .003, CGREY, .001); studs('Gen_Cluster_Bolts', [((u(a), FACE + .003, w(b)), (0, 1, 0)) for a in (.020, .134) for b in (.072, .194)], .004, .002, ALU, 8, .08)
for n, a, m in (('Plus', .195, RED), ('Minus', .255, bpy.data.materials['Tape_Blue'])): lathe(f'Gen_Pole_{n}', [(.012, 0), (.012, .014), (.008, .016), (.008, .034), (.004, .036)], (u(a), FACE - .002, w(.160)), m, 14, 'y'); boxes(f'Gen_Pole_Wing_{n}', [((u(a - .021), u(a + .021)), (FACE + .014, FACE + .026), (w(.153), w(.167)))], m, .13).data.transform(Matrix.Translation((u(a), 0, w(.160))) @ Matrix.Rotation(.8 if n == 'Plus' else -.5, 4, 'Y') @ Matrix.Translation((-u(a), 0, -w(.160)))); boxes(f'Gen_Pole_Sign_{n}', [((u(a - .008), u(a + .008)), (FACE - .001, FACE), (w(.186), w(.189)))] + ([((u(a - .0015), u(a + .0015)), (FACE - .001, FACE), (w(.1795), w(.1955)))] if n == 'Plus' else []), WHITE, .08)
prism('Gen_Socket_Flange', rect((u(.175), u(.275)), (w(.022), w(.118)), .012), 'y', FACE - .002, FACE + .005, GREEN, .002); lathe('Gen_Socket', [(.040, 0), (.040, .022), (.036, .026), (.032, .026), (.032, .008), (.001, .008)], (u(.225), FACE + .003, w(.074)), GREEN, 28, 'y'); lathe('Gen_Socket_Pins', [(.030, .008), (.028, .014), (.001, .014)], (u(.225), FACE + .003, w(.074)), BLACK, 24, 'y'); studs('Gen_Socket_Contacts', [((u(.225 + a), FACE + .017, w(.076)), (0, 1, 0)) for a in (-.011, .011)], .007, .002, ALU, 12, .1); lathe('Gen_Socket_Cap', [(.036, 0), (.040, .002), (.040, .012), (.034, .016), (.001, .016)], (u(.225), FACE + .018, w(.018)), GREEN, 20, 'z')
tube('Gen_Socket_Bail', bend([(u(.183), FACE + .012, w(.074)), (u(.183), FACE + .030, w(.030)), (u(.267), FACE + .030, w(.030)), (u(.267), FACE + .012, w(.074))], .008), .0016, DARK, res=0)['size'] = .1; studs('Gen_Socket_Bolts', [((u(.225 + a), FACE + .005, w(.070 + b)), (0, 1, 0)) for a in (-.042, .042) for b in (-.040, .040)], .004, .003)
studs('Gen_Panel_Bolts', [((u(a), FACE - .001, w(b)), (0, 1, 0)) for a in (.008, .165, .350) for b in (.008, .200)], .004, .003); studs('Gen_Low_Bolts', [((GX[0] + a, FACE + .001, z), (0, 1, 0)) for a in (.015, .360) for z in (GZ[0] + .02, Zp - .02)], .006, .004)
# toggle catches of the hood, lifting eye, outlet with its lid at the truck's left, two sockets on the truck's right [018, 019]
for n, M in (('F', Matrix.Translation((XL + .010, FACE, 1.300))), ('L', Matrix.Translation((GX[1], GM * 0 + 2.86, 1.330)) @ Matrix.Rotation(-math.pi / 2, 4, 'Z'))):
    for o in (boxes(f'Gen_Toggle_{n}', [((-.014, .014), (0, .006), (.020, .062)), ((-.008, .008), (.006, .013), (-.012, .050)), ((-.014, .014), (0, .010), (-.045, -.018))], ALU, .13), tube(f'Gen_Toggle_Wire_{n}', [(-.009, .012, .035), (-.009, .014, -.030), (.009, .014, -.030), (.009, .012, .035)], .0018, ALU, res=0)): o.data.transform(M); o['size'] = .13
tube('Gen_Eye', [(XL - .02, 2.86 + .022 * math.cos(a), GZ[1] + .030 + .022 * math.sin(a)) for a in (2 * math.pi * k / 18 for k in range(18))], .006, DARK, True, 1); lathe('Gen_Eye_Foot', [(.012, 0), (.012, .006), (.007, .010)], (XL - .02, 2.86, GZ[1]), DARK, 12, 'z')
box('Gen_Outlet', (GX[1] - .002, GX[1] + .005), (GY[0] + .07, FACE - .06), (1.122, 1.204), ALU, .002); lathe('Gen_Outlet_Pipe', [(.034, GX[1]), (.034, GX[1] + .030), (.028, GX[1] + .030), (.028, GX[1] + .005), (.001, GX[1] + .005)], (0, 2.945, 1.165), bpy.data.materials['Dark_Steel'], 22); studs('Gen_Outlet_Bolts', [((GX[1] + .005, y, z), (1, 0, 0)) for y in (2.71, 2.86, 3.005) for z in (1.132, 1.194)], .005, .004)
for i, z in enumerate((1.500,)):
    for y in (2.98, 3.04): boxes(f'Gen_Plug_{i}{y}', [((GX[0] - .012, GX[0]), (y - .026, y + .026), (z - .036, z + .036)), ((GX[0] - .018, GX[0] - .012), (y - .020, y + .020), (z - .008, z + .030))], ALU, .13); studs(f'Gen_Plug_Knob_{i}{y}', [((GX[0] - .012, y, z - .022), (-1, 0, 0))], .008, .008, BLACK, 10, .1)
boxes('Gen_Type_Plate', [((GX[1] - .13, GX[1] - .05), (FACE, FACE + .0012), (GZ[0] + .03, GZ[0] + .075))], ALU, .13); boxes('Gen_Seams', [((XL, XL + .003), (GY[0] + .01, FACE - .003), (GZ[1] - .003, GZ[1] + .0005))], BLACK, .4)
part('generator', since)
def ribbed(name, path, r, m, pitch=.009, n=14):
    """corrugated hose along a line of points; returns the points of its rings"""
    pts = []; v = []
    for a, b in zip(path, path[1:]): k = max(1, round((b - a).length / pitch)); pts += [a.lerp(b, i / k) for i in range(k)]
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized(); s = t.cross(Vector((0, 1, 0)) if abs(t.y) < .9 else Vector((1, 0, 0))).normalized(); q = s.cross(t); k = r * (1 + .095 * (i % 2)); v += [p + (s * math.cos(2 * math.pi * j / n) + q * math.sin(2 * math.pi * j / n)) * k for j in range(n)]
    o = mesh(name, v, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(pts) - 1) for j in range(n)], m)
    for q in o.data.polygons: q.use_smooth = True
    return pts


# ---- grey hose with its lagging for the exhaust, hangs down to the ground beside the wheel [017, 018]
since = names(); path = spline([(GX[1] + .010, 2.945, 1.165), (GX[1] + .12, 2.965, 1.160), (GX[1] + .27, 3.000, 1.085), (GX[1] + .37, 3.030, .90), (GX[1] + .45, 3.060, .62), (GX[1] + .56, 3.090, .36)], 9); pts = ribbed('Gen_Hose', path, .034, CGREY)
e = pts[-1]; t = (pts[-1] - pts[-3]).normalized(); tube('Gen_Hose_End', [e - t * .01, e + t * .055], .038, ALU, res=3); tube('Gen_Hose_Clamp', [Vector((GX[1] + .024, 2.945, 1.165)), Vector((GX[1] + .040, 2.947, 1.165))], .040, ALU, res=3); part('generator_hose', since)
# ---- padded cover: four sides and a top, two seams all round, piping on the edges, gathered below [001, 037; BAT 002]
for o in col.objects:      # built the wrong way round: instruments on the truck's right, exhaust on its left
    if o.get('part') in ('generator', 'generator_hose') and not o.name.startswith('Mark_'):
        M = Matrix.Translation((2 * GM, 0, 0)) @ Matrix.Diagonal((-1, 1, 1, 1))
        o.data.transform(M)
        if o.type == 'MESH': o.data.flip_normals()
since = names(); LOW, TOP = 1.035, 1.612; RB = ((GX[0] - .058, GX[1] + .058), (2.560, GY[1] + .085)); RT = ((GX[0] - .012, GX[1] + .012), (2.590, GY[1] + .020)); corner = lambda i, z: Vector(((RB[0][i in (1, 2)]) * (1 - z) + RT[0][i in (1, 2)] * z, RB[1][i in (2, 3)] * (1 - z) + RT[1][i in (2, 3)] * z, LOW + (TOP - LOW) * z)); BANDS = (0, .30, .64, 1)
v, f, edge_ = [], [], []; NU, NV, SIDE = 26, 24, []
def puff(z, u_):
    a, b = next((a, b) for a, b in zip(BANDS, BANDS[1:]) if z <= b + 1e-6); q = (z - a) / (b - a); return (max(0, math.sin(math.pi * q)) ** .55) * (1 - abs(2 * u_ - 1) ** 7)


for s in range(4):      # rear, left, front, right; the rear stands before the grille
    base = len(v); A = [corner(s, z / NV) for z in range(NV + 1)]; B = [corner((s + 1) % 4, z / NV) for z in range(NV + 1)]; out = (B[0] - A[0]).cross(Vector((0, 0, 1))).normalized()
    for j in range(NV + 1):
        for i in range(NU + 1):
            t, z = i / NU, j / NV; p = A[j].lerp(B[j], t); fall = min(1, 6 * min(t, 1 - t)); rough = noise.noise(Vector((t * 5 + s * 3.1, z * 9, .4))) * .010 + noise.noise(Vector((t * 11 + s * 1.7, z * 4, 2.4))) * .006 + abs(noise.noise(Vector((t * 7 + z * 5, s * 2.2, z * 2)))) * -.010
            d = puff(z, t) * .024 + rough * fall * (1 if z < .99 else 0) - (.012 * math.sin(t * 23 + s) ** 2 * fall if j == 0 else 0); p = p + out * d; p.z += (.010 * math.sin(t * 9 + s * 2) - .030 * math.sin(math.pi * t) ** 2) * fall * max(0, 1 - z * 6); v.append(tuple(p))
    f += [(base + j * (NU + 1) + i, base + j * (NU + 1) + i + 1, base + (j + 1) * (NU + 1) + i + 1, base + (j + 1) * (NU + 1) + i) for j in range(NV) for i in range(NU)]; SIDE.append(base)
base = len(v); NT_ = 20; C4 = [corner(i, 1) for i in range(4)]
for j in range(NT_ + 1):
    for i in range(NU + 1):
        s, t = i / NU, j / NT_; p = C4[0].lerp(C4[1], s).lerp(C4[3].lerp(C4[2], s), t); k = (1 - abs(2 * s - 1) ** 5) * (1 - abs(2 * t - 1) ** 5); p.z += k * (.012 + .012 * noise.noise(Vector((s * 5, t * 4, 7.7))) - .014 * math.exp(-((s - .35) / .16) ** 2 - ((t - .5) / .3) ** 2)); v.append(tuple(p))
f += [(base + j * (NU + 1) + i, base + j * (NU + 1) + i + 1, base + (j + 1) * (NU + 1) + i + 1, base + (j + 1) * (NU + 1) + i) for j in range(NT_) for i in range(NU)]
o = mesh('Gen_Cover', v, f, COVER); q = o.modifiers.new('t', 'SOLIDIFY'); q.thickness = .004; q.offset = -1
for q in o.data.polygons: q.use_smooth = True
o.data.set_sharp_from_angle(angle=math.radians(50)); o['size'] = 3
for i in range(4): tube(f'Gen_Cover_Piping_{i}', [corner(i, z / 8) for z in range(9)], .0055, COVER, res=1)['size'] = .4
tube('Gen_Cover_Piping_Top', [c for c in C4], .0055, COVER, True, 1)['size'] = .5
for k, z in enumerate(BANDS[1:3]): tube(f'Gen_Cover_Seam_{k}', [Vector(v[SIDE[s] + round(z * NV) * (NU + 1) + i]) for s in range(4) for i in range(NU)], .0032, COVER, True, 0)['size'] = .4
hem = [Vector(v[SIDE[s] + i]) for s in range(4) for i in range(NU)]; tube('Gen_Cover_Hem', hem, .007, COVER, True, 1)['size'] = .4
for i, x in enumerate((GM - .22, GM + .24)): ribbon(f'Gen_Cover_Strap_{i}', [(x, RB[1][1] - .004, LOW + .05), (x, RB[1][1] + .006, LOW - .01), (x + .01, RB[1][1] - .03, LOW - .035), (x, 2.90, LOW + .02)], .030, (1, 0, 0), BLACK)['size'] = .2; boxes(f'Gen_Cover_Buckle_{i}', [((x - .020, x + .020), (RB[1][1] + .004, RB[1][1] + .010), (LOW + .005, LOW + .030))], DARK, .13)
part('generator_cover', since); KP.update(generator=(GM, 2.60, 1.10), generator_hose=(GM, 2.60, 1.10), generator_cover=(GM, 2.60, 1.10))
