"""The Mint: forty tons of one man in six positions, the trucks that carry him, and the people who weigh him."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from buildings import *
from vehicles import truck, star, LAMP, BLK
import soldiers as S, dunes as D
G = Mat('steel', '#dca63c', 1, .22, .03); GD = Mat('steel', '#b98326', 1, .34, .08); MAR = Mat('fabric', '#6a1020', 0, .9, .05); PNT = lambda c, w=.12, r=.45: Mat('paint', c, .05, r, w); FLT = lambda c, r=.8: Mat('flat', c, 0, r, 0); AL = Mat('steel', '#9aa0a2', .8, .5, .3); CNV = Mat('fabric', '#8a8468', 0, 1, .1, tint=1); ROPE = Mat('fabric', '#c9b88a', 0, 1, 0); BRS = Mat('steel', '#c9a04a', 1, .35, .1); GREEN = PNT('#38564a', .5, .8)
_fin = S.finish
def _finish(m, extra=()): m.names0 = [k['n'] for k in m.nodes]; _fin(m, extra)
S.finish = _finish
ARM = lambda s: ['arm' + s, 'fore' + s, 'hand' + s]; FORE = lambda s: ['fore' + s, 'hand' + s]; LEG = lambda s: ['thigh' + s, 'shin' + s, 'foot' + s]; SHIN = lambda s: ['shin' + s, 'foot' + s]; UP = ['spine', 'chest', 'neck', 'head'] + ARM('L') + ARM('R')
def leader(m, turns, k, at=(0, 0, 0), r=(0, 0, 0), cloak=True, only=None, piv=(0, 0, 0)):
    """The Supreme Leader, cast in one piece. Turns run from the fingertips inward."""
    b = Model('s', m.lod); S.rucky(b); o = b.o; P = o['pos'].astype(float).copy(); N = o['nrm'].astype(float).copy(); I = np.array(o['idx']).reshape(-1, 3); W = lambda bs: sum(np.where(np.isin(o['bi'][:, j], [S.BONES.index(x) for x in bs]), o['wgt'][:, j], 0) for j in range(3))[:, None]
    ok = np.ones(len(P), bool)
    if not cloak: ok &= o['bone'] != b.names0.index('cloak')
    if only: ok &= W(only)[:, 0] > .5
    for bs, a in turns:
        p = np.array(S.J[bs[0]], float); R = rot(*a)[:3, :3]; w = W(bs); q = (P - p) @ R.T + p; P = P * (1 - w) + q * w; N = N * (1 - w) + N @ R.T * w
    R = rot(*r)[:3, :3]; pv = np.array(piv, float); P = (P - pv) @ R.T; N = N @ R.T; N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
    I = I[ok[I].all(1)]; u, inv = np.unique(I, return_inverse=True); m.add(P[u] * k + np.array(at), inv.reshape(-1, 3), G, vn=N[u], smooth=180)
def plinth(m, w=2.1, d=3.5, h=.38):
    m.box((0, h * .42, 0), (w, h * .84, d), MRB, b=.03, seg=2); m.box((0, h * .92, 0), (w * .97, h * .16, d * .97), G, b=.02, seg=1); m.box((0, .05, 0), (w + .06, .09, d + .06), G, b=.015, seg=1, d=1); m.col((0, h / 2, 0), (w, h, d)); [m.sock(n, (s * (w / 2 + .035), h * .42, 0), (s, 0, 0)) for n, s in (('sign', 1), ('sign2', -1))]
def st_point(m): plinth(m); leader(m, [(FORE('R'), (-13, 0, 0)), (ARM('R'), (94, 0, -36)), (FORE('L'), (64, 0, 58)), (ARM('L'), (-24, 0, -12))], 1.78, (0, .38, .25)); m.col((0, 2.0, .2), (1.2, 3.2, 1.2))
def st_wave(m): plinth(m); leader(m, [(FORE('R'), (6, 0, 42)), (ARM('R'), (14, 0, 86)), (['neck', 'head'], (-6, -18, 0)), (ARM('L'), (8, 0, -14))], 1.78, (0, .38, .25)); m.col((0, 2.0, .2), (1.2, 3.2, 1.2))
def st_think(m):
    plinth(m); m.box((0, .98, .55), (1.25, 1.2, 1.1), MRB, b=.05, seg=2); m.box((0, 1.6, .55), (1.3, .10, 1.15), G, b=.02, seg=1)
    leader(m, [(SHIN('L'), (-78, 0, 0)), (SHIN('R'), (-84, 0, 0)), (LEG('L'), (84, 0, 6)), (LEG('R'), (88, 0, -6)), (FORE('R'), (128, 0, -84)), (ARM('R'), (50, 8, -34)), (FORE('L'), (58, 0, 0)), (ARM('L'), (30, 0, 30)), (['head'], (20, 0, 0)), (UP, (-30, 0, 0))], 1.78, (0, 1.66 - .87 * 1.78, .45), cloak=False); m.col((0, 1.9, .3), (1.3, 3.0, 1.4))
def st_ride(m):
    plinth(m, 2.1, 3.9); q = Model('c', m.lod); D.camelbody(q, False)
    for V, F, mt, *z in q.parts: m.add(np.array(V) * .92 * np.array([1, 1, 1]) + [0, .38, .35], F, G, d=2, smooth=60)
    leader(m, [(SHIN('L'), (-52, 0, 0)), (SHIN('R'), (-52, 0, 0)), (LEG('L'), (46, 0, -30)), (LEG('R'), (46, 0, 30)), (ARM('R'), (150, 0, 14)), (FORE('L'), (62, 0, 20)), (ARM('L'), (24, 0, 0))], 1.30, (0, 2.12 - .88 * 1.30 + .02, .45), cloak=False)
    [m.lathe([(.10, 0), (.12, .10), (.085, .06), (.10, 0)], G, (0, 2.43, -1.05), seg=8) for _ in (0,)]; m.col((0, 1.6, .2), (1.0, 2.4, 2.6)); m.col((0, 3.0, .4), (.8, 1.4, .8))
def st_rest(m):
    """Nine tons. The sculptor had never seen him lying down."""
    plinth(m, 2.2, 4.3, .42)
    m.prism([(-1.95, .42), (-1.95, 1.02), (-1.80, 1.12), (1.72, 1.12), (1.86, 1.02), (1.86, .42)], 1.62, G, b=.04, seg=2); m.cyl((0, 1.28, 1.72), .30, 1.72, G, 'x', 26, b=.05); m.cyl((0, 1.12, -1.80), .20, 1.70, G, 'x', 22, b=.04); [m.ball((s * .86, 1.28, 1.72), .12, GD, 14, d=1) for s in (-1, 1)]; [m.box((s * .815, .78, z), (.03, .34, .62), GD, b=.02, seg=1, d=1) for s in (-1, 1) for z in (-1.3, -.45, .4, 1.25)]
    leader(m, [(SHIN('L'), (-8, 0, 0)), (SHIN('R'), (-64, 0, 0)), (LEG('R'), (52, 0, -12)), (FORE('R'), (118, 0, -10)), (ARM('R'), (30, 0, 26)), (FORE('L'), (26, 0, 0)), (ARM('L'), (18, 0, -10)), (['head'], (-10, 26, 0)), (UP, (-34, 0, 0))], 1.80, (0, 1.12, -.10), r=(90, 0, 0), piv=(0, .955, .10), cloak=False); m.col((0, 1.1, 0), (1.7, 1.4, 4.0))
def st_head(m):
    """Spare. Center of the ball is the origin; the neck points down."""
    leader(m, [], 9.6, (0, 0, 0), piv=(0, 1.655, .0), only=['head', 'neck'], cloak=False); m.lathe([(0, -1.36), (.70, -1.36), (.74, -1.30), (.66, -1.12), (.60, -.8), (.52, -.45)], G, (0, 0, .16), seg=30)
def headcradle(m): plinth(m); [m.prism([(-.5, 0), (.5, 0), (.12, .62), (-.12, .62)], 1.7, WOD, (0, .38, z), axis='x', b=.02, seg=1) for z in (-.95, .95)]
def straps(m):
    T = Mat('fabric', '#d8a21c', 0, 1, .1)
    for z in (-1.25, 1.25):
        for s in (-1, 1): m.box((s * 1.13, .22, z), (.012, .46, .075), T, r=(0, 0, s * -6), b=0); m.box((s * 1.16, .16, z), (.03, .16, .10), STL, b=.008, seg=1, d=1)
        m.box((0, .455, z), (2.2, .012, .075), T, b=0)
    for s in (-1, 1): [m.tube([(s * 1.16, .05, z), (s * .5, 1.35, z * .38)], .011, STL, 6, d=1) for z in (-1.65, 1.65)]
def draped(m):
    """Any of him, under a tablecloth. That was the idea."""
    nu, nv = (56, 22) if m.lod == 0 else (34, 12) if m.lod == 1 else (18, 6); V = []; F = []; rg = np.random.default_rng(4); ph = rg.uniform(0, 6.28, 6)
    for j in range(nv + 1):
        t = j / nv
        for i in range(nu):
            a = 2 * math.pi * i / nu; ca, sa = math.cos(a), math.sin(a); e = .62; bx = 1.16 * np.sign(ca) * abs(ca) ** e; bz = 1.92 * np.sign(sa) * abs(sa) ** e; f = (1 - t) ** .8; tx, tz = .52 * ca, .60 * sa; hem = 1 - .12 * math.sin(a * 5 + ph[0]) * (1 - t) ** 3
            s = (1 - t ** 1.5); fold = 1 + (.035 * math.sin(a * 11 + ph[1] + t * 1.2) + .03 * math.sin(a * 17 + ph[2] - t)) * (1 - t * .7); x = (bx * s + tx * (1 - s) * (1 - max(0, t - .82) / .18)) * fold; z = (bz * s + tz * (1 - s) * (1 - max(0, t - .82) / .18)) * fold + .22 * t; y = .10 + 3.25 * t ** .92 + .10 * math.sin(a * 5 + ph[3]) * max(0, t - .7) * (1 - t) * 6 - .04 * (hem < .95); V.append((x, y, z))
    for j in range(nv):
        for i in range(nu): k = (i + 1) % nu; F.append((j * nu + i, (j + 1) * nu + i, (j + 1) * nu + k, j * nu + k))
    m.add(np.array(V), F, CNV, smooth=60); V = np.array(V)
    for t in (.24, .62):
        j = int(t * nv); L = [tuple(V[j * nu + i] * [1.015, 1, 1.015]) for i in range(nu)]; m.tube(L + [L[0]], .02, ROPE, 6, d=2)
    m.col((0, 1.4, .1), (1.9, 2.8, 3.0))
def goldtruck(m):
    """The Mint's own flatbed: maroon paint, gold rails, and springs that have an opinion."""
    truck(m, 'bare'); m.box((0, 1.36, 1.42), (2.44, .12, 5.4), WOD, b=.01); m.box((0, 1.22, 1.42), (2.0, .16, 5.2), STL, b=.02, d=1)
    for sx in both(m): m.box((1.235, 1.36, 1.42), (.05, .20, 5.44), GD, b=.012, seg=1); m.box((1.225, 1.10, 1.42), (.02, .36, 5.3), MAR, b=0, d=1); [m.box((1.238, .925, -1.1 + i * .36), (.012, .06, .30), G, b=0, d=1) for i in range(15)]; [m.box((1.17, 1.72, z), (.05, .62, .05), GD, b=.008, seg=1, d=1) for z in (-1.2, 4.05)]; [m.ball((1.17, 2.07, z), .06, G, 12, d=1) for z in (-1.2, 4.05)]; m.cyl((1.05, 3.0, -3.45), .05, .30, G, 'y', 10, d=1); m.box((.75, 1.02, 4.14), (.30, .13, .04), Mat('flat', '#9a1410', 0, .4, 0), b=.01, seg=1, d=1)
    m.box((0, 1.98, -1.22), (2.44, 1.1, .06), PNT('#5a1220', .3, .8), b=.01, seg=1); m.box((0, 2.56, -1.22), (2.5, .08, .10), G, b=.012, seg=1, d=1); m.lathe([(0, 0), (.30, 0), (.33, .02), (.30, .04), (0, .05)], G, (0, 1.90, -3.655), 'z', 28, r=(0, 180, 0), d=1); m.box((0, .72, 4.16), (2.2, .16, .10), STL, b=.02, d=1); m.pipe((0, .74, 4.30), .10, .055, .05, STL, 'y', 14, d=1); m.sock('load', (0, 1.42, 1.42)); m.sock('hook', (0, .74, 4.36)); [m.sock(f'bench{i}', (-.75 if i % 2 else .75, 1.45, -.9)) for i in range(4)]; m.col((0, 1.5, -2.6), (2.4, 2.0, 2.2)); m.col((0, 1.25, 1.42), (2.5, .5, 5.4))
