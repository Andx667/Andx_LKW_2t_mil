"""Close-up wheel 12.5 R 20, only for the nearest detail level (issue 8). Run by build_unimog.py with its variables, after cab_closeup.py, in a namespace of its own. The same as on the KAT1 below the line, so make changes in both.
Counted and measured by eye in the full-size photo refs/commons/u435: 30 blocks around with deep hollows at the shoulder, narrow cuts in every block, six nuts around the open hub. What it does not show is listed in PLAN.md under Estimates."""
import re
N, SLIT, DRAFT, EDGE = 30, .0035, .003, .0020      # blocks around; gap between columns, slope of the walls, broken edge
CROWN = [(0, .530), (.09, .5285), (.130, .5245), (.163, .5135)]; GROUND = [(0, .512), (.06, .510), (.110, .502), (.163, .486)]
GROOVE = [(0, .052, .012), (.014, .052, .012), (.022, .062, .013), (.050, .062, .013), (.0535, .008, .013), (.066, .004, .016), (.080, .000, .026), (.108, .000, .036), (.135, .002, .040), (.163, .004, .044)]      # across, along, width
COLUMNS = [(.0025, .0255, 0), (.0290, .0500, 0), (.0535, .0795, 0), (.0825, .1070, 0), (.1100, .1335, 0), (.1365, .163, 0)]; FOOT = (.1685, .462)
SIDE = [(.262, .128), (.279, .146), (.290, .150), (.308, .1550), (.311, .1572), (.316, .1574), (.319, .1560), (.328, .1578), (.331, .1598), (.336, .1600), (.339, .1586), (.380, .1640), (.410, .1655), (.436, .1650), (.439, .1670), (.444, .1670), (.447, .1648), (.462, .1632), (.480, .1580), (.496, .1430)]      # radius, outwards: bead, two rings, side, a ring, shoulder
BACK = [SIDE[k] for k in (2, 11, 13)]; WORDS = [('12.5 R 20', .376, .026, 0), ('12.5 R 20', .376, .026, math.pi), ('TUBELESS', .410, .014, math.pi / 2), ('M+S', .410, .014, -math.pi / 2)]


def middle(spare):
    rim = [(.255, -.130), (.285, -.137), (.289, -.144), (.286, -.151), (.262, -.143), (.240, -.090), (.232, .015), (.2335, .038), (.230, .048), (.220, .046), (.208, .036), (.192, .030), (.180, .031), (.166, .040), (.154, .054), (.146, .0605), (.135, .0625), (.082, .0655), (.078, .0640), (.0750, .060), (.0750, .050), (.150, .047), (.226, .020), (.238, .060), (.243, .090), (.247, .100), (.255, .106), (.258, .116), (.259, .132), (.264, .143), (.276, .150), (.284, .1565), (.289, .1555), (.290, .149), (.286, .138), (.258, .128)]
    out = {'Rim': ([turn(rim, 72)], GREEN)}; ring = lambda n, r, e=0: [(r, TAU * (i + e) / n) for i in range(n)]
    out['Hub_Valve'] = ([([(x, .196 + q * math.cos(TAU * i / 8), q * math.sin(TAU * i / 8)) for x, q in ((.028, .0085), (.036, .0075), (.037, .0045), (.062, .0045), (.063, .0055), (.072, .0055)) for i in range(8)], [(j * 8 + i, j * 8 + (i + 1) % 8, (j + 1) * 8 + (i + 1) % 8, (j + 1) * 8 + i) for j in range(5) for i in range(8)] + [tuple(range(40, 48))])], BLACK)
    if spare: return out
    hub = [(.120, -.120), (.120, .050), (.0735, .052), (.0735, .070), (.0715, .0725), (.0690, .0725), (.0675, .070), (.0665, .060), (.0600, .058), (.0360, .060), (.0340, .072), (.0310, .076), (.0120, .077)]
    out['Hub'] = ([turn(hub, 40, None, True)], GREEN); out['Hub_Bolts'] = ([nut(r, a, .0585, .013, .0085, .0088, .003, .4 * i) for i, (r, a) in enumerate(ring(8, .050, .5))], GREEN)
    out['Hub_Nuts'] = ([nut(r, a, .0640, .029, .026, .041, .0085, .3 * i) for i, (r, a) in enumerate(ring(6, .1025))], DARK); return out


