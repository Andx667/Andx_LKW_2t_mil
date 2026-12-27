"""Roof and rear wall of the cab as parts of their own, so that ambulance, flatbed and MG3 truck share the rest of the cab. Run by build_unimog.py with its variables, after cab_interior.py.
Seams: under the gutter and the seal of the windscreen (SEAM), behind the frame of the pressed panel in the rear wall. Parts: cab_rear (one small window), cab_rear_two (two windows, flatbed), cab_roof (closed), cab_roof_mg3 (hatch, hood, frame for the ring, stand of the gunner).
Sizes from measure_roof.py, details from refs/ulrich_flatbed, numbers in brackets. Estimates: hatch (only its edge shows through the windows [555, 637]), inside of the hood, stand."""
SEAM = 2.562; HX, HY, HR = .42, .87, .335      # middle of the hatch and of the ring, radius of the opening
RINGZ = 2.80      # height of the ring
old = names()
bpy.context.view_layer.objects.active = cab; bpy.ops.object.modifier_apply(modifier='Bevel')
def copy(o, name): q = o.copy(); q.data = o.data.copy(); q.name = name; col.objects.link(q); return q
def half(o, up): cut(o, box('t', (-2, 2), (-1, 4), (SEAM, 4) if up else (0, SEAM), bevel=0), 'INTERSECT')
roof = copy(cab, 'Cab_Roof'); half(roof, True); half(cab, False); LOW = 1.945; PANEL = [(-.77, LOW), (.77, LOW), (.77, SEAM + .01), (-.77, SEAM + .01)]; cut(cab, prism('t', PANEL, 'y', CB - .1, CB + W + .06), 'DIFFERENCE')
hole = lambda o, r=HR: cut(o, lathe('t', [(r, 2.3), (r, 3.0)], (HX, HY, 0), GREEN, 48, 'z'), 'DIFFERENCE')
roof_o = copy(roof, 'Cab_Roof_Open'); hole(roof_o); lining = bpy.data.objects['In_Headlining']; bpy.context.view_layer.objects.active = lining
for q in list(lining.modifiers): bpy.ops.object.modifier_apply(modifier=q.name)
lining_o = copy(lining, 'In_Headlining_Open'); hole(lining_o, HR + .012); lining['part'] = roof['part'] = 'cab_roof'; lining_o['part'] = roof_o['part'] = 'cab_roof_mg3'


def rear(tag, windows, p):
    """pressed panel with its frame, bolts and bead [541, 555, 637]"""
    old = names(); o = prism('Cab_Rear' + tag, rect((-.7695, .7695), (LOW + .0005, SEAM - .0005), .004), 'y', CB, CB + W, GREEN)
    for w in windows: cut(o, prism('t', w, 'y', CB - .1, CB + .2), 'DIFFERENCE')
    q = o.modifiers.new('Bevel', 'BEVEL'); q.width = .004; q.segments = 2; q.limit_method = 'ANGLE'
    tube(f'Cab_Rear{tag}_Frame', [(x, CB, z) for x, z in rect((-.765, .765), (2.090 if len(windows) > 1 else LOW + .012, SEAM - .008), .035)], .009, GREEN, True, 2)
    if len(windows) > 1: tube(f'Cab_Rear{tag}_Bead', [(x, CB + .001, z) for x, z in rect((-.735, .735), (2.115, 2.142), .013)], .0055, GREEN, True, 1)
    studs(f'Cab_Rear{tag}_Bolts', [((x, CB, z), (0, -1, 0)) for x, z in [(s * .748, z) for s in (-1, 1) for z in ((2.165, 2.355, 2.535) if len(windows) > 1 else (1.975, 2.25, 2.535))] + ([(0, 2.535), (0, 2.170)] if len(windows) > 1 else [(s * .40, z) for s in (-1, 1) for z in (1.975, 2.535)])], .009, .006, GREEN)
    for i, w in enumerate(windows):
        prism(f'Cab_Rear{tag}_Glass_{i}', w, 'y', CB + .015, CB + .020, GLASS); tube(f'Cab_Rear{tag}_Seal_{i}', [(x, CB, z) for x, z in w], .011, BLACK, True, 1); tube(f'In_Rear{tag}_Trim_{i}', [(x, CB + W + .002, z) for x, z in w], .010, BLACK, True, 1)
    tube(f'In_Rear{tag}_Edge', [(x, CB + W, z) for x, z in rect((-.77, .77), (LOW, SEAM), .01)], .006, GREEN, True, 1); tube(f'Cab_Rear{tag}_Joint', [(-.77, CB, LOW), (.77, CB, LOW)], .004, GREEN, res=0)
    part(p, old)