# ---- the station
def weighhouse(m):
    """The clerk's office and the roof over the lane. The lane runs along X in front of the window, which faces -Z."""
    shell(m, -3.6, -2.2, 3.6, 2.2, 0, 3.0, .18, Mat('plaster', '#e6dcc4', 0, 1, .55), INT, [(-2.9, 1.0, 1.5, 2.35)], [(-2.4, 1.2, -1.0, 2.1), (1.0, 1.2, 2.4, 2.1)], [(-.8, 1.1, .9, 2.1)], [(.2, 0, 1.4, 2.2)]); [m.box((0, .45, s * 2.215), (7.24, .9, .035), PNT('#7a2a26', .5, .9), b=0, d=1) for s in (-1, 1)]; m.box((-3.615, .45, 0), (.035, .9, 4.44), PNT('#7a2a26', .5, .9), b=0, d=1); m.slab(-3.5, -.05, -2.1, 3.5, .03, 2.1, TIL); m.slab(-3.9, 3.0, -2.5, 3.9, 3.2, 2.5, CNW)
    for w, h, p in (('x', (-2.9, 1.0, 1.5, 2.35), -2.2), ('x', (-2.4, 1.2, -1.0, 2.1), 2.2), ('x', (1.0, 1.2, 2.4, 2.1), 2.2), ('z', (-.8, 1.1, .9, 2.1), -3.6), ('z', (.2, 0, 1.4, 2.2), 3.6)): frame(m, w, h, p, GREEN)
    m.box((-.7, .97, -2.02), (4.6, .07, .66), WOD, b=.012, seg=1); m.col((-.7, .5, -2.0), (4.6, 1.0, .5)); m.box((-.7, .94, -2.52), (4.5, .06, .34), STL, b=.012, seg=1, d=1); [m.cyl((x, .48, -1.85), .035, .92, STL, 'y', 8, d=1) for x in (-2.8, 1.3)]
    # the console: a green box with one lamp, one bell and a slot for the truth
    m.prism([(-1.96, 1.0), (-1.96, 1.26), (-1.82, 1.26), (-1.62, 1.08), (-1.62, 1.0)], .72, GREEN, (.72, 0, 0), b=.015, seg=1); [m.cyl((.52 + i * .14, 1.20, -1.70), .026, .03, FLT(c, .4), 'y', 12, r=(42, 0, 0), d=1) for i, c in enumerate(('#c22418', '#d8d2c2', '#2f8f4a'))]; m.lathe([(0, .07), (.03, .066), (.055, .03), (.06, 0)], BRS, (1.22, 1.0, -1.80), seg=18, d=1); m.sock('led', (-.7, 2.66, -2.31), (0, 0, -1)); m.sock('led2', (.72, 1.40, -1.93), (0, 0, 1)); m.box((.72, 1.40, -1.99), (.62, .25, .10), BLK, b=.012, seg=1); m.box((-.7, 2.66, -2.24), (2.3, .74, .12), BLK, b=.02, seg=1)
    for x in (-5.4, 5.4):
        for z in (-9.6, -2.9): m.cyl((x, 2.95, z), .15, 5.9, PNT('#e8e0cc', .4, .8), 'y', 16); m.col((x, 2.95, z), (.32, 5.9, .32)); m.box((x, .45, z), (.62, .9, .62), CNW, b=.04, seg=1); m.col((x, .45, z), (.62, .9, .62)); [m.box((x, .2 + i * .22, z), (.64, .10, .64), FLT('#d9a51e' if i % 2 else '#1b1a18', .7), b=0, d=1) for i in range(4)]
    m.slab(-6.6, 5.9, -10.4, 6.6, 6.14, -1.6, {'-y': COR, '+y': COR, '*': COR}, cell=2.4); [m.box((s * 6.62, 6.35, -6.0), (.12, 1.3, 8.9), PNT('#1d1a16', .2, .7), b=.02, seg=1) for s in (-1, 1)]; [m.box((0, 6.0, z), (13.3, .5, .12), PNT('#7a1220', .3, .7), b=.02, seg=1) for z in (-10.44, -1.56)]; [m.box((0, 5.72, z), (13, .28, .16), STL, b=.01, seg=1, d=1) for z in (-8.6, -6, -3.4)]
    [m.box((x, 5.62, -6.0), (1.5, .07, .22), Mat('flat', '#fff3d8', 0, .5, 0, emis=1), b=.01, seg=1, d=2) for x in (-3.4, 0, 3.4)]; m.sock('sign', (6.7, 6.42, -6.0), (1, 0, 0)); m.sock('sign2', (-6.7, 6.42, -6.0), (-1, 0, 0)); m.box((2.4, 2.2, -2.32), (.62, .44, .10), GREEN, b=.02, seg=1, d=1)
