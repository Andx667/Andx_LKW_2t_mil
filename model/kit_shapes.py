"""Crates, handles, straps and small equipment for the loads of the engineers and maintenance trucks (kit_engineers.py, kit_workshop.py). Run by build_unimog.py with its variables, after markings.py.
Everything is built with its front towards -Y, middle on X 0 and foot on Z 0, then set in place with put(). Crates and fittings after refs/ulrich_pio 042 to 072."""
import stencils
from mathutils import noise
use = lambda n, c=(.5, .5, .5), r=.6: bpy.data.materials.get(n) or mat(n, c, r)
KGREEN = use('Kit_Green', (.075, .110, .045), .7); KBROWN = use('Crate_Brown', (.085, .076, .050), .7); KOLIVE = use('Kit_Olive'); BURLAP = use('Burlap', (.300, .235, .150), .95); SIGNAL = use('Signal_Red', (.600, .055, .015), .5); DRAWER = use('Drawer_Wood', (.420, .260, .120), .7)
STEEL = use('Gun_Steel'); BARE = use('Alu'); OR = use('Reflector_Orange'); LW = use('Label_White'); STENCIL = use('Stencil', (.72, .72, .68)); BK = use('Gun_Black')
Rz = lambda a: Matrix.Rotation(math.radians(a), 4, 'Z'); Rx = lambda a: Matrix.Rotation(math.radians(a), 4, 'X'); Ry = lambda a: Matrix.Rotation(math.radians(a), 4, 'Y'); T_ = lambda *p: Matrix.Translation(p)


def finish(part_, since):
    """to its part; narrow edges are broken once instead of rounded, there are hundreds of them"""
    for o in col.objects:
        if o.name not in since and 'Bevel' in o.modifiers and o.modifiers['Bevel'].width <= .005: o.modifiers['Bevel'].segments = 1
    part(part_, since)


def move(old, M):
    """everything made since `old` into place; the shape itself is moved, so the objects stay at the origin"""
    for o in col.objects:
        if o.name not in old: o.data.transform(M)


def put(old, side, y, x=1.0, z=None, turn=0.):
    """side 1: front to the right, -1: to the left, 0: to the rear"""
    move(old, T_(side * x if side else x, y, ZF if z is None else z) @ Rz(side * 90 + turn))


def flatbar(name, a, b, w, t, up=(0, 0, 1), m=KGREEN, bev=.0015):
    """flat bar from a to b, w wide along `up`, t thick"""
    a, b = Vector(a), Vector(b); d = (b - a).normalized(); u = Vector(up); u = (u - d * u.dot(d)).normalized() * w / 2; n = d.cross(u).normalized() * t / 2
    return mesh(name, [p + i * u + j * n for p in (a, b) for i in (-1, 1) for j in (-1, 1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, bev)


def angle(name, a, b, u, v, w=.035, t=.004, m=KGREEN):
    """angle iron from a to b, its legs towards u and v"""
    a, b, u, v = (Vector(q) for q in (a, b, u, v)); s = [(0, 0), (w, 0), (w, t), (t, t), (t, w), (0, w)]
    return mesh(name, [p + u * i + v * j for p in (a, b) for i, j in s], [tuple(range(6)), tuple(range(6, 12))] + [(i, (i + 1) % 6, (i + 1) % 6 + 6, i + 6) for i in range(6)], m)


def stack(name, rings, m, n=18):
    """soft body from ellipses: (z, x, y, half width, half depth)"""
    v = [(x + a * math.cos(2 * math.pi * i / n), y + b * math.sin(2 * math.pi * i / n), z) for z, x, y, a, b in rings for i in range(n)]
    o = mesh(name, v, [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(rings) - 1) for i in range(n)] + [tuple(range(n)), tuple(range(len(v) - n, len(v)))], m)
    for p in o.data.polygons: p.use_smooth = len(p.vertices) == 4
    o.data.set_sharp_from_angle(angle=math.radians(50)); return o


def sack(name, c, size, m=BURLAP, seed=0, sub=4, flat=.35, rough=.10):
    """filled sack: a rounded box, dented"""
    b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=sub, radius=1); f = lambda q, e: math.copysign(abs(q) ** e, q)
    for v in b.verts:
        p = Vector((f(v.co.x, .55), f(v.co.y, .55), f(v.co.z, .75))); k = 1 + rough * noise.noise(p * 1.7 + Vector((seed * 7.1, 3, 1))) + rough * .45 * noise.noise(p * 5 + Vector((1, seed * 5.3, 2)))
        p = p * k; p.z = max(p.z, -1 + flat * .2); v.co = Vector(c) + Vector((p.x * size[0] / 2, p.y * size[1] / 2, (p.z + 1) * size[2] / 2))
    me = bpy.data.meshes.new(name); b.to_mesh(me); b.free(); me.materials.append(m); o = bpy.data.objects.new(name, me); col.objects.link(o)
    for p in me.polygons: p.use_smooth = True
    return o


