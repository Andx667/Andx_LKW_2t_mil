"""Inside of the cab, run by build_unimog.py with its functions and measures. After refs/ulrich_krkw 222 to 258.
Wheel, floor, pedals and levers follow the crew pose of the Ural (tools/crew_anims.py), measured in the game from the seat point: while steering the closed fingers circle .245 m around a point .39 m ahead and .41 m up, in a plane 41 degrees from level;
right hand to the gear knob .38 m to the right, .23 m ahead, .06 m up; soles .33 m below, right foot .23 m to the right. Sizes of the instruments are scaled by the usual 100 mm of a rev counter.
Names: In_ = fixed, Door_In_ = on a door, Steering_ = turns with the wheel, Needle_ = a bone each. Material Dials: drawn in make_textures.py, places in atlas.py"""
import sys
if HERE not in sys.path: sys.path.insert(0, HERE)
from atlas import ATLAS
SEAT = mat('Seat', (.120, .100, .078), .55); PAD = mat('Pad', (.018, .018, .019), .65); LINING = mat('Lining', (.085, .040, .034), .7); BROWN = mat('Mat_Brown', (.075, .058, .046), .85); MATT = mat('Mat', (.030, .031, .032), .85); CHROME = mat('Chrome', (.45, .45, .44), .3)
BLUE = mat('Flap_Blue', (.01, .16, .42), .4); YELLOW = mat('Button_Yellow', (.75, .62, .02), .4); PACK = mat('Pack', (.150, .130, .085), .95); HEADLINE = mat('Headlining', (.30, .29, .25), .9); DIALS = mat('Dials', (.02, .02, .02), .4)
SX, SY, SZ = -.53, .80, 1.54      # seat of the driver


def dial(name, M, pts, at, h=0.):
    """flat face with a picture: pts in the plane of M, at = name in the atlas"""
    lo = [min(p[i] for p in pts) for i in (0, 1)]; hi = [max(p[i] for p in pts) for i in (0, 1)]; a = ATLAS[at]
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(M @ Vector((*p, h))) for p in pts], [], [tuple(range(len(pts)))]); me.materials.append(DIALS); u = me.uv_layers.new(name='dial').data
    for l in me.loops: p = pts[l.vertex_index]; u[l.index].uv = [a[i] + (p[i] - lo[i]) / (hi[i] - lo[i]) * a[i + 2] for i in (0, 1)]
    o = bpy.data.objects.new(name, me); col.objects.link(o); return small(o, .11)


circle = lambda u, v, r, n=28: [(u + r * math.cos(2 * math.pi * i / n), v + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
frame = lambda u, v, w, h: [(u, v), (u + w, v), (u + w, v + h), (u, v + h)]
def loft(name, x, rows, m, r=.03):
    """rows: height, half width, front y, back y"""
    n = len(rows); v = [(x + s * w, y, z) for z, w, a, b in rows for s, y in ((-1, a), (1, a), (1, b), (-1, b))]
    return mesh(name, v, [(0, 1, 2, 3), tuple(4 * n - 4 + i for i in range(4))] + [(4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j) for i in range(n - 1) for j in range(4)], m, r)


def soft(o, w, k=4): q = o.modifiers['Bevel']; q.width = w; q.segments = k; return o


def ribbon(name, pts, w, side, m):
    s = Vector(side).normalized() * w / 2; v = [q for p in pts for q in (Vector(p) - s, Vector(p) + s)]; o = mesh(name, v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(pts) - 1)], m); k = o.modifiers.new('t', 'SOLIDIFY'); k.thickness = .003; return o


# ---- floor: studded rubber mats, tunnel with the brown mat [244, 250, 256]
BASE = [(CB + W, FLOOR), (1.50, FLOOR), (1.68, 1.325), (1.83, 1.490)]; z_ = lambda y: next(a[1] + (b[1] - a[1]) * (y - a[0]) / (b[0] - a[0]) for a, b in zip(BASE, BASE[1:]) if a[0] <= y <= b[0])
for n, a, b in (('L', -.702, -.237), ('R', .302, .702)):
    prism('In_Mat_' + n, BASE + [(y, z + .007) for y, z in reversed(BASE)], 'x', a, b, MATT); q = []
    for i in range(int((b - a) / .036)):
        for j in range(13): y = 1.02 + j * .036 + (i % 2) * .018; q.append(((a + .02 + i * .036, y, z_(y) + .006), (0, -(z_(y + .001) - z_(y)) / .001, 1)))
    studs('In_Mat_Studs_' + n, q, .010, .003, MATT, 7, .11)
