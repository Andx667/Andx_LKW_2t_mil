"""Canvas of the flatbed on its bows: roof with front wall, both sides and the rear flap, each hanging down or rolled up. Models and a sheet of their own, no baking.
The cloth is unrolled on the sheet, so that the camouflage runs across the roof (make_canvas_textures.py draws it). After refs 009, 015, 061 (camouflage), 145, 405, 411 (rolled up, ropes, inside).
Run: blender -b --factory-startup -P model/canvas.py      -> addon Unimog_Canvas, _Side_L/_R, _Side_L_Up/_R_Up, _Flap, _Flap_Up, Unimog_Flatbed_Strap and export/manifest_canvas.json. Metres, +Y forward"""
import json, math, os
import numpy as np
# half of the cloth from the hem over the eave to the ridge. Point EAVE: there the side is sewn to the roof
HALF = [(1.126, 1.585), (1.125, 1.64), (1.121, 1.70), (1.116, 1.80), (1.113, 1.92), (1.112, 2.03), (1.109, 2.115), (1.094, 2.19), (1.076, 2.27), (1.062, 2.345), (1.040, 2.445),
        (1.017, 2.550), (1.004, 2.580), (.984, 2.594), (.86, 2.608), (.74, 2.614), (.52, 2.648), (.26, 2.668), (0, 2.708)]
EAVE, RIDGE = 10, 18
REAR, FRONT, COLLAR, LIP = -2.85, .365, .13, .06      # ends of the cloth, and what is folded over the rear and front bow
EYES = [.27 - .38 * i for i in range(9)]; HOOKS = [.08 - .38 * i for i in range(8)]
WIDE, LOW = .97, 1.45      # flap: half its width, lower edge
WALL, SILL = 1.068, 1.70      # front wall: the same
PANES, NOTCH = ((-.395, -.01), (.01, .395), (1.97, 2.33)), (.27, .39, 1.87)      # windows; room for the lighting socket
# the sheet: a square of SHEET metres. Cloth: across = length of the arch from the left hem, up = along the truck. None of the pieces is mirrored
SHEET = 4.85
MAIN, FLAP, WALLS = (.05, .19), (.05, 3.56), (2.10, 3.56)
ROPE, WEB, METAL, DARK, END = (4.20, .10), (4.34, .10), (4.50, .20), (4.66, .20), (4.48, 3.00)      # samples: rope and webbing run upwards; END is the middle of the rolled-up end, radius .2
ARC = [0.]
for _a, _b in zip(HALF, HALF[1:]): ARC.append(ARC[-1] + math.dist(_a, _b))
ARCH = 2 * ARC[-1]


def spot(s, i, y):
    """place on the sheet: side s (-1 left, 1 right), point i of HALF, y along the truck"""
    return MAIN[0] + (ARC[i] if s < 0 else ARCH - ARC[i]), MAIN[1] + y - REAR


def roof(x): return float(np.interp(abs(x), *zip(*[(p[0], p[1]) for p in reversed(HALF[EAVE + 3:])])))


def point(s, i, y):
    """the cloth hangs free from the eave: a few folds, it is pulled down at its eyelets and lies outside the closed boards"""
    x, z = HALF[i]; down = max(0, (HALF[EAVE][1] - z) / .86); rear = max(0, 1 - (y - REAR) / .30) ** 2; near = min(1, (y - REAR) / .35, (FRONT - y) / .35)
    if i < EAVE:
        x += down * (.006 + .007 * math.sin(y * 7.1 + s * 1.3 + z * 2.2) + .005 * math.sin(y * 13.7 - z * 5 + s) + .003 * math.sin(y * 23 + z * 7)) * (.4 + .6 * near)
        if i == 0: z += .007 * (1 - math.cos(2 * math.pi * (y - EYES[0]) / .38)); x += .004 * (1 - math.cos(2 * math.pi * (y - EYES[0]) / .38))
        x = max(x + .012 * rear * down, 1.108 if z < 2.12 else 0) if z < 2.12 else x
    elif 13 < i < RIDGE: z -= .004 * math.sin(y * 3.3 + i) * (i % 2)
    return s * x, y + rear * (.02 - .07 * down), z