for n in ('Rear_Glass', 'Rear_Seal', 'In_Rear_Trim'): bpy.data.objects.remove(bpy.data.objects[n])
bpy.data.objects['In_Wall_Rib_Top']['part'] = 'cab_rear'; rear('', [REAR], 'cab_rear'); rear('_Two', [rect((s * .39 - .34, s * .39 + .34), (2.183, 2.526), .045) for s in (-1, 1)], 'cab_rear_two')
# ---- hatch: rim with its rubber, inside a ring around the opening
since = names()
lathe('Hatch_Rim', [(HR - .004, 2.590), (HR + .026, 2.590), (HR + .026, 2.688), (HR + .020, 2.694), (HR - .004, 2.694), (HR - .004, 2.590)], (HX, HY, 0), GREEN, 48, 'z', False); lathe('Hatch_Rubber', [(HR - .012, 2.684), (HR - .012, 2.700), (HR - .004, 2.707), (HR + .012, 2.707), (HR + .016, 2.690)], (HX, HY, 0), BLACK, 48, 'z', False)
lathe('In_Hatch_Ring', [(HR - .006, 2.700), (HR - .006, 2.594), (HR + .004, 2.588), (HR + .034, 2.588), (HR + .040, 2.596), (HR + .040, 2.612)], (HX, HY, 0), GREEN, 48, 'z', False); lathe('In_Hatch_Rubber', [(HR - .006, 2.612), (HR - .014, 2.604), (HR - .014, 2.592), (HR - .004, 2.586)], (HX, HY, 0), BLACK, 40, 'z', False)
# lid swivelled under the frame to the left, black pad below [193, 197]
LX, LY, LZ = -.375, .83, 2.688; lathe('Hatch_Lid', [(.350, .004), (.372, .004), (.378, .010), (.378, .026), (.368, .036), (.20, .046), (.001, .048)], (LX, LY, LZ), GREEN, 48, 'z', False); lathe('Hatch_Lid_Pad', [(.001, .002), (.32, .002), (.346, .006), (.352, .012)], (LX, LY, LZ), PAD, 40, 'z', False)
box('Hatch_Lid_Arm', (LX + .30, .10), (HY + .34, HY + .39), (2.690, 2.716), GREEN, .006); lathe('Hatch_Lid_Pivot', [(.022, 2.62), (.022, 2.728), (.016, 2.734), (.001, 2.734)], (.085, HY + .365, 0), DARK, 16, 'z', False)
# ---- hood: closed at the front and on the right, open on the left and under the ring [133, 137, 139, 189, 191]
OUTER = fillet([(.475, 2.596), (1.512, 2.596), (1.432, 2.778), (.530, 2.778)], [0, 0, .075, .150], 8); inner = lambda d: fillet([(.475 + d, 2.4), (1.512 - d + .06, 2.4), (1.432 - d, 2.778 - d), (.530 + d, 2.778 - d)], [0, 0, .072, .147], 8); HL, HRR = -.055, .815
def shell(name, y, d=0):
    o = prism(name, OUTER, 'x', HL - .3, HRR + d); q = o.modifiers.new('B', 'BEVEL'); q.width = .028; q.segments = 5; q.limit_method = 'ANGLE'; q.angle_limit = math.radians(60); bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='B')
    cut(o, prism('t', inner(.004), 'x', HL - .5, HRR + d - .004), 'DIFFERENCE'); cut(o, box('t', (HL, 1), y, (2.4, 3), bevel=0), 'INTERSECT'); cut(o, box('t', (-1, HRR - .045), (.40, 1.345), (2.70, 3), bevel=0), 'DIFFERENCE'); cut(o, box('t', (-1, HRR - .03), (.40, .60), (2.5, 3), bevel=0), 'DIFFERENCE')
    for p in o.data.polygons: p.use_smooth = True
    o.data.set_sharp_from_angle(angle=math.radians(30)); return o


shell('Hood_Front', (.700, 2)); shell('Hood_Rear', (.30, .745), .0035)      # the rear piece laps over the front one
studs('Hood_Bolts', [((HRR + .003, .722, z), (1, 0, 0)) for z in (2.645, 2.722)] + [((x, 1.507 - (z - 2.596) * .44 + .003, z), (0, .91, .41)) for x, z in ((.585, 2.655), (.47, 2.655), (-.012, 2.650))], .008, .005, DARK)
tube('Hood_Edge', bend([(HL + .003, y - .004, z - .003) for y, z in OUTER[1:12]] + [(HL + .003, 1.345, 2.773)], .001), .0045, GREEN, res=1)
# frame: two bent tubes that carry the ring, with cross tubes; brackets on the roof [191, 193, 197]
for n, x in (('L', HL + .012), ('R', .775)):
    tube(f'Frame_Tube_{n}', bend([(x, 1.462, 2.610), (x, 1.385, 2.752), (x, .545, 2.752), (x, .520, 2.625)], .055, 7), .0155, GREEN, res=2)
    if n == 'L': boxes('Frame_Foot_L', [((x - .03, x + .03), (.49, .55), (2.655, 2.672))], GREEN, .3)
for i, y in enumerate((1.300, .515)): tube(f'Frame_Cross_{i}', [(HL + .012, y, 2.742), (.775, y, 2.742)], .0125, GREEN, res=2)
tube('Frame_Brace', bend([(HL + .012, 1.33, 2.735), (HL + .012, 1.24, 2.690), (HL + .012, .70, 2.690)], .03), .008, GREEN, res=1)
q = []; b = []
for x, s in ((HL + .012, -1), (.775, 1)):
    for y in (HY - .16, HY + .16): q += [((x - .021, x + .021), (y - .020, y + .020), (2.728, 2.793))]; b += [((x, y, 2.728), (0, 0, -1)), ((x, y, 2.794), (0, 0, 1))]
