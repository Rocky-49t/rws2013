"""What Rurri sold, and what people did with it: an engine on a cradle, a wedding, a very cold box and a hoist."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from kit import *
STL = Mat('steel', '#7c8286', 1, .5, .4); DRK = Mat('steel', '#33383b', 1, .6, .5); GRN = Mat('paint', '#4f5a3c', .1, .75, .8); GRY = Mat('paint', '#6d7472', .2, .7, .8); RST = Mat('steel', '#7a4a2c', .7, .85, .8); RUB = Mat('polymer', '#16161a', 0, .9, .3); BRS = Mat('steel', '#c99a45', 1, .4, .3)
WOD = Mat('planks', '#8d6a42', 0, .9, .4); WHT = Mat('fabric', '#efe6d6', 0, 1, .05); RED = Mat('fabric', '#a3171b', 0, 1, .05); GOL = Mat('fabric', '#d6a03c', 0, 1, .05); PNK = Mat('fabric', '#d6718c', 0, 1, .05); LEF = Mat('fabric', '#5d7a3a', 0, 1, .1); ENA = Mat('paint', '#e4e6e2', .05, .35, .25); WIR = Mat('polymer', '#17130f', 0, .8, .2)
LIT = Mat('flat', '#ffd9a0', 0, .4, 0, emis=9); LITR = Mat('flat', '#ff8a62', 0, .4, 0, emis=6); OFF = Mat('flat', '#b9b2a2', 0, .25, 0); BLU = Mat('paint', '#2f6da0', .05, .5, .3)

def tankeng(m):
    """Twelve cylinders, one owner after another."""
    [m.box((s * .46, .07, 0), (.12, .14, 2.05), WOD, b=.008) for s in (-1, 1)]; [m.box((0, .17, z), (1.1, .07, .14), WOD, b=.006) for z in (-.8, 0, .8)]
    m.box((0, .50, 0), (.56, .52, 1.55), GRY, b=.03, taper=(.82, 1)); m.box((0, .28, 0), (.44, .16, 1.42), DRK, b=.03)
    for s in (-1, 1):
        with m.at(s * .20, .72, 0, rz=-s * 32):
            m.box((0, .12, 0), (.27, .30, 1.44), GRY, b=.02); m.box((0, .30, 0), (.23, .09, 1.46), GRN, b=.025); [m.cyl((0, .355, -.6 + i * .24), .022, .03, BRS, 'y', 10) for i in range(6)]
            for i in range(6): z = -.6 + i * .24; m.tube([(s * .13, .16, z), (s * .25, .14, z), (s * .29, .05, z + .02)], .036, RST, 9); m.cyl((s * .0, .19, z + .12), .014, .31, STL, 'x', 8, d=1)
        m.tube([(s * .56, .70, -.70), (s * .57, .70, 0), (s * .56, .71, .66), (s * .50, .80, .90), (s * .46, 1.02, 1.0)], .062, RST, 12)
    m.cyl((0, .98, .1), .155, .95, DRK, 'z', 26, b=.02); [m.pipe((0, .98, z), .165, .15, .02, STL, 'z', 26, d=1) for z in (-.25, .1, .45)]; m.box((0, 1.03, -.52), (.34, .22, .26), GRN, b=.03); m.cyl((0, .55, -.83), .30, .07, DRK, 'z', 30, b=.01); m.pipe((0, .55, -.88), .27, .22, .05, STL, 'z', 30)
    [m.box((.17 * math.cos(a), .55 + .17 * math.sin(a), -.90), (.32, .07, .014), STL, r=(18, 0, math.degrees(a)), b=.003) for a in (0, 1.05, 2.1, 3.14, 4.19, 5.24)]; m.cyl((0, .52, .86), .25, .16, DRK, 'z', 28, b=.02); m.cyl((0, .52, .96), .09, .10, STL, 'z', 18)
    m.cyl((-.40, .44, -.45), .08, .30, GRN, 'y', 18, b=.02); m.cyl((.41, .42, .30), .075, .36, DRK, 'z', 18, b=.02); m.cyl((.41, .42, .02), .055, .18, BRS, 'z', 16); m.tube([(-.40, .60, -.45), (-.36, .8, -.36), (-.18, .98, -.38)], .018, RUB, 8); m.tube([(.41, .5, .4), (.34, .74, .5), (.1, 1.02, .58)], .014, WIR, 6)
    for z in (-.62, .62): m.tube([(-.05, 1.12, z), (-.05, 1.22, z), (.05, 1.22, z), (.05, 1.12, z)], .014, STL, 8)
    m.col((0, .55, 0), (1.15, 1.1, 2.0))
def _wire(m, on):
    n = 24; L = 10.0; f = lambda t: (0, -.95 * (1 - (2 * t - 1) ** 2), -L / 2 + L * t); m.ground = False; m.tube([f(i / n) for i in range(n + 1)], .008, WIR, 5, d=2)
    for i in range(1, 22):
        x, y, z = f(i / 22); m.cyl((0, y - .035, z), .012, .05, WIR, 'y', 8, d=1); m.ball((0, y - .085, z), .036, (LITR if i % 5 == 2 else LIT) if on else OFF, 10 if m.lod == 0 else 6)
def fairy(m): """Ten meters of a very good evening."""; _wire(m, True)
def fairy0(m): """The same, on somebody else's evening."""; _wire(m, False)
def lpole(m):
    m.cyl((0, 1.75, 0), .045, 3.5, WOD, 'y', 10); m.ball((0, 3.52, 0), .07, BRS, 14); m.box((0, .06, 0), (.34, .12, .34), WOD, b=.01); [m.box((0, .7 + i * .62, 0), (.105, .20, .105), (WHT, RED)[i % 2], r=(0, i * 30, 0), b=.02) for i in range(5)]; m.col((0, 1.7, 0), (.2, 3.4, .2))
