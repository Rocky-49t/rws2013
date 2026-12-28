"""July 1, 2013: Victory Base, sixty-seven thousand silos, six of them real."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from buildings import *
from palace import GRY, GRF, CNW, CON, STL, DRK, CAB, CBR, GOL, OLV, BAK, WHT, RED, FAB, PNT, TIL, wheelh
BLK = Mat('flat', '#141516', 0, .6, 0); OAK = Mat('planks', '#7a5230', 0, .7, .1); PLY = Mat('planks', '#b08a58', 0, .85, .05); YEL = PNT('#c9a227', a=(0, .9, .6)); LID = PNT('#5f6b52', a=(.05, .85, .55)); LIDF = PNT('#68735b', a=(0, .9, .35)); SOOT = Mat('concrete', '#3a3632', 0, 1, .5); ASH = Mat('concrete', '#1d1b1a', 0, 1, .2); BED = Mat('concrete', '#a39a8a', 0, 1, .3); CRM = PNT('#e7dcc0', a=(0, .8, .1))
H = 3.3
# ---- up there
def silolid(m):
    """One of sixty-seven thousand. The concrete is an inch thick and the steel is plywood."""
    if m.lod == 2: m.cyl((0, .17, 0), 3.1, .34, BED, 'y', 9, b=0); m.cyl((0, .36, 0), 2.62, .06, LIDF, 'y', 9, b=0); m.col((0, .19, 0), (4.8, .38, 4.8)); return
    n = 30 if m.lod == 0 else 16
    m.lathe([(2.66, .0), (3.34, .0), (3.16, .34), (2.70, .36), (2.66, .30)], BED, seg=n, smooth=30); m.lathe([(0, .40), (1.9, .40), (2.60, .37), (2.66, .28)], LIDF, seg=n, smooth=30)
    if m.lod == 0:
        for i in range(16): a = i * 22.5; t = math.radians(a); m.box((math.cos(t) * 2.93, .355, math.sin(t) * 2.93), (.34, .012, .52), YEL if i % 2 == 0 else BLK, r=(0, -a, 0), b=0, d=1)
    [m.box((s * .95, .47, 2.78), (.5, .26, .62), LID, b=.02, seg=1, d=1) for s in (-1, 1)]; m.cyl((0, .55, 2.95), .07, 2.7, STL, 'x', 10, d=1); m.tube([(-.4, .40, -2.1), (-.4, .52, -2.1), (.4, .52, -2.1), (.4, .40, -2.1)], .022, STL, 6, d=0)
    m.col((0, .19, 0), (4.8, .38, 4.8))
def lidfar(m): m.ground = False; m.cyl((0, .2, 0), 3.0, .4, LIDF, 'y', 7, b=0, cap=True)
def lidply(m):
    """The lid of number seven, on its own: turn it over and the wood begins."""
    m.ground = False; n = 28 if m.lod < 2 else 12; m.cyl((0, .02, 0), 2.62, .035, LIDF, 'y', n, b=0); m.cyl((0, -.006, 0), 2.60, .018, PLY, 'y', n, b=0)
    for z in (-1.5, -.5, .5, 1.5): L = 2 * math.sqrt(2.5 ** 2 - z * z); m.box((0, -.055, z), (L, .08, .10), OAK, b=.004, seg=1)
    for x in (-1.2, 1.2): m.box((x, -.11, 0), (.10, .05, 4.2), OAK, b=.004, seg=1, d=1)
    m.lathe([(2.60, -.09), (2.68, -.09), (2.68, .04), (2.60, .045)], LID, seg=n)
def lidring(m):
    """What is under it."""
    n = 28 if m.lod < 2 else 12; m.lathe([(2.66, .0), (3.34, .0), (3.16, .34), (2.70, .36), (2.66, .02)], BED, seg=n, smooth=30); m.cyl((0, .03, 0), 2.7, .06, Mat('sand', '#c9a373', 0, 1, 0), 'y', n, b=0); m.ball((.5, .0, .3), .62, Mat('sand', '#c2996a', 0, 1, 0), 14, sc=(1.4, .32, 1)); m.box((-.9, .09, -.6), (.34, .03, .24), OAK, r=(0, 24, 0), b=.004, seg=1, d=1); m.cyl((-.5, .12, -.9), .055, .13, STL, 'y', 12, d=1)
    for i in range(8): a = math.radians(i * 45 + 22); m.col((math.cos(a) * 2.95, .17, math.sin(a) * 2.95), (.5, .34, 2.3), r=(0, -(i * 45 + 22), 0))
def silohatch(m):
    """A real one, after use."""
    n = 32 if m.lod < 2 else 12; m.lathe([(4.6, .0), (6.4, .0), (6.1, .75), (4.9, .80), (4.6, .70), (4.6, .0)], CNW, seg=n, smooth=30); m.lathe([(4.62, .72), (4.62, -.02), (4.2, -.02), (4.2, -.03)], ASH, seg=n); m.cyl((0, .02, 0), 4.6, .03, Mat('flat', '#050505', 0, 1, 0), 'y', n, b=0)
    for i in range(12): a = i * 30; t = math.radians(a); m.box((math.cos(t) * 5.5, .79, math.sin(t) * 5.5), (.9, .02, .7), YEL if i % 2 == 0 else BLK, r=(0, -a, 0), b=0, d=1)
    with m.at(0, .85, 5.6, rx=-104):
        m.cyl((0, .0, -4.9), 5.0, .7, LID, 'y', n, b=.05); m.cyl((0, -.40, -4.9), 4.4, .12, ASH, 'y', n, b=0); [m.box((x, .40, -4.9), (.3, .16, 8.6), LID, b=.02, seg=1, d=1) for x in (-2.4, 0, 2.4)]
    for s in (-1, 1): m.box((s * 2.2, .8, 6.3), (.7, 1.6, 1.3), OLV, b=.03, seg=1); m.cyl((s * 2.2, 1.7, 5.4), .13, 2.4, STL, 'z', 12, r=(-36, 0, 0), d=1)
    for i in range(12): a = i * 30; t = math.radians(a); m.col((math.cos(t) * 5.5, .4, math.sin(t) * 5.5), (1.9, .8, 3.1), r=(0, -a, 0))
    m.col((0, 5.6, 7.0), (9.4, 10, 1.6), r=(-14, 0, 0)); m.col((0, -.1, 0), (9, .3, 9))
def numpost(m): [m.box((s * .85, 1.5, 0), (.10, 3.0, .10), OAK, b=.004, seg=1) for s in (-1, 1)]; m.box((0, 2.45, -.02), (2.3, 1.1, .05), CRM, b=.006, seg=1); m.box((0, 2.45, .02), (2.2, 1.0, .03), OAK, b=0, d=1); [m.col((s * .85, 1.5, 0), (.12, 3.0, .12)) for s in (-1, 1)]
def headhouse(m):
    """The way down: a concrete box with doors for something much bigger than people."""
    G = Mat('concrete', '#8f8a7e', 0, 1, .35)
    if m.lod == 2: m.box((0, 2.3, 0), (11, 4.6, 9), G, b=0); return
    wx(m, -5.5, 5.5, -4.3, 0, 4.4, .5, G, G, [(1.9, 0, 9.1, 3.7)]) if False else wx(m, -5.5, 5.5, -4.3, 0, 4.4, .5, G, G, [(-3.4, 0, 3.4, 3.6)]); wx(m, -5.5, 5.5, 4.3, 0, 4.4, .5, G, G, (), True); wz(m, -4.1, 4.1, -5.3, 0, 4.4, .5, G, G); wz(m, -4.1, 4.1, 5.3, 0, 4.4, .5, G, G, (), True); m.slab(-6, 4.3, -5, 6, 4.8, 5, {'*': G}); m.slab(-5.2, -.1, -4.6, 5.2, .03, 4.2, GRF, faces=('+y',))
    [m.box((s * 3.6, 1.8, -4.35), (.3, 3.7, .7), YEL, b=.02, seg=1) for s in (-1, 1)]; m.box((0, 3.75, -4.35), (7.5, .3, .7), YEL, b=.02, seg=1); [m.box((s * 4.4, 1.7, -4.66), (1.9, 3.3, .12), OLV, b=.02, seg=1) for s in (-1, 1)]; [m.box((s * 4.4, y, -4.74), (1.7, .10, .05), OLV, b=0, d=1) for s in (-1, 1) for y in (.5, 1.7, 2.9)]
    # the platform with its rails
    m.box((0, .06, .3), (6.4, .10, 7.0), Mat('steel', '#6d6f6c', .6, .6, .5), b=.01, seg=1); [m.tube([(s * 3.1, .1, -2.8), (s * 3.1, 1.05, -2.8), (s * 3.1, 1.05, 3.6), (s * 3.1, .1, 3.6)], .03, YEL, 8, d=1) for s in (-1, 1)]; [m.cyl((s * 4.4, 2.3, 3.6), .10, 4.4, RED, 'y', 10, d=1) for s in (-1, 1)]; [m.cyl((x, 5.6, z), .22, 1.8, CNW, 'y', 12) for x, z in ((-3.6, 2.2), (3.9, 1.0))]; m.cyl((3.9, 6.6, 1.0), .34, .12, STL, 'y', 14, d=1); m.cyl((-3.6, 6.6, 2.2), .34, .12, STL, 'y', 14, d=1)
def paintpots(m):
    """Olive for the lids, yellow for the numbers, and a brush that has seen six thousand sevens."""
    C = [('#5f6b52', 0, 0), ('#c9a227', .34, .10), ('#c9a227', -.30, .18), ('#efe4c6', .12, -.32)]
    for i, (c, x, z) in enumerate(C): m.cyl((x, .13, z), .13, .26, STL, 'y', 18, b=.004); m.cyl((x, .245, z), .118, .012, Mat('flat', c, 0, .25, 0), 'y', 18, d=1); m.tube([(x - .13, .22, z), (x - .10, .36, z + .06), (x + .10, .36, z + .06), (x + .13, .22, z)], .005, STL, 5, d=1); m.box((x + .06, .15, z - .128), (.07, .20, .01), Mat('flat', c, 0, .4, 0), b=0, d=1)
    m.box((.10, .36, .12), (.02, .30, .035), OAK, r=(28, 0, 24), b=.004, d=1); m.box((-.55, .012, -.1), (.42, .008, .62), Mat('steel', '#b9b7ae', .4, .5, .2), r=(0, 18, 0), b=0); m.col((0, .13, 0), (.8, .26, .7))
def trestle(m):
    """A painter's ladder with a plank."""
    for s in (-1, 1):
        for t in (-1, 1): m.box((s * .9, .62, t * .26), (.06, 1.36, .05), OAK, r=(t * 20, 0, 0), b=.004, seg=1)
        for y in (.3, .62, .94): m.box((s * .9, y, 0), (.05, .05, .56 - y * .3), OAK, b=0, d=1)
    m.box((0, 1.27, 0), (2.5, .05, .34), PLY, b=.004, seg=1); m.col((0, 1.27, 0), (2.5, .08, .36))
