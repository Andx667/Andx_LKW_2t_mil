"""Draws the textures of the Unimog. Now: Dials, the instruments and labels of the cab, after refs/ulrich_krkw 226, 228, 256, 258; places in atlas.py. Drawn from scratch, nothing is taken out of a photo.
Run: python model/make_textures.py"""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from atlas import ATLAS
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'addon', 'Assets', 'Vehicles', 'Wheeled', 'Unimog', 'Data'); os.makedirs(OUT, exist_ok=True)
M = 4096; W, K, Y, G, OR = (226, 226, 218), (17, 18, 19), (222, 190, 36), (120, 122, 116), (222, 98, 24); im = Image.new('RGB', (M, M), K); d = ImageDraw.Draw(im); FONTS = {}
def font(s): return FONTS.setdefault(int(s), ImageFont.truetype('bahnschrift.ttf', int(s)))
def area(n): x, y, w, h = ATLAS[n]; return x * M, (1 - y - h) * M, w * M, h * M
def text(x, y, t, s, c=W, a='mm'): d.multiline_text((x, y), t, font=font(s), fill=c, anchor=a, align='center', spacing=4)
def at(cx, cy, r, deg): q = math.radians(deg); return cx + r * math.sin(q), cy - r * math.cos(q)      # degrees clockwise from the top
def ticks(cx, cy, r, a0, a1, n, big, c=W, wide=13, long=.13):
    for i in range(n + 1): a = a0 + (a1 - a0) * i / n; k = i % big == 0; d.line((*at(cx, cy, r, a), *at(cx, cy, r * (1 - (long if k else long * .55)), a)), fill=c, width=wide if k else max(wide // 2, 3))


# ---- speed: 0 to 120 km/h over 260 degrees; revolutions: 0 to 30 x 100, green where the engine pulls best
x, y, w, h = area('speed'); cx, cy, r = x + w / 2, y + h / 2, w / 2; ticks(cx, cy, r * .95, -130, 130, 60, 10)
for v in range(0, 121, 20): text(*at(cx, cy, r * .68, -130 + v * 260 / 120), str(v), 124)
text(cx, cy + r * .36, 'km/h', 84); d.rounded_rectangle((cx - 240, cy + r * .50, cx + 240, cy + r * .65), 12, fill=(6, 6, 6), outline=G, width=5)
for i, c in enumerate('048317'): text(cx - 195 + i * 78, cy + r * .575, c, 104, W if i < 5 else OR)
x, y, w, h = area('rpm'); cx, cy, r = x + w / 2, y + h / 2, w / 2; ticks(cx, cy, r * .95, -130, 130, 30, 5)
d.arc((cx - r * .98, cy - r * .98, cx + r * .98, cy + r * .98), -90 - 130 + 13 * 260 / 30, -90 - 130 + 25 * 260 / 30, fill=(40, 132, 66), width=26); d.arc((cx - r * .98, cy - r * .98, cx + r * .98, cy + r * .98), -90 - 130 + 28 * 260 / 30, -90 + 130, fill=(190, 30, 24), width=26)
for v in range(0, 31, 5): text(*at(cx, cy, r * .68, -130 + v * 260 / 30), str(v), 124)
text(cx, cy + r * .36, '1/min\nx 100', 74)
# ---- combined gauge: air pressure in the middle, water temperature left, fuel below; pivots as in cab_interior.py
x, y, w, h = area('combi'); cx, cy, r = x + w / 2, y + h / 2, w / 2; d.ellipse((cx - r * .42, cy - r * .42, cx + r * .42, cy + r * .42), outline=(60, 62, 62), width=6); ticks(cx, cy, r * .39, -130, 130, 20, 4, W, 10, .20)
for v in range(0, 11, 2): text(*at(cx, cy, r * .235, -130 + v * 26), str(v), 58)
text(cx, cy + r * .27, 'bar', 44); px, py = cx - r * .80, cy; ticks(px, py, r * .27, 150, 30, 6, 3, W, 11, .24); d.arc((px - r * .28, py - r * .28, px + r * .28, py + r * .28), -60, -32, fill=(200, 34, 26), width=18)
for s_, t in ((1, '40'), (-1, '120')): text(px + r * .10, py + s_ * r * .33, t, 60)
text(px - r * .02, py + r * .44, '°C', 50); px, py = cx, cy + r * .80; ticks(px, py, r * .27, -60, 60, 4, 2, W, 11, .24)
for s_, t in ((-1, '0'), (1, '1')): text(px + s_ * r * .33, py - r * .08, t, 62)
d.rounded_rectangle((px - 34, py + 60, px + 12, py + 128), 6, outline=Y, width=8); d.line((px + 12, py + 82, px + 32, py + 82, px + 32, py + 122), fill=Y, width=8)
# ---- warning lamps, unlit
x, y, w, h = area('warn'); d.rectangle((x, y, x + w, y + h), fill=(8, 8, 8)); n = 12; cw = w / n; RD, BL, YL, BK = (128, 22, 24), (24, 44, 118), (168, 142, 28), (24, 25, 26)
for i, (c, t) in enumerate(((RD, 'Halten'), (RD, 'axle'), (YL, 'heat'), (RD, 'diff'), (RD, 'diff'), (RD, 'P'), (RD, 'brake'), (RD, 'batt'), (BL, 'beam'), (BK, 'turn'), (BK, 'turn2'), (YL, 'pto'))):
    a, b = x + i * cw + 7, x + (i + 1) * cw - 7; t0, t1 = y + 18, y + h - 18; mx, my, f = (a + b) / 2, (t0 + t1) / 2, (220, 210, 205) if c != YL else (30, 26, 8); d.rounded_rectangle((a, t0, b, t1), 9, fill=c); L = lambda *q, wd=9: d.line([(mx + q[k], my + q[k + 1]) for k in range(0, len(q), 2)], fill=f, width=wd)
    if t == 'Halten': text(mx, my, t, 44, f)
    elif t in ('axle', 'diff'): [L(s * 40, -40, s * 40, 40, wd=15) for s in (-1, 1)]; L(-40, 0, 40, 0); t == 'diff' and d.rectangle((mx - 13, my - 13, mx + 13, my + 13), fill=f)
    elif t in ('P', 'brake'): d.ellipse((mx - 36, my - 36, mx + 36, my + 36), outline=f, width=8); [d.arc((mx - 56, my - 56, mx + 56, my + 56), q - 45, q + 45, fill=f, width=8) for q in (0, 180)]; text(mx, my, 'P' if t == 'P' else '!', 52, f)
    elif t == 'batt': d.rectangle((mx - 46, my - 24, mx + 46, my + 36), outline=f, width=8); L(-30, -36, -14, -36); L(14, -36, 30, -36); L(-32, 6, -12, 6); L(12, 6, 32, 6); L(22, -4, 22, 16)
    elif t == 'beam': d.pieslice((mx - 6, my - 38, mx + 64, my + 38), -90, 90, fill=f); [L(-56, k, -10, k) for k in (-30, -10, 10, 30)]
    elif t.startswith('turn'): [d.polygon([(mx + s * 58, my), (mx + s * 22, my - 30), (mx + s * 22, my - 12), (mx + s * 6, my - 12), (mx + s * 6, my + 12), (mx + s * 22, my + 12), (mx + s * 22, my + 30)], outline=(70, 170, 90), width=6) for s in (-1, 1)]
    elif t == 'heat': [L(k, 34, k + 10, 12, k - 10, -10, k, -34) for k in (-26, 0, 26)]
    else: L(-46, 30, -46, 6, -10, 6, -10, -14, 26, -14, 26, -32, 50, -32)
# ---- heater, card in its holder, small symbols
x, y, w, h = area('heater'); d.rectangle((x, y, x + w, y + h), fill=(22, 23, 24))
for r0 in (.26, .71):
    yy = y + h * r0; d.rounded_rectangle((x + 60, yy - 26, x + w - 60, yy + 26), 20, fill=(4, 4, 4), outline=G, width=5)
    for i in range(17): xx = x + 100 + i * (w - 200) / 16; d.line((xx, yy - 66, xx, yy - 38), fill=W if i % 4 == 0 else G, width=9 if i % 4 == 0 else 5)
    d.polygon([(x + 70, yy + 74), (x + w - 70, yy + 46), (x + w - 70, yy + 74)], fill=(40, 74, 150) if r0 < .5 else (160, 36, 28))
x, y, w, h = area('card'); d.rectangle((x, y, x + w, y + h), fill=(214, 212, 200)); text(x + w / 2, y + 44, 'Reifendruck', 62, K)
for i, (a, b) in enumerate((('Straße', '4,5'), ('Gelände', '3,0'), ('Sand', '2,0'))): text(x + 36, y + 130 + i * 74, a, 54, K, 'lm'); text(x + w - 36, y + 130 + i * 74, b + ' bar', 54, K, 'rm'); d.line((x + 30, y + 168 + i * 74, x + w - 30, y + 168 + i * 74), fill=G, width=4)
text(x + w / 2, y + 410, 'V max 82 km/h', 56, K); d.rectangle((x + 30, y + 470, x + w - 30, y + h - 30), outline=G, width=5); text(x + w / 2, y + (470 + h - 30) / 2, 'Höhe 2,98 m', 52, K)
x, y, w, h = area('wash'); d.rectangle((x, y, x + w, y + h), fill=(18, 92, 62)); cx, cy = x + w / 2, y + h / 2; d.arc((cx - 90, cy - 40, cx + 90, cy + 140), -150, -30, fill=W, width=10); d.line((cx, cy + 60, cx + 40, cy - 30), fill=W, width=10); [d.line((cx + k, cy - 60, cx + k * 1.6, cy - 95), fill=W, width=9) for k in (-34, 0, 34)]
x, y, w, h = area('hazard'); d.rectangle((x, y, x + w, y + h), fill=(170, 22, 20)); cx, cy = x + w / 2, y + h / 2; [d.line([(cx, cy - q), (cx + q * .87, cy + q / 2), (cx - q * .87, cy + q / 2), (cx, cy - q), (cx + q * .87, cy + q / 2)], fill=W, width=11, joint='curve') for q in (82, 46)]
x, y, w, h = area('star'); cx, cy = x + w / 2, y + h / 2; d.rectangle((x, y, x + w, y + h), fill=(12, 12, 13))      # plain three-pointed star as on the hub in the photo
for k in range(3): a = k * 120; d.polygon([at(cx, cy, 118, a), at(cx, cy, 20, a + 60), (cx, cy)], fill=(196, 198, 200)); d.polygon([at(cx, cy, 118, a), at(cx, cy, 20, a - 60), (cx, cy)], fill=(128, 130, 134))
x, y, w, h = area('gears'); d.rectangle((x, y, x + w, y + h), fill=K); [d.line((x + a * w, y + .25 * h, x + a * w, y + .75 * h), fill=W, width=8) for a in (.25, .5, .75)]; d.line((x + .25 * w, y + .5 * h, x + .75 * w, y + .5 * h), fill=W, width=8); [text(x + a * w, y + b * h, t, 44) for a, b, t in ((.25, .13, '1'), (.25, .88, '2'), (.5, .13, '3'), (.5, .88, '4'), (.75, .88, 'R'))]
# ---- type plates on the cheek of the panel
def screws(x, y, w, h, e=26): [(d.ellipse((a - 15, b - 15, a + 15, b + 15), fill=(150, 150, 144)), d.line((a - 10, b - 6, a + 10, b + 6), fill=(60, 60, 58), width=5)) for a in (x + e, x + w - e) for b in ((y + e, y + h - e) if h > 200 else (y + h / 2,))]
x, y, w, h = area('type'); d.rectangle((x, y, x + w, y + h), fill=(12, 12, 13)); d.rectangle((x + 6, y + 6, x + w - 6, y + h - 6), outline=(176, 176, 170), width=6); text(x + w * .27, y + 90, 'UNIMOG', 74); text(x + w * .70, y + 90, 'U 1300 L', 74); d.rectangle((x + 50, y + 150, x + w - 50, y + 236), fill=(168, 168, 162)); text(x + w / 2, y + 193, 'LKW 2 t tmil gl', 62, K)
for i, (a, b) in enumerate((('zul. Gesamtgewicht', '7500'), ('zul. Zuggewicht', '14300'), ('zul. Achslast vorn', '4000'), ('zul. Achslast hinten', '4000'))): yy = y + 300 + i * 86; text(x + 56, yy, a, 46, W, 'lm'); d.rectangle((x + w * .60, yy - 32, x + w - 130, yy + 32), fill=(168, 168, 162)); text(x + w * .60 + 20, yy, b, 52, K, 'lm'); text(x + w - 60, yy, 'kg', 46, W, 'rm')
text(x + w / 2, y + h - 110, 'Baujahr 1986', 56); screws(x, y, w, h, 34)
x, y, w, h = area('supply'); d.rectangle((x, y, x + w, y + h), fill=(12, 12, 13)); d.rectangle((x + 6, y + 6, x + w - 6, y + h - 6), outline=(176, 176, 170), width=8); text(x + w * .30, y + h / 2, 'Versorgungsnummer', 62); d.rectangle((x + w * .56, y + 44, x + w - 70, y + h - 44), fill=(168, 168, 162)); text(x + w * .74, y + h / 2, '2320', 66, K); screws(x, y, w, h, 36)
x, y, w, h = area('depot'); d.rectangle((x, y, x + w, y + h), fill=(26, 24, 24)); d.rectangle((x + 8, y + 8, x + w - 8, y + h - 8), outline=(176, 176, 170), width=5); text(x + w * .32, y + h * .5, 'Instandsetzung\nWerk 2\nMatErhStufe 3', 52); d.rectangle((x + w * .64, y + h * .5, x + w - 34, y + h * .8), fill=(214, 212, 200)); text(x + w * .79, y + h * .65, '11/05', 48, K)
# ---- what glows of them: marks of the gauges, warning lamps as they look when lit
glow = Image.new('RGB', im.size)
for n, k in (('combi', 1), ('speed', 1), ('rpm', 1), ('warn', 1.2)):
    q = [int(v) for v in area(n)]; box = (q[0], q[1], q[0] + q[2], q[1] + q[3]); p = im.crop(box); mask = np.asarray(p).max(axis=2) > 62; glow.paste(Image.fromarray((np.clip(np.asarray(p).astype(float) * k, 0, 255) * mask[..., None]).astype(np.uint8)), box)
glow.resize((2048, 2048), Image.LANCZOS).save(os.path.join(OUT, 'Unimog_Dials_EM.tif'), compression='tiff_lzw')
im = im.resize((2048, 2048), Image.LANCZOS); im.putalpha(110); im.save(os.path.join(OUT, 'Unimog_Dials_BCR.tif'), compression='tiff_lzw'); print('DIALS')
