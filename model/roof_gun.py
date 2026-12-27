"""MG3 of the co-driver: gun with cradle and belt box, ring with what turns on it. Run by build_unimog.py with its variables, after cab_variants.py (hatch, hood and frame below the ring).
The gun is the one of Andx' KAT1 (its roof_gun.py); cradle, box, butt, fork, gun rest and back rest are new after the close-ups of the ring in refs/ulrich_flatbed [133-139, 189-197].
Names: Mount_Base_ stays, Mount_Ring_ turns, Mount_Jaw_ swings and Mount_Pitch_ and MG3_ go up and down with the gun. The gun stands where its photos show it, 0.64 m from the muzzle to the post."""
from mathutils import Euler
GUNB = mat('Gun_Black', (.021, .0215, .023), .5); GUNS = mat('Gun_Steel', (.16, .16, .155), .35); BRASS = mat('Gun_Brass', (.42, .26, .09), .35); COPPER = mat('Gun_Copper', (.36, .15, .07), .35)
RT = RINGZ + .055; JAW = Vector((HX, HY + .50, RINGZ + .273)); GY, GZ = JAW.y - .148, JAW.z + .052; since = names()      # top of the ring, pivot of the gun, weapon mount and bore


def mg3(tx, y0, Z0):
    """after model/fennek_guns.py of the Fennek; bore axis = +Y, belt from the left"""
    GB, GS, GP, CB, CC = GUNB, GUNS, BLACK, BRASS, COPPER; make, turn, sweep = globals()['mesh'], globals()['lathe'], globals()['tube']

    def mesh(name, v, f, m, bevel=0): return make(name, v, f, m, bevel)
    def move(o, c, rot):
        if rot: o.data.transform(Matrix.Translation(c) @ Matrix.LocRotScale(None, Euler(rot), None) @ Matrix.Translation(-Vector(c)))
        return o
    def box(name, c, s, m=GREEN, bevel=.003, rot=None): return move(globals()['box'](name, *((c[i] - s[i] / 2, c[i] + s[i] / 2) for i in range(3)), m, bevel), c, rot)
    def prof(name, x0, x1, pts, m, bevel=.003): return prism(name, pts, 'x', x0, x1, m, bevel)
    def lathe(name, pr, axis, c, m, n=24, rot=None, caps=True): return move(turn(name, pr, c, m, n, axis, caps), c, rot)
    def cyl(name, r, h, axis, c, m, n=16): return lathe(name, [(r, -h / 2), (r, h / 2)], axis, c, m, n)
    def fillet(pts, rad): return bend(pts, rad)
    def tube(name, pts, r, m, n=8): return sweep(name, pts, r, m, res=1)
    def sect(name,y_0,y_1,pts,m,bevel=.0015):
        """(x,z) outline between two y"""
        k=len(pts); return mesh(name,[(x,y,z) for y in(y_0,y_1) for x,z in pts],[tuple(range(k)),tuple(range(k,2*k))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)],m,bevel=bevel)
    def rbox(w,h,r,n=3,cx=0,cz=0):
        """outline of a rounded rectangle"""
        return [(cx+sx_*(w/2-r)+r*math.cos(a),cz+sz_*(h/2-r)+r*math.sin(a)) for sx_,sz_,q in((1,1,0),(-1,1,1),(-1,-1,2),(1,-1,3)) for a in((q+i/n)*math.pi/2 for i in range(n+1))]
    def perf(name,surf,nu,nv,du,dv,hole,m,depth=.003,stagger=False,skip=()):
        """sheet with real holes: surf(u,v,d) gives the point at depth d; hole=(half length u, half length v, corner radius); without a radius the ends are round"""
        v=[];f=[]; sq=[(1,0),(1,.5),(1,1),(.5,1),(0,1),(-.5,1),(-1,1),(-1,.5),(-1,0),(-1,-.5),(-1,-1),(-.5,-1),(0,-1),(.5,-1),(1,-1),(1,-.5)]; hu,hv=hole[:2]; r=hole[2] if len(hole)>2 else min(hu,hv)
        for j in range(nv):
            for i in range(nu):
                cu=(i+.5+(.5 if stagger and j%2 else 0))*du; cv=(j+.5)*dv; k=len(v); full=(i,j) in skip
                for a,b in sq: v.append(surf(cu+a*du/2,cv+b*dv/2,0))
                if full: f.append(tuple(range(k,k+16))); continue
                H=[]
                for q in range(16):
                    c,s=math.cos(q*math.pi/8),math.sin(q*math.pi/8); H.append((cu+c*r+(hu-r)*(0 if abs(c)<1e-6 else math.copysign(1,c)),cv+s*r+(hv-r)*(0 if abs(s)<1e-6 else math.copysign(1,s))))
                for d in(0,depth): v+=[surf(a,b,d) for a,b in H]
                for q in range(16): p=(q+1)%16; f+=[(k+q,k+p,k+16+p,k+16+q),(k+16+q,k+16+p,k+32+p,k+32+q)]
        o=mesh(name,v,f,m); return o
    def outward(o,axis):
        """recalculated normals of an open sheet may point inwards: turn them away from the axis"""
        s=sum((p.center-axis(p.center)).dot(p.normal)*p.area for p in o.data.polygons)
        if s<0: o.data.flip_normals()
        for p in o.data.polygons: p.use_smooth=True
        o.data.set_sharp_from_angle(angle=math.radians(35)); return o
    def round_belt(p,pts,cal,n0=0):
        """linked cartridges lying across the belt; pts = (x,z) of every round, y = rear end of the cases"""
        y,L_,R,B_=cal; nk=R*.62
        for i,(x,z) in enumerate(pts):
            lathe('%s_Round_%d'%(p,i+n0),[(0,0),(R*.86,0),(R,.0015),(R*.97,L_*.76),(nk,L_*.86),(nk,L_)],'y',(x,y,z),CB,10); lathe('%s_Tip_%d'%(p,i+n0),[(nk*.94,L_),(nk*.9,L_+(B_-L_)*.35),(nk*.5,L_+(B_-L_)*.8),(0,B_)],'y',(x,y,z),CC,8)
            for q,(a,b) in enumerate(((.22,.40),(.52,.66))): lathe('%s_Link_%d_%d'%(p,i+n0,q),[(R*1.0,L_*a),(R*1.13,L_*a),(R*1.13,L_*b),(R*1.0,L_*b)],'y',(x,y,z),GB,8,caps=False)
    def rivets(p,X_,pts,r=.0042,m=None):
        for i,(y,z) in enumerate(pts):
            for s in(-1,1): lathe('%s_Rivet_%d_%d'%(p,i,s+1),[(r,0),(r*.8,r*.35),(0,r*.5)],'x',(tx+s*X_,y,z),m or GB,8,rot=(0,0,math.pi if s<0 else 0))
    P='MG3_'; Y=y0; Z=Z0; n=lambda s:P+s
    sect(n('Receiver'),Y-.235,Y+.150,[(tx-.027,Z-.052),(tx+.027,Z-.052),(tx+.031,Z-.046),(tx+.031,Z-.018),(tx+.027,Z-.012),(tx+.027,Z+.006),(tx+.031,Z+.012),(tx+.031,Z+.026),(tx-.031,Z+.026),(tx-.031,Z+.012),(tx-.027,Z+.006),(tx-.027,Z-.012),(tx-.031,Z-.018),(tx-.031,Z-.046)],GB,.0018)
    # cover: narrow at the latch, wide over the feed
    prof(n('Cover'),tx-.024,tx+.024,[(Y-.205,Z+.026),(Y+.146,Z+.026),(Y+.146,Z+.048),(Y+.120,Z+.057),(Y-.050,Z+.061),(Y-.190,Z+.052),(Y-.205,Z+.044)],GB,.004); prof(n('Cover_Feed'),tx-.041,tx+.036,[(Y-.005,Z+.024),(Y+.142,Z+.024),(Y+.142,Z+.043),(Y+.120,Z+.051),(Y+.020,Z+.051),(Y-.005,Z+.043)],GB,.003)
    prof(n('Cover_Rib'),tx-.006,tx+.006,[(Y-.180,Z+.050),(Y+.110,Z+.056),(Y+.100,Z+.064),(Y-.050,Z+.067),(Y-.170,Z+.058)],GB,.0015); box(n('Cover_Latch'),(tx,Y-.206,Z+.036),(.052,.016,.020),GB,.003); cyl(n('Cover_Hinge'),.0075,.074,'x',(tx,Y+.152,Z+.036),GB,14); cyl(n('Cover_Hinge_End'),.0045,.082,'x',(tx,Y+.152,Z+.036),GS,10)
    # buffer housing instead of the stock, trigger unit below
    lathe(n('Buffer'),[(0,-.075),(.019,-.075),(.024,-.070),(.024,-.048),(.0275,-.044),(.0275,0),(0,0)],'y',(tx,Y-.235,Z-.012),GB,22); box(n('Buffer_Catch'),(tx,Y-.258,Z-.044),(.020,.030,.010),GS,.002)
    prof(n('Trigger_Box'),tx-.016,tx+.016,[(Y-.205,Z-.052),(Y-.070,Z-.052),(Y-.078,Z-.074),(Y-.150,Z-.080),(Y-.205,Z-.068)],GB,.003)
    # feed on the left, ejection below, charging slide on the right
    prof(n('Feed_Tray'),tx-.074,tx-.029,[(Y+.010,Z+.006),(Y+.125,Z+.006),(Y+.125,Z+.011),(Y+.010,Z+.011)],GB,.001); box(n('Feed_Mouth'),(tx-.0316,Y+.068,Z+.018),(.0015,.110,.014),GP,0)
    for s in(-1,1): box(n('Feed_Side_%d'%(s+1)),(tx-.052,Y+.0675+s*.058,Z+.016),(.044,.003,.020),GB,.0008)
    box(n('Slide_Slot'),(tx+.0274,Y-.045,Z-.003),(.0012,.230,.011),GP,0); prof(n('Slide'),tx+.028,tx+.036,[(Y+.020,Z-.012),(Y+.110,Z-.012),(Y+.110,Z+.006),(Y+.020,Z+.006)],GB,.0015); tube(n('Charger'),fillet([(tx+.034,Y+.034,Z-.003),(tx+.066,Y+.034,Z-.003),(tx+.082,Y+.046,Z-.003)],.010),.0062,GB,10); lathe(n('Charger_Knob'),[(0,-.014),(.0085,-.012),(.0100,0),(.0085,.012),(0,.014)],'y',(tx+.083,Y+.052,Z-.003),GP,12)
    rivets(P+'A',.0312,[(Y-.215+.052*i,Z-.033) for i in range(7)]+[(Y-.215,Z+.019),(Y-.12,Z+.019)],.0034)
    # jacket: one thick-walled housing [133, 137, 193]: six long holes and a round one on the left, on top and below, one long opening on the right for the barrel change; the front tapers to a round neck
    ya, L_ = Y + .152, .496; YS = Y + .599; T = .0034      # YS: front sight, all places along the jacket were measured from it
    ST = [(ya, .0250, .0270, .0095), (YS + .014, .0250, .0270, .0095), (YS + .024, .0243, .0262, .0110), (YS + .038, .0215, .0225, .0150), (YS + .048, .0195, .0200, .0185), (YS + .056, .0192, .0192, .0190)]; q_ = 5
    ring_ = lambda y, w, h, r, d: [(tx + x, y, Z + z) for x, z in rbox(2 * (w - d), 2 * (h - d), max(r - d, .001), q_)]
    k = 4 * (q_ + 1); v = [c for d in (0, T) for st in ST for c in ring_(*st, d)]; m_ = len(ST); f = []
    for i in range(m_ - 1):
        for j in range(k): e, g = i * k + j, i * k + (j + 1) % k; f += [(e, g, g + k, e + k), (m_ * k + e, m_ * k + e + k, m_ * k + g + k, m_ * k + g)]
    for i in (0, m_ - 1): f += [(i * k + j, i * k + (j + 1) % k, (m_ + i) * k + (j + 1) % k, (m_ + i) * k + j) for j in range(k)]
    jacket = mesh(n('Jacket'), v, f, GB); cv, cf = [], []

    def cut(axis, lo, hi, y_0, y_1, c, r, seg=8):
        """long hole with round ends through one wall: axis x or z from lo to hi, along the gun from y_0 to y_1, c = middle across"""
        o_ = [(y_1 - r + r * math.sin(a), c + r * math.cos(a)) for a in (math.pi * i / seg for i in range(seg + 1))] + [(y_0 + r - r * math.sin(a), c - r * math.cos(a)) for a in (math.pi * i / seg for i in range(seg + 1))]
        o_ = [p_ for i, p_ in enumerate(o_) if math.dist(p_, o_[i - 1]) > 1e-5]; e = len(o_); at = len(cv); cv.extend((tx + h_, y, Z + u) if axis == 'x' else (tx + u, y, Z + h_) for h_ in (lo, hi) for y, u in o_)
        cf.extend([tuple(at + i for i in range(e)), tuple(at + e + i for i in range(e))] + [(at + i, at + (i + 1) % e, at + e + (i + 1) % e, at + e + i) for i in range(e)])
    for i in range(6):
        y_1 = YS - .029 - .056 * i; cut('x', -.040, -.012, y_1 - .0445, y_1, .003, .0088)
        if i < 5: cut('z', .014, .040, y_1 - .0445, y_1, 0, .0072)
        cut('z', -.040, -.014, y_1 - .0445, y_1, 0, .0072)
    cut('x', -.040, -.012, YS - .0165, YS + .0005, .003, .0085); cut('x', .012, .040, Y + .192, YS + .027, .002, .0136, 12)
    tool = mesh(n('Cutter'), cv, cf, GB); mo = jacket.modifiers.new('Cut', 'BOOLEAN'); mo.object = tool; mo.solver = 'EXACT'; mo = jacket.modifiers.new('Edge', 'BEVEL'); mo.width = .0007; mo.segments = 2; mo.limit_method = 'ANGLE'; mo.angle_limit = math.radians(50)
    bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(jacket.evaluated_get(bpy.context.evaluated_depsgraph_get())); jacket.modifiers.clear(); jacket.data = me; bpy.data.objects.remove(tool)
    for q in me.polygons: q.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(38)); print('JACKET', len(me.polygons), 'faces')
    sect(n('Jacket_Rear'), ya - .004, ya + .012, [(tx + x, Z + z) for x, z in rbox(.0540, .0580, .0100)], GB, .0015)
    for i, z in enumerate((-.0170, .0225)): box(n('Jacket_Clip_%d' % i), (tx + .0252, (Y + .169) + .068, Z + z), (.0016, .014, .0080), GB, .0006)      # joints of the inserted guide above and below the opening
    box(n('Jacket_Catch'), (tx - .0255, (Y + .169) + .058, Z + .001), (.0020, .009, .022), GB, .0006); lathe(n('Jacket_Catch_Pin'), [(.0052, 0), (.0040, -.0016), (0, -.0020)], 'x', (tx - .0250, (Y + .169) + .045, Z + .001), GB, 12)
    prof(n('Barrel_Lever'), tx + .0275, tx + .0365, bend([(Y + .114, Z - .012), (Y + .180, Z - .012), (Y + .180, Z + .012), (Y + .114, Z + .016)], .006), GB, .0015); lathe(n('Barrel_Lever_Pin'), [(.0088, 0), (.0088, .0035), (.0060, .0050), (0, .0052)], 'x', (tx + .0360, Y + .167, Z + .001), GB, 18)
    box(n('Bipod_Lug'),(tx,ya+L_-.045,Z-.032),(.030,.034,.014),GB,.002); cyl(n('Bipod_Pin'),.0055,.040,'x',(tx,ya+L_-.045,Z-.034),GS,10)
    # sights in use, after the Bundeswehr's close-ups (refs/SOURCES.md): radius .430, line .088 above the bore, notch and bead a little wider than the real ones to be seen on a screen
    YR = Y + .169; YF = YR + .430; ZS = .088
    prof(n('Rear_Ramp'), tx - .0125, tx + .0125, [(YR + .008, Z + .025), (YR + .135, Z + .025), (YR + .135, Z + .035), (YR + .095, Z + .040), (YR + .008, Z + .045)], GB, .0012)
    prof(n('Rear_Leaf'), tx - .0085, tx + .0085, [(YR + .002, Z + .0500), (YR + .098, Z + .0415), (YR + .098, Z + .0455), (YR + .002, Z + .0545)], GB, .0006); cyl(n('Rear_Hinge'), .0045, .030, 'x', (tx, YR + .096, Z + .042), GS, 12)
    cyl(n('Rear_Knobs'), .0062, .038, 'x', (tx, YR + .012, Z + .051), GS, 16)
    h = [(.0050, .050), (.0050, .066), (.0062, .073), (.0105, .080), (.0110, ZS), (.0027, ZS)]; sect(n('Rear_Notch'), YR - .0025, YR + .0025, [(tx + x, Z + z) for x, z in h + [(0, ZS - .0048)] + [(-x, z) for x, z in h[::-1]]], GB, 0)
    # anti-aircraft sight folded down under its plate
    k = [(.105, .010), (.135, .012), (.158, .028), (.190, .030), (.213, .015), (.224, .013)]; o = [(tx + w_, YR + y) for y, w_ in k] + [(tx - w_, YR + y) for y, w_ in k[::-1]]; c = len(o)
    mesh(n('AA_Sight'), [(x, y, Z + z) for z in (.0415, .0455) for x, y in o], [tuple(range(c))[::-1], tuple(range(c, 2 * c))] + [(i, (i + 1) % c, (i + 1) % c + c, i + c) for i in range(c)], GB, bevel=.001)
    # front: folding stem without ears, bead shaped like a roof
    prof(n('Front_Base'), tx - .011, tx + .011, [(YF - .022, Z + .026), (YF + .062, Z + .026), (YF + .062, Z + .031), (YF + .012, Z + .036), (YF - .010, Z + .036)], GB, .0015)
    prof(n('Front_Stem'), tx - .0050, tx + .0050, [(YF - .007, Z + .034), (YF + .007, Z + .034), (YF + .005, Z + .074), (YF - .005, Z + .074)], GB, .0008); box(n('Front_Head'), (tx, YF, Z + .0755), (.0130, .0125, .006), GB, .0008)
    sect(n('Front_Bead'), YF - .0055, YF + .0055, [(tx + x, Z + z) for x, z in ((-.0045, .078), (.0045, .078), (.0010, ZS), (-.0010, ZS))], GB, 0)
    # barrel and recoil booster with its slots
    lathe(n('Barrel'),[(0,0),(.0150,0),(.0150,.10),(.0125,.16),(.0115,.555),(0,.555)],'y',(tx,ya+.01,Z),GB,24)
    # muzzle: neck, knurled nut with gas holes, slim flared flash hider [137, 193]; the outline starts at the neck of the jacket
    ye = YS + .056; lathe(n('Neck'), [(.0150, -.004), (.0178, -.002), (.0178, .009), (.0150, .009)], 'y', (tx, ye, Z), GB, 28, caps=False)
    lathe(n('Booster'), [(.0150, .006), (.0225, .006), (.0238, .008), (.0238, .026), (.0222, .0275), (.0222, .031), (.0236, .0325), (.0236, .041), (.0215, .048), (.0150, .057), (.0108, .066), (.0104, .074), (.0128, .098), (.0162, .131), (.0148, .131), (.0110, .100), (.0050, .078), (.0045, .060), (0, .060)], 'y', (tx, ye, Z), GB, 32)
    for i in range(32): a = math.pi * i / 16; box(n('Booster_Slot_K%d' % i), (tx + .0237 * math.cos(a), ye + .017, Z + .0237 * math.sin(a)), (.0009, .016, .0018), GB, 0, rot=(0, -a, 0))
    for i in range(8): a = math.pi * i / 4 + .2; box(n('Booster_Slot_%d' % i), (tx + .0232 * math.cos(a), ye + .037, Z + .0232 * math.sin(a)), (.0012, .0046, .0046), GP, .0006, rot=(0, -a, 0))
    # cradle: channel under the jacket, two curved arms that hold the gun behind the post [137, 193]
    for s in (-1, 1):
        prof(n('Cradle_Side_%d' % (s + 1)), *sorted((tx + s * .0275, tx + s * .0315)), [(Y + .090, Z - .046), (Y + .345, Z - .046), (Y + .352, Z - .052), (Y + .352, Z - .080), (Y + .345, Z - .088), (Y + .105, Z - .094), (Y + .090, Z - .086)], GREEN, .0012)
        prof(n('Cradle_Arm_%d' % (s + 1)), *sorted((tx + s * .0320, tx + s * .0355)), [(Y + .165, Z - .040), (Y + .165, Z - .088), (Y + .080, Z - .090)] + [(Y + .080 - .046 * math.sin(a), Z - .136 + .046 * math.cos(a)) for a in (k * math.pi / 12 for k in range(1, 7))] + [(Y + .034, Z - .146), (Y - .010, Z - .146)] + [(Y + .072 - .082 * math.cos(a), Z - .128 + .082 * math.sin(a)) for a in (k * math.pi / 14 for k in range(1, 6))] + [(Y + .060, Z - .040)], GREEN, .0012)
        cyl(n('Cradle_Pin_%d' % (s + 1)), .0085, .012, 'x', (tx + s * .039, Y + .148, Z - .062), GS, 14); cyl(n('Cradle_Rivet_%d' % (s + 1)), .007, .004, 'x', (tx + s * .033, Y + .250, Z - .066), GS, 12)
    box(n('Cradle_Top'), (tx, Y + .218, Z - .048), (.056, .254, .004), GREEN, .001); box(n('Cradle_Lip'), (tx, Y + .356, Z - .088), (.066, .016, .005), GREEN, .001); cyl(n('Cradle_Bar'), .006, .070, 'x', (tx, Y + .345, Z - .083), GREEN, 10)
    for k, y in enumerate((-.002, .030)): cyl(n('Cradle_Bolt_%d' % k), .005, .078, 'x', (tx, Y + y + .004, Z - .122 + .035 * k), GS, 10)
    lathe(n('Damper'), [(0, 0), (.011, 0), (.011, .10), (.006, .104), (.006, .19), (0, .19)], 'y', (tx, Y + .125, Z - .070), GB, 14); lathe(n('Damper_Spring'), [q for i in range(9) for q in ((.0066, .108 + .0085 * i), (.0100, .1108 + .0085 * i), (.0100, .1130 + .0085 * i))] + [(.0066, .19)], 'y', (tx, Y + .125, Z - .070), GS, 12, caps=False)
    # ribbed box for the belt, close to the feed, on a plate with a handle [135, 139, 137]
    x0, x1, y_0, y_1, z0, z1 = tx - .232, tx - .072, Y - .004, Y + .122, Z - .208, Z - .058
    for k, (a, b) in enumerate((((x0, x0 + .003), (y_0, y_1)), ((x1 - .003, x1), (y_0, y_1)), ((x0, x1), (y_0, y_0 + .003)), ((x0, x1), (y_1 - .003, y_1)))): globals()['box'](n('Box_Wall_%d' % k), a, b, (z0, z1), GP, .0008)
    globals()['box'](n('Box_Floor'), (x0, x1), (y_0, y_1), (z0, z0 + .06), GP, .001); q = []
    for k in range(11): x = x0 + .010 + (x1 - x0 - .020) * k / 10; q += [((x - .0035, x + .0035), (y_1, y_1 + .003), (z0 + .008, z1 - .010)), ((x - .0035, x + .0035), (y_0 - .003, y_0), (z0 + .008, z1 - .010))]
    for k in range(8): y = y_0 + .012 + (y_1 - y_0 - .024) * k / 7; q += [((x0 - .003, x0), (y - .0035, y + .0035), (z0 + .008, z1 - .010)), ((x1, x1 + .003), (y - .0035, y + .0035), (z0 + .008, z1 - .010))]
    boxes(n('Box_Ribs'), q, GP, .3); globals()['box'](n('Box_Lid'), (x0 - .014, x0 + .058), (y_0 - .005, y_1 + .005), (z1, z1 + .008), GP, .002); boxes(n('Box_Rim'), [((x0 + .058, x1 + .004), (a - .003, a + .005), (z1 - .001, z1 + .006)) for a in (y_0 - .002, y_1 - .001)], GP, .3)
    tube(n('Box_Handle'), fillet([(x0 - .010, Y + .030, z1 + .006), (x0 - .022, Y + .030, z1 - .012), (x0 - .022, Y + .088, z1 - .012), (x0 - .010, Y + .088, z1 + .006)], .008), .0032, GS); boxes(n('Box_Holder'), [((x1 - .010, tx - .032), (Y + .030, Y + .088), (Z - .056, Z - .051)), ((x1, x1 + .004), (Y + .030, Y + .088), (Z - .100, Z - .051))], GREEN, .3)
    round_belt('MG3', [(tx - .040 - .0140 * i, Z + .0195 - .0011 * i * i) for i in range(7)] + [(tx - x, Z - z) for x, z in ((.1360, .032), (.1440, .0445), (.1485, .0585), (.1500, .0730), (.1500, .0875))] + [(tx - .098 - .0142 * i, Z - .131) for i in range(9)], (Y + .026, .051, .0060, .071))      # over the edge into the box; folded belt lying in it
    # pistol grip and stock, which the Fennek's station does without
    prof(n('Grip'), tx - .014, tx + .014, [(Y - .128, Z - .076), (Y - .172, Z - .078), (Y - .212, Z - .172), (Y - .205, Z - .182), (Y - .172, Z - .182), (Y - .164, Z - .172)], GP, .006)
    prof(n('Trigger'), tx - .004, tx + .004, [(Y - .098, Z - .076), (Y - .106, Z - .076), (Y - .116, Z - .112), (Y - .108, Z - .110)], GS, .001)
    tube(n('Guard'), fillet([(tx, Y - .075, Z - .074), (tx, Y - .078, Z - .122), (tx, Y - .172, Z - .126)], .02), .0035, GB)
    prof(n('Stock'), tx - .019, tx + .019, [(Y - .288, Z + .013), (Y - .340, Z + .004), (Y - .385, Z + .006), (Y - .428, Z + .019), (Y - .439, Z + .017), (Y - .442, Z + .004), (Y - .433, Z - .062), (Y - .423, Z - .110), (Y - .411, Z - .119), (Y - .394, Z - .104), (Y - .368, Z - .074), (Y - .336, Z - .054), (Y - .288, Z - .043)], GP, .010)      # hooked butt [193]


