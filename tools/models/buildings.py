"""Buildings: air base, Raqhrad, border fort, desert villages. Doorways are at least 1.2 m wide so squads can move through."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from kit import *
PLA = Mat('plaster', '#d9cbb0', 0, 1, .1, tint=1); PLW = Mat('plasterworn', '#cbb994', 0, 1, .1, tint=1); INT = Mat('plaster', '#cfc8b8', 0, 1, 0); CON = Mat('concrete', '#b3aa9a', 0, 1, .1); CNW = Mat('concworn', '#a89d8a', 0, 1, .1); CPN = Mat('concpanel', '#b9ad98', 0, 1, .1); TIL = Mat('tile', '#c9beab', 0, .7, 0); COR = Mat('corrugated', '#b7b1a2', .25, 1, .4, tint=1); STL = Mat('steel', '#55534f', .5, 1.1, .8); WHT = Mat('paint', '#e6e0d2', 0, .9, .5); DRK = Mat('flat', '#17181a', 0, .5, 0); GLS = Mat('flat', '#26323a', .5, .10, 0); WOD = Mat('planks', '#7c5c3c', 0, 1, .2); GLD = Mat('steel', '#e8b84a', 1, .45, .1); MRB = Mat('marble', '#e4ddd0', 0, .55, 0); PAV = Mat('paving', '#b5a78f', 0, 1, 0); RED = Mat('fabric', '#94141a', 0, 1, 0); STN = Mat('sandstone', '#cdb488', 0, 1, .1); BRK = Mat('brick', None, 0, 1, .1); GRN = Mat('paint', '#5d6b46', 0, 1, .7); RST = Mat('rust', None, .3, 1, .2); LIT = Mat('flat', '#ffe2ad', 0, .5, 0, emis=1); RUB = Mat('rubble', None, 0, 1, 0)
def wx(m, x0, x1, z, y0, y1, t, out, inn, holes=(), flip=False, **k): m.slab(x0, y0, z - t / 2, x1, y1, z + t / 2, {('+z' if flip else '-z'): out, ('-z' if flip else '+z'): inn, '*': out}, [(a - x0, b - y0, c - x0, d - y0) for a, b, c, d in holes], **k)
def wz(m, z0, z1, x, y0, y1, t, out, inn, holes=(), flip=False, **k): m.slab(x - t / 2, y0, z0, x + t / 2, y1, z1, {('+x' if flip else '-x'): out, ('-x' if flip else '+x'): inn, '*': out}, [(a - z0, b - y0, c - z0, d - y0) for a, b, c, d in holes], **k)
def shell(m, x0, z0, x1, z1, y0, y1, t, out, inn, fr=(), bk=(), lf=(), rt=(), **k):
    """Four outer walls. Openings are (start, bottom, end, top) in world units along each wall."""
    wx(m, x0, x1, z0, y0, y1, t, out, inn, fr, **k); wx(m, x0, x1, z1, y0, y1, t, out, inn, bk, True, **k); wz(m, z0 + t / 2, z1 - t / 2, x0, y0, y1, t, out, inn, lf, **k); wz(m, z0 + t / 2, z1 - t / 2, x1, y0, y1, t, out, inn, rt, True, **k)
def frame(m, ax, h, p, mat=WOD, glass=None, bars=False, sill=None, t=.12):
    """Window or door trim around opening h=(a,b,c,d) in the wall plane at p."""
    a, b, c, d = h; mk = (lambda u, y, w: (u, y, p + w)) if ax == 'x' else (lambda u, y, w: (p + w, y, u)); sz = (lambda l, hh, dd: (l, hh, dd)) if ax == 'x' else (lambda l, hh, dd: (dd, hh, l)); dr = b < .05 or (b % 3.2) < .05
    for u in (a + .03, c - .03): m.box(mk(u, (b + d) / 2, 0), sz(.06, d - b, t), mat, b=.008, seg=1, d=1)
    m.box(mk((a + c) / 2, d - .03, 0), sz(c - a, .06, t), mat, b=.008, seg=1, d=1)
    if not dr: m.box(mk((a + c) / 2, b + .03, 0), sz(c - a, .06, t), mat, b=.008, seg=1, d=1); m.box(mk((a + c) / 2, (b + d) / 2, 0), sz(.045, d - b, .05), mat, b=.006, seg=1, d=1)
    if glass: m.box(mk((a + c) / 2, (b + d) / 2, 0), sz(c - a - .1, d - b - .1, .012), glass, b=0, d=2)
    if bars: [m.box(mk(a + (c - a) * (i + 1) / 6, (b + d) / 2, .06), sz(.02, d - b, .02), STL, b=0, d=0) for i in range(5)]
    if sill: m.box(mk((a + c) / 2, b - .04, sill), sz(c - a + .24, .08, .22), CON, b=.012, seg=1, d=1)
def stairs(m, x, y0, z0, y1, L, w, mat, ry=0, rail=True, solid=True):
    """Flight from z0 climbing toward -Z (local). The collider is a ramp, which is kinder to feet and navigation."""
    with m.at(x, y0, z0, 0, ry, 0):
        H = y1 - y0; n = max(2, round(H / .18)); a = math.degrees(math.atan2(H, L)); 
        for i in range(n): m.box((0, H * (i + 1) / n - H / n / 2 if not solid else H * (i + 1) / n / 2, -L * (i + .5) / n), (w, H / n if not solid else H * (i + 1) / n, L / n + (0 if solid else .04)), mat, b=.008, seg=1, d=1)
        if m.lod == 2: m.prism([(0, 0), (-L, H), (-L, 0)], w, mat, b=0)
        ln = math.hypot(H, L); m.col((0, H / 2 - .10 * math.cos(math.radians(a)), -L / 2 - .1 * math.sin(math.radians(a))), (w, .2, ln), (a, 0, 0))
        if rail:
            for sx in both(m): m.tube([(w / 2 - .04, .95, 0), (w / 2 - .04, H + .95, -L)], .025, STL, 6, d=1); [m.box((w / 2 - .04, H * k / 5 + .5, -L * k / 5), (.025, .95, .025), STL, b=0, d=0) for k in range(6)]
def parapet(m, x0, z0, x1, z1, y, h, t, mat, inn=None, gap=None):
    for a, b, c, d in ((x0, z0, x1, z0 + t), (x0, z1 - t, x1, z1), (x0, z0 + t, x0 + t, z1 - t), (x1 - t, z0 + t, x1, z1 - t)):
        if gap and gap(a, b, c, d): continue
        m.slab(a, y, b, c, y + h, d, mat); 
def ac(m, c, ry=0):
    with m.at(*c, 0, ry, 0): m.box((0, 0, 0), (.8, .55, .32), WHT, b=.03, d=1); m.cyl((-.12, 0, -.17), .2, .02, DRK, 'z', 16, d=0); m.box((0, -.32, .05), (.7, .04, .3), STL, b=0, d=0)
def tank(m, c): m.cyl((c[0], c[1] + .95, c[2]), .62, 1.2, WHT, 'y', 18, b=.06, d=1); [m.box((c[0] + a, c[1] + .17, c[2] + b), (.07, .35, .07), STL, b=0, d=0) for a in (-.4, .4) for b in (-.4, .4)]; m.col((c[0], c[1] + .8, c[2]), (1.1, 1.6, 1.1))
def house_a(m):
    W = [(-3.9, 1.0, -2.7, 2.2), (2.5, 1.0, 3.7, 2.2)]; D = (-.7, 0, .7, 2.25); shell(m, -5, -4, 5, 4, 0, 3.3, .3, PLA, INT, [W[0], D, W[1]], [(-3.6, 1.0, -2.4, 2.2), (1.6, 0, 2.9, 2.2)], [(-1.8, 1.0, -.6, 2.2)], [(-1.0, 1.0, .2, 2.2)])
    for h in W: frame(m, 'x', h, -4, sill=-.16, bars=True)
    frame(m, 'x', D, -4); frame(m, 'x', (-3.6, 1.0, -2.4, 2.2), 4, sill=.16); frame(m, 'x', (1.6, 0, 2.9, 2.2), 4); frame(m, 'z', (-1.8, 1.0, -.6, 2.2), -5); frame(m, 'z', (-1.0, 1.0, .2, 2.2), 5)
    m.slab(-4.85, -.1, -3.85, 4.85, .04, 3.85, TIL); m.slab(-5.15, 3.3, -4.15, 5.15, 3.55, 4.15, {'-y': INT, '*': CNW}); parapet(m, -5.15, -4.15, 5.15, 4.15, 3.55, .75, .2, PLA, gap=lambda a, b, c, d: a > 4); m.slab(4.95, 3.55, -4.0, 5.15, 4.3, 2.2, PLA)
    wz(m, -3.85, 3.85, .9, .04, 3.3, .18, INT, INT, [(1.0, .04, 2.4, 2.2)]); stairs(m, 5.85, 0, 3.4 - 6.2, 3.55, 5.2, 1.2, CNW, 180); m.slab(5.25, 3.35, 2.3, 6.45, 3.55, 3.9, CNW)
    m.box((-.0, 2.55, -4.45), (2.2, .1, .9), CON, b=.02, d=1); ac(m, (3.1, 2.6, -4.32)); tank(m, (-3.4, 3.55, 2.4)); m.tube([(-4.98, 3.5, -3.6), (-5.2, 3.4, -3.6), (-5.2, .2, -3.6)], .045, STL, 6, d=0); m.tube([(-2, 3.55, 1), (-2, 5.4, 1)], .02, STL, 5, d=0); m.tube([(-2.6, 5.2, 1), (-1.4, 5.2, 1)], .012, STL, 4, d=0)
def house_b(m):
    H = 3.2; f0 = [(-4.9, 1, -3.5, 2.3), (-.8, 0, .8, 2.35), (3.2, 1, 4.6, 2.3)]; f1 = [(-4.7, 4.2, -3.5, 5.5), (-1.0, 3.35, 1.0, 5.5), (3.3, 4.2, 4.5, 5.5)]; bk = [(-4.4, 0, -3.1, 2.2), (2.6, 1, 3.9, 2.3)]; b1 = [(-4.4, 4.2, -3.2, 5.5), (2.6, 4.2, 3.9, 5.5)]; s0 = [(-2.4, 1, -1.2, 2.3)]; s1 = [(-2.4, 4.2, -1.2, 5.5), (2, 4.2, 3.2, 5.5)]
    shell(m, -6, -5, 6, 5, 0, H, .3, PLA, INT, f0, bk, s0, s0); shell(m, -6, -5, 6, 5, H, 2 * H + .1, .3, PLA, INT, f1, b1, s1, s1)
    for h in f0 + f1: frame(m, 'x', h, -5, sill=-.16 if h[1] % 3.2 > .5 else None)
    for h in bk + b1: frame(m, 'x', h, 5, sill=.16 if h[1] % 3.2 > .5 else None)
    for h in s0 + s1: frame(m, 'z', h, -6); frame(m, 'z', h, 6)
    m.slab(-5.85, -.1, -4.85, 5.85, .04, 4.85, TIL); m.slab(-5.85, H - .1, -4.85, 5.85, H + .1, 4.85, {'+y': TIL, '*': INT}, [(4.55, 4.0, 10.6, 5.6)]); m.slab(-6.15, 6.5, -5.15, 6.15, 6.75, 5.15, {'-y': INT, '*': CNW}, [(1.0, 7.4, 6.2, 8.9)]); parapet(m, -6.15, -5.15, 6.15, 5.15, 6.75, .8, .2, PLA)
    stairs(m, 4.75, .04, -.15, H + .1, 5.6, 1.3, CNW, 90); stairs(m, -4.9, H + .1, 3.0, 6.75, 4.6, 1.3, CNW, -90)
    wx(m, -5.85, 5.85, 1.0, .04, H - .1, .18, INT, INT, [(-4.0, .04, -2.6, 2.2), (3.0, .04, 4.4, 2.2)]); wz(m, -4.85, -.9, .4, H + .1, 6.5, .18, INT, INT, [(-3.4, H + .1, -2.0, 5.4)])
    m.slab(-1.9, 3.15, -6.3, 1.9, 3.35, -5.15, CON); [m.box((x, 3.85, -6.25), (.05, .95, .05), STL, b=0, d=1) for x in np.linspace(-1.85, 1.85, 14)]; m.box((0, 4.32, -6.25), (3.8, .06, .07), STL, b=.01, d=1); m.col((0, 3.85, -6.25), (3.8, 1, .1)); ac(m, (5.2, 4.9, -5.32)); tank(m, (3.6, 6.75, -2.6)); tank(m, (2.0, 6.75, -3.2)); m.cyl((-4, 7.6, -3), .5, .05, WHT, 'y', 18, r=(55, 30, 0), d=1); m.box((-4, 7.2, -3), (.05, .9, .05), STL, b=0, d=1)
def ruin(m, w=10, d=8, h=3.3, two=False):
    rng = np.random.default_rng(3); t = .3
    for (ax, a0, a1, p) in (('x', -w / 2, w / 2, -d / 2), ('x', -w / 2, w / 2, d / 2), ('z', -d / 2, d / 2, -w / 2), ('z', -d / 2, d / 2, w / 2)):
        n = 7; e = np.linspace(a0, a1, n + 1)
        for i in range(n):
            hh = max(.25, h * (.25 + .75 * rng.random() ** 1.2) * (1.0 if i in (0, n - 1) else .62)); 
            if rng.random() < .16: continue
            c = (e[i] + e[i + 1]) / 2; L = e[i + 1] - e[i]
            if ax == 'x': m.box((c, hh / 2, p), (L, hh, t), PLW, b=.02, seg=1, shear=(rng.uniform(-.12, .12), 0)); m.col((c, hh / 2, p), (L, hh, t))
            else: m.box((p, hh / 2, c), (t, hh, L), PLW, b=.02, seg=1, shear=(0, rng.uniform(-.12, .12))); m.col((p, hh / 2, c), (t, hh, L))
    mound(m, w * .44, d * .42, 1.3 if not two else 2.0, 5); m.slab(-w * .1, .9, -d * .1, w * .42, 1.12, d * .4, CNW, col=False) if False else None
    for i in range(9): m.box((rng.uniform(-w, w) * .4, rng.uniform(.4, 1.2), rng.uniform(-d, d) * .4), (rng.uniform(.8, 2.4), .16, rng.uniform(.6, 1.8)), CNW, r=(rng.uniform(-35, 35), rng.uniform(0, 180), rng.uniform(-35, 35)), b=.02, seg=1, d=1)
    for i in range(12): p = np.array([rng.uniform(-w, w) * .4, .6, rng.uniform(-d, d) * .4]); m.tube([p, p + [rng.uniform(-.3, .3), .8, rng.uniform(-.3, .3)], p + [rng.uniform(-.9, .9), 1.3, rng.uniform(-.9, .9)]], .012, RST, 4, d=0)
def mound(m, rx, rz, h, seed, mat=RUB, col=True):
    n = (15, 9, 5)[m.lod]; rng = np.random.default_rng(seed); ph = rng.uniform(0, 9, 4); V = []; F = []
    for j in range(n + 1):
        for i in range(n + 1):
            u, v = i / n * 2 - 1, j / n * 2 - 1; r = min(1, math.hypot(u, v)); y = h * (1 - r * r) * (.75 + .35 * math.sin(u * 5 + ph[0]) * math.cos(v * 6 + ph[1])) + .16 * h * math.sin(u * 13 + ph[2]) * math.sin(v * 15 + ph[3]) * (1 - r); V.append((u * rx * 1.05, max(-.15, y - .08), v * rz * 1.05))
    for j in range(n):
        for i in range(n): a = j * (n + 1) + i; F.append((a, a + n + 1, a + n + 2, a + 1))
    m.add(V, F, mat, smooth=50)
    if col: m.col((0, h * .30, 0), (rx * 1.25, h * .62, rz * 1.25)); m.col((0, h * .5, 0), (rx * .7, h * .8, rz * .7))
def ruin_b(m): ruin(m, 12, 10, 5.4, True)
def hangar(m):
    """44 m wide, open front, steel frame. The heart of the airport fight."""
    W, D, E, R = 22, 20, 9, 13.5
    for i, z in enumerate(np.linspace(-D + .4, D - .4, 6)):
        for sx in both(m):
            m.box((W - .5, E / 2, z), (.5, E, .3), GRN, b=.02, seg=1); m.col((W - .5, E / 2, z), (.6, E, .5)); m.prism([(W - .5, E - .3), (0, R - .5), (0, R - 1.3), (W - 1.2, E - 1.6)], .22, GRN, (0, 0, z), axis='z', b=0, d=2)
            if m.lod == 0: [m.tube([(x, E + (W - x) / W * (R - E) - .6, z), (x - 1.6, E + (W - x) / W * (R - E) - 1.35, z)], .06, GRN, 5, d=0) for x in range(4, 20, 3)]
    for sx in both(m):
        wz(m, -D, D, W, 0, E, .16, COR, COR, [(3, 0, 4.6, 2.3)] if sx > 0 else [(-6, 0, -4.4, 2.3)], True, cell=2.5); m.slab(W - .3, 0, -D, W + .12, 1.1, D, CON, [(23, 0, 24.6, 1.1)] if sx > 0 else [(14, 0, 15.6, 1.1)], cell=2.5)
        for k in range(8): a, b = k / 8, (k + 1) / 8; x0, x1 = W * (1 - a) + .6 * (1 - a), W * (1 - b); y0, y1 = E + a * (R - E), E + b * (R - E); m.add([(x0, y0, -D - .6), (x1, y1, -D - .6), (x1, y1, D + .6), (x0, y0, D + .6)], [(0, 3, 2, 1)], COR if k != 4 else Mat('flat', '#cfd6d6', 0, .5, 0, emis=0)); m.add([(x0, y0 - .12, -D - .6), (x1, y1 - .12, -D - .6), (x1, y1 - .12, D + .6), (x0, y0 - .12, D + .6)], [(0, 1, 2, 3)], COR)
        a = math.degrees(math.atan2(R - E, W)); m.col((W / 2, (E + R) / 2, 0), (math.hypot(W, R - E) + .6, .3, 2 * D + 1.2), (0, 0, -a))
        m.box((W - 3.4, E / 2 - .2, -D - .25), (6.2, E - .5, .22), COR, b=.02, seg=1); m.col((W - 3.4, E / 2, -D - .25), (6.2, E, .3)); m.prism([(W, E - .4), (0, E - .4), (0, R), (W, E)], .14, COR, (0, 0, -D - .05), axis='z', b=0); m.prism([(W, E - .1), (0, E - .1), (0, R), (W, E)], .14, COR, (0, 0, D), axis='z', b=0); m.box((W * .7, 6.6, D - .3), (6, 1.6, .06), Mat('flat', '#d5dad6', 0, .4, 0), b=0, d=1)
    m.col((0, E + 1, -D - .05), (2 * W, 2.6, .2)); wx(m, -W, W, D, 0, E, .16, COR, COR, [(-1, 0, 1, 2.4)], True, cell=2.5); m.slab(-W, -.1, -D, W, .03, D, CPN, cell=4)
    for x in range(-14, 15, 7): m.box((x, E + 1.1, 0), (.5, .16, 28), LIT if x % 14 == 0 else STL, b=0, d=1)
    # mezzanine office at the back corner
    m.slab(12, 3.3, 11, 21.6, 3.55, 19.8, {'+y': WOD, '*': CON}); wz(m, 11, 19.8, 12, 3.55, 6.4, .14, PLA, INT, [(11.35, 3.55, 13.35, 5.7), (15, 4.5, 18.6, 5.8)]); wx(m, 12, 21.6, 11, 3.55, 6.4, .14, PLA, INT, [(13.2, 4.5, 20, 5.8)]); [m.box((x, 1.65, 11.2), (.25, 3.3, .25), CON, b=.01) for x in (12.2, 17, 21.3)]; [m.col((x, 1.65, 11.2), (.3, 3.3, .3)) for x in (12.2, 17, 21.3)]; stairs(m, 10.8, 0, 19.0, 3.55, 5.8, 2.2, STL, 0, solid=False); m.slab(9.6, 3.35, 11.0, 12, 3.55, 13.2, CON); wx(m, 12, 21.6, 14.5, 0, 3.3, .16, CON, INT, [(14, 0, 15.5, 2.3)])
def shelter(m):
    R, D = 9.5, 14; seg = (18, 10, 6)[m.lod]; a = np.linspace(0, math.pi, seg + 1); o = 1.1
    for r, flip, mat in ((R + o, 0, CNW), (R, 1, CON)):
        nz = (6, 3, 1)[m.lod]; zs = np.linspace(-D, D, nz + 1); V = [(math.cos(t) * r, math.sin(t) * r * .86, z) for z in zs for t in a]; k = seg + 1; m.add(V, [((j * k + i, j * k + i + 1, (j + 1) * k + i + 1, (j + 1) * k + i) if flip else (j * k + i, (j + 1) * k + i, (j + 1) * k + i + 1, j * k + i + 1)) for j in range(nz) for i in range(seg)], mat, smooth=40)
    for z, s in ((-D, 1), (D, 0)): V = [(math.cos(t) * r, math.sin(t) * r * .86, z) for r in (R, R + o) for t in a]; k = seg + 1; m.add(V, [((i, i + k, i + k + 1, i + 1) if s else (i, i + 1, i + k + 1, i + k)) for i in range(seg)], CON)
    for i in range(12): t = math.pi * (i + .5) / 12; L = math.pi * (R + o / 2) / 12 * 1.02; m.col((math.cos(t) * (R + o / 2), math.sin(t) * (R + o / 2) * .86, 0), (o, L, 2 * D), (0, 0, math.degrees(t)))
    for sx in both(m): m.box((R + 2.6, 3.2, -D - 1.6), (7.0, 6.4, .8), CON, b=.04); m.col((R + 2.6, 3.2, -D - 1.6), (7.0, 6.4, .8)); m.box((R - .6, .6, 0), (.7, 1.2, 2 * D - 1), CON, b=.05, d=1)
    wx(m, -R + .3, R - .3, D - .3, 0, 5.4, .4, CON, CON, [(-1, 0, 1, 2.4)], True); m.prism([(R * math.cos(t), max(5.4, R * .86 * math.sin(t))) for t in np.linspace(.75, math.pi - .75, 9)] , .4, CON, (0, 0, D - .3), axis='z', b=0); m.slab(-R, -.1, -D, R, .03, D, CPN, cell=3)
def terminal(m):
    """64 x 22 m hall. Glass front to the road (+Z), doors to the apron (-Z), galleries reached by two stairs."""
    X, Z, H1, H2 = 32, 11, 4.4, 9.4; bays = np.linspace(-X, X, 13); doors = (1, 5, 6, 10)
    fr = [(a + .5, 0 if i in doors else .9, b - .5, 3.6) for i, (a, b) in enumerate(zip(bays, bays[1:]))]; up = [(a + .5, 5.2, b - .5, 8.6) for a, b in zip(bays, bays[1:])]
    for z, fl in ((-Z, False), (Z, True)):
        wx(m, -X, X, z, 0, H2 + .8, .4, PLA, INT, fr + up, fl, cell=2.2)
        for i, h in enumerate(fr + up):
            n = 3
            if h[1] > .5 or h[3] > 5: [m.box((h[0] + (h[2] - h[0]) * k / n, (h[1] + h[3]) / 2, z), (.07, h[3] - h[1], .12), STL, b=0, d=1) for k in range(n + 1)]; m.box(((h[0] + h[2]) / 2, h[1] + 1.4, z), (h[2] - h[0], .07, .10), STL, b=0, d=1); (i * 7) % 5 not in (0, 3) and m.box(((h[0] + h[2]) / 2, (h[1] + h[3]) / 2, z), (h[2] - h[0], h[3] - h[1], .02), GLS, b=0)
        [m.box((x, 5.2, z + (-.35 if not fl else .35)), (.55, 10.4, .35), STN, b=.03, seg=1, d=1) for x in bays]
    for x, fl in ((-X, False), (X, True)): wz(m, -Z + .2, Z - .2, x, 0, H2 + .8, .4, PLA, INT, [(-1.2, 0, 1.2, 2.6), (-6, 5.2, -3, 8), (3, 5.2, 6, 8)], fl, cell=2.2)
    m.slab(-X, -.1, -Z, X, .03, Z, TIL, cell=3); m.slab(-X - .8, H2, -Z - .9, X + .8, H2 + .35, Z + .9, {'-y': INT, '*': CNW}, cell=3); parapet(m, -X - .8, -Z - .9, X + .8, Z + .9, H2 + .35, .7, .3, PLA)
    for sx in both(m): m.slab(17.5, H1, -Z + .2, X - .2, H1 + .3, Z - .2, {'+y': TIL, '*': INT}, [(1.0, 14.6, 8.2, 16.4)], cell=2.5); stairs(m, 24.6, .03, 4.7, H1 + .3, 7.6, 1.5, CON, 90, solid=True) if False else None; m.box((17.6, H1 + .8, -.2), (.08, 1.0, 21.2), GLS, b=0, d=1); m.box((17.6, H1 + 1.32, -.2), (.12, .06, 21.2), STL, b=.01, d=1); m.col((17.6, H1 + .8, -4), (.15, 1.0, 13.4)); m.col((17.6, H1 + .8, 8.2), (.15, 1.0, 4.8))
    for sx in both(m): stairs(m, 10.2, .03, 4.7, H1 + .3, 7.4, 1.6, CON, -90)
    m.slab(-17.7, H1, 3.2, -10, H1 + .3, 6.2, {'+y': TIL, '*': INT}) if False else None
    for x in (-22, -14, -5, 5, 14, 22):
        for z in (-5.2, 7.6): m.cyl((x, H2 / 2, z), .42, H2, MRB, 'y', 20, b=.02); m.col((x, H2 / 2, z), (.75, H2, .75)); m.cyl((x, .3, z), .55, .6, MRB, 'y', 20, d=1)
    for x in (-4.6, 0, 4.6): m.box((x, .55, -1.5), (3.0, 1.1, .8), WOD, b=.02, seg=1); m.col((x, .55, -1.5), (3.0, 1.1, .8)); m.box((x, 1.14, -1.5), (3.2, .06, 1.0), MRB, b=.01, seg=1, d=1); m.box((x + .6, 1.4, -1.6), (.5, .36, .06), DRK, b=.02, seg=1, d=0)
    for i, x in enumerate((-27, -23, 23, 27)): 
        for z in (-2, 1.4): m.box((x, .45, z), (3, .08, .55), STL, b=.02, seg=1, d=1); m.box((x, .75, z + .26), (3, .5, .06), STL, b=.02, seg=1, d=1); m.col((x, .42, z), (3, .84, .6)); [m.box((x + k, .22, z), (.06, .42, .5), STL, b=0, d=0) for k in (-1.3, 1.3)]
    m.box((0, 6.7, -.5), (7, 1.6, .25), DRK, b=.03, seg=1, d=1); m.sock('board', (0, 6.7, -.38), (0, 0, 1)); m.sock('board2', (0, 6.7, -.64), (0, 0, -1)); m.sock('sign', (0, H2 + 1.4, Z + 1.0), (0, 0, 1)); m.sock('sign2', (0, H2 + 1.4, -Z - 1.0), (0, 0, -1)); [m.box((x, H2 - .15, 0), (1.6, .08, 1.6), LIT, b=0, d=1) for x in (-26, -10, 0, 10, 26)]
def tower(m):
    H = 21; shell(m, -7, -6, 7, 6, 0, 3.6, .3, PLA, INT, [(-.8, 0, .8, 2.4), (-5.6, 1.1, -3, 2.4), (3, 1.1, 5.6, 2.4)], [(2.2, 0, 3.6, 2.3)], [(-2, 1.1, 1, 2.4)], [(-2, 1.1, 1, 2.4)]); m.slab(-7.2, 3.6, -6.2, 7.2, 3.9, 6.2, {'-y': INT, '*': CNW}); m.slab(-6.9, -.1, -5.9, 6.9, .03, 5.9, TIL); wz(m, -5.85, 5.85, 2.0, .03, 3.6, .18, INT, INT, [(-4.6, .03, -3.2, 2.2), (3.6, .03, 5.0, 2.2)]); wx(m, -6.85, 1.9, 1.0, .03, 3.6, .18, INT, INT, [(-3.2, .03, -1.8, 2.2)])
    m.prism([(-2.8, -2.8), (2.8, -2.8), (2.8, 2.8), (-2.8, 2.8)], H - 3.9, CPN, (0, (H + 3.9) / 2, 0), axis='y', b=.25, seg=1); m.col((0, (H + 3.9) / 2, 0), (5.6, H - 3.9, 5.6)); [m.box((0, y, -2.83), (.9, 1.3, .06), GLS, b=0, d=1) for y in (7, 10.5, 14, 17.5)]
    oc = lambda r: [(r * math.cos(math.radians(22.5 + 45 * i)), r * math.sin(math.radians(22.5 + 45 * i))) for i in range(8)]
    m.prism(oc(5.4), .5, CON, (0, H + .2, 0), axis='y', b=.06, seg=1); m.prism(oc(4.4), 1.0, PLA, (0, H + .9, 0), axis='y', b=.03, seg=1); V = [(x, H + 1.4, z) for x, z in oc(4.3)] + [(x, H + 3.8, z) for x, z in oc(4.9)]; m.add(V, [(i, i + 8, (i + 1) % 8 + 8, (i + 1) % 8) for i in range(8)], GLS, smooth=10); [m.tube([V[i], V[i + 8]], .09, WHT, 6, d=1) for i in range(8)]; m.prism(oc(5.6), .5, WHT, (0, H + 4.05, 0), axis='y', b=.05, seg=1); m.col((0, H + 2, 0), (9, 4.6, 9)); [m.tube([(5.2 * math.cos(math.radians(45 * i)), H + 1.4, 5.2 * math.sin(math.radians(45 * i))), (5.2 * math.cos(math.radians(45 * i + 45)), H + 1.4, 5.2 * math.sin(math.radians(45 * i + 45)))], .03, STL, 5, d=1) for i in range(8)]
    m.ball((0, H + 5.2, 0), 1.0, WHT, 20, d=1); m.tube([(1.6, H + 4.3, 1.6), (1.6, H + 9.5, 1.6)], .05, STL, 5, d=1); m.sock('flag', (-2, H + 4.3, 0)); m.sock('cab', (0, H + 1.5, -3.2)); m.sock('sign', (0, 3.0, -6.2), (0, 0, -1))
def office(m):
    f = [(-9, 1, -7, 2.3), (-5, 1, -3, 2.3), (-.8, 0, .8, 2.4), (3, 1, 5, 2.3), (7, 1, 9, 2.3)]; b = [(-9, 1, -7, 2.3), (-4.9, 0, -3.5, 2.3), (3, 1, 5, 2.3), (7, 1, 9, 2.3)]; shell(m, -10.5, -5, 10.5, 5, 0, 3.4, .3, PLA, INT, f, b, [(-.7, 0, .7, 2.3)], [(-1, 1, 1, 2.3)])
    for h in f: frame(m, 'x', h, -5, WHT, GLS if h[1] > .5 and h[0] != -5 else None, sill=-.16 if h[1] > .5 else None)
    for h in b: frame(m, 'x', h, 5, WHT, None, sill=.16 if h[1] > .5 else None)
    m.slab(-10.35, -.1, -4.85, 10.35, .03, 4.85, TIL); m.slab(-10.7, 3.4, -5.2, 10.7, 3.65, 5.2, {'-y': INT, '*': CNW}); parapet(m, -10.7, -5.2, 10.7, 5.2, 3.65, .45, .2, PLA); wx(m, -10.35, 10.35, .6, .03, 3.4, .18, INT, INT, [(-8, .03, -6.6, 2.2), (-.7, .03, .7, 2.2), (6, .03, 7.4, 2.2)]); wz(m, -4.85, .5, -2.4, .03, 3.4, .18, INT, INT, [(-1.6, .03, -.2, 2.2)]); wz(m, -4.85, .5, 2.2, .03, 3.4, .18, INT, INT, [(-1.6, .03, -.2, 2.2)]); wz(m, .7, 4.85, 3.4, .03, 3.4, .18, INT, INT, [(1.6, .03, 3.0, 2.2)]); [ac(m, (x, 2.8, -5.3)) for x in (-6, 6)]; [m.box((x, 3.32, -2), (1.2, .06, .3), LIT, b=0, d=1) for x in (-6, 0, 6)]
def fueltank(m):
    T_ = Mat('paint', '#ddd6c6', 0, .85, .5, tint=1); R, H = 8, 9; m.lathe([(R, 0), (R, H), (R * .6, H + .7), (0, H + 1.0)], T_, seg=40); [m.lathe([(R, y - .1), (R + .1, y - .06), (R + .1, y + .06), (R, y + .1)], T_, seg=40, d=1) for y in (.2, 3.1, 6.1, 9)]
    n = 26; pts = [(R * 1.05 * math.cos(math.radians(8 * i)), .6 + i * H / n, R * 1.05 * math.sin(math.radians(8 * i))) for i in range(n + 1)]; [m.box(((p[0]) * 1.045, p[1], p[2] * 1.045), (1.0, .05, .32), STL, r=(0, -8 * i, 0), b=0, d=0) for i, p in enumerate(pts)]; m.tube([(p[0] * 1.10, p[1] + 1, p[2] * 1.10) for p in pts], .03, STL, 5, d=1); m.pipe((0, H + .7, 0), R + .02, R - .02, .9, STL, seg=40, d=0) if False else None
    for a in range(0, 180, 45): m.col((0, H / 2, 0), (R * 2 * .92, H, R * .8), (0, a, 0))
    m.tube([(R - .2, .8, 0), (R + 2, .8, 0), (R + 2, .3, 0), (R + 5, .3, 0)], .22, T_, 12, d=1)
def apt(m, w, d, fl, style, seed):
    """City block facade. Not enterable; the ground floor has shop fronts."""
    rng = np.random.default_rng(seed); FH = 3.3; H = 4.2 + fl * FH; wall = (PLA, STN, PLW, CPN)[style]; m.box((0, H / 2, 0), (w - .7, H, d - .7), DRK, b=0); m.col((0, H / 2, 0), (w, H, d)); n = int(w // 3.2); bw = w / n; nd = int(d // 3.6); bd = d / nd; arch = style == 1
    def side(L, cnt, b, put, faces):
        for z, s in faces:
            hs = []
            for i in range(cnt):
                a = -L / 2 + i * b; hs.append((a + .35, .2, a + b - .35, 3.3))
                for f in range(fl): y = 4.2 + f * FH; ww = (.8, .95, .7, .55)[style]; hs.append((a + ww, y + (.95 if (i + f) % 3 or style == 3 else .15), a + b - ww, y + 2.45))
            put(L, z, s, hs)
    def px(L, z, s, hs):
        if m.lod == 2: m.box((0, H / 2, z), (L, H, .4), wall, b=0); V = [(u, v, z + s * .23) for h in hs for u, v in ((h[0], h[1]), (h[2], h[1]), (h[2], h[3]), (h[0], h[3]))]; [m.add(V[i * 4:i * 4 + 4], [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], Mat('flat', '#26323a', .5, .10, win=float(rng.random()))) for i in range(len(hs))]; return
        wx(m, -L / 2, L / 2, z, 0, H, .4, wall, DRK, hs, s > 0, cell=3.3, col=False)
        for k, h in enumerate(hs):
            c = (h[0] + h[2]) / 2; gl = Mat('flat', '#26323a', .5, .10, win=float(rng.random())) if (k * 5 + seed) % 7 else WOD; m.box((c, (h[1] + h[3]) / 2, z - s * .10), (h[2] - h[0], h[3] - h[1], .04), gl if h[1] > 1 else (COR if (k + seed) % 3 else GLS), b=0)
            if h[1] > 1:
                m.box((c, (h[1] + h[3]) / 2, z), (.06, h[3] - h[1], .1), WHT, b=0, d=0); m.box((c, h[1] - .06, z + s * .24), (h[2] - h[0] + .3, .1, .2), CON, b=.01, seg=1, d=1)
                if (h[1] - 4.2) % FH < .3: m.box((c, h[1] - .14, z + s * .75), (h[2] - h[0] + .8, .16, 1.2), CON, b=.02, seg=1, d=1); m.box((c, h[1] + .45, z + s * 1.3), (h[2] - h[0] + .8, .95, .07), wall if style != 0 else STL, b=.01, seg=1, d=1) if style != 0 else [m.box((c + x, h[1] + .4, z + s * 1.3), (.035, .95, .035), STL, b=0, d=0) for x in np.linspace(-(h[2] - h[0]) / 2 - .35, (h[2] - h[0]) / 2 + .35, 9)] + [m.box((c, h[1] + .88, z + s * 1.3), (h[2] - h[0] + .8, .05, .06), STL, b=0, d=1)]
                elif rng.random() < .3: ac(m, (c, h[1] - .5, z + s * .38), 0 if s < 0 else 180)
            elif (k + seed) % 2: m.box((c, 3.35, z + s * .7), (h[2] - h[0] + .3, .05, 1.2), Mat('fabric', ['#8a2a22', '#2f5a4a', '#a8823a', '#3a4a6a'][(k + seed) % 4], 0, 1, 0), r=(s * 16, 0, 0), b=0, d=1)
    def pz(L, x, s, hs):
        hs = [h for h in hs if h[1] > 1]
        if m.lod == 2: m.box((x, H / 2, 0), (.4, H, L - .4), wall, b=0); V = [(x + s * .23, v, u) for h in hs for u, v in ((h[0], h[1]), (h[2], h[1]), (h[2], h[3]), (h[0], h[3]))]; [m.add(V[i * 4:i * 4 + 4], [(3, 2, 1, 0) if s > 0 else (0, 1, 2, 3)], Mat('flat', '#26323a', .5, .10, win=float(rng.random()))) for i in range(len(hs))]; return
        wz(m, -L / 2 + .2, L / 2 - .2, x, 0, H, .4, wall, DRK, [h for h in hs if h[1] > 1], s > 0, cell=3.3, col=False)
        for h in hs:
            if h[1] > 1: m.box((x - s * .10, (h[1] + h[3]) / 2, (h[0] + h[2]) / 2), (.04, h[3] - h[1], h[2] - h[0]), Mat('flat', '#26323a', .5, .10, win=float(rng.random())), b=0); m.box((x + s * .22, h[1] - .06, (h[0] + h[2]) / 2), (.2, .1, h[2] - h[0] + .3), CON, b=.01, seg=1, d=1)
    side(w, n, bw, px, ((-d / 2, -1), (d / 2, 1))); side(d, nd, bd, pz, ((-w / 2, -1), (w / 2, 1)))
    for y in [4.0] + [4.2 + FH * f for f in range(1, fl)] if style in (1, 3) else [4.0]: m.box((0, y, 0), (w + .5, .28, d + .5), CON if style != 1 else STN, b=.04, seg=1, d=1)
    m.box((0, H + .1, 0), (w + .7, .4, d + .7), CON, b=.04, seg=1); parapet(m, -w / 2, -d / 2, w / 2, d / 2, H + .3, .9, .25, wall); m.box((w * .2, H + 1.5, d * .15), (3.4, 2.6, 3.4), wall, b=.03, seg=1); [tank(m, (rng.uniform(-w, w) * .38, H + .3, rng.uniform(-d, d) * .36)) for _ in range(4)]
    for _ in range(5): x, z = rng.uniform(-w, w) * .4, rng.uniform(-d, d) * .4; m.cyl((x, H + 1.1, z), .55, .05, WHT, 'y', 16, r=(50, 40, 0), d=0); m.box((x, H + .7, z), (.05, .8, .05), STL, b=0, d=0)
    m.sock('sign', (0, 3.72, -d / 2 - .28), (0, 0, -1)); m.sock('banner', (0, 4.2 + fl * FH * .5, -d / 2 - 1.5 if style != 3 else -d / 2 - .3), (0, 0, -1))
def palace(m):
    m.slab(-46, 0, -16, 46, 1.6, 16, MRB, cell=5); [m.box((0, .2 + i * .27, -17.5 - (5 - i) * .5 + 1.0), (40 + (5 - i) * .8, .28, 1.2), MRB, b=.02, seg=1, d=1) for i in range(6)]; m.col((0, .7, -18.2), (40, .2, 5.6), (18, 0, 0)); m.box((0, 11, 3), (88, 19, 24), STN, b=.05, seg=1); m.col((0, 11, 3), (88, 19, 24)); hs = np.linspace(-41, 41, 18)
    for x in hs:
        for y, h in ((5.6, 5.5), (13.6, 4.2)):
            if abs(x) > 5 or y > 9: m.box((x, y, -9.06), (2.3, h, .12), GLS, b=0); m.box((x, y - h / 2 - .1, -9.2), (2.9, .22, .5), MRB, b=.02, seg=1, d=1); m.lathe([(1.15, 0), (1.15, .5), (0, .5)], MRB, (x, y + h / 2, -9.0), 'z', 14, d=0) if False else m.cyl((x, y + h / 2, -9.05), 1.15, .1, GLS, 'z', 18, d=1); m.pipe((x, y + h / 2, -9.12), 1.45, 1.15, .22, GLD, 'z', 18, d=1)
        m.cyl((x + 2.4, 8.6, -13.4), .75, 14, MRB, 'y', 20, b=.02) if x < 40 else None; m.col((x + 2.4, 8.6, -13.4), (1.3, 14, 1.3)) if x < 40 else None; m.lathe([(.75, 0), (1.15, .5), (1.2, .9), (.9, 1.0)], GLD, (x + 2.4, 14.6, -13.4), seg=18, d=1) if x < 40 else None; m.box((x + 2.4, 1.9, -13.4), (2, .6, 2), MRB, b=.05, seg=1, d=1) if x < 40 else None
    m.box((0, 16.3, -11.6), (90, 1.5, 6.4), MRB, b=.08, seg=1); m.box((0, 17.2, -14.5), (90, .35, .6), GLD, b=.05, seg=1, d=1); m.box((0, 21, 3), (90.5, 1.2, 26), MRB, b=.08, seg=1); m.box((0, 6, -9.1), (7, 8.6, .3), GLD, b=.05, seg=1); m.box((0, 5.8, -9.3), (5.4, 8, .2), WOD, b=.04, seg=1, d=1)
    m.cyl((0, 25, 3), 12.5, 7, STN, 'y', 40, b=.1); [m.box((12.6 * math.cos(a), 25, 3 + 12.6 * math.sin(a)), (.3, 4.5, 2.0), GLS, r=(0, -math.degrees(a), 0), b=0, d=1) for a in np.linspace(0, 2 * math.pi, 17)[:-1]]; pr = [(13.2 * math.cos(t) ** .82 * (1 + .10 * math.sin(2 * t)), 28.5 + 15 * math.sin(t)) for t in np.linspace(0, math.pi / 2 - .02, 12)]; m.lathe(pr + [(0, 44)], GLD, (0, 0, 3), seg=44); m.lathe([(.9, 43.5), (1.3, 44.4), (.5, 45.2), (.8, 46), (.3, 47), (0, 50)], GLD, (0, 0, 3), seg=16, d=1)
    for sx in both(m): m.cyl((40, 27, 3), 4, 12, STN, 'y', 26, b=.05); m.lathe([(4.6 * math.cos(t) ** .82 * (1 + .1 * math.sin(2 * t)), 33 + 5.6 * math.sin(t)) for t in np.linspace(0, math.pi / 2 - .02, 9)] + [(0, 39.5)], GLD, (40, 0, 3), seg=26); m.lathe([(0, 38.5), (.4, 39), (0, 42)], GLD, (40, 0, 3), seg=10, d=1)
    m.sock('portrait', (22, 9, -9.4), (0, 0, -1)); m.sock('portrait2', (-22, 9, -9.4), (0, 0, -1)); m.sock('flag', (0, 21.6, -9)); m.sock('sign', (0, 18.6, -14.9), (0, 0, -1))
def mustache(m):
    """The Arch of the Glorious Mustache, carried by two missiles."""
    g = Mat('paint', '#e9e2d2', 0, .8, .2); n = (60, 30, 14)[m.lod]; seg = (16, 10, 6)[m.lod]; V = []; F = []
    for i in range(n + 1):
        u = i / n * 2 - 1; s = abs(u); x = u * 27; y = 24.5 + 3.4 * math.exp(-((s - .20) / .16) ** 2) - 2.4 * math.exp(-(s / .07) ** 2) - 5.0 * s ** 1.6 + 11 * max(0, s - .62) ** 1.7 * 2.3; r = max(.12, 3.3 * (1 - s ** 2.2) ** .8 * (1 - .35 * math.exp(-(s / .06) ** 2)))
        for k in range(seg): a = 2 * math.pi * k / seg; V.append((x, y + math.sin(a) * r * .95 + .18 * r * math.sin(a * 4 + u * 10), math.cos(a) * r * .72))
    for i in range(n):
        for k in range(seg): F.append((i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k))
    m.add(V, F, GLD, smooth=60)
    for sx in both(m):
        m.box((16, 1.6, 0), (8, 3.2, 8), MRB, b=.12, seg=1); m.col((16, 1.6, 0), (8, 3.2, 8)); m.box((16, 3.5, 0), (6.4, .7, 6.4), GLD, b=.06, seg=1, d=1); m.lathe([(1.9, 3.8), (1.95, 5), (1.95, 17), (1.7, 19.4), (.9, 22.4), (0, 24.0)], g, (16, 0, 0), seg=30); m.col((16, 12, 0), (3.4, 18, 3.4)); [m.box((16, 5.6, 0), (6.4, 3.0, .25), g, r=(0, a, 0), b=.05, seg=1, d=1, taper=(.62, 1)) for a in (45, 135)]; [m.cyl((16, y, 0), 1.99, .7, Mat('paint', '#94141a', 0, .8, .2), 'y', 30, d=1) for y in (8, 14.5)]
    m.sock('sign', (16, 1.7, -4.1), (0, 0, -1)); m.sock('sign2', (-16, 1.7, -4.1), (0, 0, -1))
def podium(m):
    """Reviewing stand on Glorious Avenue."""
    for i in range(4): m.slab(-13 + i * .0, 0, -4 + i * 2.6, 13, 1.6 + i * .75, -4 + (i + 1) * 2.6 + (0 if i < 3 else 2), {'+y': RED if i == 0 else MRB, '*': MRB}, cell=3)
    m.box((0, 2.1, -3.86), (26, 1.0, .28), MRB, b=.03, seg=1); m.col((0, 2.1, -3.86), (26, 1.0, .3)); m.box((0, 2.63, -3.86), (26.2, .1, .4), GLD, b=.02, seg=1, d=1); [m.box((x, 1.0, -4.08), (3.1, 1.5, .08), RED, b=0, d=1) for x in (-10, -6, 6, 10)]; [m.cyl((x, 1.1, -4.14), .5, .05, GLD, 'z', 5, d=1) for x in (-10, -6, 6, 10)]
    for sx in both(m): [m.cyl((12.6, 5.2, z), .22, 7.2, GLD, 'y', 16) for z in (-3.5, 7.6)]; [m.col((12.6, 5.2, z), (.4, 7.2, .4)) for z in (-3.5, 7.6)]; stairs(m, 14.0, 0, 3.4, 1.6, 3.6, 1.8, MRB, 90, rail=False) if False else None; m.box((13.9, .8, -1.5), (1.8, 1.6, 4.5), MRB, b=.03, seg=1); m.col((13.9, .8, -1.5), (1.8, 1.6, 4.5))
    V = []; nx = 14; nz = 5
    for j in range(nz + 1):
        for i in range(nx + 1): x = -13.4 + 26.8 * i / nx; z = -4.6 + 13 * j / nz; V.append((x, 8.9 + .5 * math.sin(math.pi * j / nz) + .12 * math.cos(i * math.pi), z))
    F = [(j * (nx + 1) + i, (j + 1) * (nx + 1) + i, (j + 1) * (nx + 1) + i + 1, j * (nx + 1) + i + 1) for j in range(nz) for i in range(nx)]; m.add(V, F, RED, smooth=40); m.add(V, [f[::-1] for f in F], RED, smooth=40); [m.box((-13.4 + 26.8 * (i + .5) / 14, 8.55, -4.62), (1.8, .8, .03), RED if i % 2 else Mat('fabric', '#efe7d6', 0, 1, 0), b=0, d=1) for i in range(14)]; m.box((0, 8.95, -4.62), (27, .14, .14), GLD, b=.02, seg=1, d=1)
    for x in (-.35, 0, .35): m.tube([(x, 2.6, -3.7), (x, 3.0, -3.6), (x * .6, 3.12, -3.25)], .014, STL, 5, d=0); m.ball((x * .6, 3.13, -3.2), .035, DRK, 8, d=0)
    m.box((0, 2.75, -3.6), (1.5, .06, .7), GLD, b=.01, seg=1, d=1); m.sock('rucky', (0, 1.6, -2.7)); m.sock('sign', (0, 1.05, -4.16), (0, 0, -1)); [m.sock(f'seat{i}', (-9 + i * 2.6 + (3 if i > 3 else 0), 2.35, .6)) for i in range(7)]
def statue(m):
    """Nine metres of Rucky on a six metre plinth. The dogs' likenesses were rejected."""
    m.slab(-3.4, 0, -3.4, 3.4, .7, 3.4, MRB); m.slab(-2.6, .7, -2.6, 2.6, 5.4, 2.6, MRB); m.box((0, 5.7, 0), (6, .6, 6), GLD, b=.06, seg=1); m.sock('sign', (0, 3.2, -2.64), (0, 0, -1))
    import soldiers as S; b = Model('s', m.lod); S.rucky(b); o = b.o; k = 5.2; P = o['pos'].copy(); N = o['nrm'].copy(); ix = np.array([n['n'] for n in b.nodes])
    def turn(bs, piv, R):
        nonlocal P, N
        w = sum(np.where(np.isin(o['bi'][:, j], [S.BONES.index(x) for x in bs]), o['wgt'][:, j], 0) for j in range(3))[:, None]; q = (P - piv) @ R.T + piv; P = P * (1 - w) + q * w; N = N * (1 - w) + N @ R.T * w
    turn(['armR', 'foreR', 'handR'], S.jv('armR'), rot(100, 0, 20)[:3, :3]); turn(['armL', 'foreL', 'handL'], S.jv('armL'), rot(0, 0, 26)[:3, :3]); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
    m.add(P * k + [0, 6.0, 0], o['idx'], GLD, vn=N, smooth=180); m.col((0, 10.5, 0), (2.6, 9, 2.0))
