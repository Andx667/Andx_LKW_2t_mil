"""Export for the game: truck with skeleton, wheel, medical box, lamps, wrecks; detail levels, colliders, points. Writes export/manifest.json for tools/build_addon.py.
Run after build_unimog.py: blender -b --factory-startup unimog.blend -P export_unimog.py
A part goes to the model named by its property 'part', to the bone given by its name (bone()). Surfaces: sheets, each with painted parts (camouflage or plain green in the first UV set) and plain-colour parts, whose colour is baked into the sheet: Truck (chassis and wheel), Front (outside of the cab with bumper and fenders), Cab (its inside), KrKw (medical box, doors, steps), Room (inside of the box), Bed (flatbed with boards, gate, bows), Seats (those on the flatbed), Gun (MG3 and its ring), Bat, Gear (generator), Fm1 (cabin of the command post), Post (its inside), Engineer (load of the engineers truck), Workshop (wall and load of the maintenance truck).
With -- rest, gun, flatbed, bat, gear, fm1 or kits (manifest.py) only the models of this group are written, into export/<group>_export.blend, and the rest of the manifest stays. The groups can run side by side.
bake_surface.py comes next, it reads the same file."""
import bpy, bmesh, json, math, os, re, sys
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True; import camo_pattern as CP, manifest
OUT = os.path.join(HERE, '..', 'addon', 'Assets', 'Vehicles', 'Wheeled', 'Unimog'); os.makedirs(os.path.join(HERE, 'export'), exist_ok=True)
O, sc, T = bpy.data.objects, bpy.context.scene, Matrix.Translation; SRC = list(bpy.data.collections['Unimog'].objects); FINE = [o.name for o in SRC if 'fine' in o]; COARSE = {o.name for o in SRC if 'coarse' in o};      # cab_closeup.py: only for the nearest level of the truck, in place of the coarse ones
CLOSE = ('flatbed', 'flatbed_board_l', 'flatbed_board_r', 'flatbed_gate', 'flatbed_bows', 'fm1_board_l', 'fm1_board_r', 'krkw', 'krkw_door_l', 'krkw_door_r', 'krkw_door_side', 'krkw_step_rear', 'krkw_step_side', 'fm1', 'fm1_door', 'fm1_ladder', 'fm1_rail')      # flatbed_closeup.py, bodies_closeup.py: these have one level more, as truck and wheel do
if [n for n in FINE if O[n].get('part', 'truck') not in ('truck', 'wheel', *CLOSE)]: raise SystemExit('close-up parts of a model without a level for them')
bpy.context.view_layer.update()
P = {o.name[2:]: o.matrix_world.translation.copy() for o in O if o.type == 'EMPTY' and o.name.startswith('P_')}; LEVELS = 4; GROUP = manifest.asked(sys.argv); MAN = {}
wanted = lambda n: not GROUP or manifest.group_of(n) == GROUP
METAL, TYRE, LENS = 'metal_1mm_BF7032579F3C450F', 'rubber_tire_4mm_min_C2BF4F9689827271', 'glass_4mm_979682359EDD197C'
DG = bpy.context.evaluated_depsgraph_get()
material = lambda n: bpy.data.materials.get(n) or bpy.data.materials.new(n)
MESH = {o.name: bpy.data.meshes.new_from_object(o.evaluated_get(DG)) for o in SRC if o.type in ('MESH', 'CURVE')}      # with bevels
for n, me in MESH.items(): me.transform(O[n].matrix_world)
for me in MESH.values():
    for i, m in enumerate(me.materials):
        if m.name == 'Gun_Copper': me.materials[i] = material('Gun_Brass')      # swatches must stay below PAINT
def outward(me):
    """turns closed pieces the right way round: mirrored parts come out of the model with their inside to the outside"""
    b = bmesh.new(); b.from_mesh(me); seen, wrong = set(), []
    for f in b.faces:
        if f in seen: continue
        stack, piece, closed = [f], [], True; seen.add(f)
        while stack:
            q = stack.pop(); piece.append(q)
            for e in q.edges:
                closed &= len(e.link_faces) == 2
                for g in e.link_faces:
                    if g not in seen: seen.add(g); stack.append(g)
        if closed and sum(q.verts[0].co.dot(q.verts[i].co.cross(q.verts[i + 1].co)) for q in piece for i in range(1, len(q.verts) - 1)) < -1e-9: wrong += piece
    if wrong: bmesh.ops.reverse_faces(b, faces=wrong); b.to_mesh(me)
    b.free()


for n, me in MESH.items():
    if not n.endswith('_Hole'): outward(me)      # those are looked into
def bb(n): return [(min(v.co[i] for v in MESH[n].vertices), max(v.co[i] for v in MESH[n].vertices)) for i in range(3)]


# colours of the parts that are not painted; the order must match WHAT in make_surfaces.py
SWATCH = ('Rubber', 'Dark_Steel', 'Plate_White', 'Light_Blue', 'Lamp', 'Light_Red', 'Light_Orange', 'Chrome', 'Alu', 'Seat', 'Pad', 'Lining', 'Mat_Brown', 'Mat', 'Flap_Blue', 'Button_Yellow', 'Pack', 'Headlining', 'Brass', 'Inside', 'Frame_White', 'Floor_Grey', 'Vinyl_Brown', 'Stretcher_Cloth', 'Blanket', 'Tape_Blue', 'Lever_Orange', 'Extinguisher', 'Blind', 'Emblem_White', 'Mirror_Glass', 'Convoy_Tan', 'Bed_Floor', 'Seat_Foam', 'Strap_Olive', 'Label_White', 'Reflector_Orange', 'Gun_Black', 'Gun_Steel', 'Gun_Brass', '', 'Cooler_Grey', 'Bag_Blue', 'Box_Brown', 'Case_Beige', 'Cover_Green', 'Mint', 'Panel_Brown', 'Kit_Olive', 'Cream', 'Kit_Green', 'Crate_Brown', 'Burlap', 'Signal_Red', 'Drawer_Wood'); PAINT = 40      # bake_surface.py and make_surfaces.py have room for 64
PICTURE = re.compile(r'(Glass(_Blue|_Orange)?|Dials|Emblem|Net|Number_Plate|Plate_Digit\d|Sign_\w+|Radio|Stencil)$')      # materials with a picture of their own, not on the sheets
STEEL_PAINTED = re.compile(r'(Snorkel_(?!Bolts|Clamp)|Hinges|Body_(Hinge|Knuckle|Catch|Hook|Bracket)|KDoor_(Strap|Knuckle)|KDoor_Side_Strap|Tank|Bumper_Arm|Rear_Fender_Stay|Radiator_Guard|Door_Lock|Hitch_Plate|Rear_(Plate|Socket)_|Emblem_Plate)')      # modelled as steel, painted like what they sit on (036, 070, 162)
GREEN = re.compile(r'(MG3_|Mount_|Frame_|Hatch_|Edge_Protector|Rim|Hub|Battery_|Step_|KStep_|KSide_|Body_(Step|Can)|Room_|KDoor_(Boards|Overlap|Lip)|Hitch_|Convoy_|Board_[LR]_(Rail|Post)|Fm1_Board_[LR]_(Rail|Post)|Ladder_|Rail_|Leg_|Mast_|Fm1_(Stand|Clamp|Socket|Antenna|Post|Holder|Flap_\w_Lock)|Bow_|BSeat_|Shop_Pole_|Gate_Grab|Gen_|Bed_(Beams|Bearers|Under|Lash|Plate|Mount|Rack|Bow))')      # painted, but never in camouflage
ROOMY = ('Inside', 'Floor_Grey')      # inside of the shell of the box
DRIVE = re.compile(r'(Frame|Cross|Engine|Oil_Pan|Gearbox|Radiator|Exhaust|Silencer|Tank|Battery|Portal|Brake|Caliper|Spring|Damper|Brace|Axle|Diff|Torque|Track_Rod|Drag|Panhard|Stabiliser|Spare|Rear_|Hitch)')
def in_front(n): return not DRIVE.match(n) and bb(n)[1][0] > .37      # outside of the cab, with bumper, fenders and steps
def sheet(n, m):
    q = O[n].get('part', 'truck')
    if q in ('mg3', 'mount'): return 'Gun'
    if q.startswith('generator'): return 'Gear'
    if q.startswith('bat_'): return 'Bat'
    if q.startswith('fm1_board'): return 'Bed'
    if q.startswith('fm1'): return 'Post' if n.startswith(('Room_', 'Fm1_Door_In_')) or m == 'Mint' else 'Fm1'
    if q == 'kit_engineers': return 'Engineer'
    if q.startswith(('shop_', 'kit_')): return 'Workshop'
    if q.startswith('cab_'): return 'Cab' if INSIDE.match(n) or m == 'Paint_Cab' else 'Front'
    if q.startswith('flatbed'): return 'Seats' if q == 'flatbed_seats' else 'Bed'
    return 'Truck' if O[n].get('part', 'truck') == 'wheel' else ('Cab' if INSIDE.match(n) or m == 'Paint_Cab' or n.startswith('Grab_') else 'Front' if in_front(n) else 'Truck') if O[n].get('part', 'truck') == 'truck' else 'Room' if n.startswith('Room_') or m in ROOMY else 'KrKw'