mg3(HX, GY, GZ)
for o in col.objects:
    if o.name.startswith('MG3_') and 'size' not in o:
        q = [Vector(c) for c in o.bound_box] if o.type == 'MESH' else []; d = max((a - b).length for a in q for b in q) if q else .1; o['size'] = .05 if re.search('Rivet|Link|Tip|Round|Pin|Slot|Bolt', o.name) else 2 if d > .3 else .3 if d > .09 else .05
part('mg3', since); since = names()
# ---- what stays: plate on the clamps of the frame
lathe('Mount_Base_Plate', [(.368, 0), (.452, 0), (.452, .010), (.368, .010), (.368, 0)], (HX, HY, RINGZ - .006), GREEN, 56, 'z', False); studs('Mount_Base_Bolts', [((HX + .438 * math.cos(a), HY + .438 * math.sin(a), RINGZ + .003), (0, 0, 1)) for a in (math.pi * (k + .5) / 8 for k in range(16))], .008, .008)
# ---- what turns: race, foot of the post, brake, roller, gun rest, back rest
polar = lambda deg, rad=.408: Vector((HX + rad * math.sin(math.radians(deg)), HY + rad * math.cos(math.radians(deg)), RT))      # 0 = at the gun, negative = left of it
lathe('Mount_Ring_Race', [(.378, .006), (.424, .006), (.432, .014), (.432, .047), (.424, .055), (.378, .055), (.372, .049), (.372, .012), (.378, .006)], (HX, HY, RINGZ), GREEN, 64, 'z', False); lathe('Mount_Ring_Groove', [(.4325, .026), (.4345, .028), (.4345, .034), (.4325, .036)], (HX, HY, RINGZ), DARK, 64, 'z', False)
studs('Mount_Ring_Bolts', [((*polar(d)[:2], RT - .001), (0, 0, 1)) for d in (-150, -128, -28, 40, 64, 88, 112, 136, 160)], .0085, .008)
prism('Mount_Ring_Foot', fillet([(HX - .085, HY + .372), (HX + .085, HY + .372), (HX + .062, HY + .520), (HX + .040, HY + .545), (HX - .040, HY + .545), (HX - .062, HY + .520)], .012), 'z_', RT - .002, RT + .012, GREEN, .003); boxes('Mount_Ring_Foot_Fins', [((HX + s * .040 - .003, HX + s * .040 + .003), (HY + .425, HY + .535), (RT + .010, RT + .034)) for s in (-1, 1)], GREEN, .3); studs('Mount_Ring_Foot_Bolts', [((HX + x, HY + y, RT + .011), (0, 0, 1)) for x in (-.062, .062) for y in (.392, .432)], .009, .008)
lathe('Mount_Ring_Socket', [(.038, 0), (.032, .010), (.026, .016), (.026, .062), (.031, .065), (.031, .078), (.024, .082), (.02, .082)], (HX, JAW.y, RT + .012), DARK, 24, 'z'); lathe('Mount_Ring_Socket_Pin', [(.006, -.045), (.006, .045)], (HX, JAW.y, RT + .054), GUNS, 10, 'x')
def chain(name, pts, link=.0105, r=.0021):
    """links along a hanging line, every second one turned by a quarter"""
    P = [Vector(p) for p in pts]; L = [0]
    for a, b in zip(P, P[1:]): L.append(L[-1] + (b - a).length)
    n = max(3, int(L[-1] / (link * 1.35))); v, f = [], []
    for i in range(n):
        d = L[-1] * (i + .5) / n; k = next(j for j in range(1, len(L)) if L[j] >= d); t = (P[k] - P[k - 1]).normalized(); c = P[k - 1] + t * (d - L[k - 1]); u = t.orthogonal().normalized(); w = t.cross(u)
        if i % 2: u, w = w, -u
        s = len(v)
        for j in range(10):
            a = 2 * math.pi * j / 10; e = c + t * link * math.cos(a) + u * link * .6 * math.sin(a); o_ = (t * math.cos(a) + u * math.sin(a)).normalized(); v += [e + o_ * r, e + w * r, e - o_ * r, e - w * r]
        f += [(s + j * 4 + q, s + j * 4 + (q + 1) % 4, s + (j + 1) % 10 * 4 + (q + 1) % 4, s + (j + 1) % 10 * 4 + q) for j in range(10) for q in range(4)]
    return small(mesh(name, v, f, DARK), .1)


