"""Front winch of the flatbeds under its tarpaulin, a part to look at without a function (Andx). Run by build_unimog.py with its variables. No photo shows the Werner F 64 itself, all show it covered [493-533]:
size of the cover against plate and headlamps, 0.31 m ahead of the bumper from the data (5.87 instead of 5.56 m). What lies below is a guess, it shows only at the sides and on the wreck, whose tarpaulin has burnt.
Names: Winch_Cover... the tarpaulin, Winch_Gear... what is below."""
from mathutils import noise
since = names(); CLOTH_ = bpy.data.materials.get('Strap_Olive') or mat('Strap_Olive', (.105, .110, .070), .92); WX = .02      # middle, slightly to the truck's right
# profile (y, z) from the lower rear edge over the top to the lower front edge; the ends are lower and shorter, the highest point lies right of the middle, where the drum is
SIDE_ = [(2.612, .850), (2.606, 1.00), (2.600, 1.19), (2.608, 1.236), (2.632, 1.258), (2.700, 1.262), (2.770, 1.246), (2.862, 1.192), (2.892, 1.166), (2.904, 1.128), (2.908, 1.02), (2.898, .930), (2.866, .838)]
prof_ = [Vector((0, *p)) for p in SIDE_]; L_ = [0]
for a, b in zip(prof_, prof_[1:]): L_.append(L_[-1] + (b - a).length)
def along(t):
    d = t * L_[-1]; k = next(j for j in range(1, len(L_)) if L_[j] >= d - 1e-9); w = (d - L_[k - 1]) / (L_[k] - L_[k - 1]); P4 = [prof_[max(k - 2, 0)], prof_[k - 1], prof_[k], prof_[min(k + 1, len(prof_) - 1)]]
    a, b, c, e = P4; return .5 * (2 * b + (c - a) * w + (2 * a - 5 * b + 4 * c - e) * w * w + (3 * b - a - 3 * c + e) * w ** 3)


HALF_ = .450; NX, NT = 66, 48; mid_ = Vector((0, 2.735, .990)); v, f = [], []
def crease(u, t, at, tip, width, depth):
    """a fold: ridge from the point at to the point tip in the plane of the cloth, fading out"""
    A, B = Vector(at), Vector(tip); q = Vector((u, t)); d = B - A; k = max(0, min(1, (q - A).dot(d) / d.length_squared)); r = (q - A - d * k).length; return depth * math.exp(-(r / width) ** 2) * math.sin(math.pi * (.12 + .88 * (1 - k))) ** .5


import random; rnd = random.Random(7); FOLDS = [((.22, .34), (.02, .56), .022, .014), ((.22, .34), (.50, .57), .020, .013), ((.22, .34), (.26, .56), .018, .010), ((-.55, .34), (-.78, .56), .020, .011), ((-.55, .34), (-.30, .57), .022, .012), ((.93, .58), (.62, .86), .020, .012), ((-.93, .58), (-.60, .88), .022, .013), ((-.05, .58), (.18, .90), .024, .010)]
for i in range(38):      # folds hang from the edges and corners of what is below
    u = rnd.uniform(-.95, .95); t = rnd.choice((.33, .35, .55, .57, .58)); FOLDS.append(((u, t), (u + rnd.uniform(-.22, .22), t + rnd.uniform(.12, .34) * rnd.choice((-1, 1, 1))), rnd.uniform(.012, .026), rnd.uniform(.005, .012) * rnd.choice((1, 1, -1))))
for i in range(NX + 1):
    s = 2 * i / NX - 1; end = max(0, (abs(s) - .945) / .055)      # edge of the flat ends
    for j in range(NT + 1):
        t = j / NT; p = along(t); hump = .052 * math.exp(-((s - .22) / .16) ** 2) + .016 * math.exp(-((s + .55) / .13) ** 2) - .020 * max(0, s - .4); shrink = 1 - .055 * end ** 2
        q = mid_ + (p - mid_) * shrink; q.z += hump * max(0, math.sin(math.pi * min(t * 1.25, 1))); out_ = (p - mid_).normalized()
        d = sum(crease(s, t, a, b, w, h) for a, b, w, h in FOLDS) - .016 * max(0, 1 - abs(t - .45) / .12) * (1 - math.exp(-((s - .22) / .2) ** 2)) * (1 - abs(s) ** 6) - .012 * max(0, math.sin(math.pi * (t - .58) / .42)) * (1 - s * s) + .004 * noise.noise(Vector((s * 5, t * 7, 1.3))); hem = max(0, 1 - min(t, 1 - t) / .06); d -= .010 * hem * (1 + math.sin(s * 21) * .8)      # gathered by its rope
        q += out_ * d; v.append((WX + s * HALF_ - (.018 * end ** 2 * (1 if s > 0 else -1)), q.y, q.z))
