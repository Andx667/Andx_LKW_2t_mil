"""Number plates, tactical signs, emblems and storage nets: flat faces with materials of their own, which the vehicle's marking component exchanges. Places after refs/ulrich_krkw: plates 074, 162; sign on the bonnet 074, 076, at the rear 064, 162; emblems 036, 070, 074, 042; nets 268.
Run by build_unimog.py after body_krkw.py, with their variables. Names start with Mark_: the export keeps their picture coordinates ('dial') and leaves them out of the thinning."""
slot = lambda n: bpy.data.materials.get(n) or mat(n, (.6, .6, .55)); EMB = mat('Emblem', (.75, .75, .73), .6)


def mark(name, c, right, up, w, h, m, uv=(0, 0, 1, 1), lift=.0025, outline=None, part_='truck', size=.6):
    """picture of w x h metres around c, seen from the side it faces. outline: corners from -1 to 1, nothing: the whole rectangle"""
    r, u = Vector(right).normalized(), Vector(up).normalized(); c = Vector(c) + r.cross(u) * lift; q = outline or [(-1, -1), (1, -1), (1, 1), (-1, 1)]; me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(c + r * a * w / 2 + u * b * h / 2) for a, b in q], [], [tuple(range(len(q)))]); me.materials.append(m); d = me.uv_layers.new(name='dial').data
    for l, (a, b) in zip(me.loops, q): d[l.index].uv = (uv[0] + (a + 1) / 2 * uv[2], uv[1] + (b + 1) / 2 * uv[3])
    o = bpy.data.objects.new(name, me); col.objects.link(o); o['size'] = size; o['part'] = part_; return o


CIRCLE = [(math.cos(math.pi * k / 24), math.sin(math.pi * k / 24)) for k in range(48)]
emblem = lambda n, c, right, up, r, part_='krkw', outline=CIRCLE, size=2, lift=.0025: mark('Mark_Emblem_' + n, c, right, up, 2 * r, 2 * r, EMB, outline=outline, part_=part_, size=size, lift=lift)
UP = Vector((0, 0, 1))
# ---- emblems: sides, rear (one half on each leaf), bonnet, plate before the grille, case in the box
for s, n in ((-1, 'L'), (1, 'R')):
    emblem(n, (s * 1.120, -1.560, 1.890), (0, s, 0), UP, .450); half = [p for p in CIRCLE if p[0] * s > .02]; half.sort(key=lambda p: math.atan2(p[1], p[0] * s)); edge = math.sqrt(1 - .0103 ** 2); half = [(s * .0103, -edge), *half, (s * .0103, edge)]
    emblem('Rear_' + n, (0, -2.9035, 1.470), (1, 0, 0), UP, .290, 'krkw_door_' + n.lower(), half if s > 0 else half[::-1])
BON = lambda y: 1.895 - .4 * (y - 1.76); BU = Vector((0, -1, .4)).normalized(); emblem('Bonnet', (0, 2.150, BON(2.150)), (-1, 0, 0), BU, .185, 'truck', lift=.003)
gy = 2.455 - (1.360 - 1.50) * .1316 + .055; lathe('Emblem_Plate', [(.128, 0), (.130, .002), (.128, .004)], (.670, gy, 1.360), DARK, 40, 'y'); emblem('Grille', (.670, gy + .004, 1.360), (-1, 0, 0), UP, .125, 'truck', lift=.0015); boxes('Emblem_Plate_Stays', [((x, x + .012), (gy - .06, gy), (1.355, 1.367)) for x in (.60, .73)], DARK, .1)
emblem('Case', (-.75, .015, BFLOOR + .455), (1, 0, 0), UP, .045, 'krkw_kit', size=.3)
# ---- plates, 520 x 110 mm: ground picture and six digits
PLATE = slot('Number_Plate'); DIGITS = (.385, .485, .580, .725, .820, .918)
def plate(tag, c, right, up):
    r = Vector(right); mark(f'Mark_Plate_{tag}', c, r, up, .52, .11, PLATE, (0, 1 - .11 / .54, 1, .11 / .54), .001)
    for i, x in enumerate(DIGITS): mark(f'Mark_{tag}_{i + 1}', Vector(c) + r * (x - .5) * .52, r, up, .050, .084, slot(f'Plate_Digit{i + 1}'), lift=.002)