hang = lambda a, b, drop, n=9: [Vector(a).lerp(Vector(b), k / n) - Vector((0, 0, drop * 4 * k / n * (1 - k / n))) for k in range(n + 1)]
chain('Mount_Ring_Chain_0', hang((HX - .040, HY + .505, RT + .030), (HX - .045, JAW.y - .002, RT + .054), .030)); chain('Mount_Ring_Chain_1', hang((HX + .045, JAW.y + .002, RT + .054), (HX + .098, HY + .400, RT + .022), .022))
# gun rest, folded down behind the post on the right: two bars, spring, black jaws [191, 193, 133]
c = polar(19); d = Vector((.006, .046, .110)); e = Vector((c.x, c.y, RT + .018)); boxes('Mount_Ring_Rest_Foot', [((c.x - .032, c.x + .032), (c.y - .034, c.y + .030), (RT - .002, RT + .008))] + [((c.x + s * .020 - .0025, c.x + s * .020 + .0025), (c.y - .020, c.y + .020), (RT + .006, RT + .036)) for s in (-1, 1)], GREEN, .3); lathe('Mount_Ring_Rest_Axle', [(.006, -.028), (.006, .028)], (c.x, c.y, RT + .024), GUNS, 10, 'x')
tube('Mount_Ring_Rest_Rod', [e, e + d], .0055, DARK, res=1); q = d.normalized(); u = q.orthogonal().normalized(); w = q.cross(u); tube('Mount_Ring_Rest_Spring', [e + d * (.14 + .60 * i / 100) + (u * math.cos(i * 2 * math.pi / 10) + w * math.sin(i * 2 * math.pi / 10)) * .0115 for i in range(101)], .0021, GUNS, res=0)['size'] = .1
for i, s in enumerate((-1, 1)): o = prism(f'Mount_Ring_Rest_Jaw_{i}', fillet([(-.020, -.022), (.020, -.022), (.026, .006), (.016, .034), (.006, .034), (.008, .010), (-.010, .008), (-.014, .030), (-.024, .030), (-.028, .004)], .004), 'x', s * .018 - .003, s * .018 + .003, GUNB, .001); o.data.transform(Matrix.Translation(e + d + q * .012) @ Matrix.Rotation(math.radians(-22), 4, 'X'))
o = box('Mount_Ring_Rest_Block', (-.016, .016), (-.017, .017), (-.018, .004), GUNB, .003); o.data.transform(Matrix.Translation(e + d + q * .012) @ Matrix.Rotation(math.radians(-22), 4, 'X'))
# roller with two discs, brake with ball knob, clamp: left of the gun [139, 193]
c = polar(-58); box('Mount_Ring_Roller_Foot', (c.x - .055, c.x + .055), (c.y - .030, c.y + .030), (RT - .002, RT + .010), GREEN, .003); boxes('Mount_Ring_Roller_Ears', [((c.x + s * .030 - .003, c.x + s * .030 + .003), (c.y - .016, c.y + .016), (RT + .008, RT + .060)) for s in (-1, 1)], GREEN, .3); lathe('Mount_Ring_Roller', [(.001, -.052), (.030, -.052), (.034, -.049), (.034, -.043), (.030, -.040), (.012, -.038), (.012, -.024), (.020, -.022), (.020, .022), (.012, .024), (.012, .038), (.030, .040), (.034, .043), (.034, .049), (.030, .052), (.001, .052)], (c.x, c.y, RT + .046), GREEN, 28, 'x')
c = polar(-84); box('Mount_Ring_Brake', (c.x - .040, c.x + .034), (c.y - .050, c.y + .050), (RT - .002, RT + .018), GREEN, .005); lathe('Mount_Ring_Brake_Hub', [(.017, 0), (.017, .010), (.012, .014), (.001, .014)], (c.x, c.y, RT + .018), GREEN, 18, 'z'); tube('Mount_Ring_Brake_Lever', bend([(c.x, c.y, RT + .026), (c.x + .004, c.y + .012, RT + .050), (c.x + .002, c.y + .020, RT + .098)], .02), .0055, GREEN, res=1); lathe('Mount_Ring_Brake_Knob', [(.005, -.016), (.012, -.011), (.0155, -.002), (.0145, .006), (.009, .013), (.001, .0155)], (c.x + .002, c.y + .021, RT + .110), DARK, 16, 'z')
c = polar(-108); box('Mount_Ring_Clamp', (c.x - .040, c.x + .040), (c.y - .030, c.y + .030), (RT - .002, RT + .014), GREEN, .004); lathe('Mount_Ring_Clamp_Knob', [(.006, 0), (.006, .022), (.020, .024), (.020, .031), (.001, .031)], (c.x - .040, c.y, RT + .006), DARK, 14, 'x').data.transform(Matrix.Translation((2 * (c.x - .040), 0, 0)) @ Matrix.Scale(-1, 4, (1, 0, 0))); bpy.data.objects['Mount_Ring_Clamp_Knob'].data.flip_normals()
# back rest: curved sheet on the rear of the ring, leaning out, its upper edge rolled [191, 193, 197]
PROF = [(.418, .000), (.424, .030), (.440, .065), (.462, .096), (.482, .112), (.494, .108), (.496, .096)]; A_ = 24; v, f = [], []
for d in (0, .0025):
    for k in range(A_ + 1):
        a = math.radians(180 + 58 * (2 * k / A_ - 1)); low = 1 - .35 * max(0, abs(2 * k / A_ - 1) - .8) / .2
        for r, z in PROF: v.append((HX + (r - d) * math.sin(a), HY + (r - d) * math.cos(a), RT - .004 + z * low))
