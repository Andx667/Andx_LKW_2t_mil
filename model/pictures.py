"""Pictures of the model: through the cameras of the measured photos (renders/match_*.png, half photo and half model) and close ones. Run by build_unimog.py, or alone: blender -b unimog.blend -P pictures.py [-- name ...]"""
import bpy, json, math, os, sys
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sc = bpy.context.scene; OUT = os.path.join(HERE, 'renders'); os.makedirs(OUT, exist_ok=True)
ONLY = [a for a in (sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []) if a != 'fast']
if 'Cam' not in bpy.data.objects:
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (.55, .62, .7, 1)
    for n, e, r, sh in (('Sun', 3.2, (.75, .25, .6), True), ('Fill', 2.2, (.9, 0, 3.9), False)):
        s = bpy.data.objects.new(n, bpy.data.lights.new(n, 'SUN')); s.data.energy = e; s.data.angle = .05; s.data.use_shadow = sh; s.rotation_euler = r; sc.collection.objects.link(s)
    me = bpy.data.meshes.new('Ground'); me.from_pydata([(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], [], [(0, 1, 2, 3)]); g = bpy.data.objects.new('Ground', me); sc.collection.objects.link(g)
    c = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); sc.collection.objects.link(c)
cam = bpy.data.objects['Cam']; sc.camera = cam; cam.data.sensor_width = 36; cam.data.sensor_fit = 'HORIZONTAL'
for e in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
    try: sc.render.engine = e; break
    except TypeError: pass
def shoot(n): sc.render.filepath = os.path.join(OUT, n + '.png'); bpy.ops.render.render(write_still=True)


for v, c in json.load(open(os.path.join(HERE, 'refs', 'cameras.json'))).items():
    if ONLY and v not in ONLY: continue
    sc.render.resolution_x, sc.render.resolution_y = 1000, 665; cam.data.lens = 36 * c['focal']; cam.matrix_world = Matrix.Translation(c['pos']) @ Matrix(c['rot']).transposed().to_4x4(); shoot('match_' + v)
sc.render.resolution_x, sc.render.resolution_y = 1000, 665
for n, p, t, lens in (('rear', (3.2, -6.8, 1.9), (0, -1.6, 1.4), 40), ('under', (-1.5, 3.8, .25), (0, .6, .8), 24), ('close_front', (1.9, 4.6, 1.75), (.35, 2.2, 1.4), 38), ('close_right', (3.0, .9, 1.3), (.9, .5, 1.05), 32), ('close_left', (-3.0, .6, 1.4), (-.9, .5, 1.15), 32), ('top', (-3.2, 4.6, 4.2), (0, 1.0, 1.9), 40), ('cab_dash', (-.62, .80, 2.27), (-.36, 1.65, 1.78), 20), ('cab_left', (-2.3, .62, 1.95), (-.4, 1.15, 1.60), 30), ('cab_right', (2.1, .95, 2.0), (.2, .95, 1.55), 26), ('cab_back', (-.1, 1.62, 2.25), (.1, .45, 1.70), 17)):
    if ONLY and n not in ONLY: continue
    for o in bpy.data.objects: o.hide_render = n in ('cab_left', 'cab_right') and o.name.startswith('Door_') and o.name.endswith('_L' if n == 'cab_left' else '_R')      # look through the open door
    cam.location = p; cam.data.lens = lens; cam.rotation_euler = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); shoot(n)