def rows(level): return [REAR + (FRONT - REAR) * k / (64 >> level) for k in range((64 >> level) + 1)]


def normals(v, f):
    v = np.array(v, 'f8'); n = np.zeros_like(v)
    for q in f:
        a = np.cross(v[q[2]] - v[q[0]], v[q[-1]] - v[q[1]]) if len(q) == 4 else np.cross(v[q[1]] - v[q[0]], v[q[2]] - v[q[0]])
        for k in q: n[k] += a
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)


def grid(P, U, away, keep=None, layers=2, mat='Canvas', N=None):
    """cloth over a table of points: outside, and 6 mm behind it the inside. away: direction to the outside. keep(i, k): cells that exist"""
    a, b = len(P), len(P[0]); v = [p for r in P for p in r]; uv = [p for r in U for p in r]; f = [(i * b + k, (i + 1) * b + k, (i + 1) * b + k + 1, i * b + k + 1) for i in range(a - 1) for k in range(b - 1) if not keep or keep(i, k)]
    n = normals(v, f)
    if sum(float(np.dot(n[q[0]], away(v[q[0]]))) for q in f) < 0: f = [(q[0], *reversed(q[1:])) for q in f]; n = -n      # both sides start at the same corner: split along the same diagonal they never cross
    if N is not None: n = np.array(N)
    out = [(v, f, uv, n, mat)]
    if layers > 1: out.append(([tuple(q - .006 * m for q, m in zip(p, o)) for p, o in zip(v, n)], [(q[0], *reversed(q[1:])) for q in f], uv, -n, 'Canvas_Inside'))
    return out


def edge(piece, line, down):
    """closes the gap between outside and inside along an edge"""
    a, b = piece[0], piece[1]; v = [q for i in line for q in (a[0][i], b[0][i])]; f = [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(len(line) - 1)]; uv = [a[2][i] for i in line for _ in (0, 1)]; n = normals(v, f)
    if float(np.dot(n[0], down)) < 0: f = [tuple(reversed(q)) for q in f]
    return [(v, f, uv, np.array([down] * len(v), 'f8'), 'Canvas_Inside')]


def sweep(path, shape, at, close=False, long=None, mat='Canvas_Inside', twist=None):
    """bar or band along a path. shape: outline around it (across, up); at: sample on the sheet, across it runs around the bar, up along it"""
    P = np.array(path, 'f8'); m = len(shape); up = np.array(twist or (0, 0, 1), 'f8'); v, uv, n = [], [], []; far = 0; around = [0.]
    for a, b in zip(shape, shape[1:] + shape[:1]): around.append(around[-1] + math.dist(a, b))
    for i, p in enumerate(P):
        d = P[(i + 1) % len(P) if close else min(i + 1, len(P) - 1)] - P[i - 1 if close or i else 0]; d /= np.linalg.norm(d); u = up - d * up.dot(d); u = u / np.linalg.norm(u) if np.linalg.norm(u) > .05 else np.cross(d, (1, 0, 0)); u /= np.linalg.norm(u); up = u; c = np.cross(d, u)
        if i: far += float(np.linalg.norm(P[i] - P[i - 1]))
        for k in range(m + 1):
            q = shape[k % m]; r = c * q[0] + u * q[1]; v.append(tuple(p + r)); n.append(r / max(np.linalg.norm(r), 1e-9)); uv.append((at[0] + around[k], at[1] + (far if not long else far % long)))
    f = [(i * (m + 1) + k, i * (m + 1) + k + 1, (i + 1) * (m + 1) + k + 1, (i + 1) * (m + 1) + k) for i in range(len(P) - 1) for k in range(m)]
    if close: f += [((len(P) - 1) * (m + 1) + k, (len(P) - 1) * (m + 1) + k + 1, k + 1, k) for k in range(m)]
    w = normals(v, f)
    if float((w * np.array(n)).sum()) < 0: f = [tuple(reversed(q)) for q in f]
    if m == 4: v, f, uv, n = flat(v, f, uv)
    return v, f, uv, np.array(n), mat