prism('In_Tunnel', fillet([(1.21, FLOOR), (1.27, 1.42), (1.335, 1.625), (1.95, 1.625), (1.95, FLOOR)], [0, .05, .03, 0, 0]), 'x', -.235, .30, GREEN, .015); box('In_Tunnel_Low', (-.225, .10), (CB + W, 1.26), (FLOOR, 1.315), GREEN, .02)
box('In_Tunnel_Mat', (-.215, .09), (.62, 1.235), (1.315, 1.322), BROWN, .003); boxes('In_Tunnel_Mat_Ribs', [((x, x + .010), (.63, 1.225), (1.321, 1.326)) for x in [-.205 + .020 * i for i in range(14)]], BROWN, .11)
TS = Matrix(((0, 0, -1, -.237), (-1, 0, 0, 1.76), (0, 1, 0, 1.30), (0, 0, 0, 1)))      # plate on the driver's side of the tunnel: along -y, up, towards the driver
def side(o, h=0): o.matrix_world = TS @ Matrix.Translation((0, 0, h)); return o
def plate(name, pts, h0, h1, m, M, bev=.003):
    n = len(pts); o = mesh(name, [(*p, h) for h in (h0, h1) for p in pts], [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], m, bev); o.matrix_world = M; return o


plate('In_Tunnel_Cover', fillet([(0, .02), (.38, .02), (.35, .16), (.31, .285), (0, .285)], .04), -.004, .006, GREEN, TS); plate('In_Tunnel_Latch', rect((.08, .20), (.17, .235), .008), .004, .018, PAD, TS); plate('In_Tunnel_Latch_Grip', rect((.095, .185), (.185, .22), .006), .014, .024, BLACK, TS)
# ---- instrument panel: PM maps (across, up the slope, out of it) to the cab [256, 258]
X0, PW = -.915, 1.10; A0, A1 = Vector((X0, 1.475, 1.685)), Vector((X0, 1.640, 1.905)); eu = (A1 - A0).normalized(); H = (A1 - A0).length
PM = Matrix.Translation(A0) @ Matrix(((1, 0, 0), (0, eu.y, -eu.z), (0, eu.z, eu.y))).to_4x4()
def at_(o, u, v, h=0., turn=0.): o.matrix_world = PM @ Matrix.Translation((u, v, h)) @ Matrix.Rotation(math.radians(turn), 4, 'Z'); return o
o = prism('In_Console', [(1.488, 1.672), (1.648, 1.892), (1.700, 1.898), (1.93, 1.86), (1.955, 1.63), (1.56, 1.605), (1.475, 1.625)], 'x', -1.3, 1.3); cut(o, prism('t', section(W - .003), 'y', 1, 2.5), 'INTERSECT')
S = .010; on_ = lambda n, u, v, w, h, d0, d1, m, r=.003: at_(box(n, (u, u + w), (v, v + h), (d0, d1), m, r), 0, 0)
on_('In_Panel_Strip', .004, .004, .062, H - .008, 0, .013, PAD); plate('In_Panel_Slot', rect((.030, .040), (.06, .20), .004), .0131, .0136, BLACK, PM, 0)
on_('In_Panel_A', .076, .002, .524, H - .004, 0, S, PAD); on_('In_Panel_B', .606, .002, .294, H - .004, 0, S, PAD); on_('In_Panel_C', .905, .002, PW - .907, H - .004, 0, S, PAD)
for i, (a, b) in enumerate(((X0 - .02, SX - .052), (SX + .052, .935))): prism(f'In_Pad_Lip_{i}', fillet([(1.437, 1.655), (1.470, 1.689), (1.545, 1.630), (1.560, 1.580), (1.485, 1.573)], [.018, .008, 0, .02, .02]), 'x', a, b, PAD, .008)      # the column passes between them
for n, u, v, r, at in (('Combi', .275, .118, .062, 'combi'), ('Rpm', .400, .130, .049, 'rpm'), ('Speed', .520, .120, .056, 'speed')):
    at_(lathe('In_Bezel_' + n, [(r, 0), (r, .012 + r * .1), (r * .97, .015 + r * .1), (r * .91, .014 + r * .1), (r * .89, .004)], (0, 0, 0), PAD, 36, 'z', False), u, v, S); dial('In_Dial_' + n, PM, circle(u, v, r * .90, 36), at, S + .005)
