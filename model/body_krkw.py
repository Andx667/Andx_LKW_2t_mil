"""The ambulance body (Zeppelin cabin, 3.24 x 2.24 m): shell with the stretchers as plain boxes. Run by build_unimog.py with its variables. Doors, windows, steps and the room follow with step 4 of the plan."""
old = names(); INSIDE = mat('Inside', (.45, .42, .34), .7); BLUE = bpy.data.materials['Light_Blue']
BY, BZ, BX, RX, RZ = (-2.900, .340), (1.127, 2.500), 1.120, .54, 2.830; BFLOOR = 1.172; STRETCHER = {'low': BFLOOR + .36, 'high': BFLOOR + .92}      # surface of the stretchers from photo 212
out = lambda d: [(BX - d, BZ[0] + d * .75), (BX - d, BZ[1] - d * .3), (RX, RZ - d), (-RX, RZ - d), (-BX + d, BZ[1] - d * .3), (-BX + d, BZ[0] + d * .75)]
b = prism('Body', out(0), 'y', *BY, GREEN); cut(b, prism('t', out(.06), 'y', BY[0] - .1, BY[1] - .06), 'DIFFERENCE'); b.data.materials.append(INSIDE)
for p in b.data.polygons:
    if p.center.y > BY[0] + .01 and p.normal.dot(Vector((0, p.center.y if abs(p.normal.y) < .5 else 0, 1.9)) - p.center) > 0 and abs(p.center.x) < BX - .05: p.material_index = 1      # looks inwards
boxes('Body_Beds', [((s * .70 - .27, s * .70 + .27), (-2.60, -.60), (z - .05, z)) for s in (-1, 1) for z in STRETCHER.values()] + [((-.22, .22), (-.20, .25), (BFLOOR, BFLOOR + .42))], DARK)
lathe('Body_Blue_Base', [(.062, 0), (.062, .030), (.056, .036)], (0, -2.80, RZ), DARK, 28, 'z'); lathe('Body_Blue_Light', [(.054, .036), (.055, .05), (.050, .145), (.040, .158), (.005, .162)], (0, -2.80, RZ), BLUE, 28, 'z')
part('krkw', old)
