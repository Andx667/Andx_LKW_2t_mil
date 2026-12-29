"""Sheet of the window covers (model/window_covers.py): coated cloth with hems, stitches, creases from the bag and pulls at the straps; canvas of the caps, webbing, metal. Needs numpy and Pillow.
Usage: python model/make_window_cover_textures.py   -> addon Data/Unimog_Window_Cover_BCR.tif, _NMO.tif"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True; import window_covers as C
OUT = os.path.join(HERE, '..', 'addon', 'Assets', 'Vehicles', 'Wheeled', C.TRUCK, 'Data'); N = 2048; PM = N / C.SHEET; F = np.float32; R = np.random.default_rng(7)
u, v = np.meshgrid((np.arange(N, dtype=F) + .5) / PM, C.SHEET - (np.arange(N, dtype=F) + .5) / PM)      # metres on the sheet, v upwards
fx, fy = np.meshgrid(np.fft.rfftfreq(N) * N / C.SHEET, np.fft.fftfreq(N) * N / C.SHEET); freq = np.hypot(fx, fy) + 1e-6
step = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)


def noise(seed, low, high, fall=1.):
    """soft noise with waves between low and high per metre"""
    q = np.random.default_rng(seed).standard_normal((N, N)).astype(F); f = np.fft.rfft2(q) * ((freq > low) & (freq < high)) / freq ** fall; q = np.fft.irfft2(f, s=(N, N)); return (q / q.std()).astype(F)


def inside(points):
    """distance to the edge of an outline, positive inside. Its edges have to be straight"""
    m = Image.new('L', (N, N)); ImageDraw.Draw(m).polygon([(a * PM, (C.SHEET - b) * PM) for a, b in points], fill=1); d = np.full((N, N), 9, F)
    for (a, b), (c, e) in zip(points, points[1:] + points[:1]): l = (c - a) ** 2 + (e - b) ** 2; t = np.clip(((u - a) * (c - a) + (v - b) * (e - b)) / max(l, 1e-9), 0, 1); d = np.minimum(d, np.hypot(u - a - t * (c - a), v - b - t * (e - b)))
    return np.where(np.array(m) > 0, d, -d)


H_ = np.zeros((N, N), F); hem = np.zeros((N, N), F); stitch = np.zeros((N, N), F); wear = np.zeros((N, N), F); low_ = np.zeros((N, N), F); pvc = np.zeros((N, N), bool)


def fold(a, b, angle, length, w, high, bend, where):
    """one ridge, steeper on one side"""
    r = length + .05; x0, x1, y0, y1 = [int(np.clip(q, 0, N)) for q in ((a - r) * PM, (a + r) * PM, (C.SHEET - b - r) * PM, (C.SHEET - b + r) * PM)]
    if x1 <= x0 or y1 <= y0: return
    k = np.s_[y0:y1, x0:x1]; dx, dy = u[k] - a, v[k] - b; l = (dx * np.cos(angle) + dy * np.sin(angle)) / length; d = -dx * np.sin(angle) + dy * np.cos(angle) + bend * length * l * l; w = w * (.6 + .8 * np.clip(np.abs(l), 0, 1)); H_[k] += where[k] * high * np.exp(-np.where(d > 0, d / w, d / (2 * w)) ** 2) * np.clip(1 - np.abs(l), 0, 1) ** 1.3


for piece, (axis, side, rows, at, long) in C.PIECES.items():
    left = [C.on_sheet(piece, r[1], r[0]) for r in rows]; right = [C.on_sheet(piece, r[2], r[0]) for r in rows]; d = inside(left + right[::-1]); on = d > -.012; pvc |= on; w = .030      # the hem is doubled cloth with two rows of stitches
    along = u + v; hem = np.maximum(hem, on * step(-d, -w - .0015, -w + .0005))
    for e in (.005, w - .005): stitch = np.maximum(stitch, on * np.exp(-((d - e) / .0014) ** 2) * (np.sin(along * 2 * np.pi / .008) * .4 + .6))
    up, level = C.FOLDS[piece]; mid = [C.on_sheet(piece, sum(C.ends(rows, z)) / 2, z)[1] for z in level]; base = rows[0][0]
    for c in up: a = C.on_sheet(piece, c, base)[0] + .004 * noise(3, .5, 3); g = np.exp(-np.abs(u - a) / .006); H_ += on * (.0011 * g + .0012 * np.exp(-np.abs(u - a) / .035)); wear = np.maximum(wear, on * np.exp(-((u - a) / .0022) ** 2) * .8)
    for b in mid: b = b + .004 * noise(4, .5, 3); g = np.exp(-np.abs(v - b) / .006); H_ += on * (.0011 * g + .0012 * np.exp(-np.abs(v - b) / .035)); wear = np.maximum(wear, on * np.exp(-((v - b) / .0022) ** 2) * .8)
    x0, x1 = min(p[0] for p in left + right), max(p[0] for p in left + right); y0, y1 = left[0][1], left[-1][1]; area = on.astype(F)
    for _ in range(int(60 * (x1 - x0))): fold(R.uniform(x0, x1), R.uniform(y0, y1), R.uniform(0, np.pi), R.uniform(.04, .20), R.uniform(.004, .012), R.uniform(.0002, .0009), R.uniform(-.3, .3), area)      # soft dents
    hooks = [C.on_sheet(piece, *h[0]) for h in C.STRAPS[piece]] + ([C.on_sheet(piece, s * x, z) for s, z, x in C.ROUND] if axis == 'y' else []); cx = (x0 + x1) / 2
    for a, b in hooks:      # pulled together at every strap
        q0 = np.pi / 2 if abs(b - y0) < .02 else -np.pi / 2 if abs(b - y1) < .02 else 0 if a < cx else np.pi
        for _ in range(7): q = q0 + R.uniform(-.8, .8); l = R.uniform(.05, .16); c = .03 + l * .9; fold(a + np.cos(q) * c, b + np.sin(q) * c, q, l, R.uniform(.003, .008), R.uniform(.0007, .0018), R.uniform(-.2, .2), area)
    low_ = np.maximum(low_, on * step(-(v - y0), -.30, 0))
# ---- caps: canvas. Piped seam around the front, on the band a row of stitches and gathers above the elastic
cap = (u < .52) & (v > 1.80) & ~pvc; band = (u >= .52) & (u < 2.12) & (v > 1.80) & ~pvc; web = (u >= C.WEB[0] - .012) & (u < C.WEB[0] + .05) & (v > .95) & (v < 1.80); metal = (u >= C.METAL[0] - .05) & (v > .95) & (v < 1.80); canvas = cap | band
cx, cz, hx, hz, r, front, back = C.LAMP; qx, qz = np.abs(u - C.DISC[0]) - (hx - r), np.abs(v - C.DISC[1]) - (hz - r); d = r - np.where((qx > 0) & (qz > 0), np.hypot(qx, qz), np.maximum(qx, qz)); deep = front - back; t = v - C.BAND[1]
H_ += cap * (.0009 * np.exp(-((d - .010) / .0045) ** 2) + .0007 * np.clip(noise(21, 6, 40, 1.) , -1.5, 1.5) * step(d, .004, .03)); H_ += band * (.0016 * np.clip(noise(22, 30, 90, .5), -1.2, 1.2) * step(t, deep - .026, deep - .008) + .0005 * noise(23, 6, 40, 1.)); row = np.exp(-((t - (deep - .010)) / .0012) ** 2) + np.exp(-((t - .010) / .0010) ** 2) * .5; stitch = np.maximum(stitch, band * row * (np.sin(u * 2 * np.pi / .006) * .4 + .6)); slit = band & (np.abs(u - C.BAND[0] - .5 * hx) < .0016) & (t > deep - .024)
H_ += .0006 * hem - .0004 * stitch; soft = noise(5, 4, 30, 1.4); H_ += pvc * .00045 * soft
rib = np.sin(v * 2 * np.pi / .0065) * .6 + np.sin(u * 2 * np.pi / .008) * .4; H_ = np.where(web, .0003 * rib, H_); H_ = np.where(metal, 0, H_).astype(F)
# ---- normals and shade
gy, gx = np.gradient(H_ * PM); grain = noise(13, 200, 400, 0); weave = np.sin(u * 2 * np.pi / .0032) * np.sin(v * 2 * np.pi / .0032); k = np.where(canvas, .10, np.where(pvc, .022, 0)); nx = -gx + k * grain + canvas * .05 * weave; ny = gy + k * noise(14, 200, 400, 0); ln = np.sqrt(nx * nx + ny * ny + 1)
low = np.fft.irfft2(np.fft.rfft2(H_) * np.exp(-2 * (np.pi * .014 * PM / N) ** 2 * (fx ** 2 + fy ** 2) * C.SHEET ** 2), s=(N, N)).astype(F); ao = np.clip(1 + (H_ - low) * 70, .68, 1) - .12 * stitch; ao = np.where(slit, .25, ao)


def save(name, rgb, a): Image.fromarray((np.dstack([rgb, a]) * 255).round().clip(0, 255).astype('uint8'), 'RGBA').save(os.path.join(OUT, f'{C.K}_{name}.tif'), compression='tiff_lzw')


save('Window_Cover_NMO', np.dstack([nx / ln * .5 + .5, -ny / ln * .5 + .5, metal * .85]), np.clip(ao, 0, 1))
# ---- colours: coated cloth in bronze green, pale along the creases, some dust low down; canvas greyer
cloud, blot, fine = noise(1, .5, 8, 1.), noise(2, 8, 60, .8), noise(11, 80, 400, .3); c = np.broadcast_to(np.array([.0560, .0600, .0330], F), (N, N, 3)).copy(); c[canvas] = (.0640, .0680, .0480); c[web] = (.0300, .0310, .0230); c[metal] = (.17, .17, .16)
light = 1 + .05 * cloud + .035 * blot + .03 * fine + np.clip((H_ - low) * 40, -.10, .10); c = c * np.where(metal, 1 + .1 * blot, light)[..., None]; c = c * np.where(web, 1 + .15 * rib, 1)[..., None]
wear = np.clip(np.maximum(wear, hem * step(np.abs(H_ - low), .0002, .0006) * .5) * (.5 + .25 * fine + .15 * blot), 0, .6); c = c + (np.array([.115, .118, .080], F) - c) * (wear * .55)[..., None]
dust = np.clip(low_ * .13 * (1 + .5 * blot) + .025 * np.clip(cloud, 0, 2) * pvc, 0, .3); c = c + (np.array([.110, .095, .070], F) - c) * dust[..., None]; c = c * (1 - .35 * stitch)[..., None]; c[slit] *= .25
if C.LETTERS:      # stencilled in white on the inside
    im = Image.new('L', (N, N)); dr = ImageDraw.Draw(im)
    for q, (x, y) in C.LETTER.items():
        a = C.LETTERS[q][2]; f = ImageFont.truetype('bahnschrift.ttf', int(a * PM * .95)); dr.text(((x + a / 2) * PM, (C.SHEET - y - a / 2) * PM), q, font=f, fill=255, anchor='mm'); dr.rectangle(((x + a * .43) * PM - 1, (C.SHEET - y - a) * PM, (x + a * .43) * PM + 2, (C.SHEET - y - a * .56) * PM), fill=0)
    p = np.array(im, F) / 255 * np.clip(.86 + .10 * blot + .08 * fine, 0, 1); c = c + (.55 - c) * p[..., None]
rough = np.where(canvas, .92, np.where(metal, .45, np.where(web, .85, .60 + .03 * cloud + .10 * wear + .5 * dust)))
save('Window_Cover_BCR', srgb(np.clip(c, 0, 1)), np.clip(rough, 0, 1)); print('COVER sheet, heights %.4f to %.4f m' % (H_.min(), H_.max()))
