"""Pole of the convoy flag with its holder on the left end of the bumper. Its origin lies on the ground below the pole; Andx_UnimogFlagComponent puts it up together with the flag of the game.
Place and size are guesses: no photo shows a flag on a Unimog; pole and cloth as on Andx' KAT1.
Run: blender -b --factory-startup -P model/flag_pole.py      independent of everything else"""
import bpy, json, os
from math import cos, pi, sin
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'addon', 'Assets', 'Vehicles', 'Wheeled', 'Unimog'); N = 'Unimog_Flag_Pole'
PLACE = (-1.225, 2.375); LOW, TOP = .90, 1.80; WALL = -1.176      # metres in the truck: x and y of the pole, its ends, outside of the bumper
parts = []      # vertices, faces


def tube(r, z0, z1, n):
    parts.append(([(r * cos(2 * pi * i / n), r * sin(2 * pi * i / n), z) for z in (z0, z1) for i in range(n)], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]))


def box(x0, x1, y0, y1, z0, z1):
    parts.append(([(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]))


def mesh(name, far):
    parts.clear(); n = 6 if far else 12
    tube(.011, LOW, TOP, n)
    if not far:
        tube(.017, TOP, TOP + .022, n); tube(.019, LOW - .01, LOW + .19, n)      # knob, socket
        for z in (LOW + .03, LOW + .13): box(0, WALL - PLACE[0] + .004, -.02, .02, z, z + .03)      # brackets on the bumper
    v, f = [], []
    for vs, fs in parts: f += [tuple(i + len(v) for i in p) for p in fs]; v += vs
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.materials.append(MAT); me.uv_layers.new(name='UVMap')
    for p in me.polygons: p.use_smooth = len(p.vertices) == 4 and abs(p.normal.z) < .1 and p.area < .1 and len(set(round((me.vertices[i].co.xy).length, 3) for i in p.vertices)) == 1
    me.update(); return me


MAT = bpy.data.materials.new('Flag_Pole'); c = bpy.data.collections.new(N); bpy.context.scene.collection.children.link(c); MESHES = {}
for i in range(2):
    me = mesh(f'{N}_LOD{i}', i); c.objects.link(bpy.data.objects.new(me.name, me)); MESHES[me.name] = sum(len(p.vertices) - 2 for p in me.polygons)
f = os.path.join(OUT, N + '.fbx')
bpy.ops.export_scene.fbx(filepath=f, collection=N, global_scale=1.0, check_existing=False, use_selection=False, object_types={'MESH'}, add_leaf_bones=False, bake_anim=False)
u = os.path.basename(os.path.expanduser('~')).encode(); d = open(f, 'rb').read(); open(f, 'wb').write(d.replace(b'Users\\' + u, b'Users\\' + b'x' * len(u)).replace(b'Users/' + u, b'Users/' + b'x' * len(u)))      # no user name in shared files
json.dump({N: {'meshes': MESHES, 'colliders': {}, 'materials': ['Flag_Pole'], 'points': {}, 'bones': {}, 'place': PLACE, 'top': TOP}}, open(os.path.join(HERE, 'export', 'manifest_flag.json'), 'w'), indent=1)
print('FLAG', MESHES)
