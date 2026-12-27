"""The Empty Quarter: missile carriers, their wooden understudies, camels, tents and oil-field leftovers."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from kit import *
from vehicles import wheel, STL, RG, GLS, LAMP, BLK, RED, star
import soldiers as so
WOOD = Mat('planks', '#b08a5c', 0, 1, .4); PLY = Mat('planks', '#c9a673', 0, 1, .2); OLV = Mat('paint', '#5b6a3c', .05, .9, .6); IVO = Mat('paint', '#ece6d8', 0, .9, .3); GOAT = Mat('burlap', '#3a2f28', 0, 1, .2); GOATL = Mat('burlap', '#a08a68', 0, 1, .2); RUST = Mat('rust', '#8a5a3c', .3, 1, .8); OLIVED = Mat('paint', '#6a7448', 0, 1, .7)
def missile(m, z=0, y=0):
    m.lathe([(0, -7.6), (.80, -7.6), (.84, -7.4), (.84, 1.8), (.74, 2.4), (.74, 4.6), (.60, 5.6), (.34, 6.6), (.12, 7.15), (0, 7.25)], OLV, (0, y, z), 'z', 30, r=(180, 0, 0))
    for q in (-5.6, -1.4, 3.6): m.cyl((0, y, z + q), .86, .16, IVO, 'z', 30, d=1)
    m.lathe([(.2, 7.3), (.34, 7.6), (.42, 8.0), (.38, 8.0), (.2, 7.35)], STL, (0, y, z), 'z', 16, d=1)
    for a in (45, 135, 225, 315):
        with m.at(0, y, z + 7.0, 0, 0, a): m.prism([(0, -.2), (.62, .35), (.62, .8), (0, .8)], .05, OLV, (.80, 0, 0), axis='y', b=.01)
    for s, r in ((1, 90), (-1, -90)): star(m, (s * .86, y + .1, z + .4), .42, RED, 'z', (0, r, 0))
def chassis(m):
    A = RG; m.smooth = 34; m.box((0, 1.15, 0), (2.6, .5, 14.5), A, b=.05)
    for sx in both(m):
        m.prism([(-7.9, 1.0), (-7.95, 1.8), (-7.6, 2.55), (-6.0, 2.6), (-5.9, 1.0)], .95, A, (1.0, 0, 0), b=.05); m.box((1.0, 2.15, -7.78), (.78, .52, .04), GLS, r=(-18, 0, 0), b=.02, d=1); m.box((1.48, 2.1, -6.9), (.03, .5, 1.0), GLS, b=.02, d=1); m.cyl((1.25, 1.35, -7.98), .12, .06, LAMP, 'z', 14, d=1)
        for i in range(4): m.box((1.32, 1.72, -3.9 + i * 2.6), (.5, .55, 1.9), A, b=.04, d=1); m.box((1.58, 1.72, -3.9 + i * 2.6), (.02, .06, .3), BLK, b=0, d=0)
        m.cyl((1.3, .62, 7.0), .16, 1.1, STL, 'y', 12, d=1); m.cyl((1.3, .08, 7.0), .34, .1, STL, 'y', 14, d=1); m.tube([(1.25, 1.9, -5.8), (1.25, 2.35, -4.2), (1.25, 1.95, -4.2)], .025, STL, 6, d=0)
    for i, z in enumerate((-6.4, -4.7, -2.4, -.7, 2.6, 4.3, 6.0)):
        for s, sx in (('L', -1), ('R', 1)): wheel(m, f'w{s}{i}', sx * 1.25, .72, z, .72, .5, STL)
def scud(m):
    """It drives, it lies down for the road and it stands up when it means it."""
    chassis(m); m.use('root'); P = (0, 1.75, 6.9); m.node('gun', P); m.use('gun')
    m.box((0, 1.62, -.2), (.5, .22, 13.4), STL, b=.03); m.box((0, 1.62, 6.9), (2.1, .3, .4), STL, b=.04)
    for z in (-3.8, 0., 4.6): m.box((0, 1.74, z), (1.9, .5, .35), STL, b=.05, d=1); [m.box((x, 2.25, z), (.12, .9, .3), STL, b=.03, d=1) for x in (-.95, .95)]
    m.node('mg', P); m.use('mg'); missile(m, -.6, 2.62); m.use('root'); m.sock('driver', (-.95, 2.5, -6.9)); m.col((0, 1.9, 0), (3.1, 2.8, 15.6))
def scudround(m): m.ground = False; missile(m)
def decoy(m):
    """Carpentry. From above it is a launcher; from the side it is a drama department."""
    m.smooth = 30; m.box((0, 1.15, 0), (2.5, .06, 14.2), OLIVED, b=.01)
    for sx in both(m):
        m.box((1.26, 1.05, 0), (.04, .7, 14.2), OLIVED, b=.01); m.box((1.0, 1.75, -6.9), (.95, 1.5, .04), PLY, b=.01); m.box((1.0, 1.8, -7.6), (.95, 1.5, .04), OLIVED, b=.01, r=(-6, 0, 0)); m.box((1.0, 2.2, -7.63), (.7, .45, .02), BLK, b=0, r=(-6, 0, 0), d=1); m.box((1.0, 2.55, -7.0), (.95, .04, 1.3), OLIVED, b=.01); m.box((1.47, 1.78, -7.0), (.03, 1.5, 1.2), OLIVED, b=.01)
        for z in (-6.4, -4.7, -2.4, -.7, 2.6, 4.3, 6.0): m.cyl((1.30, .72, z), .72, .05, BLK, 'x', 22, b=.01); m.cyl((1.335, .72, z), .34, .02, IVO, 'x', 16, b=0, d=1)
        for z in (-5.5, -1.6, 1.0, 5.2): m.box((1.05, .55, z), (.09, 1.15, .09), WOOD, b=.01, seg=1, d=1); m.box((.7, .62, z), (.07, 1.35, .07), WOOD, r=(0, 0, 38), b=.01, seg=1, d=1)
    for i in range(9): z = -6.0 + i * 1.38; m.cyl((0, 2.35, z), .80 - .012 * (i % 3), 1.34, OLV if i % 4 != 2 else Mat('paint', '#4f6a86', .1, 1, .8), 'z', 22, b=.03); m.cyl((0, 2.35, z + .45), .815, .05, OLV, 'z', 22, d=1); m.cyl((0, 2.35, z - .45), .815, .05, OLV, 'z', 22, d=1)
    m.lathe([(.80, 0), (.62, .9), (.33, 1.7), (0, 2.0)], Mat('corrugated', '#6a7448', .2, 1, .6), (0, 2.35, -6.7), 'z', 20, r=(180, 0, 0)); star(m, (.83, 2.42, 1.0), .42, RED, 'z', (0, 90, 0)); star(m, (-.83, 2.42, 1.0), .42, RED, 'z', (0, -90, 0))
    for z in (-5.2, 0., 5.0): m.box((0, 1.36, z), (1.9, .36, .1), WOOD, b=.01, seg=1); [m.box((x, 1.75, z), (.1, .9, .1), WOOD, b=.01, seg=1, d=1) for x in (-.9, .9)]
    m.col((0, 1.65, 0), (2.7, 3.0, 14.6))
FUR = Mat('fabric', '#b98d5c', 0, 1.1, 0, tint=1); HOOF = Mat('fabric', '#6a4c30', 0, 1, 0)
def camelbody(m, sit):
    cap, ell, smin = so.cap, so.ell, so.smin; H = 0 if not sit else -.98; Y = 1.42 + H
    def f(P):
        d = ell(P, (0, Y, .05), (.40, .43, .82)); d = smin(d, ell(P, (0, Y + .42, .12), (.23, .40, .42)), .16); d = smin(d, ell(P, (0, Y - .06, -.62), (.31, .37, .36)), .14); d = smin(d, ell(P, (0, Y + .02, .74), (.32, .36, .34)), .12)
        for a, b, r0, r1 in (((0, Y - .02, -.82), (0, Y - .06, -1.22), .22, .155), ((0, Y - .06, -1.22), (0, Y + .30, -1.52), .155, .12), ((0, Y + .30, -1.52), (0, Y + .74, -1.60), .12, .105)): d = smin(d, cap(P, a, b, r0, r1), .10)
        d = smin(d, cap(P, (0, Y + .78, -1.58), (0, Y + .70, -1.94), .125, .078), .06); d = smin(d, ell(P, (0, Y + .665, -1.97), (.075, .06, .085)), .03)
        for s in (-1, 1): d = smin(d, cap(P, (s * .10, Y + .87, -1.52), (s * .145, Y + .96, -1.47), .035, .018), .025); d = smin(d, ell(P, (s * .075, Y + .83, -1.68), (.035, .032, .05)), .025)
        d = smin(d, cap(P, (0, Y + .16, 1.04), (0, Y - .42, 1.16), .035, .028), .04)
        for s in (-1, 1):
            if sit:
                for z, k in ((-.62, -1), (.74, 1)): d = smin(d, cap(P, (s * .27, Y - .05, z), (s * .36, .14, z - .34 * k), .17, .10), .08); d = smin(d, cap(P, (s * .36, .12, z - .34 * k), (s * .33, .09, z + .22 * k), .085, .07), .05)
            else:
                d = smin(d, cap(P, (s * .20, Y - .16, -.62), (s * .185, .74, -.60), .135, .078), .08); d = smin(d, cap(P, (s * .185, .74, -.60), (s * .185, .12, -.63), .074, .052), .03); d = smin(d, ell(P, (s * .185, .06, -.67), (.115, .07, .14)), .05)
                d = smin(d, cap(P, (s * .20, Y - .10, .72), (s * .19, .80, .88), .19, .088), .10); d = smin(d, cap(P, (s * .19, .80, .88), (s * .19, .12, .74), .082, .054), .03); d = smin(d, ell(P, (s * .19, .06, .70), (.115, .07, .14)), .05)
        return d + .010 * so.n3(P * np.array([14, 9, 14.])) + .006 * so.n3(P * 31)
    V, F, N = so.mesh(f, (-.62, -.03, -2.12), (.62, Y + 1.02, 1.28), (.028, .034, .045)[m.lod], (5200, 1700, 460)[m.lod]); m.add(V, F, FUR, smooth=180, vn=N)
    [m.ball((s * .105, Y + .845, -1.70), .022, BLK, 10, d=1) for s in (-1, 1)]
    if not sit: m.col((0, 1.35, 0), (.8, 1.2, 2.0)); m.col((0, .5, -.62), (.5, 1.0, .3)); m.col((0, .5, .76), (.5, 1.0, .3))
    else: m.col((0, .5, 0), (.9, 1.1, 2.2))
    # saddle blanket and frame, tassels included
    R = Mat('fabric', '#8a2f2a', 0, 1, .1); m.smooth = 50; m.lathe([(.47, -.42), (.475, 0), (.47, .42)], R, (0, Y + .02, .0), 'z', 26, arc=200, r=(0, 0, 170), d=1); [m.box((s * .47, Y - .1, z), (.03, .30, .05), Mat('fabric', '#d9a92e', 0, 1, .1), b=.01, seg=1, d=0) for s in (-1, 1) for z in (-.36, -.12, .12, .36)]
def goattent(m):
    """A house of hair, open to the lee."""
    W, D = 5.4, 2.3; m.smooth = 60; xs = (-W, -W / 2, 0, W / 2, W); n = 24; rows = 10
    def h(x, z): u = x / W; p = 1.02 + 1.25 * (.5 + .5 * math.cos(u * math.pi * 4)) ** 1.6 * (1 - .30 * abs(u)) + .22; e = abs(z) / D; return p * (1 - e ** 1.35 * .62) + .10
    for t, mat in ((0, GOAT), (-.03, GOATL)):
        V = []; F = []
        for j in range(rows + 1):
            for i in range(n * 2 + 1): x = -W + W * i / n; z = -D + 2 * D * j / rows; V.append((x, h(x, z) + t, z))
        w = n * 2 + 1
        for j in range(rows):
            for i in range(n * 2): a = j * w + i; q = (a, a + w, a + w + 1, a + 1); F.append(q if t == 0 else q[::-1])
        m.add(np.array(V), F, mat, d=2, smooth=70)
    for s in (-1, 1): m.box((s * W, .52, 0), (.05, 1.0, D * 2), GOAT, r=(0, 0, s * 9), b=.01, seg=1)
    m.box((0, .62, D - .05), (W * 2, 1.2, .05), GOAT, r=(-7, 0, 0), b=.01, seg=1); m.box((0, .85, D - .09), (W * 2, .12, .05), Mat('fabric', '#a33a2c', 0, 1, .1), r=(-7, 0, 0), b=0, seg=1, d=1); m.box((-.6, .75, .2), (.04, 1.4, D * 1.7), Mat('fabric', '#8a3a30', 0, 1, .1), b=.01, seg=1, d=1)
    for x in (-W / 2, 0, W / 2): m.cyl((x, 1.1, 0), .05, 2.3, WOOD, 'y', 8, d=1); m.cyl((x, .62, -D + .1), .04, 1.3, WOOD, 'y', 8, d=1)
    for x in (-W, -W / 2, 0, W / 2, W):
        for s in (-1, 1): m.tube([(x, h(x, s * D), s * D), (x, .04, s * (D + 1.7))], .014, Mat('burlap', '#c9b48a', 0, 1, 0), 4, d=1); m.cyl((x, .1, s * (D + 1.7)), .025, .3, WOOD, 'y', 6, d=0)
    m.box((2.6, .02, .1), (4.4, .03, 3.4), Mat('fabric', '#7d2a26', 0, 1, .1), b=0); m.box((2.6, .035, .1), (3.8, .01, 2.8), Mat('fabric', '#c9a468', 0, 1, .1), b=0, d=1); [m.box((x, .16, 1.7), (.8, .28, .45), Mat('fabric', c, 0, 1, .1), b=.1, seg=3, d=1) for x, c in ((1.2, '#8a3a30'), (2.3, '#c9a468'), (3.4, '#3f5a6a'))]
    m.col((0, .62, D - .05), (W * 2, 1.2, .1)); [m.col((s * W, .5, 0), (.1, 1.0, D * 2)) for s in (-1, 1)]
def pumpjack(m):
    """It has not pumped anything since 1986, but nobody told it."""
    m.smooth = 34; m.box((0, .15, .3), (2.2, .3, 8.4), Mat('concrete', '#b0a595', 0, 1, .5), b=.03, seg=1)
    for s in (-1, 1): m.tube([(s * .9, .3, -1.0), (s * .12, 4.3, 0)], .11, RUST, 8, d=2); m.tube([(s * .9, .3, 1.1), (s * .12, 4.3, 0)], .11, RUST, 8, d=2); m.box((s * .75, 1.0, 2.6), (.16, 1.9, .5), RUST, b=.03, seg=1); m.prism([(1.7, .5), (3.7, .5), (3.9, 1.5), (3.2, 2.2), (2.2, 2.1)], .22, Mat('rust', '#7a5a40', .3, 1, .9), (s * .95, 0, 0), b=.03); m.tube([(s * .8, 1.4, 3.1), (s * .3, 4.7, 3.2)], .06, RUST, 6, d=1)
    m.tube([(-.65, 1.7, 0), (.65, 1.7, 0)], .06, RUST, 6, d=1); m.box((0, 4.62, .2), (.34, .55, 7.2), RUST, r=(5, 0, 0), b=.03, seg=1); m.prism([(-4.6, 3.3), (-3.5, 3.4), (-3.3, 4.9), (-3.5, 5.9), (-4.0, 6.0), (-4.55, 5.2), (-4.75, 4.2)], .42, RUST, (0, 0, 0), b=.04); m.cyl((0, 2.2, -4.55), .03, 4.0, STL, 'y', 6, d=1); m.cyl((0, .7, -4.55), .16, 1.2, RUST, 'y', 12); m.box((0, .9, 4.0), (1.0, 1.0, 1.0), RUST, b=.05, seg=1); m.cyl((0, 1.0, 3.4), .55, .2, RUST, 'x', 18)
    m.col((0, .3, .3), (2.2, .6, 8.4)); m.col((0, 2.2, 0), (1.2, 4.2, 1.6)); m.col((0, 1.3, 2.9), (2.2, 2.4, 2.2)); m.col((0, 4.6, 0), (.4, .7, 8.6))
def bladder(m):
    """Two thousand gallons in a sack, a pump and a hose."""
    m.smooth = 60; T_ = Mat('fabric', '#8f8360', 0, .7, .3); m.box((0, .05, 0), (6.6, .1, 4.6), Mat('fabric', '#5a5a48', 0, .9, .2), b=.04); m.box((0, .52, 0), (5.6, .9, 3.6), T_, b=.40, seg=5); [m.box((s * 3.2, .15, 0), (.24, .26, 4.6), T_, b=.1, seg=2) for s in (-1, 1)]; [m.box((0, .15, s * 2.2), (6.4, .26, .24), T_, b=.1, seg=2) for s in (-1, 1)]
    m.box((4.6, .45, .6), (1.1, .7, .8), Mat('paint', '#5f6642', .1, .9, .5), b=.05); m.cyl((4.6, .92, .6), .18, .3, STL, 'y', 14, d=1); m.tube([(2.8, .4, .6), (3.6, .12, .9), (4.1, .4, .6)], .055, BLK, 8); m.tube([(5.1, .4, .6), (5.8, .08, .2), (6.6, .06, -1.2), (7.8, .06, -1.0), (8.2, .06, .6), (7.4, .06, 1.5)], .05, BLK, 8); m.cyl((7.3, .12, 1.7), .07, .4, STL, 'x', 10, d=1); m.lathe([(.10, 0), (.12, .25), (.12, .52), (.05, .62), (0, .62)], RED, (5.6, 0, 1.6), 'y', 14, d=1)
    m.col((0, .5, 0), (6.4, 1.0, 4.4)); m.col((4.6, .5, .6), (1.1, 1.0, .8))
def rack(m):
    """Forty uniforms, three generals, one king."""
    [m.tube([(s * 1.4, .06, -.35), (s * 1.4, .06, .35)], .03, STL, 6) for s in (-1, 1)]; [m.cyl((s * 1.4, .9, 0), .028, 1.75, STL, 'y', 8) for s in (-1, 1)]; m.cyl((0, 1.76, 0), .025, 2.8, STL, 'x', 8)
    cs = ('#6a7448', '#6a7448', '#8a2f2a', '#6a7448', '#d9d2c0', '#6a7448', '#3f4f3a', '#c9a13a', '#6a7448', '#6a7448', '#2f3a55', '#6a7448')
    for i, c in enumerate(cs): x = -1.2 + i * .218; C = Mat('fabric', c, 0, 1, .1); m.box((x, 1.28, 0), (.09, .72, .46), C, b=.04, seg=2, taper=(.9, .8), r=(0, (i * 37) % 17 - 8, 0)); m.box((x, .72, .02), (.07, .55, .34), C, b=.03, seg=1, d=1, r=(0, (i * 53) % 21 - 10, 0))
    m.col((0, .9, 0), (2.8, 1.8, .5))
def parasol(m):
    m.cyl((0, 1.25, 0), .03, 2.5, WOOD, 'y', 8); m.cyl((0, .06, 0), .28, .12, Mat('concrete', '#b0a595', 0, 1, .5), 'y', 16); n = 8
    for i in range(n): a, b = i / n * 2 * math.pi, (i + 1) / n * 2 * math.pi; C = Mat('fabric', '#c23b30' if i % 2 else '#ece6d8', 0, 1, .1); V = np.array([(0, 2.62, 0), (1.7 * math.cos(a), 2.12, 1.7 * math.sin(a)), (1.7 * math.cos(b), 2.12, 1.7 * math.sin(b)), (1.72 * math.cos(b), 1.95, 1.72 * math.sin(b)), (1.72 * math.cos(a), 1.95, 1.72 * math.sin(a))]); m.add(V, [(0, 2, 1), (1, 2, 3, 4)], C, smooth=20); m.add(V + (0, -.012, 0), [(0, 1, 2), (4, 3, 2, 1)], C, smooth=20)
    m.col((0, 1.2, 0), (.1, 2.4, .1))
def well(m):
    S = Mat('sandstone', '#c9ae84', 0, 1, .6); m.smooth = 30; m.lathe([(1.25, 0), (1.25, .8), (.95, .85), (.92, -.2)], S, (0, 0, 0), 'y', 22); m.cyl((0, .28, 0), .93, .02, Mat('flat', '#12181a', 0, .1, 0), 'y', 20, d=1); [m.box((s * 1.05, 1.5, 0), (.16, 2.0, .16), WOOD, b=.02, seg=1) for s in (-1, 1)]; m.cyl((0, 2.4, 0), .10, 2.4, WOOD, 'x', 10); m.tube([(0, 2.35, 0), (0, .9, 0)], .018, Mat('burlap', '#c9b48a', 0, 1, 0), 5, d=1); m.lathe([(.12, 0), (.17, .3), (.15, .3), (.10, .02)], STL, (0, .85, 0), 'y', 12, d=1); m.box((2.4, .3, 0), (1.9, .6, .8), S, b=.05, seg=1); m.box((2.4, .56, 0), (1.6, .02, .5), Mat('flat', '#1d2a2c', 0, .08, 0), b=0, d=1); m.col((0, .42, 0), (2.4, .85, 2.4)); m.col((2.4, .3, 0), (1.9, .6, .8))
def haboob(m):
    """Nine kilometres of weather, seen from the front: round billows on round billows, like a cauliflower the size of a county."""
    m.ground = False; nx, ny = ((380, 52), (190, 26), (90, 14))[m.lod]; C = Mat('flat', '#a98058', 1, 1, 0, trans=1); u, t = np.meshgrid(np.linspace(-1, 1, nx + 1), np.linspace(0, 1, ny + 1)); W = 5400
    def lobes(X, Y, r, seed):
        """Height of a field of overlapping balls about r across, one per jittered cell."""
        g = np.random.default_rng(seed); c = r * .85; J = g.random((64, 512, 3)); ix, iy = np.floor(X / c).astype(int), np.floor(Y / c).astype(int); D = np.zeros_like(X)
        for dx in (-2, -1, 0, 1, 2):
            for dy in (-2, -1, 0, 1, 2):
                q = J[(iy + dy) % 64, (ix + dx) % 512]; cx, cy, rr = (ix + dx + q[..., 0]) * c, (iy + dy + q[..., 1]) * c, r * (.72 + .5 * q[..., 2]); D = np.maximum(D, np.sqrt(np.maximum(rr * rr - (X - cx) ** 2 - (Y - cy) ** 2, 0)))
        return D
    X = u * W; H = 560 * (1 - .35 * u ** 2) * (1 - np.abs(u) ** 7) * (1 + .22 * np.sin(u * 7.3 + 1) + .12 * np.sin(u * 17 + 2)); A = t * math.pi * .62; S = t * 900
    D = lobes(X, S, 250, 1) * .85 + lobes(X, S, 105, 2) * .75 + (lobes(X, S, 48, 3) * .6 if m.lod < 2 else 0); D *= (.35 + .65 * np.minimum(1, t * 4)) * (1 - .8 * np.abs(u) ** 7)
    ny_, nz_ = np.sin(A * .9), -np.cos(A * .9); Y = H * np.sin(A) * .82 + ny_ * D * .8 - 60; Z = -(H * .25) * np.sin(A * 1.3) + 430 * np.maximum(0, t - .5) ** 1.5 * 2.6 + nz_ * D + 900 * u ** 2
    G = np.stack([X, Y, Z], -1); N = np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1)); N = N / (np.linalg.norm(N, axis=2, keepdims=True) + 1e-6); N *= np.where(np.sum(N * np.stack([u * 0, ny_, nz_], -1), -1, keepdims=True) < 0, -1, 1); N = N + np.array([0, .12, -.10]); N /= np.linalg.norm(N, axis=2, keepdims=True); w = nx + 1
    F = [(j * w + i, (j + 1) * w + i, (j + 1) * w + i + 1, j * w + i + 1) for j in range(ny) for i in range(nx)]; m.add(G.reshape(-1, 3), F, C, smooth=180, vn=N.reshape(-1, 3))
ALL = {'haboob': haboob, 'scud': scud, 'scudround': scudround, 'decoy': decoy, 'camel': lambda m: camelbody(m, False), 'camel_s': lambda m: camelbody(m, True), 'goattent': goattent, 'pumpjack': pumpjack, 'bladder': bladder, 'rack': rack, 'parasol': parasol, 'well': well}
PACKS = {'scud': ['scud', 'scudround', 'decoy'], 'dunes': ['haboob', 'camel', 'camel_s', 'goattent', 'pumpjack', 'bladder', 'rack', 'parasol', 'well']}