K = NT + 1
f = [(i * K + j, (i + 1) * K + j, (i + 1) * K + j + 1, i * K + j + 1) for i in range(NX) for j in range(NT)]
for i, sgn in ((0, -1), (NX, 1)):      # ends: rings towards the middle of the side, hanging a little inwards
    base = [i * K + j for j in range(K)]; prev = base; c = sum((Vector(v[k]) for k in base), Vector()) / K
    for r, bulge in ((.93, .010), (.72, .016), (.45, .010), (.18, .002)):
        ring_ = []
        for j, k in enumerate(base):
            q = c + (Vector(v[k]) - c) * r; q.x += sgn * (bulge + .006 * math.sin(j * .9 + i) * r); ring_.append(len(v)); v.append(tuple(q))
        f += [(prev[j], prev[j + 1], ring_[j + 1], ring_[j]) for j in range(K - 1)] + [(prev[K - 1], prev[0], ring_[0], ring_[K - 1])]; prev = ring_
    f.append(tuple(prev))
f.append(tuple([i * K for i in range(NX + 1)] + [i * K + NT for i in range(NX, -1, -1)]))      # closed below, in the dark
o = mesh('Winch_Cover', v, f, CLOTH_)
for p in o.data.polygons: p.use_smooth = len(p.vertices) < 5
o.data.set_sharp_from_angle(angle=math.radians(60)); o['size'] = 2
grid = lambda i, j: Vector(v[i * K + j]) + (Vector(v[i * K + j]) - Vector((v[i * K + j][0], *mid_[1:]))).normalized() * .001
for n, i in (('L', 2), ('R', NX - 2)): tube(f'Winch_Cover_Seam_{n}', [grid(i, j) for j in range(1, NT)], .0042, CLOTH_, res=0)['size'] = .3
for n, j in (('Top', 16), ('Front', 27)): tube(f'Winch_Cover_Seam_{n}', [grid(i, j) for i in range(2, NX - 1)], .0036, CLOTH_, res=0)['size'] = .3
for n, j in (('Rear', 2), ('Low', NT - 2)): tube(f'Winch_Cover_Rope_{n}', [grid(i, j) + Vector((0, 0, .002 * math.sin(i * 1.7))) for i in range(0, NX + 1)], .0042, CLOTH_, res=0)['size'] = .2
# rope tied at the side, eyelets [493, 495]
studs('Winch_Cover_Eyelets', [(grid(i, NT - 4), (0, .8, -.4)) for i in range(4, NX - 2, 8)], .010, .002, mat('Alu', (.42, .43, .43), .5) if 'Alu' not in bpy.data.materials else bpy.data.materials['Alu'], 12, .08)
e = Vector(v[NT - 4]); tube('Winch_Cover_Tie', bend([e, e + Vector((-.030, -.05, .02)), (WX - HALF_ - .055, 2.64, .985), (WX - HALF_ - .052, 2.612, .930), (WX - HALF_ - .040, 2.62, .865)], .03), .0045, CLOTH_, res=0)['size'] = .2
# ---- below: two side plates on the bumper, drum, gear housing, rollers; plate underneath [495, 513]
for n, s in (('L', -1), ('R', 1)): prism(f'Winch_Gear_Plate_{n}', fillet([(2.598, .845), (2.780, .845), (2.850, .905), (2.850, 1.020), (2.740, 1.150), (2.598, 1.150)], .03), 'x', WX + s * .385 - .007, WX + s * .385 + .007, DARK, .003); prism(f'Winch_Gear_Foot_{n}', [(2.592, .840), (2.612, .840), (2.612, 1.070), (2.592, 1.070)], 'x', WX + s * .425 - .045, WX + s * .425 + .045, DARK, .004); studs(f'Winch_Gear_Foot_Bolts_{n}', [((WX + s * .455, 2.612, z), (0, 1, 0)) for z in (.880, .955, 1.030)], .012, .010)
lathe('Winch_Gear_Drum', [(.03, -.245), (.120, -.245), (.120, -.232)] + [(.082 + .005 * (i % 2), -.225 + i * .0112) for i in range(41)] + [(.120, .232), (.120, .245), (.03, .245)], (WX - .06, 2.725, 1.010), DARK, 28); lathe('Winch_Gear_Housing', [(.001, .195), (.115, .195), (.130, .205), (.130, .350), (.110, .365), (.001, .365)], (WX, 2.725, 1.010), DARK, 28)
for e_, z in (('Low', .895), ('High', .965)): lathe(f'Winch_Gear_Roller_{e_}', [(.020, -.20), (.020, .20)], (WX - .06, 2.835, z), DARK, 14)
prism('Winch_Guard', [(2.600, .824), (2.690, .818), (2.700, .760), (2.560, .742), (2.560, .748), (2.692, .765), (2.683, .812), (2.600, .818)], 'x', WX - .345, WX + .345, DARK, .002)
for n in ('Winch_Gear_Drum', 'Winch_Gear_Housing', 'Winch_Guard', 'Winch_Gear_Plate_L', 'Winch_Gear_Plate_R'): bpy.data.objects[n]['size'] = 1.2      # what is left on the wreck
part('flatbed_winch', since); KP['flatbed_winch'] = (0, 2.60, .95)
