"""Measures the KrKw on five photos at once: camera of each photo and place of each marked point (mirror images left and right), wheelbase 3.25 m as the scale.
Run: python model/measure.py  -> prints the points, writes refs/cameras.json for the pictures of compare.py. Pixels are for photos 1000 (or 800) wide, points are (half width, y, z)."""
import json, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
# start values of the points
P = dict(hub_f=(1.05, 1.625, .51), hub_r=(1.05, -1.625, .51), box_bf=(1.12, .3, 1.1), box_br=(1.12, -3, 1.1), box_tf=(1.12, .3, 2.6), box_tr=(1.12, -3, 2.6), bump_t=(1.1, 2.6, 1.05), bump_b=(1.1, 2.6, .8), lamp=(.9, 2.45, 1.4),
         ws_l=(.85, 1.8, 1.85), ws_u=(.8, 1.5, 2.4), win_lr=(1.0, .75, 1.85), win_lf=(1.0, 1.5, 1.85), win_tr=(.93, .75, 2.4), cab_br=(1.05, .4, 1.1), ridge_f=(.54, .3, 2.8), ridge_r=(.54, -2.9, 2.8))
FIX = {'hub_f': (0, 1, 1), 'hub_r': (0, 1, 1), 'box_bf': (1, 0, 0), 'box_br': (1, 0, 0), 'box_tf': (1, 0, 0), 'box_tr': (1, 0, 0), 'win_lr': (1, 0, 0), 'win_lf': (1, 0, 0), 'win_tr': (1, 0, 0), 'cab_br': (1, 0, 0), 'ridge_f': (1, 0, 0), 'ridge_r': (1, 0, 0)}
# photo: width, height, start of the camera (position, target), points: name + side (L is -x)
V = {
    '070': (1000, 665, (-9, -.3, 1.7), (0, -.3, 1.3), dict(hub_fL=(199, 478), hub_rL=(693, 480), box_bfL=(388, 380), box_brL=(898, 380), box_tfL=(388, 157), box_trL=(900, 160), bump_tL=(49, 392), bump_bL=(49, 430), lampL=(74, 342), win_lrL=(334, 270), win_lfL=(222, 270), win_trL=(338, 188), cab_brL=(384, 383), ridge_fL=(397, 126), ridge_rL=(868, 127))),
    '036': (1000, 665, (8, 1.5, 1.7), (0, .2, 1.3), dict(hub_rR=(248, 449), hub_fR=(790, 475), box_brR=(62, 349), box_bfR=(572, 363), box_trR=(57, 135), box_tfR=(560, 109), bump_tR=(981, 385), bump_bR=(979, 430), lampR=(946, 323), win_lrR=(623, 238), win_lfR=(768, 240), win_trR=(623, 143), cab_brR=(573, 365), ridge_fR=(568, 80))),
    '074': (1000, 665, (-.1, 8.5, 1.7), (0, 0, 1.3), dict(bump_tR=(235, 416), bump_tL=(799, 416), bump_bR=(235, 460), bump_bL=(799, 458), lampR=(289, 334), lampL=(743, 334), ws_lR=(327, 228), ws_lL=(706, 228), ws_uR=(347, 92), ws_uL=(690, 95))),
    '076': (800, 532, (3.5, 7.5, 1.7), (0, 0, 1.3), dict(hub_fR=(352, 420), hub_rR=(188, 355), bump_tR=(407, 352), bump_tL=(670, 340), bump_bR=(407, 380), lampR=(436, 292), lampL=(649, 291), box_brR=(151, 290), box_trR=(152, 165), ws_lR=(382, 215), ws_lL=(573, 222), ws_uL=(560, 147))),
    '072': (800, 532, (-4.5, 7, 1.7), (0, 0, 1.3), dict(hub_fL=(458, 414), hub_rL=(647, 364), box_bfL=(545, 298), box_brL=(702, 283), box_trL=(702, 138), bump_tL=(393, 344), bump_tR=(107, 330), bump_bL=(393, 368), lampL=(345, 280), lampR=(128, 271), ws_lL=(420, 200), ws_lR=(218, 198), ws_uL=(427, 98), ws_uR=(245, 113)))}