def medalcrate(m):
    """Five thousand to the crate. They were cheaper by the ton."""
    m.box((0, .03, 0), (1.10, .06, .74), OAK, b=.004, seg=1); [m.box((0, .25, s * .36), (1.10, .42, .03), OAK, b=.004, seg=1) for s in (-1, 1)]; [m.box((s * .54, .25, 0), (.03, .42, .74), OAK, b=.004, seg=1) for s in (-1, 1)]; m.box((0, .36, 0), (1.04, .10, .68), GOL, b=.03, seg=2); m.col((0, .24, 0), (1.12, .48, .76)); rng = np.random.default_rng(7)
    for i in range(46 if m.lod == 0 else 16): x, z = rng.uniform(-.48, .48), rng.uniform(-.30, .30); m.cyl((x, .425 + rng.uniform(0, .05), z), .042, .008, GOL, 'y', 8, r=(rng.uniform(-40, 40), rng.uniform(0, 360), rng.uniform(-40, 40)), b=0, d=2 if m.lod else 1); (i % 4 == 0) and m.box((x + .03, .43, z), (.035, .004, .10), RED, r=(rng.uniform(-20, 20), rng.uniform(0, 360), 0), b=0, d=0)
def medalstar(m):
    """Order of the Eternal Arrival, first class. There is no second class."""
    m.ground = False; pts = [(math.cos(math.radians(90 + i * 36)) * (.034 if i % 2 == 0 else .015), math.sin(math.radians(90 + i * 36)) * (.034 if i % 2 == 0 else .015)) for i in range(10)]; m.prism(pts, .006, GOL, (0, 0, 0), axis='z', b=.001); m.cyl((0, 0, -.004), .011, .004, RED, 'z', 16); m.box((0, .055, 0), (.034, .05, .003), RED, b=0); m.box((0, .055, -.002), (.010, .05, .003), GOL, b=0)