INSIDE = re.compile(r'(In_|Room_|Door_In_|Steering_|Needle_)')      # seen only from near by: falls away earlier
(tx0, tx1), (y0, y1), (z0, z1) = bb('Tyre_R1'); TX, AXLE, RADIUS = (round((a + b) / 2, 3) for a, b in ((tx0, tx1), (y0, y1), (z0, z1)))
NEEDLES = ('Needle_Speed', 'Needle_Rpm', 'Needle_Tank', 'Needle_Temp')      # each turns about the axis out of the panel
LEAVES = {'kit_engineers': 'Unimog_Engineer_Kit', 'kit_workshop': 'Unimog_Workshop_Kit', 'shop_wall': 'Unimog_Workshop_Wall', 'shop_door': 'Unimog_Workshop_Door', 'shop_step': 'Unimog_Workshop_Step', 'cab_rear': 'Unimog_Cab_Rear', 'cab_rear_two': 'Unimog_Cab_Rear_Two', 'cab_roof': 'Unimog_Cab_Roof', 'cab_roof_mg3': 'Unimog_Cab_Roof_MG3', 'krkw_door_l': 'Unimog_KrKw_Door_L', 'krkw_door_r': 'Unimog_KrKw_Door_R', 'krkw_door_side': 'Unimog_KrKw_Door_Side', 'krkw_step_rear': 'Unimog_KrKw_Step_Rear', 'krkw_step_side': 'Unimog_KrKw_Step_Side', 'krkw_kit': 'Unimog_KrKw_Kit', 'bat_room': 'Unimog_BAT_Room', 'bat_roof': 'Unimog_BAT_Roof', 'bat_door_r': 'Unimog_BAT_Door_R', 'bat_door_side': 'Unimog_BAT_Door_Side', 'generator': 'Unimog_Generator', 'generator_cover': 'Unimog_Generator_Cover', 'generator_hose': 'Unimog_Generator_Hose', **{f'krkw_{k.lower()}_{s.lower()}': f'Unimog_KrKw_{k}_{s}' for k in ('Carrier', 'Lying', 'Seats') for s in 'LR'}, **{'flatbed_' + k.lower(): 'Unimog_Flatbed_' + k for k in ('Board_L', 'Board_R', 'Gate', 'Bows', 'Seats', 'Winch')}, 'fm1': 'Unimog_FM1', **{'fm1_' + k.lower(): 'Unimog_FM1_' + k for k in ('Room', 'Door', 'Ladder', 'Rail', 'Masts', 'Mast_1', 'Mast_2', 'Mast_3', 'Mast_4', 'Mast_Rods', 'Mast_Cable', 'Legs', 'Feet')}, 'fm1_board_l': 'Unimog_Flatbed_Board_Bare_L', 'fm1_board_r': 'Unimog_Flatbed_Board_Bare_R'}      # parts of the bodies that move or can be missing: models of their own on a bone of the truck
BONES = [('v_root', None, Matrix()), ('v_body', 'v_root', T((0, 0, 1))), ('v_door_l01', 'v_body', T(P['door_l'])), ('v_door_r01', 'v_body', T(P['door_r'])), ('v_steering_wheel', 'v_body', O['Steering_Rim'].matrix_world.copy())] + [('v_' + n.lower(), 'v_body', O[n].matrix_world.copy()) for n in NEEDLES] + [('v_mount', 'v_body', T(P['mount']))] + [('v_' + n, 'v_body', T(P[n])) for n in LEAVES if not n.startswith(('fm1', 'kit_', 'shop_'))]
for i, y in enumerate((AXLE, -AXLE), 1):
    for s, side in ((-1, 'l'), (1, 'r')):
        n = f'{side}0{i}'; m = T((s * TX, y, RADIUS)); BONES.append(('v_suspension_' + n, 'v_body', m))
        if i == 1: BONES.append(('v_rotator_' + n, 'v_suspension_' + n, m))
        BONES.append(('v_wheel_' + n, ('v_rotator_' if i == 1 else 'v_suspension_') + n, m))


def bone(n):
    m = re.match(r'Door_(?:\w+_)?([LR])$', n); return f'v_door_{m[1].lower()}01' if m else 'v_steering_wheel' if n.startswith('Steering_') else 'v_' + n.lower() if n in NEEDLES else 'v_body'


# the painted faces inside the cab get a material of their own: it takes its light from the cab, not from the open sky
ROOM = ((-1.0, 1.0), (.44, 1.98), (1.17, 2.67)); HEART = Vector((0, 1.1, 1.85))
def tag():
    """gives every material its sheet: Name@Sheet. Paint = camouflage, Plain = painted green"""
    for n, me in MESH.items():
        for i, m in enumerate(list(me.materials)):
            if n.startswith('Door_Mirror_Glass'): m = material('Mirror_Glass')
            elif re.match(r'(Room|In_Roof)_Lamp_Glass', n): m = material('Blind')      # opal, not clear like a headlamp
            k = 'Paint' if m.name == 'Paint_Green' or m.name == 'Dark_Steel' and STEEL_PAINTED.match(n) else 'Plain' if m.name == 'Paint_Cab' else m.name
            if k == 'Paint' and (GREEN.match(n) or INSIDE.match(n)): k = 'Plain'
            if not PICTURE.match(k): me.materials[i] = material(f'{k}@{sheet(n, m.name)}')


