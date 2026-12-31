"""Raqhrad in December: the ring road, what stands beside it, and what is left of the Fourteenth Division."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from buildings import *
from props import crate
ASP = Mat('asphalt', '#6a6864', 0, 1, 0); WLN = Mat('paint', '#d8d4c8', 0, .9, .1); GRE = Mat('paint', '#1f5a3c', .05, .8, .3); BRZ = Mat('steel', '#7d6a45', .85, .8, .25); PAT = Mat('concworn', '#6f8a78', .25, .9, .1); RSB = Mat('rust', '#7a4a30', .6, 1, 0); SOOT = Mat('concworn', '#4a4642', 0, 1, 0); BRN = Mat('plaster', '#5b5550', 0, 1, 0); CHR = Mat('flat', '#0f0f10', 0, .9, 0); FAB = lambda c: Mat('fabric', c, 0, 1, 0); PNT = lambda c: Mat('paint', c, .05, .8, .5); BAK = Mat('polymer', '#171513', .1, .6, .2); AL = Mat('steel', '#8d9194', .7, .7, .3); PAPER = Mat('flat', '#e8e2d0', 0, .9, 0); GLASS = Mat('flat', '#cdd6d0', 0, .12, 0, trans=1); TEA = Mat('flat', '#7a3a12', 0, .15, 0); CHINA = Mat('tile', '#f1ede2', 0, .35, 0); FELT = Mat('fabric', '#55613f', 0, 1, 0)
# ---- the ring road. The surface is at y = 0, the road runs along Z, columns reach 17 m down
JER = [(-.34, 0), (.34, 0), (.34, .12), (.16, .40), (.11, 1.12), (-.11, 1.12), (-.16, .40), (-.34, .12)]
def rail(m, x, z0, z1): L = z1 - z0; m.prism(JER, L, CNW, (x, 0, (z0 + z1) / 2), 'z', b=.02, seg=1); m.col((x, .56, (z0 + z1) / 2), (.42, 1.14, L)); m.cyl((x, 1.34, (z0 + z1) / 2), .045, L, STL, 'z', 8, d=1, b=0); [m.box((x, 1.22, z), (.07, .24, .07), STL, b=0, d=0) for z in np.arange(z0 + 1, z1, 2)]
def girders(m, z0, z1, pts=None):
    L = z1 - z0; c = (z0 + z1) / 2
    for x in (-7.2, 0, 7.2): m.prism([(-2.6, -.45), (2.6, -.45), (1.7, -1.9), (-1.7, -1.9)], L, CON, (x, 0, c), 'z', b=.04, seg=1)
def lines(m, z0, z1, gap=lambda x, z: False):
    for x in (-11.4, 11.4, -.35, .35): m.box((x, .006, (z0 + z1) / 2), (.16, .012, z1 - z0), WLN if abs(x) > 1 else WLN.c('#d8b23a'), b=0, d=1)
    for x in (-7.7, -4.0, 4.0, 7.7): [m.box((x, .006, z), (.14, .012, 3.0), WLN, b=0, d=1) for z in np.arange(z0 + 2, z1 - 1, 6) if not gap(x, z)]
def pier(m, z=0, H=17):
    m.poly([(-11.5, -1.9, z - 1.1), (11.5, -1.9, z - 1.1), (11.5, -1.9, z + 1.1), (-11.5, -1.9, z + 1.1), (-11.5, -2.6, z - 1.1), (-7.2, -3.7, z - 1.1), (7.2, -3.7, z - 1.1), (11.5, -2.6, z - 1.1), (-11.5, -2.6, z + 1.1), (-7.2, -3.7, z + 1.1), (7.2, -3.7, z + 1.1), (11.5, -2.6, z + 1.1)], [(0, 1, 2, 3), (0, 4, 5, 6, 7, 1), (3, 2, 11, 10, 9, 8), (4, 8, 9, 5), (5, 9, 10, 6), (6, 10, 11, 7), (0, 3, 8, 4), (1, 7, 11, 2)], CNW, b=.05, seg=1); m.col((0, -2.8, z), (22, 1.7, 2.2))
    for x in (-6, 6): m.cyl((x, -3.6 - (H - 3.6) / 2, z), 1.0, H - 3.6, CNW, 'y', 24, b=.02); m.col((x, -3.6 - (H - 3.6) / 2, z), (1.75, H - 3.6, 1.75)); [m.cyl((x, y, z), 1.03, .10, SOOT if k else CON, 'y', 24, d=1) for k, y in enumerate((-5.0, -7.2))]
def highway(m):
    m.slab(-13, -.45, -12, 13, 0, 12, {'+y': ASP, '*': CNW}, cell=3.2); girders(m, -12, 12); lines(m, -12, 12); [rail(m, s * 12.6, -12, 12) for s in (-1, 1)]; pier(m); [m.box((x, .004, z), (1.0, .01, .5), DRK, b=0, d=0) for x in (-12, 12) for z in (-6, 6)]; m.box((0, .003, -11.96), (25, .02, .16), DRK, b=0, d=1)
def ragged(m, x0, x1, z, amp, seed, n=22): rng = np.random.default_rng(seed); return [(x0 + (x1 - x0) * i / n, z + (rng.uniform(-amp, amp) if 0 < i < n else 0)) for i in range(n + 1)]
def bars(m, pts, seed, s=1):
    rng = np.random.default_rng(seed)
    for x, z in pts[1:-1]: q = rng.uniform(.4, 1.5); m.tube([(x, -.2, z - s * .3), (x + rng.uniform(-.1, .1), -.2 + rng.uniform(-.1, .1), z + s * q * .5), (x + rng.uniform(-.4, .4), -.25 - rng.uniform(0, .7), z + s * q)], .022, RSB, 5, d=1)
def broken(m, z0, z1, seed):
    """Deck from z0 up to an end nobody planned at z1."""
    e = ragged(m, -13, 13, z1, .75, seed); V = []; F = []; n = len(e); k = 6
    for y in (0, -.45):
        for j in range(k + 1):
            for x, z in e: V.append((x, y, z0 + (z - z0) * j / k))
    for j in range(k):
        for i in range(n - 1): a = j * n + i; F.append((a, a + n, a + n + 1, a + 1))
    m.add(V[:n * (k + 1)], F, ASP, smooth=10); m.add(V[n * (k + 1):], [f[::-1] for f in F], CNW, smooth=10); m.add([(x, y, z) for x, z in e for y in (0, -.45)], [(i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2) for i in range(n - 1)], SOOT, smooth=10); m.add([(-13, 0, z0), (13, 0, z0), (13, -.45, z0), (-13, -.45, z0)], [(0, 1, 2, 3)], CNW)
    for sx in (-1, 1): m.add([(sx * 13, 0, z0), (sx * 13, 0, z1), (sx * 13, -.45, z1), (sx * 13, -.45, z0)], [(0, 1, 2, 3) if sx < 0 else (3, 2, 1, 0)], CNW)
    m.col((0, -.225, (z0 + z1) / 2), (26, .45, z1 - z0)); bars(m, e, seed + 1); return e
def highwaycut(m):
    """The last twelve metres before the river has its say."""
    broken(m, -12, 7.0, 3); girders(m, -12, 5.6); lines(m, -12, 6, lambda x, z: z > 4); pier(m); [rail(m, s * 12.6, -12, 5.4) for s in (-1, 1)]; rng = np.random.default_rng(8)
    for _ in range(16): x, z = rng.uniform(-11, 11), rng.uniform(3.5, 6.6); s = rng.uniform(.12, .4); m.box((x, s * .3, z), (s, s * .7, s * 1.2), CNW, r=(rng.uniform(-20, 20), rng.uniform(0, 90), 0), b=.02, seg=1, d=1)
def highwayramp(m):
    """A slab the charges lifted instead of dropping. Rises toward -Z."""
    a = math.degrees(math.atan2(1.55, 12)); n = 26
    with m.at(0, .775, 0, a, 0, 0):
        m.slab(-13, -.5, -6.05, 13, 0, 6.05, {'+y': ASP, '*': CNW}, cell=3); lines(m, -6, 6); e = ragged(m, -13, 13, -6.1, .3, 9, n); bars(m, e, 4, -1); [m.box((x, .012, z), (w, .02, .05), DRK, r=(0, r, 0), b=0, d=1) for x, z, w, r in ((-5, 1, 7, 12), (4, -2, 9, -8), (0, 3.4, 12, 3), (9, 2, 5, 40))]
    m.prism([(-6.05, 0), (6.05, 0), (-6.05, 1.1)], 25.6, SOOT, (0, -.35, 0), 'x', b=0); [m.box((x, .35, -5.4), (1.4, .9, .9), CNW, r=(10, x * 9, 5), b=.08, seg=1, d=1) for x in (-11, -6, 1, 7, 11)]
def highwayfall(m):
    """What the river got: one bay, hanging by its bars from the far side."""
    with m.at(0, -5.4, 0, -47, 0, 0): m.slab(-13, -.5, -8, 13, 0, 8, {'+y': ASP, '*': CNW}, cell=3); girders(m, -7.4, 7.4); lines(m, -8, 8); [rail(m, s * 12.6, -7, 7) for s in (-1, 1)]; e = ragged(m, -13, 13, 8, .5, 12); bars(m, e, 5)
def gantry(m):
    """Signs over the road, clear height 6.4 m. The panels take their pictures from the map."""
    for x in (-13.6, 13.6):
        m.box((x, .45, 0), (1.3, 1.1, 1.9), CNW, b=.05, seg=1); m.col((x, .45, 0), (1.3, 1.1, 1.9)); m.col((x, 4.2, 0), (.5, 8, 1.0)); [m.cyl((x, 4.6, z), .14, 8.0, AL, 'y', 12) for z in (-.42, .42)]; [m.box((x, y, 0), (.07, .07, .8), AL, b=0, d=1) for y in (2, 3.4, 4.8, 6.2, 7.6)]; [m.box((x, y, 0), (.05, 1.6, .05), AL, r=((32, -32)[i % 2], 0, 0), b=0, d=0) for i, y in enumerate((2.7, 4.1, 5.5, 6.9))]
    for y in (6.9, 8.3): [m.cyl((0, y, z), .085, 27.2, AL, 'x', 10) for z in (-.42, .42)]
    for i in range(20): x = -12.9 + i * 1.36; m.box((x, 7.6, -.42), (.05, 1.9, .05), AL, r=(0, 0, (42, -42)[i % 2]), b=0, d=1); m.box((x, 7.6, .42), (.05, 1.9, .05), AL, r=(0, 0, (42, -42)[i % 2]), b=0, d=0); m.box((x + .6, 6.9, 0), (.05, .05, .84), AL, b=0, d=0)
    for x in (-6.4, 6.4): m.box((x, 7.7, -.62), (10.6, 3.5, .10), GRE, b=.02, seg=1); m.box((x, 7.7, -.55), (10.8, 3.7, .06), WLN, b=.02, seg=1, d=1); m.sock('signL' if x < 0 else 'signR', (x, 7.7, -.68), (0, 0, -1)); [m.box((x + q, 5.75, -.95), (.5, .12, .22), DRK, b=.02, seg=1, d=1) for q in (-3, 0, 3)]
def rampart(m):
    m.aomin = .4
    """Eight metres of retaining wall. The city is on this side, the road is on top."""
    m.slab(-4, -2, -.35, 4, 7.0, .35, {'*': CPN}, cell=2.4); m.box((0, 7.05, 0), (8.0, .3, 1.0), CON, b=.04, seg=1); [m.box((x, 2.5, -.42), (.5, 9, .22), CNW, b=.04, seg=1) for x in (-4, 0, 4)]; [m.box((x, .9, -.36), (3.2, .06, .03), SOOT, b=0, d=0) for x in (-2, 2)]
def mastlamp(m):
    m.cyl((0, 6, 0), .13, 12, AL, 'y', 12, r2=.07); m.box((0, .3, 0), (.7, .7, .7), CNW, b=.04, seg=1); m.col((0, 2, 0), (.24, 4, .24))
    for sx in both(m): m.tube([(0, 11.7, 0), (.9, 12.3, 0), (2.5, 12.5, 0)], .05, AL, 7); m.box((2.7, 12.45, 0), (1.0, .12, .34), DRK, b=.03, seg=1); m.box((2.75, 12.38, 0), (.7, .03, .26), Mat('flat', '#d8d4c0', 0, .4, 0, win=.2), b=0, d=1)
# ---- monuments
def hands(m):
    """The Hands of Victory. They were cast from the Leader's own, then enlarged until he recognised them."""
    n = (1, .7, .5)[m.lod]; m.smooth = 70
    for sx in both(m):
        m.slab(17.5, -3, -5, 27.5, 1.6, 5, MRB, cell=3); m.box((22.5, 2.2, 0), (8.4, 1.3, 8.4), MRB, b=.12, seg=1); m.box((22.5, 2.95, 0), (7.2, .3, 7.2), GLD, b=.05, seg=1, d=1)
        P = [(22.6, 2.8, 0), (22.4, 7, 0), (21.3, 12, 0), (19.2, 17, 0), (16.4, 21.4, 0), (13.8, 24.2, 0)]; m.tube(P, [3.5, 3.35, 2.95, 2.45, 1.95, 1.75], BRZ, 22, d=2)
        with m.at(22.5, 6.6, 0, 0, 0, 2): m.lathe([(3.5, -3.6), (3.95, -3.3), (4.0, 2.2), (3.7, 2.5), (3.3, 2.4)], PAT, seg=30); [m.lathe([(4.05, y), (4.18, y + .15), (4.18, y + .55), (4.05, y + .7)], GLD, seg=30, d=1) for y in (.6, 1.6)]; [m.ball((0, y, -4.02), .32, GLD, 12, d=1, sc=(1, 1, .5)) for y in (-2.2, -1.0)]
        # palm and heel of the hand, then four fingers around the crown and a thumb below it
        with m.at(12.4, 26.0, 0, 0, 0, 38): m.ball((0, 0, 0), 1, BRZ, 24, sc=(1.35, 2.55, 2.75)); m.ball((.35, -1.2, 0), 1, BRZ, 20, sc=(1.5, 1.6, 2.1))
        for i, z in enumerate((-2.25, -.78, .72, 2.15)):
            k = (.93, 1.06, 1.02, .82)[i]; f = z * 1.12; r = .66 - .05 * abs(i - 1.4); Q = [(11.6, 27.4, z), (10.9, 28.9, z * 1.06), (10.1, 30.5 * 1.0, f), (9.0, 30.4 + 1.5 * k, f), (7.7, 30.6 + 1.7 * k, f), (6.7, 30.3 + 1.35 * k, f * .98)]; m.tube(Q, [r * 1.1, r * 1.12, r, r * .98, r * .84, r * .60], BRZ, 14, d=2); m.ball(Q[-1], r * .62, BRZ, 12); [m.ball(Q[j], r * (1.16, 1.04)[j == 3], BRZ, 12, d=1) for j in (1, 3)]; m.box((6.45, 30.75 + 1.35 * k, f), (.55, .10, r * .8), PAT, r=(0, 0, -30), b=.04, d=0)
        m.tube([(12.2, 24.6, -2.0), (10.6, 25.3, -2.9), (8.9, 26.3, -2.9), (7.4, 27.0, -2.3)], [.95, .86, .74, .5], BRZ, 14); m.ball((7.4, 27.0, -2.3), .5, BRZ, 12); m.col((22.5, 1, 0), (9, 6, 9)); m.col((21.6, 9, 0), (6, 11, 6)); m.col((17.4, 19, 0), (4.4, 9, 4.2), (0, 0, 32)); m.col((12, 26.5, 0), (3.4, 5, 5.4))
    m.lathe([(8.3, 27.2), (8.9, 27.3), (9.0, 28.1), (8.75, 28.3), (8.75, 30.5), (9.0, 30.7), (9.0, 31.4), (8.4, 31.5), (8.3, 27.2)], GLD, seg=48); m.lathe([(8.35, 31.0), (6.8, 33.6), (3.4, 35.0), (0, 35.3)], Mat('fabric', '#8c1418', 0, 1, 0), seg=36); m.lathe([(8.3, 27.4), (0, 27.6)], DRK, seg=30, d=1); m.col((0, 30, 0), (15, 5.4, 15))
    for i in range(10):
        a = i * math.pi / 5 + .314; c, s = math.cos(a), math.sin(a); m.poly([(8.9 * math.cos(a - .24), 31.3, 8.9 * math.sin(a - .24)), (8.9 * math.cos(a + .24), 31.3, 8.9 * math.sin(a + .24)), (8.3 * math.cos(a + .22), 31.3, 8.3 * math.sin(a + .22)), (8.3 * math.cos(a - .22), 31.3, 8.3 * math.sin(a - .22)), (9.4 * c, 36.2, 9.4 * s)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)], GLD, b=.05, seg=1); m.ball((9.4 * c, 36.6, 9.4 * s), .55, GLD, 14); m.ball((9.05 * c, 29.4, 9.05 * s), .62, Mat('flat', ('#8c1418', '#14407a')[i % 2], .3, .15, 0), 12, d=1, sc=(1, 1.2, 1))
    m.sock('sign', (22.5, .2, -5.05), (0, 0, -1)); m.sock('sign2', (-22.5, .2, -5.05), (0, 0, -1))