on_('In_Warn_Box', .212, .196, .385, .044, S, .034, PAD, .004); dial('In_Warn', PM, frame(.226, .204, .357, .0275), 'warn', .0345); o = box('In_Warn_Flap', (.215, .594), (0, .062), (-.002, .002), BLUE, .001); o.matrix_world = PM @ Matrix.Translation((0, .240, .032)) @ Matrix.Rotation(math.radians(28), 4, 'X')
boxes_ = [((u, u + .022), (.236, .246), (.028, .038)) for u in (.232, .30, .37, .44, .51, .565)]; at_(boxes('In_Warn_Hinges', boxes_, BLACK, .11), 0, 0)
def knob(n, u, v, r, h, m=BLACK): return small(at_(lathe('In_Knob_' + n, [(r, 0), (r * .92, h), (r * .8, h * 1.08)], (0, 0, 0), m, 18, 'z'), u, v, S), .11)
def key(n, u, v, w, d=.012, m=PAD): return small(at_(box('In_Key_' + n, (-w / 2, w / 2), (-w / 2, w / 2), (0, d), m, .003), u, v, S), .11)
def grip(n, u, v, r, a): knob(n, u, v, r, .012, PAD); small(at_(box('In_Grip_' + n, (-r * 1.05, r * 1.05), (-r * .26, r * .26), (.008, .032), BLACK, .004), u, v, S, a), .11)
key('Wash', .110, .226, .034); dial('In_Key_Wash_Face', PM, frame(.097, .213, .026, .026), 'wash', S + .0122); key('Blank_1', .158, .228, .030); key('Blank_2', .166, .186, .030)
grip('Light', .128, .140, .026, 70); knob('Light_Plate', .172, .075, .037, .002, BRASS := mat('Brass', (.17, .13, .06), .5)); grip('Blackout', .172, .075, .025, 100); knob('Heat_Pull', .103, .062, .009, .014, WHITE)
for i, (u, v) in enumerate(((.348, .072), (.452, .070))): knob(f'Yellow_{i}', u, v, .009, .012, YELLOW)
knob('Dim', .462, .178, .012, .014); knob('Wiper', .338, .178, .013, .016)
grip('Allwheel', .635, .215, .020, 40); dial('In_Gears', PM, frame(.660, .200, .040, .040), 'gears', S + .0006)
at_(lathe('In_Vent', [(.033, 0), (.033, .010), (.028, .014), (.024, .004)], (0, 0, 0), BLACK, 28, 'z'), .755, .228, S); small(on_('In_Vent_Bars', .733, .226, .044, .004, .010, .022, BLACK, .001), .11); small(on_('In_Vent_Bars2', .733, .240, .044, .003, .010, .021, BLACK, .001), .11); small(on_('In_Vent_Bars3', .733, .213, .044, .003, .010, .021, BLACK, .001), .11)
on_('In_Heater_Case', .632, .128, .250, .062, S, .018, BLACK, .003); dial('In_Heater', PM, frame(.637, .132, .240, .054), 'heater', .0185)
for i, (u, v) in enumerate(((.690, .172), (.830, .172), (.665, .148), (.800, .148))): small(on_(f'In_Heater_Slide_{i}', u, v - .006, .016, .012, .018, .034, BLACK, .002), .11)
on_('In_Card_Holder', .690, .030, .085, .080, S, .014, PAD, .002); dial('In_Card', PM, frame(.695, .035, .075, .070), 'card', .0145); knob('Hazard', .628, .075, .013, .010, PAD); dial('In_Hazard', PM, circle(.628, .075, .0115), 'hazard', S + .0112); knob('Ignition', .660, .058, .012, .008, CHROME); small(at_(box('In_Ignition_Key', (-.002, .002), (-.010, .010), (.006, .034), CHROME, .001), .660, .058, S, 25), .11)
for i, (u, v) in enumerate(((.800, .085), (.835, .085), (.870, .085), (.800, .045), (.835, .045))): knob(f'Small_{i}', u, v, .009, .013 if i % 2 else .009)
q = [(PM @ Vector((u, v, S)), PM.to_3x3() @ Vector((0, 0, 1))) for u, v in ((.200, .235), (.205, .020), (.090, .020), (.470, .018), (.588, .020), (.616, .250), (.616, .020), (.890, .250), (.890, .020), (.915, .250), (1.085, .250), (.915, .020), (1.085, .020))] + [(PM @ Vector((.035, v, .013)), PM.to_3x3() @ Vector((0, 0, 1))) for v in (.028, .245)]; studs('In_Panel_Screws', q, .005, .002, CHROME, 8, .11)
def needle(n, u, v, r, deg, m, w=.0015, h=.0075):
    """points at zero, `deg` clockwise from the top; the bones turn them about the axis out of the panel"""
    q = math.radians(90 - deg); d, e = Vector((math.cos(q), math.sin(q), 0)), Vector((-math.sin(q), math.cos(q), 0))
    o = mesh(n, [d * a + e * b + Vector((0, 0, c)) for c in (0, .0008) for a, b in ((-.16 * r, -w), (.75 * r, -w), (r, -w * .3), (r, w * .3), (.75 * r, w), (-.16 * r, w))], [tuple(range(6)), tuple(range(6, 12))] + [(i, (i + 1) % 6, (i + 1) % 6 + 6, i + 6) for i in range(6)], m); return small(at_(o, u, v, S + h), .11)


