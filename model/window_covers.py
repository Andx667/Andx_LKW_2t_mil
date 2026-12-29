"""Covers for the windows of the cab (Verdunkelungsplanen), so that no glass flashes: one over the windscreen, one on each door, and a canvas cap over each headlamp. Models and a sheet of their own, no baking.
The cloth is stretched over whatever lies below it, wipers included. Straps with hooks hold it: around the front pillars and in the gap around the doors.
Shape, hems, folds, hooks and the letters on the inside after original covers for vehicles of the same maker (refs/SOURCES.md). The cab is the same on every version; no photo shows the covers on this truck.
Run: blender -b --factory-startup model/unimog.blend -P model/window_covers.py [-- pictures]     -> addon Unimog_Window_Cover_Front, _L, _R and export/manifest_covers.json. Metres, +Y forward"""
import json, math, os, sys
import numpy as np
K, TRUCK = 'Unimog', 'Unimog'
SHEET = 2.5      # the sheet is a square of this many metres
WS = lambda z: 1.715 - (z - 1.905) * .305      # plane of the windscreen, as in build_unimog.py
UNDER = r'(Cab$|Cab_Fine|Cab_Roof$|Door_(Fine_)?[LR]$|Door_Glass|Door_Seal|Windscreen|Wiper)'      # what carries the cloth
# outline: rows from the lower to the upper edge, (height, one end, other end). Across for the windscreen, along the truck for the doors
FRONT = [(1.930, -.906, .906), (2.500, -.850, .850), (2.570, -.838, .838)]
DOOR = [(1.858, .667, 1.375), (1.912, .666, 1.566), (2.400, .653, 1.448), (2.472, .651, 1.372)]      # without the corners where the mirror is screwed on
PIECES = {'Front': ('y', 1, FRONT, (.10, .10), 1.046), 'L': ('x', -1, DOOR, (.10, 1.02), 1.0), 'R': ('x', 1, DOOR, (1.12, 1.02), 1.0)}      # looks along, to which side, outline, place on the sheet, length of the cloth per metre of height
# straps: point on the hem, then where the hook goes, both in the plane of the cover
STRAPS = {'Front': [], 'L': [((.90, 2.472), (.90, 2.497)), ((1.22, 2.472), (1.22, 2.497)), ((.6625, 2.04), (.634, 2.04)), ((.6545, 2.34), (.622, 2.34)), ((1.5195, 2.10), (1.578, 2.10)), ((1.4722, 2.30), (1.506, 2.30))]}
STRAPS['R'] = STRAPS['L']
ROUND = [(s, z, x) for s in (-1, 1) for z, x in ((2.06, .8932), (2.36, .8638))]      # around the front pillars: side, height, place of the hem
PILLAR = lambda z: float(np.interp(z, (1.90, 2.50), (1.672, 1.455)))      # there they end: gap in front of the door
CORNER = lambda z: WS(z) - .020      # just behind the front edge of the pillar
PIVOT = {'L': 'v_door_l01', 'R': 'v_door_r01'}      # bones that carry the covers of the doors
FOLDS = {'Front': ((0,), (2.25,)), 'L': ((.88, 1.10, 1.32), ()), 'R': ((.88, 1.10, 1.32), ())}      # creases from the bag: upright, level
LAMP = (.790, .9435, .1610, .0830, .036, 2.604, 2.566)      # headlamp: across, up, half its width and height, corner, front and rear end of the cap
LETTERS = {'L': (.99, 2.12, .11), 'R': (.99, 2.12, .11)}; LETTER = {'L': (2.20, 1.90), 'R': (2.33, 1.90)}      # height along the truck and up, size; place on the sheet
VIEWS = {'front': ((-1.9, 4.9, 2.5), (0, 1.6, 2.15), 45), 'side': ((-4.0, 2.3, 2.4), (-.95, 1.1, 2.15), 60), 'corner': ((2.3, 3.0, 2.5), (.9, 1.6, 2.2), 60), 'lamp': ((-1.5, 3.7, 1.3), (-.79, 2.58, .95), 80)}


WEB, METAL = (2.20, 1.05), (2.35, 1.05)      # samples on the sheet: webbing runs upwards, 0.7 m; metal


