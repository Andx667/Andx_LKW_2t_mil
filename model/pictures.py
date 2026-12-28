"""Pictures of the model: through the cameras of the measured photos (renders/match_*.png, half photo and half model) and close ones. Run by build_unimog.py, or alone: blender -b unimog.blend -P pictures.py [-- name ...]"""
import bpy, json, math, os, re, sys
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
if 'Stencil' in bpy.data.materials and os.path.exists(os.path.join(HERE, '..', 'addon', 'Assets', 'Vehicles', 'Wheeled', 'Unimog', 'Data', 'Signs', 'Stencils_A.tif')):      # words on the crates, as in the game
    m = bpy.data.materials['Stencil']; T = m.node_tree; b = next(k for k in T.nodes if k.type == 'BSDF_PRINCIPLED'); i = T.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(os.path.join(HERE, '..', 'addon', 'Assets', 'Vehicles', 'Wheeled', 'Unimog', 'Data', 'Signs', 'Stencils_A.tif')); T.links.new(i.outputs[0], b.inputs['Alpha'])
def shop(on):
    """workshop: door open to the side, ladder out"""
    for o in bpy.data.objects:
        if o.get('part') == 'shop_door': c = Matrix.Translation(bpy.data.objects['P_shop_door'].location); o.matrix_world = c @ Matrix.Rotation(math.radians(-168 if on else 0), 4, 'Z') @ c.inverted() @ REST[o.name]
        if o.get('part') == 'shop_step': o.hide_render = o.hide_render or not on


REST = {o.name: o.matrix_world.copy() for o in bpy.data.objects}; TURN = {'krkw_door_l': (-266, 'Z'), 'krkw_door_r': (266, 'Z'), 'krkw_door_side': (100, 'Z'), 'krkw_step_rear': (-107, 'X'), 'krkw_step_side': (180, 'Y')}; TURN.update(bat_door_r=TURN['krkw_door_r'], bat_door_side=TURN['krkw_door_side'])
def swing(on):
    """doors and steps of the medical box open or closed"""
    for o in bpy.data.objects:
        if o.get('part') in TURN: a, x = TURN[o['part']]; c = Matrix.Translation(bpy.data.objects['P_' + o['part']].location); o.matrix_world = c @ Matrix.Rotation(math.radians(a if on else 0), 4, x) @ c.inverted() @ REST[o.name]


def post(on, lean=34):
    """command post: ladder at the bed's edge with its rail swung out, door open; or packed up"""
    P = lambda n: Matrix.Translation(bpy.data.objects['P_' + n].location); R = lambda a, x: Matrix.Rotation(math.radians(a if on else 0), 4, x)
    for o in bpy.data.objects:
        k = o.get('part')
        if k in ('fm1_ladder', 'fm1_rail'): o.matrix_world = P('fm1_ladder_set' if on else 'fm1_ladder') @ R(-lean, 'X') @ P('fm1_ladder').inverted() @ (P(k) @ R(90, 'Z') @ P(k).inverted() if k == 'fm1_rail' else Matrix()) @ REST[o.name]
        if k == 'fm1_door': o.matrix_world = P(k) @ R(97, 'Z') @ P(k).inverted() @ REST[o.name]


BODY = {'krkw': r'krkw', 'flatbed': r'flatbed', 'bat': r'krkw(?!_kit|_(carrier|lying|seats)_r)|bat_|generator(?!_hose)', 'fm1': r'fm1|flatbed$|generator(?!_hose)', 'engineers': r'flatbed(?!_seats)|kit_engineers', 'workshop': r'flatbed(?!_seats|_winch)|shop|kit_workshop|generator(?!_hose)'}      # parts of each version
def show(body, without=(), gun=False):
    """only one of the bodies, with its rear wall and roof of the cab; without = parts left out"""
    cab = ('cab_roof_mg3', 'mg3', 'mount') if gun else ('cab_roof',); cab += ('cab_rear' if body in ('krkw', 'bat', 'fm1') else 'cab_rear_two',)
    for o in bpy.data.objects:
        p = o.get('part', 'truck'); own = p in ('truck', 'wheel') or re.match(BODY[body], p)
        o.hide_render = p in without or (p not in cab if p.startswith(('cab_', 'mg3', 'mount')) else not own and p != 'canvas')