for n, me in MESH.items():
    if O[n].get('part', 'truck') not in ('truck', 'cab_rear', 'cab_rear_two', 'cab_roof', 'cab_roof_mg3') or not (INSIDE.match(n) or n in ('Cab', 'Door_L', 'Door_R', 'Cab_Fine', 'Door_Fine_L', 'Door_Fine_R', 'Cab_Rear', 'Cab_Rear_Two', 'Cab_Roof', 'Cab_Roof_Open') or n.startswith('Grab_')): continue
    names = [m.name for m in me.materials]
    if 'Paint_Green' not in names: continue
    old, new = names.index('Paint_Green'), len(names); me.materials.append(material('Paint_Cab'))
    for p in me.polygons:
        if p.material_index == old and (INSIDE.match(n) or all(a < v < b for (a, b), v in zip(ROOM, p.center)) and p.normal.dot(HEART - p.center) > 0): p.material_index = new

tag()


def coll(n): c = bpy.data.collections.new(n); sc.collection.children.link(c); return c


def armature(name, col, bones=None):
    a = O.new(name + '_Armature', bpy.data.armatures.new(name + '_Skeleton')); col.objects.link(a); bpy.context.view_layer.objects.active = a; bpy.ops.object.mode_set(mode='EDIT')
    for b, p, m in bones or BONES:
        e = a.data.edit_bones.new(b); e.head = (0, 0, 0); e.tail = (0, .1, 0); e.matrix = m; e.length = .1; e.parent = a.data.edit_bones.get(p) if p else None
    bpy.ops.object.mode_set(mode='OBJECT'); return a


def link(o, col, arm=None, b='v_body'):
    m = o.matrix_world.copy(); col.objects.link(o)
    if arm: o.parent = arm; o.parent_type = 'BONE'; o.parent_bone = b; bpy.context.view_layer.update(); o.matrix_world = m


def join(objs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join(); return bpy.context.view_layer.objects.active


def lod(name, parts, k, col, arm=None, inv=Matrix(), only=None, of=None, as_=None):
    """one mesh per detail level: small parts fall away, the rest is thinned out; every part weighted 100 % to its bone. Pictures (Mark_) and wires (_Basket) join after the thinning, which would tear them. as_: thinned out like this level"""
    if not wanted(name): return
    level, k = k, k if as_ is None else as_
    tmp, marks = [], []; size = lambda n: O[n].get('size', Vector(b - a for a, b in bb(n)).length) * (.6 if k > 1 and INSIDE.match(n) else 1); parts = [n for n in parts if MESH[n].polygons]
    for n in [n for n in parts if size(n) >= (0, .12, .5, 1)[k]] or [max(parts, key=size)]:
        me = MESH[n].copy(); me.transform(inv); o = O.new('tmp', me); col.objects.link(o); (marks if n.startswith('Mark_') or n.endswith('_Basket') else tmp).append(o)
        if arm: o.vertex_groups.new(name=(of or bone)(n)).add(range(len(me.vertices)), 1, 'REPLACE')
    o = join(tmp); o.name = f'{name}_LOD{level}'; me = o.data; me.name = o.name
    b = bmesh.new(); b.from_mesh(me); bmesh.ops.dissolve_degenerate(b, dist=.0002, edges=b.edges); bmesh.ops.triangulate(b, faces=b.faces, ngon_method='EAR_CLIP'); b.to_mesh(me); b.free()
    if k: q = o.modifiers.new('d', 'DECIMATE'); q.ratio = (1, .6, .35, .2)[k]; bpy.ops.object.modifier_apply(modifier='d')
    if marks: o = join([o, *marks]); me = o.data; b = bmesh.new(); b.from_mesh(me); bmesh.ops.triangulate(b, faces=b.faces); b.to_mesh(me); b.free()
    drawn = [tuple(q.uv) for q in me.uv_layers['dial'].data] if 'dial' in me.uv_layers else None      # places on pictures
    while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
    for u in ('UVMap', 'UV_Metres'): me.uv_layers.new(name=u)
    u, w = (me.uv_layers[q].data for q in ('UVMap', 'UV_Metres')); sw = me.attributes.new('swatch', 'INT', 'FACE').data; used = [m.name.partition('@') for m in me.materials]; back = inv.inverted(); new = []; final = []
    for p in me.polygons:
        i, j = ((1, 2), (0, 2), (0, 1))[max(range(3), key=lambda q: abs(p.normal[q]))]; m, _, s = used[p.material_index]; at = [me.vertices[c].co for c in p.vertices]; painted = m in ('Paint', 'Plain'); c0 = back @ p.center; pat = {'Bed': CP.Bed, 'Workshop': CP.Bed, 'Fm1': CP.Fm1, 'Post': CP.Fm1}.get(s, CP); f = CP.place_on(pat, pat.view(c0, p.normal) if m == 'Paint' else 'P', p.normal)
        if not (painted or PICTURE.match(m) or m in SWATCH): raise SystemExit(f'{name}: material {m} has no swatch')
        sw[p.index].value = PAINT if painted else SWATCH.index(m) if m in SWATCH else 0; z = only or (m if PICTURE.match(m) else ('Paint_' if painted else 'Parts_') + s)
        if z not in final: final.append(z)
        new.append(final.index(z))
        for l, c in zip(p.loop_indices, at): u[l].uv = (c[i] / 2.5, c[j] / 2.5) if only else drawn[l] if drawn and PICTURE.match(m) and not m.startswith('Glass') else f(back @ c); w[l].uv = (c[i], c[j])
    me.materials.clear()
    for z in final: me.materials.append(material(z))
    me.polygons.foreach_set('material_index', new); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))
    if arm: o.parent = arm; o.modifiers.new('Armature', 'ARMATURE').object = arm
    print('LOD', o.name, len(me.polygons), 'tris', final)


def collider(name, me, col, usage, gm=METAL, arm=None, b='v_body'):
    me.materials.clear(); me.materials.append(material(gm)); o = O.new(name, me); link(o, col, arm, b); o['usage'] = usage


def cube(name, x, y, z, col, usage, gm=METAL, arm=None, b='v_body'):
    q = bmesh.new(); bmesh.ops.create_cube(q, size=1, matrix=T([(a[0] + a[1]) / 2 for a in (x, y, z)]) @ Matrix.Diagonal((*(abs(a[1] - a[0]) for a in (x, y, z)), 1))); me = bpy.data.meshes.new(name); q.to_mesh(me); q.free(); collider(name, me, col, usage, gm, arm, b)


def raw(ns, inv=Matrix()):
    b = bmesh.new()
    for n in ns: me = MESH[n].copy(); me.transform(inv); b.from_mesh(me)
    return b