def ministry(m):
    """The Ministry of Victory. The board at the top has never gone down."""
    m.aodist = 6; W = CPN.c('#b7ac98'); 
    for i, (x, h, z) in enumerate(((23, 14, 17), (18, 40, 14), (13.5, 62, 11), (8, 74, 8))): m.slab(-x, 0 if i == 0 else (14, 40, 62)[i - 1], -z, x, h, z, W, cell=6); m.box((0, h, 0), (2 * x + 1, .8, 2 * z + 1), CON, b=.08, seg=1)
    for (x, y0, y1, z) in ((23, 2, 13, 17), (18, 14.6, 39.4, 14), (13.5, 40.6, 61.4, 11)):
        n = int(x * 2 / 3.0)
        for s in (-1, 1):
            m.box((0, (y0 + y1) / 2, s * (z + .02)), (2 * x - 1.4, y1 - y0 - 1, .08), Mat('flat', '#1d262c', .5, .12, 0), b=0); [m.box((-x + .7 + (2 * x - 1.4) * i / n, (y0 + y1) / 2, s * (z + .3)), (.5, y1 - y0, .7), W, b=.03, seg=1, d=2 if i % 2 == 0 else 1) for i in range(n + 1)]; 
            for y in np.arange(y0 + 3.4, y1 - 1, 3.4): m.box((0, y, s * (z + .1)), (2 * x - 1.4, .5, .3), CON, b=0, d=1); [m.box((-x + 2.2 + (2 * x - 1.4) * i / n, y + 1.4, s * (z + .08)), (1.9, 1.9, .06), Mat('flat', '#26323a', .5, .1, win=float(((i * 7 + int(y) * 3) % 10) / 10)), b=0, d=0) for i in range(n)]
            m.box((s * (x + .02), (y0 + y1) / 2, 0), (.08, y1 - y0 - 1, 2 * z - 1.4), Mat('flat', '#1d262c', .5, .12, 0), b=0); [m.box((s * (x + .3), (y0 + y1) / 2, -z + .7 + (2 * z - 1.4) * i / 8), (.7, y1 - y0, .5), W, b=.03, seg=1, d=1) for i in range(9)]
    m.box((0, 68.2, -8.4), (15.4, 9.4, .8), DRK, b=.06, seg=1); m.box((0, 68.2, -8.3), (16.2, 10.2, .5), GLD, b=.08, seg=1, d=2); m.sock('board', (0, 68.2, -8.86), (0, 0, -1)); m.lathe([(2.4, 74), (2.4, 78), (.4, 80), (.3, 96), (0, 98)], AL, seg=18); [m.cyl((0, y, 0), 1.5 - i * .3, .3, RED, 'y', 16, d=1) for i, y in enumerate((82, 86, 90))]
    m.slab(-9, 0, -21, 9, 6.2, -17, {'*': MRB}, [(4, 0, 14, 5.0)], cell=3); m.box((0, 6.6, -19), (19, .8, 5), MRB, b=.06, seg=1); m.sock('sign', (0, 5.6, -21.1), (0, 0, -1)); [m.cyl((x, 2.6, -21.6), .5, 5.2, MRB, 'y', 18) for x in (-8, -4.6, 4.6, 8)]
