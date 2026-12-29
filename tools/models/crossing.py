"""July 23, 2013: what floats, what sinks, and breakfast."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from craft import *
PNT = lambda c, **k: Mat('paint', c, *(k.get('a', (.05, .8, .5)))); BLKF = Mat('flat', '#141516', 0, .6, 0); OAKP = Mat('planks', '#7a5230', 0, .7, .1); GILT = Mat('steel', '#d8ae4e', 1, .32, .05); SILV = Mat('steel', '#c9ccd0', 1, .22, .05); CHN = Mat('polymer', '#efeade', 0, .28, .02); RUBD = Mat('polymer', '#2f3630', 0, 1.0, .25, tint=1); WPL = Mat('planks', '#8d7655', 0, .95, .6); LGT = Mat('flat', '#ffd9a0', 0, .5, 0, emis=1); WIN = Mat('flat', '#1d262b', .5, .10, 0); TYR = Mat('polymer', '#1d1f20', 0, 1, .3)
def paddle(m, a, b, side=1):
    a, b = np.array(a, float), np.array(b, float); m.tube([tuple(a), tuple(b)], .018, OAKP, 6); d = b - a; d /= np.linalg.norm(d); c = b + d * .22; m.tube([tuple(b - d * .04), tuple(b + d * .08), tuple(b + d * .34), tuple(b + d * .46)], [.02, .062, .078, .05], OAKP, 6)
def raft(m):
    """Eight men, six paddles, one motor that nobody is allowed to start. Forward is -Z."""
    m.smooth = 50; m.ground = False; L = 2.75; W = .82; Y = .30
    P = [(.10, Y + .26, -L), (.44, Y + .20, -L + .22), (.72, Y + .10, -L + .66), (W, Y + .02, -L + 1.25), (W, Y, 0), (W, Y, L - .35), (W * .98, Y + .02, L), (W * .97, Y + .03, L + .30)]
    for sx in both(m):
        m.tube(P, [.17, .205, .23, .24, .24, .24, .20, .05], RUBD, 18, d=2); m.tube([(p[0] + .20, p[1] + .03, p[2]) for p in P[2:7]], .028, RUB, 6, d=1); m.tube([(W + .245, Y + .15 - .06 * (i % 2), -1.7 + i * .42) for i in range(9)], .011, Mat('fabric', '#b9ad8a', 0, 1, 0), 5, d=1); [m.cyl((W + .21, Y + .13, -1.7 + i * .84), .035, .03, RUB, 'x', 10, d=1) for i in range(5)]
        for z in (-1.0, .05, 1.1): m.cyl((W - .02, Y + .245, z), .045, .02, BLKF, 'y', 10, d=1)
    m.tube([(-W, Y - .04, -.95), (0, Y - .02, -.95), (W, Y - .04, -.95)], .15, RUBD, 14); m.tube([(-W, Y - .04, .62), (0, Y - .02, .62), (W, Y - .04, .62)], .15, RUBD, 14)
    m.slab(-.70, .06, -L + .75, .70, .12, L - .1, WPL, cell=.9); m.box((0, Y + .06, L - .02), (1.42, .46, .06), WPL, b=.01)
    # the motor, tilted up and wrapped in a blanket so that nobody hears it being quiet
    m.box((0, Y + .52, L + .12), (.30, .34, .40), RUBD, b=.09); m.cyl((0, Y + .10, L + .16), .045, .7, STL, 'y', 10, d=1); m.tube([(0, Y + .55, L - .1), (.04, Y + .58, L - .55)], .02, BLKF, 8, d=1); m.box((0, Y + .60, L + .10), (.36, .22, .46), Mat('fabric', '#6a6247', 0, 1, .2), b=.10, d=1)
    m.box((.34, .28, L - .55), (.26, .30, .38), Mat('paint', '#8c3324', .05, 1, .6), b=.05, d=1); m.tube([(-.4, .17, -.2), (-.2, .19, -.35), (.1, .17, -.25), (0, .19, -.05), (-.3, .18, -.02)], .022, Mat('fabric', '#b9ad8a', 0, 1, 0), 6, d=1)
    m.col((0, .28, 0), (2.0, .50, 5.4))
    for i, (x, z) in enumerate([(-.62, -1.35), (.62, -1.35), (-.62, -.35), (.62, -.35), (-.62, .95), (.62, .95), (.0, 1.85)]): m.sock(f'bench{i}', (x, .60, z))
def paddle1(m):
    """In somebody's hands: the grip is at the origin, the blade toward -Z."""
    m.smooth = 50; m.ground = False; m.cyl((0, 0, .02), .024, .12, OAKP, 'x', 10); m.tube([(0, 0, .02), (0, 0, -.95)], .017, OAKP, 8, d=2); m.prism([(.02, -.95), (.085, -1.05), (.10, -1.38), (.06, -1.46), (-.06, -1.46), (-.10, -1.38), (-.085, -1.05), (-.02, -.95)], .022, OAKP, axis='y', b=.006)