def medalheap(m):
    """Sixty-seven thousand of them, less sixteen."""
    rng = np.random.default_rng(3); m.ground = False
    m.lathe([(0, .52), (.35, .47), (.9, .30), (1.5, .13), (2.1, .03), (2.4, 0)], Mat('steel', '#c99a35', .9, .5, .2), seg=18 if m.lod < 2 else 9, sc=None) if False else m.lathe([(0, .52), (.35, .47), (.9, .30), (1.5, .13), (2.1, .03), (2.4, 0)], Mat('steel', '#c99a35', .9, .5, .2), seg=18 if m.lod < 2 else 9)
    for i in range((210, 60, 0)[m.lod]): a, r = rng.uniform(0, 6.28), 2.6 * math.sqrt(rng.uniform(0, 1)); y = max(.01, np.interp(r, [0, .35, .9, 1.5, 2.1, 2.6], [.52, .47, .30, .13, .03, .0])); m.cyl((math.cos(a) * r, y + .015, math.sin(a) * r), .055, .010, GOL, 'y', 6, r=(rng.uniform(-50, 50), 0, rng.uniform(-50, 50)), b=0); (i % 5 == 0) and m.box((math.cos(a) * r, y + .02, math.sin(a) * r), (.04, .005, .11), RED, r=(rng.uniform(-30, 30), rng.uniform(0, 360), 0), b=0, d=1)
