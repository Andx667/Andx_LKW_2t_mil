"""MG3 of the co-driver: gun with cradle and belt box, ring with what turns on it. Run by build_unimog.py with its variables, after cab_variants.py (hatch, hood and frame below the ring).
The gun with cradle, bracket and box is the model of kingstonlee96; ring, gun rest and back rest follow the close-ups in refs/ulrich_flatbed [133-139, 189-197].
Names: Mount_Base_ stays, Mount_Ring_ turns, Mount_Jaw_, MG3_Box and MG3_Lid swing with the post, all other MG3_ go up and down with the gun. Cover, handle, bolt, barrel, trigger and every round have a bone of their own."""
from mathutils import Euler
GUNB = mat('Gun_Black', (.021, .0215, .023), .5); GUNS = mat('Gun_Steel', (.16, .16, .155), .35); BRASS = mat('Gun_Brass', (.42, .26, .09), .35); COPPER = mat('Gun_Copper', (.36, .15, .07), .35)
RT = RINGZ + .055; since = names()      # top of the ring
# The gun is the model of kingstonlee96 (CC BY 4.0, third_party/mg3_kingstonlee96), with its cradle, bracket, post and box. Its own coordinates: bore = y axis, muzzle at .64, butt at -.585.
GUN0 = Vector((HX, HY + .50, RINGZ + .325)); JAW = GUN0 + Vector((.008, -.076, -.080)); PITCH = GUN0 + Vector((0, -.2715, -.080))      # origin of the gun, axis of its post, bolt it tilts on
SIGHT_UP = 5.6; PITCH_ROUND, ROUNDS = .0145, 20      # distance of two rounds in the belt; the last ones wait in the box and come out when the gun looks up
HINGES = dict(cover=(0, -.022, .047), handle=(.05, -.18, -.015), bolt=(.014, -.09, .025), barrel=(0, .2, 0), trigger=(0, -.166, -.050), box=(-.170, -.077, -.056), lid=(-.245, -.077, -.010), hand_l=(-.066, -.464, -.056), hand_r=(.028, -.322, -.068))
BELT_PATH = [(.016, .0275), (-.028, .0275), (-.0425, .0265), (-.058, .0255), (-.074, .0235), (-.0885, .0175), (-.102, .0095), (-.1145, .0015), (-.127, -.0045), (-.1405, -.0095), (-.1545, -.0135), (-.1685, -.0155), (-.183, -.0165), (-.197, -.0165), (-.2115, -.0162), (-.2265, -.0160), (-.234, -.028), (-.234, -.095)]      # x, z from inside the receiver over the edge of the box down into it


def along(path, d):
    """point and direction at the distance d from the start of a line"""
    for (x, z), (x1, z1) in zip(path, path[1:]):
        l = math.dist((x, z), (x1, z1))
        if d <= l or (x1, z1) == path[-1]: return x + (x1 - x) * d / l, z + (z1 - z) * d / l, math.atan2(z - z1, x - x1)
        d -= l


