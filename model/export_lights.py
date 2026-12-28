"""Export of what only glows: rotating lights, the lamps in the medical box and the one in the workshop. Thin shells over the modelled lamps, no baking.
Run after build_unimog.py: blender -b --factory-startup unimog.blend -P export_lights.py       writes export/manifest_lights.json for tools/build_addon.py"""
import bpy, json, math, os, sys
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True; import manifest; OUT = os.path.join(HERE, '..', 'addon', 'Assets', 'Vehicles', 'Wheeled', 'Unimog', 'Lights'); os.makedirs(OUT, exist_ok=True)
O, MAN = bpy.data.objects, {}; bpy.context.view_layer.update()
def box_of(n): c = [O[n].matrix_world @ v.co for v in O[n].data.vertices]; return [(min(p[i] for p in c), max(p[i] for p in c)) for i in range(3)]


def save(name, verts, faces, uvs=None):
    """faces: (corners, material)"""
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], [f for f, _ in faces]); names = sorted({m for _, m in faces})
    for m in names: me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
    me.polygons.foreach_set('material_index', [names.index(m) for _, m in faces]); u = me.uv_layers.new(name='UVMap').data
    if uvs: [setattr(u[i], 'uv', q) for i, q in enumerate(uvs)]
    me.validate(); me.shade_smooth()
    c = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c); c.objects.link(O.new(name + '_LOD0', me)); bpy.context.view_layer.update(); f = os.path.join(OUT, name + '.fbx')
    bpy.ops.export_scene.fbx(filepath=f, collection=name, global_scale=1.0, check_existing=False, use_selection=False, object_types={'MESH'}, add_leaf_bones=False, bake_anim=False)
    manifest.no_user_name(f); MAN[name] = {'meshes': {name + '_LOD0': len(me.polygons)}, 'colliders': {}, 'materials': names, 'points': {}, 'bones': {}}


# ---- blue light: all three domes have the same shape. Origin in the middle of the foot of the dome, the bright side looks along +Y
def shell(grow, a0, a1, n, mat, prof=((.054, .002), (.055, .016), (.050, .109), (.040, .122), (.004, .126))):
    k = len(prof); v, f = [], []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        for j, (r, z) in enumerate(prof): v.append(((r + grow) * math.sin(a), (r + grow) * math.cos(a), z + grow * (j > 1)))
    for i in range(n):
        for j in range(k - 1): f.append((((i + 1) * k + j, i * k + j, i * k + j + 1, (i + 1) * k + j + 1), mat(i / n * (a1 - a0) + a0 + (a1 - a0) / n / 2)))
    return v, f


save('Unimog_Glow_Dome', *shell(-.0012, 0, 360, 28, lambda a: 'Blue_Dim'))      # inside the glass, translucent


def turned(prof, n, mat, axis, c):
    """prof: (radius, offset along the axis), faces look to the left of the profile's direction"""
    k = len(prof); v = []
    for i in range(n):
        a = 2 * math.pi * i / n
        for r, h in prof: p, q = r * math.cos(a), r * math.sin(a); v.append(Vector((p, h, -q) if axis == 'y' else (p, q, h)) + Vector(c))
    return v, [((i * k + j, (i + 1) % n * k + j, (i + 1) % n * k + j + 1, i * k + j + 1), mat) for i in range(n) for j in range(k - 1)]


def joined(*parts):
    v, f = [], []
    for a, b in parts: k = len(v); v += a; f += [(tuple(k + i for i in c), m) for c, m in b]
    return v, f


# what turns inside, also to be seen while it is dark: dish, its back, bulb, foot (shape after common halogen beacons, estimate)
DISH = [(.0400 * q, -.022 + .034 * q * q) for q in (.02, .25, .5, .75, .9, 1)]; MID = (0, 0, .064)
save('Unimog_Glow_Reflector', *joined(turned(DISH, 24, 'Beacon_Mirror', 'y', MID), turned([(r, y - .0012) for r, y in DISH][::-1], 24, 'Beacon_Back', 'y', MID),
    turned([(.0002, .020), (.0060, .020), (.0060, .052), (.0045, .070), (.0045, .080), (.0002, .083)], 12, 'Beacon_Bulb', 'z', (0, .002, 0)), turned([(.046, .002), (.046, .008), (.012, .009), (.010, .040), (.0002, .041)], 20, 'Beacon_Back', 'z', (0, -.006, 0))))
