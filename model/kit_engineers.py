"""Load of the engineers truck: equipment of a GSI team (Gerätesatz Instandsetzung/Pioniere) in its holders on the flatbed. Run by build_unimog.py after kit_shapes.py, with its variables.
Places after refs/ulrich_pio: right side 052, 053, 068, 070; left side 056 to 060, 045; rear 042, 072, 086. Part: kit_engineers. Names: Kit_..."""
since = names()
# ---- right, rear: rack with the generator on its slide, two tool boxes beside it, lighting set on top [052, 053, 068]
old = names(); RW, RD, RH = .98, .60, .78
for x in (-RW / 2, -.10, RW / 2 - .035):
    for y, v in ((0, 1), (RD, -1)): angle(f'Kit_Rack_Post_{x:.2f}{y}', (x, y, 0), (x, y, RH), (1, 0, 0), (0, v, 0), .035)
prism('Kit_Rack_Shelf', [(0, RH), (RD, RH), (RD, RH + .012), (0, RH + .012)], 'x', -RW / 2, RW / 2, KGREEN); prism('Kit_Rack_Rim', [(-.004, RH - .02), (0, RH - .02), (0, RH + .105), (-.004, RH + .105)], 'x', -RW / 2, RW / 2, KGREEN, .001); prism('Kit_Rack_Rim_Back', [(RD, RH - .02), (RD + .004, RH - .02), (RD + .004, RH + .105), (RD, RH + .105)], 'x', -RW / 2, RW / 2, KGREEN, .001)
for s in (-1, 1): box(f'Kit_Rack_End{s}', sorted((s * RW / 2, s * (RW / 2 + .004))), (0, RD), (RH - .02, RH + .105), KGREEN, .001)
box('Kit_Rack_Wall', (RW / 2 - .002, RW / 2 + .002), (.05, RD), (0, RH), KGREEN, .001); studs('Kit_Rack_Bolts', [((x, -.004, z), (0, -1, 0)) for x in (-RW / 2 + .02, -.08, .1, .3, RW / 2 - .02) for z in (RH, RH + .085)], .007, .005, STEEL, 6, .03)
angle('Kit_Rack_Foot', (-RW / 2, RD, 0), (RW / 2, RD, 0), (0, -1, 0), (0, 0, 1), .035); flatbar('Kit_Rack_Brace', (-RW / 2 + .01, RD - .008, .08), (-.09, RD - .008, RH - .04), .03, .004)
o_ = names(); crate('Kit_Light', .92, .44, .27, KGREEN, .085, handles=((-.27, .42), (.27, .42)), texts=(('light', .10, .84),)); move(o_, T_(0, .07, RH + .012)); ribbon('Kit_Light_Strap', [(-.155, .064, RH + .10), (-.155, .064, RH + .287), (-.155, .515, RH + .287), (-.155, .515, RH + .10)], .035, (1, 0, 0), bpy.data.materials['Strap_Olive'])
# generator 5 kVA: frame .72 x .50 x .60
g = names(); FW, FD, FH = .64, .48, .62
for y in (.0, FD): tube(f'Kit_Gen_Frame{y}', bend([(-FW / 2, y, .05), (-FW / 2, y, FH), (FW / 2, y, FH), (FW / 2, y, .05), (-FW / 2, y, .05), (-FW / 2, y, .3)], .06, 5), .015, KGREEN)
for x in (-FW / 2 + .05, FW / 2 - .05): tube(f'Kit_Gen_Cross{x:.1f}', [(x, 0, FH), (x, FD, FH)], .013, KGREEN); tube(f'Kit_Gen_Skid{x:.1f}', [(x, 0, .05), (x, FD, .05)], .015, KGREEN)
box('Kit_Gen_Plate', (-FW / 2 + .02, FW / 2 - .02), (.05, FD - .05), (.055, .064), DARK, .002)
AX = (0, .24, .195); lathe('Kit_Gen_Alt', [(.05, -.285), (.112, -.285), (.122, -.272), (.122, -.245), (.112, -.240), (.112, -.045), (.124, -.040), (.124, -.012), (.10, .000), (.095, .05)], AX, KGREEN, 36)
v = []; [v.append(((-.236, -.050), (AX[1] + .108 * math.cos(a) - .004, AX[1] + .130 * math.cos(a) + .004), (AX[2] + .118 * math.sin(a) - .003, AX[2] + .118 * math.sin(a) + .003))) for a in (k * math.pi / 18 for k in range(-8, 9))]; v += [((a, b), (2 * AX[1] - q[1], 2 * AX[1] - q[0]), z) for (a, b), q, z in v]; boxes('Kit_Gen_Fins', [(x, sorted(y), z) for x, y, z in v], KGREEN, .15)
lathe('Kit_Gen_Grille', [(r, -.286 - .004 * (k % 2)) for k, r in enumerate((.10, .088, .080, .068, .060, .048, .040, .028, .020, .006))], AX, DARK, 28)
stack('Kit_Gen_Case', [(.075, .10, .24, .085, .10), (.10, .10, .24, .10, .115), (.28, .10, .24, .10, .115), (.31, .10, .24, .080, .09)], BARE, 20)
lathe('Kit_Gen_Blower', [(.06, .150), (.150, .150), (.168, .160), (.172, .185), (.168, .215), (.150, .225), (.140, .222), (.135, .228), (.05, .230)], (0, .24, .250), BARE, 40); boxes('Kit_Gen_Blower_Vanes', [((.226, .234), (.24 + .10 * math.cos(a) - .006, .24 + .10 * math.cos(a) + .006), (.25 + .10 * math.sin(a) - .03, .25 + .10 * math.sin(a) + .03)) for a in (k * math.pi / 8 for k in range(16))], DARK, .06)
lathe('Kit_Gen_Pulley', [(.045, .228), (.052, .234), (.052, .252), (.02, .256)], (0, .24, .250), KGREEN, 20); box('Kit_Gen_Head', (.045, .155), (.18, .30), (.31, .39), BARE, .006); boxes('Kit_Gen_Head_Fins', [((.036, .164), (.170, .310), (.322 + k * .012, .327 + k * .012)) for k in range(6)], BARE, .08)
for x, r, k in ((.085, .078, 0), (.240, .076, 1)):      # two round filters towards the front
    lathe(f'Kit_Gen_Filter{k}', [(r * .72, .012), (r * .72, .004), (r * .86, .0), (r, .008), (r, .10), (r * .9, .108)], (x, -.012, .490), LW if k else BARE, 32, 'y'); lathe(f'Kit_Gen_Filter_Mesh{k}', [(r * .74, .006), (.004, .003)], (x, -.012, .490), LW if k else DARK, 24, 'y')
