"""Unimog_Radio_BCR and _EM: fronts of the sets, screen, signs and papers in the cabin of the command post. The same drawing as in the KAT1's radio cabin (own work), layout in radio_panels.py. Needs numpy and Pillow. Usage: python model/make_radio_textures.py"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.dont_write_bytecode = True; OUT = os.path.join(H, '..', 'addon', 'Assets', 'Vehicles', 'Wheeled', 'Unimog', 'Data'); F = 'float32'


def radio():
    """drawn from scratch: fronts of the sets, screen, signs and papers of the cabin (layout: radio_panels.py). _EM: displays, lamps, screen"""
    import radio_panels as RP
    M = RP.M; im = Image.new('RGB', (M, M), (40, 42, 34)); d = ImageDraw.Draw(im); glow = Image.new('RGB', (M, M)); g = ImageDraw.Draw(glow); rnd = np.random.default_rng(3); fonts = {}
    W, K, OL, BR, GY = (222, 222, 212), (16, 16, 17), (74, 80, 60), (68, 63, 49), (196, 194, 184); RD, GN, YL, OFF = (255, 48, 30), (70, 255, 90), (255, 190, 40), (52, 20, 18)
    def font(s): return fonts.setdefault(int(s), ImageFont.truetype('bahnschrift.ttf', int(s)))
    A = lambda n: RP.AREA[n]
    class At:      # draws in the coordinates of one panel
        def __init__(s, n, fill): s.x, s.y, s.w, s.h = A(n); d.rectangle((s.x, s.y, s.x + s.w - 1, s.y + s.h - 1), fill=fill)
        def t(s, x, y, t, z=24, c=W, a='mm'): d.multiline_text((s.x + x, s.y + y), t, font=font(z), fill=c, anchor=a, align='center', spacing=2)
        def r(s, x0, y0, x1, y1, c=None, o=None, w=3, k=0): d.rounded_rectangle((s.x + x0, s.y + y0, s.x + x1, s.y + y1), k, fill=c, outline=o, width=w)
        def l(s, *q, c=W, w=3): d.line([(s.x + q[i], s.y + q[i + 1]) for i in range(0, len(q), 2)], fill=c, width=w)
        def c(s, x, y, r, c=None, o=None, w=3): d.ellipse((s.x + x - r, s.y + y - r, s.x + x + r, s.y + y + r), fill=c, outline=o, width=w)
        def led(s, x, y, c, on=True, r=9):
            s.c(x, y, r + 6, (30, 31, 30)); s.c(x, y, r, tuple(int(v * (.9 if on else .25)) for v in c))
            if on: g.ellipse((s.x + x - r, s.y + y - r, s.x + x + r, s.y + y + r), fill=c)
        def lit(s, x, y, t, z, c, a='lm'):
            for q in (d, g): q.multiline_text((s.x + x, s.y + y), t, font=ImageFont.truetype('consola.ttf', z), fill=c, anchor=a, spacing=10)
        def screw(s, *q):
            for x, y in q: s.c(x, y, 13, (120, 118, 108)); s.c(x, y, 13, None, (30, 30, 28), 2); a = rnd.uniform(0, 3.14); s.l(x - 9 * math.cos(a), y - 9 * math.sin(a), x + 9 * math.cos(a), y + 9 * math.sin(a), c=(40, 40, 38), w=4)
        def label(s, x, y, t, z=20, bg=(226, 224, 214), c=K): w = font(z).getlength(t) / 2 + 9; s.r(x - w, y - z * .72, x + w, y + z * .72, bg); s.t(x, y, t, z, c)
        def around(s, n, no=2):      # scale and number of every knob and plug
            for i, (k, x, y, r) in enumerate(RP.PARTS[n]):
                if k == 'knob' and r > 20:
                    for a in range(-120, 121, 40): q = math.radians(a); s.l(x + (r + 7) * math.sin(q), y - (r + 7) * math.cos(q), x + (r + 17) * math.sin(q), y - (r + 17) * math.cos(q), w=3)
                if r > 24: s.t(x + (0 if k != 'cap' else -60), y + (r + 30 if k != 'cap' else 0), f"{'S' if k == 'knob' else 'X'}{no}{i + 1:02d}", 19)
    # CTM 250: three modules, displays, keys, dark ground for the cooling fins
    p = At('ctm', BR); [p.l(x, 0, x, 1080, c=(34, 31, 24), w=9) for x in (448, 896)]; [p.l(x + 7, 0, x + 7, 1080, c=(92, 86, 68), w=3) for x in (448, 896)]; p.screw(*[(x, y) for x in (30, 418, 478, 866, 926, 1506) for y in (32, 1048)]); p.r(80, 190, 400, 500, (56, 52, 40), (36, 33, 26), 5, 10)
    for i in range(3): p.led(170 + i * 70, 550, (GN, YL, RD)[i], i == 0)
    p.t(385, 640, 'A / V', 24); p.r(500, 100, 850, 400, (40, 38, 32), (28, 26, 20), 5, 12)
    for y, t in ((180, 'RX LEVEL OK'), (310, ' CTM 250')): p.r(520, y - 45, 830, y + 45, (6, 24, 20), K, 5); p.lit(536, y, t, 44, (70, 255, 150))
    for j, row in enumerate(RP.KEYS):
        for i, t in enumerate(row): p.r(500 + i * 71, 436 + j * 72, 565 + i * 71, 502 + j * 72, (218, 208, 176) if i in (0, 4) or j == 4 else (222, 190, 158), (30, 28, 22), 3, 7); p.t(532 + i * 71, 469 + j * 72, t, 19 if chr(10) in t else 17, K)
    for i in range(5): p.led(530 + i * 60, 832, GN, i in (0, 1, 3), 8)
    p.t(640, 868, '1    2    3    P    ROI', 20); p.r(950, 230, 1490, 690, (40, 37, 29)); p.around('ctm'); p.label(180, 60, '6148', 24); p.label(670, 60, '5820-12-326', 22); p.t(1190, 210, '4X3          4X2          4X1', 20); p.l(950, 1050, 1490, 1050, c=(90, 84, 66))
    # line units: lamps on the right behind a line, groups in brackets
    for n, name, z in (('oa', 'LTU-OA01', 0), ('oe', 'LTU-OE02', 1)):
        p = At(n, OL); p.r(6, 6, 1530, 570, None, (50, 55, 41), 8, 16); p.screw((36, 36), (1500, 36), (36, 540), (1500, 540)); p.l(1190, 50, 1190, 520); p.around(n); p.t(1400, 530, name, 34); p.led(1290, 90, RD); p.led(1290, 260 if not z else 250, RD, not z); p.t(1375, 235, 'ALARM', 24); p.led(1435, 320, GN); p.t(1420, 356, 'BETRIEB', 24)
        if not z:
            for x in (400, 960): p.l(x - 60, 236, x - 60, 214, x - 24, 214); p.l(x + 60, 236, x + 60, 214, x + 24, 214); p.t(x, 214, 'BE' if x < 500 else 'BII', 22); p.t(x + 62, 384, '2/8 Mbit', 18); p.t(x - 62, 384, 'AUS EIN', 18)
            p.r(470, 420, 660, 510, (222, 176, 30), K, 5); p.t(565, 466, 'LASER KLASSE 1', 21, K); p.led(270, 260, GN); p.led(830, 260, GN, False); d.polygon([(p.x + 565 + a, p.y + 110 + b) for a, b in ((0, -44), (48, 38), (-48, 38))], fill=(222, 176, 30), outline=K); p.t(565, 124, '!', 50, K)
        else:
            for i in range(4): p.led(330 + i * 62, 320, (YL, RD, YL, GN)[i], i == 3); p.t(330 + i * 62, 284, f'10-{i + 3}', 20)
            p.t(230, 360, 'RUF', 24); p.l(560, 300, 560, 330, 860, 330, 860, 300); p.t(710, 312, 'SEL', 22); p.led(840, 170, GN); p.led(1100, 170, GN)
    # light grey units of the tower
    for n in ('mux', 'leo'):
        p = At(n, GY); p.r(3, 3, 1533, 437, None, (120, 118, 110), 6); p.screw((30, 40), (30, 400), (1506, 40), (1506, 400), (300, 30), (700, 30), (700, 410)); p.l(1060, 0, 1060, 440, c=(110, 108, 100), w=5); p.l(1200, 0, 1200, 440, c=(110, 108, 100), w=5); p.label(780, 70, 'FMIA 120/240K 01 B 27', 21, (236, 236, 230)); p.r(1260, 60, 1480, 400, (150, 148, 140))
        if n == 'mux':
            p.r(90, 60, 170, 230, K); g.rectangle((p.x + 108, p.y + 90, p.x + 150, p.y + 130), fill=(255, 40, 26)); p.r(108, 90, 150, 130, (240, 50, 36)); p.r(95, 330, 165, 380, K); p.t(130, 408, 'NETZ', 20, K); p.t(330, 185, 'MESS', 20, K)
            for i in range(4): p.r(470 + i * 150, 110, 530 + i * 150, 145, K); p.led(486 + i * 150, 128, RD, True, 7); p.led(514 + i * 150, 128, RD, i % 2 == 0, 7); p.t(500 + i * 150, 172, f'K{i * 30 + 1}-{i * 30 + 30}', 20, K)
        else:
            p.r(80, 60, 330, 390, K); [p.l(96 + i * 20, 72, 96 + i * 20, 378, c=(64, 64, 62), w=7) for i in range(12)]; [(p.led(960, 120 + i * 70, RD, i < 2, 8), p.t(1010, 120 + i * 70, 'ABC'[i], 22, K)) for i in range(3)]
        for i in range(3): p.led(1100, 70 + i * 45, (RD, GN, YL)[i], i == 1, 7); p.led(1230, 60 + i * 40, (GN, RD, YL)[i], i == 0, 7)
        p.t(620, 380, 'STMX 2-8' if n == 'mux' else 'LEON 1-120', 26, (60, 60, 58))
    p = At('cards', (178, 178, 172)); p.r(3, 3, 1533, 637, None, (110, 110, 104), 6)
    for i in range(14): x = 60 + i * 72; p.r(x, 20, x + 68, 610, (206, 204, 196), (120, 118, 110), 3); p.c(x + 34, 150, 9, (80, 78, 70)); p.t(x + 34, 60, f'{i + 1:02d}', 22, K); p.r(x + 16, 520, x + 52, 600, (232, 230, 220), (150, 146, 136), 3); p.l(x + 34, 535, x + 34, 585, c=(214, 110, 40), w=8); p.led(x + 34, 230, GN, i % 5 != 3, 7)
    p.r(1080, 20, 1500, 610, (198, 198, 192), (120, 118, 110), 4); [p.led(1400, 100 + i * 50, (RD, YL, GN)[i], i == 2) for i in range(3)]; p.t(1240, 100, 'STROMVERSORGUNG', 28, K); p.t(1240, 560, '48 V / 60 V', 30, K)
    # screen, keyboard, sets on the desk
    p = At('screen', (8, 16, 12)); g.rectangle((p.x, p.y, p.x + p.w, p.y + p.h), fill=(0, 2, 1)); rows = ['FERNMELDEZENTRALE  VERMITTLUNG 3', '', 'RIVO   PEGEL  BER    BETRIEB', ' 1     -52    10-8   DUPLEX', ' 2     -57    10-7   DUPLEX', ' 3     ---    ---    RESERVE', '', 'NETZ 1  FREI    NETZ 2  BELEGT', 'EINGANG  04     AUSGANG 02', '', '> _']
    for i, t in enumerate(rows): p.lit(50, 60 + i * 64, t, 46, (40, 190, 90))
    p = At('keys', (176, 170, 150))
    for j in range(5):
        for i in range(14): p.r(24 + i * 68, 20 + j * 66, 84 + i * 68, 78 + j * 66, (214, 208, 188) if 0 < i < 12 else (150, 146, 132), (96, 92, 80), 3, 8); j < 4 and 0 < i < 11 and p.t(48 + i * 68, 42 + j * 66, ('1234567890', 'QWERTZUIOP', 'ASDFGHJKL\u00d6', 'YXCVBNM,.-')[j][i - 1], 26, K)
    p.r(228, 284, 696, 342, (214, 208, 188), (96, 92, 80), 3, 8)
    p = At('set1', OL); p.r(6, 6, 994, 474, None, (48, 53, 40), 8, 12); p.screw((34, 34), (966, 34), (34, 446), (966, 446)); p.r(280, 50, 720, 180, (6, 24, 20), K, 8); p.lit(310, 115, '47.250 MHz', 68, (70, 255, 150)); p.around('set1', 4)
    for j in range(3):
        for i in range(5): p.r(290 + i * 86, 220 + j * 74, 366 + i * 86, 284 + j * 74, (214, 206, 180), K, 4, 8); p.t(328 + i * 86, 252 + j * 74, ('123AF', '456BR', '7890#')[j][i], 38, K)
    p.t(130, 440, 'LAUT', 26); p.t(860, 440, 'KANAL', 26)
    p = At('set2', OL); p.r(6, 6, 994, 404, None, (48, 53, 40), 8, 12); p.screw((34, 34), (966, 34), (34, 376), (966, 376)); p.r(80, 70, 740, 340, (24, 25, 24), K, 6, 14); [p.l(100, 90 + i * 30, 720, 90 + i * 30, c=(62, 64, 58), w=12) for i in range(9)]; p.t(880, 330, 'LAUTSPR.', 28); p.led(880, 90, GN)
    # connector strip on the rack posts, distribution board, switch box
    p = At('strip', (78, 74, 62)); p.r(4, 4, 236, 1196, None, (44, 42, 35), 6, 10); p.screw((30, 30), (210, 30), (30, 1170), (210, 1170)); [(p.t(120, 95 + i * 260, f'X{i + 1}', 40), p.r(50, 130 + i * 260, 190, 270 + i * 260, (60, 57, 47))) for i in range(4)]
    p = At('dist', OL); p.r(6, 6, 634, 814, None, (48, 53, 40), 8, 12); p.screw((34, 34), (606, 34), (34, 786), (606, 786)); p.t(320, 60, 'NETZVERTEILUNG', 40)
    for i, u in enumerate(('V', 'A')):
        p.r(70 + i * 260, 110, 310 + i * 260, 300, (232, 230, 218), K, 10); cx = 190 + i * 260; q = math.radians((-12, 14)[i]); p.l(cx, 280, cx + 130 * math.sin(q), 280 - 130 * math.cos(q), c=K, w=5); p.t(cx, 262, u, 30, K)
        for a in range(-45, 46, 15): q = math.radians(a); p.l(cx + 122 * math.sin(q), 280 - 122 * math.cos(q), cx + 142 * math.sin(q), 280 - 142 * math.cos(q), c=K, w=4)
    p.r(60, 350, 580, 520, (28, 29, 28), K, 5, 8)
    for i in range(8): p.r(76 + i * 62, 375, 128 + i * 62, 495, (62, 62, 58), (12, 12, 12), 3, 5); p.r(88 + i * 62, 395, 116 + i * 62, 435, (222, 222, 212)); p.t(102 + i * 62, 545, f'F{i + 1}', 24)
    p.led(120, 640, GN, True, 16); p.led(220, 640, RD, False, 16); p.t(120, 690, 'NETZ', 26); p.t(240, 690, 'STÖRUNG', 24); p.t(540, 720, 'EIN / AUS', 28); p.label(320, 765, '230 V ~  50 Hz', 30)
    p = At('switch', (34, 35, 34)); p.t(240, 70, 'LICHT', 44); [p.led(110 + i * 130, 150, (RD, RD, GN)[i], i != 1, 16) for i in range(3)]
    for j in range(3): p.r(120, 230 + j * 210, 360, 390 + j * 210, (62, 63, 60), K, 6, 14); p.r(150, 250 + j * 210, 330, 310 + j * 210, (92, 93, 88)); p.t(240, 412 + j * 210, ('RAUM', 'TISCH', 'LÜFTER')[j], 28)
    # sign, folders, clock, papers, labels
    p = At('sign', (232, 232, 226)); p.r(250 - 110, 262, 330, 296, K); p.r(338, 262, 372, 296, (180, 60, 30)); p.l(380, 256, 400, 220, 376, 190, 396, 150, c=(90, 90, 90), w=8); p.c(256, 256, 212, None, (206, 30, 26), 44); p.l(116, 116, 396, 396, c=(206, 30, 26), w=44)
    for i, t in enumerate(('DIENST\nVORSCHRIFT', 'FUNK\nUNTERLAGEN', 'KARTEN', 'MELDUNGEN')): p = At(f'spine{i}', (34, 92, 158)); p.r(22, 60, 138, 400, (236, 234, 224), K, 3); q = Image.new('RGB', (330, 108), (236, 234, 224)); ImageDraw.Draw(q).multiline_text((165, 54), t, font=font(38), fill=K, anchor='mm', align='center'); im.paste(q.rotate(90, expand=True), (p.x + 26, p.y + 65)); p.c(80, 560, 34, (20, 20, 22), (150, 150, 150), 10)
    p = At('clock', (232, 232, 226)); p.c(256, 256, 250, (238, 238, 232), K, 14)
    for i in range(60): q = math.radians(i * 6); a = 222; b = 190 if i % 5 == 0 else 208; p.l(256 + a * math.sin(q), 256 - a * math.cos(q), 256 + b * math.sin(q), 256 - b * math.cos(q), c=K, w=10 if i % 5 == 0 else 4); i % 5 == 0 and p.t(256 + 158 * math.sin(q), 256 - 158 * math.cos(q), str(i // 5 or 12), 42, K)
    for a, r, w in ((305, 105, 14), (48, 165, 9)): q = math.radians(a); p.l(256, 256, 256 + r * math.sin(q), 256 - r * math.cos(q), c=K, w=w)
    p.c(256, 256, 16, K)
    for n, t in (('form', 'FERNSPRUCH / FUNKSPRUCH'), ('list', 'BETRIEBSBUCH')):
        p = At(n, (232, 228, 212)); p.t(350, 60, t, 40, K); p.r(40, 110, 660, 950, None, K, 4)
        for i in range(13): p.l(40, 170 + i * 60, 660, 170 + i * 60, c=(90, 90, 88), w=2)
        for x in ((220, 480) if n == 'form' else (150, 290, 540)): p.l(x, 110, x, 650, c=(90, 90, 88), w=2)
        for i in range(8):      # handwriting: nothing to read
            x = 60 + rnd.uniform(0, 20)
            while x < 600 * rnd.uniform(.7, 1): w = rnd.uniform(24, 90); q = np.arange(0, w, 5); p.l(*np.column_stack([x + q, 152 + i * 60 + 9 * np.sin(q * .55 + rnd.uniform(0, 6)) * rnd.uniform(.5, 1.2, len(q))]).ravel(), c=(36, 48, 104), w=3); x += w + 16
    p = At('lamp', (250, 250, 244)); g.rectangle((p.x, p.y, p.x + p.w, p.y + p.h), fill=(255, 250, 236)); p = At('vent', (150, 170, 146)); [p.r(14, 14 + i * 28, 386, 28 + i * 28, (40, 46, 40)) for i in range(8)]
    for i, t in enumerate(RP.TAGS): dark = i < 6; p = At(f'tag{i}', K if dark else (222, 176, 30) if t == 'KC' else (232, 230, 220)); p.t(170, 46, t, 50 if len(t) < 10 else 40, W if dark else K)
    p = At('order', (232, 228, 212)); p.t(209, 40, 'ARBEITSAUFTRAG', 34, K); p.r(24, 74, 394, 560, None, K, 3); [p.l(24, 74 + i * 54, 394, 74 + i * 54, c=(90, 90, 88), w=2) for i in range(1, 9)]; p.l(150, 74, 150, 506, c=(90, 90, 88), w=2)
    for i, t in enumerate(('FAHRZEUG', 'KM-STAND', 'MANGEL', '', '', 'TEILE', '', 'GEPRÜFT')):
        t and p.t(87, 101 + i * 54, t, 20, K); q = np.arange(0, 60 + (i * 67) % 150, 4); p.l(*np.column_stack([164 + q, 103 + i * 54 + 7 * np.sin(q * .55 + i) * (.6 + .4 * np.sin(q * .13 + 2 * i))]).ravel(), c=(36, 48, 104), w=3)
    glow.resize((2048, 2048), Image.LANCZOS).save(os.path.join(OUT, 'Unimog_Radio_EM.tif'), compression='tiff_lzw')
    im = im.resize((2048, 2048), Image.LANCZOS); im.putalpha(125); im.save(os.path.join(OUT, 'Unimog_Radio_BCR.tif'), compression='tiff_lzw'); print('RADIO')


radio()