def flat(v, f, uv):
    n = []; V, F, U = [], [], []
    for q in f:
        a = np.cross(np.subtract(v[q[1]], v[q[0]]), np.subtract(v[q[2]], v[q[0]])); a = a / max(np.linalg.norm(a), 1e-9); F.append(tuple(range(len(V), len(V) + len(q)))); V += [v[k] for k in q]; U += [uv[k] for k in q]; n += [a] * len(q)
    return V, F, U, n


circle = lambda r, n: [(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n)) for k in range(n)]
band = lambda w, t: [(-w / 2, -t / 2), (w / 2, -t / 2), (w / 2, t / 2), (-w / 2, t / 2)]


def eyelet(p, out, r=.017, n=10):
    """ring of metal around a dark hole. out: where it looks to"""
    o = np.array(out, 'f8'); o /= np.linalg.norm(o); a = np.cross(o, (0, 0, 1)); a /= np.linalg.norm(a); b = np.cross(o, a); v, uv, m = [], [], []
    for q, h in ((r, .000), (r * .82, .004), (r * .55, .003), (r * .5, -.001)):
        for k in range(n): c = a * math.cos(2 * math.pi * k / n) + b * math.sin(2 * math.pi * k / n); v.append(tuple(np.array(p) + c * q + o * h)); uv.append((METAL[0] + c.dot(a) * .02, METAL[1] + c.dot(b) * .02)); m.append(o + c * (.8 if q == r else -.5 if q < r * .6 else .1))
    f = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(3) for k in range(n)]
    v += v[3 * n:4 * n]; uv += [DARK] * n; m += [o] * n; f.append(tuple(range(4 * n, 5 * n)))
    if float(np.dot(normals(v, f)[n], o)) < 0: f = [tuple(reversed(q)) for q in f]
    m = np.array(m); return v, f, uv, m / np.linalg.norm(m, axis=1, keepdims=True), 'Canvas_Inside'


def hem(s, side, y):
    """a point 5 cm above the lower edge, on the outside"""
    p = np.array(point(s, 1, y)); return tuple(p + (s * .001, 0, -.005))


def roll(line, r, camo, n, ends, sheet, lumps=1.):
    """rolled-up cloth along a line, crumpled towards its ends. sheet(k, i): place on the sheet"""
    P = np.array(line, 'f8'); v, uv, m = [], [], []; L = len(P)
    for i, p in enumerate(P):
        d = P[min(i + 1, L - 1)] - P[max(i - 1, 0)]; d /= np.linalg.norm(d); a = np.cross(d, (0, 0, 1)); a /= np.linalg.norm(a); b = np.cross(a, d); t = i / (L - 1)
        for k in range(n + 1):
            w = 2 * math.pi * k / n; q = r * (1 + lumps * (.07 * math.sin(3 * w + t * 17) + .05 * math.sin(2 * w - t * 41) + .04 * math.sin(5 * w + t * 67)) - (.10 if i in (0, L - 1) else 0)); c = a * math.cos(w) + b * math.sin(w); v.append(tuple(p + c * q)); m.append(c); uv.append(sheet(k / n, i))
    f = [(i * (n + 1) + k, i * (n + 1) + k + 1, (i + 1) * (n + 1) + k + 1, (i + 1) * (n + 1) + k) for i in range(L - 1) for k in range(n)]
    if float((normals(v, f) * np.array(m)).sum()) < 0: f = [tuple(reversed(q)) for q in f]
    out = [(v, f, uv, normals(v, f), 'Canvas' if camo else 'Canvas_Inside')]
    N = out[0][3]
    for i in range(L): N[i * (n + 1)] = N[i * (n + 1) + n] = (N[i * (n + 1)] + N[i * (n + 1) + n]) / np.linalg.norm(N[i * (n + 1)] + N[i * (n + 1) + n])
    if ends:
        for i in (0, L - 1):
            c = [v[i * (n + 1) + k] for k in range(n)]; d = P[i] - P[1 if i == 0 else L - 2]; d /= np.linalg.norm(d); mid = tuple(P[i] - d * .008); V = c + [mid]; F = [(k, (k + 1) % n, n) for k in range(n)]
            if float(normals(V, F)[n].dot(d)) < 0: F = [tuple(reversed(q)) for q in F]
            out.append((V, F, [(END[0] + .2 * math.cos(2 * math.pi * k / n), END[1] + .2 * math.sin(2 * math.pi * k / n)) for k in range(n)] + [END], np.array([d] * (n + 1)), 'Canvas_Inside'))
    return out