# ---- apartment blocks that have been in a war
def huskfar(m, w, d, fl, seed, bite, nx, bx, zf, zb, SL):
    """The same frame from far away: whole columns, whole floors, and dark openings."""
    FH = 3.2; H = fl * FH; rng = np.random.default_rng(seed); C = lambda i, y: bite(-w / 2 + bx * (i + .5), y)
    for f in range(fl + 1):
        y = f * FH; i = 0
        while i < nx:
            c = C(i, y); j = i
            while j + 1 < nx and C(j + 1, y) == c: j += 1
            if c < 1 or f == 0: m.slab(-w / 2 + bx * i, y - .22, zf + (0 if f == 0 else d * c * .8), -w / 2 + bx * (j + 1), y, zb, {'+y': SOOT if f < fl else CNW, '-y': BRN, '*': SL}, cell=9)
            i = j + 1
    for z, lim, s in ((zf, .02, 1), (zb, 2, -1)):
        for i in range(nx):
            n = 0
            while n < fl and C(i, n * FH + FH) <= lim: n += 1
            if not n: continue
            x0 = -w / 2 + bx * i; P = PLW.c('#b3a283'); m.slab(x0, 0, z - .12, x0 + bx, n * FH - .2, z + .12, {'-z': P if s > 0 else BRN, '+z': BRN if s > 0 else P, '*': SL}, [(.7, f * FH + .9, bx - .7, f * FH + 2.4) for f in range(n) if rng.random() > .1], cell=99, faces=('-z' if s > 0 else '+z', '+x', '-x', '+y'), reveal=False); m.slab(x0, 0, z + s * .5 - .02, x0 + bx, n * FH - .2, z + s * .5 + .02, BRN, cell=99, faces=('-z', '+z'), col=False)
    for s in (-1, 1):
        n = 0; c0 = min(1, bite(s * (w / 2 - bx / 2), FH))
        while n < fl and min(1, bite(s * (w / 2 - bx / 2), n * FH + FH)) == c0: n += 1
        for a, b, c in ((0, n, c0), (n, fl, 1)):
            if b > a and (a == 0 or c < 1 or True): m.slab(s * w / 2 - .12, a * FH, zf + d * c * .8 + .2, s * w / 2 + .12, b * FH - .2, zb - .1, {('-x' if s < 0 else '+x'): PLW, '*': BRN}, cell=9)
    m.box((w * .22, H + 1.2, d * .2), (3.2, 2.4, 3.2), PLW)
    with m.at(0, 0, zf - 1.0): mound(m, w * .42, 3.6, 2.0, seed + 5, SOOT)