def weighplate(m):
    m.box((0, .02, 0), (11.4, .10, 3.7), CNW, b=.02, seg=1); m.box((0, .05, 0), (10.8, .10, 3.2), STL, b=.012, seg=1); [m.box((-4.7 + i * .47, .103, z), (.05, .008, 1.3), AL, r=(0, 45, 0), b=0, d=0) for i in range(21) for z in (-.8, .8)]; [m.box((x, .104, 0), (.10, .01, 3.2), FLT('#d9a51e', .7), b=0, d=1) for x in (-5.3, 5.3)]
def signal(m):
    m.cyl((0, 1.5, 0), .055, 3.0, STL, 'y', 12); m.cyl((0, .06, 0), .2, .12, CNW, 'y', 14, d=1); m.box((0, 3.05, 0), (.40, .92, .26), BLK, b=.03, seg=1); [m.pipe((0, y, -.17), .15, .125, .16, BLK, 'z', 18, d=1) for y in (3.27, 2.83)]; m.col((0, 1.7, 0), (.2, 3.4, .2)); m.sock('red', (0, 3.27, -.14)); m.sock('green', (0, 2.83, -.14))
def _lens(c): return lambda m: m.lathe([(0, -.03), (.07, -.022), (.125, 0)], Mat('flat', c, 0, .3, 0, emis=1), (0, 0, 0), 'z', 20, r=(0, 0, 0))
lensred = _lens('#ff2c16'); lensgreen = _lens('#38ff7c')
def pocketscale(m):
    """Mr. al-Wazzan's own. It has never been wrong, and it has never been thanked."""
    m.box((0, .03, 0), (.42, .06, .22), WOD, b=.01, seg=2); m.cyl((0, .22, 0), .010, .34, BRS, 'y', 10); m.box((0, .38, 0), (.36, .012, .016), BRS, b=.003, r=(0, 0, 4)); m.ball((0, .40, 0), .016, BRS, 10)
    for s in (-1, 1): y = .38 + s * .0125; [m.tube([(s * .17, y, 0), (s * .17 + dx, y - .20, dz)], .0016, BRS, 4, d=1) for dx, dz in ((.05, 0), (-.025, .043), (-.025, -.043))]; m.lathe([(0, 0), (.05, .004), (.06, .016), (.055, .014), (0, .004)], BRS, (s * .17, y - .21, 0), seg=20)
    [m.cyl((.10 + i * .03, .066 + .012 * i, .07), .010 + .003 * i, .02 + .022 * i, BRS, 'y', 12, d=1) for i in range(3)]