def loops(name, c, r, wire, turns, m=BLACK, axis='z', spread=.02, seed=1, n=16):
    """cable laid in uneven rings"""
    q = []; w = lambda t, k: noise.noise(Vector((t, k, seed * 3.7)))
    for i in range(turns * n + 1):
        t = i / n; a = 2 * math.pi * t; R = r * (1 + .16 * w(t * .9, 0)); h = spread * (t / turns) + spread * .6 * w(t * 1.7, 5); p = (R * math.cos(a) + .12 * r * w(t * .5, 9), R * math.sin(a) + .12 * r * w(t * .5, 13), h); q.append(Vector(c) + Vector(p if axis == 'z' else (h, p[0], p[1])))
    return tube(name, q, wire, m, res=1)


def bail(name, x, z, w=.105, y=0., m=KGREEN, up=False):
    """drop handle on its dished plate"""
    prism(name + '_Plate', rect((x - w / 2 - .028, x + w / 2 + .028), (z - .050, z + .042), .012), 'y', y - .0025, y + .004, m, .001)
    prism(name + '_Dish', rect((x - w / 2 + .004, x + w / 2 - .004), (z - .040, z + .020), .016), 'y', y - .0032, y - .001, DARK)
    q = [(x - w / 2, y - .008, z + .026), (x - w / 2 - .006, y - .014, z - .004), (x - w * .36, y - .020, z - .034), (x + w * .36, y - .020, z - .034), (x + w / 2 + .006, y - .014, z - .004), (x + w / 2, y - .008, z + .026)]
    small(tube(name + '_Bail', bend(q, .016, 3), .0062, m, res=1), .06); boxes(name + '_Eyes', [((x + s * w / 2 - .011, x + s * w / 2 + .011), (y - .013, y), (z + .018, z + .034)) for s in (-1, 1)], m, .04)
    studs(name + '_Rivets', [((x + a * (w / 2 + .019), y - .0025, z + b), (0, -1, 0)) for a in (-1, 1) for b in (-.040, .032)], .0045, .003, m, 8, .02)


def catch(name, x, z, y=0., m=KGREEN, M=None):
    """toggle latch across the joint of a lid at height z"""
    old = names(); box(name + '_Base', (-.017, .017), (-.004, 0), (-.062, -.012), m, .001); box(name + '_Lever', (-.013, .013), (-.012, -.004), (-.056, -.010), STEEL, .002); boxes(name + '_Keeper', [((-.017, .017), (-.004, 0), (.008, .034)), ((-.012, .012), (-.011, -.004), (.016, .024))], m, .04)
    small(tube(name + '_Loop', [(-.010, -.010, -.020), (-.010, -.011, .022), (.010, -.011, .022), (.010, -.010, -.020)], .002, STEEL, res=0), .03); move(old, (M or Matrix()) @ T_(x, y, z))


def label(key, x, z, y=0., up=False, k=1., M=None):
    """stencilled words around x, z; up: written upwards"""
    (w, h), uv = stencils.place(key); label.n = getattr(label, 'n', 0) + 1; r, u = ((0, 0, 1), (-1, 0, 0)) if up else ((1, 0, 0), (0, 0, 1)); M = M or Matrix()
    mark(f'Mark_Kit_{key}_{label.n}', M @ Vector((x, y, z)), M.to_3x3() @ Vector(r), M.to_3x3() @ Vector(u), w * k, h * k, STENCIL, uv, .0012, size=.25)