def ends(rows, z):
    """both ends of the outline at a height"""
    q = [r[0] for r in rows]; return tuple(float(np.interp(z, q, [r[i] for r in rows])) for i in (1, 2))


def on_sheet(piece, u, z):
    """place on the sheet in metres. Seen from outside, never mirrored"""
    axis, side, rows, at, long = PIECES[piece]; lo, hi = min(r[1] for r in rows), max(r[2] for r in rows); flip = (axis == 'y') if side > 0 else True
    return at[0] + ((hi - u) if flip else (u - lo)), at[1] + (z - rows[0][0]) * long


def relax(low, fixed, rounds):
    """a taut skin that nowhere sinks below low. fixed: points that stay where they are"""
    w = low.copy(); top = float(low.max()); w[~fixed] = top
    for _ in range(rounds):
        p = np.pad(w, 1, mode='edge'); q = (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]) / 4; w = np.where(fixed, w, np.maximum(low, q))
    return w


def edge(low, pins, rounds=4000):
    """the same for a hem: a line held at its pins"""
    w = low.copy(); w[~pins] = low.max()
    for _ in range(rounds): p = np.pad(w, 1, mode='edge'); w = np.where(pins, w, np.maximum(low, (p[:-2] + p[2:]) / 2))
    return w


class Cloth:
    """one cover: a fine table of places in its plane and how far out the cloth lies there"""
    STEP, GAP = .0125, .007

    def __init__(self, piece, tree):
        self.piece = piece; self.axis, self.side, self.rows, _, self.long = PIECES[piece]; self.tree = tree
        zs = np.unique(np.round([r[0] for r in self.rows], 5)); z = [zs[0]]
        for a, b in zip(zs, zs[1:]): n = max(2, 4 * round((b - a) / self.STEP / 4)); z += [a + (b - a) * (i + 1) / n for i in range(n)]
        wide = max(r[2] - r[1] for r in self.rows); n = 8 * round(wide / self.STEP / 8); self.T = np.linspace(0, 1, n + 1); self.Z = np.array(z)
        self.U = np.array([[ends(self.rows, q)[0] * (1 - t) + ends(self.rows, q)[1] * t for t in self.T] for q in self.Z])
        d = self.STEP * .5; low = np.array([[max(self.cast(u + a, q + b) for a, b in ((0, 0), (d, d), (-d, d), (d, -d), (-d, -d))) for u in r] for q, r in zip(self.Z, self.U)]) + self.GAP
        fixed = np.zeros(low.shape, bool); fixed[0] = fixed[-1] = True; fixed[:, 0] = fixed[:, -1] = True; m, n = low.shape; hooks = STRAPS[piece] + ([((s * x, z), 0) for s, z, x in ROUND] if self.axis == 'y' else [])
        for k, r in ((0, self.rows[0][0]), (-1, self.rows[-1][0])):
            pins = np.zeros(n, bool); pins[[0, -1]] = True
            for (u, z), _ in hooks:
                if abs(z - r) < .003: pins[np.abs(self.U[k] - u).argmin()] = True
            low[k] = edge(low[k], pins) + self.slack(pins)
        for k in (0, -1):
            pins = np.zeros(m, bool); pins[[0, -1]] = True
            for (u, z), _ in hooks:
                if abs(ends(self.rows, z)[k] - u) < .004: pins[np.abs(self.Z - z).argmin()] = True
            low[:, k] = edge(low[:, k], pins) + self.slack(pins)
        w = relax(low, fixed, 5000); self.W = w + self.folds(w)

    @staticmethod
    def slack(pins):
        """between two hooks the hem stands off a little"""
        at = np.flatnonzero(pins); r = np.zeros(len(pins))
        for a, b in zip(at, at[1:]): r[a:b + 1] = np.minimum(.0055, .00022 * (b - a)) * np.sin(np.linspace(0, math.pi, b - a + 1)) ** 2
        return r

    def cast(self, u, z):
        from mathutils import Vector
        o, d = (Vector((u, 6, z)), Vector((0, -1, 0))) if self.axis == 'y' else (Vector((self.side * 3, u, z)), Vector((-self.side, 0, 0))); p = self.tree.ray_cast(o, d)[0]
        return -9. if p is None else p.y if self.axis == 'y' else abs(p.x)

    def folds(self, w):
        """soft waves of a coated cloth that has been folded for years. Only outwards, and none along the hem"""
        z = (self.Z - self.Z[0])[:, None]; u = self.U - self.U.min(); high = self.Z[-1] - self.Z[0]; e = np.minimum(np.minimum(z, high - z), np.minimum(self.U - self.U[:, :1], self.U[:, -1:] - self.U)); near = np.clip(e / .10, 0, 1); near = near * near * (3 - 2 * near)
        r = .0022 * (1 + np.sin(u * 9.1 + z * 3.7 + 1)) + .0012 * (1 + np.sin(u * 21 - z * 13 + .4)) + .0010 * (1 + np.sin(z * 27 + 3 * np.sin(u * 4)))
        up, level = FOLDS[self.piece]
        for c in up: r = r + .0050 * np.exp(-np.abs(self.U - c) / .055)
        for c in level: r = r + .0050 * np.exp(-np.abs(self.Z[:, None] - c) / .055)
        return r * near

    def place(self, u, z, out): return (u, out, z) if self.axis == 'y' else (self.side * out, u, z)

    def out(self, u, z):
        """how far out the cloth lies at a place"""
        i = int(np.abs(self.Z - z).argmin()); return float(np.interp(u, self.U[i], self.W[i]))

    def table(self, level):
        """points, places on the sheet, outward normals. Farther levels take every n-th point and keep the highest around it"""
        k = (2, 4, 8, 16)[level]; from_, m, n = self.W, *self.W.shape; w = from_
        if level: h = k // 2; p = np.pad(from_, h, mode='edge'); w = np.max([p[a:a + m, b:b + n] for a in range(0, 2 * h + 1, max(1, h // 2)) for b in range(0, 2 * h + 1, max(1, h // 2))], axis=0); w[0], w[-1], w[:, 0], w[:, -1] = from_[0], from_[-1], from_[:, 0], from_[:, -1]
        rows = sorted({*range(0, m, k), m - 1, *(int(np.abs(self.Z - r[0]).argmin()) for r in self.rows)}); cols = [*range(0, n, k)]; cols += [n - 1] * (cols[-1] != n - 1)
        P = np.array([[self.place(self.U[i][j], self.Z[i], w[i][j]) for j in cols] for i in rows]); T = [[on_sheet(self.piece, self.U[i][j], self.Z[i]) for j in cols] for i in rows]
        a, b = np.gradient(P, axis=1), np.gradient(P, axis=0); N = np.cross(a, b); N /= np.linalg.norm(N, axis=2, keepdims=True); o = np.array(self.place(0, 0, 1)); N *= np.sign((N * o).sum(axis=2, keepdims=True)); return P, T, N