def loop(p, along, r, wide, over=None):
    """strap around a roll at p; over: goes on to that point, above the bar the roll hangs from"""
    p = np.array(p, 'f8'); d = np.array(along, 'f8'); d /= np.linalg.norm(d); a = np.cross(d, (0, 0, 1)); a /= np.linalg.norm(a); b = np.cross(a, d)
    ring = [p + (a * math.cos(w) + b * math.sin(w)) * r for w in (2 * math.pi * k / 12 for k in range(12))]; out = [sweep(ring, band(.003, wide), WEB, close=True, twist=tuple(d))]
    c = p - b * r; out.append(sweep([c + a * .002 - b * .004, c - b * .05 + a * .012, c - b * .115 + a * .006], band(.003, wide * .8), WEB, twist=tuple(d)))      # the loose end
    q = p + a * r * (1 if a[0] * p[0] > 0 or abs(a[0]) < .5 else -1); o = (q - p) / np.linalg.norm(q - p); out.append(sweep([q - b * .017 + o * .003, q + b * .017 + o * .003], band(.005, wide + .012), METAL, twist=tuple(d)))      # buckle
    return out


def pieces(level=0):
    """-> model: pieces of points, faces, places on the sheet, normals, material"""
    full, near = level == 0, level < 2; Y = rows(level); lower = (list(range(EAVE + 1)), [0, 1, 3, 6, 8, 10], [0, 6, 10], [0, 10])[level]; upper = (list(range(EAVE, RIDGE + 1)), [10, 11, 13, 14, 16, 18], [10, 13, 16, 18], [10, 13, 18])[level]
    out = {k: [] for k in ('Canvas', 'Canvas_Side_L', 'Canvas_Side_R', 'Canvas_Side_L_Up', 'Canvas_Side_R_Up', 'Canvas_Flap', 'Canvas_Flap_Up', 'Flatbed_Strap')}; T = out['Canvas']
    # one net from hem to hem, so that light runs smoothly from the side into the roof
    line = [(-1, i) for i in lower + upper[1:]] + [(1, i) for i in reversed(lower + upper[1:-1])]; P = [[point(s, i, y) for y in Y] for s, i in line]; U = [[spot(s, i, y) for y in Y] for s, i in line]; b = len(Y); outside = lambda p: (p[0], 0, max(0, p[2] - 2.0) * 3)
    whole = grid(P, U, outside)[0]; N = whole[3].reshape(len(P), b, 3); k = len(lower) - 1; e = len(P) - 1 - k
    cut = lambda i, j: grid(P[i:j], U[i:j], outside, N=N[i:j].reshape(-1, 3))
    T += cut(k, e + 1); L, R = cut(0, k + 1), cut(e, len(P)); out['Canvas_Side_L'] += L; out['Canvas_Side_R'] += R

    def fold(part, a, z, y, depth, away):
        """folded over a bow: from the edge of the cloth inwards"""
        A, B = [], []
        for s, i in line[a:z]:
            p = point(s, i, y); q = abs(p[0]); inner = (q - depth, min(p[2], roof(.9) - depth)) if i <= EAVE else (min(q, HALF[EAVE][0] - depth), 0); h = inner[1] or roof(inner[0]) - depth
            if depth > .1: h += .16 * max(0, 1 - i / 3) + (.006 * math.sin(i * 2.9 + s)) * (i > 3)
            j = away * (-.018 + .010 * math.sin(i * 2.3 + s * 2) * (depth > .1)); mid = ((q + inner[0]) / 2, (p[2] + h) / 2); u, v = spot(s, i, y); A.append([p, (s * mid[0], y + (p[1] - y) + away * .004, mid[1]), (s * inner[0], p[1] + j, h)]); B.append([(u, v), (u, v + away * depth / 2), (u, v + away * depth)])
        g = grid(A, B, lambda p: (0, away, 0)); part += g
        if full and depth > .1: part += edge(g, [3 * n + 2 for n in range(len(A))], (0, 0, -1))
    if level < 3:
        for part, a, z in ((T, k, e + 1), (out['Canvas_Side_L'], 0, k + 1), (out['Canvas_Side_R'], e, len(P))): fold(part, a, z, REAR, COLLAR, -1); fold(part, a, z, FRONT, LIP, 1)
    for s, part, g in ((-1, out['Canvas_Side_L'], L), (1, out['Canvas_Side_R'], R)):
        if near: part += edge(g, [j if s < 0 else (len(lower) - 1) * b + j for j in range(b)], (0, 0, -1))
        eyes = [hem(s, None, y) for y in EYES]
        if full: part += [eyelet(p, (s, 0, .05)) for p in eyes] + [eyelet((s * 1.095, point(s, 1, REAR)[1] - .001, 1.69), (0, -1, 0))]
        if near:      # one long rope, up and down between eyelets and hooks
            for i, y in enumerate(HOOKS):
                hook = (s * 1.139, y, 1.436)
                for a, c in ((eyes[i], hook), (hook, eyes[i + 1])):
                    a, c = np.array(a), np.array(c); o = np.array((s * .006, 0, 0)); mid = (a + c) / 2 + o * 1.5 - (0, 0, .006); part.append(sweep([a + o * .2, a + o * 1.2 + (c - a) * .06, mid, c + o * .4, c - (0, 0, .004)] if full else [a + o, c], circle(.0045, 6 if full else 3), ROPE))
        # rolled up below the eave
        up = out[f'Canvas_Side_{"LR"[s > 0]}_Up']; n = (14, 9, 6, 4)[level]; c = (s * 1.090, 2.392); r = .050; ys = [REAR + .008 + (FRONT - REAR - .012) * j / (40 >> level) for j in range((40 >> level) + 1)]
        sag = lambda y: .010 * math.sin((y - REAR - .2) / .74 * math.pi) ** 2; axis = [(c[0] + .004 * math.sin(y * 6 + s), y, c[1] - sag(y)) for y in ys]
        up += roll(axis, r, True, n, level < 3, lambda q, i, s=s: (MAIN[0] + (ARC[3] + q * .34 if s < 0 else ARCH - ARC[3] - q * .34), MAIN[1] + ys[i] - REAR), 1.0 if level < 2 else 0)
        neck = [[(s * (HALF[EAVE][0] + .001), y, HALF[EAVE][1]), (s * 1.066, y, 2.422 - sag(y)), (s * 1.100, y, 2.434 - sag(y))] for y in ys]; up += grid(neck, [[spot(s, EAVE, y), (spot(s, 9, y)), (spot(s, 8, y))] for y in ys], lambda p: (p[0], 0, .5))
        if near:
            for y in (.17, -.55, -1.26, -1.97, -2.68): up += loop((c[0] + .004 * math.sin(y * 6 + s), y, c[1] - sag(y)), (0, 1, 0), r * 1.10, .025) if full else []
    # front wall with two windows, cut out around the lighting socket
    (l0, l1), (r0, r1), (w0, w1) = PANES; a0, a1, a2 = NOTCH; nx = sorted({-WALL, l0, l1, r0, a0, a1, r1, WALL, *((-.95, -.8, -.6, -.2, .15, .6, .8, .95) if full else (-.8, .8) if near else ())}); nz = [0, None, None, None, 1]; top = lambda x: (roof(x) if abs(x) < .97 else 2.50) - .034
    if level < 3:
        G, H = [], []
        for x in nx:
            col = [SILL, a2, w0, (w0 + w1) / 2, w1, (w1 + top(x)) / 2, top(x)]; col = [z if j else SILL for j, z in enumerate(col)]
            G.append([(x, .294 + (.006 * math.sin(x * 5 + z * 4) if full and not (l0 <= x <= r1 and w0 <= z <= w1) else 0), z) for z in col]); H.append([(WALLS[0] + WALL - x, WALLS[1] + z - 1.66) for z in col])
        pane = lambda i, j: j in (2, 3) and any(p[0] - 1e-6 <= nx[i] and nx[i + 1] <= p[1] + 1e-6 for p in PANES[:2]); gap = lambda i, j: j == 0 and a0 - 1e-6 <= nx[i] and nx[i + 1] <= a1 + 1e-6
        T += grid(G, H, lambda p: (0, 1, 0), keep=lambda i, j: not pane(i, j) and not gap(i, j))
        for p in PANES[:2]:
            for q in (1, -1): T.append(([(p[0], .291, w0), (p[1], .291, w0), (p[1], .291, w1), (p[0], .291, w1)][::q], [(3, 2, 1, 0)], [METAL] * 4, np.array([(0, q, 0)] * 4, 'f8'), 'Glass'))
    else: G = [[(x, .294, SILL), (x, .294, top(x))] for x in (-WALL, WALL)]; T += grid(G, [[(WALLS[0] + WALL - p[0], WALLS[1] + p[2] - 1.66) for p in r] for r in G], lambda p: (0, 1, 0))
    # flap: behind the rear bow, then down inside the grab rails and the tailgate, in long folds (ref 061)
    hang = lambda x, z: float(np.interp(z, (1.45, 1.93, 2.50), (1, 1, 0))) * (.018 + .012 * math.sin(x * 11 + .6) + .008 * math.sin(x * 23 + z * 2)) * (level < 2)
    heights = ([1.45, 1.60, 1.75, 1.88, 1.95, 2.02, 2.085, 2.15, 2.25, 2.36, 2.48, 9], [1.45, 1.70, 1.93, 2.03, 2.14, 2.36, 9], [1.45, 1.93, 2.03, 2.14, 2.40, 9], [1.45, 2.03, 2.14, 9])[level]; m, h = (28, 12, 6, 2)[level], len(heights) - 1; ceil = lambda x: roof(x) - .042 - .06 * max(0, (abs(x) - .9) / .07); G, H = [], []
    for i in range(m + 1):
        x = -WIDE + 2 * WIDE * i / m; r = []
        for j in range(h + 1):
            z = min(heights[j], ceil(x)); r.append((x, -2.776 + hang(x, z), z))
        G.append(r); H.append([(FLAP[0] + WIDE + x, FLAP[1] + p[2] - LOW) for p in r])
    g = grid(G, H, lambda p: (0, -1, 0)); F = out['Canvas_Flap']; F += g
    if near: F += edge(g, [i * (h + 1) for i in range(m + 1)], (0, 0, -1)); F += edge(g, list(range(h + 1)), (-1, 0, 0)) + edge(g, [m * (h + 1) + j for j in range(h + 1)], (1, 0, 0))
    if full: F += [eyelet((x, -2.7775 + hang(x, LOW + .05), LOW + .05), (0, -1, 0)) for x in (-.9, -.54, -.18, .18, .54, .9)]
    xs = [-WIDE + .01 + (2 * WIDE - .02) * i / (24 >> level) for i in range((24 >> level) + 1)]; axis = [(x, -2.768 + .003 * math.sin(x * 7), roof(x) - .106 - .012 * math.sin((x + WIDE) / .97 * math.pi) ** 2) for x in xs]
    F = out['Canvas_Flap_Up']; F += roll(axis, .049, True, (12, 8, 6, 4)[level], level < 3, lambda q, i: (FLAP[0] + WIDE + xs[i], FLAP[1] + .10 + .31 * q), 1.0 if level < 2 else 0)
    if level < 3: F += grid([[(x, -2.774, roof(x) - .03), (x, -2.786, roof(x) - .075)] for x in xs], [[(FLAP[0] + WIDE + x, FLAP[1] + 1.16), (FLAP[0] + WIDE + x, FLAP[1] + 1.11)] for x in xs], lambda p: (0, -1, .1))
    if full:
        for x in (-.72, 0, .72): F += loop((x, -2.768 + .003 * math.sin(x * 7), roof(x) - .106 - .012 * math.sin((x + WIDE) / .97 * math.pi) ** 2), (1, 0, 0), .054, .025)
    # strap between the posts [409, 295]: only while the flap is open
    v, f, uv, n, m = sweep([(x, -2.805, 2.080 - .020 * (1 - (x / 1.02) ** 2)) for x in ([-1.02 + .17 * i for i in range(13)] if near else (-1.02, -.5, 0, .5, 1.02))], [(-.0015, -.031), (.0015, -.031), (.0015, .031), (-.0015, .031)], WEB); out['Flatbed_Strap'].append((v, f, [(4.30 + (a - WEB[0]) * .8, b) for a, b in uv], n, m))
    return out