def fortwall(m):
    m.slab(-6, 0, -.5, 6, 4.6, .5, STN); m.slab(-6, 3.4, .5, 6, 3.6, 2.2, {'+y': CNW, '*': STN}); [m.slab(-6 + i * 2, 4.6, -.5, -6 + i * 2 + 1.1, 5.4, 0, STN) for i in range(6)]; [m.box((x, 1.7, 1.9), (.35, 3.4, .35), STN, b=.02, seg=1, d=1) for x in (-5, 0, 5)]; [m.col((x, 1.7, 1.9), (.35, 3.4, .35)) for x in (-5, 0, 5)]
def fortruin(m):
    m.slab(-6, 0, -.5, -3.6, 3.6, .5, STN); m.slab(3.8, 0, -.5, 6, 4.2, .5, STN); m.slab(-3.6, 0, -.5, -2.6, 1.6, .5, STN)
    with m.at(.5, 0, .4): mound(m, 3.6, 2.6, 1.15, 9, col=False)
    m.col((.5, .2, .4), (5, .4, 3.4))
def forttower(m):
    m.slab(-3, 0, -3, 3, 7, 3, {'-y': STN, '*': STN}); m.slab(-3.5, 7, -3.5, 3.5, 7.4, 3.5, STN); parapet(m, -3.5, -3.5, 3.5, 3.5, 7.4, 1.1, .4, STN); [m.box((x, 10, z), (.16, 3.2, .16), WOD, b=.01, seg=1) for x in (-3, 3) for z in (-3, 3)]; m.box((0, 11.7, 0), (7.6, .16, 7.6), WOD, b=.02, seg=1); m.box((0, 5, -3.05), (.4, 1.4, .2), DRK, b=0, d=1); m.sock('flag', (0, 11.8, 0)); m.sock('top', (0, 7.4, -1.8))