def fold(on, gate=False):
    """side boards and gate of the flatbed down, or the gate alone"""
    for o in bpy.data.objects:
        if o.get('part') in FOLD: a, x = FOLD[o['part']]; c = Matrix.Translation(bpy.data.objects['P_' + o['part']].location); o.matrix_world = c @ Matrix.Rotation(math.radians(a if on or gate and o['part'] == 'flatbed_gate' else 0), 4, x) @ c.inverted() @ REST[o.name]


FOLD = {'flatbed_board_l': (-162, 'Y'), 'flatbed_board_r': (162, 'Y'), 'flatbed_gate': (140, 'X')}      # the gate comes to rest on the coupling
def canvas(parts, camo):
    """puts up parts of the canvas from canvas.py, e.g. Side_L, Side_R_Up; '' is roof and front wall"""
    sys.path.insert(0, HERE); import canvas as C, numpy as np
    for o in [o for o in bpy.data.objects if o.get('part') == 'canvas']: bpy.data.objects.remove(o)
    D = os.path.join(HERE, '..', 'addon', 'Assets', 'Vehicles', 'Wheeled', 'Unimog', 'Data')
    def material(n, sheet):
        if n in bpy.data.materials: return bpy.data.materials[n]
        m = bpy.data.materials.new(n); m.use_nodes = True; T, L = m.node_tree.nodes, m.node_tree.links; b = next(k for k in T if k.type == 'BSDF_PRINCIPLED'); m.use_backface_culling = True
        if not sheet: b.inputs['Alpha'].default_value = .25; b.inputs['Roughness'].default_value = .1; return m
        i = T.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(os.path.join(D, sheet)); L.new(i.outputs[0], b.inputs['Base Color']); q = T.new('ShaderNodeTexImage'); q.image = bpy.data.images.load(os.path.join(D, 'Unimog_Canvas_NMO.tif')); q.image.colorspace_settings.name = 'Non-Color'; q.image.alpha_mode = 'CHANNEL_PACKED'; i.image.alpha_mode = 'CHANNEL_PACKED'
        s = T.new('ShaderNodeSeparateColor'); c = T.new('ShaderNodeCombineColor'); v = T.new('ShaderNodeMath'); v.operation = 'SUBTRACT'; v.inputs[0].default_value = 1; c.inputs[2].default_value = 1; nm = T.new('ShaderNodeNormalMap'); L.new(q.outputs[0], s.inputs[0]); L.new(s.outputs[0], c.inputs[0]); L.new(s.outputs[1], v.inputs[1]); L.new(v.outputs[0], c.inputs[1]); L.new(c.outputs[0], nm.inputs['Color']); L.new(nm.outputs[0], b.inputs['Normal']); b.inputs['Roughness'].default_value = .9; return m
    M = {'Canvas': material('CV_' + ('camo' if camo else 'olive'), f'Unimog_Canvas{"_Camo" if camo else ""}_BCR.tif'), 'Canvas_Inside': material('CV_olive', 'Unimog_Canvas_BCR.tif'), 'Glass': material('CV_glass', None)}
    for part, pcs in C.pieces(0).items():
        if (part[7:] not in parts) if part != 'Flatbed_Strap' else 'Flap' in parts: continue
        if None in parts or 'Bare' in parts and part == 'Flatbed_Strap': continue
        for v, f, uv, n, m in pcs:
            me = bpy.data.meshes.new('Canvas'); me.from_pydata(v, [], f); me.materials.append(M[m]); lay = me.uv_layers.new(name='UVMap').data
            for l in me.loops: lay[l.index].uv = [q / C.SHEET for q in uv[l.vertex_index]]
            me.polygons.foreach_set('use_smooth', [True] * len(f)); me.normals_split_custom_set_from_vertices([tuple(q) for q in n]); o = bpy.data.objects.new('Canvas', me); o['part'] = 'canvas'; sc.collection.objects.link(o)