def load_gun():
    """sorts the loose pieces of the original by what they do; the name decides the bone (export_unimog.py)"""
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(HERE, 'third_party', 'mg3_kingstonlee96', 'mg3_parts.glb')); got = {}
    for o in [o for o in bpy.data.objects if o not in old]:
        if o.type == 'MESH': me = o.data.copy(); me.transform(o.matrix_world); got[o.name.split('.')[0]] = me
        bpy.data.objects.remove(o)
    box_ = {k: [(min(v.co[i] for v in me.vertices), max(v.co[i] for v in me.vertices)) for i in range(3)] for k, me in got.items()}; faces = {k: len(me.polygons) for k, me in got.items()}
    for me in got.values():      # the file has every face on its own: weld them, or everything looks faceted and falls into thousands of pieces on the sheet
        b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts, dist=2e-5); b.to_mesh(me); b.free()
        if 'custom_normal' in me.attributes: me.attributes.remove(me.attributes['custom_normal'])
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(35))
    def near(at, tol=.004): return min((k for k in got), key=lambda k: sum(abs(box_[k][i][j] - at[j][i]) for i in range(3) for j in (0, 1)))
    NAMED = {'Receiver': ((-.032, -.412, -.032), (.032, .64, .044)), 'Stock': ((-.03, -.585, -.089), (.029, -.391, .05)), 'Barrel': ((-.017, -.018, -.017), (.018, .545, .019)), 'Cover': ((-.045, -.348, .014), (.032, -.027, .05)), 'Cover_Plate': ((-.042, -.173, .044), (.021, -.033, .053)),
        'Handle': ((.032, -.221, -.059), (.077, -.127, .031)), 'Handle_Slide': ((.03, -.243, -.03), (.065, -.182, -.008)), 'Bolt': ((.007, -.118, .018), (.022, -.065, .033)), 'Trigger': ((-.002, -.18, -.073), (.001, -.16, -.048)), 'Box': ((-.243, -.114, -.102), (-.098, -.039, -.011)), 'Lid': ((-.245, -.115, -.01), (-.096, -.038, .028)),
        'Bracket': ((-.251, -.312, -.163), (.037, -.03, -.043)), 'Post': ((-.027, -.111, -.209), (.043, -.041, -.163)), 'Bracket_Bolt': ((-.097, -.288, -.096), (-.028, -.255, -.064)), 'Cradle': ((-.082, -.388, -.124), (-.005, -.088, -.033)), 'Cradle_Tube': ((-.087, -.098, -.094), (.02, .27, -.027))}
    use = {near(v): n for n, v in NAMED.items()}
    if len(use) != len(NAMED): raise SystemExit('MG3: pieces of the original not found')
    WOOD = ('Stock', 'Grip'); rounds = sorted((k for k in got if faces[k] == 796), key=lambda k: -box_[k][0][0]); links = sorted((k for k in got if faces[k] == 422), key=lambda k: -box_[k][0][0]); ends = [k for k in got if faces[k] == 136 and box_[k][0][1] < -.2]
    for i, (k, me) in enumerate(sorted(got.items())):
        if k in rounds or k in links or k in ends: continue
        (x0, x1), (y0, y1), (z0, z1) = box_[k]; n = use.get(k)
        if not n: n = 'Cover_Part_%d' % i if z0 >= .026 and -.352 < y0 and y1 < -.015 and x1 - x0 < .06 else 'Cradle_Part_%d' % i if z1 < -.018 and (x0 < -.04 or y0 > -.05) else 'Grip_%d' % i if z0 < -.1 else 'Part_%d' % i
        jaw = n in ('Bracket', 'Bracket_Bolt', 'Post'); m = GREEN if jaw and n != 'Bracket_Bolt' or n.startswith(('Cradle', 'Box', 'Lid')) else GUNS if n in ('Bolt', 'Barrel', 'Bracket_Bolt') else BLACK if n.startswith(WOOD) else GUNB
        if y0 > .017 and y1 < .122 and z0 > .043 and abs(x0) < .012: me.transform(Matrix.Translation((0, .112, .048)) @ Matrix.Rotation(-math.radians(SIGHT_UP), 4, 'X') @ Matrix.Translation((0, -.112, -.048)))      # rear sight: leaf raised until its top and the bead are level
        if .015 < y0 and y1 < .035 and x1 - x0 < .03 and .070 < max(v.co.z for v in me.vertices) < .076:      # its notch deeper and wider, or the bead cannot be seen in it
            top = max(v.co.z for v in me.vertices); print('MG3 notch', sum(top - .003 < v.co.z < top - .0012 and abs(v.co.x + .0004) < .0008 for v in me.vertices))
            for v in me.vertices:
                if v.co.z > top - .003 and abs(v.co.x + .0004) < .0024: v.co.x = -.0004 + (v.co.x + .0004) * 1.5; v.co.z -= .0025 if v.co.z < top - .0012 and abs(v.co.x + .0004) < .0012 else 0
        if y0 > .44 and y1 < .48 and z1 > .070:      # bead: wider and a little higher
            for v in me.vertices:
                if v.co.z > .062: v.co.x = -.0003 + (v.co.x + .0003) * 1.5; v.co.z += .0006
        me.transform(Matrix.Translation(GUN0)); me.materials.clear(); me.materials.append(m); me.polygons.foreach_set('material_index', [0] * len(me.polygons)); o = bpy.data.objects.new(('Mount_Jaw_' if jaw else 'MG3_') + n, me); col.objects.link(o)
    # belt: the original's round and link, thinned out, once for every place
    def thin(me, ratio, name):
        o = bpy.data.objects.new(name, me); col.objects.link(o); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = ratio; bpy.context.view_layer.update(); r = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); return r
    k = rounds[-2]; q = links[-2]; c = Vector(((box_[k][0][0] + box_[k][0][1]) / 2, 0, (box_[k][2][0] + box_[k][2][1]) / 2)); R_, L_ = got[k].copy(), got[q].copy()
    for me in (R_, L_): me.transform(Matrix.Translation(-c))
    R_, L_ = thin(R_, .34, 'r'), thin(L_, .42, 'l'); tip = box_[k][1][1] - .017; tips = [p.center.y > tip for p in R_.polygons]
    for i in range(ROUNDS):
        x, z, a = along(BELT_PATH, .044 + PITCH_ROUND * i); M = Matrix.Translation(GUN0 + Vector((x, 0, z))) @ Matrix.Rotation(-a, 4, 'Y')
        for me, n in ((R_, 'Round'), (L_, 'Link')):
            me = me.copy(); me.transform(M); me.materials.clear()
            for m in ((BRASS, COPPER) if n == 'Round' else (GUNB,)): me.materials.append(m)
            me.polygons.foreach_set('material_index', [int(t) for t in tips] if n == 'Round' else [0] * len(me.polygons)); o = bpy.data.objects.new(f'MG3_{n}_{i:02d}', me); col.objects.link(o); o['size'] = .3
    print('MG3', len(got), 'pieces,', sum(len(o.data.polygons) for o in col.objects if o.name.startswith(('MG3_', 'Mount_Jaw_'))), 'faces')


