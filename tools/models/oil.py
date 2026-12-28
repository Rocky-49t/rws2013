"""The Khurrayq oil field: wells that burn, wells that don't, big tanks, small tanks, and tanks that were sold."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from buildings import *
import vehicles as ve
from vehicles import wheel, STL, BLK, TYRE, GRIL, RT, LAMP
from city import PNT, WIN
SOOT = Mat('rust', '#2b2521', .15, 1.2, .5); CHAR = Mat('rust', '#4a3a2e', .25, 1.1, .8); REDV = Mat('paint', '#a8271f', .05, .7, .6); GRN = Mat('paint', '#4c6a56', .05, .9, .7); PALE = Mat('paint', '#cfc8b4', .05, .85, .8); TIMB = Mat('planks', '#b48d5a', 0, 1, .4); PLYW = Mat('planks', '#c7a878', 0, 1, .3); TARP = Mat('burlap', '#7c6f49', 0, 1, .2); CRD = Mat('flat', '#d9b98a', 0, 1, 0); OILM = Mat('flat', '#060505', .0, .07, 0); BLKC = Mat('concrete', '#9a948a', 0, 1.1, .5)
RB = Mat('rust', '#7b5138', .3, 1, .9)
def handwheel(m, c, r, axis, mat=REDV, d=1):
    """A valve wheel with five spokes."""
    R = {'x': (0, 0, 90), 'y': (0, 0, 0), 'z': (90, 0, 0)}[axis]
    with m.at(*c, *R):
        m.tube([(r * math.cos(a), 0, r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, (15, 9, 7)[m.lod])[:-1]], r * .11, mat, 5, d=d, closed=True); [m.tube([(0, 0, 0), (r * math.cos(a), 0, r * math.sin(a))], r * .07, mat, 5, d=0) for a in np.linspace(0, 2 * math.pi, 6)[:-1]]; m.cyl((0, 0, 0), r * .2, r * .3, mat, 'y', 10, d=1)
def flange(m, c, r, axis='y', mat=GRN, d=1): m.cyl(c, r, .07, mat, axis, 18, d=d, b=.008); m.lod == 0 and [m.cyl((c[0] + (r * .8 * math.cos(a) if axis != 'x' else 0), c[1] + (r * .8 * math.sin(a) if axis != 'y' else 0), c[2] + (r * .8 * (math.sin(a) if axis == 'y' else math.cos(a)) if axis != 'z' else 0)), .022, .12, STL, axis, 6, d=0, b=0) for a in np.linspace(0, 2 * math.pi, 9)[:-1]]
def xtree(m):
    """A wellhead that still does what it is told."""
    m.smooth = 34; m.box((0, .12, 0), (3.4, .24, 3.4), CNW, b=.03, seg=1); m.cyl((0, .7, 0), .26, 1.0, GRN, 'y', 18); [flange(m, (0, y, 0), .36) for y in (.42, 1.0, 1.5, 2.1, 2.65)]; [m.box((0, y, 0), (.46, .40, .46), GRN, b=.05, seg=2) for y in (.72, 1.26, 1.8, 2.38)]; m.cyl((0, 2.86, 0), .13, .36, GRN, 'y', 14); m.cyl((0, 3.1, 0), .05, .16, STL, 'y', 10, d=1)
    for sx in both(m): m.cyl((.62, 1.26, 0), .12, .9, GRN, 'x', 14); flange(m, (.42, 1.26, 0), .22, 'x'); flange(m, (1.05, 1.26, 0), .22, 'x'); handwheel(m, (.70, 1.26, -.42), .22, 'z'); m.cyl((.70, 1.26, -.25), .04, .3, STL, 'z', 8, d=1)
    [handwheel(m, (0, y, -.62), .24, 'z') or m.cyl((0, y, -.4), .045, .4, STL, 'z', 8, d=1) for y in (.72, 1.8)]; m.tube([(1.1, 1.26, 0), (1.6, 1.26, 0), (1.9, .95, 0), (1.9, .30, 0), (2.2, .22, 0), (4.6, .22, 0)], .11, GRN, 12, d=2); m.cyl((.0, 2.38, .3), .10, .02, Mat('flat', '#efe9da', 0, .3, 0), 'z', 14, d=0)
    for a, b in (((-2, -2), (2, -2)), ((2, -2), (2, 2)), ((2, 2), (-2, 2)), ((-2, 2), (-2, -2))): [m.tube([(a[0], y, a[1]), (b[0], y, b[1])], .03, PNT('#c9a83a'), 6, d=1) for y in (.55, 1.05) if not (a[0] == 2 and b[0] == 2)]; m.cyl((a[0], .55, a[1]), .035, 1.1, PNT('#c9a83a'), 'y', 8, d=1)
    m.col((0, 1.4, 0), (1.0, 2.9, 1.0)); m.col((0, .5, -2), (4, 1, .08)); m.col((0, .5, 2), (4, 1, .08)); m.col((-2, .5, 0), (.08, 1, 4)); m.sock('top', (0, 3.2, 0))
def wellburn(m):
    """The same thing an hour later. The fire comes out of the middle."""
    m.smooth = 34; rng = np.random.default_rng(4); m.box((0, .06, 0), (3.6, .3, 3.6), Mat('concrete', '#3a3330', 0, 1.2, .5), r=(3, 12, -2), b=.05, seg=1); m.pipe((0, .55, 0), .30, .21, 1.1, SOOT, 'y', 18, r=(4, 0, 6)); m.pipe((.02, 1.05, .02), .42, .22, .12, CHAR, 'y', 18, r=(6, 0, 9), d=2)
    with m.at(1.9, .34, .9, 8, 40, 84): [m.box((0, y, 0), (.46, .42, .46), SOOT, b=.05, seg=1) for y in (0, .54, 1.08)]; [flange(m, (0, y, 0), .36, 'y', CHAR) for y in (-.27, .27, .81, 1.36)]; m.cyl((.6, .54, 0), .12, .8, SOOT, 'x', 12, d=1); handwheel(m, (0, .54, -.6), .24, 'z', CHAR)
    m.tube([(-.4, .2, .2), (-1.0, .9, .4), (-1.7, 1.1, .3), (-2.4, .5, .7), (-3.3, .12, .8), (-5.4, .1, 1.6)], .11, SOOT, 10, d=2); m.tube([(.3, .1, -.6), (.6, .8, -1.4), (1.2, 1.5, -2.1), (1.3, 1.1, -3.1), (1.0, .3, -3.7)], .075, CHAR, 8, d=1); m.tube([(-.6, .1, -1.1), (-1.6, .5, -1.9), (-2.2, .2, -2.8)], .05, CHAR, 7, d=1)
    for i in range(16 if m.lod == 0 else 7): a, r, s = rng.uniform(0, 6.28), rng.uniform(1.8, 4.8), rng.uniform(.12, .5); m.box((math.cos(a) * r, s * .22, math.sin(a) * r), (s * 1.5, s * .5, s), (SOOT, CHAR, Mat('concrete', '#2c2826', 0, 1.2, .4))[i % 3], r=tuple(rng.uniform(-30, 30, 3)), b=.02, seg=1, d=1)
    m.col((0, .5, 0), (1.2, 1.1, 1.2)); m.col((2.2, .4, 1.0), (1.8, .8, 1.0)); m.sock('top', (0, 1.2, 0))
def derrick(m):
    """Forty meters of ladder with a hole at the bottom."""
    m.smooth = 30; H, B, T_ = 40, 4.4, 1.1; Y0 = 5.2; W_ = PNT('#c9c3b0'); O = PNT('#b4512a'); q = lambda t: B + (T_ - B) * t
    for sx in (-1, 1):
        for sz in (-1, 1): m.tube([(sx * q(0), 0, sz * q(0)), (sx * q(0), Y0, sz * q(0))], .20, W_, 6); m.tube([(sx * q(0), Y0, sz * q(0)), (sx * q(1), Y0 + H, sz * q(1))], .13, W_ if sx * sz > 0 else O, 6)
    n = 9
    for i in range(n):
        a, b = q(i / n), q((i + 1) / n); y0, y1 = Y0 + H * i / n, Y0 + H * (i + 1) / n; M_ = O if i % 2 else W_
        for k in range(4): c, s = math.cos(k * math.pi / 2), math.sin(k * math.pi / 2); P = lambda u, r, y: (u * c + r * s, y, -u * s + r * c); m.tube([P(-b, b, y1), P(b, b, y1)], .06, M_, 5, d=2 if i % 2 else 1); m.tube([P(-a, a, y0), P(b, b, y1)], .045, M_, 4, d=1); m.tube([P(a, a, y0), P(-b, b, y1)], .045, M_, 4, d=0)
    m.slab(-6, Y0 - .3, -6, 6, Y0, 6, Mat('corrugated', '#6a655c', .3, 1, .6), cell=3); [m.box((s * 5.9, Y0 / 2 - .15, z), (.3, Y0 - .3, .3), W_, b=.02, seg=1) for s in (-1, 1) for z in (-5.8, 0, 5.8)]; [m.tube([(s * 5.9, .2, -5.8), (s * 5.9, Y0 - .4, 0), (s * 5.9, .2, 5.8)], .09, W_, 5, d=1) for s in (-1, 1)]
    m.box((3.9, Y0 + 1.4, 3.6), (3.4, 2.8, 4.2), PNT('#9aa39a'), b=.03, seg=1); m.box((2.18, Y0 + 1.6, 3.4), (.05, .9, 1.6), WIN(.2), b=0, d=1); m.box((-3.6, Y0 + .9, 2.6), (2.4, 1.8, 2.8), O, b=.06, seg=1); m.cyl((-3.6, Y0 + 1.3, .6), .8, 1.9, STL, 'x', 18); m.cyl((0, Y0 + 9, 0), .09, 18, STL, 'y', 8); m.box((0, Y0 + 18, 0), (.7, 1.5, .7), PNT('#c9a83a'), b=.08, seg=1); [m.tube([(x, Y0 + 18.7, 0), (x, Y0 + H, 0)], .02, BLK, 4, d=1) for x in (-.2, .2)]; m.box((0, Y0 + H + .3, 0), (2.6, .6, 2.6), O, b=.03, seg=1)
    [m.tube([(x, Y0 - .1, -6), (x, .2, -15)], .14, W_, 6) for x in (-1.0, 1.0)]; m.lod < 2 and [m.box((0, Y0 - .1 - (Y0 - .3) * t, -6 - 9 * t), (2.0, .07, .3), W_, b=0, d=1) for t in np.linspace(.05, .95, 12)]; [m.cyl((-.6 + i * .24, .95 + (i % 2) * .22, -19), .10, 9, STL, 'z', 8, d=1) for i in range(6)]; [m.box((0, .45, z), (2.6, .8, .2), W_, b=0, d=1) for z in (-16, -22)]
    with m.at(-6.9, 0, 3.0, 0, 0, 0): stairs(m, 0, 0, 2.6, Y0, 5.2, 1.1, STL, 0, solid=False)
    m.col((0, Y0 - .15, 0), (12, .4, 12)); [m.col((s * 5.9, Y0 / 2, z), (.4, Y0, .4)) for s in (-1, 1) for z in (-5.8, 0, 5.8)]; [m.col((sx * 4.2, Y0 / 2, sz * 4.2), (.5, Y0, .5)) for sx in (-1, 1) for sz in (-1, 1)]; m.col((3.9, Y0 + 1.4, 3.6), (3.4, 2.8, 4.2)); m.col((0, Y0 + 20, 0), (3.0, 40, 3.0)); m.col((0, 1.2, -19), (2.2, 2.4, 9)); m.sock('top', (0, Y0 + H + 1.2, 0))
def separator(m):
    """Oil goes in. Oil, gas and water come out. Nobody is watching."""
    m.smooth = 34; V = PNT('#d4cdbb', a=(0, .7, .7)); r = 1.55; L = 11
    m.lathe([(0, -L / 2 - .85), (r * .55, -L / 2 - .68), (r * .88, -L / 2 - .32), (r, -L / 2), (r, L / 2), (r * .88, L / 2 + .32), (r * .55, L / 2 + .68), (0, L / 2 + .85)], V, (0, 2.9, 0), 'x', 30); [m.lathe([(r, -.06), (r + .05, -.04), (r + .05, .04), (r, .06)], RB, (x, 2.9, 0), 'x', 30, d=1) for x in (-4.6, -1.6, 1.6, 4.6)]
    for x in (-3.4, 3.4): m.prism([(-1.35, 0), (1.35, 0), (1.35, 1.6), (.9, 1.45), (0, 1.32), (-.9, 1.45), (-1.35, 1.6)], .45, CNW, (x, 0, 0), b=.02, seg=1)
    for x, h in ((-2.2, 1.1), (2.6, .8)): m.cyl((x, 4.4 + h / 2, 0), .32, h, V, 'y', 16); flange(m, (x, 4.45 + h, 0), .45)
    m.tube([(-2.2, 5.5, 0), (-2.2, 6.1, 0), (-2.2, 6.1, 2.6), (-2.2, .4, 2.6), (-2.2, .4, 5.4)], .16, PNT('#c9a83a'), 10); m.tube([(2.6, 1.4, 0), (2.6, .7, 0), (2.6, .5, -2.4), (2.6, .5, -4.6)], .20, GRN, 10); m.tube([(-L / 2 - .8, 2.9, 0), (-L / 2 - 1.7, 2.9, 0), (-L / 2 - 1.7, .5, 0), (-L / 2 - 1.7, .4, -4.2)], .18, GRN, 10); handwheel(m, (2.6, 1.15, -2.4), .28, 'y'); m.cyl((2.6, .8, -2.4), .05, .6, STL, 'y', 8, d=1); handwheel(m, (-L / 2 - 1.7, 1.5, -.5), .28, 'z')
    m.slab(-5.0, 4.62, -1.0, 5.0, 4.70, 1.0, STL, cell=2.5, d=1); [m.tube([(-5, y, s), (5, y, s)], .025, PNT('#c9a83a'), 5, d=1) for s in (-1, 1) for y in (5.2, 5.7)]; [m.cyl((x, 5.2, s), .025, 1.0, PNT('#c9a83a'), 'y', 5, d=1) for s in (-1, 1) for x in (-5, -2.5, 0, 2.5, 5)]; [m.tube([(5.2, 0, z), (5.2, 5.6, z)], .03, PNT('#c9a83a'), 5, d=1) for z in (-.25, .25)]; [m.box((5.2, .4 + i * .4, 0), (.04, .04, .5), STL, b=0, d=0) for i in range(12)]
    m.col((0, 2.9, 0), (L + 1.4, 2.3, 2.9)); m.col((0, 2.9, 0), (L + .6, 3.0, 2.0)); [m.col((x, .8, 0), (.5, 1.6, 2.7)) for x in (-3.4, 3.4)]
def manifold(m):
    """Eight pipes and thirty-two wheels, all of them stiff."""
    m.smooth = 34
    for i in range(8):
        z = -5.25 + i * 1.5; c = (GRN, PALE, PNT('#c9a83a'), RB)[i % 4]; m.cyl((0, .85, z), .20, 15, c, 'x', 12); [m.cyl((x, .85, z), .30, .08, c, 'x', 14, d=1, b=0) for x in (-5.4, -1.2, 1.2, 5.4)]
        for x in (-3.4, 3.4): m.box((x, .95, z), (.5, .56, .5), c, b=.05, seg=1); m.cyl((x, 1.4, z), .05, .5, STL, 'y', 8, d=1); handwheel(m, (x, 1.66, z), .30, 'y')
    [m.box((x, .32, 0), (.5, .64, 12.6), CNW, b=.03, seg=1) for x in (-6.4, 0, 6.4)]; m.cyl((-7.5, .85, 0), .42, 12.8, GRN, 'z', 18); m.cyl((7.5, .85, 0), .42, 12.8, PALE, 'z', 18); [m.lathe([(0, 0), (.3, .04), (.42, .3)][::-1], GRN, (x, .85, s * 6.4), 'z', 16, d=1) if False else m.cyl((x, .85, s * 6.44), .46, .1, STL, 'z', 18, d=1) for x in (-7.5, 7.5) for s in (-1, 1)]
    m.col((0, .85, 0), (15.8, 1.3, 12.6))
def bigtank(m, burnt=False):
    """Eighty thousand barrels, or what is left of them."""
    R, H = 17, 13; T_ = Mat('rust', '#54423a', .2, 1.2, .8) if burnt else Mat('paint', '#ded8c9', 0, .85, .6, tint=1); rng = np.random.default_rng(7); n = (72, 40, 22)[m.lod]; ny = (9, 5, 3)[m.lod]; ph = rng.uniform(0, 6.28, 6)
    def P(a, t):
        if not burnt: return R, H * t
        w = t ** 2.2; k = sum(math.sin(a * f + p) / f ** .6 for f, p in zip((2, 3, 5, 7, 11, 13), ph)); low = max(0, math.cos(a - 1.1)) ** 3; return R - w * (2.6 + 1.5 * k) - low * w * 3.2, H * t * (1 - .30 * w * (.5 + .5 * math.sin(a * 2 + 1)) - .42 * low * t)
    V = []; F = []
    for j in range(ny + 1):
        for i in range(n): a = 2 * math.pi * i / n; r, y = P(a, j / ny); V.append((r * math.cos(a), y, r * math.sin(a)))
    N0 = len(V)
    for j in range(ny):
        for i in range(n): k = (i + 1) % n; F.append((j * n + i, (j + 1) * n + i, (j + 1) * n + k, j * n + k))
    if burnt:
        V += [(x * .985, y, z * .985) for x, y, z in V]
        for j in range(ny):
            for i in range(n): k = (i + 1) % n; F.append((N0 + j * n + k, N0 + (j + 1) * n + k, N0 + (j + 1) * n + i, N0 + j * n + i))
        top = ny * n; F += [(top + i, N0 + top + i, N0 + top + (i + 1) % n, top + (i + 1) % n) for i in range(n)]
        s = lambda v: np.clip((np.array(v)[:, 1] / H - .25) / .6, 0, 1)[:, None]; C = hexc('#6d4a36') * (1 - s(V)) + hexc('#1a1715') * s(V); m.add(V, F, T_, smooth=40, vc=C); m.cyl((0, .5, 0), R * .97, .2, OILM, 'y', 40, b=0); m.box((3, 2.2, -4), (14, .12, 9), CHAR, r=(14, 25, 9), b=0); m.box((-6, 1.6, 5), (9, .12, 8), CHAR, r=(-11, 60, -14), b=0, d=1)
    else:
        m.add(V, F, T_, smooth=40); m.lathe([(R + .04, H), (R * .5, H + 1.0), (0, H + 1.5)], T_, seg=n); [m.lathe([(R, y - .12), (R + .16, y - .07), (R + .16, y + .07), (R, y + .12)], T_, seg=n, d=1) for y in (3.2, 6.4, 9.6, H - .1)]
    if not burnt:
        k = 40; pts = [((R + .5) * math.cos(math.radians(3.0 * i)), .4 + i * (H - .2) / k, (R + .5) * math.sin(math.radians(3.0 * i))) for i in range(k + 1)]; [m.box(p, (1.0, .06, .5), STL, r=(0, -3.0 * i, 0), b=0, d=1) for i, p in enumerate(pts)]; m.tube([(p[0] * 1.028, p[1] + 1.05, p[2] * 1.028) for p in pts], .035, PNT('#c9a83a'), 5, d=1)
        a = np.linspace(0, 2 * math.pi, 49)[:-1]; [m.tube([((R - .3) * math.cos(t), H + y, (R - .3) * math.sin(t)) for t in a], .03, STL, 4, d=0, closed=True) for y in (.6, 1.1)]; m.sock('sign', (0, H * .6, -R - .05), (0, 0, -1))
    m.tube([(R - .3, .9, 0), (R + 2.4, .9, 0), (R + 2.4, .35, 0), (R + 7, .35, 0)], .32, SOOT if burnt else T_, 12); handwheel(m, (R + 1.4, 1.7, 0), .42, 'y', CHAR if burnt else REDV); m.cyl((R + 1.4, 1.3, 0), .06, .8, STL, 'y', 8, d=1)
    for a in range(0, 180, 30): m.col((0, H * (.40 if burnt else .5), 0), (R * 2 * .966, H * (.8 if burnt else 1), R * .52), (0, a, 0))
def pool(m, seed, R):
    """Crude, up to the ankle."""
    rng = np.random.default_rng(seed); ph = rng.uniform(0, 6.28, 5); n = (56, 32, 18)[m.lod]; V = [(0, .035, 0)]; 
    for k, y in ((.5, .035), (1, .03)): V += [(R * k * (1 + .5 * (k > .6) * sum(math.sin(a * f + p) / f for f, p in zip((2, 3, 4, 6, 9), ph)) * .55) * math.cos(a), y, R * k * (1 + .5 * (k > .6) * sum(math.sin(a * f + p) / f for f, p in zip((2, 3, 4, 6, 9), ph)) * .55) * math.sin(a) * .74) for a in np.linspace(0, 2 * math.pi, n + 1)[:-1]]
    F = [(0, 1 + (i + 1) % n, 1 + i) for i in range(n)] + [(1 + i, 1 + (i + 1) % n, 1 + n + (i + 1) % n, 1 + n + i) for i in range(n)]; m.add(V, F, OILM, smooth=80, vn=np.tile([0, 1., 0], (len(V), 1)))
def stripped(m):
    """A Rucky-1 on concrete blocks. The tracks, the wheels, the engine and the gun have found new homes."""
    n = m.name; ve.rucky1(m); drop = {i for i, q in enumerate(m.nodes) if q['n'][0] == 'w' or q['n'] in ('gun', 'mg')}; keep = []
    for V, F, mat, node, *r in m.parts:
        if node in drop or mat.flags & 24: continue
        keep.append((V + np.array([0, .28, 0]), F, mat, 0, *r))
    m.parts = keep; m.nodes = [dict(n='root', p=-1, t=[0, 0, 0])]; m.cur = 0; m.sockets = {}; m.cols = []; m.name = n
    for sx in both(m):
        for z in (-2.3, -.1, 2.1): m.box((1.0, .16, z), (.5, .32, .9), BLKC, r=(0, 4 * z, 0), b=.02, seg=1); m.box((1.0, .48, z), (.44, .32, .8), BLKC, r=(0, -7 * z, 0), b=.02, seg=1); m.lod < 2 and [m.box((1.0 + s * .1, .65, z), (.02, .02, .5), GRIL, b=0, d=0) for s in (-1, 1)]
    m.box((0, 1.60, -1.35), (.66, .42, .05), GRIL, b=0); m.box((0, 1.48, 2.55), (1.7, .05, .9), GRIL, b=0); m.box((1.75, 1.05, 2.9), (1.9, .06, .95), RT, r=(8, 12, -68), b=.01, seg=1); m.box((-2.3, .28, 1.6), (.9, .55, .6), Mat('fabric', '#9a4a2a', 0, 1, .3), r=(0, 22, 0), b=.02, d=1); m.cyl((-2.2, .06, -.4), .5, .1, Mat('flat', '#0a0808', 0, .1, 0), 'y', 18, d=1)
    m.col((0, 1.15, 0), (3.3, 1.2, 6.6)); m.col((0, 1.9, 0), (2.3, .8, 2.4))
def mocktank(m):
    """Timber, tarpaulin and a drainpipe. Weighs less than its paperwork."""
    m.smooth = 30; f = lambda a, b, r=.055, d=2: m.tube([a, b], r, TIMB, 5, d=d)
    for s in (-1, 1): f((s * 1.6, .9, -3.2), (s * 1.6, .9, 3.1)); f((s * 1.6, .1, -2.7), (s * 1.6, .1, 2.6)); [f((s * 1.6, 0, z), (s * 1.6, 1.25, z), .05, 1) for z in (-2.6, -1.3, 0, 1.3, 2.6)]; [f((s * 1.6, .1, z), (s * 1.6, .9, z + 1.3), .035, 1) for z in (-2.6, 0)]; [m.cyl((s * 1.5, .46, z), .46, .22, Mat('paint', '#4e4a3c', .1, 1, .8), 'x', 20, b=.02) for z in (-2.3, -1.2, -.1, 1.0, 2.1)]
    [f((-1.6, y, z), (1.6, y, z), .05, 1) for y, z in ((.9, -3.2), (1.25, -2.2), (1.25, 0), (1.25, 2.6), (.9, 3.1))]; m.poly([(-1.75, 1.0, -3.25), (1.75, 1.0, -3.25), (1.7, 1.30, -2.0), (-1.7, 1.30, -2.0), (1.7, 1.29, .4), (-1.7, 1.33, .4)], [(0, 1, 2, 3), (3, 2, 4, 5)], TARP); m.poly([(-1.78, .55, -3.0), (-1.7, 1.32, -2.0), (-1.7, 1.33, .4), (-1.82, .5, .7)], [(0, 1, 2, 3), (3, 2, 1, 0)], TARP); m.poly([(1.7, 1.29, .4), (1.7, 1.3, -2.0), (1.86, .42, -1.9), (1.84, .62, .1)], [(0, 1, 2, 3), (3, 2, 1, 0)], TARP, d=1)
    a = np.linspace(0, 2 * math.pi, 11)[:-1]; [f((1.15 * math.cos(t), 1.3, -.1 + 1.15 * math.sin(t)), (.85 * math.cos(t), 2.0, -.1 + .85 * math.sin(t)), .035, 1) for t in a]; m.tube([(.85 * math.cos(t), 2.0, -.1 + .85 * math.sin(t)) for t in a], .04, TIMB, 5, d=1, closed=True); m.poly([(1.2 * math.cos(t), 1.34, -.1 + 1.2 * math.sin(t)) for t in a[3:]] + [(.88 * math.cos(t), 2.03, -.1 + .88 * math.sin(t)) for t in a[3:]] + [(0, 2.1, -.1)], [(i, i + 1, i + 8, i + 7) for i in range(6)] + [(i + 1, i, i + 7, i + 8) for i in range(6)] + [(i + 7, i + 8, 14) for i in range(6)], TARP); m.pipe((0, 1.72, -3.3), .11, .085, 4.4, Mat('polymer', '#7c7a72', 0, .8, .4), 'z', 12, r=(-3, 0, 0)); m.pipe((0, 1.80, -4.3), .125, .10, .16, Mat('polymer', '#8c8a82', 0, .8, .4), 'z', 12, d=1); m.lathe([(.10, 0), (.13, .25), (.13, .28), (.09, .28)], Mat('polymer', '#2f5f8a', 0, .5, .2), (.5, 1.98, .3), 'y', 14, d=1)
    m.col((0, .75, 0), (3.4, 1.3, 6.3)); m.col((0, 1.7, -.1), (2.2, .8, 2.2))
def taxitank(m):
    """It has a turret, a gun and a meter."""
    A = Mat('paint', '#e2b53a', .05, .6, .6); m.smooth = 34; m.prism([(-2.2, .45), (-2.24, .78), (-2.05, .90), (-.95, .98), (1.55, .98), (2.18, .92), (2.24, .5), (1.8, .36), (-1.8, .36)], 1.72, A, b=.06, seg=2); m.prism([(-1.0, .96), (-.32, 1.42), (.95, 1.42), (1.62, .96)], 1.48, ve.GLS, b=.05, seg=2); m.prism([(-.36, 1.38), (-.30, 1.46), (.92, 1.46), (1.0, 1.38)], 1.36, A, b=.03)
    for i, z in enumerate((-1.38, 1.35)):
        for s, sx in (('L', -1), ('R', 1)): wheel(m, f'w{s}{i}', sx * .76, .32, z, .32, .22, STL, lug=False)
    P = Mat('planks', '#8d7a4c', 0, 1, .6)
    for sx in both(m):
        m.box((1.22, .62, .05), (.05, .86, 5.3), P, r=(0, 0, -3), b=.004, seg=1); [m.cyl((1.27, .46, -2.0 + i * .98), .36, .03, Mat('paint', '#2f2c24', 0, 1, .5), 'x', 20, d=1, b=0) or m.cyl((1.29, .46, -2.0 + i * .98), .11, .03, Mat('paint', '#8d7a4c', 0, 1, .5), 'x', 12, d=1, b=0) for i in range(5)]; m.box((.62, .72, -2.26), (.38, .14, .05), LAMP, b=.03, d=1); m.tube([(.8, .9, -1.8), (1.2, .9, -1.8)], .025, TIMB, 5, d=1); m.tube([(.8, .9, 1.8), (1.2, .9, 1.8)], .025, TIMB, 5, d=1)
    m.box((0, .92, -2.3), (2.4, .04, .9), P, r=(24, 0, 0), b=.004, seg=1); m.box((0, 1.05, 2.0), (2.4, .04, 1.1), P, b=.004, seg=1); m.box((0, 1.62, -.75), (.5, .16, .18), Mat('flat', '#f5e9a8', 0, .4, 0, emis=1), b=.02, d=1) if False else None; m.sock('driver', (-.38, 1.55, -.05))
    m.node('turret', (0, 1.50, .3)); m.lathe([(.98, 0), (.92, .30), (.62, .48), (0, .52)], P, (0, 1.50, .3), seg=14); m.lathe([(.12, 0), (.12, .1), (0, .1)], Mat('polymer', '#b03a2a', 0, .6, .3), (.35, 1.98, .4), seg=12, d=1); m.node('gun', (0, .24, -.85), 'turret')
    with m.at(0, 1.74, -.55): m.pipe((0, 0, -1.3), .085, .065, 2.7, Mat('polymer', '#7c7a72', 0, .8, .4), 'z', 12); m.cyl((0, 0, -2.62), .10, .12, Mat('polymer', '#7c7a72', 0, .8, .4), 'z', 12, d=1)
    m.sock('muzzle', (0, 1.74, -3.2)); m.use('root'); m.col((0, .75, 0), (2.4, .9, 5.0)); m.col((0, 1.5, .3), (1.8, .8, 1.9))
def pricetag(m):
    """One owner. Low mileage."""
    m.box((0, 0, 0), (.95, .62, .02), Mat('flat', '#f2e6c4', 0, .9, 0), b=.004, seg=1); m.cyl((-.40, .22, -.012), .035, .01, GRIL, 'z', 10, d=1); m.tube([(-.40, .22, 0), (-.42, .55, .06), (-.30, .85, .10)], .008, Mat('burlap', '#c9b48a', 0, 1, 0), 4, d=1); m.sock('sign', (0, 0, -.015), (0, 0, -1))
def pennants(m):
    """Twenty-four little flags, for occasions such as a discount."""
    for x in (-10, 10): m.cyl((x, 2.6, 0), .05, 5.2, STL, 'y', 8)
    y = lambda x: 4.95 - .95 * (1 - (x / 10) ** 2); X = np.linspace(-10, 10, 15); m.tube([(x, y(x), 0) for x in X], .012, BLK, 4, d=1)
    for i in range(24):
        x = -9.6 + i * .834; c = ('#c22a22', '#e6b83c', '#ece6d8', '#2f6f8a')[i % 4]; w = .24; z = .07 * math.sin(i * 1.9); T_ = Mat('fabric', c, 0, .8, 0); V = [(x - w, y(x - w) - .01, 0), (x + w, y(x + w) - .01, 0), (x, y(x) - .62, z)]; m.add(V, [(0, 1, 2)], T_, smooth=20); m.add(np.array(V), [(2, 1, 0)], T_, smooth=20)
    [m.col((x, 2.6, 0), (.12, 5.2, .12)) for x in (-10, 10)]
def caravan(m):
    """Colonel Qash's office. The step is an ammunition box."""
    m.smooth = 34; W_ = PNT('#e6dfcc'); TQ_ = PNT('#3f8a86'); m.prism([(-2.9, .55), (-3.0, 1.5), (-2.75, 2.5), (-2.3, 2.75), (2.5, 2.75), (2.9, 2.4), (3.0, 1.3), (2.8, .55)], 2.2, W_, (0, 0, 0), b=.05, seg=2); [m.box((s * 1.115, 1.12, 0), (.02, .34, 5.7), TQ_, b=0, d=1) for s in (-1, 1)]; m.box((-1.12, 1.8, -1.6), (.03, .7, 1.3), WIN(.05), b=.02, d=1); m.box((-1.12, 1.55, .5), (.04, 1.8, .8), TQ_, b=.02, d=1); m.box((-1.15, 1.9, .5), (.03, .5, .5), WIN(.1), b=.01, d=1); m.box((-1.12, 1.8, 1.9), (.03, .7, 1.0), WIN(.02), b=.02, d=1); m.box((-1.5, .22, .5), (.6, .4, .9), Mat('planks', '#5b6a3c', 0, 1, .6), b=.02, seg=1)
    for z in (-.4, .4): [m.cyl((s * 1.0, .36, z), .36, .2, TYRE, 'x', 20) for s in (-1, 1)]
    m.tube([(0, .6, -2.9), (0, .5, -4.2)], .06, STL, 8); m.cyl((0, .28, -4.0), .05, .56, STL, 'y', 8, d=1); AW = [Mat('fabric', c, 0, 1, .1) for c in ('#c23b30', '#ece6d8')]
    for i in range(8): z0 = -2.4 + i * .6; V = [(-1.12, 2.55, z0), (-1.12, 2.55, z0 + .6), (-2.9, 2.1, z0 + .6), (-2.9, 2.1, z0), (-2.9, 1.9, z0), (-2.9, 1.9, z0 + .6)]; m.add(V, [(0, 1, 2, 3), (3, 2, 5, 4)], AW[i % 2], smooth=20); m.add(np.array(V) - (0, .01, 0), [(3, 2, 1, 0), (4, 5, 2, 3)], AW[i % 2], smooth=20)
    [m.cyl((-2.85, 1.02, z), .03, 2.05, STL, 'y', 6, d=1) for z in (-2.35, 2.35)]; m.col((0, 1.6, 0), (2.2, 2.3, 6.0)); m.sock('sign', (0, 3.0, 0), (-1, 0, 0))