def whiteflag(m):
    """The Supreme tablecloth, on an oar. It has a fold down the middle and a small tea stain."""
    m.smooth = 50; m.cyl((0, 1.5, 0), .024, 3.0, OAKP, 'y', 10); C = Mat('fabric', '#efece2', 0, 1.0, .1); T = Mat('fabric', '#9b7a4e', 0, 1, .2)
    m.prism([(-.012, 1.62), (.35, 1.58), (.70, 1.66), (1.10, 1.60), (1.42, 1.68), (1.42, 2.84), (1.08, 2.78), (.72, 2.86), (.34, 2.80), (-.012, 2.86)], .012, C, axis='z', b=0); [m.box((x, 2.22, .009), (.012, 1.16, .006), Mat('fabric', '#cfcabb', 0, 1, .1), b=0, d=1) for x in (.47, .94)]; m.box((.20, 1.86, .010), (.11, .09, .004), T, b=0, d=1)
def ferry(m):
    """Built in Port Said in 1979. Thirty cars, or one brigade that has changed its mind. Double ended, so it never has to turn around. Deck at 1.35 m."""
    G = Mat('paint', '#2f6a4a', .05, 1.0, 1.1); C = Mat('paint', '#e4dcc4', .05, .95, .9); D = Mat('steel', '#565b58', .25, 1.2, 1.1); R = Mat('paint', '#8f3426', .05, 1.05, 1.1); m.smooth = 34; m.ground = False; L = 17.0; W = 5.4; Y = 1.35
    # hull: a long tray with sloping ends
    m.prism([(-L - .8, Y - .30), (-L + 3.2, -.95), (L - 3.2, -.95), (L + .8, Y - .30), (L + .8, Y - .06), (-L - .8, Y - .06)], W * 2, R, axis='x', b=.04); m.slab(-W, Y - .10, -L - .6, W, Y, L + .6, D, cell=2.2, col=False)
    for sx in both(m):
        m.box((W + .02, Y - .42, 0), (.10, .60, 2 * L - 1.4), G, b=.03); m.box((W + .09, Y - .20, 0), (.12, .14, 2 * L - .8), TYR, b=.03, d=1); [m.cyl((W + .20, Y - .50, z), .42, .22, TYR, 'x', 16, b=.05, d=1) for z in np.arange(-13.5, 14, 4.5)]
        m.prism([(-L + 1.2, Y), (-L + 2.2, Y + 1.15), (L - 2.2, Y + 1.15), (L - 1.2, Y)], .10, G, (W - .05, 0, 0), axis='x', b=.015); m.box((W - .05, Y + 1.18, 0), (.20, .07, 2 * L - 4.4), C, b=.02, d=1); [m.box((W - .15, Y + .58, z), (.10, 1.1, .10), G, b=.01, d=1) for z in np.arange(-14, 15, 2)]
        rail(m, [(W - .05, Y + 1.18, -L + 2.3), (W - .05, Y + 1.18, -7.2)], .50, 2.2, C); rail(m, [(W - .05, Y + 1.18, 7.2), (W - .05, Y + 1.18, L - 2.3)], .50, 2.2, C)
    # both ramps, half lowered, with their chains
    for s in (1, -1):
        with m.at(0, Y - .06, s * (L + .7), rx=s * -4.4): m.slab(-4.3, -.10, -1.9 + s * 1.9, 4.3, .06, 1.9 + s * 1.9, D, cell=1.8, col=False); [m.box((x, .09, s * 1.9), (.10, .06, 3.6), STL, b=0, d=0) for x in np.arange(-3.6, 3.7, .9)]
        for sx in both(m): m.box((4.7, Y + 1.5, s * (L - .4)), (.28, 3.0, .34), G, b=.03); m.tube([(4.7, Y + 2.9, s * (L - .4)), (4.35, Y + .35, s * (L + 3.9))], .03, STL, 6, d=1); m.cyl((4.7, Y + 3.12, s * (L - .4)), .10, .18, LGT if s > 0 else Mat('flat', '#ff5a3a', 0, .5, 0, emis=1), 'y', 10, d=1)
    # wheelhouse on legs over the starboard side, a funnel, a life raft and the only curtain on the canal
    X = 3.7
    m.box((X + .55, Y + 1.5, 0), (1.9, 3.0, 7.0), C, b=.05); [m.box((X - .41, Y + 1.0, z), (.05, 1.9, .85), G, b=.02, d=1) for z in (-2.2, 2.2)]; [m.cyl((X - .42, Y + 1.75, z), .20, .05, WIN, 'x', 16, d=1) for z in (-.9, .9)]; m.box((X + .3, Y + 3.08, 0), (3.0, .14, 7.6), G, b=.03)
    m.box((X + .2, Y + 4.25, 0), (2.4, 2.2, 3.2), C, b=.05); [m.box((X + .2, Y + 4.62, s * 1.61), (2.0, .80, .05), WIN, b=.01, d=1) for s in (1, -1)]; [m.box((X + .2 + s * 1.21, Y + 4.62, 0), (.05, .80, 2.8), WIN, b=.01, d=1) for s in (1, -1)]; m.box((X + .2, Y + 5.42, 0), (3.0, .13, 4.0), G, b=.03); m.box((X + .2, Y + 4.70, 1.56), (1.9, .55, .02), Mat('fabric', '#c9803a', 0, 1, .1), b=0, d=1)
    m.cyl((X + .7, Y + 4.4, 2.6), .42, 2.6, G, 'y', 20, b=.04); m.cyl((X + .7, Y + 5.55, 2.6), .43, .34, C, 'y', 20, d=1); m.cyl((X + .7, Y + 5.72, 2.6), .34, .06, BLKF, 'y', 18, d=1); m.cyl((X + .7, Y + 3.45, -2.7), .32, 1.1, C, 'z', 16, d=1); rail(m, [(X - 1.15, Y + 3.15, 1.7), (X - 1.15, Y + 3.15, 3.7), (X + 1.75, Y + 3.15, 3.7)], .9, 1.4, C); rail(m, [(X - 1.15, Y + 3.15, -1.7), (X - 1.15, Y + 3.15, -3.7), (X + 1.75, Y + 3.15, -3.7)], .9, 1.4, C)
    m.cyl((X + .2, Y + 7.2, .4), .05, 3.5, C, 'y', 10, d=1); m.box((X + .2, Y + 7.6, .4), (1.6, .06, .06), C, b=.01, d=1); m.cyl((X + .2, Y + 8.95, .4), .09, .16, LGT, 'y', 10, d=1); ant(m, (X - .7, Y + 5.45, -1.2), 2.6)
    for z in (-3.1, 3.1): m.tube([(X - .46 + .03 * math.cos(a) * 0, Y + 2.25 + .32 * math.sin(a), z * .0 + (1 if z > 0 else -1) * 1.55 + .32 * math.cos(a)) for a in np.linspace(0, 6.284, 19)], .065, Mat('paint', '#d8542e', 0, .9, .3), 8, d=1)
    # benches along the port side, one left-behind bicycle worth of nothing, and wheel chocks
    for z in (-9, -4.5, 0, 4.5, 9): m.box((-4.6, Y + .44, z), (.46, .06, 2.6), WPL, b=.01, d=1); [m.box((-4.6, Y + .20, z + q), (.40, .44, .06), G, b=.01, d=1) for q in (-1.1, 1.1)]
    for x in (-2.6, 0, 2.6 - 1.3): [m.box((x, Y + .005, z), (.12, .012, 1.5), Mat('flat', '#e8dcb0', 0, .9, 0), b=0, d=0) for z in np.arange(-14, 15, 3.2)]
    m.col((0, .2, 0), (W * 2, 2.3, 2 * L + 1.2)); [m.col((s * (W - .05), Y + .6, 0), (.2, 1.2, 2 * L - 3)) for s in (1, -1)]; m.col((X + .55, Y + 1.5, 0), (1.9, 3.2, 7.0)); m.col((X + .2, Y + 4.3, 0), (2.4, 2.3, 3.2))
    n = 0
    for z in (9, 4.5, 0, -4.5, -9):
        for q in (-.85, 0, .85): m.sock(f'bench{n}', (-4.6, Y + .47, z + q)); n += 1
    m.sock('wheel', (X + .2, Y + 3.2, -.8)); m.sock('smoke', (X + .7, Y + 5.9, 2.6), (0, 1, 0)); m.sock('sign', (X - .43, Y + 2.72, 0), (-1, 0, 0))