def feet(m):
    """Two boots, seven metres high, waiting for the rest."""
    m.slab(-5.4, 0, -4.4, 5.4, .5, 4.4, MRB, cell=2); m.slab(-4.6, .5, -3.6, 4.6, 1.7, 3.6, MRB, cell=2); m.box((0, 1.74, 0), (9.3, .14, 7.3), G, b=.03, seg=1); m.sock('sign', (0, 1.1, -3.66), (0, 0, -1)); m.sock('sign2', (0, 1.1, 3.66), (0, 0, 1))
    leader(m, [(LEG('L'), (0, 0, -4)), (LEG('R'), (0, 0, 4))], 15.0, (0, 1.8, .4), only=['shinL', 'footL', 'shinR', 'footR'], cloak=False); [m.col((s * 1.9, 4.8, .2), (2.2, 6.2, 3.6)) for s in (-1, 1)]
    rg = np.random.default_rng(3); RB = Mat('rust', None, .2, 1, 0)
    for s in (-1, 1):
        for i in range(12): a = i / 12 * 6.283; x, z = s * 1.85 + .62 * math.cos(a), .35 + .62 * math.sin(a); h = rg.uniform(1.8, 5.2); m.tube([(x, 7.4, z), (x + rg.uniform(-.05, .05), 7.4 + h * .7, z), (x + rg.uniform(-.5, .5), 7.4 + h, z + rg.uniform(-.5, .5))], .035, RB, 5, d=2)
        for y in (8.2, 9.2): m.tube([(s * 1.85 + .66 * math.cos(a), y, .35 + .66 * math.sin(a)) for a in np.linspace(0, 6.283, 15)], .022, RB, 5, d=1)
    X = (-4.3, 0, 4.3); Z = (-3.2, 3.2)
    for x in X:
        for z in Z: m.cyl((x, 7.6, z), .05, 11.8, AL, 'y', 8); m.col((x, 3.3, z), (.12, 3.2, .12))
    for y in (4.2, 7.0, 9.8, 12.6):
        for z in Z: m.cyl((0, y, z), .04, 8.6, AL, 'x', 8); [m.tube([(X[i], y - 2.6, z), (X[i + 1], y, z)], .03, AL, 6, d=1) for i in (0, 1) if y < 12]
        for x in (X[0], X[2]): m.cyl((x, y, 0), .04, 6.4, AL, 'z', 8)
        if y in (7.0, 9.8): [m.box((0, y + .05, s * 2.75), (8.7, .06, .85), WOD, b=.01, seg=1) for s in (-1, 1)]
    m.box((2.2, 11.4, -3.28), (3.6, 2.6, .02), Mat('fabric', '#2f6a4a', 0, 1, .2), b=0, r=(3, 0, 1), d=2)