load_gun()
for o in col.objects:
    if o.name.startswith(('MG3_', 'Mount_Jaw_')) and 'size' not in o:
        q = [Vector(c) for c in o.bound_box]; d = max((a - b).length for a in q for b in q); o['size'] = 2 if d > .3 else .3 if d > .06 else .05
part('mg3', since); since = names()
# ---- what stays: plate on the clamps of the frame
lathe('Mount_Base_Plate', [(.368, 0), (.452, 0), (.452, .010), (.368, .010), (.368, 0)], (HX, HY, RINGZ - .006), GREEN, 56, 'z', False); studs('Mount_Base_Bolts', [((HX + .438 * math.cos(a), HY + .438 * math.sin(a), RINGZ + .003), (0, 0, 1)) for a in (math.pi * (k + .5) / 8 for k in range(16))], .008, .008)
# ---- what turns: race, foot of the post, brake, roller, gun rest, back rest
polar = lambda deg, rad=.408: Vector((HX + rad * math.sin(math.radians(deg)), HY + rad * math.cos(math.radians(deg)), RT))      # 0 = at the gun, negative = left of it
lathe('Mount_Ring_Race', [(.378, .006), (.424, .006), (.432, .014), (.432, .047), (.424, .055), (.378, .055), (.372, .049), (.372, .012), (.378, .006)], (HX, HY, RINGZ), GREEN, 64, 'z', False); lathe('Mount_Ring_Groove', [(.4325, .026), (.4345, .028), (.4345, .034), (.4325, .036)], (HX, HY, RINGZ), DARK, 64, 'z', False)
studs('Mount_Ring_Bolts', [((*polar(d)[:2], RT - .001), (0, 0, 1)) for d in (-150, -128, -28, 40, 64, 88, 112, 136, 160)], .0085, .008)
prism('Mount_Ring_Foot', fillet([(HX - .095, HY + .376), (HX + .100, HY + .376), (HX + .078, HY + .474), (HX + .060, HY + .490), (HX - .044, HY + .490), (HX - .062, HY + .474)], .012), 'z_', RT - .002, RT + .012, GREEN, .003); studs('Mount_Ring_Foot_Bolts', [((HX + x, HY + y, RT + .011), (0, 0, 1)) for x in (-.066, .082) for y in (.392, .455)], .009, .008)
lathe('Mount_Ring_Socket', [(.050, 0), (.045, .008), (.041, .012), (.041, .052), (.044, .055), (.044, .066), (.0335, .068), (.0335, .040)], (JAW.x, JAW.y, RT + .012), DARK, 28, 'z', False); lathe('Mount_Ring_Socket_Pin', [(.006, -.056), (.006, .056)], (JAW.x, JAW.y, RT + .046), GUNS, 10, 'x')
def chain(name, pts, link=.0105, r=.0021):
    """links along a hanging line, every second one turned by a quarter"""
    P = [Vector(p) for p in pts]; L = [0]
    for a, b in zip(P, P[1:]): L.append(L[-1] + (b - a).length)
    n = max(3, int(L[-1] / (link * 1.35))); v, f = [], []
    for i in range(n):
        d = L[-1] * (i + .5) / n; k = next(j for j in range(1, len(L)) if L[j] >= d); t = (P[k] - P[k - 1]).normalized(); c = P[k - 1] + t * (d - L[k - 1]); u = t.orthogonal().normalized(); w = t.cross(u)
        if i % 2: u, w = w, -u
        s = len(v)
        for j in range(10):
            a = 2 * math.pi * j / 10; e = c + t * link * math.cos(a) + u * link * .6 * math.sin(a); o_ = (t * math.cos(a) + u * math.sin(a)).normalized(); v += [e + o_ * r, e + w * r, e - o_ * r, e - w * r]
        f += [(s + j * 4 + q, s + j * 4 + (q + 1) % 4, s + (j + 1) % 10 * 4 + (q + 1) % 4, s + (j + 1) % 10 * 4 + q) for j in range(10) for q in range(4)]
    return small(mesh(name, v, f, DARK), .1)


