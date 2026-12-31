"""Statue Duty: nine metres of Leader, the pedestal he leaves behind, and everything that hangs too low."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
import math
from kit import *
import soldiers as S
GLD = Mat('flat', '#c9962f', .92, .30, .35); GLD2 = Mat('flat', '#a8781f', .85, .42, .6); MRB = Mat('marble', '#e4ddd0', 0, .55, 0); STL = Mat('steel', '#6e7478', 1, .5, .4); DRK = Mat('steel', '#2c2e30', .9, .6, .4); STRAP = Mat('fabric', '#c8621c', 0, 1, .3); BLK = Mat('flat', '#141414', 0, .7, 0); RED = Mat('fabric', '#a81a1a', 0, 1, .2); GRN = Mat('fabric', '#2c6a3a', 0, 1, .2); WHT = Mat('fabric', '#e8e2d4', 0, 1, .2); TIN = Mat('steel', '#a4a8a8', 1, .4, .4)
K = 5.2

def _figure(m, right, left):
    """Rucky, enlarged, with his arms where the committee wanted them. Feet at the origin, facing -Z."""
    b = Model('s', m.lod); S.rucky(b); o = b.o; P = o['pos'].copy(); N = o['nrm'].copy()
    for (bs, j), a in ((((['armR', 'foreR', 'handR'], 'armR')), right), (((['armL', 'foreL', 'handL'], 'armL')), left)):
        R = rot(*a)[:3, :3]; piv = S.jv(j); w = sum(np.where(np.isin(o['bi'][:, k], [S.BONES.index(x) for x in bs]), o['wgt'][:, k], 0) for k in range(3))[:, None]; q = (P - piv) @ R.T + piv; P = P * (1 - w) + q * w; N = N * (1 - w) + N @ R.T * w
    return P * K, N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-9), o['idx']
def leader9(m):
    """Lying down, the way he travels: feet at the hinge, head towards the cab, looking at the sky. Pitch him up and he looks back at everybody behind him."""
    m.ground = False; P, N, idx = _figure(m, (172, 0, 44), (0, 0, 24)); T = np.array([[-1, 0, 0], [0, 0, -1], [0, -1, 0]], float)
    m.add(P @ T.T + [0, 1.0, -.42], idx, GLD, vn=N @ T.T, smooth=180); m.box((0, .95, -.22), (2.7, 1.9, .40), GLD2, b=.05, seg=1); m.box((0, .95, -.44), (2.4, 1.6, .06), GLD, b=.02, seg=1, d=1)
def straps9(m):
    """What holds him on the arm: orange, borrowed from a furniture store."""
    m.ground = False
    for z, w, h in ((-1.9, 1.05, 1.75), (-4.2, 1.15, 1.95), (-6.1, 1.3, 1.95)):
        pts = [(-w, -.1, z), (-w * .98, h * .55, z), (-w * .55, h * .93, z), (0, h, z), (w * .55, h * .93, z), (w * .98, h * .55, z), (w, -.1, z)]; m.tube(pts, .055, STRAP, 5, d=2); m.box((w, .35, z), (.10, .34, .20), STL, b=.02, d=1)
def plinth9(m):
    """Six metres of marble with nobody on it. The bolts are still there."""
    m.slab(-3.4, 0, -3.4, 3.4, .7, 3.4, MRB); m.slab(-2.6, .7, -2.6, 2.6, 5.4, 2.6, MRB); m.box((0, 5.7, 0), (6, .6, 6), GLD2, b=.06, seg=1); m.sock('sign', (0, 3.2, -2.64), (0, 0, -1))
    for x in (-1.1, 1.1):
        for z in (-.8, .8): m.cyl((x, 6.12, z), .06, .28, STL, 'y', 8, d=1)
    m.box((0, 6.02, 0), (2.8, .03, 2.0), Mat('flat', '#5c4a24', .3, .8, .6), b=0, d=1)

def _sag(x0, x1, y, s, n): return [(x0 + (x1 - x0) * i / n, y - s * 4 * (i / n) * (1 - i / n), 0) for i in range(n + 1)]
def garland9(m):
    """Twenty-four metres of victory, hung by somebody who had never seen a statue go by."""
    m.ground = False; n = (18, 12, 8)[m.lod]; P = _sag(-12, 12, 8.4, 1.5, n); m.tube(P, .022, BLK, 5, d=2); k = (24, 16, 10)[m.lod]
    for i in range(1, k):
        t = i / k; x = -12 + 24 * t; y = 8.4 - 1.5 * 4 * t * (1 - t); m.poly([(x - .30, y, 0), (x + .30, y, 0), (x, y - .78, .02)], [(0, 1, 2), (2, 1, 0)], (RED, WHT, GRN)[i % 3], d=2)
def cable9(m):
    """The tram's wires. The tram is saving itself for the victory."""
    m.ground = False; n = (14, 10, 6)[m.lod]
    for z, y in ((-.5, 7.7), (.5, 7.7), (0, 8.3)): m.tube([(x, q, z) for x, q, _ in _sag(-12, 12, y, .9, n)], .028, BLK, 5, d=2)
    for x in (-6, 0, 6): m.box((x, 7.7 - .9 * 4 * (x + 12) / 24 * (1 - (x + 12) / 24), 0), (.05, .05, 1.1), DRK, b=0, d=2); m.cyl((x, 7.86 - .9 * 4 * (x + 12) / 24 * (1 - (x + 12) / 24), 0), .09, .22, Mat('paint', '#6a3a22', 0, .4, .2), 'y', 8, d=1)
