"""Guide cross for convoys without lights (Leitkreuz), the same part as on the KAT1 (model/guide_cross.py there). Run by build_unimog.py with its variables.
Measured against the number plate, 520 mm wide [krkw 042, 066, flatbed 294]: plate 235 mm wide with a straight top and round below, bars 213 x 47 mm, clamp with four arms in front. That is 0.885 of the sizes on the KAT1.
It hangs in the middle, 15 cm below the shaft of the coupling, whose jaw hides only the tip of the upper bar."""


def guide_cross(x, y, z, s=1):
    """x, z: middle of the cross; y: rear face of the part that carries it, the cross points to the rear; s: scale"""
    r, h = .135 * s, .130 * s
    prism('Convoy_Shield', [(x - r, z + h), (x - r, z)] + [(x - r * math.cos(a), z - h * math.sin(a)) for a in (math.pi * k / 14 for k in range(1, 14))] + [(x + r, z), (x + r, z + h)], 'y', y - .010, y, GREEN, .002)
    # not called Plate: the wreck leaves out everything with that name
    f, g = y - .014, y - .010; b, l, u = .026 * s, .120 * s, .118 * s
    boxes('Convoy_Cross', [((x - b, x + b), (f, g), (z - u, z + u)), ((x - l, x - b), (f, g), (z - b, z + b)), ((x + b, x + l), (f, g), (z - b, z + b))], mat('Convoy_Tan', (.42, .32, .17), .7), .5)
    lathe('Convoy_Knob', [(.004 * s, -.026), (.016 * s, -.025), (.024 * s, -.016), (.025 * s, 0)], (x, f, z), DARK, 16, 'y')['size'] = .1
    for i, (p, q) in enumerate(((-1, -1), (-1, 1), (1, -1), (1, 1))):
        e = (x + p * .062 * s, f - .008, z + q * .066 * s); tube(f'Convoy_Clamp_{i}', [(x, f - .018, z), (x + p * .045 * s, f - .014, z + q * .048 * s), e], .0055, DARK, res=1)['size'] = .1
        lathe(f'Convoy_Clamp_End_{i}', [(.003, -.012), (.009, -.011), (.009, .008)], e, DARK, 10, 'y')['size'] = .1


guide_cross(0, -2.885, .715, .885)