def hull(b, y=(-9, 9), z=(-9, 9)):
    for co, no in (((0, y[0], 0), (0, -1, 0)), ((0, y[1], 0), (0, 1, 0)), ((0, 0, z[0]), (0, 0, -1)), ((0, 0, z[1]), (0, 0, 1))): bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=co, plane_no=no, clear_outer=True)
    vs = [v.co.copy() for v in b.verts]; b.free(); b = bmesh.new()
    for v in vs: b.verts.new(v)
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=.05); r = bmesh.ops.convex_hull(b, input=b.verts); bmesh.ops.delete(b, geom=list({g for g in r['geom_interior'] + r['geom_unused'] if isinstance(g, bmesh.types.BMVert)}), context='VERTS'); bmesh.ops.dissolve_limit(b, angle_limit=math.radians(4), verts=b.verts, edges=b.edges); vs = [v.co.copy() for v in b.verts]; b.free(); b = bmesh.new(); [b.verts.new(v) for v in vs]; r = bmesh.ops.convex_hull(b, input=b.verts); bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context='VERTS')
    bmesh.ops.recalc_face_normals(b, faces=b.faces); me = bpy.data.meshes.new('c'); b.to_mesh(me); b.free(); return me


def tri(b): bmesh.ops.triangulate(b, faces=b.faces); bmesh.ops.dissolve_degenerate(b, dist=.0005, edges=b.edges); bmesh.ops.triangulate(b, faces=b.faces); me = bpy.data.meshes.new('c'); b.to_mesh(me); b.free(); return me


def point(name, p, col, arm=None, turn=0): e = O.new(name, None); e.empty_display_size = .1; e.matrix_world = T(p) @ Matrix.Rotation(math.radians(turn), 4, 'Z'); link(e, col, arm)


def save(col, folder='', lift=0):
    """lift: height of the model's origin, for parts that hang on a bone"""
    if not wanted(col.name): return
    f = os.path.join(OUT, folder, col.name + '.fbx'); os.makedirs(os.path.dirname(f), exist_ok=True); bpy.context.view_layer.update()
    for o in col.all_objects:      # free the plain name for this file
        clean = re.sub(r'\.\d{3}$', '', o.name)
        if clean != o.name:
            if clean in O: O[clean].name = clean + '_used'
            o.name = clean
    bpy.ops.export_scene.fbx(filepath=f, collection=col.name, global_scale=1.0, check_existing=False, use_selection=False, object_types={'MESH', 'OTHER', 'EMPTY', 'ARMATURE'}, use_custom_props=True, add_leaf_bones=False, bake_anim=False)
    manifest.no_user_name(f); m = MAN[col.name] = {'meshes': {}, 'colliders': {}, 'materials': [], 'points': {}, 'bones': {}}
    for o in sorted(col.all_objects, key=lambda x: x.name):
        if o.type == 'ARMATURE': m['bones'] = {b.name: [round(v, 4) for v in b.matrix_local.translation] for b in o.data.bones}
        elif o.type == 'EMPTY': m['points'][o.name] = [round(v, 4) for v in o.matrix_world.translation]
        elif o.name.startswith('BOXVOL_'): pass
        elif re.match(r'(UCX|UTM)_', o.name): m['colliders'][o.name] = {'usage': o['usage'], 'materials': [s.material.name for s in o.material_slots]}
        else: m['meshes'][o.name] = len(o.data.polygons); m['materials'] = sorted(set(m['materials']) | {s.material.name for s in o.material_slots})
    low = [o.name for o in col.all_objects if o.get('usage') == 'Vehicle' and 'Wreck' not in col.name and min((o.matrix_world @ v.co).z for v in o.data.vertices) + lift < .8]
    if low: raise SystemExit(f'colliders too close to the ground: {low}')
    print('FBX', col.name, round(os.path.getsize(f) / 1e6, 2), 'MB', len(m['colliders']), 'colliders')


def levels(name, part, col, **more):
    """all detail levels of a model; with close-up parts one more in front, behind it the four of the other models"""
    if part in CLOSE: lod(name, [n for n in by[part] if n not in COARSE] + [n for n in FINE if O[n].get('part') == part], 0, col, **more)
    for k in range(LEVELS): lod(name, by[part], k + (part in CLOSE), col, **more, as_=k)


by = {k: [n for n in MESH if O[n].get('part', 'truck') == k and n not in FINE] for k in ('truck', 'wheel', 'krkw', 'flatbed', 'mount', 'mg3', *LEAVES)}; by['wheel'] = [n for n in by['wheel'] if n.endswith('R1')]
# ---- truck
C = coll('Unimog_Truck'); A = armature('Unimog_Truck', C)
lod('Unimog_Truck', [n for n in by['truck'] if n not in COARSE] + [n for n in FINE if O[n].get('part', 'truck') == 'truck'], 0, C, A)
for k in range(LEVELS): lod('Unimog_Truck', by['truck'], k + 1, C, A, as_=k)      # behind the close-up level the four levels of the other models
SHAPES = {'Cab_Upper': ((-9, 1.72), (1.40, 9)), 'Cab_Lower': ((-9, 1.02), (.9, 1.45)), 'Bonnet': ((1.55, 9), (1.36, 9)), 'Nose': ((2.36, 9), (.9, 1.45))}
for n, (y, z) in SHAPES.items(): collider('UCX_' + n, hull(raw(['Cab', 'Cab_Roof']), y, z), C, 'Vehicle', arm=A)
bump = bb('Bumper_Mid'); PARTS = {'Frame': ((-.41, .41), (-2.88, 2.40), (.86, 1.10)), 'Bumper': ((-1.17, 1.17), (2.36, 2.60), bump[2]), 'Tank': ((.50, 1.03), (-.66, .78), (.82, 1.06)), 'Boxes_L': ((-1.05, -.45), (-.28, .75), (.82, 1.05))}
for n, r in PARTS.items(): cube('UCX_' + n, *r, C, 'Vehicle', arm=A); cube('UCX_FG_' + n, *r, C, 'FireGeo', arm=A)
collider('UTM_FG_Cab', tri(raw(['Cab'])), C, 'FireGeo', arm=A)
for s in 'LR': collider('UTM_FG_Door_' + s, tri(raw(['Door_' + s])), C, 'FireGeo', arm=A, b=f'v_door_{s.lower()}01')
for n, r, g in (('Engine', ((-.30, .30), (1.15, 2.15), (.80, 1.50)), 'engine_0B9EB7B9C8DCC6A5'), ('Gearbox', bb('Gearbox'), 'differential_427C6C77966E41CB'), ('FuelTank', bb('Tank'), 'fuel_tank_2E934203697527B6'), ('Battery', bb('Battery_Box'), 'vehicle_battery_5D38201F93B9DE65')): cube('UCX_FG_' + n, *r, C, 'FireGeo', g, A)
for i, y in enumerate((AXLE, -AXLE), 1):
    for s, side in ((-1, 'l'), (1, 'r')): cube(f'UCX_MT_wheel_{side}0{i}', (s * TX - .16, s * TX + .16), (y - .4, y + .4), (.02, 1.0), C, 'MineTrigger', 'rubber_tire_8F1BCCA995D7FA4B', A)