def crate(name, w, d, h, m=KBROWN, lid=.10, edge=None, handles=((0, .62),), catches='front', texts=(), top=None, rivet=.11, tilt=0.):
    """plywood crate with a lid. edge: metal strips on the edges; handles: (x, share of the height) on the front; texts: (key, x, share of the height[, upright]); top: another colour for the lid"""
    J = h - lid; top = top or m; t = .012
    if lid: box(name + '_Body', (-w / 2, w / 2), (0, d), (.004, J - .002), m, .004); box(name + '_Joint', (-w / 2 + .006, w / 2 - .006), (.006, d - .006), (J - .02, J + .02), DARK, 0); old = names(); box(name + '_Lid', (-w / 2, w / 2), (0, d), (J + .002, h), top, .005)
    else: box(name + '_Body', (-w / 2, w / 2), (0, d), (.004, h), m, .004); old = names()
    c = [-w / 2, w / 2]; e = .026; out_ = .0016; E = edge or m
    if edge:      # strips of sheet metal around the edges
        r = []
        for z0, z1 in ([(.004, J - .002), (J + .002, h)] if lid else [(.004, h)]):
            for s in (-1, 1):
                x = s * w / 2; r += [(sorted((x - s * e, x + s * out_)), (-out_, .001), (z0, z1)), (sorted((x - s * .001, x + s * out_)), (-out_, e), (z0, z1)), (sorted((x - s * .001, x + s * out_)), (d - e, d + out_), (z0, z1)), (sorted((x - s * e, x + s * out_)), (d - .001, d + out_), (z0, z1))]
        r += [((-w / 2, w / 2), (-out_, .001), (.004, e)), ((-w / 2, w / 2), (-out_, .001), (h - e, h + out_)), ((-w / 2, w / 2), (-out_, e), (h - .001, h + out_)), ((-w / 2, w / 2), (d - e, d + out_), (h - .001, h + out_))] + [(sorted((s * w / 2, s * (w / 2 - e))), (0, d), (h - .001, h + out_)) for s in (-1, 1)]
        boxes(name + '_Edges', r, edge, .3)
    k = max(2, round(h / rivet)); q = [((s * (w / 2 - .014), -out_ if edge else 0, .025 + (h - .05) * i / k), (0, -1, 0)) for s in (-1, 1) for i in range(k + 1)]; k = max(2, round(w / rivet)); q += [((-w / 2 + .014 + (w - .028) * i / k, -out_ if edge else 0, z), (0, -1, 0)) for i in range(1, k) for z in (.016, h - .014)]
    k = max(2, round(d / rivet)); q += [((s * (w / 2 + (out_ if edge else 0)), .014 + (d - .028) * i / k, z), (s, 0, 0)) for s in (-1, 1) for i in range(k + 1) for z in (.016, h - .014)]; studs(name + '_Rivets', q, .0055, .0025, E if edge else STEEL, 6, .02)
    for i, (x, z) in enumerate(handles): bail(f'{name}_Handle{i}', x, z * h, m=edge or m)
    if lid and catches:
        if catches == 'front': [catch(f'{name}_Catch{i}', x, J, m=E) for i, x in enumerate((-w * .32, w * .32))]
        else: [catch(f'{name}_Catch{i}{s}', s * y, J, m=E, M=T_(s * w / 2, 0, 0) @ Rz(s * 90)) for i, y in enumerate((d * .25, d * .75)) for s in (-1, 1)]
        for s in (-1, 1): box(f'{name}_Hinge{s}', (s * w * .3 - .03, s * w * .3 + .03), (d - .001, d + .004), (J - .03, J + .03), E, .001)
    for key, x, z, *u in texts: label(key, x, z * h, up=bool(u))
    if tilt:      # lid a little open
        M = T_(0, d, J) @ Rx(-tilt) @ T_(0, -d, -J)
        for o in col.objects:
            if o.name in (name + '_Lid',): o.data.transform(M)