tube('Kit_Gen_Hose', spline([(.085, .06, .43), (.080, .04, .37), (.115, .05, .30), (.125, .12, .27)], 6), .026, BLACK); lathe('Kit_Gen_Carb', [(.030, -.02), (.034, 0), (.034, .05), (.018, .06)], (.13, .07, .20), BARE, 18, 'z'); tube('Kit_Gen_Pipe', spline([(.24, .06, .42), (.24, .05, .36), (.20, .08, .31)], 5), .010, STEEL)
box('Kit_Gen_Control', (-.300, -.010), (.012, .25), (.350, .595), KBROWN, .006); prism('Kit_Gen_Control_Face', rect((-.294, -.016), (.356, .589), .01), 'y', .007, .014, KGREEN, .001)
for k, (x, z, r) in enumerate(((-.232, .525, .040), (-.242, .418, .030), (-.160, .418, .030), (-.078, .418, .030))): lathe(f'Kit_Gen_Socket{k}', [(r, .010), (r, -.010), (r * 1.08, -.012), (r * 1.08, -.030), (r * .80, -.036), (.004, -.037)], (x, 0, z), KGREEN if k else KBROWN, 22, 'y'); box(f'Kit_Gen_Socket_Hinge{k}', (x - .010, x + .010), (-.030, .008), (z + r * .9, z + r * 1.35), KGREEN, .002)
box('Kit_Gen_Meter', (-.170, -.090), (-.004, .010), (.490, .560), BK, .003); box('Kit_Gen_Meter_Face', (-.163, -.097), (-.006, .0), (.505, .553), LW, .001); small(flatbar('Kit_Gen_Needle', (-.130, -.0068, .508), (-.112, -.0068, .546), .002, .0008, (1, 0, 0), BK, 0), .03); lathe('Kit_Gen_Stop', [(.017, .008), (.017, -.004), (.013, -.014), (.004, -.015)], (-.045, 0, .535), SIGNAL, 16, 'y')
studs('Kit_Gen_Screws', [((x, .007, z), (0, -1, 0)) for x in (-.285, -.200, -.110, -.025) for z in (.365, .580)], .005, .003, STEEL, 8, .02)
stack('Kit_Gen_Tank', [(.405, .165, .33, .14, .10), (.42, .165, .33, .155, .115), (.52, .165, .33, .155, .115), (.545, .165, .33, .135, .095)], KGREEN, 24); lathe('Kit_Gen_Cap', [(.028, .54), (.032, .55), (.032, .566), (.026, .570)], (.10, .33, 0), BK, 18, 'z')
move(g, T_(-.150, .06, .075))
for y in (.05, .55): prism(f'Kit_Slide_{y}', [(-.49, .004), (.14, .004), (.20, .045), (.20, .075), (-.02, .075), (-.08, .045), (-.49, .045)], 'y', y - .022, y + .022, KGREEN, .003)      # rails of the slide, its ramp folded up at the rear
for y in (.06, .53): flatbar(f'Kit_Ramp_{y}', (-.462, y, .05), (-.420, y, .50), .080, .006, (0, 1, 0))
studs('Kit_Slide_Pins', [((x, .026, .052), (0, -1, 0)) for x in (-.40, -.22, .17)], .011, .026, STEEL, 10, .04); flatbar('Kit_Ramp_Tie', (-.455, .02, .34), (-.455, .57, .34), .03, .004)
for z in (0., .36):      # two tool boxes in their frame
    o_ = names(); folding_box(f'Kit_Tools{z}', .225, .44, .265); move(o_, T_(.340, .03, .045 + z)); boxes(f'Kit_Tools_Tray{z}', [((.215, .465), (.0, .50), (.034 + z, .040 + z)), ((.215, .465), (-.004, 0), (.034 + z, .075 + z))], KGREEN)