boxes('Frame_Clamps', q, GREEN, .3); studs('Frame_Clamp_Bolts', b, .009, .012, DARK)
# ---- edge protector for the canvas: bent sheet across the rear edge with flared ends, on brackets and a tube down each corner [133, 189, 197, 555]
RY_, RZ_ = .412, 2.735; v = []; f = []; PR = [(-.875, .062), (-.860, .064), (-.80, .060), (-.74, .050), (-.70, .046), (.70, .046), (.74, .050), (.80, .060), (.860, .064), (.875, .062)]; K = 11
for d in (0, .003):
    for x, r in PR:
        for k in range(K): a = math.radians(-20 + 215 * k / (K - 1)); v.append((x, RY_ - (r - d) * math.cos(a), RZ_ + (r - d) * math.sin(a) - (.010 if abs(x) > .85 else 0)))
m = len(PR) * K
for i in range(len(PR) - 1):
    for k in range(K - 1): c = i * K + k; f += [(c, c + 1, c + K + 1, c + K), (m + c, m + c + K, m + c + K + 1, m + c + 1)]
rim = [k for k in range(K)] + [i * K + K - 1 for i in range(1, len(PR))] + [(len(PR) - 1) * K + k for k in range(K - 2, -1, -1)] + [i * K for i in range(len(PR) - 2, 0, -1)]; f += [(a, b_, m + b_, m + a) for a, b_ in zip(rim, rim[1:] + rim[:1])]
o = mesh('Edge_Protector', v, f, GREEN)
for p in o.data.polygons: p.use_smooth = True
o.data.set_sharp_from_angle(angle=math.radians(40))
tube('Edge_Protector_Rod', [(-.80, RY_ + .012, RZ_ - .012), (.80, RY_ + .012, RZ_ - .012)], .011, GREEN, res=1)
for i, x in enumerate((-.70, .70)):      # straps lying on the bend
    v = [(x + e, RY_ - r * math.cos(a), RZ_ + r * math.sin(a)) for r in (.0455, .0490) for a in (math.radians(40 + 10 * k) for k in range(11)) for e in (-.011, .011)]; mesh(f'Edge_Protector_Band_{i}', v, [(2 * k + j, 2 * k + 1 + j, 2 * k + 3 + j, 2 * k + 2 + j) for j in (0, 22) for k in range(10)] + [(2 * k + j, 2 * k + 2 + j, 2 * k + 24 + j, 2 * k + 22 + j) for j in (0, 1) for k in range(10)] + [(0, 1, 23, 22), (20, 21, 43, 42)], GREEN)
for i, x in enumerate((-.62, .02, .66)): prism(f'Edge_Protector_Bracket_{i}', fillet([(.390, 2.735), (.440, 2.735), (.500, 2.680), (.500, 2.640), (.425, 2.640), (.390, 2.700)], .008), 'x', x - .035, x + .035, GREEN, .003)
for n, s in (('L', -1), ('R', 1)): tube(f'Edge_Protector_Tube_{n}', bend([(s * .80, RY_ + .012, RZ_ - .012), (s * .872, RY_ - .010, RZ_ - .035), (s * .895, CB - .016, 2.62), (s * .925, CB - .014, 2.33)], .05), .011, GREEN, res=2); boxes(f'Edge_Protector_Clip_{n}', [((s * (sx(z) + .0) - .022, s * (sx(z) + .0) + .022), (CB - .030, CB), (z - .010, z + .010)) for z in (2.52, 2.36)], GREEN, .1)
# ---- stand of the gunner over the seat of the co-driver (estimate)
STAND = RINGZ - 1.05; plate_ = lathe('In_Stand', [(.001, -.012), (.262, -.012), (.270, -.004), (.270, .004), (.262, 0), (.001, 0)], (HX + .02, HY, STAND), DARK, 36, 'z', False); boxes('In_Stand_Grip', [((HX + .02 - w, HX + .02 + w), (HY + y - .005, HY + y + .005), (STAND, STAND + .004)) for y in [-.20 + .04 * k for k in range(11)] for w in [math.sqrt(.25 ** 2 - y * y)]], DARK, .2)
for i, x in enumerate((.225, .655)): tube(f'In_Stand_Leg_{i}', bend([(x, 1.135, FLOOR + .004), (x, 1.135, STAND - .022), (x, .672, STAND - .022), (x, .672, SZ - .035)], .035), .0125, GREEN, res=2); boxes(f'In_Stand_Foot_{i}', [((x - .028, x + .028), (1.105, 1.165), (FLOOR, FLOOR + .008)), ((x - .035, x + .035), (.640, .705), (SZ - .045, SZ - .034))], GREEN, .2)
tube('In_Stand_Cross', [(.225, 1.135, 1.44), (.655, 1.135, 1.44)], .010, GREEN, res=1)
part('cab_roof_mg3', since)