LU = Vector((0, -.613, 1)).normalized(); plate('Front', (.503, lip(1.572) + .0155, 1.572), (-1, 0, 0), LU); plate('Rear', (-.6825, -2.8682, .8425), (1, 0, 0), UP)


def sign(tag, c, right, up, k=1., part_='truck'):
    """echelon above, symbol in its frame, two characters left and three right of it"""
    r, u = Vector(right).normalized(), Vector(up).normalized()
    for n, x, y, w, h in [('Symbol', 0, 0, .200, .150), ('Echelon', 0, .080, .100, .030)] + [(f'Left{i + 1}', -.156 + .042 * i, -.033, .040, .064) for i in range(2)] + [(f'Right{i + 1}', .114 + .042 * i, -.033, .040, .064) for i in range(3)]:
        mark(f'Mark_{tag}_{n}', Vector(c) + r * x * k + u * y * k, r, u, w * k, h * k, slot('Sign_' + n), part_=part_)


r = Vector((-1, 0, 0)); mark('Mark_Plate_Second', (-.270, 2.6005, .948), r, UP, .52, .11, PLATE, (0, 1 - .11 / .54, 1, .11 / .54), .013, part_='generator')      # below the generator, which hides the one on the bonnet
for i, x in enumerate(DIGITS): mark(f'Mark_Second_{i + 1}', Vector((-.270, 2.6015, .948)) + r * (x - .5) * .52, r, UP, .050, .084, slot(f'Plate_Digit{i + 1}'), lift=.013, part_='generator')
sign('Bonnet', (-.640, 2.290, BON(2.290)), (-1, 0, 0), BU, .8); sign('Rear', (-.900, -2.9005, 1.500), (1, 0, 0), UP, .7, 'krkw_door_l')
sign('Cabin', (-.729, -2.7205, 2.055), (1, 0, 0), UP, .8, 'fm1')      # ulrich_fm1 085
# ---- storage nets at the front wall: a picture with holes, seen from both sides
for s, x in ((-1, -.52), (1, .22)):
    for k in (1, -1): mark(f'Mark_Net_{s}{k}', (x + .15, .232, 2.480), (k, 0, 0), UP, .30, .16, slot('Net'), (0, 0, 1, 1) if k > 0 else (1, 0, -1, 1), .001, part_='krkw_kit', size=.3)
# ---- BAT: crystal on the roof, over its rear hatch [ulrich_bat 070], case on the chest
def draped(name, c, r, z, keep=lambda x, y: True, part_='bat_roof'):
    """disc seen from above that lies on a height z(x)"""
    n, v, f, w = 12, [], [], []
    for j in range(n + 1):
        for i in range(n + 1): a, b = 2 * i / n - 1, 2 * j / n - 1; k = max(abs(a), abs(b)) / max(math.hypot(a, b), 1e-9); a, b = a * k, b * k; v.append((c[0] + a * r, c[1] + b * r, z(c[0] + a * r) + .003)); w.append(((a + 1) / 2, (b + 1) / 2))
    f = [q for j in range(n) for i in range(n) for q in [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i)] if keep(sum(v[k][0] for k in q) / 4, sum(v[k][1] for k in q) / 4)]
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.materials.append(EMB); d = me.uv_layers.new(name='dial').data
    for l in me.loops: d[l.index].uv = w[l.vertex_index]
    o = bpy.data.objects.new(name, me); col.objects.link(o); o['size'] = 3; o['part'] = part_


draped('Mark_Emblem_Roof', (0, -1.72), .52, lambda x: KROOF(x, .54, 2.830)); draped('Mark_Emblem_Roof_Hatch', (0, -1.72), .52, lambda x: 2.862, lambda x, y: abs(x) < .295 and KHATCH[0][0] - .025 < y < KHATCH[0][1] + .025)
emblem('Bat_Case', (-.895, .035, BFLOOR + .49), (1, 0, 0), UP, .045, 'bat_room', size=.3)