angle('Kit_Tools_Post', (.215, 0, 0), (.215, 0, .60), (1, 0, 0), (0, 1, 0), .028); put(old, 1, -2.215)
# ---- right, next: two cans below small shelves [052, 068]
old = names()
for x in (-.095, .085): jerrycan(f'Kit_Can{x}', x, .03)
flatbar('Kit_Can_Strap', (-.19, .010, .20), (.19, .010, .20), .032, .004)
for x in (-.19, .186):
    for y in (.02, .40): angle(f'Kit_Can_Post{x}{y}', (x, y, 0), (x, y, .92), (1 if x < 0 else -1, 0, 0), (0, 1 if y < .1 else -1, 0), .026, .003)
for z in (.52, .70, .90): boxes(f'Kit_Can_Shelf{z}', [((-.19, .19), (.02, .024), (z, z + .035)), ((-.19, .19), (.396, .40), (z, z + .035)), ((-.19, -.186), (.02, .40), (z, z + .035)), ((.186, .19), (.02, .40), (z, z + .035))] + ([((-.19, .19), (.02, .40), (z, z + .003))] if z < .8 else []), KGREEN)
for k in range(3): lathe(f'Kit_Lamp{k}', [(.045, 0), (.048, .006), (.048, .022), (.030, .035), (.030, .11), (.024, .118)], (-.115 + k * .115, .15, .523), OR if k == 1 else BK, 18, 'z')
stack('Kit_Rags', [(.703, 0, .20, .12, .12), (.72, 0, .20, .135, .135), (.755, 0, .20, .12, .12), (.768, .01, .20, .08, .09)], use('Cover_Green'), 18); put(old, 1, -1.505)
# ---- right, middle: tall crate, tool crate with pump, cable and flags on top [052, 068, 070]
old = names(); crate('Kit_Tall', .46, .60, .72, KGREEN, 0, handles=((0, .68),)); put(old, 1, -1.040); old = names(); crate('Kit_Tool', .76, .62, .46, KBROWN, .09, handles=((0, .44),), catches=None, texts=(('tools', -.05, .70),)); holder('Kit_Tool_Hold', -.40, .40, .135)
o_ = names(); lathe('Kit_Pump', [(.085, 0), (.090, .004), (.090, .085), (.096, .088), (.096, .125), (.088, .130), (.088, .335), (.092, .340), (.092, .362), (.070, .375), (.030, .380)], (0, 0, 0), KGREEN, 36, 'z'); lathe('Kit_Pump_Foot', [(.0915, .006), (.0915, .080)], (0, 0, 0), BARE, 36, 'z', False); studs('Kit_Pump_Holes', [((.0915 * math.cos(a), .0915 * math.sin(a), z), (math.cos(a), math.sin(a), 0)) for a in (k * math.pi / 14 for k in range(28)) for z in (.022, .043, .064)], .006, .0008, BK, 5, .02); lathe('Kit_Pump_Ring', [(.0965, .088), (.0985, .094), (.0985, .120), (.0965, .125)], (0, 0, 0), BARE, 36, 'z', False)
tube('Kit_Pump_Grip', bend([(-.05, 0, .37), (-.05, 0, .455), (.05, 0, .455), (.05, 0, .37)], .02), .009, STEEL); lathe('Kit_Pump_Outlet', [(.036, .360), (.036, .400), (.044, .403), (.044, .425), (.030, .430)], (.045, .045, 0), BARE, 20, 'z'); tube('Kit_Pump_Lead', spline([(-.03, -.03, .375), (-.06, -.05, .43), (-.13, -.03, .38), (-.15, .02, .20), (-.20, .04, .03)], 6), .007, BLACK)
label('n3', 0, .24, -.089, k=1.3); move(o_, T_(-.02, .15, .462)); loops('Kit_Pump_Coil', (-.22, .24, .475), .115, .008, 7, spread=.07, seed=2); put(old, 1, -.375)
# flags rolled round their staffs, leaning in the corner at the front wall
for k, (y, lean) in enumerate(((.175, .13), (.215, .04))):
    x = .78 + k * .09; a, b = Vector((x, y - lean, ZF + .47)), Vector((x + .03, y, ZF + 1.15)); tube(f'Kit_Flag_Staff{k}', [a, b], .009, DRAWER)
    for i in range(4): stack(f'Kit_Flag{k}{i}', [(0, 0, 0, .030 + .010 * i, .018 + .006 * i), (.05, .006 * (-1) ** i, 0, .040 + .008 * i, .024 + .004 * i), (.098, 0, .004, .038 + .010 * i, .021 + .006 * i)], OR if i % 2 else LW, 10).data.transform(T_(*a.lerp(b, .93 - i * .145)) @ Vector((0, 0, -1)).rotation_difference(a - b).to_matrix().to_4x4() @ Rx(180))