hang = lambda a, b, drop, n=9: [Vector(a).lerp(Vector(b), k / n) - Vector((0, 0, drop * 4 * k / n * (1 - k / n))) for k in range(n + 1)]
chain('Mount_Ring_Chain_0', hang((HX - .058, HY + .462, RT + .014), (JAW.x - .054, JAW.y - .002, RT + .046), .016)); chain('Mount_Ring_Chain_1', hang((JAW.x + .054, JAW.y + .002, RT + .046), (HX + .108, HY + .398, RT + .022), .014))
# gun rest, folded down behind the post on the right: two bars, spring, black jaws [191, 193, 133]
c = polar(31); d = Vector((.006, .046, .110)); e = Vector((c.x, c.y, RT + .018)); boxes('Mount_Ring_Rest_Foot', [((c.x - .032, c.x + .032), (c.y - .034, c.y + .030), (RT - .002, RT + .008))] + [((c.x + s * .020 - .0025, c.x + s * .020 + .0025), (c.y - .020, c.y + .020), (RT + .006, RT + .036)) for s in (-1, 1)], GREEN, .3); lathe('Mount_Ring_Rest_Axle', [(.006, -.028), (.006, .028)], (c.x, c.y, RT + .024), GUNS, 10, 'x')
tube('Mount_Ring_Rest_Rod', [e, e + d], .0055, DARK, res=1); q = d.normalized(); u = q.orthogonal().normalized(); w = q.cross(u); tube('Mount_Ring_Rest_Spring', [e + d * (.14 + .60 * i / 100) + (u * math.cos(i * 2 * math.pi / 10) + w * math.sin(i * 2 * math.pi / 10)) * .0115 for i in range(101)], .0021, GUNS, res=0)['size'] = .1
for i, s in enumerate((-1, 1)): o = prism(f'Mount_Ring_Rest_Jaw_{i}', fillet([(-.020, -.022), (.020, -.022), (.026, .006), (.016, .034), (.006, .034), (.008, .010), (-.010, .008), (-.014, .030), (-.024, .030), (-.028, .004)], .004), 'x', s * .018 - .003, s * .018 + .003, GUNB, .001); o.data.transform(Matrix.Translation(e + d + q * .012) @ Matrix.Rotation(math.radians(-22), 4, 'X'))
o = box('Mount_Ring_Rest_Block', (-.016, .016), (-.017, .017), (-.018, .004), GUNB, .003); o.data.transform(Matrix.Translation(e + d + q * .012) @ Matrix.Rotation(math.radians(-22), 4, 'X'))
# roller with two discs, brake with ball knob, clamp: left of the gun [139, 193]
c = polar(-58); box('Mount_Ring_Roller_Foot', (c.x - .055, c.x + .055), (c.y - .030, c.y + .030), (RT - .002, RT + .010), GREEN, .003); boxes('Mount_Ring_Roller_Ears', [((c.x + s * .030 - .003, c.x + s * .030 + .003), (c.y - .016, c.y + .016), (RT + .008, RT + .060)) for s in (-1, 1)], GREEN, .3); lathe('Mount_Ring_Roller', [(.001, -.052), (.030, -.052), (.034, -.049), (.034, -.043), (.030, -.040), (.012, -.038), (.012, -.024), (.020, -.022), (.020, .022), (.012, .024), (.012, .038), (.030, .040), (.034, .043), (.034, .049), (.030, .052), (.001, .052)], (c.x, c.y, RT + .046), GREEN, 28, 'x')
c = polar(-84); box('Mount_Ring_Brake', (c.x - .040, c.x + .034), (c.y - .050, c.y + .050), (RT - .002, RT + .018), GREEN, .005); lathe('Mount_Ring_Brake_Hub', [(.017, 0), (.017, .010), (.012, .014), (.001, .014)], (c.x, c.y, RT + .018), GREEN, 18, 'z'); tube('Mount_Ring_Brake_Lever', bend([(c.x, c.y, RT + .026), (c.x + .004, c.y + .012, RT + .050), (c.x + .002, c.y + .020, RT + .098)], .02), .0055, GREEN, res=1); lathe('Mount_Ring_Brake_Knob', [(.005, -.016), (.012, -.011), (.0155, -.002), (.0145, .006), (.009, .013), (.001, .0155)], (c.x + .002, c.y + .021, RT + .110), DARK, 16, 'z')
c = polar(-108); box('Mount_Ring_Clamp', (c.x - .040, c.x + .040), (c.y - .030, c.y + .030), (RT - .002, RT + .014), GREEN, .004); lathe('Mount_Ring_Clamp_Knob', [(.006, 0), (.006, .022), (.020, .024), (.020, .031), (.001, .031)], (c.x - .040, c.y, RT + .006), DARK, 14, 'x').data.transform(Matrix.Translation((2 * (c.x - .040), 0, 0)) @ Matrix.Scale(-1, 4, (1, 0, 0))); bpy.data.objects['Mount_Ring_Clamp_Knob'].data.flip_normals()
# back rest: curved sheet on the rear of the ring, leaning out, its upper edge rolled [191, 193, 197]
PROF = [(.418, .000), (.424, .030), (.440, .065), (.462, .096), (.482, .112), (.494, .108), (.496, .096)]; A_ = 24; v, f = [], []
for d in (0, .0025):
    for k in range(A_ + 1):
        a = math.radians(180 + 58 * (2 * k / A_ - 1)); low = 1 - .35 * max(0, abs(2 * k / A_ - 1) - .8) / .2
        for r, z in PROF: v.append((HX + (r - d) * math.sin(a), HY + (r - d) * math.cos(a), RT - .004 + z * low))