def cruise(m):
    """An answer. Nose along -Z."""
    m.ground = False; W = PNT('#c9ccd0', a=(0, .5, .1)); m.lathe([(0, 0), (.12, .06), (.21, .22), (.26, .5), (.26, 4.6), (.22, 5.1), (.13, 5.4), (0, 5.42)], W, (0, 0, -2.7), axis='z', seg=20); m.box((0, .02, .2), (2.7, .035, .42), W, b=.006, seg=1); [m.box((0, 0, 2.35), (.95 if k else .03, .03 if k else .95, .32), W, b=.004, seg=1) for k in (0, 1)]; m.box((0, -.30, 1.1), (.26, .14, .8), W, b=.03, d=1); m.cyl((0, 0, 2.74), .10, .05, Mat('flat', '#ffb060', 0, .4, 0, emis=1), 'z', 14)
def lancer(m):
    """A very large airplane, seen from the worst place to see one. Nose along -Z."""
    m.ground = False; G = PNT('#3d4247', a=(.05, .7, .2)); m.lathe([(0, 0), (.6, 1.2), (1.25, 4), (1.45, 9), (1.5, 26), (1.2, 34), (.5, 42), (0, 44)], G, (0, 0, -22), axis='z', seg=16)
    for s in (1, -1): m.prism([(s * 1.0, -6), (s * 3.6, 1.5), (s * 20.8, 7.4), (s * 21.0, 9.2), (s * 3.8, 8.2), (s * 1.0, 11)][::s], .55, G, (0, .15, 0), axis='y', b=.04, seg=1); m.prism([(s * .3, 14), (s * 6.9, 18.6), (s * 6.9, 20.2), (s * .3, 19)][::s], .3, G, (0, 3.4, 0), axis='y', b=.02, seg=1); [m.box((s * (2.6 + k * 1.5), -.95, 7.2), (1.3, 1.3, 6.2), G, b=.12, seg=1) for k in (0, 1)]; [m.cyl((s * (2.6 + k * 1.5), -.95, 10.5), .5, .5, Mat('flat', '#ff9040', 0, .4, 0, emis=1), 'z', 12) for k in (0, 1)]
    m.prism([(11, 0), (18.4, 0), (20.6, 7.2), (17.8, 7.2)], .4, G, (0, 1.0, 0), axis='x', b=.02, seg=1)