def husk(m, w, d, fl, seed, bite):
    """A burnt-out frame. `bite(x, y)` says how much of the front is missing there."""
    rng = np.random.default_rng(seed); FH = 3.2; H = fl * FH; nx = max(3, int(round(w / 4.2))); bx = w / nx; zf = -d / 2; zb = d / 2; SL = CNW.c('#8f877a'); m.aodist = 4
    if m.lod == 2: return huskfar(m, w, d, fl, seed, bite, nx, bx, zf, zb, SL)
    for f in range(fl + 1):
        y = f * FH; cut = [bite(-w / 2 + bx * (i + .5), y) for i in range(nx)]
        for i in range(nx):
            x0 = -w / 2 + bx * i; c = cut[i]
            if c >= 1 and f > 0: continue
            z0 = zf + (0 if f == 0 else d * c * .8) + (rng.uniform(-.4, .4) if c > 0 else 0); m.slab(x0, y - .22, z0, x0 + bx, y, zb, {'+y': SOOT if f < fl else CNW, '-y': BRN, '*': SL}, cell=2.6, col=f > 0)
            if c > 0 and f > 0:
                [m.tube([(x0 + q, y - .1, z0 + .2), (x0 + q + rng.uniform(-.2, .2), y - .2, z0 - .7), (x0 + q + rng.uniform(-.4, .4), y - .9 - rng.uniform(0, .8), z0 - 1.1)], .02, RSB, 4, d=0) for q in np.arange(.4, bx, .8)]
                if rng.random() < .55: m.box((x0 + bx / 2, y - 1.2, z0 - .5), (bx * .8, .2, 2.6), SL, r=(58 + rng.uniform(-10, 14), rng.uniform(-8, 8), 0), b=.03, seg=1, d=1)
    for f in range(fl):
        y = f * FH
        for i in range(nx + 1):
            x = -w / 2 + bx * i; c = max(bite(x - bx / 2 if i else x + bx / 2, y + FH), bite(x + bx / 2 if i < nx else x - bx / 2, y + FH))
            for z, lim in ((zf + .3, .02), (0, .6), (zb - .3, 2)):
                if c > lim: continue
                xx = min(max(x, -w / 2 + .3), w / 2 - .3); m.box((xx, y + FH / 2 - .1, z), (.42, FH, .42), SL, b=.02, seg=1); m.col((xx, y + FH / 2, z), (.45, FH, .45)) if f < 1 else None
        for i in range(nx):
            x0 = -w / 2 + bx * i; c = bite(x0 + bx / 2, y + FH)
            for z, s, lim in ((zf, 1, .02), (zb, -1, 2)):
                if c > lim or rng.random() < (.20 if s > 0 else .06): continue
                a = (.7, .9 if f else .1, bx - .7, 2.4); P = PLW.c('#c2b08e' if rng.random() < .6 else '#a3927a'); m.slab(x0 + .1, y, z - .12, x0 + bx - .1, y + FH - .2, z + .12, {'-z': P if s > 0 else BRN, '+z': BRN if s > 0 else P, '*': SOOT}, [a], cell=1.8); m.box((x0 + bx / 2, y + 2.62, z - s * .13), (bx - 1.0, .5 + rng.uniform(0, .5), .02), CHR, b=0, d=1); m.box((x0 + bx / 2, a[1] + y - .05, z - s * .2), (bx - 1.2, .1, .25), CON, b=.01, seg=1, d=1) if f else None
                if f and rng.random() < .4: m.box((x0 + bx / 2, y + .02, z - s * .8), (bx - .6, .16, 1.4), CON, b=.02, seg=1, d=1); m.box((x0 + bx / 2, y + .5, z - s * 1.45), (bx - .6, .9, .06), P, r=(rng.uniform(-6, 6), 0, rng.uniform(-8, 8)), b=.01, seg=1, d=1)
        for s in (-1, 1):
            c = bite(s * (w / 2 - bx / 2), y + FH); m.slab(s * w / 2 - .12, y, zf + d * min(1, c) * .8 + .2, s * w / 2 + .12, y + FH - .2, zb - .1, {('-x' if s < 0 else '+x'): PLW, '*': BRN}, [(d * (1 - min(1, c) * .8) * .55, 1.0, d * (1 - min(1, c) * .8) * .55 + 1.2, 2.3)] if rng.random() < .7 and c < .5 else (), cell=2)
        # what a flat is made of, once nobody lives in it
        for i in range(nx):
            if rng.random() < .5 and bite(-w / 2 + bx * (i + .5), y) < .4: x = -w / 2 + bx * (i + .5); m.slab(x - .06, y, rng.uniform(-1, 1), x + .06, y + rng.uniform(1.6, FH - .3), zb - .3, BRN, cell=2, d=1)
    m.box((w * .22, H + 1.2, d * .2), (3.2, 2.4, 3.2), PLW, b=.03, seg=1); parapet(m, -w / 2, 0, w / 2, zb, H, .8, .2, PLW, gap=lambda a, b, c, e: abs(b) < .01)
    with m.at(0, 0, zf - 1.0): mound(m, w * .42, 3.6, 2.0, seed + 5, SOOT)