extra = lambda n: {'part': 'truck' if n == 'Spare' else 'wheel'}
PLACES = {'R1': (Matrix.Translation((TX, AXLE, WR)), False), 'Spare': (Matrix.Translation((-.60, .235, .855)) @ Matrix.Rotation(math.radians(9), 4, 'Y') @ Matrix.Rotation(math.pi / 2, 4, 'Y') @ Matrix.Scale(-1, 4, (1, 0, 0)), True)}


OLD = {o.name: o for o in col.objects}
TAU = 2 * math.pi


def near(xs, ys, x):
    """straight lines between points"""
    for (a, c), (b, d) in zip(zip(xs, ys), zip(xs[1:], ys[1:])):
        if x <= b: return c + (d - c) * max(0, min(1, (x - a) / (b - a)))
    return ys[-1]


top = lambda w: near(*zip(*CROWN), abs(w))      # radius of the tread at a distance from the middle
base = lambda w: near(*zip(*GROUND), abs(w))      # bottom of the grooves
groove = lambda w: near(*zip(*[(a, b) for a, b, _ in GROOVE]), w)      # where the groove runs, metres along the tread
gap = lambda w: near(*zip(*[(a, c) for a, _, c in GROOVE]), w)      # its width


def inset(P, d):
    """outline of a block drawn inwards by d"""
    n = len(P); out = []; turn = sum(P[i - 1][0] * P[i][1] - P[i][0] * P[i - 1][1] for i in range(n)); q = 1 if turn > 0 else -1
    for i in range(n):
        a, p, b = (Vector(P[j % n]) for j in (i - 1, i, i + 1)); u, v = (p - a).normalized(), (b - p).normalized(); m = Vector((-u.y - v.y, u.x + v.x)) * q; k = max(m.length_squared / 2, .5); out.append(tuple(p + m * d / k))
    return out


def tread():
    """(corners, faces): every block with a broken edge. x across the tyre, outwards positive"""
    v, f = [], []; pitch = TAU * CROWN[0][1] / N; put = lambda w, t, r: v.append((w, r * math.cos(t / CROWN[0][1]), r * math.sin(t / CROWN[0][1])))
    for side in (-1, 1):
        for a, b, shift in COLUMNS:
            W = [a] + [q for q, _, _ in GROOVE if a + .003 < q < b - .003] + [b]; g = [(groove(w), gap(w) / 2) for w in W]; tilt = SLIT * .8; last = b == COLUMNS[-1][1]
            P = [(w, t + h) for w, (t, h) in zip(W, g)] + [(w, t + pitch - h) for w, (t, h) in reversed(list(zip(W, g)))]; low = inset(P, -DRAFT); in_ = inset(P, EDGE)
            for i in range(N):
                o = (i + shift + (.5 if side > 0 else 0)) * pitch; k = len(v); n = len(P)
                for (w, t), (x, y), (c, e) in zip(P, low, in_):      # foot, upper edge of the wall, top
                    r = base(w); x = min(x, b) if not last else x
                    if last and w == b: x, r = FOOT      # the outer blocks reach down the side of the tyre
                    put(side * x, o + y, r)
                for w, t in P: put(side * w, o + t, top(w) - EDGE)
                for w, t in in_: put(side * w, o + t, top(w))
                f += [tuple(range(k + 2 * n, k + 3 * n))] + [(k + j * n + q, k + j * n + (q + 1) % n, k + (j + 1) * n + (q + 1) % n, k + (j + 1) * n + q) for j in (0, 1) for q in range(n)]
    return v, f


def turn(prof, n, shape=None, lid=False):
    """turned body from (radius, x), lid: closed at the end; shape(angle, radius) changes the radius"""
    k = len(prof); v = []
    for i in range(n):
        a = TAU * i / n
        for r, x in prof: q = shape(a, r) if shape else r; v.append((x, q * math.cos(a), q * math.sin(a)))
    return v, [(i * k + j, (i + 1) % n * k + j, (i + 1) % n * k + j + 1, i * k + j + 1) for i in range(n) for j in range(k - 1)] + ([tuple(i * k + k - 1 for i in range(n))] if lid else [])