# ---- the bridge
def mb_span(m):
    """Twenty-four metres of a railway bridge from another century, with a road on it. Runs along Z, deck at 0."""
    P_ = PNT('#6d7f78', .9, .9); L = 12; W = 4.5; H = 4.6; m.slab(-W, -.34, -L, W, 0, L, {'+y': Mat('asphalt', None, 0, 1, 0), '*': CNW}, cell=2.4); [m.box((x, -.62, 0), (.30, .60, 24), P_, b=.02, seg=1) for x in (-3.4, 0, 3.4)]
    for sx in (-1, 1):
        x = sx * (W + .22); m.box((x, .32, 0), (.34, .40, 24), P_, b=.02, seg=1); m.box((x, H, 0), (.34, .40, 20.2), P_, b=.02, seg=1); m.col((x, 1.0, 0), (.4, 2.0, 24)); n = 6; dz = 4.0
        for i in range(n): z = -L + i * dz; up = i % 2 == 0; a, b = ((z, .3), (z + dz, H)) if up else ((z, H), (z + dz, .3)); m.tube([(x, a[1], a[0]), (x, b[1], b[0])], .15, P_, 6, d=2); m.box((x, a[1], a[0]), (.40, .9, .9), P_, b=.02, seg=1, d=1)
        [m.box((x, H / 2 + .1, z), (.16, H - .2, .20), P_, b=.01, seg=1, d=1) for z in (-8, -4, 0, 4, 8)]; m.box((sx * (W - .12), .75, 0), (.05, .12, 23.8), AL, b=.01, seg=1, d=1)
    for z in (-8, 0, 8): m.box((0, H + .1, z), (W * 2 + .6, .30, .26), P_, b=.02, seg=1, d=2)
    [m.box((x, .006, z), (.14, .012, 2.2), Mat('flat', '#d8d2bf', 0, .9, 0), b=0, d=1) for x in (0,) for z in (-9, -3, 3, 9)]