def fortgate(m):
    for sx in both(m): m.slab(3.2, 0, -1.6, 6, 6.6, 1.6, STN); m.box((2.9, 2.4, -1.2), (.2, 4.8, 2.6), WOD, r=(0, 0, 0), b=.03, seg=1); m.col((2.9, 2.4, -1.2), (.25, 4.8, 2.6))
    m.slab(-3.2, 5.0, -1.4, 3.2, 6.6, 1.4, STN); [m.slab(-6 + i * 2.18, 6.6, -1.6, -6 + i * 2.18 + 1.1, 7.4, -1.0, STN) for i in range(6)]; m.sock('sign', (0, 5.8, -1.5), (0, 0, -1)); m.sock('flag', (4.6, 6.6, 0))
def guardtower(m):
    for x in (-1.5, 1.5):
        for z in (-1.5, 1.5): m.box((x, 2.6, z), (.22, 5.2, .22), WOD, b=.01, seg=1); m.col((x, 2.6, z), (.25, 5.2, .25))
    for sx in both(m): [m.tube([(1.5, y, -1.5), (1.5, y + 2.2, 1.5)], .06, WOD, 5, d=1) for y in (.4, 2.6)]
    m.tube([(-1.5, .4, -1.5), (1.5, 2.6, -1.5)], .06, WOD, 5, d=1); m.slab(-2, 5.2, -2, 2, 5.36, 2, WOD); 
    for a in range(4):
        with m.at(0, 0, 0, 0, 90 * a, 0): m.slab(-2, 5.36, -2.02, 2, 6.35, -1.92, CNW if a else CNW) if a != 2 else None
    [m.box((x, 7, z), (.1, 2, .1), WOD, b=0, d=1) for x in (-1.9, 1.9) for z in (-1.9, 1.9)]; m.box((0, 8.05, 0), (4.8, .1, 4.8), COR, r=(5, 0, 0), b=.01, seg=1); m.sock('top', (0, 5.36, -.8)); [m.box((.0, .4 + i * .35, 2.1), (.5, .04, .04), STL, b=0, d=0) for i in range(14)]
