"""Cloth of the canvas, unrolled as canvas.py lays it on the sheet: Unimog_Canvas_BCR plain olive, Unimog_Canvas_Camo_BCR in flecktarn colours, Unimog_Canvas_NMO folds, seams and weave for both. Needs numpy and Pillow.
Camouflage traced by hand: right side ref 009, left 015, flap 061. Roof and front wall are guesses that connect the bands of both sides. Run: python model/make_canvas_textures.py"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.dont_write_bytecode = True; import canvas as C
N, F = 2048, 'float32'; PM = N / C.SHEET; OUT = os.path.join(H, '..', 'addon', 'Assets', 'Vehicles', 'Wheeled', 'Unimog', 'Data')
fx, fy = np.fft.fftfreq(N, 1 / N)[:, None], np.fft.rfftfreq(N, 1 / N)[None]


def noise(seed, lo, hi, p=0., sx=1., sy=1.):
    """seamless noise with lo..hi waves over the sheet; sx, sy stretch it to folds"""
    r = np.hypot(fx * sy, fy * sx); f = np.where(r > 0, r, 1); n = np.fft.irfft2(np.fft.rfft2(np.random.default_rng(seed).standard_normal((N, N))) * np.exp(-(f / hi) ** 4) * (1 - np.exp(-(f / lo) ** 4)) * f ** -p * (r > 0), s=(N, N)); return ((n - n.mean()) / n.std()).astype(F)


step = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 1e-6, 1) ** (1 / 2.4) - .055); lin = lambda *c: ((np.array(c, F) / 255 + .055) / 1.055)[None, None] ** 2.4
# ---- places on the photos -> metres on the sheet. Above the fold of the roof the photos look flat over the cloth, so it is stretched there
Z, S = [p[1] for p in C.HALF[:12]] + [2.72], C.ARC[:12] + [C.ARC[11] + .60]
side = lambda z: float(np.interp(z, [Z[0] - 1] + Z, [S[0] - 1] + S))
right = lambda x, y: (C.MAIN[0] + C.ARCH - side(1.585 + (243 - y) / 121 * .965), C.MAIN[1] + (x - 57) / 369 * 3.19 + .02); left = lambda x, y: (C.MAIN[0] + side(1.585 + (232 - y) / 116 * .965), C.MAIN[1] + .365 - (x - 291) / 380 * 3.19 - C.REAR)
top = lambda x, y: (C.MAIN[0] + C.ARCH / 2 + x, C.MAIN[1] + y - C.REAR); rear = lambda x, z: (C.FLAP[0] + C.WIDE + x, C.FLAP[1] + z - C.LOW); front = lambda x, z: (C.WALLS[0] + C.WALL - x, C.WALLS[1] + z - 1.66)
SHAPES = [
    (right, 'N', [(40, 138), (100, 133), (128, 122), (128, 112), (124, 96), (40, 96)]),
    (right, 'B', [(40, 232), (85, 232), (95, 215), (108, 196), (118, 178), (130, 162), (142, 142), (138, 128), (128, 121), (124, 96), (246, 96), (246, 121), (256, 128), (275, 134), (298, 142), (312, 152), (322, 166), (328, 182), (332, 200), (342, 218), (352, 227), (365, 227), (378, 215), (392, 202), (408, 196), (450, 196), (450, 260), (322, 260), (300, 238), (303, 228), (295, 222), (275, 214), (258, 203), (250, 186), (242, 172), (228, 156), (215, 146), (205, 148), (195, 162), (180, 178), (170, 188), (166, 208), (158, 222), (145, 232), (135, 240), (130, 260), (40, 260)]),
    (right, 'N', [(136, 260), (140, 236), (146, 228), (158, 224), (167, 208), (170, 190), (182, 178), (195, 162), (202, 155), (204, 180), (208, 200), (212, 215), (216, 228), (210, 240), (206, 260)]),
    (right, 'N', [(328, 182), (340, 186), (358, 178), (370, 168), (388, 162), (398, 170), (402, 185), (406, 196), (392, 202), (378, 215), (365, 227), (350, 227), (342, 218), (333, 202)]),
    (left, 'N', [(270, 96), (358, 96), (356, 118), (338, 126), (318, 138), (300, 150), (270, 155)]),
    (left, 'B', [(356, 96), (461, 96), (463, 120), (470, 132), (485, 142), (500, 150), (508, 165), (510, 178), (500, 187), (485, 185), (465, 182), (448, 175), (432, 170), (415, 174), (400, 185), (385, 192), (376, 186), (373, 170), (375, 150), (370, 134), (358, 120)]),
    (left, 'N', [(455, 260), (458, 232), (470, 222), (485, 208), (500, 190), (510, 178), (512, 170), (520, 180), (530, 192), (538, 203), (525, 212), (516, 228), (512, 260)]),
    (left, 'B', [(512, 260), (518, 222), (528, 210), (545, 205), (560, 204), (575, 192), (582, 175), (592, 158), (602, 142), (598, 130), (580, 124), (565, 120), (560, 112), (560, 96), (700, 96), (700, 135), (665, 142), (648, 146), (636, 158), (630, 172), (633, 188), (628, 202), (620, 215), (610, 232), (606, 260)]),
    (left, 'N', [(606, 260), (612, 230), (624, 213), (640, 214), (662, 221), (700, 228), (700, 260)]), (left, 'B', [(270, 197), (312, 197), (322, 208), (330, 222), (330, 260), (270, 260)]),
    (top, 'B', [(1.08, -2.18), (.72, -2.10), (.38, -1.86), (.10, -1.42), (-.22, -1.10), (-.58, -1.00), (-1.08, -1.05), (-1.08, -.19), (-.70, -.16), (-.42, -.34), (-.10, -.52), (.22, -.60), (.55, -.92), (.80, -1.18), (1.08, -1.24)]),
    (top, 'N', [(1.08, -2.95), (1.08, -2.18), (.74, -2.12), (.46, -2.26), (.30, -2.56), (.34, -2.95)]), (top, 'N', [(-1.08, -.19), (-.72, -.17), (-.44, -.02), (-.30, .20), (-.36, .45), (-1.08, .45)]),
    (top, 'B', [(-1.08, -1.89), (-.66, -1.84), (-.30, -2.02), (-.12, -2.34), (-.16, -2.64), (-.30, -2.95), (-1.08, -2.95)]), (top, 'B', [(.10, .45), (.06, .16), (.24, -.12), (.52, -.22), (.74, -.06), (.70, .22), (.60, .45)]),
    (rear, 'B', [(-1.1, 1.3), (-.22, 1.3), (-.24, 1.9), (-.34, 2.3), (-.30, 2.75), (-1.1, 2.75)]), (rear, 'B', [(.10, 1.3), (1.1, 1.3), (1.1, 2.75), (.16, 2.75), (.20, 2.3), (.12, 1.9)]), (rear, 'N', [(-.30, 2.4), (-.2, 2.75), (-.02, 2.75), (-.1, 2.5)]),
    (front, 'B', [(.10, 2.75), (.06, 2.45), (.30, 2.20), (.62, 2.26), (.80, 2.50), (.70, 2.75)]), (front, 'N', [(-.36, 2.75), (-.50, 2.40), (-.78, 2.14), (-1.2, 2.10), (-1.2, 2.75)]), (front, 'B', [(-1.2, 1.6), (-1.2, 1.98), (-.80, 1.94), (-.55, 1.6)]), (front, 'N', [(.50, 1.6), (.60, 1.94), (.90, 2.08), (1.2, 1.98), (1.2, 1.6)])]
BOX = {'main': (C.MAIN[0] - .04, .01, C.MAIN[0] + C.ARCH + .04, 3.50), 'rear': (.01, 3.52, C.FLAP[0] + 2 * C.WIDE + .05, 4.84), 'front': (C.WALLS[0] - .05, 3.52, C.WALLS[0] + 2 * C.WALL + .06, 4.84)}



def smooth(p, turns=2):
    """traced corners become the soft curves of a sprayed edge"""
    for _ in range(turns): p = [q for a, b in zip(p, p[1:] + p[:1]) for q in ((a[0] * .75 + b[0] * .25, a[1] * .75 + b[1] * .25), (a[0] * .25 + b[0] * .75, a[1] * .25 + b[1] * .75))]
    return p


def mask(colour):
    im = Image.new('L', (N, N))
    for own, (x0, y0, x1, y1) in BOX.items():      # every piece for itself, so that nothing runs over to its neighbour
        t = Image.new('L', (N, N)); q = ImageDraw.Draw(t); mine = {'main': (right, left, top), 'rear': (rear,), 'front': (front,)}[own]
        for at, c, p in SHAPES:
            if at in mine: q.polygon([(a * PM, N - b * PM) for a, b in smooth([at(*k) for k in p])], fill=255 if c == colour else 0)
        b = (int(x0 * PM), int(N - y1 * PM), int(x1 * PM), int(N - y0 * PM)); im.paste(t.crop(b), b[:2])
    m = np.asarray(im.filter(ImageFilter.GaussianBlur(.018 * PM)), F) / 255; a = np.asarray(im.filter(ImageFilter.GaussianBlur(.05 * PM)), F) / 255
    return np.clip(((.55 * m + .45 * a) + noise(5, 10, 70, 1.) * .05 - .5) / .10 + .5, 0, 1)


v, u = np.meshgrid((N - .5 - np.arange(N)) / PM, (np.arange(N) + .5) / PM, indexing='ij'); u, v = u.astype(F), v.astype(F); s, y = u - C.MAIN[0], v - C.MAIN[1] + C.REAR; main = ((v < 3.51) & (u < C.MAIN[0] + C.ARCH + .05)); arc = np.minimum(s, C.ARCH - s); eave = C.ARC[C.EAVE]
flap = (v >= 3.51) & (u < 2.05); wall = (v >= 3.51) & (u >= 2.05) & (u < 4.29); extra = ~(main | flap | wall); fz, fxm = v - C.FLAP[1] + C.LOW, u - C.FLAP[0] - C.WIDE; wz, wx = v - C.WALLS[1] + 1.66, C.WALLS[0] + C.WALL - u
wide = np.where(s < C.ARCH / 2, -1, 1)
# ---- folds, heights in metres
H_ = np.zeros((N, N), F); drape = noise(4, 4, 45, 1.2, 1, 5); drape2 = noise(6, 5, 70, .9, 5, 1); crease = noise(8, 8, 60, 1.); R = np.random.default_rng(21)


def fold(a, b, angle, length, w, high, bend=0.):
    """one crease of the cloth from a place on the sheet: sharp on one side, soft on the other, running out at both ends"""
    r = length + .06; x0, x1, y0, y1 = max(0, int((a - r) * PM)), min(N, int((a + r) * PM)), max(0, int(N - (b + r) * PM)), min(N, int(N - (b - r) * PM))
    if x1 <= x0 or y1 <= y0: return
    k = np.s_[y0:y1, x0:x1]; dx, dy = u[k] - a, v[k] - b; l = (dx * np.cos(angle) + dy * np.sin(angle)) / length; d = -dx * np.sin(angle) + dy * np.cos(angle) + bend * length * l * l; w = w * (.6 + .8 * np.clip(np.abs(l), 0, 1))
    H_[k] += np.where(main[k] == main[int(np.clip(N - b * PM, 0, N - 1)), int(np.clip(a * PM, 0, N - 1))], high * np.exp(-np.where(d > 0, d / w, d / (2.2 * w)) ** 2) * np.clip(1 - np.abs(l), 0, 1) ** 1.3, 0)


hang = main * step(eave - arc, .02, .20); ends = np.minimum(y - C.REAR, C.FRONT - y); H_ += hang * .0046 * drape      # sides: long soft folds that run down
for s0, up in ((C.MAIN[0], 0), (C.MAIN[0] + C.ARCH, np.pi)):      # angle 0 runs across the sheet from the left hem to the eave
    for e in C.EYES:      # pulled up from every eyelet like a fan
        for _ in range(6): q = up + R.uniform(-.75, .75); l = R.uniform(.10, .34); c = .05 + l * .9; fold(s0 + np.cos(q) * c, C.MAIN[1] + e - C.REAR + np.sin(q) * c, q, l, R.uniform(.006, .014), R.uniform(.0012, .0030), R.uniform(-.2, .2))
    for end, turn in ((C.REAR, 1), (C.FRONT, -1)):      # slanting from the upper corners down to the middle
        for _ in range(16): c = R.uniform(.12, .75); w = R.uniform(.05, .75); q = np.pi / 2 + R.uniform(.35, 1.05) * turn * (1 if up == 0 else -1); fold(s0 + np.cos(up) * c, C.MAIN[1] + end - C.REAR + turn * w, q, R.uniform(.12, .42), R.uniform(.008, .018), R.uniform(.0014, .0034), R.uniform(-.25, .25))
    for _ in range(46): c = R.uniform(.12, .82); fold(s0 + np.cos(up) * c, C.MAIN[1] + R.uniform(.1, 3.1), up + R.normal(0, .55), R.uniform(.06, .26), R.uniform(.005, .012), R.uniform(.0008, .0020), R.uniform(-.3, .3))
H_ += (main & (arc >= eave - .1)) * step(arc, eave - .05, eave + .12) * (.0011 * drape2 + .0006 * crease)
for _ in range(110): a = R.uniform(eave + .08, C.ARCH - eave - .08); fold(C.MAIN[0] + a, C.MAIN[1] + R.uniform(.05, 3.15), R.normal(0, .5), R.uniform(.05, .24), R.uniform(.005, .012), R.uniform(.0005, .0014), R.uniform(-.3, .3))      # roof: taut, short ones across
bars = [C.ARC[C.EAVE] + .13, C.ARC[16], C.ARC[18]]      # the cloth lies on the poles
for b in bars: H_ += main * .0016 * np.exp(-((arc - b) / .022) ** 2)
H_ += (flap | wall) * (.0040 * noise(9, 4, 45, 1.2, 5, 1) + .0004 * crease)
for a, b, w, h, n in ((*C.FLAP, 2 * C.WIDE, 1.21, 95), (C.WALLS[0], C.WALLS[1] + .04, 2 * C.WALL, 1.0, 70)):
    for _ in range(n): fold(a + R.uniform(.05, w - .05), b + R.uniform(.05, h - .05), np.pi / 2 + R.normal(0, .5), R.uniform(.08, .36), R.uniform(.006, .014), R.uniform(.0008, .0026), R.uniform(-.25, .25))
# ---- seams: two rows of stitches along a doubled edge
stitch = np.zeros((N, N), F); raised = np.zeros((N, N), F)


def seam(d, along, where, w=.032):
    """d: distance across, the cloth lies double from 0 to w"""
    global stitch, raised
    raised = np.maximum(raised, where * step(d, -.002, .001) * step(-d, -w - .002, -w + .001))
    for e in (.005, w - .005): stitch = np.maximum(stitch, where * np.exp(-((d - e) / .0016) ** 2) * (np.sin(along * 2 * np.pi / .0095) * .35 + .65))


mainv = main & (y > C.REAR - C.COLLAR) & (y < C.FRONT + C.LIP)
seam(arc, y, mainv, .045); seam(arc - eave + .016, y, mainv)      # hem and eave
for b in (-1.78, -.71): seam(y - b, s, mainv)      # webs of cloth
for b in (C.REAR + .004, C.FRONT - .036): seam(y - b, s, mainv)
seam(C.REAR - C.COLLAR + .030 - y, s, mainv, .024)
for d, a, w in ((fz - C.LOW, fxm, flap), (fxm + C.WIDE, fz, flap), (C.WIDE - fxm, fz, flap), (np.abs(fxm) - .001, fz, flap & (fxm > 0)), (wz - C.SILL, wx, wall), (wx + C.WALL, wz, wall), (C.WALL - wx, wz, wall)): seam(d, a, w)
for a, b in C.PANES[:2]:      # frames of the windows
    c, h = (a + b) / 2, (b - a) / 2; w0, w1 = C.PANES[2]; seam(np.maximum(np.abs(wx - c) - h, np.abs(wz - (w0 + w1) / 2) - (w1 - w0) / 2), wx + wz, wall, .026)
H_ += .0007 * raised - .0005 * stitch
patch = np.zeros((N, N), F)      # doubled cloth below the eyelets
for e in C.EYES: patch = np.maximum(patch, main * step(.034 - np.maximum(np.abs(y - e), np.abs(arc - .05)), 0, .002))
for e in (-.9, -.54, -.18, .18, .54, .9): patch = np.maximum(patch, flap * step(.034 - np.maximum(np.abs(fxm - e), np.abs(fz - C.LOW - .05)), 0, .002))
H_ += .0006 * patch; pucker = noise(12, 60, 220, .3); H_ += .00025 * pucker * np.clip(raised + patch, 0, 1)
# ---- samples: rope, webbing, metal, hole, rolled-up end
rope = extra & (u > 4.15) & (u < 4.29) & (v < 2.6); web = extra & (u >= 4.29) & (u < 4.42) & (v < 2.6); metal = extra & (u >= 4.42) & (u < 4.60) & (v < 2.6); dark = extra & (u >= 4.60) & (v < 2.6); spiral = extra & (v > 2.6)
twist = np.sin((u * 1.0 + v * .9) * 2 * np.pi / .0095); ribs = np.sin(v * 2 * np.pi / .0072) * .6 + np.sin(u * 2 * np.pi / .009) * .4; rr, an = np.hypot(u - C.END[0], v - C.END[1]), np.arctan2(v - C.END[1], u - C.END[0]); turns = np.cos((rr / .034 - an / (2 * np.pi) + .15 * crease) * 2 * np.pi)
H_ = np.where(rope, .0011 * twist, H_); H_ = np.where(web, .0004 * ribs, H_); H_ = np.where(spiral, .004 * turns, H_); H_ = np.where(metal | dark, 0, H_).astype(F)
# ---- normals
weave = noise(3, 300, 900); dv, du = np.gradient(H_ * PM); nx, ny = -du, dv; empty = metal | dark; k = .05 * ~empty; nx = nx + k * noise(13, 300, 900); ny = ny + k * weave; ln = np.sqrt(nx * nx + ny * ny + 1)
low = np.fft.irfft2(np.fft.rfft2(H_) * np.exp(-2 * (np.pi * .022 * PM / N) ** 2 * (fx ** 2 + fy ** 2)), s=(N, N)).astype(F); ao = np.clip(1 + (H_ - low) * 60, .62, 1); ao = np.clip(ao - .10 * stitch, 0, 1); ao = np.where(spiral, .70 + .30 * np.clip(turns * .5 + .5, 0, 1), ao); ao = np.where(dark, .3, ao)


def save(name, rgb, a):
    q = (np.dstack([rgb, a]) * 255).round().clip(0, 255).astype('uint8'); Image.fromarray(q, 'RGBA').save(os.path.join(OUT, f'Unimog_{name}.tif'), compression='tiff_lzw')


save('Canvas_NMO', np.dstack([nx / ln * .5 + .5, -ny / ln * .5 + .5, metal * .85]), ao)
# ---- colours: bleached on top, dusty along the hem, rubbed on the poles and seams, darker where water runs down
cloud, blot, fine = noise(1, 1, 12, 1.), noise(2, 10, 80, .8), noise(11, 80, 400, .3); height = np.where(main, arc, np.where(flap, fz - C.LOW, wz - C.SILL)); streak = np.clip(noise(7, 12, 160, .6, 1, 14), 0, 3) * main * (arc < eave) * step(arc, 0, .5)
dirt = np.clip(step(-height, -.42, -.02) * .26 * (1 + .35 * blot) + .04 * cloud + .03 * streak, 0, .5) * ~extra
rub = np.zeros((N, N), F)
for b in bars: rub = np.maximum(rub, main * np.exp(-((arc - b) / .014) ** 2) * np.clip(.34 + .10 * blot, 0, 1))
rub = np.maximum(rub, np.clip(raised * step(np.abs(H_ - low), 0, .0006) * (.20 + .25 * fine), 0, .5)); light = 1 + .07 * cloud + .05 * blot + .035 * fine + .05 * weave + np.clip((H_ - low) * 30, -.12, .12) + .05 * step(arc, eave, eave + .2) * main
black, brown = mask('B'), mask('N'); brown = brown * (1 - black); olive = np.broadcast_to(np.array([.066, .066, .044], F), (N, N, 3)); camo = np.broadcast_to(lin(64, 71, 52), (N, N, 3)).copy()
for m, c in ((brown, (82, 66, 55)), (black, (42, 42, 42))): camo += (lin(*c) - camo) * m[..., None]
for name, col in (('Canvas_BCR', olive), ('Canvas_Camo_BCR', camo)):
    c = np.where(extra[..., None], olive, col); c = c * light[..., None]; c = c + (np.array([.105, .105, .08], F) - c) * (rub * .5)[..., None]; c = c + (np.array([.085, .072, .052], F) - c) * dirt[..., None]; c = c * (1 - .35 * stitch)[..., None]
    for w, q in ((rope, np.array([.115, .105, .070], F) * (1 + .28 * twist + .12 * fine)[..., None]), (web, np.array([.092, .092, .060], F) * (1 + .12 * ribs + .08 * fine)[..., None]), (metal, np.array([.10, .10, .095], F) * (1 + .15 * blot)[..., None]), (dark, np.full((N, N, 3), .006, F)), (spiral, olive * (.68 + .32 * np.clip(turns * .5 + .5, 0, 1) + .05 * fine)[..., None])): c = np.where(w[..., None], q, c)
    save(name, srgb(np.clip(c, 0, 1)), np.where(metal, .55, np.clip(.88 + .03 * cloud + .04 * dirt - .03 * rub, 0, 1)))
print('CANVAS black %.2f brown %.2f arch %.2f m' % (black[main].mean(), brown[main].mean(), C.ARCH))