# combined gauge: air pressure in the middle (two needles, fixed), temperature on the left, fuel below
R = .062 * .90; needle('Needle_Speed', .520, .120, .040, -130, ORANGE, .0018); needle('Needle_Rpm', .400, .130, .036, -130, ORANGE, .0018); needle('Needle_Tank', .275, .118 - .80 * R, .24 * R, -60, YELLOW, .0012); needle('Needle_Temp', .275 - .80 * R, .118, .24 * R, 150, YELLOW, .0012)
needle('In_Needle_Air_1', .275, .118, .32 * R, 48, YELLOW, .0012, .0070); needle('In_Needle_Air_2', .275, .118, .32 * R, 62, WHITE, .0010, .0064)
for n, u, v, r, m in (('Speed', .520, .120, .006, ORANGE), ('Rpm', .400, .130, .006, ORANGE), ('Air', .275, .118, .004, BLACK), ('Tank', .275, .118 - .80 * R, .0035, BLACK), ('Temp', .275 - .80 * R, .118, .0035, BLACK)): small(at_(lathe('In_Needle_Cap_' + n, [(r, 0), (r * .8, .002)], (0, 0, 0), m, 14, 'z'), u, v, S + .0082), .11)
# co-driver's side: box with a lid that folds down [232, 256], closed here; type plates on the cheek [226, 228]
on_('In_Box_Lid', PW + .012, .004, .735, H - .010, -.004, .012, PAD, .006); [small(on_(f'In_Box_Latch_{i}', PW + u, .238, .045, .026, .010, .020, DARK, .003), .11) for i, u in enumerate((.10, .60))]; tube('In_Box_Handle', bend([PM @ Vector(p) for p in ((PW + .30, .20, .010), (PW + .30, .20, .038), (PW + .46, .20, .038), (PW + .46, .20, .010))], .015), .007, BLACK, res=1)
for s in (-1, 1):
    CM = Matrix(((0, 0, s, 0), (s, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))); cx = lambda z, s=s: sx(z) - W + .0036
    for n, y, z, w, h in ((('Depot', 1.630, 1.795, .062, .043), ('Supply', 1.615, 1.755, .110, .017), ('Type', 1.630, 1.670, .075, .075)) if s > 0 else (('Supply2', 1.56, 1.70, .08, .013),)):
        M = Matrix.Translation((s * cx(z), 0, 0)) @ CM; dial('In_Plate_' + n, M, frame(s * y if s > 0 else -y - w, z, w, h), {'Supply2': 'supply'}.get(n, n.lower()), .0006)
prism('In_Deck', [(1.638, 1.898), (1.700, 1.902), (1.700, 1.906), (1.638, 1.906)], 'x', -.88, .88, PAD, .001); boxes('In_Deck_Slots', [((x, x + .19), (1.664, 1.669), (1.9055, 1.9070)) for x in (-.80, -.56, .06, .30, .54)] + [((x, x + .19), (1.678, 1.683), (1.9055, 1.9070)) for x in (-.80, -.56, .06, .30, .54)], BLACK, .11)
# search lamp on the deck [256]
c = Vector((.20, 1.640, 1.965)); o = lathe('In_Search_Lamp', [(.004, -.045), (.030, -.042), (.046, -.020), (.050, .005), (.050, .018), (.044, .022)], (0, 0, 0), BLACK, 28, 'y'); o.matrix_world = Matrix.Translation(c) @ Matrix.Rotation(math.radians(-55), 4, 'Z'); o = lathe('In_Search_Lamp_Glass', [(.043, .019), (.030, .026), (.002, .029)], (0, 0, 0), LAMP, 28, 'y'); o.matrix_world = Matrix.Translation(c) @ Matrix.Rotation(math.radians(-55), 4, 'Z')
box('In_Search_Lamp_Foot', (.16, .20), (1.625, 1.655), (1.900, 1.950), CHROME, .004); pts = [(.16 - .010 * i, 1.655 + .008 * math.cos(i * 1.5), 1.915 + .008 * math.sin(i * 1.5)) for i in range(26)]; tube('In_Search_Lamp_Cable', pts, .003, BLACK, res=0)
# ---- steering column and wheel: rim through the hands, two wide spokes to the right [256, 258]
TILT = math.radians(40.5); RIM = .243; RT = Matrix.Rotation(TILT, 4, 'X'); SW = Vector((SX + .003, SY + .391, SZ + .413)); down = RT.to_3x3() @ Vector((0, 0, -1)); at = lambda d: SW + down * d
bpy.ops.mesh.primitive_torus_add(major_radius=RIM, minor_radius=.0145, major_segments=56, minor_segments=10); o = bpy.context.active_object; o.name = 'Steering_Rim'; o.data.materials.append(PAD)
for c in list(o.users_collection): c.objects.unlink(o)
col.objects.link(o); turn = [o]; v = o.data.vertices
for p in v:      # finger grooves underneath
    a = math.atan2(p.co.y, p.co.x)
    if p.co.z < -.004: p.co.z += .0022 * math.sin(a * 44)