def warch(m):
    """Two people stand under it and agree on something, which is more than the armies have managed."""
    for s in (-1, 1): m.cyl((s * 1.5, 1.25, 0), .05, 2.5, WOD, 'y', 12); m.box((s * 1.5, 1.2, .02), (.26, 2.3, .10), WHT, b=.04); m.box((s * 1.5, .06, 0), (.5, .12, .5), WOD, b=.01)
    P = [(1.5 * math.cos(a), 2.45 + .95 * math.sin(a), 0) for a in [math.pi * i / 14 for i in range(15)]]; m.tube(P, .055, WOD, 10); m.tube([(x, y - .05, .05 + .05 * math.sin(i * 1.7)) for i, (x, y, z) in enumerate(P)], .13, WHT, 10)
    rnd = np.random.default_rng(7)
    for i in range(46):
        a = rnd.uniform(-.12, 3.26); r = rnd.uniform(-.11, .11); x, y = (1.5 + r) * math.cos(a), 2.45 + (.95 + r) * math.sin(a) - (0 if 0 < a < 3.14 else rnd.uniform(0, .9)); m.ball((x, y, rnd.uniform(-.14, .02)), rnd.uniform(.045, .085), (RED, PNK, GOL, LEF)[i % 4], 8, d=2 if i % 2 else 1, sc=(1, .8, 1))
    m.box((0, .06, .1), (3.6, .12, 1.7), WOD, b=.01); m.box((0, .126, .1), (2.8, .012, 1.5), RED, b=.002); [m.col((s * 1.5, 1.2, 0), (.3, 2.4, .3)) for s in (-1, 1)]
def icebox(m):
    """Cold in September. It's guarded by day and by night."""
    m.box((0, .48, 0), (1.7, .84, .78), ENA, b=.03); m.box((0, .05, 0), (1.62, .10, .70), DRK, b=.01); [m.box((s * .42, .925, 0), (.80, .05, .76), ENA, b=.018) for s in (-1, 1)]; [m.box((s * .42, .965, -.28), (.22, .03, .05), STL, b=.008) for s in (-1, 1)]; m.box((0, .56, -.392), (1.2, .34, .004), BLU, b=0); m.box((.62, .16, -.392), (.30, .14, .006), DRK, b=0); m.tube([(.84, .16, .2), (1.02, .06, .3), (1.3, .03, .5)], .014, WIR, 6); m.col((0, .5, 0), (1.7, 1.0, .8))
def hoist(m):
    """The part of the pickup that Rurri would never sell."""
    m.ground = False; [m.tube([(s * .52, 0, .15), (s * .12, 1.62, .05)], .035, STL, 10) for s in (-1, 1)]; m.tube([(0, .1, -.72), (0, 1.60, -.02)], .03, STL, 10); m.box((0, 1.64, .42), (.09, .12, 1.45), GOL if False else Mat('paint', '#c9a02c', .1, .6, .8), b=.01); m.cyl((0, .62, -.42), .11, .22, DRK, 'x', 18, b=.02); m.tube([(.13, .62, -.42), (.24, .62, -.42), (.24, .84, -.42), (.34, .84, -.42)], .014, STL, 8); m.cyl((0, 1.60, 1.08), .06, .04, STL, 'x', 16)
def hook(m):
    m.ground = False; m.cyl((0, .55, 0), .008, 1.1, DRK, 'y', 6); m.box((0, .02, 0), (.07, .10, .05), Mat('paint', '#c9a02c', .1, .6, .8), b=.01); m.tube([(0, -.03, 0), (0, -.10, 0), (.045, -.15, 0), (.0, -.19, 0), (-.05, -.15, 0), (-.05, -.12, 0)], .013, STL, 8)