def cloche(m, z=0):
    m.lathe([(.215, .02), (.215, .035), (.20, .04), (.195, .09), (.15, .155), (.07, .185), (0, .19)], SILV, seg=30); m.lathe([(0, .205), (.018, .205), (.024, .222), (.014, .24), (0, .243)], GILT, seg=14, d=1); m.lathe([(0, .0), (.235, .0), (.25, .012), (.235, .018), (0, .018)], SILV, seg=30)
def cup(m, x, z, y):
    m.lathe([(0, 0), (.070, 0), (.078, .010), (.03, .012), (0, .012)], CHN, (x, y, z), seg=18); m.lathe([(0, .012), (.026, .012), (.040, .040), (.044, .072), (.040, .072), (.036, .042), (.0, .024)], CHN, (x, y, z), seg=18); m.tube([(x + .042, y + .06, z), (x + .068, y + .055, z), (x + .064, y + .030, z), (x + .038, y + .030, z)], .005, GILT, 6, d=1)
def breakfast(m):
    """The Supreme Breakfast Service: a trunk with plush, china with a mustache, an egg cup, and a bell for more."""
    PL = Mat('fabric', '#7d1a14', 0, .95, .05); m.col((0, .22, 0), (.92, .46, .60)); m.box((0, .02, 0), (.92, .04, .60), OAKP, b=.004); [m.box((0, .20, s * .29), (.92, .36, .024), OAKP, b=.004) for s in (-1, 1)]; [m.box((s * .448, .20, 0), (.024, .36, .60), OAKP, b=.004) for s in (-1, 1)]; m.box((0, .24, 0), (.86, .20, .55), PL, b=.02)
    with m.at(0, .38, -.30, rx=-68): m.box((0, .28, 0), (.92, .60, .030), OAKP, b=.004); m.box((0, .28, .020), (.86, .54, .016), PL, b=.006); star(m, (0, .30, .032), .12, GILT, 'z')
    [m.box((sx * .43, .36, sz * .28), (.05, .05, .05), GILT, b=.012, d=1) for sx in (-1, 1) for sz in (-1, 1)]; m.box((0, .30, .305), (.10, .10, .014), GILT, b=.006, d=1); [m.tube([(sx * .462, .26, -.08), (sx * .50, .24, -.07), (sx * .50, .24, .07), (sx * .462, .26, .08)], .010, GILT, 6, d=1) for sx in (-1, 1)]
    with m.at(-.17, .345, .0): cloche(m)
    cup(m, .17, .13, .345); cup(m, .33, .13, .345); m.lathe([(0, 0), (.030, 0), (.010, .012), (.010, .030), (.028, .044), (.030, .062), (.024, .062), (0, .04)], CHN, (.17, .345, -.09), seg=16); m.ball((.17, .415, -.09), .024, Mat('polymer', '#d9b48c', 0, .6, .05), 12, sc=(1, 1.3, 1)); m.lathe([(0, 0), (.050, 0), (.048, .012), (.034, .05), (.012, .062), (.010, .10), (0, .104)], GILT, (.32, .345, -.10), seg=18)