def booth(m):
    shell(m, -1.4, -1.4, 1.4, 1.4, 0, 2.6, .14, PLA, INT, [(-1.0, 1.1, 1.0, 2.1)], [(-.65, 0, .65, 2.1)], [(-.9, 1.1, .9, 2.1)], [(-.9, 1.1, .9, 2.1)]); m.slab(-1.8, 2.6, -1.8, 1.8, 2.75, 1.8, CON); m.slab(-1.3, -.05, -1.3, 1.3, .03, 1.3, CON)
def gasstation(m):
    [m.cyl((x, 2.6, -5), .2, 5.2, WHT, 'y', 14) for x in (-5, 5)]; [m.col((x, 2.6, -5), (.4, 5.2, .4)) for x in (-5, 5)]; m.box((0, 5.5, -5), (16, .7, 9), WHT, b=.06, seg=1); m.col((0, 5.5, -5), (16, .7, 9)); m.box((0, 5.5, -5), (16.1, .25, 9.1), Mat('paint', '#0f7a45', 0, .8, .2), b=0, d=1)
    for x in (-3, 3): m.box((x, .12, -5), (1.4, .24, 3.4), CON, b=.03, seg=1); [m.box((x, 1.0, -5 + z), (.6, 1.6, .5), Mat('paint', '#d8d2c2', 0, .7, .4), b=.05, seg=1) or m.box((x - .31, 1.3, -5 + z), (.02, .35, .36), DRK, b=0, d=1) or m.col((x, 1.0, -5 + z), (.6, 1.7, .5)) for z in (-.9, .9)]
    with m.at(0, 0, 5): shell(m, -6, -3, 6, 3, 0, 3.2, .25, PLA, INT, [(-5, .7, -1.6, 2.5), (-.8, 0, .8, 2.3), (1.6, .7, 5, 2.5)], [(3, 0, 4.4, 2.2)]); m.slab(-6.2, 3.2, -3.2, 6.2, 3.45, 3.2, CNW); m.slab(-5.9, -.05, -2.9, 5.9, .03, 2.9, TIL); [m.box((x, .9, .6), (2.4, 1.8, .5), WHT, b=.02, seg=1) or m.col((x, .9, .6), (2.4, 1.8, .5)) for x in (-3.6, 1.2)]; m.sock('sign', (0, 3.9, -3.3), (0, 0, -1))