for n, p, r in (('driver_idle', 'driver_idle', 0), ('passenger_r_idle', 'passenger_r_idle', 0), ('driver_getin', 'driver_getin', -90), ('passenger_getin', 'passenger_getin', 90), ('v_fuel_cap', 'fuel', 0), ('v_fx_exhaust', 'exhaust', 0), ('COM_Unimog', 'com', 0)): point(n, P[p], C, A, r)
cube('BOXVOL_Cabin', (-1.04, 1.04), (.41, 1.98), (1.13, 2.67), C, 'none', arm=A); O['BOXVOL_Cabin'].data.materials.clear(); del O['BOXVOL_Cabin']['usage']      # tells the engine where the cabin is
save(C)
# ---- wheel
C = coll('Unimog_Wheel'); inv = T((-TX, -AXLE, -RADIUS))
lod('Unimog_Wheel', [n for n in by['wheel'] if n not in COARSE] + [n for n in FINE if O[n].get('part') == 'wheel'], 0, C, inv=inv)      # wheel_closeup.py
for k in range(LEVELS): lod('Unimog_Wheel', by['wheel'], k + 1, C, inv=inv, as_=k)
for n, u in (('VC', 'VehicleComplex'), ('FG', 'FireGeo')): collider(f'UCX_{n}_Wheel', hull(raw(['Tyre_R1'], inv)), C, u, TYRE)
save(C)
# ---- medical box: walls, stretcher frames and cabinet as colliders, openings free
bx, by_, bz = bb('Body'); floor = round(P['krkw_floor'].z, 3); top = bz[1]; ys = [v for v in bb('KDoor_Side')[1]]; WALLS = {'Floor': (bx, by_, (bz[0], floor)), 'Roof': ((-.60, .60), by_, (top - .06, top)), 'Left': ((bx[0], bx[0] + .06), by_, (floor, 2.5)), 'Right': ((bx[1] - .06, bx[1]), (by_[0], ys[0]), (floor, 2.5)), 'Right_F': ((bx[1] - .06, bx[1]), (ys[1], by_[1]), (floor, 2.5)), 'Front': (bx, (by_[1] - .06, by_[1]), (floor, 2.6))}


def box_colliders(C, d=0):
    for n, (x, y, z) in WALLS.items(): z = (z[0] + d, z[1] + d); cube('UCX_' + n, x, y, z, C, 'Vehicle'); cube('UCX_FG_' + n, x, y, z, C, 'FireGeo')


C = coll('Unimog_Body_KrKw'); BEDS = [((s * .42, s * 1.03), (-2.72, -.60), z) for s in (-1, 1) for z in ((floor, floor + .28), (floor + .68, floor + .84))]
levels('Unimog_Body_KrKw', 'krkw', C)
box_colliders(C)
for i, r in enumerate(BEDS[:2]): cube(f'UCX_Inside_{i}', *r, C, 'Vehicle')
cube('BOXVOL_Box', (bx[0] + .03, bx[1] - .03), (by_[0] + .04, by_[1] - .03), (floor - .02, 2.80), C, 'none'); O['BOXVOL_Box'].data.materials.clear(); del O['BOXVOL_Box']['usage']; save(C)
# ---- flatbed: floor, front wall and corner posts; boards and gate bring colliders of their own
fx, fy, fz = bb('Bed_Frame'); bed = round(P['flatbed_floor'].z, 3); ztop = bb('Bed_Front')[2][1]; FLAT = {'Floor': (fx, fy, (fz[0], bed)), 'Front': (fx, bb('Bed_Front')[1], (bed, ztop)), **{'Post_' + s: (bb('Bed_Post_R_' + s)[0], bb('Bed_Post_R_' + s)[1], (bed, ztop)) for s in 'LR'}, 'Chest_L': (bb('Bed_Cabinet')[0], bb('Bed_Cabinet')[1], (bb('Bed_Cabinet')[2][0], fz[0]))}
(cx0, cx1), (cy0, cy1), (cz0, cz1) = bb('Fm1_Shell'); (dx0, dx1), _, (dz0, dz1) = bb('Fm1_Door_Lining'); t_ = .05; f_ = cz0 + .05      # cabin: walls with the opening of the door, sets and desks
CABIN = {'Unimog_FM1': [((cx0, cx1), (cy0, cy1), (cz0, f_)), ((cx0, cx1), (cy0, cy1), (cz1 - t_, cz1)), ((cx0, cx0 + t_), (cy0, cy1), (f_, cz1 - t_)), ((cx1 - t_, cx1), (cy0, cy1), (f_, cz1 - t_)), ((cx0, cx1), (cy1 - t_, cy1), (f_, cz1 - t_)), ((cx0, dx0), (cy0, cy0 + t_), (f_, cz1 - t_)), ((dx1, cx1), (cy0, cy0 + t_), (f_, cz1 - t_))],
         'Unimog_FM1_Door': [((dx0, dx1), bb('Fm1_Door_Leaf')[1], (dz0, dz1))], 'Unimog_FM1_Room': [((bb('Room_Rack_R1_Frame')[0][0], cx1 - t_), (bb('Room_Rack_R1_Frame')[1][0], bb('Room_Rack_R3_Frame')[1][1]), (f_, bb('Room_Rack_R1_Frame')[2][1])), (*bb('Room_Desk_Front')[:2], (bb('Room_Desk_Front')[2][0], bb('Room_Set_2')[2][1])), (*bb('Room_Desk_Left')[:2], (bb('Room_Desk_Left')[2][0], bb('Room_Computer')[2][1])), (bb('Room_Case_0')[0], bb('Room_Case_0')[1], (f_, bb('Room_Case_1')[2][1]))]}
BOX_DOORS = {n: [(q[0] + e, q[1] - e) for q, e in zip(bb('K' + n), m)] for n, m in (('Door_L', (.03, .002, .03)), ('Door_R', (.03, .002, .03)), ('Door_Side', (.002, .03, .03)))}      # clear of floor and walls, or the truck is thrown about
CHEST = ((-1.05, .50), (-.17, .28), (floor, floor + .36)); LEAF = {'Unimog_KrKw_Kit': [*BEDS[2:], CHEST], 'Unimog_BAT_Room': [CHEST, ((bb('Room_Bat_Fronts')[0][0], 1.05), (bb('Room_Bat_Top')[1][0], bb('Room_Bat_Top')[1][1]), (floor, bb('Room_Bat_Top')[2][1])), (*bb('Room_Bat_Tower')[:2], (floor, bb('Room_Bat_Tower')[2][1]))], 'Unimog_BAT_Roof': [bb('Bat_AC')], 'Unimog_Generator': [((-.62, .48), (2.605, 3.10), (1.09, 1.60))], 'Unimog_Flatbed_Winch': [(bb('Winch_Cover')[0], (2.605, bb('Winch_Cover')[1][1]), bb('Winch_Cover')[2])], 'Unimog_Flatbed_Board_L': [bb('Board_L')], 'Unimog_Flatbed_Board_Bare_L': [bb('Fm1_Board_L')], 'Unimog_Flatbed_Board_Bare_R': [bb('Fm1_Board_R')], **CABIN, 'Unimog_Flatbed_Board_R': [bb('Board_R')], 'Unimog_Flatbed_Gate': [bb('Gate')], 'Unimog_Flatbed_Seats': [((-.56, .56), (min(P[f'flatbed_seat_l{i}'].y for i in j) - .24, max(P[f'flatbed_seat_l{i}'].y for i in j) + .24), (bed + .02, bed + .42)) for j in ((1, 2), (3, 4))] + [((-.13, .13), (min(P[f'flatbed_seat_l{i}'].y for i in j) - .24, max(P[f'flatbed_seat_l{i}'].y for i in j) + .24), (bed + .42, bed + 1.20)) for j in ((1, 2), (3, 4))]}