for k in (0, 1):      # each spoke: hub, widening, meeting the rim. Straight ahead both point down; in the photos the wheels are turned
    a = math.radians((-28, -152)[k]); d, e = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0)); rows = ((-.030, .052, -.030, .022), (.045, .046, -.024, .018), (.110, .036, -.014, .010), (RIM - .045, .038, -.008, .008), (RIM - .006, .052, -.006, .008)); q = []
    for r, w, z, t in rows: c = d * r + Vector((0, 0, z)); q += [c - e * w - Vector((0, 0, t)), c + e * w - Vector((0, 0, t)), c + e * w * .86 + Vector((0, 0, t * .7)), c - e * w * .86 + Vector((0, 0, t * .7))]
    n = len(rows); turn.append(soft(mesh(f'Steering_Spoke_{k}', q, [(0, 1, 2, 3), tuple(4 * n - 4 + i for i in range(4))] + [(4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j) for i in range(n - 1) for j in range(4)], PAD, .006), .006, 3))
turn += [lathe('Steering_Hub', [(.036, -.085), (.046, -.060), (.062, -.050), (.066, -.030), (.060, -.012), (.046, -.008)], (0, 0, 0), PAD, 36, 'z'), lathe('Steering_Star_Ring', [(.034, -.010), (.034, -.004), (.031, -.003), (.030, -.006)], (0, 0, 0), CHROME, 32, 'z', False)]
o = dial('Steering_Star', Matrix(), circle(0, 0, .0305, 32), 'star', -.0055); turn.append(o)
for o in turn: o.matrix_world = Matrix.Translation(SW) @ RT
tube('In_Column', [at(.08), at(.66)], .030, BLACK, res=4); tube('In_Column_Head', [at(.080), at(.175)], .043, PAD, res=4); tube('In_Column_Clamp', [at(.36), at(.42)], .042, DARK, res=4); tube('In_Column_Joint', [at(.62), at(.71)], .038, BLACK, res=3); tube('In_Column_Shaft', [at(.70), at(.80)], .016, DARK)
q = at(.125); tube('In_Stalk', [q, q + Vector((-.075, .010, .010)), q + Vector((-.150, .020, .040))], .009, BLACK, res=2); tube('In_Stalk_Grip', [q + Vector((-.120, .016, .028)), q + Vector((-.195, .026, .058))], .015, PAD, res=3); lathe('In_Stalk_Button', [(.012, 0), (.012, .012), (.008, .015)], q + Vector((-.170, .022, .060)), BLACK, 14, 'z')
tube('In_Column_Cable', bend([at(.17) + Vector((.045, 0, -.01)), at(.30) + Vector((.06, -.01, -.03)), at(.40) + Vector((.07, .02, 0)), (SX + .08, 1.57, 1.62)], .06), .008, BLACK, res=1)
# ---- pedals: clutch and brake hang, accelerator under the driver's right foot [250]
box('In_Pedal_Bracket', (SX - .17, SX + .17), (1.62, 1.76), (1.545, 1.615), BLACK, .01)
for n, x in (('Clutch', SX - .125), ('Brake', SX + .125)):
    tube('In_Pedal_Arm_' + n, bend([(x, 1.68, 1.58), (x, 1.665, 1.49), (x, 1.60, 1.400)], .05), .011, BLACK, res=1); o = box('In_Pedal_' + n, (-.036, .036), (-.034, .034), (-.007, .007), BLACK, .005); o.matrix_world = Matrix.Translation((x, 1.525, 1.425)) @ Matrix.Rotation(math.radians(55), 4, 'X')
    o = boxes('In_Pedal_Ribs_' + n, [((-.032, .032), (y, y + .004), (.006, .010)) for y in (-.026, -.013, 0, .013, .025)], BLACK, .11); o.matrix_world = Matrix.Translation((x, 1.525, 1.425)) @ Matrix.Rotation(math.radians(55), 4, 'X')