DOWN, UP, FL = ('Side_L', 'Side_R'), ('Side_L_Up', 'Side_R_Up'), ('Flap_Up',)
CLOTH = {'cv_right': (True, DOWN + FL), 'cv_left': (True, DOWN + FL), 'cv_rear': (True, DOWN + ('Flap',)), 'cv_olive': (False, DOWN + FL), 'cv_up': (True, UP + FL), 'cv_flap': (True, UP + ('Flap',)), 'cv_flap_in': (True, UP + ('Flap',)), 'cv_corner': (False, DOWN + FL), 'cv_rope': (False, DOWN + FL), 'cv_in': (True, DOWN + FL), 'cv_roll': (True, UP + FL), 'cv_front': (True, DOWN + FL), 'cv_top': (True, DOWN + ('Flap',)), 'cv_out': (True, UP + FL)}


def shoot(n): sc.render.filepath = os.path.join(OUT, n + '.png'); bpy.ops.render.render(write_still=True)


CAMERAS = {**json.load(open(os.path.join(HERE, 'refs', 'cameras.json'))), **{'bed_' + v: c for v, c in json.load(open(os.path.join(HERE, 'refs', 'cameras_flatbed.json'))).items()}, **{'roof_' + v: c for v, c in json.load(open(os.path.join(HERE, 'refs', 'cameras_roof.json'))).items()}}
for v, c in CAMERAS.items():
    if ONLY and v not in ONLY: continue
    show('flatbed' if v[:4] in ('bed_', 'roof') else 'krkw', ('flatbed_seats',) if v.startswith('bed_') else ('flatbed_bows',) if v == 'roof_541' else (), v.startswith('roof') and v != 'roof_541')
    sc.render.resolution_x, sc.render.resolution_y = 1000, 665; cam.data.lens = 36 * c['focal']; cam.matrix_world = Matrix.Translation(c['pos']) @ Matrix(c['rot']).transposed().to_4x4(); shoot('match_' + v)