mb_sag = lambda m: mb_span(m)
def mb_pier(m): m.prism([(-1.0, -9.5), (1.0, -9.5), (.85, 0), (-.85, 0)], 9.6, CNW, (0, -.92, 0), axis='x', b=.05, seg=1); m.box((0, -1.05, 0), (10.4, .5, 2.3), CNW, b=.05, seg=1); m.cyl((-4.9, -5.4, 0), .95, 9, CNW, 'y', 18, d=1); m.cyl((4.9, -5.4, 0), .95, 9, CNW, 'y', 18, d=1); m.col((0, -5.5, 0), (10, 9.4, 2.0))
# ---- the village
def tankstand(m):
    """Four legs, one pipe and three taps, waiting for something hollow."""
    A = PNT('#7d8a90', .7, .9)
    for x in (-1.2, 1.2):
        for z in (-1.7, 1.7): m.box((x, 1.5, z), (.12, 3.0, .12), A, b=.01, seg=1); m.col((x, 1.5, z), (.14, 3, .14)); m.box((x, .06, z), (.5, .12, .5), CNW, b=.02, seg=1, d=1)
    for z in (-1.7, 1.7): [m.tube([(-1.2, a, z), (1.2, b, z)], .025, A, 6, d=1) for a, b in ((.3, 2.8), (2.8, .3))]
    for x in (-1.2, 1.2): [m.tube([(x, a, -1.7), (x, b, 1.7)], .025, A, 6, d=1) for a, b in ((.3, 2.8), (2.8, .3))]
    m.box((0, 3.05, 0), (2.8, .14, 3.9), A, b=.02, seg=1); m.col((0, 3.05, 0), (2.8, .14, 3.9)); m.tube([(-.5, 3.0, -1.5), (-.5, 1.2, -1.95), (-.5, 1.05, -2.1)], .045, STL, 10); m.cyl((0, 1.05, -2.1), .05, 2.0, STL, 'x', 12)
    for x in (-.8, 0, .8): m.cyl((x, 1.05, -2.22), .028, .20, BRS, 'z', 10); m.cyl((x, .98, -2.32), .022, .12, BRS, 'y', 10); m.box((x, 1.12, -2.26), (.12, .02, .03), BRS, b=.005, seg=1, d=1)
    m.slab(-1.3, 0, -2.7, 1.3, .12, -1.9, CNW); m.box((0, .28, -2.7), (2.6, .34, .10), CNW, b=.02, seg=1, d=1); m.sock('sign', (0, 2.2, -1.80), (0, 0, -1)); m.box((0, 2.2, -1.77), (2.0, .75, .04), AL, b=.01, seg=1, d=1)