PA = Matrix.Translation((SX + .236, 1.372, FLOOR + .022)) @ Matrix.Rotation(math.radians(28), 4, 'X'); o = box('In_Accelerator', (-.030, .030), (0, .205), (-.006, .006), BLACK, .005); o.matrix_world = PA; o = boxes('In_Accelerator_Ribs', [((-.026, .026), (y, y + .004), (.005, .009)) for y in [.012 + .016 * i for i in range(12)]], BLACK, .11); o.matrix_world = PA; tube('In_Accelerator_Rod', [PA @ Vector((0, .15, -.006)), (SX + .236, 1.72, 1.45)], .006, DARK, res=1)
# ---- gear lever, all-wheel lever, grab hoop [252]
G = Vector((-.165, 1.130, 1.322)); KN = Vector((-.155, 1.030, 1.585))      # knob under the hand
def boot(n, c, r): lathe(n, [(r, 0), (r, .012), (r * .78, .018), (r * .90, .030), (r * .66, .040), (r * .76, .052), (r * .45, .064), (r * .22, .075)], c, BLACK, 20, 'z')
boot('In_Gear_Boot', G, .058); tube('In_Gear_Lever', bend([G + Vector((0, 0, .05)), G + Vector((.004, -.03, .16)), KN + Vector((0, .004, -.03))], .06), .010, BLACK); o = loft('In_Gear_Knob', 0, [(-.055, .012, .012, -.014), (-.010, .020, .024, -.022), (.014, .027, .034, -.026), (.030, .022, .028, -.020)], PAD, .012); soft(o, .010, 3); o.matrix_world = Matrix.Translation(KN) @ Matrix.Rotation(math.radians(-8), 4, 'X')
q = Vector((-.04, .90, 1.322)); boot('In_Allwheel_Boot', q, .036); tube('In_Allwheel_Lever', bend([q + Vector((0, 0, .03)), q + Vector((0, .02, .08)), q + Vector((-.01, .13, .13))], .03), .007, BLACK); lathe('In_Allwheel_Knob', [(.017 * math.sin(math.pi * i / 8) + .0005, -.017 * math.cos(math.pi * i / 8)) for i in range(9)], q + Vector((-.01, .135, .135)), BLACK, 16, 'z')
q = Vector((-.145, .86, 1.322)); boot('In_Handbrake_Boot', q, .030); tube('In_Handbrake', [q + Vector((0, 0, .02)), q + Vector((0, .115, .073))], .008, BLACK); tube('In_Handbrake_Grip', [q + Vector((0, .110, .070)), q + Vector((0, .225, .125))], .014, RED, res=2)      # under the hand
tube('In_Hoop', bend([(.125, 1.06, 1.36), (.125, 1.20, 1.36), (.125, 1.20, 1.58), (.125, 1.06, 1.58)], .05), .012, BLACK)
# ---- driver's seat: pleated vinyl on a black base with two wheels, pedestal with an opening [244, 246]
B0 = CB + W
def cushion(name, a, b, pleats=()):
    prof = [(SY - .22, SZ - .115), (SY - .22, SZ - .040), (SY - .02, SZ - .045), (SY + .14, SZ - .018), (SY + .235, SZ - .012), (SY + .262, SZ - .045), (SY + .255, SZ - .130)]
    soft(prism(name, prof, 'x', a, b, SEAT, .03), .026, 4)


cushion('In_Seat_Driver', SX - .245, SX + .245); cushion('In_Seat_Bench', .14, .930)
BACK = [(SZ - .055, B0 + .190, B0 + .060), (SZ + .10, B0 + .165, B0 + .040), (SZ + .33, B0 + .125, B0 + .020), (SZ + .52, B0 + .108, B0 + .012), (SZ + .66, B0 + .100, B0 + .012), (SZ + .70, B0 + .085, B0 + .020)]
def back(name, x, w):
    k = len(BACK); soft(loft(name, x, [(z, w - (.0, .0, .0, .012, .045, .075)[i], a, b) for i, (z, a, b) in enumerate(BACK)], SEAT), .024, 4)