sc.render.resolution_x, sc.render.resolution_y = 1000, 665
for n, p, t, lens in (('rear', (3.2, -6.8, 1.9), (0, -1.6, 1.4), 40), ('under', (-1.5, 3.8, .25), (0, .6, .8), 24), ('close_front', (1.9, 4.6, 1.75), (.35, 2.2, 1.4), 38), ('close_right', (3.0, .9, 1.3), (.9, .5, 1.05), 32), ('close_left', (-3.0, .6, 1.4), (-.9, .5, 1.15), 32), ('top', (-3.2, 4.6, 4.2), (0, 1.0, 1.9), 40), ('cab_dash', (-.62, .80, 2.27), (-.36, 1.65, 1.78), 20), ('cab_left', (-2.3, .62, 1.95), (-.4, 1.15, 1.60), 30), ('cab_right', (2.1, .95, 2.0), (.2, .95, 1.55), 26), ('cab_back', (-.1, 1.62, 2.25), (.1, .45, 1.70), 17), ('box_rear', (.35, -5.4, 2.0), (0, -1.0, 1.9), 34), ('box_in', (0, -2.75, 2.25), (0, .2, 1.72), 17), ('box_medic', (0, .05, 2.25), (0, -2.8, 1.75), 17), ('box_side', (2.4, -.9, 2.05), (0, .05, 1.75), 26), ('box_left', (-4.2, -3.6, 2.2), (-.9, -1.2, 1.85), 34), ('box_right', (4.0, -3.2, 2.6), (.6, -1.0, 1.7), 34), ('box_front', (-.75, -1.25, 2.15), (.25, .3, 1.75), 19),
        ('fb_winch', (1.9, 5.0, 1.75), (.0, 2.6, 1.05), 45), ('fb_winch_l', (-2.6, 3.7, 1.5), (-.1, 2.6, 1.0), 40), ('fb_nose', (.15, 6.6, 1.55), (0, 2.6, 1.25), 60), ('mg_jacket_r', (1.25, 2.15, 3.32), (.42, 1.78, 3.12), 60), ('mg_jacket_l', (-.45, 2.15, 3.32), (.42, 1.78, 3.12), 60), ('mg_right', (3.6, 3.4, 2.7), (.2, .9, 2.55), 42), ('mg_left', (-3.4, 3.2, 3.0), (.1, .9, 2.55), 42), ('mg_gun', (-1.1, 2.1, 3.35), (.40, 1.15, 2.98), 45), ('mg_ring', (-.75, .2, 3.75), (.40, .95, 2.85), 32), ('mg_box', (.9, 2.6, 3.3), (.35, 1.2, 3.0), 60), ('mg_rear', (1.8, -2.6, 3.4), (.1, .5, 2.55), 45), ('mg_wall', (.5, -1.6, 2.75), (0, .4, 2.4), 28), ('mg_in', (-.62, 1.45, 2.05), (.40, .75, 2.10), 17), ('mg_aim', (.42, .42, 3.214), (.42, 3.0, 3.214), 40), ('mg_side', (5.2, .3, 2.1), (.3, .3, 2.1), 34), ('mg_truck', (-4.6, 5.4, 2.3), (0, .2, 1.6), 34),
        ('cv_right', (5.6, -1.9, 1.75), (0, -.4, 1.45), 30), ('cv_left', (-5.6, -1.4, 1.75), (0, -.2, 1.45), 30), ('cv_rear', (1.6, -6.4, 1.9), (0, -1.6, 1.6), 38), ('cv_olive', (-3.4, -5.6, 2.3), (0, -1.0, 1.6), 34), ('cv_up', (4.2, -4.2, 2.5), (0, -1.0, 1.6), 30), ('cv_corner', (2.2, -4.2, 2.1), (.8, -2.7, 1.95), 38), ('cv_rope', (2.3, -1.2, 1.8), (1.1, -1.0, 1.65), 38), ('cv_in', (.3, -2.70, 2.15), (-.15, -.6, 1.95), 17), ('cv_roll', (2.1, -3.6, 2.2), (1.0, -2.5, 2.3), 45), ('cv_front', (2.4, 2.6, 2.9), (.3, .3, 2.1), 34), ('cv_top', (-3.2, -4.6, 4.8), (0, -1.2, 2.0), 34), ('cv_flap', (1.7, -5.0, 2.3), (0, -2.8, 1.95), 44), ('cv_flap_in', (2.4, -2.2, 2.2), (.4, -2.8, 1.95), 30), ('cv_out', (-1.0, -.9, 2.1), (1.4, -1.2, 1.9), 20),
        ('fb_rear', (2.6, -5.6, 2.5), (0, -1.6, 1.6), 38), ('fb_left', (-4.6, -3.2, 2.2), (-.6, -1.1, 1.5), 32), ('fb_right', (4.2, 2.2, 2.3), (.6, -.9, 1.5), 30), ('fb_top', (-2.2, -4.4, 4.2), (0, -1.2, 1.5), 32), ('fb_open', (3.6, -5.2, 2.6), (0, -1.2, 1.4), 30), ('fb_board', (2.5, -.2, 1.75), (1.1, -1.0, 1.55), 38), ('fb_corner', (1.9, -3.9, 1.9), (.75, -2.8, 1.62), 38), ('fb_in', (.55, -2.70, 2.20), (-.10, -.6, 1.75), 18), ('fb_floor', (.2, -2.9, 2.7), (-.1, -.7, 1.25), 22), ('fb_seat', (1.02, -2.62, 1.95), (.1, -1.7, 1.75), 26), ('fb_under', (-2.6, -4.2, .65), (0, -1.8, 1.0), 26),
        ('bat_front', (3.6, 6.4, 1.8), (0, .9, 1.5), 40), ('bat_left', (-3.4, 6.0, 1.7), (0, 1.0, 1.5), 40), ('bat_gen', (.9, 6.0, 1.75), (-.08, 2.8, 1.3), 60), ('bat_open', (.5, 5.2, 1.7), (-.07, 2.8, 1.3), 60), ('bat_open_l', (-2.4, 4.6, 1.7), (-.07, 2.8, 1.25), 55), ('bat_roof', (2.6, -6.4, 3.6), (0, -2.3, 2.7), 55), ('bat_ac', (-1.6, -5.4, 3.1), (0, -2.4, 2.9), 60), ('bat_rear', (.45, -5.6, 1.95), (0, -1.0, 1.85), 34), ('bat_in', (-.45, -3.1, 2.2), (.35, -.4, 1.75), 20), ('bat_right', (-.62, -1.55, 2.25), (.9, -1.65, 1.85), 17), ('bat_seats', (-.15, -1.5, 2.15), (.05, .3, 1.75), 19), ('bat_side', (2.5, -.7, 2.0), (.2, .0, 1.75), 26), ('bat_gpanel', (.45, 4.2, 1.62), (.22, 3.0, 1.40), 70), ('bat_inlet', (1.6, -4.6, 1.7), (.68, -2.9, 1.5), 60), ('bat_door', (3.4, -4.6, 2.2), (1.4, -2.6, 1.7), 40),
        ('cp_rear', (.25, -8.2, 2.2), (0, -1, 2.05), 62), ('cp_right', (6.2, -4.6, 2.3), (.2, -.9, 1.75), 42), ('cp_side', (9.5, -.6, 2.2), (0, -.6, 1.75), 48), ('cp_left', (-5.4, -4.6, 2.6), (0, -1.0, 1.8), 40), ('cp_front', (-3.6, 5.6, 2.6), (0, .5, 1.75), 38), ('cp_top', (-1.7, 3.6, 4.2), (0, .1, 2.8), 45), ('cp_chain', (2.6, -2.6, 1.95), (1.0, -1.7, 2.15), 32), ('cp_close', (.9, -5.0, 2.5), (.45, -2.7, 2.35), 55),
        ('ke_all', (4.6, -4.4, 2.3), (0, -1.2, 1.55), 34), ('ke_all_l', (-4.6, -4.4, 2.3), (0, -1.2, 1.55), 34), ('ke_right', (4.0, -1.25, 1.75), (.6, -1.25, 1.62), 40), ('ke_right_r', (2.9, -2.6, 1.75), (.8, -2.05, 1.62), 46), ('ke_right_f', (2.9, -.2, 1.85), (.8, -.6, 1.62), 46), ('ke_left', (-4.0, -1.2, 1.75), (-.6, -1.2, 1.6), 40), ('ke_left_f', (-2.7, .1, 1.85), (-.7, -.2, 1.55), 42), ('ke_left_r', (-2.9, -2.1, 1.85), (-.7, -1.9, 1.62), 44),
        ('ke_rear', (.0, -5.6, 1.95), (0, -1.6, 1.6), 50), ('ke_top', (.1, -4.2, 3.4), (0, -1.1, 1.3), 34), ('ke_gen', (2.0, -2.45, 1.75), (.9, -2.4, 1.58), 50),
        ('kw_all', (3.6, -6.6, 2.1), (0, -1.0, 1.5), 38), ('kw_all_l', (-4.6, -5.4, 2.3), (0, -1.0, 1.6), 36), ('kw_rear', (.0, -7.4, 1.9), (0, -1.6, 1.6), 50), ('kw_right', (4.0, -1.25, 1.95), (.6, -1.25, 1.62), 38), ('kw_left', (-4.0, -1.2, 1.95), (-.6, -1.2, 1.6), 38), ('kw_in_l', (.25, -2.62, 2.05), (-.65, -.9, 1.62), 20), ('kw_in_r', (-.35, -2.62, 2.05), (.75, -.9, 1.62), 20), ('kw_top', (0, -3.6, 4.0), (0, -1.15, 1.3), 34),
        ('kw_wall', (.5, -4.6, 1.95), (0, -2.7, 1.85), 42), ('kw_beacon', (2.6, -3.6, 2.9), (1.14, -2.72, 2.75), 70), ('kw_bench', (-.45, -1.55, 2.15), (.75, -.6, 1.85), 24),
        ('cs_rear', (.35, -7.6, 1.9), (0, -1.5, 1.85), 48), ('cs_right', (5.6, -6.4, 2.4), (.2, -1.6, 1.7), 40), ('cs_left', (-6.4, -5.4, 2.2), (0, -1.2, 2.5), 26), ('cs_far', (-11, 9, 2.0), (0, 0, 4.4), 28), ('cs_front', (-4.2, 6.0, 2.0), (0, .5, 1.9), 34), ('cs_in', (0, -2.95, 2.35), (0, .2, 2.0), 17), ('cs_in_l', (.42, -2.5, 2.55), (-.75, -.6, 2.05), 17), ('cs_in_r', (-.75, -2.4, 2.5), (.8, -.9, 2.1), 17), ('cs_seat', (.45, -1.7, 2.5), (-.3, .1, 1.9), 19), ('cs_door', (2.6, -4.9, 2.4), (.5, -3.0, 2.0), 45)):
    if ONLY and n not in ONLY: continue
    flat = n[:3] in ('fb_', 'cv_', 'mg_', 'ke_', 'kw_')
    if flat: canvas(*((CLOTH[n][1] + ('',), CLOTH[n][0]) if n in CLOTH else (('Flap', None) if n in ('fb_open', 'fb_floor', 'mg_wall') or n[0] == 'k' and '_all' not in n and n not in ('kw_rear', 'kw_wall') else ('', 'Bare') + UP + FL if n[:2] == 'kw' else ('',) + UP + FL if n[0] == 'k' else ('',) + DOWN + FL if n[:3] == 'mg_' else (), False)))
    show('engineers' if n[:3] == 'ke_' else 'workshop' if n[:3] == 'kw_' else 'flatbed' if flat else 'bat' if n[:4] == 'bat_' else 'fm1' if n[:3] in ('cp_', 'cs_') else 'krkw', ('canvas', 'fm1_masts', 'fm1_mast_1', 'fm1_mast_2', 'fm1_mast_3', 'fm1_mast_4', 'fm1_mast_rods', 'fm1_mast_cable', 'fm1_legs', 'fm1_feet') if n[:3] == 'cp_' else ('canvas', 'generator_cover') if n[:3] == 'cs_' else ('generator_cover',) if n[:8] in ('bat_open', 'bat_gpan') else ('flatbed_seats', 'flatbed_bows') if n in ('fb_open', 'fb_floor', 'mg_wall') or n[0] == 'k' and '_all' not in n and n not in ('kw_rear', 'kw_wall') else () if flat else ('canvas',), n[:3] == 'mg_'); fold(n == 'fb_open' or n[0] == 'k' and '_all' not in n and n not in ('kw_rear', 'kw_wall'), n in ('kw_all', 'kw_all_l', 'kw_rear')); shop(n[:2] == 'kw' and n not in ('kw_wall', 'kw_in_l', 'kw_in_r', 'kw_bench')); post(n[:3] == 'cs_'); swing(n in ('box_rear', 'box_right', 'box_left', 'box_side', 'bat_rear', 'bat_in', 'bat_side', 'bat_door'))
    for o in bpy.data.objects:
        if n in ('cab_left', 'cab_right', 'mg_in') and o.name.startswith('Door_') and o.name.endswith('_L' if n in ('cab_left', 'mg_in') else '_R'): o.hide_render = True      # look through the open door
    cam.location = p; cam.data.lens = lens; cam.rotation_euler = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); shoot(n)