def washing9(m):
    """Somebody's laundry. It has been dry since October."""
    m.ground = False; n = (12, 8, 6)[m.lod]; m.tube(_sag(-9, 9, 7.6, .7, n), .02, BLK, 5, d=2)
    for i, (w, h, c) in enumerate(((1.2, .9, WHT), (.7, 1.1, RED), (1.7, 1.3, WHT), (.6, .8, GRN), (.6, .8, GRN), (1.4, 1.2, Mat('fabric', '#7a8aa8', 0, 1, .2)), (.9, 1.0, WHT), (1.6, 1.3, Mat('fabric', '#b8a06a', 0, 1, .2)))):
        x = -7 + i * 2.0; t = (x + 9) / 18; y = 7.6 - .7 * 4 * t * (1 - t); s = (i * 37 % 7 - 3) * .03
        if w > 1.1 or m.lod == 2:  # sheets, with the wind in them
            k = 1 if m.lod == 2 else 4
            for j in range(k):
                a = .34 * (1 if j % 2 else -1) if k > 1 else 0
                with m.at(x - w / 2 + (j + .5) * w / k, y, 0, .06, a, 0): m.box((0, -h / 2, 0), (w / k / math.cos(a), h - (.05 if j % 2 else 0), .02), c, b=0, d=2)
        elif i % 3 == 0:  # trousers, upside down
            with m.at(x, y, 0, .08, s, 0): m.box((0, -.16, 0), (.46, .32, .06), c, b=.02, d=1); [m.box((q * .13, -.62, .01), (.19, .72, .06), c, b=.02, d=1) for q in (-1, 1)]
        else:  # shirts
            with m.at(x, y, 0, .08, s, 0):
                m.box((0, -.36, 0), (.52, .70, .06), c, b=.02, d=1)
                for q in (-1, 1):
                    with m.at(q * .30, -.10, 0, 0, 0, q * .95): m.box((q * .16, 0, 0), (.44, .17, .05), c, b=.02, d=1)
def pole9(m): m.cyl((0, 4.4, 0), .10, 8.8, STL, 'y', 10, r2=.07); m.cyl((0, .15, 0), .24, .3, Mat('concrete', '#8f8c85', 0, .9, .4), 'y', 12, d=1); m.box((0, 8.4, 0), (.5, .08, .08), DRK, b=0, d=1); m.col((0, 2, 0), (.24, 4, .24))
def gold9(m):
    """Gold paint, official. One coat covers twenty centimetres of treason."""
    m.cyl((0, .15, 0), .13, .30, TIN, 'y', 18, b=.008); m.cyl((0, .295, 0), .118, .012, GLD, 'y', 18, d=1); m.cyl((0, .15, 0), .132, .14, Mat('paint', '#8c1414', 0, .6, .2), 'y', 18, d=1); m.tube([(-.13, .27, 0), (-.10, .40, 0), (0, .45, 0), (.10, .40, 0), (.13, .27, 0)], .006, STL, 5, d=1); m.box((.16, .06, .10), (.05, .03, .24), Mat('planks', '#9a7448', 0, .9, .2), r=(0, 30, 0), b=.008, d=1); m.box((.23, .06, .23), (.07, .03, .10), GLD, r=(0, 30, 0), b=.008, d=1)
def carrier10(m):
    """The missile carrier, with a shorter arm. Nobody wanted anything to stick out behind his head."""
    import dunes; dunes.chassis(m); m.use('root'); Q = (0, 1.75, 6.9); m.node('gun', Q); m.use('gun'); m.box((0, 1.62, 2.9), (.5, .22, 8.0), STL, b=.03); m.box((0, 1.62, 6.9), (2.1, .3, .4), STL, b=.04)
    for z in (.2, 2.6, 5.0): m.box((0, 1.74, z), (1.9, .34, .35), STL, b=.05, d=1); [m.box((x, 2.02, z), (.12, .5, .3), STL, b=.03, d=1) for x in (-.95, .95)]
    m.use('root'); m.sock('driver', (-.95, 2.5, -6.9)); [m.box((x, 1.5, -7.99), (.50, .34, .02), RED, b=0, d=2) for x in (-1.0, 1.0)]; m.col((0, 1.9, 0), (3.1, 2.8, 15.6))
def stepbox10(m):
    """A box of ammunition that has been promoted to stairs."""
    W_ = Mat('planks', '#6d6a45', 0, 1, .5); m.box((0, .25, 0), (.98, .46, .74), W_, b=.012, d=2)
    for x in (-.40, .40): m.box((x, .25, 0), (.09, .50, .78), Mat('planks', '#5a5636', 0, 1, .6), b=.01, d=1)
    m.box((0, .27, .378), (.34, .12, .012), RED, b=0, d=1); m.box((0, .27, -.378), (.34, .12, .012), RED, b=0, d=1); m.col((0, .25, 0), (.98, .5, .78))
ALL = dict(carrier10=carrier10, stepbox10=stepbox10, leader9=leader9, straps9=straps9, plinth9=plinth9, garland9=garland9, cable9=cable9, washing9=washing9, pole9=pole9, gold9=gold9)
PACKS = {'leader10': list(ALL)}
