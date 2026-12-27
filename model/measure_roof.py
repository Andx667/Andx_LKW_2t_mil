"""Measures hood, ring and rear windows of the MG3 truck on five photos at once (refs/ulrich_flatbed), with the solver of measure.py. The cab known from the KrKw holds the scale.
Run: python model/measure_roof.py  -> prints the points and the circle of the ring, writes refs/cameras_roof.json. Points (half width, y, z); photos are 800 wide. a = on the right, b = on the left end of the hood: x is measured as it stands."""
import json, os
import numpy as np
import measure as M
import measure_flatbed as F
WS = lambda z: 1.715 - (z - 1.905) * .305
KNOWN = dict(scr_t=(.812, WS(2.545), 2.545), scr_b=(.875, WS(1.955), 1.955), win_tr=(.93, .679, 2.437), win_lr=(1.0, .691, 1.876), gut_r=(.868, .41, 2.55), gut_f=(.868, WS(2.55) - .03, 2.55), top_r=(.80, .41, 2.615), win_tf=(.90, 1.417, 2.44), win_lf=(.988, 1.555, 1.885), div_t=(.885, 1.215, 2.43))
HOOD = dict(hA_bot=(.77, 1.47, 2.67), hA_top=(.77, 1.40, 2.82), hB_bot=(0., 1.47, 2.69), hB_top=(0., 1.40, 2.84), post=(.2, 1.2, 2.93), wo_t=(.74, .41, 2.52), wo_b=(.74, .41, 2.17), wi_t=(.05, .41, 2.52), wi_b=(.05, .41, 2.17))
FIX = {n: (1, 1, 1) for n in KNOWN} | {n: (0, 1, 0) for n in HOOD if n[0] == 'h'} | {'post': (0, 0, 0)} | {n: (0, 1, 0) for n in ('wo_t', 'wo_b', 'wi_t', 'wi_b')}
S = (800, 532)
V = {
    '189': (*S, (-3, 7, 1.7), (0, 0, 1.9), dict(scr_tR=(263.3, 154.2), scr_tL=(447.9, 159.2), scr_bR=(246.7, 225), scr_bL=(438, 245.8), hA_botR=(271.7, 147.9), hB_botR=(358, 149), hA_topR=(276, 129), hB_topR=(363.8, 131), postR=(322, 121))),
    '191': (*S, (-2, 5, 1.7), (.2, 0, 2.5), dict(scr_tR=(242, 427), scr_tL=(771, 433), hA_botR=(257, 418), hB_botR=(510, 417), hA_topR=(275, 364), hB_topR=(521, 360), postR=(400, 335))),
    '193': (*S, (-4, 2, 2.0), (0, .8, 2.7), dict(scr_tL=(451, 430), gut_fL=(452, 453), win_tfL=(503, 481), div_tL=(592, 473), hB_botR=(428, 438), hB_topR=(451, 374))),
    '197': (*S, (-7, 4, 1.7), (0, 0, 1.9), dict(scr_tR=(223, 181), scr_tL=(269, 181), scr_bR=(204, 247), scr_bL=(254, 260), win_trL=(367.5, 190), win_lrL=(367.5, 253), gut_rL=(393, 184), gut_fL=(272, 183), hB_botR=(247, 174), hB_topR=(253, 157))),
    '187': (*S, (5, 5, 1.7), (0, 0, 1.9), dict(scr_tR=(422, 170), scr_tL=(560.5, 191), scr_bR=(422, 243.7), scr_bL=(568, 266), win_trR=(351.6, 179), win_lrR=(346, 240), gut_rR=(337, 175), hB_botR=(497, 173.7))),
    '133': (*S, (5, 2, 1.7), (0, 1, 2.6), dict(gut_rR=(97, 390), gut_fR=(525, 379), win_trR=(183, 419), hA_botR=(527, 369), hA_topR=(500, 307), postR=(370, 285))),
    '541': (*S, (0, -4, 2.2), (0, .4, 2.4), dict(top_rL=(133, 218), top_rR=(646, 218), wo_tL=(150, 246), wi_tL=(367, 247), wi_bL=(367, 357), wo_bL=(152, 354), wi_tR=(398, 247), wo_tR=(619, 247), wo_bR=(619, 360), wi_bR=(400, 358)))}
# the ring in the photos: left and right edge of its plate, upper edge at the rear is hidden
RING = {'189': (298, 399), '191': (337, 604), '193': (444, 728), '197': (241, 323), '187': (372, 475)}
if __name__ == '__main__':
    P = KNOWN | HOOD; F.FIX = FIX; x, r = F.solve(V, P); p, cams = M.unpack(x); i = 0
    for n in P: print(f'{n:8}', *(f'{q:7.3f}' for q in p[n]))
    for v in V:
        k = len(V[v][4]) * 2; e = r[i:i + k].reshape(-1, 2) * .8; i += k; print(v, 'camera', np.round(cams[v][0], 2), 'focal', round(cams[v][2], 3), 'error px', round(float(np.sqrt((e ** 2).sum(1).mean())), 1), {n: [int(a) for a in np.round(q)] for n, q in zip(V[v][4], e) if abs(q).max() > 4})
    json.dump({v: dict(size=V[v][:2], pos=list(cams[v][0]), rot=cams[v][1].tolist(), focal=cams[v][2]) for v in V}, open(os.path.join(M.HERE, 'refs', 'cameras_roof.json'), 'w'))
    # ring: circle whose edges in the pictures fit those of RING, radius free
    a = np.linspace(0, 2 * np.pi, 73)[:-1]
    def edges(q): return np.array([f([M.shoot(cams[v], (q[0] + q[3] * np.cos(k), q[1] + q[3] * np.sin(k), q[2]), 800, 532)[0] for k in a]) - e for v, es in RING.items() for f, e in zip((min, max), es)] + [(q[3] - .50) * 100, (q[2] - 2.86) * 100])
    q = np.array([.2, 1.0, 2.86, .5])
    for _ in range(20): J = np.array([(edges(q + e) - edges(q)) / 1e-4 for e in np.eye(4) * 1e-4]).T; q = q - np.linalg.lstsq(J, edges(q), rcond=None)[0]
    print('ring x y z radius', np.round(q, 3), 'rest', np.round(edges(q), 1))
