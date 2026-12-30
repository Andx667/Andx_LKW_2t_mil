"""Close-up parts of the medical box and of the command post's cabin, only for the nearest detail level (issue 8). Run by build_unimog.py after flatbed_closeup.py with a copy of the variables; FM1 = those of cabin_fm1.py.
As there: 'fine' takes the place of 'coarse', which stays in the farther levels. Turned parts, bolts and thin bars are made again with more sides from the calls noted() has kept in CALLS, everything else is a copy with rounder edges. Places and sizes stay those of the coarse parts.
New is only what the coarse parts show as a flat picture: the openings of the cabin's castings are hollow. The insides (Room_) and the supports, masts and whips stay as they are.
Not from a photo: heads of rivets and bolts, depth of the openings (PLAN.md, Estimates)."""
BODIES = ('krkw', 'krkw_door_l', 'krkw_door_r', 'krkw_door_side', 'krkw_step_rear', 'krkw_step_side', 'fm1', 'fm1_door', 'fm1_ladder', 'fm1_rail')
KEEP = re.compile(r'(Room_|Ladder_Teeth_|Mark_|Fm1_Door_In_|Horn_|Body_Blue_|Blue_|KDoor_(Label|Side_(Label|Basket|Clips|Net))|KDoor_Clips|Fm1_(Label|Sign|Roof_Tread|Corner_Rims|Door_Pane)|.*(Glass|Net|Label|Pane)(_|$))')
PARTS = {o.name: o for o in col.objects if o.type != 'EMPTY' and o.get('part') in BODIES and not KEEP.match(o.name)}
dome = lambda c, d, r: turned([(r, 0), (r * .8, r * .45), (r * .3, r * .66)], c, d, 6)
hexbolt = lambda c, d, r, h: [turned([(r * 1.5, 0), (r * 1.5, h * .22), (r * 1.4, h * .3)], c, d, 12), turned([(r, h * .25), (r, h * .95), (r * .84, h * 1.15)], c, d, 6)]


def moved(o, q):
    """where a part has been moved to after it was made: q is the same call again. None if it was changed in another way"""
    a, b = ([Vector(v.co) for v in p.data.vertices] for p in (q, o))
    if len(a) != len(b): return None
    if max((x - y).length for x, y in zip(a, b)) < 1e-5: return Matrix()
    i = max(range(len(a)), key=lambda k: (a[k] - a[0]).length); u = (a[i] - a[0]).normalized(); j = max(range(len(a)), key=lambda k: (a[k] - a[0]).cross(u).length)
    def frame(p): x = (p[i] - p[0]).normalized(); z = x.cross(p[j] - p[0]).normalized(); return Matrix.Translation(p[0]) @ Matrix((x, z.cross(x), z)).transposed().to_4x4()
    M = frame(b) @ frame(a).inverted(); return M if max((M @ x - y).length for x, y in zip(a, b)) < 1e-4 else None


def edges(o, width, seg=2):
    q = o.modifiers.new('Bevel', 'BEVEL'); q.width = width; q.segments = seg; q.limit_method = 'ANGLE'; q.angle_limit = math.radians(35)


def new(q, n, o):
    q.name = new_name(n); q['part'] = o['part']; q.matrix_world = o.matrix_world.copy(); fine(smooth(q, 40)); o['coarse'] = 1; return q