def look(p, t):
    f = np.array(t, float) - p; f /= np.linalg.norm(f); r = np.cross(f, (0, 0, 1)); r /= np.linalg.norm(r); return np.array([r, np.cross(r, f), -f])


def rot(w):
    a = np.linalg.norm(w)
    if a < 1e-12: return np.eye(3)
    k = w / a; K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K


names = list(P); free = [(n, i) for n in names for i in range(3) if not FIX.get(n, (0, 0, 0))[i]]; base = {v: look(np.array(V[v][2], float), V[v][3]) for v in V}
x0 = np.array([P[n][i] for n, i in free] + [c for v in V for c in (*V[v][2], 0, 0, 0, 1.3)])


def unpack(x):
    p = {n: list(P[n]) for n in names}
    for (n, i), q in zip(free, x): p[n][i] = q
    k = len(free); cams = {}
    for v in V: c = x[k:k + 7]; k += 7; cams[v] = (c[:3], rot(c[3:6]) @ base[v], c[6])
    return p, cams


def shoot(cam, q, w, h):
    c = cam[1] @ (np.array(q) - cam[0]); d = max(-c[2], .1); return np.array([w / 2 + cam[2] * w * c[0] / d, h / 2 - cam[2] * w * c[1] / d])


def res(x):
    p, cams = unpack(x); out = []
    for v, (w, h, _, _, pts) in V.items():
        for n, uv in pts.items(): q = p[n[:-1]]; out += list((shoot(cams[v], (q[0] * (1 if n[-1] == 'R' else -1), q[1], q[2]), w, h) - uv) * 1000 / w)
    return np.array(out + [(q - s) * 3 for q, s in zip(x[:len(free)], x0)] )      # weak hold on the start values


def solve(x, lam=1e-2):
    r = res(x); hub = lambda r: np.where(abs(r) < 6, 1, np.sqrt(6 / np.maximum(abs(r), 6)))
    for _ in range(300):
        J = np.array([(res(x + e) - r) / 1e-5 for e in np.eye(len(x)) * 1e-5]).T; w = hub(r); A = J * w[:, None]; H = A.T @ A
        d = np.linalg.solve(H + lam * np.diag(np.diag(H) + 1e-9), -A.T @ (r * w)); n = res(x + d)
        if (np.minimum(abs(n), 6) * np.maximum(abs(n), 6)).sum() < (np.minimum(abs(r), 6) * np.maximum(abs(r), 6)).sum():
            done = abs(d).max() < 1e-6; x, r, lam = x + d, n, lam / 3
            if done: break
        else: lam *= 4
        if lam > 1e12: break
    return x, r


def at(photo, px, axis, value):
    """place of a pixel on the plane axis (0 x, 1 y, 2 z) = value"""
    c = json.load(open(os.path.join(HERE, 'refs', 'cameras.json')))[photo]; w, h = c['size']; d = np.array(c['rot']).T @ np.array([(px[0] - w / 2) / w / c['focal'], (h / 2 - px[1]) / w / c['focal'], -1])
    return np.round(np.array(c['pos']) + d * (value - c['pos'][axis]) / d[axis], 3).tolist()


if __name__ == '__main__':
    x, r = solve(x0); p, cams = unpack(x); i = 0
    for n in names: print(f'{n:8}', *(f'{q:7.3f}' for q in p[n]))
    for v in V:
        k = len(V[v][4]) * 2; e = r[i:i + k].reshape(-1, 2); i += k; print(v, 'camera', np.round(cams[v][0], 2), 'focal', round(cams[v][2], 3), 'error px', round(float(np.sqrt((e ** 2).sum(1).mean())), 1), {n: [int(a) for a in np.round(q)] for n, q in zip(V[v][4], e) if abs(q).max() > 5})
    json.dump({v: dict(size=V[v][:2], pos=list(cams[v][0]), rot=cams[v][1].tolist(), focal=cams[v][2]) for v in V}, open(os.path.join(HERE, 'refs', 'cameras.json'), 'w'))