# ---- left, front corner: cable drum, helmets, boots, tripods [060]
old = names(); reel('Kit_Reel'); put(old, -1, .060, .83, turn=6)
def helmet(n, M, shell):
    q = names(); lathe(n + '_Shell', [(.004, .158), (.040, .154), (.078, .138), (.105, .108), (.119, .066), (.122, .030), (.130, .022), (.130, .016), (.118, .018)], (0, 0, 0), shell, 30, 'z', False)
    v = [((.150 - .012 * j) * math.sin(a), -(.150 - .012 * j) * math.cos(a) - .01, .075 - .042 * j) for j in range(5) for a in (math.radians(-62 + 124 * i / 9) for i in range(10))]; o = mesh(n + '_Visor', v, [(j * 10 + i, j * 10 + i + 1, j * 10 + i + 11, j * 10 + i + 10) for j in range(4) for i in range(9)], BK); o.modifiers.new('t', 'SOLIDIFY').thickness = .002
    for s in (-1, 1): lathe(f'{n}_Muff{s}', [(.030, s * .118), (.040, s * .122), (.042, s * .140), (.036, s * .156), (.012, s * .160)], (0, .012, -.030), OR, 22); small(flatbar(f'{n}_Arm{s}', (s * .128, .012, .03), (s * .150, .012, -.03), .016, .003, (0, 1, 0), STEEL), .05)
    move(q, M)