def oldtank(m):
    """The water tank the village had until July."""
    A = PNT('#a8b0ac', .9, .9); m.lathe([(1.55, -1.2), (1.6, -1.15), (1.6, 1.0), (1.5, 1.15), (.4, 1.45), (0, 1.5)], A, (0, 1.3, 0), 'y', 30, r=(78, 0, 14)); [m.ball((x, y, -.4 + z), r, DRK, 10, d=1) for x, y, z, r in ((.4, 2.8, .2, .30), (-.3, 2.75, .7, .18), (.1, 2.85, -.5, .12))]; [m.tube([(x, .05, z), (x * .4, .3, z + 2.4)], .06, A, 6, d=1) for x in (-1.8, 1.6) for z in (-1.4, 1.2)]; m.col((0, 1.4, 0), (3.2, 2.8, 3.2))
def cable(m):
    """Ten metres of it, along +Z."""
    m.cyl((0, 0, 5), .022, 10, Mat('steel', '#4c4a46', .9, .7, .2), 'z', 7); m.lathe([(.02, 0), (.05, .02), (.06, .08), (.03, .16)], STL, (0, 0, 0), 'z', 10, d=1)
PACKS = {'mint': ['cable', 'goldtruck', 'st_point', 'st_wave', 'st_think', 'st_ride', 'st_rest', 'st_head', 'headcradle', 'straps', 'draped', 'weighhouse', 'weighplate', 'signal', 'lensred', 'lensgreen', 'pocketscale', 'feet', 'mb_span', 'mb_sag', 'mb_pier', 'tankstand', 'oldtank']}
ALL = {k: globals()[k] for l in PACKS.values() for k in l}