def again(n, o):
    """the call once more with more sides; False if that does not fit"""
    f, a, k = CALLS[n]; kind = f.__name__; m = o.data.materials[0]
    order = {'lathe': ('prof', 'c', 'm', 'n', 'axis', 'caps'), 'studs': ('items', 'r', 'h', 'm', 'n', 's'), 'wires': ('lines', 'r', 'm', 's', 'n')}[kind]; call = {**dict(zip(order, a)), **k}
    t = f('Tool', **call); M = moved(o, t); bpy.data.objects.remove(t)
    if M is None: return False
    if kind == 'studs':
        r, h = call['r'], call['h']; head = (lambda c, d: [dome(c, d, r)]) if 'Rivet' in n else (lambda c, d: hexbolt(c, d, r, h)) if call.get('n', 6) == 6 else lambda c, d: [turned([(r, 0), (r, h * .7), (r * .8, h)], c, d, 14)]
        q = join('Tool', [p for c, d in call['items'] for p in head(c, d)], m)
    elif kind == 'lathe':
        q = f('Tool', **{**call, 'n': min(max(24, 2 * call.get('n', 48)), 48)})
        if max(o.dimensions) > .03: edges(q, .0012, 1)
    else: q = f('Tool', **{**call, 'n': {3: 4, 4: 6, 5: 8}.get(call.get('n', 4), 12)})
    q.data.transform(M); new(q, n, o); return True


kept = []
for n, o in list(PARTS.items()):
    if n.startswith('Fm1_Corner_') and re.match(r'Fm1_Corner_(\d|Openings)$', n): continue
    if n in CALLS and o.type == 'MESH' and not o.modifiers:
        if again(n, o): continue
        kept.append(n)
    q = o.copy(); q.data = o.data.copy(); q.name = new_name(n); col.objects.link(q); fine(q); o['coarse'] = 1
    if o.type == 'CURVE': q.data.bevel_resolution += 2 if q.data.bevel_depth >= .012 else 1; continue
    b = [i for i in q.modifiers if i.type == 'BEVEL']; t = min(o.dimensions)
    if b: b[0].segments = 3
    elif t > .0025: edges(q, min(.002, t * .25))
    smooth(q, 32)
# ---- castings of the cabin: hollow behind their openings; the wall ends at them, or it would show inside
A_ = FM1['A_']; carve = FM1['carve']
for i, (x, y, z) in enumerate(FM1['castings']):
    o = PARTS[f'Fm1_Corner_{i}']; q = o.copy(); q.data = o.data.copy(); q.name = f'Fm1_Corner_Fine_{i}'; col.objects.link(q); fine(q); o['coarse'] = 1; q.modifiers.clear()
    b = q.modifiers.new('Bevel', 'BEVEL'); b.width = .009; b.segments = 3; b.limit_method = 'ANGLE'
    for c, d in FM1['slots']:
        c = Vector(c)
        if not all(min(p) - .03 < c[k] < max(p) + .03 for k, p in enumerate((x, y, z))): continue
        r = Vector(d).to_track_quat('Z', 'Y'); ring_ = lambda h: [c + r @ Vector((.021 * math.cos(t), .021 * math.sin(t) + (.018 if math.sin(t) >= 0 else -.018), h)) for t in (2 * math.pi * (k + .5) / 24 for k in range(24))]
        t = mesh('Tool', ring_(-.036) + ring_(.02), [tuple(range(24)), tuple(range(24, 48))] + [(k, (k + 1) % 24, (k + 1) % 24 + 24, k + 24) for k in range(24)], BLACK); carve(q, t)
    smooth(q, 40)
PARTS['Fm1_Corner_Openings']['coarse'] = 1
for n in ('Fm1_Shell_Fine', *(o.name for o in list(col.objects) if o.name.startswith('Fm1_Edges_') and 'fine' in o)):
    for x, y, z in FM1['castings']: carve(col.objects[n], box('Tool', *([min(p) + .004, max(p) - .004] for p in (x, y, z)), BLACK, 0))
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); count = lambda o: sum(len(p.vertices) - 2 for p in o.evaluated_get(dg).to_mesh().polygons)
NEW = [o for o in col.objects if 'fine' in o and o.get('part') in BODIES]; print('BODIES new', {b: (sum(count(o) for o in NEW if o['part'] == b), sum(count(o) for o in PARTS.values() if 'coarse' in o and o['part'] == b)) for b in BODIES}, sorted(((count(o), o.name) for o in NEW), reverse=True)[:20], 'not made again', kept)