helmet('Kit_Helmet1', T_(-.52, .10, ZF + .055) @ Rz(-70) @ Rx(8), KGREEN); helmet('Kit_Helmet2', T_(-.535, .085, ZF + .215) @ Rz(-95) @ Rx(-6), KGREEN)
for k, (x, y, a) in enumerate(((-.90, -.104, -84), (-.70, -.100, -96))):
    q = names(); stack(f'Kit_Boot{k}', [(.022, 0, -.055, .046, .140), (.050, 0, -.055, .048, .142), (.085, 0, -.040, .047, .122), (.115, 0, -.012, .046, .088), (.150, 0, .010, .046, .062), (.215, 0, .015, .052, .060)], OR, 20); stack(f'Kit_Boot_Leg{k}', [(.214, 0, .015, .0525, .0605), (.31, 0, .015, .060, .066), (.318, 0, .015, .062, .068), (.330, 0, .015, .062, .068), (.330, 0, .015, .054, .060), (.24, 0, .015, .046, .052)], KGREEN, 20); stack(f'Kit_Boot_Sole{k}', [(0, 0, -.052, .046, .142), (.004, 0, -.052, .050, .147), (.024, 0, -.052, .050, .147)], BK, 20); move(q, T_(x, y, ZF) @ Rz(a) @ Matrix.Scale(.86, 4))
for k, x in enumerate((-.985, -.40, -.33)):      # lamp tripods, folded
    a, b = Vector((x, .235, ZF + .01)), Vector((x + .02, .262, ZF + 1.10))
    for i in range(3): d = Vector((.020 * math.cos(i * 2.1), .020 * math.sin(i * 2.1), 0)); tube(f'Kit_Tripod{k}{i}', [a + d, b + d * .6 - Vector((0, 0, .25))], .009, KGREEN); lathe(f'Kit_Tripod_Foot{k}{i}', [(.012, 0), (.013, .035)], a + d, BK, 10, 'z')
    tube(f'Kit_Tripod_Mast{k}', [a.lerp(b, .25), b], .012, STEEL); lathe(f'Kit_Tripod_Collar{k}', [(.034, 0), (.036, .006), (.036, .045), (.030, .050)], a.lerp(b, .74), BK, 14, 'z')