def radar(m):
    m.slab(-3, 0, -3, 3, 3.2, 3, CNW); m.cyl((0, 5.6, 0), .5, 5, STL, 'y', 14); [m.tube([(a * 2.4, 3.2, b * 2.4), (a * .4, 6.4, b * .4)], .08, STL, 6, d=1) for a in (-1, 1) for b in (-1, 1)]; m.ball((0, 11, 0), 3.6, WHT, 30); m.col((0, 10.8, 0), (5.6, 6.2, 5.6)); m.col((0, 5.6, 0), (1.4, 5, 1.4))
def shed(m):
    shell(m, -4, -3, 4, 3, 0, 3.0, .2, COR, COR, [(-1.6, 0, 1.6, 2.6)], [], [(-.7, 0, .7, 2.2)]); m.box((0, 3.15, 0), (8.8, .12, 6.8), COR, r=(4, 0, 0), b=.01, seg=1); m.col((0, 3.15, 0), (8.8, .14, 6.8), (4, 0, 0)); m.slab(-3.9, -.05, -2.9, 3.9, .03, 2.9, CON)
ALL = {'house_a': house_a, 'house_b': house_b, 'ruin_a': ruin, 'ruin_b': ruin_b, 'hangar': hangar, 'shelter': shelter, 'terminal': terminal, 'tower': tower, 'office': office, 'fueltank': fueltank, 'apt_a': lambda m: apt(m, 22, 15, 5, 0, 1), 'apt_b': lambda m: apt(m, 26, 16, 4, 1, 2), 'apt_c': lambda m: apt(m, 19, 15, 6, 2, 3), 'apt_d': lambda m: apt(m, 30, 18, 8, 3, 4), 'palace': palace, 'mustache': mustache, 'podium': podium, 'statue': statue, 'fortwall': fortwall, 'fortruin': fortruin, 'forttower': forttower, 'fortgate': fortgate, 'guardtower': guardtower, 'booth': booth, 'gasstation': gasstation, 'radar': radar, 'shed': shed}
PACKS = {'airbase': ['hangar', 'shelter', 'terminal', 'tower', 'office', 'fueltank', 'radar'], 'desert': ['house_a', 'house_b', 'ruin_a', 'ruin_b', 'guardtower', 'booth', 'gasstation', 'shed'], 'fort': ['fortwall', 'fortruin', 'forttower', 'fortgate'], 'raqhrad': ['apt_a', 'apt_b', 'apt_c', 'apt_d', 'palace', 'mustache', 'podium', 'statue']}