back('In_Back_Driver', SX, .240)
for i, x in enumerate((-.150, -.090, -.030, .030, .090, .150)): tube(f'In_Back_Seam_{i}', [(SX + x, a + .0005, z) for z, a, b in BACK[1:5]], .0035, SEAT, res=1)
soft(loft('In_Back_Bench', .535, [(z, .390, a, b) for z, a, b in BACK[:4]], SEAT), .024, 4)
box('In_Seat_Base', (SX - .215, SX + .215), (SY - .20, SY + .215), (SZ - .205, SZ - .118), BLACK, .008); boxes('In_Seat_Feet', [((SX + s * .19 - .012, SX + s * .19 + .012), (SY - .19 + k, SY - .19 + k + .05), (FLOOR, SZ - .20)) for s in (-1, 1) for k in (0, .32)] + [((SX + s * .19 - .012, SX + s * .19 + .012), (SY - .19, SY + .18), (FLOOR, FLOOR + .035)) for s in (-1, 1)], BLACK, .3)
for i, y in enumerate((SY - .13, SY + .15)): lathe(f'In_Seat_Wheel_{i}', [(.012, .0), (.026, -.004), (.030, -.012), (.030, -.026), (.022, -.032)], (SX - .215, y, SZ - .160), BLACK, 18, 'x')
prism('In_Seat_Arm', fillet([(SY - .25, SZ - .11), (SY - .10, SZ - .11), (SY - .17, SZ + .0), (SY - .27, SZ + .05)], .015), 'x', SX - .262, SX - .250, BLACK, .003); lathe('In_Seat_Arm_Knob', [(.020, 0), (.020, -.018), (.014, -.022)], (SX - .262, SY - .19, SZ - .055), BLACK, 14, 'x')
# co-driver's bench: tubular frame on a stowage box [222, 230]
tube('In_Bench_Frame', bend([(.155, SY - .20, SZ - .135), (.155, SY + .235, SZ - .135), (.915, SY + .235, SZ - .135), (.915, SY - .20, SZ - .135)], .05), .014, BLACK); [tube(f'In_Bench_Leg_{i}', [(x, SY + .20, SZ - .14), (x, SY + .17, FLOOR + .01)], .012, BLACK, res=1) for i, x in enumerate((.17, .90))]
box('In_Bench_Box', (.17, .90), (SY - .30, SY + .10), (FLOOR, SZ - .16), BLACK, .008); box('In_Bench_Strap', (.52, .56), (SY + .097, SY + .103), (FLOOR + .01, SZ - .16), PACK, 0)
# ---- rear wall: pack, locker, belts, rail [246, 252, 254]
soft(loft('In_Pack', -.09, [(1.60, .120, B0 + .150, B0 + .01), (1.70, .145, B0 + .185, B0 + .01), (1.88, .135, B0 + .165, B0 + .01), (1.93, .110, B0 + .120, B0 + .02)], PACK), .030, 3); soft(loft('In_Pack_Flap', -.09, [(1.80, .130, B0 + .195, B0 + .15), (1.92, .140, B0 + .180, B0 + .02), (1.955, .110, B0 + .115, B0 + .02)], PACK), .018, 3); soft(loft('In_Pack_Pocket', -.09, [(1.64, .080, B0 + .215, B0 + .15), (1.75, .085, B0 + .225, B0 + .15), (1.78, .075, B0 + .205, B0 + .15)], PACK), .014, 2)
for i, x in enumerate((-.15, -.03)): ribbon(f'In_Pack_Strap_{i}', [(x, B0 + .030, 1.962), (x, B0 + .118, 1.962), (x, B0 + .190, 1.925), (x, B0 + .204, 1.80), (x, B0 + .190, 1.67), (x, B0 + .155, 1.605)], .022, (1, 0, 0), LINING)
box('In_Wall_Shelf', (-.235, .06), (B0, B0 + .17), (1.565, 1.585), GREEN, .004); boxes('In_Wall_Shelf_Arm', [((x, x + .012), (B0, B0 + .15), (1.33, 1.57)) for x in (-.225, .04)], GREEN, .3); [boxes(n, [((-a, a), (B0 - .002, B0 + .010), (z, z + .035))], GREEN, .5) for n, a, z in (('In_Wall_Rib', .92, 1.90), ('In_Wall_Rib_Top', .84, 2.44))]; tube('In_Rear_Trim', [(x, B0 + .002, z) for x, z in rect((-.335, .335), (1.965, 2.415), .07)], .010, BLACK, True, 1)
for n, s in (('L', -1), ('R', 1)):
    x = lambda z, d=.02, s=s: s * (sx(z) - W - d); ribbon('In_Belt_' + n, [(x(2.30), B0 + .055, 2.30), (x(2.02, .025), B0 + .050, 2.02), (x(1.55, .035), B0 + .070, 1.55), (x(1.40, .040), B0 + .075, 1.36)], .045, (0, 1, 0), BLACK); box('In_Belt_Reel_' + n, (x(1.35, .0), x(1.35, .055)), (B0 + .035, B0 + .115), (1.23, 1.36), BLACK, .010); box('In_Belt_Guide_' + n, (x(2.31, .0), x(2.31, .028)), (B0 + .025, B0 + .085), (2.285, 2.335), BLACK, .008)
