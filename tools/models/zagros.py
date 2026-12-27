"""A mountain valley: stone houses with earth roofs, a caravanserai, an old bridge, half a new one, and one very important cabbage bed."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from kit import *
from buildings import wx, wz, shell, frame, stairs
import soldiers as so
from dunes import well
STO = Mat('sandstone', '#a08c70', 0, 1, .15, tint=1, uv=.6); DRY = Mat('rubble', '#9c8a74', 0, 1, .2, uv=.6); MUD = Mat('dirt', '#a08a70', 0, 1, 0); LIME = Mat('plaster', '#d8d2c6', 0, 1, .1); BLUE = Mat('plaster', '#6f98a6', 0, 1, .1); BEAM = Mat('planks', '#5e4631', 0, 1.1, .1); BLK_ = Mat('flat', '#141414', 0, .7, 0)
DOOR = Mat('planks', '#2f6c80', 0, 1, .5); DOORG = Mat('planks', '#4d6a45', 0, 1, .5); GLS = Mat('flat', '#26323a', .5, .10, 0); GLW = Mat('flat', '#6a5a3a', .3, .15, 0, win=.5); STL = Mat('steel', '#55534f', .5, 1.1, .8); RST = Mat('rust', None, .3, 1, .2); BRS = Mat('steel', '#d8a548', 1, .4, .1); FLOOR = Mat('planks', '#7a6248', 0, 1, .1); BARK = Mat('bark', '#8f8478', 0, 1, 0); LEAF = Mat('leaf', '#7a5428', 0, 1, 0); TURQ = Mat('tile', '#3f9a98', 0, .5, .1); CNC = Mat('concworn', '#a09a90', 0, 1, .1); ORG = Mat('fabric', '#e2661c', 0, 1, 0); PAP = Mat('flat', '#efe9d8', 0, .9, 0); WIR = Mat('flat', '#1c1c1c', 0, .7, 0); TEAL = Mat('paint', '#2b8f8c', .05, 1, .8, tint=1)
def lacing(m, X, Z, ys, gaps=()):
    """Timber tied into the masonry, which is what keeps these houses standing when the ground moves."""
    X += .25; Z += .25
    for y in ys:
        for s in (-1, 1):
            m.box((s * (X + .02), y, 0), (.10, .14, 2 * Z + .24), BEAM, b=.012, seg=1, d=1)
            if s < 0 and any(g[0] < y < g[1] for g in gaps):
                g = next(g for g in gaps if g[0] < y < g[1]); m.box(((-X + g[2]) / 2, y, -Z - .02), (g[2] + X, .14, .10), BEAM, b=.012, seg=1, d=1); m.box(((X + g[3]) / 2, y, -Z - .02), (X - g[3], .14, .10), BEAM, b=.012, seg=1, d=1)
            else: m.box((0, y, s * (Z + .02)), (2 * X + .24, .14, .10), BEAM, b=.012, seg=1, d=1)
def earthroof(m, X, Z, y, h=.38, holes=(), roller=True):
    m.slab(-X - .35, y, -Z - .35, X + .35, y + .14, Z + .35, {'*': BEAM}, holes); m.slab(-X - .28, y + .14, -Z - .28, X + .28, y + h, Z + .28, {'+y': MUD, '*': MUD}, holes)
    n = int(2 * X / .85)
    for i in range(n + 1): x = -X + 2 * X * i / n; m.cyl((x, y - .06, 0), .075, 2 * Z + 1.15, BEAM, 'z', 9, d=1)
    if roller: m.cyl((X - 1.4, y + h + .18, .9), .18, 1.0, STO, 'x', 14, d=1)
def stove(m, x, z, y1): m.cyl((x, .45, z), .24, .8, RST, 'y', 14, d=1); m.cyl((x, (y1 + 1.6) / 2, z), .06, y1 + .1, RST, 'y', 8, d=1); m.cyl((x, y1 + .92, z), .12, .06, RST, 'y', 10, d=1); m.box((x, .5, z - .24), (.18, .16, .02), BLK_, b=0, d=0); m.col((x, .6, z), (.5, 1.2, .5))
def window(m, ax, h, p, s=-1, glass=True): frame(m, ax, h, p, mat=DOOR, glass=GLW if glass else None, t=.14)
def stone_a(m):
    X, Z, H, t = 4.2, 3.2, 2.75, .5; D = (-.65, 0, .65, 2.1); W = [(-3.2, .95, -2.2, 1.95), (1.9, .95, 2.9, 1.95)]; B = [(-.9, .95, .1, 1.95)]
    shell(m, -X, -Z, X, Z, 0, H, t, STO, LIME, [W[0], D, W[1]], B, (), [(-.5, 1.0, .4, 1.9)]); m.slab(-X + .25, -.4, -Z + .25, X - .25, .05, Z - .25, FLOOR); m.slab(-X - .3, -1.6, -Z - .3, X + .3, .0, Z + .3, DRY)
    for h in W: window(m, 'x', h, -Z)
    window(m, 'x', B[0], Z); window(m, 'z', (-.5, 1.0, .4, 1.9), X); frame(m, 'x', D, -Z, mat=DOOR, t=.2); m.box((-.62, 1.05, -Z + .75), (.06, 2.0, 1.16), DOOR, b=.01, d=1); lacing(m, X, Z, (.45, 2.32), [(.1, .8, -.75, .75)]); earthroof(m, X + .2, Z + .2, H); stove(m, -3.2, 2.2, H)
    m.box((0, .02, -Z - .55), (1.7, .16, .7), DRY, b=.04, seg=1, d=1); [m.box((x, .3, 2.55), (1.8, .5, .7), Mat('fabric', c, 0, 1, 0), b=.08, d=1) for x, c in ((-1.0, '#7c2f2a'), (1.0, '#2f4f5c'))]; m.box((.6, .06, .2), (2.6, .02, 2.0), Mat('fabric', '#84302c', 0, 1, 0), b=0, d=1); m.box((.6, .075, .2), (2.1, .01, 1.5), Mat('fabric', '#c9a463', 0, 1, 0), b=0, d=0)
def stone_b(m):
    X, Z, H, t = 5.2, 3.6, 2.75, .5; H2 = 2 * H + .2; D = (-3.4, 0, -2.1, 2.1); f0 = [D, (1.2, .9, 2.2, 1.8)]; f1 = [(-3.9, H + 1.0, -2.9, H + 2.1), (-.7, H + .22, .7, H + 2.35), (2.6, H + 1.0, 3.6, H + 2.1)]; bk0 = [(2.6, 0, 3.8, 2.1)]; bk1 = [(-3.6, H + 1.0, -2.6, H + 2.1), (1.4, H + 1.0, 2.4, H + 2.1)]; sd = [(-1.6, H + 1.0, -.6, H + 2.1)]
    m.slab(-X - .3, -2.0, -Z - .3, X + .3, .0, Z + .3, DRY); shell(m, -X, -Z, X, Z, 0, H, t, STO, LIME, f0, bk0); shell(m, -X, -Z, X, Z, H, H2, t - .06, STO, LIME, f1, bk1, sd, sd)
    m.slab(-X + .25, -.3, -Z + .25, X - .25, .05, Z - .25, MUD); m.slab(-X + .25, H - .02, -Z + .25, X - .25, H + .2, Z - .25, {'+y': FLOOR, '*': BEAM}, [(4.2, 4.6, 9.4, 6.0)])
    for h in f0[1:] + [f1[0], f1[2]]: window(m, 'x', h, -Z)
    for h in bk1: window(m, 'x', h, Z)
    for h in sd: window(m, 'z', h, -X); window(m, 'z', h, X)
    frame(m, 'x', D, -Z, mat=DOORG, t=.2); frame(m, 'x', f1[1], -Z, mat=DOOR, t=.2); frame(m, 'x', bk0[0], Z, mat=DOORG, t=.2); lacing(m, X, Z, (2.35,)); lacing(m, X - .03, Z - .03, (H + .55, H2 - .35), [(H + .3, H + .8, -.8, .8)])
    stairs(m, 4.35, .05, 1.95, H + .2, 5.0, 1.15, BEAM, 90, rail=False); earthroof(m, X + .2, Z + .2, H2); 
    # the balcony, where the valley is watched from
    m.slab(-X, H - .02, -Z - 1.55, X, H + .14, -Z - .2, {'+y': FLOOR, '*': BEAM}); [m.cyl((x, H2 / 2 - .1, -Z - 1.45), .09, H2 - .1, BEAM, 'y', 9, d=2) for x in (-X + .15, -1.8, 1.8, X - .15)]; m.box((0, H + 1.0, -Z - 1.48), (2 * X, .07, .08), BEAM, b=.01, d=1); [m.box((x, H + .55, -Z - 1.48), (.05, .86, .05), DOOR, b=0, d=0) for x in np.linspace(-X + .3, X - .3, 26)]; m.col((0, H + .6, -Z - 1.48), (2 * X, .95, .1)); m.box((0, H2 + .02, -Z - .9), (2 * X + .7, .10, 1.5), BEAM, b=.01, seg=1, d=2); m.box((0, H2 + .14, -Z - .9), (2 * X + .6, .16, 1.45), MUD, b=.03, seg=1, d=2)
def arched(m, x0, x1, z, y1, t, mat, hs, back=None):
    """A wall with pointed arches. Each opening is (centre, half width, spring height, top)."""
    n = (10, 6, 3)[m.lod]; e = [x0] + [v for c, w, sp, tp in hs for v in (c - w, c + w)] + [x1]
    for i in range(0, len(e), 2):
        if e[i + 1] - e[i] > .02: m.slab(e[i], 0, z - t / 2, e[i + 1], y1, z + t / 2, mat)
    for c, w, sp, tp in hs:
        P = [(c + w * u, sp + (tp - sp) * (1 - abs(u) ** 1.75) ** .8) for u in np.linspace(-1, 1, 2 * n + 1)]; V = []; F = []
        for k, (x, y) in enumerate(P): V += [(x, y, z - t / 2), (x, y1, z - t / 2), (x, y, z + t / 2), (x, y1, z + t / 2)]
        for k in range(2 * n): a = k * 4; b = a + 4; F += [(a, a + 1, b + 1, b), (b + 2, b + 3, a + 3, a + 2), (a + 2, a, b, b + 2)]
        m.add(V, F, mat, smooth=8); m.col((c, (tp + y1) / 2 + .05, z), (2 * w, y1 - tp - .1, t)); [m.col((c + s * w * .86, (sp + tp) / 2 + .35, z), (w * .28, tp - sp - .3, t)) for s in (-1, 1)]
def sera_wing(m):
    """Three bays of the old inn: open arches toward the yard, a wall with slits toward the world."""
    X, D, H = 6, 5, 4.1; arched(m, -X, X, 0, H, .7, STO, [(c, 1.55, 1.7, 3.35) for c in (-4, 0, 4)]); m.slab(-X, -1.4, D - .8, X, H, D, {'-z': LIME, '*': STO}, [(c + X - .15, 3.4, c + X + .15, 4.4) for c in (-4, 0, 4)]); m.slab(-X, -.35, .3, X, .06, D - .8, DRY); m.slab(-X, H, -.45, X, H + .3, D + .1, {'+y': MUD, '-y': LIME, '*': STO}); m.slab(-X, H + .3, D - .45, X, H + 1.2, D, STO); m.slab(-X, H + .3, -.4, X, H + .75, -.05, STO)
    [m.slab(c - .3, 0, 1.2, c + .3, H, D - .8, LIME) for c in (-X + .0, ) if False]; [m.box((c, 3.78, -.37), (3.4, .16, .06), TURQ, b=.01, seg=1, d=1) for c in (-4, 0, 4)]; [m.box((c, .32, D - 1.35), (3.0, .5, .9), DRY, b=.04, seg=1, d=1) for c in (-4, 0, 4)]; [m.col((c, .32, D - 1.35), (3.0, .5, .9)) for c in (-4, 0, 4)]
def sera_gate(m):
    X, D, H = 4.6, 5.6, 6.4; [arched(m, -X, X, z, H, .8, STO, [(0, 2.35, 2.7, 4.75)]) for z in (0, D - .8)]; m.slab(-X, 0, .4, -2.6, H, D - 1.2, STO); m.slab(2.6, 0, .4, X, H, D - 1.2, STO); m.slab(-2.6, 4.9, .4, 2.6, 5.2, D - 1.2, {'-y': LIME, '*': STO}); m.slab(-X - .1, H, -.5, X + .1, H + .25, D - .3, {'+y': MUD, '*': STO})
    [m.box((x, H + .62, z), (.8, .75, .4), STO, b=.03, seg=1, d=2) for x in np.linspace(-X + .4, X - .4, 6) for z in (-.25, D - .55)]; m.box((0, 5.6, -.43), (6.6, .5, .06), TURQ, b=.01, seg=1, d=1); [m.box((s * 2.72, 2.4, -.43), (.36, 4.4, .06), TURQ, b=.01, seg=1, d=1) for s in (-1, 1)]; m.slab(-2.4, -1.4, -.4, 2.4, .03, D - .4, DRY); m.sock('sign', (0, 5.6, -.5), (0, 0, -1))
    for s in (-1, 1): m.box((s * 2.28, 2.1, 1.5), (.14, 3.9, 2.0), DOORG, b=.02, d=2); m.col((s * 2.28, 2.1, 1.5), (.16, 3.9, 2.0)); [m.box((s * 2.19, y, 1.5), (.03, .12, 1.9), STL, b=.005, d=0) for y in (.8, 2.1, 3.3)]
def sera_tower(m): m.lathe([(0, -1.6), (3.0, -1.6), (2.65, 5.0), (2.65, 5.3), (0, 5.3)], STO, seg=26, smooth=30); [m.box((math.cos(a) * 2.4, 5.6, math.sin(a) * 2.4), (.7, .7, .45), STO, r=(0, 90 - math.degrees(a), 0), b=.03, seg=1, d=2) for a in np.linspace(0, 6.283, 11)[:-1]]; m.lathe([(2.72, 4.2), (2.76, 4.25), (2.76, 4.55), (2.70, 4.6)], TURQ, seg=26, d=1); m.col((0, 2, 0), (4.4, 6.8, 4.4)); m.col((0, 2, 0), (4.4, 6.8, 4.4), (0, 45, 0))
def drywall(m):
    rng = np.random.default_rng(9); L, H = 6.0, 1.75; m.box((0, H / 2 - .45, .1), (L, H + .9, .75), DRY, b=.05, seg=1, taper=(1, .72)); m.col((0, H / 2 - .45, .1), (L, H + .9, .7))
    for i in range((34, 12, 0)[m.lod]): x = rng.uniform(-L / 2 + .2, L / 2 - .2); y = rng.uniform(.1, H - .15); m.box((x, y, -.27 + y * .06), (rng.uniform(.25, .6), rng.uniform(.14, .3), .16), DRY, r=(0, rng.uniform(-6, 6), rng.uniform(-5, 5)), b=.035, seg=1, d=1)
    for i in range((13, 9, 6)[m.lod]): n = (13, 9, 6)[m.lod]; x = -L / 2 + L * (i + .5) / n; m.box((x, H + .05, .12), (L / n * rng.uniform(.8, 1.02), rng.uniform(.16, .3), rng.uniform(.5, .66)), DRY, r=(rng.uniform(-4, 4), rng.uniform(-9, 9), rng.uniform(-4, 4)), b=.04, seg=1, d=2)
def bare(m, seed, H, spread, depth=3, leaves=False, r0=.17):
    rng = np.random.default_rng(seed); tips = []
    def br(p, d, L, r, k):
        q = p + d * L; mid = (p + q) / 2 + rng.normal(size=3) * L * .05; m.lod < 2 and m.tube([p, mid, q], [r, r * .82, r * .62], BARK, (8, 5, 4)[m.lod], d=2 if k > 1 else 1 if k == 1 else 0); m.lod == 2 and k > 1 and m.tube([p, q], [r, r * .62], BARK, 3, d=2)
        if k == 0: tips.append(q); return
        for _ in range(3 if k < depth else 4): e = d + rng.normal(size=3) * spread; e[1] = abs(e[1]) * .6 + (.35 if spread > .5 else 1.1); br(p + (q - p) * rng.uniform(.62, 1), e / np.linalg.norm(e), L * rng.uniform(.56, .78), r * .52, k - 1)
    br(np.zeros(3), np.array([.03, 1, .02]), H, r0, depth)
    if leaves:
        V = []; F = []
        for q in tips[::(1, 1, 4)[m.lod]]:
            for _ in range((7, 3, 1)[m.lod]): c = q + rng.normal(size=3) * .28; s = (.09, .14, .46)[m.lod]; a, b_ = rng.normal(size=(2, 3)); a /= np.linalg.norm(a); b_ = np.cross(a, b_); b_ /= np.linalg.norm(b_); b = len(V); V += [c - a * s, c + b_ * s * .6, c + a * s, c - b_ * s * .6]; F += [(b, b + 1, b + 2, b + 3), (b + 3, b + 2, b + 1, b)]
        m.add(V, F, LEAF, smooth=5)
    m.col((0, 1.5, 0), (.36, 3, .36))
def poplar(m):
    rng = np.random.default_rng(4); H = 12.5; m.tube([(0, 0, 0), (.08, 4, .05), (0, 8.5, .1), (.05, H, 0)], [.2, .15, .09, .02], BARK, 9, d=2)
    for i in range((44, 26, 11)[m.lod]): n = (44, 26, 11)[m.lod]; y = 2.2 + (H - 3) * i / n; a = i * 2.4; L = (2.6 - y * .11) * rng.uniform(.8, 1.15); d = np.array([math.cos(a) * .34, 1, math.sin(a) * .34]); p = np.array([0, y, 0]); m.tube([p, p + d * L * .5 + rng.normal(size=3) * .05, p + d * [1.15, 1, 1.15] * L], [.05, .032, .008], BARK, 5, d=2); [m.tube([p + d * L * k, p + d * L * k + np.array([math.cos(a + g) * .28, .75, math.sin(a + g) * .28])], [.018, .004], BARK, 4, d=0) for k, g in ((.4, 1), (.7, -1))]
    m.col((0, 2, 0), (.4, 4, .4))
def oak(m): bare(m, 12, 1.7, .62, 3, True)
def deadoak(m): bare(m, 31, 1.9, .55, 3, False, .2)
def stonebridge(m):
    """Four hundred years old and rated for sheep."""
    L, W = 13, 2.75; hs = [(-5.2, 4.0, -4.6, -1.0), (5.2, 4.0, -4.6, -1.0)]; n = (9, 6, 3)[m.lod]
    for s in (-1, 1):
        z = s * (W + .15); e = [-L, -9.2, -1.2, 1.2, 9.2, L]
        for i in (0, 2, 4): m.box(((e[i] + e[i + 1]) / 2, -3.4, 0), (e[i + 1] - e[i], 6.8, 2 * W + .8), STO, b=.03, seg=1) if s > 0 else None
    for c, w, sp, tp in hs:
        P = [(c + w * u, sp + (tp - sp) * math.sqrt(max(0, 1 - u * u))) for u in np.linspace(-1, 1, 2 * n + 1)]; V = []; F = []; q = W + .4
        for x, y in P: V += [(x, y, -q), (x, -.02, -q), (x, y, q), (x, -.02, q)]
        for k in range(2 * n): a = k * 4; b = a + 4; F += [(a, a + 1, b + 1, b), (b + 2, b + 3, a + 3, a + 2), (a + 2, a, b, b + 2)]
        m.add(V, F, STO, smooth=30)
        for k in range(2 * n): x0, y0 = P[k]; x1, y1 = P[k + 1]; [m.box(((x0 + x1) / 2, (y0 + y1) / 2 + .16, s * (q + .02)), (math.hypot(x1 - x0, y1 - y0) * .94, .34, .10), LIME, r=(0, 0, math.degrees(math.atan2(y1 - y0, x1 - x0))), b=.015, seg=1, d=1) for s in (-1, 1)]
    m.slab(-L, -.18, -W - .4, L, .0, W + .4, {'+y': Mat('paving', '#8f877a', 0, 1, 0), '*': STO}); m.col((0, -.5, 0), (2 * L, 1.0, 2 * W + .8)); [m.col((x, -4, 0), (2.2, 6, 2 * W + .8)) for x in (0,)]
    for s in (-1, 1): m.box((0, .42, s * (W + .18)), (2 * L, .84, .42), STO, b=.03, seg=1); m.box((0, .88, s * (W + .18)), (2 * L, .12, .52), DRY, b=.03, seg=1); m.col((0, .45, s * (W + .18)), (2 * L, .95, .42))
    for s in (-1, 1): m.prism([(-1.2, -s * 0), (1.2, 0), (0, s * 1.6)], 5.6, STO, (0, -4.2, s * (W + .4)), axis='y', b=.03, seg=1)
def halfbridge(m):
    """Phase one."""
    L = 11.0; W = 2.3
    for s in (-1, 1):
        x = s * (W + .16); m.box((x, .05, -L / 2), (.22, .22, L), TEAL, b=.02, d=2); m.box((x, 1.75, -L / 2 + .8), (.18, .18, L - 1.6), TEAL, b=.02, d=2)
        for i in range(6): z = -.6 - i * 1.95; m.box((x, .9, z), (.12, 1.7, .12), TEAL, b=.01, seg=1, d=1); i < 5 and m.box((x, .9, z - .97), (.10, .10, 2.55), TEAL, r=(-41 if i % 2 else 41, 0, 0), b=.01, seg=1, d=1)
        m.col((x, .9, -L / 2), (.3, 1.9, L)); m.tube([(x, 1.75, -L + 1.6), (x, .1, -L)], .07, TEAL, 6, d=1)
    for i in range(18): z = -.3 - i * .6; i not in (14, 16) and m.box((0, .10, z), (2 * W + .1, .09, .5), FLOOR, b=.01, seg=1, d=2)
    m.col((0, .02, -L / 2 + .6), (2 * W, .24, L - 1.2)); m.box((0, .95, -L + 1.4), (2 * W, .12, .08), ORG, b=.01, d=1); m.box((0, -1.4, .6), (6.0, 2.8, 1.6), CNC, b=.04, seg=1); m.col((0, -1.4, .6), (6, 2.8, 1.6)); m.sock('sign', (0, 1.3, -L + 1.35), (0, 0, -1)); [m.cyl((s * 1.9, .55, -L + 1.4), .03, 1.0, STL, 'y', 6, d=1) for s in (-1, 1)]
def gallery(m):
    """An avalanche roof over the road. Uphill is +X; the valley side is open."""
    L, X, H = 4.0, 4.2, 4.9; m.slab(X, -1.0, -L, X + .7, H + .5, L, CNC); m.poly([(-X - .9, H - .35, -L), (X + .7, H + .45, -L), (X + .7, H + .45, L), (-X - .9, H - .35, L), (-X - .9, H + .05, -L), (X + .7, H + .95, -L), (X + .7, H + .95, L), (-X - .9, H + .05, L)], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], CNC, b=.03, seg=1)
    m.col((0, H + .2, 0), (2 * X + 1.6, .5, 2 * L), (0, 0, 5.0)); 
    for z in (-2, 2): m.box((-X, H / 2 - .4, z), (.62, H + .6, .7), CNC, b=.04, seg=1); m.col((-X, H / 2 - .4, z), (.62, H + .6, .7)); m.box((-X + .5, H - .55, z), (1.2, .4, .5), CNC, r=(0, 0, 28), b=.03, seg=1, d=1)
    m.box((-X, H - .32, 0), (.5, .5, 2 * L), CNC, b=.02, seg=1); m.box((-X - .1, .42, 0), (.3, .22, 2 * L), CNC, b=.03, seg=1, d=1); m.col((-X - .1, .3, 0), (.3, .5, 2 * L)); m.add([(-X - .95, H + .02, -L), (-X - .95, H + .02, L), (-X - 1.0, H - .5, L), (-X - 1.0, H - .5, -L)], [(0, 1, 2, 3), (3, 2, 1, 0)], CNC, d=0)
def customs(m):
    """The last government building in the valley. Nobody told it."""
    X, Z, H, t = 8.2, 4.4, 3.5, .5; D = (-1.1, 0, 1.1, 2.6); W = [(a, 1.0, a + 1.3, 2.5) for a in (-7.0, -4.6, 3.3, 5.7)]; B = [(-6.4, 1.1, -5.1, 2.4), (-2.6, 0, -1.4, 2.3), (4.4, 1.1, 5.7, 2.4)]; S = [(-1.8, 1.0, -.5, 2.5)]
    m.slab(-X - .4, -2.4, -Z - .4, X + .4, 0, Z + .4, DRY); shell(m, -X, -Z, X, Z, 0, H, t, STO, LIME, [W[0], W[1], D, W[2], W[3]], B, S, S); m.slab(-X + .25, -.2, -Z + .25, X - .25, .05, Z - .25, Mat('tile', '#8e8576', 0, .9, 0))
    for h in W: window(m, 'x', h, -Z)
    window(m, 'x', B[0], Z); window(m, 'x', B[2], Z); frame(m, 'x', B[1], Z, mat=DOORG, t=.2); frame(m, 'x', D, -Z, mat=DOORG, t=.2); [window(m, 'z', S[0], s * X) for s in (-1, 1)]
    for a, b in ((-4.15, 0), (4.15, 1)): wz(m, -Z + .25, Z - .25, a, .05, H, .2, LIME, LIME, [(-.4, .05, .9, 2.25)])
    wx(m, -4.05, 4.05, 1.5, .05, H, .2, LIME, LIME, [(-2.6, .05, -1.4, 2.25)]); lacing(m, X, Z, (2.95,)); m.slab(-X, H, -Z, X, H + .2, Z, {'-y': LIME, '*': BEAM})
    # tin roof on a wooden frame, steep enough to throw the snow off
    ROOF = Mat('corrugated', '#7d4a3a', .2, 1, .6); h = H + .2; r = 2.7; e = .8; m.add([(-X - e, h - .1, -Z - e), (X + e, h - .1, -Z - e), (X - 1.5, h + r, 0), (-X + 1.5, h + r, 0), (X + e, h - .1, Z + e), (-X - e, h - .1, Z + e)], [(0, 3, 2, 1), (1, 2, 4), (4, 2, 3, 5), (5, 3, 0)], ROOF); m.add([(-X - e, h - .12, -Z - e), (X + e, h - .12, -Z - e), (X + e, h - .12, Z + e), (-X - e, h - .12, Z + e)], [(0, 1, 2, 3)], BEAM); m.col((0, h + .7, 0), (2 * X, 1.5, 2 * Z - 2)); m.cyl((5.2, h + 2.2, 1.6), .3, 2.0, STO, 'y', 10, d=1)
    m.box((0, H - .45, -Z - 1.2), (4.4, .14, 2.0), BEAM, b=.02, seg=1); [m.cyl((x, 1.45, -Z - 2.0), .1, 3.1, BEAM, 'y', 9) for x in (-2, 2)]; m.box((0, -.05, -Z - 1.3), (4.6, .24, 2.2), DRY, b=.03, seg=1); m.col((0, -.1, -Z - 1.3), (4.6, .3, 2.2)); m.sock('sign', (0, 3.0, -Z - 2.3), (0, 0, -1))
def switchboard(m):
    """One operator, sixty lines, every secret in the valley."""
    W = Mat('planks', '#6b4326', 0, .8, .2); P = Mat('flat', '#1d1a18', 0, .5, 0); m.box((0, .55, 0), (1.7, 1.1, .5), W, b=.02); m.box((0, 1.42, .1), (1.7, .72, .3), W, b=.02); m.box((0, .92, -.38), (1.7, .06, .5), W, b=.015); m.box((0, 1.42, -.06), (1.52, .56, .03), P, b=.005, d=1); m.box((0, 1.82, .1), (1.8, .08, .36), W, b=.02, d=1)
    for i in range(15):
        for j in range(4): m.cyl((-.68 + i * .097, 1.22 + j * .12, -.08), .022, .02, BRS, 'z', 8, d=0); (i * 7 + j * 3) % 11 == 0 and m.cyl((-.68 + i * .097, 1.27 + j * .12, -.08), .012, .02, Mat('flat', '#ffb040', 0, .5, 0, emis=1), 'z', 6, d=0)
    rng = np.random.default_rng(2)
    for i in range(9): x = -.6 + i * .15; u = rng.integers(0, 15); v = rng.integers(0, 4); c = Mat('fabric', ('#8a2a22', '#2c5a3c', '#b98a32')[i % 3], 0, 1, 0); m.tube([(x, .96, -.42), (x, 1.04, -.44), ((x - .68 + u * .097) / 2, .99 + .05 * (i % 3), -.36), (-.68 + u * .097, 1.22 + v * .12 - .07, -.20), (-.68 + u * .097, 1.22 + v * .12, -.09)], .010, c, 5, d=1); m.cyl((x, .97, -.42), .014, .07, BRS, 'y', 6, d=0)
    [m.box((-.7 + i * .11, .96, -.56), (.03, .03, .05), BRS, b=.004, d=0) for i in range(13)]; m.cyl((.92, .75, -.1), .07, .05, STL, 'x', 12, d=1); m.tube([(.95, .75, -.1), (1.02, .75, -.1), (1.02, .66, -.1), (1.1, .66, -.1)], .012, STL, 5, d=1); m.col((0, .9, 0), (1.7, 1.8, .6))
def samovar(m): m.ground = False; m.lathe([(0, 0), (.13, 0), (.14, .03), (.07, .07), (.06, .12), (.15, .2), (.17, .34), (.15, .46), (.10, .5), (.10, .54), (.06, .56), (.05, .62), (.08, .64), (0, .66)], BRS, seg=24); [m.tube([(s * .16, .38, 0), (s * .23, .42, 0), (s * .22, .32, 0), (s * .16, .3, 0)], .012, BRS, 6, d=1) for s in (-1, 1)]; m.tube([(0, .17, -.12), (0, .16, -.22), (0, .12, -.23)], .015, BRS, 6, d=1); m.lathe([(0, .66), (.05, .66), (.085, .72), (.08, .78), (.03, .81), (0, .81)], Mat('flat', '#e8e4da', 0, .3, 0), seg=16, d=1); m.col((0, .35, 0), (.34, .7, .34))
def stake(m): m.ground = False; m.box((0, .55, 0), (.045, 1.25, .045), Mat('planks', '#c7a878', 0, 1, 0), b=.004); m.box((0, 1.1, 0), (.05, .16, .05), ORG, b=.004); m.box((.13, 1.0, 0), (.22, .10, .008), ORG, r=(0, 8, -9), b=0, d=1); m.box((0, .78, -.03), (.26, .15, .012), TEAL, b=.003, d=1)
def phonebox(m): O = Mat('paint', '#5b6a3c', .05, 1, .8); m.cyl((0, 1.0, .1), .07, 2.3, BEAM, 'y', 8); m.box((0, 1.3, -.05), (.36, .46, .18), O, b=.02); m.box((0, 1.56, -.07), (.42, .05, .26), O, b=.01, d=1); m.cyl((.20, 1.25, -.05), .03, .06, STL, 'x', 8, d=1); m.tube([(.23, 1.25, -.05), (.27, 1.25, -.05), (.27, 1.16, -.05)], .010, STL, 5, d=0); m.cyl((0, 1.42, -.15), .055, .02, BLK_, 'z', 12, d=1); m.tube([(-.1, 1.1, -.06), (-.14, .7, -.02), (-.06, .2, .05), (-.05, 0, .1)], .014, WIR, 5, d=1); m.tube([(0, 2.0, .1), (.1, 2.3, .1)], .012, WIR, 4, d=0); m.col((0, 1.1, 0), (.4, 2.2, .34))
def telepole(m, wires=True):
    m.cyl((0, 3.9, 0), .13, 8.2, BEAM, 'y', 9, r2=.09); [m.box((0, y, 0), (1.7, .11, .11), BEAM, b=.01, seg=1) for y in (7.6, 7.0)]; [m.cyl((x, y + .12, 0), .035, .13, Mat('flat', '#cfd8d4', 0, .25, 0), 'y', 8, d=1) for x in (-.75, -.35, .35, .75) for y in (7.6, 7.0)]; m.col((0, 2, 0), (.3, 4, .3))
    if wires: [m.tube([(x, y + .16 - 1.3 * math.sin(math.pi * k / 8), -40 * k / 8) for k in range(9)], .013, WIR, 3, d=2) for x in (-.75, .75, -.35, .35) for y in (7.6,)]
def dozer(m):
    """It widens roads. Nobody has found the button that stops it."""
    A = TEAL; m.smooth = 32
    for sx in both(m): m.prism([(-1.75, .25), (-2.05, .55), (-1.7, .92), (1.45, .92), (1.8, .55), (1.5, .08), (-1.5, .08)], .5, BLK_, (1.0, 0, 0), b=.05); [m.cyl((1.27, .42, z), .2, .04, STL, 'x', 14, d=1) for z in (-1.1, -.55, 0, .55, 1.1)]; m.cyl((1.27, .52, -1.6), .32, .05, STL, 'x', 16, d=1); m.cyl((1.27, .52, 1.4), .32, .05, STL, 'x', 16, d=1); [m.box((1.0, .97, -1.55 + i * .3), (.52, .05, .07), STL, b=0, d=0) for i in range(11)]; m.box((1.33, .62, -1.3), (.12, .2, 3.0), A, b=.02, d=1); m.cyl((.55, 1.15, -2.2), .06, 1.3, STL, 'z', 8, r=(20, 0, 0), d=1)
    m.box((0, 1.05, -.9), (1.35, .9, 2.0), A, b=.06); m.box((0, 1.05, -1.92), (1.1, .7, .04), BLK_, b=.01, d=1); m.box((0, .95, .75), (1.5, .8, 1.4), A, b=.05); [m.box((x, 1.95, z), (.08, 1.3, .08), BLK_, b=.01) for x in (-.68, .68) for z in (.15, 1.35)]; m.box((0, 2.64, .75), (1.65, .09, 1.6), A, b=.03); [m.box((x, 1.95, .75), (.02, 1.1, 1.1), GLS, b=0) for x in (-.68, .68)]; m.box((0, 1.95, .15), (1.25, 1.1, .02), GLS, b=0); m.box((0, 1.5, .95), (.55, .5, .5), BLK_, b=.05, d=1); m.cyl((.35, 2.0, -.8), .06, 1.0, RST, 'y', 10)
    m.prism([(-.10, 0), (.12, .05), (.02, .5), (.10, 1.05), (-.02, 1.1), (-.12, .5)], 3.3, STL, (0, .12, -2.75), axis='x', b=.02); m.box((0, 1.62, 1.75), (.5, .4, .4), A, b=.03, d=1); m.col((0, .9, -.2), (2.6, 1.7, 4.2)); m.col((0, 2.0, .75), (1.6, 1.4, 1.6)); m.col((0, .7, -2.75), (3.3, 1.2, .3))
def theodolite(m): Y = Mat('paint', '#d8a21c', .1, .8, .4); [m.tube([(0, 1.3, 0), (math.cos(a) * .5, 0, math.sin(a) * .5)], .022, Mat('planks', '#b98a4a', 0, 1, 0), 6) for a in (.5, 2.6, 4.7)]; m.cyl((0, 1.33, 0), .09, .05, STL, 'y', 12); m.box((0, 1.5, 0), (.2, .26, .14), Y, b=.03); m.cyl((0, 1.52, 0), .045, .34, BLK_, 'z', 12); m.col((0, .7, 0), (.6, 1.5, .6))
def garden(m):
    """Commander Behrouz grows these himself."""
    rng = np.random.default_rng(6); X, Z = 3.4, 2.3; m.box((0, .06, 0), (2 * X, .42, 2 * Z), Mat('dirt', '#5a4434', 0, 1, 0), b=.05, seg=1); G = [Mat('leaf', c, 0, .9, 0) for c in ('#6f9a5c', '#7fae6e', '#5c8a5a')]
    for s in (-1, 1): [m.box((x, .16, s * (Z + .1)), (.62, .4, .3), DRY, r=(0, rng.uniform(-9, 9), 0), b=.05, seg=1, d=2) for x in np.linspace(-X + .2, X - .2, 11)]; [m.box((s * (X + .1), .16, z), (.3, .4, .62), DRY, r=(0, rng.uniform(-9, 9), 0), b=.05, seg=1, d=2) for z in np.linspace(-Z + .3, Z - .3, 7)]
    for i in range(6):
        for j in range(4):
            c = (-2.75 + i * 1.1, .36, -1.65 + j * 1.1); g = G[(i + j) % 3]; m.ball(c, .20, g, (12, 8, 5)[m.lod], sc=(1, .85, 1))
            for k in range((9, 6, 0)[m.lod]): a = k * .72 + i; r_ = .24; V = [(c[0] + math.cos(a) * .10, c[1] - .08, c[2] + math.sin(a) * .10), (c[0] + math.cos(a - .5) * r_, c[1] + .02, c[2] + math.sin(a - .5) * r_), (c[0] + math.cos(a) * r_ * 1.35, c[1] + .08, c[2] + math.sin(a) * r_ * 1.35), (c[0] + math.cos(a + .5) * r_, c[1] + .02, c[2] + math.sin(a + .5) * r_)]; m.add(V, [(0, 1, 2, 3), (3, 2, 1, 0)], g, smooth=60)
    m.col((0, .1, 0), (2 * X + .5, .5, 2 * Z + .5))
def opencrate(m): W = Mat('planks', '#a5875c', 0, 1, .2); X, Y, Z = .62, .62, .42; m.box((0, .04, 0), (2 * X, .06, 2 * Z), W, b=.005); [m.box((0, Y / 2 + .03, s * Z), (2 * X, Y, .035), W, b=.006) for s in (-1, 1)]; [m.box((s * X, Y / 2 + .03, 0), (.035, Y, 2 * Z), W, b=.006) for s in (-1, 1)]; [m.box((sx * (X + .025), Y / 2 + .03, sz * (Z - .06)), (.03, Y, .09), W, b=.004, d=1) for sx in (-1, 1) for sz in (-1, 1)]; m.box((.1, .10, .72), (2 * X, .04, 2 * Z), W, r=(62, 4, 0), b=.006, d=1); m.box((.05, .085, 0), (.22, .006, .31), PAP, r=(0, 14, 0), b=0, d=1); m.col((0, .33, 0), (2 * X, .66, 2 * Z))
def fieldphone(m): O = Mat('paint', '#4b5536', .05, 1, .7); m.ground = False; m.box((0, .10, 0), (.27, .20, .15), O, b=.015); m.tube([(-.12, .235, 0), (-.06, .262, 0), (.06, .262, 0), (.12, .235, 0)], .022, BLK_, 8); [m.cyl((s * .12, .225, 0), .038, .05, BLK_, 'y', 12) for s in (-1, 1)]; m.cyl((.15, .09, 0), .02, .05, STL, 'x', 8, d=1); m.tube([(.17, .09, 0), (.2, .09, 0), (.2, .03, 0)], .007, STL, 5, d=0); m.tube([(-.12, .2, .03), (-.17, .1, .07), (-.13, .03, .06)], .008, WIR, 5, d=1)
def sheep(m):
    cap, ell, smin = so.cap, so.ell, so.smin; rng = np.random.default_rng(1); W = Mat('fabric', '#c9beaa', 0, 1.2, 0, tint=1, uv=.6); H = Mat('fabric', '#4c3b30', 0, 1.1, 0)
    def wool(P): d = ell(P, (0, .62, .02), (.24, .25, .43)); d = smin(d, ell(P, (0, .78, -.40), (.14, .17, .17)), .10); d = smin(d, ell(P, (0, .60, .42), (.09, .13, .10)), .06); return d + .012 * np.sin(P[:, 0] * 46) * np.sin(P[:, 1] * 43) * np.sin(P[:, 2] * 44)
    def head(P):
        d = cap(P, (0, .88, -.52), (0, .78, -.72), .075, .048)
        for s in (-1, 1): d = smin(d, cap(P, (s * .06, .90, -.50), (s * .17, .86, -.50), .026, .016), .02)
        for sx in (-1, 1):
            for z in (-.27, .30): d = np.minimum(d, cap(P, (sx * .11, .45, z), (sx * .11, .03, z), .034, .026))
        return d
    for f, mat, lo, hi, tr in ((wool, W, (-.32, .3, -.65), (.32, 1.05, .6), (1500, 500, 130)), (head, H, (-.24, -.02, -.82), (.24, 1.05, .42), (900, 320, 90))):
        V, F, N = so.mesh(f, lo, hi, (.02, .026, .036)[m.lod], tr[m.lod]); m.add(V, F, mat, smooth=180, vn=N)
    m.col((0, .55, 0), (.4, .7, .9))
def snowdrift(m):
    n = (14, 9, 5)[m.lod]; V = []; F = []
    for j in range(n + 1):
        for i in range(n + 1): u, v = i / n * 2 - 1, j / n * 2 - 1; k = max(0, 1 - u * u * 1.0 - v * v); V.append((u * 3.2, .62 * k ** .7 * (1 + .25 * math.sin(u * 4 + 1)) - .06, v * 1.3 + .3 * k))
    for j in range(n):
        for i in range(n): a = j * (n + 1) + i; F.append((a, a + n + 1, a + n + 2, a + 1))
    m.add(V, F, Mat('plaster', '#dfe6ee', 0, 1.1, 0, trans=1), smooth=80)
ALL = {k: v for k, v in list(globals().items()) if k in ('stone_a', 'stone_b', 'sera_wing', 'sera_gate', 'sera_tower', 'drywall', 'poplar', 'oak', 'deadoak', 'stonebridge', 'halfbridge', 'gallery', 'customs', 'switchboard', 'samovar', 'stake', 'phonebox', 'telepole', 'dozer', 'theodolite', 'garden', 'opencrate', 'fieldphone', 'sheep', 'snowdrift', 'well')}
PACKS = {'zagros': list(ALL)}