def ledger(m): m.box((0, .06, 0), (.42, .12, .56), Mat('fabric', '#5a1f18', 0, .7, .2), b=.01); m.box((.012, .06, 0), (.41, .095, .53), Mat('flat', '#e8dfc6', 0, .95, 0), b=0); [m.box((s * .185, .122, t * .25), (.05, .006, .06), GOL, b=.001, d=1) for s in (-1, 1) for t in (-1, 1)]
def ledgeropen(m): m.ground = False; m.box((0, .012, 0), (.86, .022, .58), Mat('fabric', '#5a1f18', 0, .7, .2), b=.004); [m.box((s * .205, .045, 0), (.40, .05, .54), Mat('flat', '#efe6cd', 0, .95, 0), taper=(1, 1), r=(0, 0, s * 3), b=.006, seg=1) for s in (-1, 1)]; [m.box((s * .205, .072, -.23 + i * .035), (.33, .0015, .006), Mat('flat', '#4a4a66', 0, 1, 0), r=(0, 0, s * 3), b=0, d=0) for s in (-1, 1) for i in range(14)]; m.tube([(.0, .07, -.27), (.01, .075, 0), (.0, .07, .31)], .004, RED, 5, d=1)
# ---- down there
def console(m):
    """A desk with an opinion about the end of the world."""
    m.box((0, .40, .16), (2.2, .80, .60), OLV, b=.02, seg=1); m.box((0, .86, -.02), (2.2, .10, .86), OLV, r=(12, 0, 0), b=.02, seg=1); m.box((0, 1.10, .34), (2.2, .52, .16), OLV, r=(-14, 0, 0), b=.02, seg=1); m.col((0, .5, .12), (2.2, 1.0, .8))
    for i in range(18): m.cyl((-.95 + (i % 9) * .236, .935 - (i // 9) * .034, -.24 + (i // 9) * .16), .022, .016, [RED, YEL, WHT, GOL][i * 7 % 4], 'y', 10, r=(12, 0, 0), d=1)
    for i in range(3): m.cyl((-.7 + i * .7, 1.12, .245), .13, .03, WHT, 'z', 20, r=(-14, 0, 0), d=1); m.box((-.7 + i * .7 + .03, 1.14, .225), (.01, .10, .006), BLK, r=(0, 0, 30 - i * 40), b=0, d=0)
    m.box((.0, .955, -.10), (.22, .03, .16), YEL, r=(12, 0, 0), b=.004, d=1); m.cyl((0, .99, -.105), .05, .05, RED, 'y', 18, r=(12, 0, 0), d=1)
def launchtable(m):
    """It has gone up once. Something was standing on it at the time."""
    S_ = Mat('steel', '#5b5653', .6, .8, .8); n = 32 if m.lod < 2 else 14; m.pipe((0, .30, 0), 5.0, 4.5, .30, S_, 'y', n); m.cyl((0, .40, 0), 4.6, .07, Mat('steel', '#4a4745', .6, .8, .9), 'y', n, b=0); m.cyl((0, .445, 0), 1.5, .03, ASH, 'y', n, b=0); [m.box((0, .28, 0), (9.0, .2, .3), S_, r=(0, a, 0), b=.01, seg=1) for a in (0, 45, 90, 135)]; [m.box((math.cos(math.radians(a)) * 4.75, .47, math.sin(math.radians(a)) * 4.75), (.4, .02, .9), YEL if k % 2 == 0 else BLK, r=(0, -a, 0), b=0, d=1) for k, a in enumerate(range(0, 360, 20))]
    for a in range(0, 360, 90): t = math.radians(a + 45); m.box((math.cos(t) * 1.9, .72, math.sin(t) * 1.9), (.5, .6, .4), S_, r=(0, -a - 45, 0), b=.02, seg=1); m.cyl((math.cos(t) * 1.7, 1.06, math.sin(t) * 1.7), .16, .10, STL, 'y', 14, d=1)
def shaftdoor(m): m.box((0, 1.25, 0), (3.6, 2.5, .22), OLV, b=.02, seg=1); [m.box((x, 1.25, s * .13), (.12, 2.4, .05), OLV, b=.01, d=1) for x in (-1.6, 0, 1.6) for s in (-1, 1)]; m.col((0, 1.25, 0), (3.6, 2.5, .3))
def shaft(m, cx, cz, r, door, top=34, N=20):
    """A well with a view. Doors are (angle from +X toward +Z, half width); the wall leaves them open below 2.8 m."""
    st = 360 / N; w = 2 * r * math.tan(math.pi / N) * 1.02
    for i in range(N):
        a = i * st; t = math.radians(a); X, Z = cx + math.cos(t) * r, cz + math.sin(t) * r; op = any(abs((a - d + 180) % 360 - 180) < st * .55 for d in door)
        with m.at(X, 0, Z, ry=-a):  # local +X points outward
            for y0, y1, mt in (((2.8 if op else 0), 5.2, SOOT), (5.2, 13, ASH), (13, 22, SOOT), (22, top, CNW)): m.slab(0, y0, -w / 2, .5, y1, w / 2, {'-x': mt, '*': CNW}, cell=1.6, faces=('-x',), col=False) if m.lod < 2 else m.box((.1, (y0 + y1) / 2, 0), (.2, y1 - y0, w), mt, b=0)
            m.col((.3, (2.8 if op else 0) + (top - (2.8 if op else 0)) / 2, 0), (.6, top - (2.8 if op else 0), w))
    n = N * 2 if m.lod == 0 else N
    for y in (5.2, 13, 22, top - .4): m.pipe((cx, y, cz), r + .02, r - .22, .22, Mat('steel', '#4b4744', .5, .9, .9), 'y', n)
    m.pipe((cx, top + .2, cz), r + 1.2, r - .02, .5, CNW, 'y', n)
    # a gallery that goes round, and the ladder to it
    m.pipe((cx, 5.32, cz), r - .1, r - 1.15, .06, Mat('steel', '#5d5a56', .5, .9, .8), 'y', n); m.pipe((cx, 6.35, cz), r - 1.10, r - 1.15, .05, YEL, 'y', n, d=1)
    for i in range(N): t = math.radians(i * st + 9); m.cyl((cx + math.cos(t) * (r - 1.12), 5.85, cz + math.sin(t) * (r - 1.12)), .02, 1.05, YEL, 'y', 6, d=1)
    for i in range(3): t = math.radians(36 + i * 117); [m.tube([(cx + math.cos(t + k * .05) * (r - .1), y, cz + math.sin(t + k * .05) * (r - .1)) for y in (.1, 9, 18, top - 1)], .05, CAB if k else CBR, 6, d=1) for k in (-1, 0, 1)]
    t = math.radians(63); [m.cyl((cx + math.cos(t + s * .04) * (r - .16), top / 2, cz + math.sin(t + s * .04) * (r - .16)), .025, top - 1, STL, 'y', 6, d=1) for s in (-1, 1)]
    if m.lod == 0: [m.box((cx + math.cos(t) * (r - .16), y, cz + math.sin(t) * (r - .16)), (.03, .03, .5), STL, r=(0, -63, 0), b=0, d=1) for y in np.arange(.6, top - 1, .6)]
    m.cyl((cx, -.05, cz), r + .1, .14, ASH, 'y', n, b=0); m.col((cx, -.1, cz), (2 * r, .24, 2 * r))
def underbase(m):
    """Built for thirty thousand people. Sixteen of them came."""
    L = m.lod; WD = Mat('planks', '#6a4a30', 0, .7, .05); BLU = Mat('concworn', '#6e7a86', 0, 1, .1); GRN = Mat('concworn', '#7d8a74', 0, 1, .15); c = 1.3; dr = lambda z, w=.85: (z - w, 0, z + w, 2.25)
    if L == 2: m.box((0, 1.6, -14), (38, 3.2, 90), GRY, b=0); return
    def fr(ax, h, p):
        a, b, e, d = h; mk = (lambda u, y: (u, y, p)) if ax == 'x' else (lambda u, y: (p, y, u)); sz = (lambda l, hh, dd: (l, hh, dd)) if ax == 'x' else (lambda l, hh, dd: (dd, hh, l)); [m.box(mk(u, d / 2), sz(.12, d, .5), STL, b=.01, seg=1, d=1) for u in (a, e)]; m.box(mk((a + e) / 2, d), sz(e - a + .12, .12, .5), STL, b=.01, seg=1, d=1)
    def wall(ax, a, b, p, o, i, hs=(), **k): (wx if ax == 'x' else wz)(m, a, b, p, 0, H, .4, o, i, hs, cell=c, **k); [fr(ax, h, p) for h in hs]
    G = GRY; big = lambda z, w=1.7: (z - w, 0, z + w, 2.7)
    # lift hall
    wall('x', -5.2, 5.2, 32.2, G, G); wall('z', 22, 32, -5.2, G, G); wall('z', 22, 32, 5.2, G, G); wall('x', -20.4, 18.4, 21.8, G, G, [(-1.7, 0, 1.7, 2.7)])
    m.box((0, 1.4, 31.93), (4.4, 2.8, .1), STL, b=.02, seg=1); [m.box((s * 1.02, 1.35, 31.86), (2.0, 2.6, .05), YEL if s > 0 else OLV, b=.01, seg=1) for s in (-1, 1)]
    # the long corridor
    wall('z', -49, 21.6, -2.2, GRN, G, [dr(14), dr(7), dr(-1), dr(-14), dr(-36)]); wall('z', -49, 21.6, 2.2, G, GRN, [dr(12), dr(-2), big(-18), dr(-36)])
    # control, west; dormitory, east
    wall('z', 4, 21.6, -20.4, G, BLU); wall('x', -20.4, -2.4, 3.8, G, BLU); wall('z', 5, 21.6, 18.4, G, G); wall('x', 2.4, 18.4, 4.8, G, G)
    # office and archive, west; mess, east
    wall('z', -5.8, 3.6, -14.2, G, WD, [dr(-3.2, .55)]); wall('x', -20.4, -2.4, -6.0, G, WD); wall('z', -24, -6.2, -20.4, G, G); wall('x', -20.4, -2.4, -24.2, G, G); wall('z', -5.8, 3.6, -17.2, G, G)
    wall('z', -8, 4.6, 14.4, G, GRN); wall('x', 2.4, 14.4, -8.2, G, GRN)
    # to silo one
    wall('x', 2.4, 10.2, -15.8, G, G); wall('x', 2.4, 10.2, -20.2, G, G)
    # paint shop, east; power, west
    wall('x', 2.4, 14.4, -27.8, G, G); wall('z', -44, -28, 14.4, G, G); wall('x', 2.4, 14.4, -44.2, G, G); wall('x', -16.4, -2.4, -27.8, G, G); wall('z', -44, -28, -16.4, G, G); wall('x', -16.4, -2.4, -44.2, G, G)
    # the last door, the crossing, and the ways to three and six
    wall('x', -6.4, 6.4, -49.2, G, G, [(-1.7, 0, 1.7, 2.7)]); wall('z', -61, -49.4, -6.4, G, G, [big(-55)]); wall('z', -61, -49.4, 6.4, G, G); wall('x', -6.4, 6.4, -61.2, G, G, [(-1.7, 0, 1.7, 2.7)]); wall('x', -10.6, -6.6, -52.8, G, G); wall('x', -10.6, -6.6, -57.2, G, G)
    for x0, z0, x1, z1, f in ((-5, 22, 5, 32, TIL.c('#8a8a80')), (-2, -49.2, 2, 22, GRF), (-20.2, 4, -2.4, 21.6, TIL.c('#7d8288')), (2.4, 5, 18.2, 21.6, GRF), (-14, -5.8, -2.4, 3.6, Mat('planks', '#5a3a24', 0, .6, .05)), (-17, -5.8, -14.2, 3.6, TIL), (-20.2, -24, -2.4, -6.2, GRF), (2.4, -8, 14.2, 4.6, TIL.c('#a3a092')), (2.4, -20, 10.2, -16, GRF), (2.4, -44, 14.2, -28, GRF), (-16.2, -44, -2.4, -28, GRF), (-6.2, -61, 6.2, -49.4, GRF), (-10.8, -57, -6.4, -53, GRF)):
        m.slab(x0 - .2, -.1, z0 - .2, x1 + .2, .02, z1 + .2, f, cell=c, faces=('+y',), col=False); m.slab(x0 - .3, H, z0 - .3, x1 + .3, H + .4, z1 + .3, {'-y': GRY, '*': CNW}, cell=c * 1.4); m.col(((x0 + x1) / 2, -.1, (z0 + z1) / 2), (x1 - x0 + .4, .24, z1 - z0 + .4))
        for z in (z0, z1): m.box(((x0 + x1) / 2, H - .1, z), (x1 - x0, .2, .1), CON, b=0, d=0)
    # rails for the trolley that brought the missiles in, six times
    [m.box((s * .55, .05, -13.6), (.07, .07, 71), STL, b=0) for s in (-1, 1)]; [m.box((0, .028, z), (1.5, .03, .16), OAK, b=0, d=1) for z in np.arange(-48, 21, 1.4)]
    band = lambda z0, z1, s: m.box((s * 1.99, 1.28, (z0 + z1) / 2), (.012, .06, abs(z1 - z0)), PNT('#7a1a14'), b=0, d=1); [band(a, b, -1) for a, b in ((-49, -36.9), (-35.1, -14.9), (-13.1, -1.9), (-.1, 6.1), (7.9, 13.1), (14.9, 21.6))]; [band(a, b, 1) for a, b in ((-49, -36.9), (-35.1, -19.8), (-16.2, -2.9), (-1.1, 11.1), (12.9, 21.6))]
    # pipes and cable
    def tray(x, z0, z1, y, n, r):
        m.box((x, y - .02, (z0 + z1) / 2), (n * r * 2.3 + .1, .03, abs(z1 - z0)), STL, b=0, d=1); [m.box((x, (y + H) / 2, z), (.03, H - y, .03), STL, b=0, d=0) for z in np.arange(min(z0, z1) + 1, max(z0, z1), 3)]
        for i in range(n): m.tube([(x + (i - (n - 1) / 2) * r * 2.25, y + r, z) for z in np.linspace(z0, z1, max(3, int(abs(z1 - z0) / 5)))], r, CBR if i % 4 == 1 else CAB, 6 if L == 0 else 4, d=1)
    tray(-1.5, 21.4, -49, 2.9, 5, .04); [m.tube([(1.45 + k * .28, 2.95, 21.4), (1.45 + k * .28, 2.95, -49)], .10 - k * .03, PNT(['#4a6a50', '#8a3a2a'][k], a=(0, .9, .5)), 10) for k in (0, 1)]; [m.box((1.55, 2.95, z), (.7, .06, .08), STL, b=0, d=0) for z in np.arange(-47, 21, 4)]
    for x, z in ((-11, 13), (10, 13), (-11, -15), (-9.4, -36), (8.3, -36)): m.box((x, 1.65, z), (.7, 3.3, .7), G, b=.02, seg=1); m.col((x, 1.65, z), (.7, 3.3, .7)); m.box((x, .7, z), (.72, 1.0, .72), PNT('#7a1a14'), b=0, d=1)
    # three of the six
    shaft(m, 16.4, -18, 7, [180]); shaft(m, -17, -55, 7, [0]); shaft(m, 0, -70.4, 9, [90])
PACKS = {'silo': ['underbase', 'silolid', 'lidfar', 'lidply', 'lidring', 'silohatch', 'numpost', 'headhouse', 'paintpots', 'trestle', 'medalcrate', 'medalstar', 'medalheap', 'cruise', 'lancer', 'ledger', 'ledgeropen', 'console', 'launchtable', 'shaftdoor']}
ALL = {k: globals()[k] for k in PACKS['silo']}