span = lambda *ns: [(min(bb(n)[i][0] for n in ns), max(bb(n)[i][1] for n in ns)) for i in range(3)]      # around several pieces
LEAF.update({'Unimog_Engineer_Kit': [span('Kit_Rack_Wall', 'Kit_Rack_Shelf', 'Kit_Slide_0.05', 'Kit_Rack_Rim'), bb('Kit_Light_Lid'), span('Kit_Can-0.095', 'Kit_Can0.085'), bb('Kit_Tall_Body'), span('Kit_Tool_Body', 'Kit_Tool_Lid'), span('Kit_Reel_Flange1', 'Kit_Reel_Flange-1'), span('Kit_Drill_Body', 'Kit_Drill_Lid'), bb('Kit_Tub'), span('Kit_Case', 'Kit_Case_Lid'), span('Kit_Hoist_Body', 'Kit_Hoist_Lid'), bb('Kit_Breaker_Body'), span('Kit_Saw1_Body', 'Kit_Saw2_Lid'), span('Kit_Sack1', 'Kit_Sack2', 'Kit_Sack3'), span('Kit_Low_Body', 'Kit_Low_Lid')],
             'Unimog_Workshop_Kit': [span('Shop_Cab_Shell', 'Shop_Cab_Top'), bb('Shop_Woodbox_Lid'), span('Shop_Bench', 'Shop_Can0'), span('Shop_Cab2_Shell', 'Shop_Cab2_Top'), bb('Shop_Drum'), bb('Shop_Barrel'), bb('Shop_Kit_Body'), bb('Shop_Grease1_Can'), bb('Shop_Grease2_Can'), span('Shop_Gas_-0.105', 'Shop_Gas_0.085')], 'Unimog_Workshop_Wall': [bb('Shop_Wall_L'), bb('Shop_Wall_R'), bb('Shop_Wall_Top')], 'Unimog_Workshop_Door': [bb('Shop_Door')]})
for r in LEAF['Unimog_Workshop_Wall']: r[2] = (r[2][0], min(r[2][1], 2.56))      # the roof slopes
LEAF['Unimog_Workshop_Door'] = [[(q[0] + d, q[1] - d) for q, d in zip(bb('Shop_Door'), (.06, .002, .05))]]      # clear of floor and frame, open and closed: a door that touches the truck throws it about


def flat_colliders(C, d=0, more=()):
    for n, (x, y, z) in [*FLAT.items(), *more]: z = (z[0] + d, z[1] + d); cube('UCX_' + n, x, y, z, C, 'Vehicle'); cube('UCX_FG_' + n, x, y, z, C, 'FireGeo')


C = coll('Unimog_Body_Flatbed')
levels('Unimog_Body_Flatbed', 'flatbed', C)
flat_colliders(C); save(C)
for k, name in LEAVES.items():      # origin = hinge
    C = coll(name); inv = T(-P[k])
    levels(name, k, C, inv=inv)
    for i, r in enumerate(LEAF.get(name, ())): r = [tuple(a - P[k][j] for a in q) for j, q in enumerate(r)]; cube(f'UCX_Leaf_{i}', *r, C, 'Vehicle'); cube(f'UCX_FG_Leaf_{i}', *r, C, 'FireGeo')
    if name.startswith('Unimog_Cab_'): collider('UTM_FG_Leaf', tri(raw([{'cab_rear': 'Cab_Rear', 'cab_rear_two': 'Cab_Rear_Two', 'cab_roof': 'Cab_Roof', 'cab_roof_mg3': 'Cab_Roof_Open'}[k]] + ['Hood_Front', 'Hood_Rear'] * (k == 'cab_roof_mg3'), inv)), C, 'FireGeo')
    elif name == 'Unimog_FM1': cube('BOXVOL_Cabin_FM1', *[tuple(a - P[k][j] for a in q) for j, q in enumerate(((cx0 + .02, cx1 - .02), (cy0 + .03, cy1 - .02), (cz0 + .03, cz1 - .02)))], C, 'none'); O['BOXVOL_Cabin_FM1'].data.materials.clear(); del O['BOXVOL_Cabin_FM1']['usage']
    elif name.startswith('Unimog_KrKw_Door'): collider('UTM_FG_Leaf', tri(raw(['K' + name[12:]], inv)), C, 'FireGeo'); cube('UCX_Leaf', *[tuple(a - P[k][j] for a in q) for j, q in enumerate(BOX_DOORS[name[12:]])], C, 'Vehicle')      # bullets, people
    save(C, lift=P[k].z)
# ---- ring and gun: the ring turns on its own bone, everything that swings and pitches belongs to the gun, as on the game's HMMWV
at = lambda n, o: T(P[n] - P[o]); inv = T(-P['mount']); C = coll('Unimog_Mount'); A = armature('Unimog_Mount', C, [('v_root', None, Matrix()), ('v_turret_01', 'v_root', Matrix()), ('gunner_idle', 'v_root', at('gunner', 'mount'))])
GUN_BONES = re.compile(r'MG3_(Cover|Handle|Bolt|Barrel|Trigger|Box|Lid)(_|$)')
def mounted(n):
    if n.startswith('Mount_'): return {'Base': 'v_root', 'Ring': 'v_turret_01', 'Jaw': 'w_root'}[n.split('_')[1]]
    m = re.match(r'MG3_(?:Round|Link)_(\d+)$', n); g = GUN_BONES.match(n); return 'w_belt_' + m[1] if m else 'w_' + g[1].lower() if g else 'w_gun' if n.startswith('MG3_') and not n.startswith('MG3_Cradle') else 'w_turret_vertical'