def facing(v, f, n):
    """turns every face so that it looks where its normals point"""
    r = []
    for q in f: a = np.cross(np.subtract(v[q[1]], v[q[0]]), np.subtract(v[q[2]], v[q[0]])); r.append(q if a.dot(sum(np.array(n[i]) for i in q)) > 0 else q[::-1])
    return r


def cloth(c, level):
    """both sides and the edge between them"""
    P, T, N = c.table(level); m, n = P.shape[:2]; flat = lambda a: [tuple(p) for r in a for p in r]; f = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(m - 1) for j in range(n - 1)]; parts = []
    back = P - N * .003 if level < 3 else P
    for q, s in ((P, 1), (back, -1)): v, k = flat(q), flat(N * s); parts.append((v, facing(v, f, k), flat(T), k))
    if level < 2:      # the hem
        way = [(0, j) for j in range(n)] + [(i, n - 1) for i in range(1, m)] + [(m - 1, j) for j in range(n - 2, -1, -1)] + [(i, 0) for i in range(m - 2, 0, -1)]; mid = P.mean(axis=(0, 1)); v, t, k, f = [], [], [], []
        for x, (a, b) in enumerate(zip(way, way[1:] + way[:1])):
            d = P[b] - P[a]; o = np.cross(d, N[a]); o /= np.linalg.norm(o); o *= np.sign(o.dot((P[a] + P[b]) / 2 - mid)); v += [tuple(P[a]), tuple(P[b]), tuple(back[b]), tuple(back[a])]; t += [T[a[0]][a[1]], T[b[0]][b[1]], T[b[0]][b[1]], T[a[0]][a[1]]]; k += [tuple(o)] * 4; f.append(tuple(range(4 * x, 4 * x + 4)))
        parts.append((v, facing(v, f, k), t, k))
    return parts