def holder(name, x0, x1, z=.13, y=-.012, h=.17, deep=.10, m=KGREEN):
    """gusseted uprights bolted to the floor, with a flat strap across the front of a load that a pin holds at one end [ulrich_pio 058, 060, 070]"""
    for s, x in ((-1, x0), (1, x1)):
        prism(f'{name}_Gusset{s}', [(y, 0), (y + deep, 0), (y + deep, .02), (y + .03, h), (y, h)], 'x', x - .002, x + .002, m); box(f'{name}_Foot{s}', sorted((x, x + s * .038)), (y, y + deep), (0, .004), m, .001); box(f'{name}_Post{s}', sorted((x, x + s * .034)), (y, y + .004), (0, h), m, .001)
        studs(f'{name}_Bolts{s}', [((x + s * .020, y + q, .004), (0, 0, 1)) for q in (.030, .076)], .008, .006, STEEL, 6, .03)
    flatbar(name + '_Strap', (x0 - .032, y - .005, z), (x1 + .040, y - .005, z), .030, .005, m=m); a = [(x1 + .022, y - .008, z), (0, -1, 0)]; studs(name + '_Pin', [a, ((x0 - .016, y - .008, z), (0, -1, 0))], .007, .016, STEEL, 8, .03)
    small(tube(name + '_Clip', [(x1 + .022, y - .020, z), (x1 + .026, y - .024, z - .020), (x1 + .018, y - .020, z - .040), (x1 + .014, y - .022, z - .018)], .0018, STEEL, res=0), .03)


def jerrycan(name, x=0., y=0., m=KGREEN):
    """20-litre can, narrow side forward: 165 x 345 x 470 mm"""
    o = rect((y, y + .345), (0, .425), .045); prism(name, o, 'x', x - .080, x + .080, m, .022); prism(name + '_Seam', rect((y - .003, y + .348), (-.0005, .428), .047), 'x', x - .004, x + .004, m)
    for s in (-1, 1):
        for a, b in (((.055, .06), (.290, .365)), ((.055, .365), (.290, .06))): small(flatbar(f'{name}_X{s}{a[1]}', (x + s * .079, y + a[0], a[1]), (x + s * .079, y + b[0], b[1]), .026, .007, m=m, bev=.003), .12)
    for i in (-1, 0, 1): small(tube(f'{name}_Grip{i}', bend([(x + i * .046, y + .110, .420), (x + i * .046, y + .125, .466), (x + i * .046, y + .250, .466), (x + i * .046, y + .270, .420)], .02, 3), .0085, m, res=1), .08)
    lathe(name + '_Neck', [(.030, .405), (.030, .440), (.034, .442), (.034, .462), (.028, .468)], (x, y + .055, 0), m, 20, 'z'); boxes(name + '_Clamp', [((x - .008, x + .008), (y + .012, y + .098), (.466, .474)), ((x - .022, x + .022), (y + .088, y + .100), (.425, .474))], STEEL, .05)


def folding_box(name, w, d, h, m=KBROWN):
    """steel tool box whose trays fold out to both sides [ulrich_pio 053]"""
    prism(name + '_Body', fillet([(-w / 2, 0), (w / 2, 0), (w / 2, h * .62), (-w / 2, h * .62)], .008), 'y', 0, d, m, .002)
    for s in (-1, 1):
        a, b = sorted((s * .002, s * (w / 2 + .003))); box(f'{name}_Lid{s}', (a, b), (-.004, d + .004), (h * .64, h * .92), m, .005); x = s * w * .24
        for k in (0, 1):
            y = -.008 if k == 0 else d + .008
            for i in (-1, 1): small(flatbar(f'{name}_Arm{s}{k}{i}', (x + i * w * .16, y, h * .30), (x - i * w * .10 + s * .012, y, h * .84), .016, .003, (1, 0, 0), STEEL), .06)
            studs(f'{name}_Pivots{s}{k}', [((x + i * w * .16, y, h * .30), (0, 2 * k - 1, 0)) for i in (-1, 1)] + [((x - i * w * .10 + s * .012, y, h * .84), (0, 2 * k - 1, 0)) for i in (-1, 1)], .006, .004, STEEL, 8, .02)
        small(tube(f'{name}_Grip{s}', bend([(s * .012, .04, h * .90), (s * .012, .05, h * 1.04), (s * .012, d - .05, h * 1.04), (s * .012, d - .04, h * .90)], .025, 3), .006, BK, res=1), .08)