def megaphone(m):
    """One loudspeaker, turned down as far as it goes, on a tripod with a blanket over it."""
    m.cyl((0, .80, 0), .022, 1.3, STL, 'y', 10); [m.tube([(0, .55, 0), (math.sin(a) * .42, .01, math.cos(a) * .42)], .016, STL, 6) for a in (0, 2.09, 4.19)]; HRN = Mat('paint', '#8f9385', .1, .8, .5)
    with m.at(0, 1.50, 0, rx=4): m.lathe([(.05, .30), (.06, .10), (.09, -.05), (.17, -.22), (.30, -.36), (.31, -.37), (.29, -.37), (.16, -.20), (.07, -.02), (0, .02)], HRN, axis='z', seg=28); m.cyl((0, 0, .30), .085, .20, BLKF, 'z', 18, b=.02); m.box((0, .10, .08), (.40, .05, .52), Mat('fabric', '#6a6247', 0, 1, .2), b=.02, d=1); [m.box((s * .20, -.06, .08), (.03, .34, .50), Mat('fabric', '#6a6247', 0, 1, .2), b=.012, d=1, r=(0, 0, s * -8)) for s in (-1, 1)]
    m.tube([(0, 1.45, .36), (.05, .8, .25), (.02, .02, .3), (.5, .015, .5)], .008, BLKF, 6, d=1); m.box((.62, .11, .52), (.34, .22, .24), PNT('#4b5536'), b=.02); [m.cyl((.52 + i * .09, .16, .395), .018, .03, BLKF, 'z', 10, d=1) for i in range(3)]
PACKS = {'crossing': ['raft', 'ferry', 'paddle1', 'whiteflag'], 'breakfast': ['breakfast', 'megaphone']}
ALL = {k: globals()[k] for v in PACKS.values() for k in v}