def strap(points, outs, wide=.024, thick=.0022):
    """webbing along points; outs: where its face looks at each of them"""
    P = [np.array(p, 'f8') for p in points]; v, t, k, f = [], [], [], []; way = 0
    ring = []
    for i, p in enumerate(P):
        d = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]; d /= np.linalg.norm(d); o = np.array(outs[i], 'f8'); o -= d * o.dot(d); o /= np.linalg.norm(o); s = np.cross(d, o); way += np.linalg.norm(p - P[i - 1]) if i else 0; ring.append(([p + s * a + o * b for a, b in ((-wide / 2, thick), (wide / 2, thick), (wide / 2, 0), (-wide / 2, 0))], (o, s, -o, -s), way))
    for (a, na, wa), (b, nb, wb) in zip(ring, ring[1:]):
        for e in range(4):
            g = (e + 1) % 4; x = len(v); v += [tuple(q) for q in (a[e], a[g], b[g], b[e])]; k += [tuple(na[e]), tuple(na[e]), tuple(nb[e]), tuple(nb[e])]; f.append((x, x + 1, x + 2, x + 3)); q = (.004, .020) if e in (0, 2) else (.011, .013); t += [(WEB[0] + q[0], WEB[1] + wa), (WEB[0] + q[1], WEB[1] + wa), (WEB[0] + q[1], WEB[1] + wb), (WEB[0] + q[0], WEB[1] + wb)]
    p, o, w = ring[-1]; x = len(v); d = P[-1] - P[-2]; v += [tuple(q) for q in p]; k += [tuple(d / np.linalg.norm(d))] * 4; t += [(WEB[0] + .01, WEB[1] + w)] * 4; f.append((x, x + 1, x + 2, x + 3))
    return v, facing(v, f, k), t, k


def wire(points, r=.0032, n=6):
    """bent wire"""
    P = [np.array(p, 'f8') for p in points]; v, t, k, f = [], [], [], []; s = None
    for i, p in enumerate(P):
        d = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]; d /= np.linalg.norm(d); s = np.cross(d, (.3, .2, .93)) if s is None else s - d * s.dot(d); s /= np.linalg.norm(s); b = np.cross(d, s)
        for q in range(n): c = s * math.cos(2 * math.pi * q / n) + b * math.sin(2 * math.pi * q / n); v.append(tuple(p + c * r)); k.append(tuple(c)); t.append((METAL[0] + .02 * math.cos(2 * math.pi * q / n), METAL[1] + .02 + .5 * i / len(P)))
    f = [(i * n + q, i * n + (q + 1) % n, (i + 1) * n + (q + 1) % n, (i + 1) * n + q) for i in range(len(P) - 1) for q in range(n)]; return v, facing(v, f, k), t, k


def fittings(c, level):
    """straps with their hooks"""
    if level > 1: return []
    r = []
    for (u, z), (a, b) in STRAPS[c.piece]:
        d = np.array((a - u, b - z)); far = float(np.linalg.norm(d)); d /= far; o = np.array(c.place(0, 0, 1)); at = lambda s, h: np.array(c.place(u + d[0] * s, z + d[1] * s, h)); h = c.out(u, z); e = max(c.cast(a, b), h - .022)      # in a gap the ray finds nothing
        r.append(strap([at(-.050, c.out(u - d[0] * .05, z - d[1] * .05) + .0005), at(-.012, c.out(u - d[0] * .012, z - d[1] * .012) + .001), at(.002, h + .001), at(max(far - .016, .006), max(h - .002, e + .012))], [o] * 4))
        if level == 0: s = np.cross(o, (at(1, 0) - at(0, 0))); q = max(h - .001, e + .013); r.append(wire([at(far - .018, q) - s * .008, at(far - .018, q) + s * .008, at(far - .006, q + .002) + s * .006, at(far + .004, q + .001) + s * .002, at(far + .007, max(e + .006, q - .006)), at(far + .002, e + .003)]))
    if c.axis == 'y':
        for s, z, x in ROUND:
            y = c.out(s * x, z); skin = lambda q, z=z: Side.cast(s, q, z); o, p = np.array((0, 1., 0)), np.array((s, 0, 0.)); k = max(skin(CORNER(z)), x + .004) + .004
            r.append(strap([(s * (x - .05), c.out(s * (x - .05), z) + .0005, z), (s * (x - .012), c.out(s * (x - .012), z) + .001, z), (s * (x + .002), y + .001, z), (s * k, max(y - .010, CORNER(z)), z), (s * (skin(CORNER(z)) + .005), CORNER(z) - .006, z), (s * (skin(PILLAR(z) + .012) + .005), PILLAR(z) + .012, z)], [o, o, o, o + p, p, p]))
            if level == 0: h = skin(PILLAR(z) + .008) + .006; r.append(wire([(s * h, PILLAR(z) + .014, z - .009), (s * h, PILLAR(z) + .014, z + .009), (s * (h + .002), PILLAR(z) + .002, z + .007), (s * h, PILLAR(z) - .008, z + .002), (s * (h - .006), PILLAR(z) - .010, z)]))
    return r