box('In_Belt_Buckle_L', (SX + .255, SX + .278), (SY - .18, SY - .12), (SZ - .10, SZ + .035), BLACK, .006); box('In_Belt_Buckle_R', (.20, .225), (SY - .19, SY - .14), (SZ - .05, SZ + .035), BLACK, .006)
# ---- roof: headlining, visors, lamp (estimate: no photo shows the roof)
q = [(CB + W + .01, 2.612), (WS(2.60) - .075, 2.612), (WS(2.60) - .075, 2.622), (CB + W + .01, 2.622)]; prism('In_Headlining', q, 'x', -.70, .70, HEADLINE, .004)
for i, (a, b) in enumerate(((-.74, -.16), (.16, .74))): o = box(f'In_Visor_{i}', (a, b), (-.150, 0), (-.007, .007), PAD, .006); o.matrix_world = Matrix.Translation((0, WS(2.58) - .050, 2.592)) @ Matrix.Rotation(math.radians(6), 4, 'X'); tube(f'In_Visor_Rod_{i}', [(a + .02, WS(2.58) - .046, 2.594), (b - .02, WS(2.58) - .046, 2.594)], .005, CHROME, res=0)
box('In_Roof_Lamp', (-.065, .065), (.98, 1.06), (2.588, 2.614), BLACK, .005); box('In_Roof_Lamp_Glass', (-.052, .052), (.990, 1.050), (2.580, 2.592), LAMP, .004)
tube('In_Screen_Trim', [(x, WS(z) - .034, z) for x, z in SCREEN], .010, BLACK, True, 1)
# ---- doors: dark red board, crank, latch, vents, pocket [244, 248]
for s, n in ((-1, 'L'), (1, 'R')):
    X = lambda z, d=0., s=s: s * (sx(z) - W - d); LIN = fillet([(.705, 1.515), (1.58, 1.515), (1.58, 1.700), (1.50, 1.815), (.705, 1.815)], [.02, .03, .05, .05, .02])
    tube(f'In_Door_Seal_{n}', on(s, DOOR, -.032), .013, BLACK, True, 1)      # rubber around the opening, closes the gap
    box(f'In_Sill_{n}', (s * .915, s * .9945), (.62, 1.13), (1.09, 1.165), GREEN, .004)      # closes the floor below the door
    pane(f'Door_In_Lining_{n}', s, LIN, W - .001, LINING); studs(f'Door_In_Screws_{n}', [((X(z, .004), y, z), (-s, 0, 0)) for y, z in ((.735, 1.545), (1.15, 1.540), (1.55, 1.545), (.735, 1.785), (1.10, 1.79), (1.47, 1.785), (1.55, 1.68))], .009, .004, BLACK, 10, .11)
    c = (X(1.72, .004), 1.20, 1.72); lathe(f'Door_In_Crank_Base_{n}', [(.030, 0), (.028, -s * .014), (.018, -s * .018)], c, BLACK, 20); o = prism(f'Door_In_Crank_{n}', fillet([(1.185, 1.735), (1.215, 1.735), (1.260, 1.605), (1.238, 1.598)], .012), 'x', X(1.72, .018), X(1.72, .030), BLACK, .004); lathe(f'Door_In_Crank_Knob_{n}', [(.010, 0), (.016, -s * .010), (.017, -s * .030), (.010, -s * .036)], (X(1.72, .028), 1.246, 1.614), BLACK, 16)
    box(f'Door_In_Latch_{n}', (X(1.66, .003), X(1.66, .014)), (.735, .800), (1.635, 1.695), DARK, .005); box(f'Door_In_Latch_Lever_{n}', (X(1.66, .016), X(1.66, .028)), (.755, .885), (1.655, 1.675), CHROME, .004); tube(f'Door_In_Pull_{n}', bend([(X(1.58, .0), .90, 1.575), (X(1.58, .045), .905, 1.575), (X(1.58, .045), 1.065, 1.575), (X(1.58, .0), 1.07, 1.575)], .02), .009, BLACK, res=1)
    x0 = s * (1.040 - W); q = []
    for y in (1.050, 1.155):
        plate(f'Door_In_Vent_{int(y * 100)}_{n}', rect((0, .080), (0, .080), .012), 0, .007, GREEN, Matrix(((0, 0, -s, x0), (1, 0, 0, y), (0, 1, 0, 1.365), (0, 0, 0, 1)))); q += [((x0 - s * .006, x0 - s * .0085), (y + .012, y + .036), (z, z + .025)) for z in (1.377, 1.408)] + [((x0 - s * .006, x0 - s * .0085), (y + .044, y + .068), (z, z + .025)) for z in (1.377, 1.408)]
    boxes(f'Door_In_Vent_Holes_{n}', q, BLACK, .11)
    prism(f'Door_In_Pocket_{n}', rect((.690, .960), (1.215, 1.395), .02), 'x', x0, x0 - s * .050, GREEN, .008); box(f'Door_In_Pocket_Edge_{n}', (x0 - s * .004, x0 - s * .056), (.685, .965), (1.385, 1.412), LINING, .006); box(f'Door_In_Pocket_Mouth_{n}', (x0 - s * .008, x0 - s * .046), (.70, .95), (1.4125, 1.4135), BLACK, 0)