def spot(n, p, b): e = O.new(n, None); e.empty_display_size = .1; e.matrix_world = p; link(e, C, A, b)
for k in range(LEVELS): lod('Unimog_Mount', by['mount'], k, C, A, inv, of=mounted)
spot('gun_slot', at('jaw', 'mount'), 'v_turret_01'); spot('hatch_top', Matrix(), 'v_root'); collider('UCX_FG_Ring', hull(raw(['Mount_Ring_Race'], inv)), C, 'FireGeo', arm=A, b='v_turret_01'); save(C, lift=P['mount'].z)
inv = T(-P['jaw']); C = coll('Unimog_MG3'); GB = [n[4:] for n in P if n.startswith('gun_')]
# box, lid and belt hang on the post, not on the gun: the script bends the belt between the two (Andx_UnimogGunComponent)
A = armature('Unimog_MG3', C, [('w_root', None, Matrix()), ('w_turret_vertical', 'w_root', at('pitch', 'jaw')), ('w_gun', 'w_turret_vertical', at('pitch', 'jaw'))] + [('w_' + n, 'w_root' if n.startswith(('belt', 'box', 'lid')) else 'w_gun', at('gun_' + n, 'jaw')) for n in GB])
for k in range(LEVELS): lod('Unimog_MG3', by['mg3'], k, C, A, inv, of=mounted)
spot('mount_bore', at('port', 'jaw'), 'w_gun'); spot('mount_muzzle', at('muzzle', 'jaw'), 'w_gun'); collider('UCX_FG_MG3', hull(raw(['MG3_Receiver', 'MG3_Stock', 'MG3_Barrel'], inv)), C, 'FireGeo', arm=A, b='w_turret_vertical'); save(C, lift=P['jaw'].z)
# ---- lamps: a thin shell over each lens that glows, with hit box and repair point, as the game's lamp prefab needs them
for side in 'LR':
    for n, src in (('Head', 'Headlamp_'), ('Indicator_F', 'Indicator_'), ('Indicator_R', 'Rear_Indicator_'), ('Rear', 'Rear_Tail_'), ('Brake', 'Rear_Brake_')):
        name = f'Unimog_Light_{n}' + ('' if n.startswith('Ind') else '_') + side; C = coll(name); q = raw([src + side] + (['Repeater_' + side] if n == 'Indicator_F' else [])); bmesh.ops.recalc_face_normals(q, faces=q.faces); q.normal_update()
        for v in q.verts: v.co += v.normal * .0015
        bmesh.ops.triangulate(q, faces=q.faces); me = bpy.data.meshes.new(name); q.to_mesh(me); q.free(); me.materials.append(material('Glow_' + O[src + side].data.materials[0].name)); me.uv_layers.new(name='UV_Metres'); C.objects.link(O.new(name + '_LOD0', me)); r = bb(src + side); mid = [round((a + b) / 2, 3) for a, b in r]
        cube('UCX_FG_Light', *r, C, 'FireGeo', LENS); point('interaction_point', mid, C); save(C, 'Lights'); wanted(name) and MAN[name].update(centre=mid)
# ---- live glass of the mirrors, 1 mm before the modelled one. A render target fills a whole entity, so each has a model of its own
for side in 'LR':
    me = MESH['Door_Mirror_Glass_' + side]; p = max(me.polygons, key=lambda p: -p.normal.y * p.area); face = p.normal.copy(); co = [me.vertices[i].co for i in p.vertices]; mid = Vector([(min(c[i] for c in co) + max(c[i] for c in co)) / 2 for i in range(3)]); right, up = Vector((-face.y, face.x, 0)).normalized(), Vector((0, 0, 1))
    q = [((c - mid).dot(right), (c - mid).dot(up)) for c in co]; w, h = (max(abs(a[i]) for a in q) for i in (0, 1)); me = bpy.data.meshes.new('Mirror'); me.from_pydata([right * a + up * b for a, b in q], [], [tuple(range(len(q)))]); me.materials.append(material('Mirror')); uv = me.uv_layers.new(name='UVMap').data
    for l in me.loops: a, b = q[l.vertex_index]; uv[l.index].uv = ((1 - a / w) / 2, (b / h + 1) / 2)      # left and right swapped
    me.update(); me.polygons[0].normal.dot(face) < 0 and me.flip_normals(); C = coll('Unimog_Mirror_' + side); C.objects.link(O.new(C.name + '_LOD0', me)); save(C, 'Mirrors'); at = mid + face * .001 - P['door_' + side.lower()]
    if wanted(C.name): MAN[C.name].update(centre=[round(v, 4) for v in at], face=[round(v, 4) for v in face], size=[round(2 * w, 4), round(2 * h, 4)])
# ---- burnt-out wrecks: no glass, tyres, small parts; on the rims, a little lopsided, driver's door open
GONE = re.compile(r'^Mark_|Tyre|Tread|Spare|Glass|Seal|Windscreen|Wiper|Door_Mirror|Mud_Flap|Lamp|Indicator|Repeater|Reflector|Rear_(Tail|Brake)|Headlamp|Plate|Bolts|Nuts|Horn|Blue_(Light|Guard)|Body_Blue|Valve|Badge|^In_(?!Console|Tunnel|Seat_(Base|Feet)|Bench_(Frame|Leg)|Column)|^Needle|^Door_In_|^Steering_(?!Rim)|^(Ladder|Rail|Mast|Whip|Leg)_|^Fm1_(Rivets|Edges|Corner_(Rims|Openings)|Antenna|Door_(In|Pane|Window)|Front_Cables)|^Room_(?!Rack_R\d_Frame$|Desk_(Front|Left|Legs)$|Cabinet$|Case_\d$|Sets$|Units$|Chair_\d_(Bar|Stem|Frame)$|Bat_(Carcass|Fronts|Tower|Chest|Box_\d|Unit|Strip)$|Post_[LR]-|Rails|Tube_[LR]|Cabinet$|Locker_L$|Base|Seat_Plate|Grab)|_Film|_Rubber|Emblem|Socket|Seal|Body_Can|(?<!^)Hatch|^Hatch_(Rubber|Lid_Pad)|Chain|Spring|Round|Link|Tip|Clips|KDoor_(Label|Side_(Label|Basket))')
rim = (bb('Rim_R1')[2][1] - bb('Rim_R1')[2][0]) / 2; d = rim - RADIUS; DN = T((0, 0, d)) @ Matrix.Rotation(math.radians(1.2), 4, 'Y'); turn = T(P['door_l']) @ Matrix.Rotation(math.radians(-48), 4, 'Z') @ T(-P['door_l'])
for n in MESH:
    if bone(n) == 'v_door_l01': MESH[n].transform(turn)
    if O[n].get('part') == 'fm1_door': MESH[n].transform(T(P['fm1_door']) @ Matrix.Rotation(math.radians(64), 4, 'Z') @ T(-P['fm1_door']))
    if O[n].get('part') == 'krkw_door_l': MESH[n].transform(T(P['krkw_door_l']) @ Matrix.Rotation(math.radians(-115), 4, 'Z') @ T(-P['krkw_door_l']))
WRECKED = {'truck': ('truck', 'wheel'), 'krkw': ('krkw', *(k for k in LEAVES if k.startswith('krkw'))), 'bat': ('krkw', 'bat_room', 'bat_roof', *(k for k in LEAVES if k.startswith('krkw') and not re.match(r'krkw_(kit|(carrier|lying|seats)_r)', k))), 'generator': ('generator',), 'flatbed': ('flatbed', 'flatbed_board_l', 'flatbed_board_r', 'flatbed_gate', 'flatbed_bows'), 'flatbed_seats': ('flatbed_seats',), 'fm1': ('flatbed', 'fm1', 'fm1_door', 'fm1_room', 'fm1_board_l', 'fm1_board_r')}
burnt = lambda k: [n for n in MESH if n not in FINE and O[n].get('part', 'truck') in WRECKED[k] and not GONE.search(n) and Vector(b - a for a, b in bb(n)).length > .12]
C = coll('Unimog_Wreck')
for k in range(LEVELS): lod('Unimog_Wreck', burnt('truck'), k, C, inv=DN, only='Wreck_Burnt')
for n, (y, z) in SHAPES.items(): collider('UCX_' + n, hull(raw(['Cab'], DN), y, (z[0] + d, z[1] + d)), C, 'Vehicle')
for n, (x, y, z) in PARTS.items(): cube('UCX_' + n, x, y, (z[0] + d, z[1] + d), C, 'Vehicle'); cube('UCX_FG_' + n, x, y, (z[0] + d, z[1] + d), C, 'FireGeo')
for i, y in enumerate((AXLE, -AXLE), 1): cube(f'UCX_Axle_{i}', (-TX - .13, TX + .13), (y - rim * .8, y + rim * .8), (0, 2 * rim), C, 'Vehicle')
collider('UTM_FG_Cab', tri(raw(['Cab'], DN)), C, 'FireGeo'); save(C)
for k in ('cab_rear', 'cab_rear_two', 'cab_roof', 'cab_roof_mg3', 'mount'):      # what hangs on the cab
    WRECKED[k] = ('mount', 'mg3') if k == 'mount' else (k,); name = LEAVES.get(k, 'Unimog_Mount') + '_Wreck'; C = coll(name); inv = T(-P[k]) @ DN
    for i in range(LEVELS): lod(name, burnt(k), i, C, inv=inv, only='Wreck_Burnt')
    big = max(burnt(k), key=lambda n: Vector(b - a for a, b in bb(n)).length); cube('UCX_FG_Leaf', *[tuple(a - P[k][j] + (d if j == 2 else 0) for a in q) for j, q in enumerate(bb(big))], C, 'FireGeo'); save(C, lift=P[k].z)