class Side:
    """the skin of the cab beside the windscreen"""
    tree = None

    @classmethod
    def cast(k, s, y, z):
        from mathutils import Vector
        p = k.tree.ray_cast(Vector((s * 3, y, z)), Vector((-s, 0, 0)))[0]; return abs(p.x) if p else 0


GLASS = {'Front': r'Windscreen(_[LR])?$', 'L': 'Door_Glass_L$', 'R': 'Door_Glass_R$'}


def panes(c, objects):
    """what the crew sees of the cloth: faces directly inside the panes, looking into the cab. Behind the glass the sky's reflection would cover it"""
    import re
    parts = []; n0 = np.array(c.place(0, 0, -1), 'f8')
    for o in objects:
        if not re.match(GLASS[c.piece], o.name): continue
        turn = o.matrix_world.to_3x3().inverted().transposed(); big = [(p, np.array((turn @ p.normal).normalized())) for p in o.data.polygons]; big = [(p, n) for p, n in big if abs(n.dot(n0)) > .9]; p, n = max(big, key=lambda q: np.mean([np.array(o.matrix_world @ o.data.vertices[i].co).dot(n0) for i in q[0].vertices])); n = n * np.sign(n.dot(n0))
        P = [np.array(o.matrix_world @ o.data.vertices[i].co) + n * .002 for i in p.vertices]; a = 0 if c.axis == 'y' else 1; v = [tuple(q) for q in P]; f = [tuple(range(len(v)))]; parts.append((v, facing(v, f, [n] * len(v)), [on_sheet(c.piece, q[a], q[2]) for q in P], [tuple(n)] * len(v)))
        if c.piece in LETTERS:      # painted letter, as on the original
            u, z, w = LETTERS[c.piece]; x, y = LETTER[c.piece]; b = 1 - a; corner = [(i, j) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; v = []
            for i, j in corner: q = np.zeros(3); q[a], q[2] = u + i * w / 2, z + j * w / 2; q[b] = P[0][b] - (n[a] * (q[a] - P[0][a]) + n[2] * (q[2] - P[0][2])) / n[b]; v.append(tuple(q + n * .0015))
            parts.append((v, facing(v, [(0, 1, 2, 3)], [n] * 4), [(x + (.5 - c.side * i / 2) * w, y + (j + 1) / 2 * w) for i, j in corner], [tuple(n)] * 4))
    assert parts, 'no pane for ' + c.piece; return parts


DISC, BAND = (.30, 2.02), (.52, 1.86)      # caps of the headlamps on the sheet: middle of the front, start of the band around it


def rim(inset, n):
    """rounded rectangle, a circle if the corner is as large as the rest; n points, always at the same angles"""
    _, _, hx, hz, r, _, _ = LAMP; q = r if inset > .01 else r - inset; less = 1 - inset / min(hx, hz) if inset > .01 else 1; p = []      # far inside the whole shape shrinks
    for k in range(n): a = 2 * math.pi * (k + .5) / n; c, s = math.cos(a), math.sin(a); p.append(((math.copysign(hx - r, c) + q * c) * less, (math.copysign(hz - r, s) + q * s) * less))
    return p


def smooth(v, f, way):
    """normals from the faces, which all look along way"""
    r, n = [], np.zeros((len(v), 3))
    for q in f:
        a = np.cross(np.subtract(v[q[1]], v[q[0]]), np.subtract(v[q[2]], v[q[0]])); g = a.dot(sum(way[i] for i in q)) > 0; r.append(q if g else q[::-1])
        for i in q: n[i] += a if g else -a
    return r, [tuple(x) for x in n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)]