K = len(PROF); m = (A_ + 1) * K
for i in range(A_):
    for k in range(K - 1): c_ = i * K + k; f += [(c_, c_ + K, c_ + K + 1, c_ + 1), (m + c_, m + c_ + 1, m + c_ + K + 1, m + c_ + K)]
rim = list(range(K)) + [i * K + K - 1 for i in range(1, A_ + 1)] + [A_ * K + k for k in range(K - 2, -1, -1)] + [i * K for i in range(A_ - 1, 0, -1)]; f += [(a, b, m + b, m + a) for a, b in zip(rim, rim[1:] + rim[:1])]
o = mesh('Mount_Ring_Backrest', v, f, GREEN)
for p in o.data.polygons: p.use_smooth = True
o.data.set_sharp_from_angle(angle=math.radians(40)); boxes('Mount_Ring_Backrest_Feet', [((polar(d).x - .022, polar(d).x + .022), (polar(d).y - .022, polar(d).y + .022), (RT - .002, RT + .008)) for d in (138, 180, 222)], GREEN, .3)
part('mount', since); since = names()
GUNP = dict(mount=(HX, HY, RINGZ), jaw=tuple(JAW), gun=tuple(GUN0), pitch=tuple(PITCH), muzzle=tuple(GUN0 + Vector((0, .64, 0))), port=tuple(GUN0 + Vector((.034, -.085, .025))), **{'gun_' + k: tuple(GUN0 + Vector(v)) for k, v in HINGES.items()}, **{f'gun_belt_{i:02d}': tuple(GUN0 + Vector((along(BELT_PATH, .044 + PITCH_ROUND * i)[0], 0, along(BELT_PATH, .044 + PITCH_ROUND * i)[1]))) for i in range(ROUNDS)}, gunner=(HX, HY, STAND + .005), cab_rear=(0, CB, 2.3), cab_rear_two=(0, CB, 2.3), cab_roof=(0, 1.0, SEAM), cab_roof_mg3=(0, 1.0, SEAM))
