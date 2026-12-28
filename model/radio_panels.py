"""Fronts of the sets in the cabin, after refs/fm2/richtfunk_11 to 14: where each lies in the drawn texture KAT1_Radio and where its knobs, plugs and boxes sit.
make_textures.py draws labels and lamps from this, shelter_room.py puts the solid parts at the same places. Pixels of a sheet of 4096, y downwards."""
M = 4096
AREA = {'ctm': (0, 0, 1536, 1080), 'oa': (0, 1080, 1536, 576), 'oe': (0, 1656, 1536, 576), 'mux': (0, 2232, 1536, 440), 'leo': (0, 2672, 1536, 440), 'cards': (0, 3112, 1536, 640), 'screen': (1560, 0, 1000, 760), 'keys': (1560, 780, 1000, 360), 'sign': (2600, 0, 512, 512),
        'switch': (2600, 540, 480, 900), 'strip': (3140, 0, 240, 1200), 'spine0': (3400, 0, 160, 700), 'spine1': (3560, 0, 160, 700), 'spine2': (3720, 0, 160, 700), 'spine3': (3880, 0, 160, 700), 'dist': (3400, 720, 640, 820), 'lamp': (3140, 1240, 200, 200), 'form': (1560, 1560, 700, 990), 'list': (2290, 1560, 700, 990), 'clock': (3020, 1580, 512, 512),
        'set1': (1560, 2580, 1000, 480), 'set2': (1560, 3080, 1000, 410), 'vent': (3020, 2120, 400, 240)}
TAGS = ['CTM250/1', 'CTM250/2', 'ADA/1', 'LEON/1', 'MUX120/1', 'X55', 'FMIA 120/240K', 'ANTENNE 1', 'ANTENNE 2', 'FERNSPR.', 'NETZ 230V~', 'KC']
# workshop: ten for the bins, eight for the drawers, gas bottles, cans, transport boxes, drill press
TAGS += ['MUTTERN M8', 'MUTTERN M10', 'SCHRAUBEN M8', 'SCHRAUBEN M12', 'SCHEIBEN', 'SPLINTE', 'SCHELLEN', 'SICHERUNGEN', 'LAMPEN 24 V', 'O-RINGE', 'MEISSEL', 'FEILEN', 'ZANGEN', 'GEWINDE', 'BOHRER', 'MESSZEUG', 'NIETEN', 'BITS',
         'SAUERSTOFF', 'ACETYLEN', 'MOTORÖL', 'GETRIEBEÖL', 'BREMSFL.', 'KÜHLMITTEL', 'HYDRAULIKÖL', 'FETT', 'WERKZEUG', 'ABZIEHER', 'BREMSE', 'ELEKTRIK', 'BOHRM. 1']
AREA['order'] = (1560, 3500, 418, 592)      # work order
AREA.update({f'tag{i}': (2620 + i % 4 * 360, 2580 + i // 4 * 110, 340, 90) for i in range(len(TAGS))})
# kind, x, y, radius: knob = black knob with pointer, plug = metal connector with a cable, port = connector with its cap, cap = black socket
PARTS = {
    'ctm': [('knob', 300, 640, 34), ('port', 160, 610, 26), ('port', 160, 700, 26), ('plug', 290, 800, 44), ('plug', 200, 950, 66), ('plug', 640, 960, 66), ('knob', 810, 960, 30), ('plug', 1090, 120, 34), ('port', 1290, 120, 34), ('plug', 1430, 130, 34), ('port', 985, 740, 34), ('plug', 985, 960, 34), ('port', 1290, 1010, 28)],
    'oa': [('plug', 180, 140, 54), ('plug', 760, 140, 54), ('port', 180, 430, 50), ('plug', 760, 430, 50), ('knob', 340, 300, 28), ('knob', 460, 300, 28), ('knob', 900, 300, 28), ('knob', 1020, 300, 28), ('knob', 1290, 190, 24), ('cap', 1290, 380, 28), ('cap', 1290, 470, 28), ('port', 1435, 150, 36), ('knob', 1435, 430, 30)],
    'oe': [('port', 180, 150, 54), ('plug', 700, 150, 54), ('plug', 980, 150, 54), ('knob', 180, 430, 28), ('cap', 280, 430, 24), ('knob', 640, 410, 28), ('knob', 780, 410, 28), ('port', 980, 440, 46), ('knob', 1290, 170, 24), ('cap', 1290, 330, 28), ('cap', 1290, 420, 28), ('port', 1435, 150, 36), ('knob', 1435, 430, 30)],
    'mux': [('knob', 330, 130, 16), ('knob', 1180, 230, 20)], 'leo': [('knob', 1130, 250, 26), ('knob', 1230, 180, 14)], 'cards': [], 'strip': [('plug', 120, 200 + i * 260, 56) for i in range(4)],
    'set1': [('knob', 130, 330, 60), ('knob', 860, 330, 60), ('knob', 860, 130, 34), ('port', 130, 120, 40)], 'set2': [('knob', 880, 210, 44)], 'dist': [('knob', 540, 640, 40)], 'switch': []}
KEYS = [('TEST', 'ECHO\n7', 'DIG\n8', 'S\n9', 'RF'), ('TX', 'BER\n4', 'DATA\n5', 'CONF\n6', 'T'), ('RX', 'STAT\n1', 'TIME\n2', 'CLR\n3', 'E'), ('REM', 'TIC', 'LEVEL\n0', 'URG', 'ENT'), ('ON', 'SWITCH', '', 'PHONE', 'OFF')]


def fraction(name): x, y, w, h = AREA[name]; return x / M, 1 - (y + h) / M, w / M, h / M      # as texture coordinates
