"""Measures bed, rails and bows of the flatbed on five photos at once (refs/ulrich_flatbed), with the solver of measure.py. The truck's points known from the KrKw hold the scale.
Run: python model/measure_flatbed.py  -> prints the points, writes refs/cameras_flatbed.json. Points are (half width, y, z); photos are 800 wide."""
import json, os
import numpy as np
import measure as M
KNOWN = dict(hub_f=(1.088, 1.625, .51), hub_r=(1.104, -1.625, .51), win_lr=(1.0, .691, 1.876), win_lf=(1.0, 1.474, 1.875), win_tr=(.93, .679, 2.437))
BED = dict(top_f=(1.12, .3, 1.70), top_r=(1.12, -2.9, 1.70), bot_f=(1.12, .3, 1.15), bot_r=(1.12, -2.9, 1.15), rail_f=(1.12, .3, 2.1), rail_r=(1.12, -2.9, 2.1), ridge_f=(0, .3, 2.8), ridge_r=(0, -2.9, 2.8), eave_f=(.95, .3, 2.6), eave_r=(.95, -2.9, 2.6), mid_r=(.5, -2.9, 2.75))
FIX = {n: (0, 0, 0) for n in BED} | {'ridge_f': (1, 0, 0), 'ridge_r': (1, 0, 0), 'hub_f': (0, 1, 1), 'hub_r': (0, 1, 1)}
S = (800, 532)
V = {
    '311': (*S, (8, -.3, 1.6), (0, -.3, 1.3), dict(hub_rR=(204, 388), hub_fR=(652, 392), top_rR=(24, 205), top_fR=(491, 218), bot_rR=(27, 285), bot_fR=(485, 299), win_lrR=(534, 214), win_lfR=(642, 216), win_trR=(533, 140))),
    '293': (*S, (-8, -1, 1.6), (0, -.3, 1.3), dict(hub_fL=(182, 356), hub_rL=(512, 374), top_fL=(283, 220), top_rL=(683, 204.5), bot_fL=(283, 284), bot_rL=(683, 284), win_lrL=(253, 214), win_lfL=(180, 215), win_trL=(256.7, 153), rail_rL=(682, 147.5), rail_fL=(277, 174))),
    '295': (*S, (0, -7, 1.6), (0, 0, 1.6), dict(top_rL=(121, 228), top_rR=(599, 228), bot_rL=(118, 352), bot_rR=(600, 346), rail_rL=(117, 141), rail_rR=(599, 144.5), ridge_rR=(360, 32), ridge_fR=(357, 167), eave_rL=(147, 58), eave_rR=(569, 65.5), eave_fL=(249.5, 177.6), eave_fR=(464, 176), mid_rL=(254, 42), mid_rR=(467, 49))),
    '679': (*S, (5, -7, 1.6), (0, -.5, 1.3), dict(hub_rR=(390, 403.4), hub_fR=(611, 353.8), top_rR=(254, 220.4), top_fR=(556, 235.6), bot_rR=(245, 311.7), bot_fR=(550.6, 296.5), top_rL=(117.4, 227), bot_rL=(117.4, 292), ridge_rR=(188, 86), ridge_fR=(457, 145), rail_rR=(250, 152.6), rail_fR=(553, 193))),
    '677': (*S, (-5, -7, 1.6), (0, -.5, 1.3), dict(hub_rL=(285.5, 427), hub_fL=(92, 353.8), top_rL=(426, 213), top_fL=(143.8, 230), bot_rL=(425, 326.8), bot_fL=(143.8, 296.8), top_rR=(626.8, 233.8), bot_rR=(627.5, 299), ridge_rR=(533.8, 68.8), ridge_fR=(263.8, 131), rail_rL=(430.6, 134), rail_fL=(144.5, 182), eave_rL=(421, 48), eave_rR=(610.6, 117.5), mid_rL=(477.5, 56.8), mid_rR=(575, 92)))}


def solve(V, P, known=()):
    M.P, M.FIX, M.V = P, FIX, V; M.names = list(P); M.free = [(n, i) for n in P for i in range(3) if not FIX.get(n, (0, 0, 0))[i]]; M.base = {v: M.look(np.array(V[v][2], float), V[v][3]) for v in V}
    M.x0 = np.array([P[n][i] for n, i in M.free] + [c for v in V for c in (*V[v][2], 0, 0, 0, 1.0)]); hold = np.array([60 if n in known else 0 for n, _ in M.free]); plain = getattr(solve, 'res', M.res); solve.res = plain
    M.res = lambda x: np.concatenate([plain(x), (x[:len(M.free)] - M.x0[:len(M.free)]) * hold]); return M.solve(M.x0)


if __name__ == '__main__':
    P = KNOWN | BED; x, r = solve(V, P, KNOWN); p, cams = M.unpack(x); i = 0
    for n in P: print(f'{n:8}', *(f'{q:7.3f}' for q in p[n]))
    for v in V:
        k = len(V[v][4]) * 2; e = r[i:i + k].reshape(-1, 2) * .8; i += k; print(v, 'camera', np.round(cams[v][0], 2), 'focal', round(cams[v][2], 3), 'error px', round(float(np.sqrt((e ** 2).sum(1).mean())), 1), {n: [int(a) for a in np.round(q)] for n, q in zip(V[v][4], e) if abs(q).max() > 4})
    json.dump({v: dict(size=V[v][:2], pos=list(cams[v][0]), rot=cams[v][1].tolist(), focal=cams[v][2]) for v in V}, open(os.path.join(M.HERE, 'refs', 'cameras_flatbed.json'), 'w'))