def husk_a(m): husk(m, 21, 12, 6, 11, lambda x, y: 1.0 if y > 9 and abs(x + 2) < 5 else .55 if y > 5 and abs(x + 2) < 7.5 else 0)
def husk_b(m): husk(m, 17, 13, 8, 23, lambda x, y: 1.0 if x > 1 + (8 - y / 3.2) * 1.4 else .5 if x > -2 + (8 - y / 3.2) * 1.2 else 0)
def husk_c(m): husk(m, 26, 12, 5, 37, lambda x, y: .8 if y > 12 and x < -3 else 0)
# ---- the headquarters of the Fourteenth Glorious Division
def maptable(m):
    """Twelve divisions of tin, all of them attacking."""
    m.box((0, .80, 0), (3.2, .08, 2.1), WOD, b=.02, seg=1); [m.box((x, .38, z), (.12, .78, .12), WOD, b=.01, seg=1, d=1) for x in (-1.45, 1.45) for z in (-.92, .92)]; m.box((0, .85, 0), (3.0, .02, 1.9), Mat('flat', '#cdbf96', 0, .9, 0), b=0); m.col((0, .43, 0), (3.2, .86, 2.1)); rng = np.random.default_rng(6)
    for x, z, w, d_, c in ((-1.0, -.3, .5, 1.1, '#b7a878'), (.2, .2, .9, .7, '#bfb082'), (1.0, -.5, .7, .6, '#b0a274')): m.box((x, .862, z), (w, .004, d_), Mat('flat', c, 0, .9, 0), b=0, d=1)
    m.tube([(-1.5, .864, .2), (-.7, .864, -.1), (-.2, .864, .35), (.5, .864, .1), (1.5, .864, .45)], .012, Mat('flat', '#3d6f96', 0, .8, 0), 4, d=1); m.lathe([(.38, .863), (.41, .866), (.44, .863)], Mat('flat', '#8c1418', 0, .9, 0), (.35, 0, -.25), seg=24, d=1)
    for i in range(12): a = i / 12 * 6.283; x, z = .35 + math.cos(a) * .72, -.25 + math.sin(a) * .55; x = min(1.35, x); z = max(-.85, z); m.box((x, .885, z), (.12, .045, .07), Mat('paint', '#5d6b46', .1, .7, .6), r=(0, -math.degrees(a), 0), b=.008, seg=1, d=1); m.cyl((x, .96, z), .003, .17, STL, 'y', 5, d=1); m.box((x + .035, 1.02, z), (.07, .045, .003), Mat('fabric', '#94141a', 0, 1, 0), b=0, d=1)
    m.box((-1.1, .87, .7), (.42, .012, .30), PAPER, r=(0, 14, 0), b=0, d=1); m.cyl((-1.25, .90, -.65), .035, .09, WHT, 'y', 14, d=1); m.cyl((1.25, .872, .75), .07, .02, BAK, 'y', 14, d=1)