def reel(name, r=.17, w=.20, m=KGREEN):
    """cable drum in its tube stand, axis across the front [ulrich_pio 060, 086]"""
    z = r + .055
    for s in (-1, 1): lathe(f'{name}_Flange{s}', [(.030, s * w / 2), (r - .008, s * w / 2), (r, s * (w / 2 - .004)), (r, s * (w / 2 + .006)), (r - .010, s * (w / 2 + .006)), (r - .018, s * (w / 2 + .002)), (.030, s * (w / 2 + .010))], (0, 0, z), m, 32, caps=False)
    q = []; per = 12
    for k in (2,):      # only the outer layer is seen
        R = r * .62 + k * .017
        for i in range(per * 16 + 1): t = i / (per * 16); t = t if k % 2 == 0 else 1 - t; a = 2 * math.pi * i / 16; q.append((-w / 2 + .012 + (w - .024) * t, R * math.cos(a) * (1 + .010 * math.sin(i * .7)), z + R * math.sin(a)))
    lathe(name + '_Core', [(R - .006, -w / 2 + .006), (R - .006, w / 2 - .006)], (0, 0, z), BLACK, 20); tube(name + '_Cable', q, .0082, BLACK, res=0)
    for s in (-1, 1): tube(f'{name}_Stand{s}', bend([(s * (w / 2 + .030), -.17, .011), (s * (w / 2 + .030), .15, .011), (s * (w / 2 + .030), .02, z), (s * (w / 2 + .030), .03, z + r + .06)], .05, 4), .011, m)
    tube(name + '_Bar', [(-w / 2 - .030, .03, z + r + .06), (w / 2 + .030, .03, z + r + .06)], .011, m); tube(name + '_Axle', [(-w / 2 - .035, .02, z), (w / 2 + .050, .02, z)], .012, STEEL)
    lathe(name + '_Socket', [(.042, w / 2 + .012), (.045, w / 2 + .040), (.036, w / 2 + .060), (.036, w / 2 + .075), (.012, w / 2 + .080)], (0, -.045, z + .02), BK, 18); lathe(name + '_Plug', [(.028, 0), (.034, .02), (.034, .09), (.040, .095), (.040, .13), (.020, .15), (.012, .19)], (-.17, -.215, .035), KGREEN, 16, 'x')


def tool(name, a, b, kind, m=None):
    """a: grip, b: head. shovel, pick, sledge, axe or crowbar"""
    a, b = Vector(a), Vector(b); d = (b - a).normalized(); side = d.cross(Vector((0, 0, 1))); side = (side if side.length > .1 else Vector((1, 0, 0))).normalized(); M = Matrix((side, d.cross(side) * -1, d)).transposed().to_4x4(); M.translation = b; old = names()
    if kind == 'crowbar': tube(name, bend([(0, 0, -(b - a).length), (0, 0, -.05), (.05, 0, .0), (.09, 0, -.03)], .03), .011, m or SIGNAL)
    else:
        tube(name + '_Shaft', [(0, 0, -(b - a).length), (0, 0, .0)], .0165, DRAWER)
        if kind == 'shovel': stack(name + '_Socket', [(-.14, 0, 0, .020, .020), (-.02, 0, 0, .022, .018), (.03, 0, .004, .05, .008)], DARK, 12); o = mesh(name + '_Blade', [(x * (1 - .15 * max(0, j - 3) ** 1.5), .035 * (x / .12) ** 2 * -1 + .01, .02 + j * .055) for j in range(6) for x in (-.12, -.06, 0, .06, .12)], [(j * 5 + i, j * 5 + i + 1, j * 5 + i + 6, j * 5 + i + 5) for j in range(5) for i in range(4)], DARK); q = o.modifiers.new('t', 'SOLIDIFY'); q.thickness = .003; boxes(name + '_Handle', [((-.055, .055), (-.014, .014), (-(b - a).length - .012, -(b - a).length + .016))], DRAWER, .1)
        elif kind == 'sledge': prism(name + '_Head', fillet([(-.085, -.03), (.085, -.03), (.085, .03), (-.085, .03)], .010, 2), 'y', -.030, .030, DARK, .004)
        elif kind == 'axe': prism(name + '_Head', [(-.045, -.030), (.05, -.032), (.125, -.065), (.130, .055), (.05, .024), (-.045, .024)], 'y', -.013, .013, DARK, .004)
        elif kind == 'pick': prism(name + '_Head', spline([(-.27, -.06), (-.12, .0), (0, .018), (.12, .0), (.27, -.06)], 4)[:] + spline([(.265, -.075), (.12, -.034), (0, -.024), (-.12, -.034), (-.265, -.075)], 4), 'y', -.014, .014, DARK, .003)
    move(old, M)