def nut(r, a, x, across, high, stud, sr, turned=0):
    """hexagon nut on a cone, with the end of the stud"""
    c = (r * math.cos(a), r * math.sin(a)); v, f = [], []; R = across / 1.732; six = lambda q, h, n=6: [(x + h, c[0] + q * math.cos(TAU * i / n + turned + a), c[1] + q * math.sin(TAU * i / n + turned + a)) for i in range(n)]
    for L in (((R * 1.22, 0), (R * 1.0, high * .22), (R, high * .88), (R * .84, high)), ((sr, high * .9), (sr, stud - sr * .35), (sr * .65, stud))):
        n = 6 if L[0][0] > sr else 8; k = len(v)
        for q, h in L: v += six(q, h, n)
        f += [(k + j * n + i, k + j * n + (i + 1) % n, k + (j + 1) * n + (i + 1) % n, k + (j + 1) * n + i) for j in range(len(L) - 1) for i in range(n)] + [tuple(range(k + (len(L) - 1) * n, k + len(L) * n))]
    return v, f


def words(text, r, high, where, x):
    """raised letters on the side of the tyre: size and kind only, no maker. x(radius): the surface there"""
    c = bpy.data.curves.new('t', 'FONT'); c.body = text; c.size = high / .72; c.resolution_u = 2; c.align_x = 'CENTER'; o = bpy.data.objects.new('t', c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5); bmesh.ops.dissolve_limit(b, angle_limit=.09, verts=b.verts, edges=b.edges)
    e = bmesh.ops.extrude_face_region(b, geom=b.faces[:])['geom']; up = {q for q in e if isinstance(q, bmesh.types.BMVert)}; b.verts.index_update(); v = []
    for q in b.verts: a = where + q.co.x / r; w = r + q.co.y; v.append((x(w) + (.0014 if q in up else -.001), w * math.cos(-a), w * math.sin(-a)))
    f = [tuple(q.index for q in p.verts) for p in b.faces]; b.free(); bpy.data.objects.remove(o); return v, f


def piece(name, parts, m, M, flat=False):
    v, f = [], []
    for a, b in parts: k = len(v); v += a; f += [tuple(k + i for i in q) for q in b]
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.materials.append(m); b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free(); me.transform(M)
    if M.determinant() < 0: me.flip_normals()
    for p in me.polygons: p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(35)); o = bpy.data.objects.new(name, me); col.objects.link(o); o['fine'] = 1; o['size'] = 9; return o


def tyre(spare=False):
    """name -> (parts, colour)"""
    side = lambda r: near([p[0] for p in SIDE], [p[1] for p in SIDE], r); back = [SIDE[0]] + [p for p in SIDE[1:-2] if p in BACK] + SIDE[-2:]; prof = SIDE + [(base(w), w) for w in (.6 * CROWN[-1][0], 0, -.6 * CROWN[-1][0])] + [(r, -x) for r, x in reversed(back)]; prof = prof + prof[:1]
    out = {'Tyre': ([turn(prof, 80)] + [words(t, r, h, a, side) for t, r, h, a in WORDS], BLACK), 'Tread': ([tread()], BLACK)}
    out.update(middle(spare)); return out


def wheels(places):
    """places: end of the name -> matrix"""
    for n, (M, spare) in places.items():
        for k, (parts, m) in tyre(spare).items():
            o = piece(f'{k}_Fine_{n}', parts, m, M)
            for q, w in extra(n).items(): o[q] = w
        for o in OLD.values():
            if re.match(r'(Tyre|Tread|Rim|Hub|Valve)(_[A-Z][a-z]+)?_' + n + '$', o.name): o['coarse'] = 1


wheels(PLACES)
print('WHEEL', {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in col.objects if re.match(r'(Tyre|Tread|Rim|Hub|Valve)\w*_Fine_', o.name)})