def tapedeck(m):
    """Answers the telephone. Always agrees."""
    m.box((0, .12, 0), (.46, .22, .40), PNT('#6d7060'), b=.02, seg=2); m.box((0, .235, -.02), (.42, .01, .33), AL, b=.004, seg=1); 
    for x in (-.105, .105): m.node('reelL' if x < 0 else 'reelR', (x, .25, .02)); m.cyl((x, .252, .02), .088, .008, AL, 'y', 26); m.cyl((x, .258, .02), .06 if x < 0 else .045, .016, Mat('flat', '#3a2415', .1, .3, 0), 'y', 22); m.cyl((x, .27, .02), .018, .02, DRK, 'y', 10, d=1); [m.box((x + math.cos(a) * .072, .262, .02 + math.sin(a) * .072), (.02, .004, .02), DRK, b=0, d=0) for a in (0, 2.09, 4.19)]; m.use('root')
    [m.box((x, .245, -.15), (.045, .02, .03), WHT if i else RED, b=.004, seg=1, d=1) for i, x in enumerate((-.14, -.08, -.02, .04))]; m.box((.15, .25, -.14), (.08, .02, .05), Mat('flat', '#e2a43a', 0, .4, 0, emis=1), b=0, d=1); m.box((0, .12, -.203), (.30, .09, .006), PAPER, b=0, d=1); m.sock('label', (0, .12, -.21), (0, 0, -1))
    m.box((.36, .06, 0), (.17, .10, .22), BAK, b=.03, seg=2); m.tube([(.36, .15, -.10), (.36, .165, 0), (.36, .15, .10)], .02, BAK, 8); [m.cyl((.36, .13, z), .03, .04, BAK, 'y', 12) for z in (-.10, .10)]; m.tube([(.27, .04, .08), (.22, .03, .16), (.20, .08, .20)], .006, BAK, 5, d=1)