# ---- left, crate of the rock drill with cones on it, warning sign behind [045, 057, 060]
old = names(); crate('Kit_Drill', .56, .62, .42, KGREEN, .10, handles=((0, .56),), catches='sides', texts=(('breaker', 0, .20),)); holder('Kit_Drill_Hold', -.30, .30, .150)
c = names()
for k in range(4): z = k * .038; prism(f'Kit_Cone_Base{k}', rect((-.155, .155), (-.155, .155), .03), 'z_', z, z + .024, OR if k else BK, .004); lathe(f'Kit_Cone_Lip{k}', [(.125, z + .024), (.118, z + .040), (.112, z + .062)], (0, 0, 0), OR, 28, 'z', False)
z = .152; R = lambda h: .112 - .092 * h / .40
for i, (h0, h1, m) in enumerate(((0, .09, OR), (.09, .175, LW), (.175, .245, OR), (.245, .315, LW), (.315, .40, OR))): lathe(f'Kit_Cone{i}', [(R(h0), z - .02 + h0), (R(h1), z - .02 + h1)] + ([(.012, z + .384)] if i == 4 else []), (0, 0, 0), m, 28, 'z', False)
move(c, T_(-.06, .39, .423) @ Rz(12)); put(old, -1, -.440)
q = names(); tri = lambda s, r: fillet([(s * math.sin(a), s * math.cos(a)) for a in (0, 2 * math.pi / 3, -2 * math.pi / 3)], r, 5); prism('Kit_Sign_Board', tri(.365, .035), 'y', 0, .003, BARE); ring('Kit_Sign_Red', tri(.355, .032), tri(.235, .012), 'y', -.0015, .001, SIGNAL); prism('Kit_Sign_White', tri(.24, .012), 'y', -.0012, .001, LW); prism('Kit_Sign_Mark', [(-.017, .115), (.017, .115), (.010, -.015), (-.010, -.015)], 'y', -.0022, 0, BK); lathe('Kit_Sign_Dot', [(.016, -.0022), (.016, 0)], (0, 0, -.052), BK, 16, 'y')
move(q, T_(-.350, .185, ZF + .62) @ Rz(-20) @ Rx(-9))
# ---- left, black tub with hand tools, steel case behind it [057, 058]
old = names(); b = [(-.235, .02), (.235, .02), (.235, .40), (-.235, .40)]; ow = lambda k, z: [(x * k, .21 + (y - .21) * k, z) for x, y in fillet(b, .03, 3)]; n = len(ow(1, 0)); lv = ow(.94, .004) + ow(1, .165) + ow(1.03, .170) + ow(1.03, .178) + ow(.985, .176) + ow(.925, .012)
mesh('Kit_Tub', lv, [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(5) for i in range(n)] + [tuple(range(n)), tuple(range(5 * n, 6 * n))], BK, .002)
flatbar('Kit_Tub_Strap', (-.27, -.012, .13), (.27, -.012, .13), .030, .005)
tool('Kit_Sledge', (.20, .34, .185), (-.15, .10, .10), 'sledge'); tool('Kit_Axe', (-.21, .33, .20), (.12, .15, .09), 'axe'); tool('Kit_Crowbar', (-.22, .20, .195), (.18, .32, .06), 'crowbar'); tool('Kit_Crowbar2', (-.20, .12, .19), (.19, .26, .05), 'crowbar', use('Flap_Blue'))
box('Kit_Case', (-.21, .21), (.43, .62), (.004, .20), BARE, .012); box('Kit_Case_Lid', (-.213, .213), (.427, .623), (.205, .285), BARE, .014); bail('Kit_Case_Grip', 0, .13, y=.43, m=BK); [catch(f'Kit_Case_Catch{s}', s * .14, .205, .428, STEEL) for s in (-1, 1)]; put(old, -1, -1.035)
# ---- left, two upright crates: hoist and breaker [057, 058]
old = names(); crate('Kit_Hoist', .33, .62, .62, KBROWN, .055, handles=((0, .76),), catches='sides', texts=(('hoist', 0, .47),), top=KGREEN); holder('Kit_Hoist_Hold', -.182, .182, .17); put(old, -1, -1.470)
old = names(); crate('Kit_Breaker', .27, .60, .86, KBROWN, 0, handles=((0, .53),), texts=(('hammer', .0, .79, 1),)); flatbar('Kit_Breaker_Strap', (-.150, -.006, .17), (.150, -.006, .17), .030, .005); put(old, -1, -1.795)
# ---- left, rear corner: two saw crates one above the other in a frame [042, 056, 057]
old = names(); SW, SD = .70, .44
crate('Kit_Saw1', SW - .02, SD, .400, KBROWN, .095, handles=((-.20, .60), (.20, .60)), texts=(('saw', 0, .40),)); q = names(); crate('Kit_Saw2', SW - .02, SD, .400, KGREEN, .095, handles=((-.20, .60), (.20, .60)), texts=(('saw', 0, .40),)); label('saw', .02, .10, M=T_(SW / 2 - .01, .22, 0) @ Rz(90)); label('n3', .02, .24, M=T_(SW / 2 - .01, .22, 0) @ Rz(90)); move(q, T_(0, 0, .440))
a = names(); bail('Kit_Saw2_Side', -.10, .62, m=KGREEN); bail('Kit_Saw1_Side', 0, .22, m=KBROWN); move(a, T_(SW / 2 - .01, .22, 0) @ Rz(90))
for x, u in ((-SW / 2 - .005, 1), (SW / 2 + .005, -1)):
    for y, v in ((-.012, 1), (SD + .012, -1)): angle(f'Kit_Saw_Post{x:.1f}{y}', (x, y, 0), (x, y, .66), (u, 0, 0), (0, v, 0), .030, .004)