# the lit mirror: a disc in the mouth of the dish, seen from the front only, and the glass before it
disc = lambda a, b, m: turned([(b, .0125 - 4 * b * b), (a, .0125 - 4 * a * a)], 24, m, 'y', MID)
save('Unimog_Glow_Beam', *joined(disc(.0002, .017, 'Blue_Core'), disc(.017, .029, 'Blue_Mid'), disc(.029, .0395, 'Blue_Soft'), shell(-.0006, -38, 38, 12, lambda a: 'Blue_Haze')))
DOMES = [('Blue_Light_L', .044), ('Blue_Light_R', .044), ('Body_Blue_Light', .034)]      # foot of the shell below the lowest edge of the dome
at = lambda n: [round(sum(b) / 2, 4) for b in box_of(n)[:2]] + [round(box_of(n)[2][0] - .002, 4)]
MAN['beacons'] = {n: at(n) for n, _ in DOMES}
# ---- ceiling lamps of the box
v, f = [], []
for o in sorted((o for o in O if o.name.startswith('Room_Lamp_Glass_')), key=lambda o: o.name):
    k = len(v); v += [o.matrix_world @ (q.co + q.normal * .0015) for q in o.data.vertices]; f += [(tuple(k + i for i in p.vertices), 'Room_Glow') for p in o.data.polygons]
    MAN.setdefault('room_lamps', []).append([round(sum(b) / 2, 3) for b in box_of(o.name)[:2]] + [round(box_of(o.name)[2][0] - .06, 3)])
save('Unimog_Glow_Room', v, f)
# ---- tube in the workshop of the maintenance truck
o = O['Shop_Lamp_Glass']; save('Unimog_Glow_Tube', [o.matrix_world @ (q.co + q.normal * .0015) for q in o.data.vertices], [(tuple(p.vertices), 'Room_Glow') for p in o.data.polygons]); b = box_of('Shop_Lamp_Glass'); MAN['tube'] = [round(sum(q) / 2, 3) for q in b[:2]] + [round(b[2][0] - .06, 3)]
# ---- instruments, warning lamps and convoy cross: thin copies before the unlit parts, switched by the game's light manager or Andx_UnimogWarningLampsComponent
def lit(name, corners, mat, uvs=None, lift=.0006):
    """corners: list of faces, each a list of points; lifted along the normal"""
    v, f = [], []
    for c in corners:
        n = (c[1] - c[0]).cross(c[2] - c[1]).normalized(); k = len(v); v += [p + n * lift for p in c]; f.append((tuple(range(k, k + len(c))), mat))
    save(name, v, f, [q for face in uvs for q in face] if uvs else None)
    MAN[name]['centre'] = [round(sum(p[i] for p in v) / len(v), 3) for i in range(3)]


def faces_of(n):
    o = O[n]; uv = o.data.uv_layers.get('dial'); w = [o.matrix_world @ q.co for q in o.data.vertices]
    return [[w[i] for i in p.vertices] for p in o.data.polygons], [[tuple(uv.data[l].uv) for l in p.loop_indices] for p in o.data.polygons] if uv else None


a, b = zip(*(faces_of('In_Dial_' + n) for n in ('Combi', 'Speed', 'Rpm'))); lit('Unimog_Light_Dials', sum(a, []), 'Dials_Glow', sum(b, []))
(co,), (uv,) = faces_of('In_Warn'); lo, hi = [min(q[i] for q in uv) for i in (0, 1)], [max(q[i] for q in uv) for i in (0, 1)]
near = lambda u, v: co[min(range(len(uv)), key=lambda i: (uv[i][0] - u) ** 2 + (uv[i][1] - v) ** 2)]; p0 = near(*lo); ex, ey = near(hi[0], lo[1]) - p0, near(lo[0], hi[1]) - p0
for n, i in (('Stop', 0), ('Handbrake', 5), ('Battery', 7), ('High', 8), ('Blink', 9)):      # fields from the left, see make_textures.py
    s = [((i + x) / 12, y) for x, y in ((.04, .08), (.96, .08), (.96, .92), (.04, .92))]
    lit('Unimog_Light_Warn_' + n, [[p0 + ex * x + ey * y for x, y in s]], 'Dials_Glow', [[(lo[0] + (hi[0] - lo[0]) * x, lo[1] + (hi[1] - lo[1]) * y) for x, y in s]])
lit('Unimog_Light_Convoy', faces_of('Convoy_Cross')[0], 'Glow_Cross', lift=.0015)
json.dump(MAN, open(os.path.join(HERE, 'export', 'manifest_lights.json'), 'w'), indent=1); print('LIGHTS', MAN['beacons'], MAN['room_lamps'])