def primus(m):
    """A stove, a kettle, and somebody's last tea."""
    BR = Mat('steel', '#c99a45', 1, .4, .2); m.lathe([(0, .02), (.10, .02), (.115, .06), (.10, .12), (.03, .14), (.02, .20)], BR, seg=20); [m.tube([(math.cos(a) * .10, .03, math.sin(a) * .10), (math.cos(a) * .10, .22, math.sin(a) * .10), (math.cos(a) * .03, .225, math.sin(a) * .03)], .006, STL, 5, d=1) for a in (0, 2.09, 4.19)]; m.cyl((0, .205, 0), .045, .02, Mat('flat', '#4a90ff', 0, .3, 0, emis=1), 'y', 14)
    m.lathe([(0, .23), (.095, .23), (.12, .27), (.115, .36), (.07, .42), (.03, .43), (.02, .455), (0, .46)], AL, seg=24); m.tube([(.10, .31, 0), (.17, .36, 0), (.20, .43, 0)], [.022, .016, .012], AL, 8); m.tube([(-.08, .40, 0), (-.09, .53, 0), (.05, .55, 0), (.07, .41, 0)], .009, BAK, 6)
def fieldphone(m): O = Mat('paint', '#4b5536', .05, 1, .7); m.ground = False; m.box((0, .10, 0), (.27, .20, .15), O, b=.015); m.tube([(-.12, .235, 0), (-.06, .262, 0), (.06, .262, 0), (.12, .235, 0)], .022, BAK, 8); [m.cyl((q * .12, .225, 0), .038, .05, BAK, 'y', 12) for q in (-1, 1)]; m.cyl((.15, .09, 0), .02, .05, STL, 'x', 8, d=1); m.tube([(.17, .09, 0), (.2, .09, 0), (.2, .03, 0)], .007, STL, 5, d=0); m.tube([(-.12, .2, .03), (-.17, .1, .07), (-.13, .03, .06)], .008, BAK, 5, d=1)
def kettle(m):
    """Blue enamel, one chip, and a strap. It has crossed three borders on the back of a tank."""
    B = Mat('paint', '#1f4f9e', .05, .45, .35); K = Mat('paint', '#16181c', .05, .6, .3); m.ground = False; m.smooth = 60
    m.lathe([(0, 0), (.15, 0), (.165, .03), (.16, .12), (.125, .20), (.075, .235), (.07, .24)], B, seg=26); m.lathe([(.076, .236), (.078, .248), (.05, .262), (.0, .268)], K, seg=22); m.ball((0, .285, 0), .02, K, 12); m.tube([(.14, .07, 0), (.21, .12, 0), (.245, .20, 0)], [.032, .022, .016], B, 10); m.tube([(-.09, .21, 0), (-.12, .33, 0), (0, .38, 0), (.10, .33, 0), (.085, .215, 0)], .011, K, 7); m.tube([(-.166, .06, -.02), (-.166, .06, .02), (0, .06, .168), (.166, .06, .02), (0, .06, -.168), (-.166, .06, -.02)], .007, Mat('fabric', '#5a4a30', 0, 1, 0), 5, d=1)
def teaglass(m): m.smooth = 60; m.lathe([(0, .008), (.026, .008), (.030, .02), (.024, .05), (.0285, .075), (0, .0755)], TEA, seg=20); m.lathe([(.0287, .074), (.032, .094), (.0305, .094), (.027, .076)], GLASS, seg=20); m.lathe([(0, 0), (.05, .002), (.062, .010), (.060, .012), (.0, .006)], CHINA, seg=24)
def drum(m):
    """A bass drum with an anthem in it."""
    m.lathe([(.44, -.22), (.46, -.20), (.46, .20), (.44, .22)], Mat('paint', '#8c1418', .05, .5, .3), (0, .46, 0), 'x', 34); [m.cyl((x, .46, 0), .44, .012, Mat('fabric', '#e6dcc4', 0, .9, 0), 'x', 34) for x in (-.215, .215)]; [m.lathe([(.455, -.03), (.48, -.025), (.48, .025), (.455, .03)], GLD, (x, .46, 0), 'x', 34, d=1) for x in (-.205, .205)]
    for i in range(10): a = i * .628; b = a + .314; m.tube([(-.20, .46 + math.sin(a) * .47, math.cos(a) * .47), (.20, .46 + math.sin(b) * .47, math.cos(b) * .47), (-.20, .46 + math.sin(a + .628) * .47, math.cos(a + .628) * .47)], .006, WHT, 4, d=0)
    m.sock('sign', (.223, .46, 0), (1, 0, 0)); m.col((0, .46, 0), (.44, .9, .9))