K = len(PROF); m = (A_ + 1) * K
for i in range(A_):
    for k in range(K - 1): c_ = i * K + k; f += [(c_, c_ + K, c_ + K + 1, c_ + 1), (m + c_, m + c_ + 1, m + c_ + K + 1, m + c_ + K)]
rim = list(range(K)) + [i * K + K - 1 for i in range(1, A_ + 1)] + [A_ * K + k for k in range(K - 2, -1, -1)] + [i * K for i in range(A_ - 1, 0, -1)]; f += [(a, b, m + b, m + a) for a, b in zip(rim, rim[1:] + rim[:1])]
o = mesh('Mount_Ring_Backrest', v, f, GREEN)
for p in o.data.polygons: p.use_smooth = True
o.data.set_sharp_from_angle(angle=math.radians(40)); boxes('Mount_Ring_Backrest_Feet', [((polar(d).x - .022, polar(d).x + .022), (polar(d).y - .022, polar(d).y + .022), (RT - .002, RT + .008)) for d in (138, 180, 222)], GREEN, .3)
part('mount', since); since = names()
# ---- post with its fork, swings with the gun [193]
lathe('Mount_Jaw_Post', [(.019, 0), (.019, .014), (.025, .018), (.025, .040), (.030, .046), (.030, .052)], (HX, JAW.y, RT + .094), GREEN, 20, 'z')
for s in (-1, 1): prism(f'Mount_Jaw_Fork_{s + 1}', fillet([(JAW.y - .030, JAW.z - .076), (JAW.y + .030, JAW.z - .076), (JAW.y + .026, JAW.z - .010), (JAW.y + .016, JAW.z + .012), (JAW.y - .016, JAW.z + .012), (JAW.y - .026, JAW.z - .010)], .010), 'x', HX + s * .046 - .0055, HX + s * .046 + .0055, GREEN, .002); lathe(f'Mount_Jaw_Bolt_{s + 1}', [(.012, 0), (.012, s * .007), (.007, s * .010), (.001, s * .010)], (HX + s * .0515, JAW.y, JAW.z - .010), DARK, 14, 'x')
box('Mount_Jaw_Block', (HX - .0515, HX + .0515), (JAW.y - .030, JAW.y + .030), (JAW.z - .080, JAW.z - .066), GREEN, .003)
part('mg3', since)
GUNP = dict(mount=(HX, HY, RINGZ), jaw=tuple(JAW), gun=(HX, GY, GZ), muzzle=(HX, GY + .786, GZ), gunner=(HX, HY, STAND + .005), cab_rear=(0, CB, 2.3), cab_rear_two=(0, CB, 2.3), cab_roof=(0, 1.0, SEAM), cab_roof_mg3=(0, 1.0, SEAM))