def main():
    import bpy
    HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'addon', 'Assets', 'Vehicles', 'Wheeled', 'Unimog'); D = bpy.data; MAN = {}; MAT = {n: D.materials.new(n) for n in ('Canvas', 'Canvas_Inside', 'Glass')}; assert MAIN[0] + ARCH < ROPE[0], ARCH
    levels = [pieces(k) for k in range(4)]
    for part in levels[0]:
        N = 'Unimog_' + part; c = D.collections.new(N); bpy.context.scene.collection.children.link(c); m = MAN[N] = {'meshes': {}, 'colliders': {}, 'materials': [], 'points': {}, 'bones': {}}
        for k, pcs in enumerate(levels):
            v, f, uv, mi, n = [], [], [], [], []; used = [x for x in MAT if any(p[4] == x for p in pcs[part])]
            for pv, pf, pu, pn, pm in pcs[part]: f += [tuple(i + len(v) for i in q) for q in pf]; v += pv; uv += pu; n += [tuple(q) for q in pn]; mi += [used.index(pm)] * len(pf)
            assert all(0 <= a <= SHEET and 0 <= b <= SHEET for a, b in uv), (N, k, min(uv), max(uv))
            me = D.meshes.new(f'{N}_LOD{k}'); me.from_pydata(v, [], f); [me.materials.append(MAT[x]) for x in used]; me.polygons.foreach_set('material_index', mi); lay = me.uv_layers.new(name='UVMap').data
            for l in me.loops: lay[l.index].uv = [q / SHEET for q in uv[l.vertex_index]]
            me.polygons.foreach_set('use_smooth', [True] * len(f)); me.update(); me.normals_split_custom_set_from_vertices(n); o = D.objects.new(me.name, me); c.objects.link(o); m['meshes'][me.name] = sum(len(p.vertices) - 2 for p in me.polygons); m['materials'] = sorted({*m['materials'], *used})
        f = os.path.join(OUT, N + '.fbx'); bpy.ops.export_scene.fbx(filepath=f, collection=N, global_scale=1.0, check_existing=False, use_selection=False, object_types={'MESH'}, add_leaf_bones=False, bake_anim=False)
        u = os.path.basename(os.path.expanduser('~')).encode(); d = open(f, 'rb').read(); open(f, 'wb').write(d.replace(b'Users\\' + u, b'Users\\' + b'x' * len(u)).replace(b'Users/' + u, b'Users/' + b'x' * len(u)))      # no user name in shared files
        print('CANVAS', N, list(m['meshes'].values()))
    json.dump(MAN, open(os.path.join(HERE, 'export', 'manifest_canvas.json'), 'w', newline='\n'), indent=1)


if __name__ == '__main__': main()