def trumpet(m):
    B = Mat('steel', '#e2b44c', 1, .35, .1); m.tube([(0, .03, .26), (0, .03, -.05), (0, .03, -.14)], [.006, .007, .010], B, 10); m.lathe([(.010, 0), (.014, .06), (.024, .11), (.058, .15), (.060, .152), (.02, .11)], B, (0, .03, -.13), 'z', 22, r=(180, 0, 0)); m.tube([(0, .03, .10), (.0, -.03, .12), (0, -.045, .0), (0, -.03, -.10), (0, .03, -.08)], .0065, B, 8, d=1); [m.cyl((0, .0, z), .010, .11, B, 'y', 10) or m.cyl((0, .065, z), .008, .02, WHT, 'y', 8, d=1) for z in (-.02, .01, .04)]; m.lathe([(.004, 0), (.011, .012), (.010, .014)], B, (0, .03, .26), 'z', 12, d=1)
def helmet(m):
    """Set down on the road by somebody who won't be needing it."""
    C = Mat('camo_ucp', None, 0, 1, .1, uv=.35); m.smooth = 70; m.ball((0, .02, 0), 1, C, 26, sc=(.128, .150, .152), half=True); m.lathe([(.126, 0), (.133, .004), (.132, .016), (.126, .018)], C, (0, .012, 0), seg=26); m.box((0, .10, -.150), (.05, .045, .03), BAK, b=.008, d=1); m.lathe([(.129, .045), (.134, .05), (.133, .07), (.128, .072)], FAB('#6b6a58'), (0, 0, 0), seg=26, d=1); m.tube([(-.11, .01, -.04), (-.07, .004, .02), (.0, .004, .06), (.08, .004, .01), (.11, .01, -.04)], .006, BAK, 5, d=1)
def stretcher(m):
    [m.cyl((x, .16, 0), .022, 2.3, WOD, 'z', 10) for x in (-.27, .27)]; m.slab(-.26, .14, -.92, .26, .16, .92, FAB('#7a7a5e'), col=False); [m.tube([(x, .15, z), (x, .02, z), (x * .7, .0, z), (x, .02, z + .04)], .012, STL, 5, d=1) for x in (-.27, .27) for z in (-.75, .75)]
def cratetable(m): crate(m); m.box((0, .92, 0), (1.3, .04, .95), FAB('#7a3b34'), b=.01, seg=1); m.box((0, .945, 0), (.9, .006, .5), FAB('#d8c9a4'), b=0, d=1)
def tarp(m):
    """A market roof made of whatever was to hand."""
    rng = np.random.default_rng(4); nx = 8; nz = 6; V = []; C = Mat('fabric', '#8f8670', 0, 1, 0, tint=1, trans=1)
    for j in range(nz + 1):
        for i in range(nx + 1): u, v = i / nx * 2 - 1, j / nz * 2 - 1; V.append((u * 2.6, 2.7 - .32 * (1 - u * u) * (1 - v * v * .5) + .10 * math.sin(i * 1.7 + j) + (.15 if v > 0 else -.1), v * 1.9))
    F = [(j * (nx + 1) + i, (j + 1) * (nx + 1) + i, (j + 1) * (nx + 1) + i + 1, j * (nx + 1) + i + 1) for j in range(nz) for i in range(nx)]; m.add(V, F, C, smooth=70); m.add([(x, y - .012, z) for x, y, z in V], [f[::-1] for f in F], C, smooth=70); [m.cyl((x, 1.36, z), .035, 2.72, WOD, 'y', 8, r=(rng.uniform(-2, 2), 0, rng.uniform(-2, 2))) or m.col((x, 1.3, z), (.08, 2.6, .08)) for x in (-2.5, 2.5) for z in (-1.8, 1.8)]
    m.box((0, .82, .2), (4.0, .06, 1.1), WOD, b=.01, seg=1); [m.box((x, .4, .2), (.07, .8, .9), WOD, b=.01, seg=1, d=1) for x in (-1.9, 0, 1.9)]; m.col((0, .42, .2), (4.0, .86, 1.1)); cs = ('#b5522a', '#5a7a3a', '#c9a23a', '#7d2f3a', '#c7b48a')
    for i in range(9): x = -1.75 + i * .44; m.box((x, .92, .2 + (.22 if i % 2 else -.22)), (.40, .14, .42), WOD.c('#a08055'), b=.01, seg=1, d=1); [m.ball((x + rng.uniform(-.13, .13), 1.0, .2 + (.22 if i % 2 else -.22) + rng.uniform(-.13, .13)), .055, Mat('paint', cs[i % 5], 0, .8, 0), 8, d=0) for _ in range(7)] if i not in (2, 5) else None
ROAD = ['highway', 'highwaycut', 'highwayramp', 'highwayfall', 'gantry', 'rampart', 'mastlamp', 'hands', 'ministry', 'husk_a', 'husk_b', 'husk_c', 'tarp']; HQ = ['maptable', 'tapedeck', 'primus', 'teaglass', 'drum', 'trumpet', 'helmet', 'stretcher', 'cratetable', 'fieldphone', 'kettle']
ALL = {n: globals()[n] for n in ROAD + HQ}
PACKS = {'capital': ROAD, 'office14': HQ}
