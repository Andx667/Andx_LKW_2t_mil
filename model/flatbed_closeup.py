"""Close-up parts of the flatbed, only for the nearest detail level (issue 8). Run by build_unimog.py after chassis_closeup.py, whose helpers it uses, with a copy of the variables.
As there: 'fine' takes the place of 'coarse', which stays in the farther levels. Every place and size is that of the coarse part (body_flatbed.py), nothing new is added: the photos refs/ulrich_flatbed are needed for that.
Not from a photo: section of the chain links, heads of rivets and bolts, course of the weld seams (PLAN.md, Estimates). The seats are left as they are.
The side boards of the command post are copies of these and get their close-up parts in the same way."""
BEDS = ('flatbed', 'flatbed_board_l', 'flatbed_board_r', 'flatbed_gate', 'flatbed_bows', 'fm1_board_l', 'fm1_board_r')
KEEP = re.compile(r'(Fm1_)?(Bed_(Floor_\d|Under|Label.*|Sign_.*|Lash_Holes)|Gate_Reflector.*|Board_[LR]_Rail_Tape)$')
PARTS = {o.name: o for o in col.objects if o.type != 'EMPTY' and o.get('part') in BEDS and not KEEP.match(o.name)}
dome = lambda c, d, r: turned([(r, 0), (r * .92, r * .32), (r * .62, r * .58), (r * .2, r * .68)], c, d, 8)      # head of a rivet
hexbolt = lambda c, d, r, h: [turned([(r * 1.5, 0), (r * 1.5, h * .22), (r * 1.4, h * .3)], c, d, 12), turned([(r, h * .25), (r, h * .95), (r * .84, h * 1.15)], c, d, 6)]


def heads(o, n):
    """(middle, direction, radius, height) of every head in a mesh of studs(): first the foot, n corners each"""
    v = [o.matrix_world @ p.co for p in o.data.vertices]; out = []
    if len(v) % (2 * n): raise SystemExit(f'{o.name}: {len(v)} corners are no heads of {n}')
    for i in range(0, len(v), 2 * n): c, t = sum(v[i:i + n], Vector()) / n, sum(v[i + n:i + 2 * n], Vector()) / n; out.append((c, (t - c).normalized(), (v[i] - c).length, (t - c).length))
    return out


def put(name, parts, m, *old):
    for k in old: PARTS[k]['coarse'] = 1
    return join(name, parts, m)


def new(n, parts, m, *old):
    """as put(), with the model the part belongs to"""
    o = put(new_name(n), parts, m, *(old or (n,))); o['part'] = PARTS[n]['part']; return o


def edges(o, width, seg=2):
    q = o.modifiers.new('Bevel', 'BEVEL'); q.width = width; q.segments = seg; q.limit_method = 'ANGLE'; q.angle_limit = math.radians(35)


def links(o, r=.0021):
    """round links in place of the crossed flat ones of chain(): 16 corners each"""
    v = [o.matrix_world @ p.co for p in o.data.vertices]; out = []
    for i in range(0, len(v) - 15, 16):
        a = [sum(v[i + k:i + k + 4], Vector()) / 4 for k in (0, 4, 8, 12)]; c = sum(a, Vector()) / 4; t = ((a[1] + a[3]) - (a[0] + a[2])) / 4; e = (a[0] - a[2]) / 2      # middle, half the length, half the width
        out.append(pipe([c + t * x + e * y for x, y in ((-1, .45), (-.72, 1), (.72, 1), (1, .45), (1, -.45), (.72, -1), (-.72, -1), (-1, -.45))], r, 6, True))
    return out


for n, o in list(PARTS.items()):
    m = o.data.materials[0]
    if re.search(r'Rivets|Foot_Bolts', n): new(n, [dome(c, d, r) for c, d, r, h in heads(o, 8)], m); continue
    if re.search(r'Mount_Bolts|Latch.*_Bolts', n): new(n, [p for q in heads(o, 6) for p in hexbolt(*q)], m); continue
    if re.search(r'Floor_Screws', n): new(n, [turned([(r, 0), (r, h * .6), (r * .85, h)], c, d, 12) for c, d, r, h in heads(o, 10)], m); continue
    if '_Chain' in n: new(n, links(o), m); continue
    if n == 'Bed_Lash_Bars': new(n, [pipe(bend([(x - .038, y, ZF + .001), (x - .034, y, ZF + .0065), (x + .034, y, ZF + .0065), (x + .038, y, ZF + .001)], .006, 3), .0050, 10) for x, y in RINGS], m); continue
    if re.search(r'Hooks$', n):      # rope hooks: six corners round, 14 rings long
        v = [o.matrix_world @ p.co for p in o.data.vertices]; k = 6; step = len(bend([(0, .018, .002), (0, .018, .016), (0, -.024, .018), (0, -.024, .034), (0, -.002, .036)], .008, 3)) * k
        if len(v) % step: raise SystemExit(f'{n}: {len(v)} corners are no hooks')
        new(n, [pipe([sum(v[j:j + k], Vector()) / k for j in range(i, i + step, k)], .0042, 10) for i in range(0, len(v), step)], m); continue
    q = o.copy(); q.data = o.data.copy(); q.name = new_name(n); col.objects.link(q); fine(q); o['coarse'] = 1
    if o.type == 'CURVE': q.data.bevel_resolution += 2 if q.data.bevel_depth >= .012 else 1; continue
    b = [i for i in q.modifiers if i.type == 'BEVEL']
    if b: b[0].segments = 3
    elif min(o.dimensions) > .0025: edges(q, min(.002, min(o.dimensions) * .25))
    smooth(q, 32)
# ---- weld seams: posts of the rails on their feet, grab rails and steps on the gate, corner posts on the frame
def seam(name, like, runs): new_ = put(name, [bead(p, .0032, True, .007) for p in runs], GREEN); new_['part'] = PARTS[like]['part']


ring_ = lambda x, y, z: [Vector((a, b, z)) for a, b in ((x[0], y[0]), (x[1], y[0]), (x[1], y[1]), (x[0], y[1]))]
for s, n in KSL:
    f = []
    for j in range(4):
        k = f'Board_{n}_Post_{j}'; v = [o_.matrix_world @ p.co for o_ in (PARTS[k],) for p in o_.data.vertices]; f.append(ring_((min(p.x for p in v), max(p.x for p in v)), (min(p.y for p in v), max(p.y for p in v)), ZT + .0055))
    seam(f'Board_Seams_Fine_{n}', f'Board_{n}_Post_0', f)
    seam(f'Bed_Post_Seams_Fine_{n}', f'Bed_Post_R_{n}', [ring_(sorted((s * 1.062, s * BR)), y, ZS + .001) for y in ((BL[0], BL[0] + .052), (BL[1] - .046, BL[1]))])
seam('Gate_Seams_Fine', 'Gate', [[Vector((s * x + .0145 * math.cos(a), BL[0] + .017 + .0145 * math.sin(a), ZT + .001)) for a in (math.pi * k / 6 for k in range(12))] for s in (-1, 1) for x in (.575, .835)])
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); count = lambda o: sum(len(p.vertices) - 2 for p in o.evaluated_get(dg).to_mesh().polygons)
NEW = [o for o in col.objects if 'fine' in o and o.get('part') in BEDS]; print('FLATBED new', {b: (sum(count(o) for o in NEW if o['part'] == b), sum(count(o) for o in PARTS.values() if 'coarse' in o and o['part'] == b)) for b in BEDS}, sorted(((count(o), o.name) for o in NEW), reverse=True)[:14])
