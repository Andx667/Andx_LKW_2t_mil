"""Builds the Unimog U1300L: frame, axles, wheels, cab. Sizes come from measure.py (five photos solved together), details from refs/ulrich_krkw, numbers in brackets.
Metres, +Y forward, +X the truck's right, ground Z 0, origin midway between the axles.
Property 'part' = which model an object goes to: truck (default), wheel, krkw and its moving parts krkw_... Names: Door_..._L/R moves with the door, Steering_... with the wheel.
Run: blender -b --factory-startup -P build_unimog.py [-- fast]   -> unimog.blend, renders/*.png"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from shapes import *
FAST = 'fast' in sys.argv
AXLE, TX, WR = 1.625, .93, .51      # half the wheelbase, half the track, loaded radius (12.5 R 20)
F = AXLE


def part(p, since):
    for o in col.objects:
        if o.name not in since: o['part'] = p


def names(): return {o.name for o in col.objects}


def sweep(name, path, section, m=GREEN, caps=True):
    """section (x, out) along a path in the plane y, z; out points to the left of the walking direction"""
    P = [Vector(p) for p in path]; v = []; k = len(section)
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); n = Vector((-t.y, t.x))
        for x, d in section: q = p + n * d; v.append((x, q.x, q.y))
    f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(len(P) - 1) for j in range(k)]
    if caps: f += [tuple(range(k)), tuple(range(len(v) - k, len(v)))]
    o = mesh(name, v, f, m)
    for p in o.data.polygons: p.use_smooth = len(p.vertices) == 4
    o.data.set_sharp_from_angle(angle=math.radians(35)); return o


def spline(pts, n=5):
    P = [Vector(p) for p in pts]; P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; out = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        out += [.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for t in (i / n for i in range(n))]
    return out + [P[-2]]


# ---- wheels: 12.5 R 20, 1.06 m across, 0.32 m wide [d4 416, 372]
def tread(name, c, s, N=30):
    """block pattern of 388 and 416: three staggered rows of rounded blocks and open shoulders"""
    v, f = [], []; step = 2 * math.pi / N
    MID = [(-.026, .08), (.012, .02), (.030, .22), (.026, .62), (-.010, .72), (-.030, .52)]; ROW = [(.042, .12), (.066, .02), (.098, .10), (.102, .52), (.080, .70), (.046, .60)]; SHO = [(.112, .08), (.140, .02), (.163, .06), (.163, .60), (.140, .64), (.112, .56)]
    for i in range(N):
        for side in (-1, 1):
            for row, off, top in ((MID, 0, .530), (ROW, .45, .529), (SHO, .02, .524)):
                if row is MID and side > 0: continue
                k = len(v); n = len(row)
                for low in (0, 1):
                    for h, q in row:
                        a = (i + q + off + (.35 if side > 0 else 0)) * step; r = (.482 if h > .15 else .500) if low else top - (.012 if h > .15 else 0)
                        v.append(Vector(c) + Vector((side * h * s, r * math.cos(a), r * math.sin(a))))
                f += [tuple(range(k, k + n))] + [(k + j, k + (j + 1) % n, k + n + (j + 1) % n, k + n + j) for j in range(n)]
    return mesh(name, v, f, BLACK)


def wheel(n, x, y, z, s, spare=False):
    c = (x, y, z); t = [(.258, -.125), (.285, -.150), (.34, -.163), (.41, -.166), (.475, -.160), (.500, -.142), (.503, -.07)]; t = t + [(r, -h) for r, h in reversed(t)]
    out = [lathe('Tyre_' + n, [(r, h * s) for r, h in t + t[:1]], c, BLACK, 52, caps=False), tread('Tread_' + n, c, s)]
    rim = lathe('Rim_' + n, [(r, h * s) for r, h in ((.255, -.13), (.285, -.137), (.285, -.150), (.262, -.143), (.240, -.09), (.232, .02), (.236, .055), (.215, .030), (.185, .024), (.160, .040), (.145, .062), (.075, .066), (.075, .058), (.150, .050), (.230, .015), (.242, .09), (.262, .143), (.287, .153), (.287, .138), (.255, .13))], c, GREEN, 52, caps=False); rim['size'] = 2; out.append(rim)
    ring = lambda r, k, h, e=0: [((x + h * s, y + r * math.cos(2 * math.pi * (i + e) / k), z + r * math.sin(2 * math.pi * (i + e) / k)), (s, 0, 0)) for i in range(k)]
    if not spare:
        out.append(lathe('Hub_' + n, [(r, h * s) for r, h in ((.12, -.12), (.12, .055), (.074, .060), (.070, .098), (.062, .108), (.030, .110), (.026, .118), (.01, .118))], c, GREEN, 32))
        out += [studs('Hub_Nuts_' + n, ring(.1025, 6, .064), .017, .024), studs('Hub_Studs_' + n, ring(.1025, 6, .086), .009, .014), studs('Hub_Bolts_' + n, ring(.050, 8, .107, .5), .006, .007, GREEN)]
    out.append(tube('Valve_' + n, [(x + .06 * s, y + .19, z), (x + .10 * s, y + .205, z)], .005, BLACK, res=0)); small(out[-1], .03); return out


for i, y in enumerate((AXLE, -AXLE)):
    for s, n in ((-1, 'L'), (1, 'R')):
        old = names(); wheel(f'{n}{i + 1}', s * TX, y, WR, s); part('wheel', old)
        q = 1 if i else -1; AZ = WR + .105      # portal axle: the tube lies above the middle of the wheel
        prism(f'Portal_{n}{i + 1}', fillet([(y - .12, WR - .13), (y + .12, WR - .13), (y + .10, AZ + .13), (y - .10, AZ + .13)], .07), 'x', s * .70, s * .80, DARK, .01)
        lathe(f'Brake_Disc_{n}{i + 1}', [(.09, s * .775), (.20, s * .785), (.20, s * .80), (.09, s * .81)], (0, y, WR), DARK, 32); box(f'Caliper_{n}{i + 1}', (s * .76, s * .84), (y - .07, y + .07), (WR + .13, WR + .23), DARK)
        SX = s * .52; coil(f'Spring_{n}{i + 1}', (SX, y, 0), .082, (AZ + .09, 1.02), 6, .015); lathe(f'Spring_Seat_{n}{i + 1}', [(.10, AZ + .06), (.10, AZ + .09)], (SX, y, 0), DARK, 20, 'z')
        prism(f'Spring_Top_{n}{i + 1}', [(y - .11, .90), (y + .11, .90), (y + .11, 1.05), (y - .11, 1.05)], 'x', s * .40, s * .62, DARK, .01)
        d = -q if i == 0 else q; a, b = Vector((s * .64, y + d * .13, AZ - .02)), Vector((s * .50, y + d * .30, 1.03)); w = a.lerp(b, .55)
        tube(f'Damper_{n}{i + 1}', [a, w], .036, DARK); tube(f'Damper_Rod_{n}{i + 1}', [w, b], .024, DARK); lathe(f'Damper_Eye_{n}{i + 1}', [(.04, -.04), (.04, .04)], a, DARK, 14)
        tube(f'Brace_{n}{i + 1}', [(s * .60, y + q * .06, AZ - .05), (s * .07, y + q * .92, AZ + .11)], .030, DARK)      # struts from the axle to the torque tube [420]
    lathe(f'Axle_{i + 1}', [(.075, -.72), (.075, -.62), (.066, -.58), (.070, -.24), (.13, -.13), (.165, -.04), (.165, .06), (.13, .15), (.070, .26), (.066, .58), (.075, .62), (.075, .72)], (0, y, AZ), DARK, 24)
    lathe(f'Diff_{i + 1}', [(.05, -.20), (.10, -.18), (.150, -.10), (.150, .10), (.10, .18), (.05, .20)], (0, y, AZ), DARK, 20, 'y'); studs(f'Diff_Bolts_{i + 1}', [((.120 * math.cos(a), y - q * .165, AZ + .120 * math.sin(a)), (0, -q, 0)) for a in (k * math.pi / 5 for k in range(10))], .010, .03)
    e = .30 if i == 0 else -.42; lathe(f'Torque_Tube_{i + 1}', [(.10, y + q * .16), (.062, y + q * .32), (.062, e + -q * .20), (.095, e - q * .16), (.095, e)], (0, 0, AZ + .07), DARK, 20, 'y')
    tube(f'Track_Rod_{i + 1}', [(-.62, y - q * .22, WR + .04), (-.52, y - q * .27, WR + .07), (.52, y - q * .27, WR + .07), (.62, y - q * .22, WR + .04)] if i == 0 else [(-.55, y + .20, AZ + .02), (.40, y + .22, AZ + .27)], .021, DARK)
    if i == 0: tube('Drag_Link', [(-.62, y + .20, AZ + .05), (.36, y + .33, AZ + .12)], .021, DARK); tube('Panhard_1', [(.58, y + .12, AZ + .04), (-.38, y + .22, AZ + .19)], .024, DARK)
    b = y - q * .36; tube(f'Stabiliser_{i + 1}', bend([(-.60, y - q * .10, AZ + .02), (-.60, b, AZ + .14), (-.40, b - q * .04, AZ + .20), (.40, b - q * .04, AZ + .20), (.60, b, AZ + .14), (.60, y - q * .10, AZ + .02)], .06), .020, DARK)
# ---- frame and drive
FY, FZ = (-2.80, 2.42), (.86, 1.02)
for s in (-1, 1):
    box(f'Frame_{s}', (s * .40, s * .41), FY, FZ, DARK, 0); boxes(f'Frame_Flanges_{s}', [((s * .33, s * .40), FY, z) for z in ((FZ[0], FZ[0] + .01), (FZ[1] - .01, FZ[1]))], DARK)
    studs(f'Frame_Bolts_{s}', [((s * .41, y, z), (s, 0, 0)) for y in [k * .39 - 2.6 for k in range(13)] for z in (.90, .98)], .012, .011)
for i, y in enumerate((-2.05, -1.15, -.55, .85, 2.30)): lathe(f'Cross_{i}', [(.055, -.40), (.055, .40)], (0, y, .94), DARK, 16)
box('Engine', (-.27, .27), (1.15, 2.10), (.80, 1.09), DARK, .04); prism('Oil_Pan', [(1.10, .82), (1.16, .70), (1.42, .70), (1.48, .78), (2.05, .80), (2.05, .84)], 'x', -.17, .17, DARK, .02)
prism('Gearbox', [(1.12, 1.08), (1.12, .78), (.85, .66), (-.05, .62), (-.36, .66), (-.36, 1.02), (.2, 1.08)], 'x', -.22, .20, DARK, .025); boxes('Gearbox_Ribs', [((-.232, .212), (y, y + .012), (.70, 1.0)) for y in (-.25, -.13, -.01, .11, .23, .35, .47)], DARK, .3)
studs('Gearbox_Bolts', [((x, y, .636 + (.022 if y > .2 else 0)), (0, 0, -1)) for x in (-.18, .16) for y in (-.28, -.12, .04)], .011, .018)
prism('Radiator_Guard', [(2.44, .83), (2.44, .74), (2.28, .69), (1.98, .74), (1.98, .755), (2.27, .705), (2.425, .75), (2.425, .83)], 'x', -.33, .33, DARK, .004)
# exhaust on the left: pipe from the engine, silencer lying lengthwise, end turned outwards and down [070, 420]
tube('Exhaust_Pipe', bend([(-.30, 1.35, .98), (-.34, 1.12, .78), (-.36, .60, .62), (-.52, .10, .62), (-.62, -.12, .66)], .12), .035, DARK)
lathe('Silencer', [(.04, -.72), (.11, -.70), (.115, -.68), (.115, -.13), (.11, -.11), (.04, -.09)], (-.68, 0, .68), DARK, 28, 'y')
o = tube('Exhaust_End', bend([(-.70, -.56, .64), (-.88, -.56, .63), (-1.02, -.60, .60)], .06), .038, DARK); o.data.use_fill_caps = True; lathe('Exhaust_Hole', [(.001, 0), (.031, 0)], (-1.021, -.6005, .5996), BLACK, 16)
# tank and battery box on the right [398]
tank = prism('Tank', fillet([(.50, .66), (.86, .60), (1.02, .72), (1.02, .98), (.94, 1.055), (.50, 1.055)], [.03, .06, .05, .06, .05, .03]), 'y', -.66, .135, DARK, .018)
for i, y in enumerate((-.50, -.06)): o = prism(f'Tank_Band_{i}', fillet([(.49, .652), (.862, .590), (1.030, .715), (1.030, .985), (.944, 1.065), (.49, 1.065)], [.03, .06, .05, .06, .05, .03]), 'y', y - .022, y + .022, DARK); small(o, .5)
lathe('Tank_Neck', [(.050, .98), (.050, 1.035), (.058, 1.04), (.058, 1.075), (.050, 1.083), (.01, 1.083)], (.965, .045, 0), DARK, 24, 'z'); studs('Tank_Knurl', [((.965 + .058 * math.cos(a), .045 + .058 * math.sin(a), 1.057), (math.cos(a), math.sin(a), 0)) for a in (k * math.pi / 10 for k in range(20))], .006, .005)
box('Battery_Box', (.50, 1.0), (.165, .775), (.77, 1.04), GREEN, .012); box('Battery_Lid', (1.0, 1.030), (.155, .785), (.755, 1.058), GREEN, .012); boxes('Battery_Ribs', [((1.030, 1.036), (.20, .74), (z, z + .010)) for z in (.835, .885, .935)], GREEN, .1)
lathe('Battery_Lock_1', [(.022, 0), (.022, .012), (.012, .014)], (1.030, .205, 1.015), DARK, 14)['size'] = .06; lathe('Battery_Lock_2', [(.022, 0), (.022, .012), (.012, .014)], (1.030, .735, 1.015), DARK, 14)['size'] = .06
tube('Battery_Bracket', bend([(.95, .24, .765), (1.0, .27, .69), (1.0, .37, .63), (1.0, .56, .63), (1.0, .66, .69), (.95, .69, .765)], .05), .018, DARK); boxes('Battery_Rails', [((.40, .98), (y, y + .04), (.735, .77)) for y in (.24, .64)], DARK)
# ---- cab: side outline, cut by the front outline and the outline from above
CB = .41; WS = lambda z: 1.715 - (z - 1.905) * .305      # rear wall; plane of the windscreen
side = [(CB, 1.13), (1.02, 1.13), (1.14, 1.10), (2.47, 1.10)] + fillet([(2.505, 1.12), (2.455, 1.50), (2.36, 1.655), (1.76, 1.895), (WS(1.905), 1.905), (WS(2.665), 2.665), (1.36, 2.70), (.50, 2.68), (CB, 2.60)], [.015, .05, .06, .02, .01, .05, .06, .05, .05])
HALF = [(1.040, 1.0), (1.040, 1.40), (1.026, 1.80), (.990, 1.865), (.868, 2.545), (.80, 2.615), (.42, 2.660), (0, 2.672)]
def section(d):
    r = [(max(x - d, 0), z - (d if z > 2.55 else 0)) for x, z in HALF]; return r[:-1] + [r[-1]] + [(-x, z) for x, z in reversed(r[:-1])]


def sx(z):
    """half the width of the cab at a height"""
    for (a, b), (c, d) in zip(HALF, HALF[1:]):
        if b <= z <= d: return a + (c - a) * (z - b) / (d - b)
    return HALF[0][0]


plan = lambda y: 1.04 if y < 1.70 else 1.04 - (y - 1.70) * .125      # the bonnet gets narrower towards the front
cab = prism('Cab', side, 'x', -1.3, 1.3); cut(cab, prism('t', section(0), 'y', CB - .1, 2.7), 'INTERSECT')
cut(cab, prism('t', fillet([(-1.04, 0), (-1.04, 1.70), (-plan(2.6), 2.6), (plan(2.6), 2.6), (1.04, 1.70), (1.04, 0)], [0, .3, 0, 0, .3, 0]), 'z_', .9, 2.9), 'INTERSECT')
ARCH = [(AXLE + .02 + .775 * math.cos(math.pi * k / 24), WR + .02 + .775 * math.sin(math.pi * k / 24)) for k in range(25)]
for s in (-1, 1): cut(cab, prism('t', ARCH, 'x', s * .73, s * 1.4), 'DIFFERENCE'); t = prism('t', ARCH, 'x', s * .62, s * .74); cut(t, box('t2', (s * .5, s * .9), (0, 3), (1.145, 2), bevel=0), 'DIFFERENCE'); cut(cab, t, 'DIFFERENCE')      # lower in the footwell
cut(cab, box('t', (-.62, .62), (CB + .3, 2.40), (1.0, 1.125), bevel=0), 'DIFFERENCE')
W = .045; FLOOR, HUMP = 1.19, 1.36      # floor, top of the arches inside
room = prism('t', [(CB + W, FLOOR), (1.50, FLOOR), (1.68, 1.325), (1.84, 1.50), (1.93, 1.62), (1.96, 1.78), (WS(1.90) + .02, 1.86), (WS(1.90) - .02, 1.93), (WS(2.8) - .035, 2.8), (.57, 2.8), (CB + W, 2.54)], 'x', -1.3, 1.3); cut(room, prism('t2', section(W), 'y', 0, 3), 'INTERSECT')
cut(room, prism('t2', [(1.45, 1.0), (2.2, 1.0), (2.2, 1.87), (1.45, 1.87)], 'x', 1.0 - W, 1.4), 'DIFFERENCE')
for s in (-1, 1): cut(room, prism('t2', [(1.06, 1.0), (1.06, FLOOR), (1.34, HUMP), (2.2, HUMP), (2.2, 1.0)], 'x', s * .705, s * 1.4), 'DIFFERENCE')
cut(cab, room, 'DIFFERENCE')
SCREEN = fillet([(-.875, 1.955), (.875, 1.955), (.812, 2.545), (-.812, 2.545)], [.06, .06, .08, .08]); cut(cab, prism('t', SCREEN, 'y', 1.38, 2.1), 'DIFFERENCE')
REAR = rect((-.32, .32), (1.98, 2.40), .06)      # its window is cut in cab_variants.py
# doors: rear edge upright, lower edge along the wheel arch, front edge along the pillar [070]
arc = [(AXLE + .02 + .835 * math.cos(a), WR + .02 + .835 * math.sin(a)) for a in (math.pi * (.755 - k * .0275) for k in range(9))]
DOOR = [(.635, 1.145), *arc, (1.665, 1.40), (1.665, 1.90), (WS(2.50) - .085, 2.50), (.600, 2.50), (.632, 1.83)]; DOOR = fillet(DOOR, [.02] + [0] * len(arc) + [.02, .04, .07, .05, .3])
WIN = fillet([(.700, 1.885), (1.555, 1.885), (WS(2.44) - .135, 2.44), (.680, 2.44)], .055)
mid = Vector((1.13, 1.85)); shrink = lambda P, d: [tuple(mid + (Vector(p) - mid) * (1 - d / (Vector(p) - mid).length)) for p in P]
for s, n in ((-1, 'L'), (1, 'R')):
    d = cab.copy(); d.data = cab.data.copy(); d.name = 'Door_' + n; col.objects.link(d)
    cut(d, prism('t', shrink(DOOR, .005), 'x', s * .80, s * 1.5), 'INTERSECT'); cut(d, box('t', (s * .5, s * (1.040 - W)), (0, 3), (1.0, FLOOR + .3), bevel=0), 'DIFFERENCE'); cut(cab, prism('t', DOOR, 'x', s * .93, s * 1.5), 'DIFFERENCE')      # above the wheel arch, so no hole
    t = prism('t', DOOR, 'x', s * .80, s * 1.5); cut(t, box('t2', (s * .5, s * 1.5), (0, 3), (.9, HUMP + .30), bevel=0), 'DIFFERENCE'); cut(cab, t, 'DIFFERENCE')
    cut(d, prism('t', WIN, 'x', s * .7, s * 1.5), 'DIFFERENCE'); q = d.modifiers.new('Bevel', 'BEVEL'); q.width = .004; q.segments = 2; q.limit_method = 'ANGLE'
q = cab.modifiers.new('Bevel', 'BEVEL'); q.width = .010; q.segments = 3; q.limit_method = 'ANGLE'; q.angle_limit = math.radians(25)


def on(s, pts, out=0):
    """points y, z on the skin of the cab"""
    r = []
    for a, b in zip(pts, pts[1:] + pts[:1]):
        for t in (k / 6 for k in range(6)): y, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; r.append((s * (min(sx(z), plan(y)) + out), y, z))
    return r


def pane(name, s, pts, d, m=GLASS):
    v = [(s * (sx(z) - e), y, z) for e in (d, d + .005) for y, z in pts]; n = len(pts); return mesh(name, v, [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], m)


for s, n in ((-1, 'L'), (1, 'R')):
    pane(f'Door_Glass_{n}', s, WIN, .022); tube(f'Door_Seal_{n}', on(s, WIN, -.004), .011, BLACK, True, 1); z = (1.90, 2.43)
    tube(f'Door_Divider_{n}', [(s * (sx(k) - .018), 1.215, k) for k in z], .009, BLACK, res=1); tube(f'Door_Seam_{n}', on(s, DOOR, -.010), .006, BLACK, True, 0)
    # handle in a pressed bowl [188]
    p = on(s, rect((.715, .905), (1.625, 1.690), .02)); k = len(p); mesh(f'Door_Handle_Bowl_{n}', [(x + s * .001, y, z) for x, y, z in p], [tuple(range(k))], DARK); tube(f'Door_Handle_{n}', bend([(s * 1.030, .735, 1.660), (s * 1.058, .745, 1.660), (s * 1.058, .865, 1.660), (s * 1.030, .885, 1.660)], .015), .010, DARK, res=1)
    lathe(f'Door_Lock_{n}', [(.013, 0), (.013, s * .006), (.004, s * .007)], (s * 1.031, .92, 1.660), DARK, 12)['size'] = .03
    tube(f'Belt_{n}', [(s * (sx(1.832) + .001), y, 1.832) for y in (CB + .01, .63)], .004, BLACK, res=0)
    boxes(f'Hinges_{n}', [((s * (sx(z) - .01), s * (sx(z) + .012)), (1.660, 1.700), (z - .035, z + .035)) for z in (1.50, 1.76)], DARK, .1)
    # grab handle on the rear pillar [246]
    tube(f'Grab_{n}', bend([(s * .985, .52, 1.95), (s * 1.02, .52, 1.96), (s * .955, .52, 2.28), (s * .925, .52, 2.27)], .02), .009, DARK, res=1)
v = [(x, WS(z) - e, z) for e in (.012, .018) for x, z in SCREEN]; n = len(SCREEN); mesh('Windscreen', v, [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], GLASS); tube('Windscreen_Seal', [(x, WS(z) + .002, z) for x, z in SCREEN], .013, BLACK, True, 1)
prism('Rear_Glass', REAR, 'y', CB + .015, CB + .020, GLASS); tube('Rear_Seal', [(x, CB, z) for x, z in REAR], .011, BLACK, True, 1)
tube('Roof_Gutter', [(s, y, z) for s, y, z in ((-.868, CB + .02, 2.55), (-.868, WS(2.55) - .03, 2.55))], .010, GREEN, res=1); tube('Roof_Gutter_R', [(.868, CB + .02, 2.55), (.868, WS(2.55) - .03, 2.55)], .010, GREEN, res=1)
# ---- bonnet and grille [356, 384]
hood = lambda y: 1.895 - (y - 1.76) * .400      # height of the bonnet
BONNET = [(-.93, 1.80), (.93, 1.80), (.885, 2.30), (-.885, 2.30)]; tube('Bonnet_Seam', [(x, y, hood(y) + .001) for x, y in BONNET[:2]], .005, BLACK, res=0)
for s in (-1, 1): tube(f'Bonnet_Side_{s}', [(s * .93, 1.80, hood(1.80) + .001), (s * .89, 2.31, hood(2.31) + .001)], .005, BLACK, res=0)
def lean(o, y0=2.455, z0=1.50, k=.1316):
    """panel drawn upright, then laid onto the sloping front"""
    for v in o.data.vertices: v.co.y += y0 + (z0 - v.co.z) * k
    return o


lean(box('Grille_Back', (-.90, .90), (.001, .004), (1.125, 1.485), BLACK, 0)); g = box('Grille', (-.905, .905), (.004, .030), (1.12, 1.49), GREEN, 0); v, f = [], []
for r in range(8):
    z = 1.151 + r * .0432
    for a, b in ((-.868, -.030), (.030, .868)):
        P = fillet([(a, z - .013), (b, z - .013), (b, z + .013), (a, z + .013)], .012, 3); k = len(v); n = len(P); v += [(x, y, w) for y in (-.05, .1) for x, w in P]; f += [tuple(range(k, k + n)), tuple(range(k + n, k + 2 * n))] + [(k + i, k + (i + 1) % n, k + n + (i + 1) % n, k + n + i) for i in range(n)]
cut(g, mesh('t', v, f, BLACK), 'DIFFERENCE'); lean(g); lean(boxes('Grille_Ribs', [((a, b), (.030, .040), (1.151 + r * .0432 + .016, 1.151 + r * .0432 + .024)) for r in range(8) for a, b in ((-.875, -.030), (.030, .875))], GREEN, .5))
lean(tube('t', [(.140 * math.cos(a), .058, 1.318 + .140 * math.sin(a)) for a in (2 * math.pi * k / 40 for k in range(40))], .010, BLACK, True, 1)) if 0 else None
yg = 2.455 + (1.50 - 1.318) * .1316 + .050; tube('Star_Ring', [(.140 * math.cos(a), yg - .1316 * .140 * math.sin(a), 1.318 + .140 * math.sin(a)) for a in (2 * math.pi * k / 40 for k in range(40))], .010, BLACK, True, 1)['size'] = .4
v = [(0, .064, 1.318)]; f = []
for k in range(6): a = math.pi / 2 + k * math.pi / 3; r = .024 if k % 2 else .134; v.append((r * math.cos(a), .046 if k % 2 == 0 else .050, 1.318 + r * math.sin(a)))
v.append((0, .036, 1.318)); f = [(0, 1 + k, 1 + (k + 1) % 6) for k in range(6)] + [(7, 1 + (k + 1) % 6, 1 + k) for k in range(6)]; lean(mesh('Star', v, f, BLACK))['size'] = .4
# air slots with the handle in the lip of the bonnet, on the truck's left [074]
lip = lambda z: 2.455 - (z - 1.50) * .613
for i, z in enumerate((1.545, 1.580, 1.615)):
    for j, (a, b) in enumerate(((-.86, -.60), (-.46, -.22))): prism(f'Lip_Slot_{i}{j}', [(lip(z - .008) + .0015, z - .008), (lip(z + .008) + .0015, z + .008), (lip(z + .008) - .01, z + .008), (lip(z - .008) - .01, z - .008)], 'x', a, b, BLACK)['size'] = .3
tube('Lip_Handle', bend([(-.60, lip(1.59), 1.59), (-.60, lip(1.59) + .03, 1.60), (-.46, lip(1.59) + .03, 1.60), (-.46, lip(1.59), 1.59)], .02), .010, GREEN, res=1)
lathe('Lip_Badge', [(.028, 0), (.028, .006), (.005, .008)], (0, lip(1.60), 1.60), BLACK, 20, 'y')['size'] = .1
# vent on the left side [070], air intake on the right [188]
VENT = [(2.150, 1.500), (1.905, 1.500), (1.868, 1.735), (2.085, 1.705)]; cut(cab, prism('t', fillet(VENT, .02), 'x', -1.2, -plan(2.0) + .030), 'DIFFERENCE'); p = [(-plan(y) + .026, y, z) for y, z in fillet(VENT, .02)]; k = len(p); mesh('Vent', p, [tuple(range(k))], BLACK)
boxes('Vent_Slats', [((-plan(1.92) - .003, -plan(2.1) + .02), (1.905 + .02 - (z - 1.5) * .15, 2.145 - (z - 1.5) * .28), (z, z + .012)) for z in [1.525 + k * .031 for k in range(6)]], GREEN, .1)
sn = prism('Snorkel_Box', fillet([(1.665, 1.570), (2.050, 1.570), (2.050, 1.665), (1.985, 1.765), (1.800, 1.795), (1.770, 1.95), (1.655, 1.95)], [.03, .04, .04, .05, .06, .03, .03]), 'x', .97, 1.105, DARK, .022); studs('Snorkel_Bolts', [((1.103, y, z), (1, 0, 0)) for y, z in ((1.71, 1.60), (1.86, 1.60), (2.01, 1.60), (1.95, 1.74))], .010, .006)
tube('Snorkel_Pipe', bend([(1.045, 1.712, 1.90), (1.040, 1.708, 2.00), (.968, 1.612, 2.50), (.955, 1.600, 2.63)], .08), .057, DARK, res=4); lathe('Snorkel_Head', [(.062, 2.52), (.066, 2.525), (.066, 2.60), (.060, 2.62), (.088, 2.635), (.094, 2.655), (.080, 2.690), (.045, 2.712), (.005, 2.718)], (.955, 1.601, 0), DARK, 28, 'z')
lathe('Snorkel_Clamp', [(.063, 2.05), (.066, 2.055), (.066, 2.075), (.063, 2.08)], (1.030, 1.690, 0), DARK, 24, 'z'); box('Snorkel_Stay', (.85, .93), (1.485, 1.60), (2.50, 2.53), DARK, .004)
# ---- fenders with a rolled lip, mud flaps
FEN = spline([(2.36, .88), (2.285, .93), (2.16, 1.115), (1.945, 1.275), (1.645, 1.335), (1.355, 1.280), (1.155, 1.115), (1.045, .90), (1.005, .78)], 5)
for s, n in ((-1, 'L'), (1, 'R')):
    sweep(f'Fender_{n}', FEN, [(s * x, -d) for x, d in ((.73, 0), (1.115, 0), (1.145, -.006), (1.160, -.022), (1.164, -.055), (1.156, -.055), (1.150, -.026), (1.138, -.014), (1.112, -.009), (.73, -.009))])
    prism(f'Mud_Flap_{n}1', [(1.000, .80), (1.012, .80), (.965, .44), (.953, .44)], 'x', s * .76, s * 1.12, BLACK); studs(f'Flap_Bolts_{n}1', [((s * x, 1.006, .79), (0, -1, .1)) for x in (.82, .94, 1.06)], .010, .016)
    # rear: flat top under the body, sloping ends [070]
    sweep(f'Rear_Fender_{n}', [(-2.31, .67), (-2.285, .70), (-2.05, 1.085), (-2.01, 1.105), (-1.24, 1.105), (-1.20, 1.085), (-.985, .72), (-.965, .69)][::-1], [(s * x, -d) for x, d in ((.72, 0), (1.10, 0), (1.115, -.012), (1.115, -.035), (1.108, -.035), (1.105, -.012), (.72, -.008))])
    prism(f'Mud_Flap_{n}2', [(-2.30, .69), (-2.315, .69), (-2.345, .52), (-2.33, .52)], 'x', s * .76, s * 1.09, BLACK); tube(f'Rear_Fender_Stay_{n}', [(s * .40, -2.16, .96), (s * .95, -2.16, .86)], .014, DARK)
    # repeater on the wing, front indicator round the corner
    box(f'Repeater_Base_{n}', (s * (plan(1.79) - .01), s * (plan(1.79) + .012)), (1.735, 1.850), (1.395, 1.450), BLACK, .004); box(f'Repeater_{n}', (s * (plan(1.79) + .008), s * (plan(1.79) + .034)), (1.742, 1.843), (1.400, 1.445), ORANGE, .010)
    e = plan(2.44); prism(f'Indicator_{n}', fillet([(s * (e - .075), 2.468), (s * (e + .012), 2.485), (s * (e + .030), 2.355), (s * (e - .03), 2.355)], [.003, .02, .01, .003]), 'z_', 1.378, 1.472, ORANGE, .005); prism(f'Indicator_Base_{n}', [(s * (e - .080), 2.462), (s * (e + .005), 2.468), (s * (e + .012), 2.345), (s * (e - .04), 2.345)], 'z_', 1.370, 1.480, DARK, .003)
# ---- bumper with lamps [384, 356]
BUM = [(.560, 2.595), (.985, 2.595), (1.180, 2.420), (1.180, 2.330)]; BUMI = [(1.172, 2.330), (1.172, 2.416), (.981, 2.587), (.560, 2.587)]
box('Bumper_Mid', (-.558, .558), (2.40, 2.600), (.815, 1.082), GREEN, .010)
cut(bpy.data.objects['Bumper_Mid'], prism('t', rect((.03, .295), (.865, .960), .025), 'y', 2.50, 2.70), 'DIFFERENCE'); cut(bpy.data.objects['Bumper_Mid'], lathe('t', [(.030, 2.55), (.030, 2.7)], (-.187, 0, 1.0), GREEN, 20, 'y'), 'DIFFERENCE')
lathe('Tow_Pin', [(.045, .868), (.052, .875), (.052, .905), (.03, .915), (.03, .955)], (.165, 2.555, 0), DARK, 20, 'z'); box('Tow_Back', (.02, .305), (2.497, 2.502), (.855, .97), BLACK, 0); lathe('Bumper_Hole', [(.001, 0), (.029, 0)], (-.187, 2.553, 1.0), BLACK, 16, 'y')
LAMPX, LAMPZ = .790, .940
for s, n in ((-1, 'L'), (1, 'R')):
    z = (.850, 1.078); b = prism(f'Bumper_{n}', [(s * x, y) for x, y in BUM + BUMI], 'z_', z[0], z[1], GREEN)
    cut(b, prism('t', [(s * .95, .6), (s * 1.3, .6), (s * 1.3, .925), (s * .99, .845)], 'y', 2.2, 2.7), 'DIFFERENCE'); cut(b, prism('t', rect((s * (LAMPX - .165), s * (LAMPX + .165)), (LAMPZ - .083, LAMPZ + .090), .03), 'y', 2.5, 2.7), 'DIFFERENCE')
    cut(b, prism('t', rect((s * 1.040, s * 1.130), (.955, 1.020), .02), 'y', 2.2, 2.7), 'DIFFERENCE'); prism(f'Bumper_Top_{n}', [(s * x, y) for x, y in ((.56, 2.592), (.984, 2.592), (1.176, 2.418), (1.176, 2.332), (.56, 2.332))], 'z_', 1.066, 1.079, GREEN, .003)
    q = b.modifiers.new('Bevel', 'BEVEL'); q.width = .004; q.segments = 2; q.limit_method = 'ANGLE'
    tube(f'Lamp_Frame_{n}', [(s * LAMPX + x, 2.597, LAMPZ + w) for x, w in rect((-.160, .160), (-.080, .086), .03)], .009, BLACK, True, 1); prism(f'Lamp_Panel_{n}', rect((s * LAMPX - .165, s * LAMPX + .165), (LAMPZ - .083, LAMPZ + .090), .03), 'y', 2.545, 2.560, BLACK)
    LENS = rect((s * LAMPX - .132, s * LAMPX + .132), (LAMPZ - .062, LAMPZ + .066), .045); prism(f'Headlamp_{n}', LENS, 'y', 2.555, 2.588, LAMP, .010); boxes(f'Headlamp_Ribs_{n}', [((s * LAMPX + x, s * LAMPX + x + .002), (2.587, 2.590), (LAMPZ - .055, LAMPZ + .058)) for x in [-.105 + .015 * k for k in range(15)]], LAMP, .05)
    studs(f'Bumper_Bolts_{n}', [((s * x, 2.594, w), (0, 1, 0)) for x in (.585, .965) for w in (.875, 1.055)], .008, .006); box(f'Bumper_Arm_{n}', (s * .34, s * .40), (2.30, 2.41), (.84, 1.05), DARK)
old = names(); 
for i, x in enumerate((.845, .705)): lathe(f'Horn_{i}', [(.012, 0), (.055, .004), (.066, .012), (.066, .022), (.055, .026), (.050, .020), (.030, .022), (.024, .034), (.006, .036)], (x, 2.535, 1.150), DARK, 28, 'y'); studs(f'Horn_Bolts_{i}', [((x + .060 * math.cos(a), 2.557, 1.150 + .060 * math.sin(a)), (0, 1, 0)) for a in (k * math.pi / 4 for k in range(8))], .005, .005)
box('Horn_Bar', (.66, .89), (2.515, 2.537), (1.075, 1.125), DARK, .003)
part('krkw', old)
# ---- mirrors, wipers, washers
for s, n in ((-1, 'L'), (1, 'R')):
    c = Vector((s * 1.115, 1.49, 2.185)); r = Matrix.Rotation(s * math.radians(-8), 3, 'Z')
    o = prism(f'Door_Mirror_{n}', rect((-.088, .088), (-.180, .180), .03), 'y', -.030, .030, DARK, .012); g = prism(f'Door_Mirror_Glass_{n}', rect((-.076, .076), (-.166, .166), .022), 'y', -.0325, -.029, LAMP)
    for q in (o, g): q.data.transform(Matrix.Translation(c) @ r.to_4x4())
    tube(f'Door_Mirror_Arm_{n}', bend([(s * .885, 1.42, 2.47), (s * 1.02, 1.53, 2.50), (s * 1.115, 1.555, 2.47), (s * 1.115, 1.555, 2.00), (s * 1.07, 1.56, 1.90), (s * 1.005, 1.55, 1.855)], .05), .011, DARK, res=1); lathe(f'Door_Mirror_Joint_{n}', [(.02, -.035), (.024, -.03), (.024, .03), (.02, .035)], (s * 1.115, 1.545, 2.185), DARK, 14, 'z')
    boxes(f'Door_Mirror_Feet_{n}', [((s * .985, s * 1.02), (1.52, 1.58), (1.835, 1.875)), ((s * .872, s * .892), (1.39, 1.45), (2.45, 2.49))], DARK, .06)
for i, (x, l) in enumerate(((.62, -.50), (-.08, -.52))):
    y = lambda z, d=.028: WS(z) + d
    lathe(f'Wiper_Pivot_{i}', [(.016, 0), (.016, .04), (.008, .045)], (x + l, 1.735, 1.915), DARK, 12, 'z'); tube(f'Wiper_Arm_{i}', [(x + l, 1.735, 1.950), (x + l + .16, y(1.985, .032), 1.985), (x + .02, y(2.055, .032), 2.055)], .007, BLACK, res=0); tube(f'Wiper_Blade_{i}', [(x + l + .24, y(1.985, .020), 1.985), (x + .28, y(2.06, .020), 2.06)], .008, BLACK, res=0)
# ---- steps on both sides, spare wheel left [398, 070]
for s, n in ((-1, 'L'), (1, 'R')):
    prism(f'Step_Case_{n}', [(.80, 1.085), (1.02, 1.085), (.985, .865), (.80, .865)], 'x', s * .70, s * 1.00, GREEN, .006); cut(bpy.data.objects[f'Step_Case_{n}'], box('t', (s * .72, s * 1.2), (.812, .985), (.885, 1.07), bevel=0), 'DIFFERENCE')
    boxes(f'Step_Low_{n}', [((s * .86, s * 1.08), (.70, .955), (.545, .551)), ((s * 1.074, s * 1.08), (.70, .955), (.525, .575)), ((s * .86, s * .866), (.70, .955), (.525, .575))], GREEN); tube(f'Step_Arm_{n}', bend([(s * .95, .83, .55), (s * .95, .83, .66), (s * .80, .85, .78), (s * .72, .85, .90)], .05), .018, DARK)
    studs(f'Step_Grip_{n}', [((s * x, y, .551), (0, 0, 1)) for x in (.895, .94, .985, 1.03) for y in (.735, .785, .835, .885, .925)] + [((s * x, y, .885), (0, 0, 1)) for x in (.80, .86, .92, .97) for y in (.84, .89, .94)], .012, .004, GREEN, 8, .1)
old = names(); wheel('Spare', 0, 0, 0, -1, True)
for o in [o for o in col.objects if o.name not in old]:
    M = Matrix.Translation((-.60, .235, .855)) @ Matrix.Rotation(math.radians(9), 4, 'Y') @ Matrix.Rotation(math.pi / 2, 4, 'Y'); o.data.transform(M); o['part'] = 'truck'
boxes('Spare_Carrier', [((-1.02, -.38), (y, y + .05), (.655, .675)) for y in (.02, .40)] + [((-1.06, -1.01), (y, y + .05), (.655, .80)) for y in (.02, .40)], DARK)
# ---- rear: cross member, coupling, lamps, plate [066, 404]
box('Rear_Cross', (-.62, .62), (-2.845, -2.80), (.74, .98), DARK, .008); prism('Hitch_Plate', fillet([(-.12, .77), (-.17, .85), (-.12, .96), (.12, .96), (.17, .85), (.12, .77)], .03), 'y', -2.885, -2.845, GREEN, .005)
lathe('Hitch_Shaft', [(.045, -2.98), (.055, -2.97), (.055, -2.88)], (0, 0, .865), DARK, 20, 'y'); prism('Hitch_Jaw', fillet([(-2.95, .81), (-3.06, .795), (-3.06, .825), (-2.98, .845), (-2.98, .885), (-3.06, .905), (-3.06, .935), (-2.95, .92)], .008), 'x', -.055, .055, DARK, .006); lathe('Hitch_Pin', [(.018, .775), (.018, .97), (.028, .972), (.028, .985)], (0, -3.030, 0), DARK, 14, 'z')
for s, n in ((-1, 'L'), (1, 'R')):
    box(f'Rear_Arm_{n}', (s * .60, s * .90), (-2.80, -2.77), (.975, 1.065), DARK, .004); box(f'Rear_Lamp_Case_{n}', (s * .640, s * .885), (-2.845, -2.795), (.970, 1.070), BLACK, .008)
    for nm, a, b, m in (('Rear_Indicator', .800, .878, ORANGE), ('Rear_Brake', .722, .797, RED), ('Rear_Tail', .648, .719, RED)): box(f'{nm}_{n}', (s * a, s * b), (-2.862, -2.843), (.978, 1.062), m, .006)
    lathe(f'Reflector_{n}', [(.040, 0), (.040, -.010), (.034, -.012), (.001, -.012)], (s * .84, -2.80, .74), RED, 24, 'y'); box(f'Reflector_Arm_{n}', (s * .60, s * .87), (-2.80, -2.785), (.72, .78), DARK, .003)
    prism(f'Shackle_{n}', fillet([(-2.845, .905), (-2.92, .90), (-2.94, .87), (-2.92, .84), (-2.845, .835)], .02), 'x', s * .355, s * .405, DARK, .005); lathe(f'Shackle_Ring_{n}', [(.018, s * .35), (.018, s * .41)], (0, -2.905, .87), BLACK, 12)
box('Reverse_Lamp', (.33, .45), (-2.875, -2.845), (.885, .955), LAMP, .006); box('Rear_Plate_Holder', (-.945, -.42), (-2.868, -2.858), (.780, .905), DARK, .002); boxes('Rear_Plate_Stays', [((x, x + .03), (-2.860, -2.780), (.86, .90)) for x in (-.82, -.60)], DARK, .1)
# lamp panels with their sockets and the convoy cross below the coupling, tan on black [162, 042]
for s, n in ((-1, 'L'), (1, 'R')):
    prism(f'Rear_Panel_{n}', fillet([(s * a, b) for a, b in ((.875, .90), (.505, .90), (.505, 1.02), (.545, 1.075), (.835, 1.075), (.875, 1.03))], .012), 'y', -2.806, -2.798, GREEN, .002)
    for i, x in enumerate((.828, .548)): prism(f'Rear_Socket_Flange_{n}{i}', fillet([(s * x - .043, .928), (s * x, .960), (s * x + .043, .928), (s * x, .896)], .014), 'y', -2.812, -2.805, GREEN); lathe(f'Rear_Socket_{n}{i}', [(.026, 0), (.026, -.034), (.029, -.036), (.029, -.046), (.022, -.050), (.001, -.050)], (s * x, -2.810, .928), DARK, 24, 'y')
    lathe(f'Rear_Button_{n}', [(.026, 0), (.024, -.020), (.010, -.021), (.009, -.024), (.001, -.024)], (s * .562, -2.805, 1.016), BLACK, 20, 'y')
C_ = (-.060, -2.915, .755); lathe('Convoy_Disc', [(.105, 0), (.105, -.006), (.001, -.006)], C_, BLACK, 40, 'y'); boxes('Convoy_Cross', [((C_[0] - .1, C_[0] + .1), (C_[1] - .0075, C_[1] - .005), (C_[2] - .021, C_[2] + .021)), ((C_[0] - .021, C_[0] + .021), (C_[1] - .0075, C_[1] - .005), (C_[2] - .1, C_[2] + .1))], mat('Convoy_Tan', (.42, .32, .17), .7), .5); box('Convoy_Arm', (C_[0] - .015, C_[0] + .015), (C_[1], -2.80), (C_[2] - .01, C_[2] + .02), DARK, .003)
for k in range(4): a = math.pi * (.25 + k / 2); tube(f'Convoy_Claw_{k}', [(C_[0], C_[1] - .014, C_[2]), (C_[0] + .055 * math.cos(a), C_[1] - .016, C_[2] + .055 * math.sin(a)), (C_[0] + .062 * math.cos(a), C_[1] - .006, C_[2] + .062 * math.sin(a))], .006, DARK, res=1)
# air couplings
for i, (x, m) in enumerate(((-.30, RED), (-.24, ORANGE))): lathe(f'Air_Coupling_{i}', [(.026, 0), (.026, -.035), (.018, -.045)], (x, -2.845, .925), m, 14, 'y')['size'] = .08
box('Front_Plate', (.243, .763), (0, .003), (1.517, 1.627), WHITE, 0)
for v in bpy.data.objects['Front_Plate'].data.vertices: v.co.y += lip(v.co.z) + .012
# ---- blue lights with their guards [072, 188]
old = names()
for n, x in (('R', .660), ('L', -.640)):
    y, z = 1.36, 2.640; box(f'Blue_Foot_{n}', (x - .075, x + .075), (y - .06, y + .06), (z - .03, z + .012), DARK, .005); lathe(f'Blue_Base_{n}', [(.062, 0), (.062, .030), (.056, .036)], (x, y, z + .01), DARK, 28, 'z')
    lathe(f'Blue_Light_{n}', [(.054, .046), (.055, .06), (.050, .155), (.040, .168), (.005, .172)], (x, y, z), bpy.data.materials.get('Glass_Blue') or mat('Glass_Blue', (.01, .03, .6), .15), 28, 'z')
    for k, d in enumerate((-.075, .075)): tube(f'Blue_Guard_{n}{k}', bend([(x + d, y - .075, z), (x + d, y - .075, z + .195), (x + d, y + .075, z + .195), (x + d, y + .075, z)], .025), .0065, DARK, res=1)
    tube(f'Blue_Guard_{n}2', [(x - .075, y, z + .195), (x + .075, y, z + .195)], .0065, DARK, res=1); tube(f'Blue_Guard_{n}3', [(x - .075, y + .075, z + .10), (x + .075, y + .075, z + .10)], .0065, DARK, res=1)
part('krkw', old)
exec(compile(open(os.path.join(HERE, 'cab_interior.py'), encoding='utf8').read(), 'cab_interior.py', 'exec'))
exec(compile(open(os.path.join(HERE, 'cab_variants.py'), encoding='utf8').read(), 'cab_variants.py', 'exec'))
exec(compile(open(os.path.join(HERE, 'roof_gun.py'), encoding='utf8').read(), 'roof_gun.py', 'exec'))
exec(compile(open(os.path.join(HERE, 'body_krkw.py'), encoding='utf8').read(), 'body_krkw.py', 'exec'))
exec(compile(open(os.path.join(HERE, 'body_flatbed.py'), encoding='utf8').read(), 'body_flatbed.py', 'exec'))
exec(compile(open(os.path.join(HERE, 'winch.py'), encoding='utf8').read(), 'winch.py', 'exec'))
exec(compile(open(os.path.join(HERE, 'generator.py'), encoding='utf8').read(), 'generator.py', 'exec'))
exec(compile(open(os.path.join(HERE, 'body_bat.py'), encoding='utf8').read(), 'body_bat.py', 'exec'))
exec(compile(open(os.path.join(HERE, 'cabin_fm1.py'), encoding='utf8').read(), 'cabin_fm1.py', 'exec'), dict(globals()))      # a copy: its short names stay its own
exec(compile(open(os.path.join(HERE, 'markings.py'), encoding='utf8').read(), 'markings.py', 'exec'))
KIT = dict(globals()); [exec(compile(open(os.path.join(HERE, n), encoding='utf8').read(), n, 'exec'), KIT) for n in ('kit_shapes.py', 'kit_engineers.py', 'kit_workshop.py')]      # loads of the flatbed, names of their own as well
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); tri = {}
P = dict(door_l=(-1.03, 1.68, 1.5), door_r=(1.03, 1.68, 1.5), driver_idle=(SX, SY, SZ), passenger_r_idle=(-SX, SY, SZ), driver_getin=(-1.75, .85, 0), passenger_getin=(1.75, .85, 0), fuel=(1.02, .045, 1.08), exhaust=(-1.03, -.60, .60), com=(0, .15, 1.0), **KP, **GUNP)
for n, p in P.items(): o = bpy.data.objects.new('P_' + n, None); o.location = p; o.empty_display_size = .1; sc.collection.objects.link(o)
for o in col.objects: tri[o.get('part', 'truck')] = tri.get(o.get('part', 'truck'), 0) + sum(len(p.vertices) - 2 for p in o.evaluated_get(dg).to_mesh().polygons)
print('TRIS', tri); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'unimog.blend'))
if not FAST: exec(compile(open(os.path.join(HERE, 'pictures.py'), encoding='utf8').read(), 'pictures.py', 'exec'))
