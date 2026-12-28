"""Stencilled words on boxes and walls of the engineers and maintenance trucks, white on a picture of their own. kits.py takes places and sizes from here, make_sign_textures.py draws them.
name: (height of the whole label in metres, lines)"""
LABELS = {
    'saw': (.080, 'SAEGE, KETTEN-|3695-12-164-9986'), 'breaker': (.105, '3820-12-302-0652|BOHRGERAET-|AUFBRECHHAMMER'), 'tools': (.080, 'KASTEN, WERKZEUGAUSSTATTUNG|VERS. NR. 5140-12-187-6318'),
    'hoist': (.088, '5120-12-308-7330|HEBE- UND ZUGGERAET|DRAHTSEIL 80 KG'), 'hammer': (.075, 'AUFBRECHHAMMER|EL., 220 V'), 'pump': (.075, 'TAUCHPUMPE, EL.,|220 V  40 KG'), 'light': (.070, 'BELEUCHTUNGSSATZ|6230-12-190-0342'),
    'n3': (.060, '3'), 'n262': (.060, '262'), 'spares': (.070, 'ERSATZTEILE|U 1300 L'), 'cable': (.050, 'STARTHILFEKABEL 24 V'), 'oil': (.075, 'MOTORENOEL|O-1236'), 'grease': (.045, 'FETT G-403'), 'team': (.090, 'GSI-TRUPP'), 'load': (.040, 'MAX. 150 KG'), 'smoke': (.050, 'FEUER UND RAUCHEN VERBOTEN')}
M = 1024; GAP = 8; PIXELS = 330      # pixels per metre of a label


def layout():
    """name: (x, y, w, h) in pixels, y downwards; widths follow the longest line"""
    out, x, y, row = {}, GAP, GAP, 0
    for n, (h, t) in sorted(LABELS.items(), key=lambda q: -q[1][0]):
        lines = t.split('|'); hp = round(h * PIXELS * 2); line = hp / len(lines); wp = round(max(len(s) for s in lines) * line * .52) + 8
        if x + wp + GAP > M: x, y, row = GAP, y + row + GAP, 0
        out[n] = (x, y, wp, hp); x += wp + GAP; row = max(row, hp)
    if y + row > M: raise SystemExit('stencils do not fit on their picture')
    return out


def place(name):
    """(width, height) in metres and (u, v, du, dv) of a label"""
    x, y, w, h = layout()[name]; return (w / PIXELS / 2, h / PIXELS / 2), (x / M, 1 - (y + h) / M, w / M, h / M)