def caps(level):
    """a cap over each headlamp: front with a piped seam, band with an elastic hem"""
    n = (64, 32, 16, 8)[level]; cx, cz, hx, hz, _, front, back = LAMP; parts = []; full = level < 2
    for s in (-1, 1):
        wave = lambda k, a, b: a * math.sin(2 * math.pi * b * k / n + s) if full else 0; at = lambda p, y: (s * cx + p[0], y, cz + p[1])
        rows = [(min(hx, hz) * .55, front + .002), (min(hx, hz) * .22, front + .0015), (.007, front)] if full else [(.007, front)]; v, t = [at((0, 0), front + .003)], [DISC]; f = []
        for i, (d, y) in enumerate(rows):
            for k, p in enumerate(rim(d, n)): v.append(at(p, y + wave(k, .0012 if i == 1 else .0004, 5))); t.append((DISC[0] - p[0], DISC[1] + p[1]))
            f += [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)] if i == 0 else [(1 + (i - 1) * n + k, 1 + (i - 1) * n + (k + 1) % n, 1 + i * n + (k + 1) % n, 1 + i * n + k) for k in range(n)]
        g, m = smooth(v, f, [np.array((0, 1., 0))] * len(v)); parts.append((v, g, t, m))
        deep = front - back; rows = [(.007, front), (.0015, front + .0022), (-.0025, front + .0005), (-.0030, front - .004), (.0005, front - .007), (.0010, front - deep * .5), (.0025, back + .015), (.0060, back + .010), (.0085, back)] if full else [(.007, front), (-.002, front - .002), (.007, back)]
        v, t, f, way = [], [], [], []; long = [0.]; P = rim(0, n)
        for a, b in zip(P, P[1:] + P[:1]): long.append(long[-1] + math.dist(a, b))
        for i, (d, y) in enumerate(rows):
            e = max(0, i - 4) / 4
            for k in range(n + 1): p = rim(d + (wave(k % n, .0022, 16) + wave(k % n, .0012, 7)) * e, n)[k % n]; v.append(at(p, y + wave(k % n, .0018, 16) * (i == 8))); t.append((BAND[0] + long[k], BAND[1] + (front + .004 - y) * 1.0)); q = P[k % n]; way.append(np.array((q[0], .35 * max(hx, hz) if i < 3 else 0, q[1])))
        w = n + 1; f = [(i * w + k, i * w + k + 1, (i + 1) * w + k + 1, (i + 1) * w + k) for i in range(len(rows) - 1) for k in range(n)]; g, m = smooth(v, f, way)
        for i in range(len(rows)): a, b = np.array(m[i * w]), np.array(m[i * w + n]); c = (a + b) / max(np.linalg.norm(a + b), 1e-9); m[i * w] = m[i * w + n] = tuple(c)
        parts.append((v, g, t, m))
    return parts