def shed7(m):
    """Keeps the sun off an engine that has never been so well looked after."""
    [m.cyl((x, 1.15, z), .05, 2.3, WOD, 'y', 10) for x in (-1.5, 1.5) for z in (-1.4, 1.4)]; [m.box((0, 2.30 + (.18 if z < 0 else 0), z), (3.3, .08, .09), WOD, b=.006) for z in (-1.4, 1.4)]; m.box((0, 2.44, 0), (3.5, .05, 3.3), Mat('planks', '#a98f62', 0, 1, .5), r=(-3.6, 0, 0), b=.01); m.box((0, .015, 0), (2.6, .03, 2.8), RED, b=.004); [m.col((x, 1.15, z), (.12, 2.3, .12)) for x in (-1.5, 1.5) for z in (-1.4, 1.4)]
def minigen(m):
    """Forty years younger than the engine, and a tenth of the size."""
    FR = Mat('paint', '#a8231c', .1, .5, .5); [m.tube([(s * .24, .04, -.34), (s * .24, .50, -.34), (s * .24, .50, .34), (s * .24, .04, .34), (s * .24, .04, -.34)], .018, FR, 8) for s in (-1, 1)]; [m.tube([(-.24, y, z), (.24, y, z)], .018, FR, 8) for y, z in ((.04, -.34), (.04, .34), (.50, -.34), (.50, .34))]
    m.box((0, .40, 0), (.42, .15, .56), Mat('paint', '#d8c23a', .1, .5, .4), b=.03); m.box((0, .19, -.10), (.30, .24, .28), DRK, b=.02); m.cyl((0, .19, .18), .13, .22, STL, 'z', 20, b=.01); m.cyl((.17, .24, -.12), .05, .10, STL, 'x', 14); m.cyl((0, .485, .12), .035, .03, DRK, 'y', 14); m.tube([(-.16, .26, .3), (-.30, .1, .42), (-.6, .03, .5), (-1.1, .02, .4)], .014, WIR, 6); m.col((0, .27, 0), (.5, .54, .7))
def _cone(m, c):
    m.ground = False; m.lathe([(.004, 0), (.034, .115), (.030, .118)], Mat('steel', '#c08a4a', 0, .9, .9), seg=14); m.ball((0, .135, 0), .040, Mat('fabric', c, 0, .5, .05), 14); m.ball((.006, .176, .004), .030, Mat('fabric', c, 0, .5, .05), 12, d=1)
def cone1(m): """Strawberry."""; _cone(m, '#e48a9c')
def cone2(m): """Vanilla. Somebody's been at the vanilla."""; _cone(m, '#efe3bf')
def rcap(m):
    """Forgotten on a rug, next to the third glass of tea."""
    C = Mat('fabric', '#6b6a44', 0, 1, .2); m.cyl((0, .035, 0), .105, .07, C, 'y', 26, b=.012); m.cyl((0, .085, .006), .118, .045, C, 'y', 26, b=.018); m.box((0, .016, -.13), (.16, .012, .10), Mat('polymer', '#17130f', 0, .4, .2), r=(8, 0, 0), b=.005); m.box((0, .052, -.106), (.035, .035, .008), Mat('steel', '#d8a83a', 1, .3, .1), r=(0, 0, 45), b=.002)
def garland(m):
    """For the front of a car that has something to be happy about."""
    m.ground = False; n = 34; r = np.random.default_rng(3); [m.ball((-.72 + 1.44 * i / n, .05 - .10 * math.sin(math.pi * i / n) + r.uniform(-.02, .02), r.uniform(-.04, .04)), r.uniform(.045, .07), (RED, WHT, PNK, GOL)[i % 4], 8, d=2 if i % 2 else 0) for i in range(n + 1)]; [m.box((s * .36, .02, .5), (.05, .008, 1.05), WHT, r=(0, s * 34, 0), b=.002) for s in (-1, 1)]
def platter(m):
    """Enough for two. They'd said that they weren't hungry."""
    m.ground = False; m.lathe([(.0, .0), (.20, .004), (.24, .026), (.245, .03), (.20, .012), (0, .010)], Mat('steel', '#c9ccd0', 1, .3, .1), seg=30); m.lathe([(.18, .010), (.15, .045), (.07, .078), (0, .084)], Mat('fabric', '#e6c274', 0, 1, .3), seg=24); [m.ball((.11 * math.cos(a), .06, .11 * math.sin(a)), .030, Mat('fabric', '#8a4a24', 0, .8, .2), 9) for a in (0, 1.2, 2.5, 3.8, 5.1)]
ALL = dict(minigen=minigen, cone1=cone1, cone2=cone2, rcap=rcap, garland=garland, platter=platter, tankeng=tankeng, fairy=fairy, fairy0=fairy0, lpole=lpole, warch=warch, icebox=icebox, hoist=hoist, hook=hook, shed7=shed7)
PACKS = {'parts7': list(ALL)}