for name, w in (('Unimog_Body_KrKw_Wreck', 'krkw'), ('Unimog_Body_BAT_Wreck', 'bat')):
    C = coll(name)
    for k in range(LEVELS): lod(name, burnt(w), k, C, inv=DN, only='Wreck_Burnt')
    box_colliders(C, d)
    for n, (x, y, z) in BOX_DOORS.items(): cube('UCX_' + n, x, y, (z[0] + d, z[1] + d), C, 'Vehicle')      # closed on the wreck
    save(C)
C = coll('Unimog_Generator_Wreck')      # without its cover
for k in range(LEVELS): lod('Unimog_Generator_Wreck', burnt('generator'), k, C, inv=T(-P['generator']) @ DN, only='Wreck_Burnt')
cube('UCX_FG_Leaf_0', *[tuple(a - P['generator'][j] + (d if j == 2 else 0) for a in q) for j, q in enumerate(LEAF['Unimog_Generator'][0])], C, 'FireGeo'); save(C, lift=P['generator'].z)
C = coll('Unimog_Body_Flatbed_Wreck')
for k in range(LEVELS): lod('Unimog_Body_Flatbed_Wreck', burnt('flatbed'), k, C, inv=DN, only='Wreck_Burnt')
flat_colliders(C, d, [(n[17:], LEAF[n][0]) for n in LEAF if n.startswith('Unimog_Flatbed') and not re.search('Seats|Winch|Bare', n)]); save(C)
C = coll('Unimog_Body_FM1_Wreck')      # bed and cabin in one, its door hangs open
for k in range(LEVELS): lod('Unimog_Body_FM1_Wreck', burnt('fm1'), k, C, inv=DN, only='Wreck_Burnt')
flat_colliders(C, d, [(f'Cabin_{i}', r) for i, r in enumerate(CABIN['Unimog_FM1'])]); save(C)
C = coll('Unimog_Flatbed_Seats_Wreck')      # the frames; the pads are gone
for k in range(LEVELS): lod('Unimog_Flatbed_Seats_Wreck', [n for n in burnt('flatbed_seats') if n.startswith('BSeat_Frame')], k, C, inv=T(-P['flatbed_seats']) @ DN, only='Wreck_Burnt')
for i, r in enumerate(LEAF['Unimog_Flatbed_Seats']): r = [tuple(a - P['flatbed_seats'][j] + (d if j == 2 else 0) for a in q) for j, q in enumerate(r)]; cube(f'UCX_FG_Leaf_{i}', *r, C, 'FireGeo')
save(C)
C = coll('Unimog_Flatbed_Winch_Wreck')      # the tarpaulin has burnt
for k in range(LEVELS): lod('Unimog_Flatbed_Winch_Wreck', [n for n in MESH if n.startswith('Winch_G') and 'Bolts' not in n], k, C, inv=T(-P['flatbed_winch']) @ DN, only='Wreck_Burnt')
cube('UCX_FG_Leaf_0', *[tuple(a - P['flatbed_winch'][j] for a in q) for j, q in enumerate(LEAF['Unimog_Flatbed_Winch'][0])], C, 'FireGeo'); save(C, lift=P['flatbed_winch'].z)
for name, w in (('Unimog_Engineer_Kit', 'kit_engineers'), ('Unimog_Workshop_Kit', 'kit_workshop')):      # loads; the maintenance truck's with wall and open door
    if w == 'kit_workshop':
        for n in MESH:
            if O[n].get('part') == 'shop_door': MESH[n].transform(T(P['shop_door']) @ Matrix.Rotation(math.radians(-71), 4, 'Z') @ T(-P['shop_door']))
    WRECKED[w] = ('kit_workshop', 'shop_wall', 'shop_door') if w == 'kit_workshop' else (w,); C = coll(name + '_Wreck')
    for k in range(LEVELS): lod(name + '_Wreck', [n for n in burnt(w) if not re.search('Sack|Hose|Flag|Cone|Boot|Barrel|Air|Lead|Spiral|Rags|Rivets|Bail|Dish|Pull|Card|Catch|Reel_Cable', n)], k, C, inv=T(-P[w]) @ DN, only='Wreck_Burnt')
    for i, r in enumerate(LEAF[name] + (LEAF['Unimog_Workshop_Wall'] if w == 'kit_workshop' else [])): cube(f'UCX_FG_Leaf_{i}', *[tuple(a - P[w][j] + (d if j == 2 else 0) for a in q) for j, q in enumerate(r)], C, 'FireGeo')
    save(C, lift=P[w].z)
MAN['size'] = {'radius': RADIUS, 'track': TX, 'axle': AXLE, 'floor': floor, 'low': round(floor + .36, 3), 'high': round(floor + .92, 3), 'rear': round(by_[0], 3), 'bed': bed, 'bed_seat': round(P['flatbed_seat_l1'].z, 3), 'bed_seats': {k[-2:]: [round(v, 3) for v in P[k]] for k in P if k.startswith('flatbed_seat_')}, 'nose': round(bump[1][1], 3), 'shop': {k[5:]: [round(v, 4) for v in P[k]] for k in P if k.startswith('shop_')}, 'bat_seats': {k[9:]: round(P[k].x, 3) for k in P if k.startswith('bat_seat_')}, 'fm1': {**{k[4:]: [round(v, 4) for v in P[k]] for k in P if k.startswith('fm1_')}, 'rear': round(cy0, 3), 'front': round(cy1, 3), 'floor': round(f_, 3), 'top': round(cz1, 3)}}
MAN['lift'] = {'Unimog_Wheel': RADIUS, 'Unimog_Mount': round(P['mount'].z, 4), 'Unimog_MG3': round(P['jaw'].z, 4), **{name: round(P[k].z, 4) for k, name in LEAVES.items()}}; MAN['places'] = {'Unimog_Wheel': [TX, AXLE, RADIUS], 'Unimog_Mount': [round(v, 4) for v in P['mount']], **{name: [round(v, 4) for v in P[k]] for k, name in LEAVES.items()}}
manifest.merge(MAN); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'export', f"{GROUP or 'all'}_export.blend"), compress=False)