def rail(m):
    """Pipe rack, six lines high enough to drive under."""
    for z in (-6, 6): [m.box((x, 3.1, z), (.35, 6.2, .35), PALE, b=.03, seg=1) or m.col((x, 3.1, z), (.4, 6.2, .4)) for x in (-6.2, 6.2)]; m.box((0, 6.35, z), (13.2, .5, .4), PALE, b=.03, seg=1); m.box((0, 7.7, z), (13.2, .4, .4), PALE, b=.03, seg=1); [m.box((x, 7.0, z), (.3, 1.2, .3), PALE, b=.02, seg=1, d=1) for x in (-6.2, 6.2)]
    for i, x in enumerate(np.linspace(-5, 5, 6)): m.cyl((x, 6.6 + .26, 0), .26, 12, (GRN, PALE, RB, PNT('#c9a83a'))[i % 4], 'z', 14); (i % 2 == 0) and m.cyl((x + .8, 7.9 + .22, 0), .20, 12, (RB, GRN, PALE)[i // 2 % 3], 'z', 12, d=2)
    m.col((0, 7.0, 0), (13.2, 1.8, 12))
ALL = {'xtree': xtree, 'wellburn': wellburn, 'derrick': derrick, 'separator': separator, 'manifold': manifold, 'bigtank': bigtank, 'bigtankb': lambda m: bigtank(m, True), 'pool_a': lambda m: pool(m, 3, 15), 'pool_b': lambda m: pool(m, 11, 26), 'stripped': stripped, 'mocktank': mocktank, 'taxitank': taxitank, 'pricetag': pricetag, 'pennants': pennants, 'caravan': caravan, 'piperack': rail}
PACKS = {'oil': [k for k in ALL if k != 'taxitank'], 'taxitank': ['taxitank']}
