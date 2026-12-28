"""Glass in front of the monitor on the desk of the command post: the Bundeswehr Mod draws its battle management system LOST on it, see tools/unimog/command_post.py.
Its component hides the whole entity while LOST is off, then the standby picture of the room behind it shows. Place and size come from the monitor in unimog.blend.
Run: blender -b --factory-startup model/unimog.blend -P model/desk_screen.py      after a change to the monitor, independent of the baking"""
import bpy, json, os, sys
from mathutils import Vector as V
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True; import manifest; OUT = os.path.join(HERE, '..', 'addon', 'Assets', 'Vehicles', 'Wheeled', 'Unimog'); N = 'Unimog_FM1_Screen'
LEFT, TOP, PX, PY = 2, 131, 1020, 762      # what the layout BWAR_BMS_Screen_RODA draws on 1024 x 1024
GAP = .002      # metres in front of the standby picture
q = list(bpy.data.objects['Room_Monitor']['picture']); at, right, up = (V(q[i:i + 3]) for i in (0, 3, 6)); wide, tall = q[9:]; front = right.cross(up); at += front * GAP; live = wide
corners = [(0, 0), (1, 0), (1, 1), (0, 1)]; me = bpy.data.meshes.new(N + '_LOD0'); me.from_pydata([right * wide * (x - .5) + up * tall * (y - .5) for x, y in corners], [], [(0, 1, 2, 3)])
me.materials.append(bpy.data.materials.new('Screen_LOST')); uv = me.uv_layers.new(name='UVMap').data
for i, (x, y) in enumerate(corners): uv[i].uv = ((LEFT + PX * x) / 1024, 1 - (TOP + PY * (1 - y)) / 1024)
me.update(); assert me.polygons[0].normal.dot(front) > .99 and abs(wide / tall - PX / PY) < .01
c = bpy.data.collections.new(N); bpy.context.scene.collection.children.link(c); c.objects.link(bpy.data.objects.new(me.name, me)); f = os.path.join(OUT, N + '.fbx')
bpy.ops.export_scene.fbx(filepath=f, collection=N, global_scale=1.0, check_existing=False, use_selection=False, object_types={'MESH'}, add_leaf_bones=False, bake_anim=False)
manifest.no_user_name(f)
json.dump({N: {'meshes': {me.name: 2}, 'colliders': {}, 'materials': ['Screen_LOST'], 'points': {}, 'bones': {}, 'place': [round(v, 4) for v in at], 'live': round(live, 4)}}, open(os.path.join(HERE, 'export', 'manifest_screen.json'), 'w'), indent=1)
print('SCREEN', [round(v, 4) for v in at], round(wide, 4), 'x', round(tall, 4))