for z in (.055, .410, .640): boxes(f'Kit_Saw_Frame{z}', [((-SW / 2 - .005, SW / 2 + .005), (-.016, -.012), (z, z + .032)), ((-SW / 2 - .005, SW / 2 + .005), (SD + .012, SD + .016), (z, z + .032)), ((-SW / 2 - .009, -SW / 2 - .005), (-.016, SD + .016), (z, z + .032)), ((SW / 2 + .005, SW / 2 + .009), (-.016, SD + .016), (z, z + .032))], KGREEN)
boxes('Kit_Saw_Shelf', [((-SW / 2, SW / 2), (0, .03), (.432, .437)), ((-SW / 2, SW / 2), (SD - .03, SD), (.432, .437))], KGREEN); put(old, -1, -2.355)
# ---- in the middle, rear: sacks in a strap frame, wire sling; front: low crate with the chain saw [056, 072, 086]
old = names(); sack('Kit_Sack1', (0, .21, 0), (.50, .40, .17), seed=1); sack('Kit_Sack2', (.02, .22, .145), (.46, .37, .15), seed=2); sack('Kit_Sack3', (-.02, .56, 0), (.47, .33, .20), seed=3)
holder('Kit_Sack_Hold', -.285, .285, .120, h=.14); [angle(f'Kit_Sack_Rail{s}', (s * .285, 0, 0), (s * .285, .74, 0), (-s, 0, 0), (0, 0, 1), .030) for s in (-1, 1)]; put(old, 0, -2.660, -.075)
old = names(); crate('Kit_Low', .52, .46, .25, KBROWN, .07, handles=((0, .42),), texts=()); q = names()
prism('Kit_Chainsaw_Body', fillet([(-.20, 0), (.12, 0), (.13, .06), (.10, .13), (-.02, .155), (-.16, .13), (-.20, .08)], .02), 'y', -.055, .055, OR, .012); prism('Kit_Chainsaw_Cover', fillet([(-.03, .01), (.13, .01), (.13, .10), (.0, .11)], .02), 'y', -.085, -.055, BK, .006); prism('Kit_Chainsaw_Bar', fillet([(.08, .035), (.56, .035), (.585, .060), (.56, .092), (.08, .092)], .024), 'y', -.072, -.067, BARE); prism('Kit_Chainsaw_Chain', fillet([(.08, .029), (.56, .029), (.592, .060), (.56, .098), (.08, .098)], .026), 'y', -.0715, -.0675, DARK)
tube('Kit_Chainsaw_Grip', bend([(.02, -.075, .03), (.02, -.082, .20), (.02, .075, .20), (.02, .082, .03)], .035), .011, BK); tube('Kit_Chainsaw_Rear', bend([(-.18, 0, .11), (-.31, 0, .12), (-.33, 0, .02), (-.18, 0, .012)], .03), .014, BK); prism('Kit_Chainsaw_Guard', [(.075, .15), (.10, .15), (.115, .235), (.10, .24)], 'y', -.085, .05, BK, .003); lathe('Kit_Chainsaw_Cap', [(.024, .055), (.026, .062), (.018, .066)], (-.10, 0, .06), BK, 16, 'y'); move(q, T_(-.08, .24, .252) @ Rz(14)); put(old, 0, -.55, 0.0)
for k in range(5):      # wire rope sling, laid double in the front of the gangway
    q = []; r0 = .235 + .013 * (k % 3); [q.append((.0 + r0 * math.cos(a) * 1.0, -.08 + (r0 * .85) * math.sin(a), ZF + .016 + .020 * (k // 2) + .004 * math.sin(a * 3 + k))) for a in (2 * math.pi * i / 40 for i in range(40))]; tube(f'Kit_Sling{k}', q, .010, STEEL if k % 2 else SIGNAL, True, 1)
finish('kit_engineers', since)