def main():
    import bpy, re
    from mathutils.bvhtree import BVHTree
    HERE = os.path.dirname(os.path.abspath(bpy.data.filepath)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True; OUT = os.path.join(HERE, '..', 'addon', 'Assets', 'Vehicles', 'Wheeled', TRUCK); D = bpy.data; deps = bpy.context.evaluated_depsgraph_get(); V, F = [], []
    for o in D.objects:
        if o.type in ('MESH', 'CURVE') and re.match(UNDER, o.name) and not o.name.startswith('In_'):
            e = o.evaluated_get(deps); me = e.to_mesh(); k = len(V); V += [o.matrix_world @ q.co for q in me.vertices]; F += [tuple(k + i for i in p.vertices) for p in me.polygons]; e.to_mesh_clear()
    tree = Side.tree = BVHTree.FromPolygons(V, F); mat, dark = D.materials.new('Window_Cover'), D.materials.new('Window_Cover_Inside'); MAN = {}; base = json.load(open(os.path.join(HERE, 'export', 'manifest.json'))); made = []; bones = {k: v for m in base.values() if isinstance(m, dict) for k, v in (m.get('bones') or {}).items() if isinstance(v, (list, tuple))}
    for piece in PIECES:
        N = f'{K}_Window_Cover_{piece}'; c = Cloth(piece, tree); at = np.array(bones[PIVOT[piece]] if piece in PIVOT else (0, 0, 0), 'f8'); q = D.collections.new(N); bpy.context.scene.collection.children.link(q); m = MAN[N] = {'meshes': {}, 'colliders': {}, 'materials': ['Window_Cover', 'Window_Cover_Inside'], 'points': {}, 'bones': {}}
        for level in range(4):
            v, f, uv, n, slot = [], [], [], [], []; inner = panes(c, D.objects)
            for x, (pv, pf, pu, pn) in enumerate(inner + cloth(c, level) + fittings(c, level) + (caps(level) if piece == 'Front' else [])): slot += [int(x < len(inner))] * len(pf); f += [tuple(i + len(v) for i in g) for g in pf]; v += [tuple(np.array(p) - at) for p in pv]; uv += pu; n += [tuple(g) for g in pn]
            assert all(0 <= a <= SHEET and 0 <= b <= SHEET for a, b in uv), (N, level, min(uv), max(uv))
            me = D.meshes.new(f'{N}_LOD{level}'); me.from_pydata(v, [], f); me.materials.append(mat); me.materials.append(dark); lay = me.uv_layers.new(name='UVMap').data
            for l in me.loops: lay[l.index].uv = [g / SHEET for g in uv[l.vertex_index]]
            me.polygons.foreach_set('use_smooth', [True] * len(f)); me.polygons.foreach_set('material_index', slot); me.update(); me.normals_split_custom_set_from_vertices(n); o = D.objects.new(me.name, me); q.objects.link(o); m['meshes'][me.name] = sum(len(p.vertices) - 2 for p in me.polygons)
            if level: o.hide_render = o.hide_viewport = True
            else: made.append((o, at))
        f = os.path.join(OUT, N + '.fbx')
        for o in q.objects: o.hide_viewport = False
        bpy.ops.export_scene.fbx(filepath=f, collection=N, global_scale=1.0, check_existing=False, use_selection=False, object_types={'MESH'}, add_leaf_bones=False, bake_anim=False); no_user_name(f)
        print('COVER', N, list(m['meshes'].values()), 'stands out up to %.3f m' % (c.W.max() - np.median(c.W)), 'pivot', at.round(3).tolist())
    json.dump(MAN, open(os.path.join(HERE, 'export', 'manifest_covers.json'), 'w', newline='\n'), indent=1)
    if 'pictures' in sys.argv: pictures(made, HERE)


def no_user_name(fbx):
    """takes the name of the user out of the paths in the file"""
    user = os.path.basename(os.path.expanduser('~')).encode(); data = open(fbx, 'rb').read()
    for s in (b'\\', b'/'): data = data.replace(b'Users' + s + user, b'Users' + s + b'x' * len(user))
    open(fbx, 'wb').write(data)


def pictures(made, here):
    """the covers on the truck, grey, to look at the shape"""
    import bpy
    from mathutils import Vector
    s = bpy.context.scene; s.render.engine = 'BLENDER_WORKBENCH'; s.display.shading.light = 'STUDIO'; s.display.shading.color_type = 'MATERIAL'; s.display.shading.show_cavity = True; s.display.shading.show_object_outline = False; s.render.resolution_x, s.render.resolution_y = 1300, 900; bpy.data.materials['Window_Cover'].diffuse_color = (.30, .34, .16, 1)
    for o, at in made: o.location = at
    for o in bpy.data.objects: o.hide_render = o.hide_render or bool(o.get('coarse'))
    cam = bpy.data.objects.new('View', bpy.data.cameras.new('View')); s.collection.objects.link(cam); s.camera = cam; os.makedirs(os.path.join(here, 'renders'), exist_ok=True)
    for name, (p, q, lens) in VIEWS.items(): cam.location = p; cam.rotation_euler = (Vector(q) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens; s.render.filepath = os.path.join(here, 'renders', f'covers_{name}.png'); bpy.ops.render.render(write_still=True)


if __name__ == '__main__': main()
