"""What the five side operations need: an airline for people with falcons, tanks made of air, lost mail, and money in the shape of one man."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from buildings import *
from vehicles import star
from soldiers import OCP
PNT = lambda c, w=.12, r=.45: Mat('paint', c, .05, r, w); FLT = lambda c, r=.8: Mat('flat', c, 0, r, 0); FAB = lambda c: Mat('fabric', c, 0, 1, 0); GLO = lambda c: Mat('flat', c, 0, .5, 0, emis=1); GLD = Mat('steel', '#d8a840', 1, .24, .03); CHR = Mat('steel', '#c3c8cc', 1, .25, .05); BLK = FLT('#131417', .6); RUB = Mat('polymer', '#26272a', 0, .95, .3); VEL = Mat('fabric', '#7a1230', 0, .8, 0); LEA = Mat('fabric', '#5a3420', 0, .7, .1)
WHI = PNT('#f3f1ec', .08, .35); MAR = PNT('#6a1238', .06, .35); PANE = Mat('polymer', '#151b22', .2, .12, 0)
def keep(m, f):
    """Drops the faces of the last part whose middle does not pass."""
    V, F, *rest = m.parts[-1]; m.parts[-1] = (V, [q for q in F if f(*V[list(q)].mean(0))], *rest)
def crest(m, c, k, mat, d, side):
    """A falcon's head in profile, as on the tail of an airline that knows its passengers. Looks toward -Z."""
    P = [(-1.0, .10), (-.86, .34), (-.55, .62), (-.10, .74), (.35, .62), (.66, .30), (.80, -.12), (1.05, -.62), (1.0, -1.0), (.40, -.92), (-.05, -1.0), (-.02, -.62), (-.20, -.30), (-.52, -.16), (-.80, -.22), (-.96, -.34), (-.90, -.10)]
    m.prism([(z * k, y * k) for z, y in P][::-1] if side > 0 else [(z * k, y * k) for z, y in P], d, mat, c, axis='x', b=0, seg=1, d=1)
def airliner(m):
    """Coo Tar Air's flagship: 56 m, two engines, one owner. Nose toward -Z, front left door open."""
    R, Y = 2.95, 5.35; m.smooth = 40
    prof = [(0, -27.6), (.55, -27.3), (1.25, -26.3), (1.95, -24.8), (2.52, -22.9), (2.84, -20.6), (R, -18.0)] + [(R, z) for z in range(-15, 13, 3)] + [(2.86, 15.5), (2.55, 19.0), (2.05, 22.5), (1.40, 25.6), (.75, 28.2), (.35, 29.2), (0, 29.4)]; N = 48 if m.lod < 2 else 20
    low = lambda x, y, z: (y - Y) < -1.05 + max(0, (z - 10) * .16)
    m.lathe(prof, WHI, (0, Y, 0), 'z', N); keep(m, lambda x, y, z: not low(x, y, z) and not (z < -23.0 and z > -25.6 and y > Y + .75 and y < Y + 1.75) and not (x < 0 and -20.6 < z < -18.0 and y < Y + 1.35 and y > Y - 1.2 and abs(x) > 2))
    m.lathe(prof, MAR, (0, Y, 0), 'z', N); keep(m, low); m.lathe([(r + .012, z) for r, z in prof if -21 < z < 20], GLD, (0, Y, 0), 'z', N, d=1); keep(m, lambda x, y, z: -1.12 + max(0, (z - 10) * .16) < y - Y < -.72 + max(0, (z - 10) * .16) and not (x < 0 and -20.6 < z < -18.0))
    m.lathe([(r * .992, z) for r, z in prof[1:6]], PANE, (0, Y, 0), 'z', N, d=1); keep(m, lambda x, y, z: z < -22.6 and Y + .55 < y < Y + 1.95)
    for sx in both(m):
        for i in range(74):
            z = -16.4 + i * .52
            if 27 < i < 30 or (sx < 0 and False): continue
            m.box((2.885, Y + .62, z), (.05, .40, .27), PANE, r=(0, 0, 12), b=.01, seg=1, d=1)
        for z in (-1.9, 16.6): m.box((2.86 if z < 10 else 2.72, Y + .15, z), (.05, 2.0, 1.1), WHI, r=(0, 0, 3), b=.03, seg=1, d=1)
        # wing, winglet, engine
        m.prism([(1.8, -6.6), (8.6, -2.2), (24.6, 7.6), (25.2, 9.3), (10.2, 4.6), (1.8, 4.9)], .62, WHI, (0, 4.1, 0), axis='y', r=(0, 0, 4.2), b=.16, seg=2); m.prism([(7.9, 5.6), (9.7, 7.6), (9.7, 9.0), (9.1, 9.1)], .16, MAR, (24.6, 0, 0), axis='x', r=(0, 0, -14), b=.03, seg=1, d=1) if False else None
        with m.at(24.7, 5.75, 8.3, 0, 0, -16): m.prism([(-1.0, 0), (.5, 2.5), (1.25, 2.5), (1.0, 0)], .14, GLD, axis='x', b=.03, seg=1, d=1)
        ex, ey, ez = 9.0, 2.75, -4.4; m.lathe([(1.28, -2.3), (1.58, -2.34), (1.72, -1.9), (1.74, .2), (1.50, 2.2), (1.24, 2.5), (1.10, 2.5)], WHI, (ex, ey, ez), 'z', 32); m.lathe([(1.30, -2.1), (1.30, -2.36), (1.50, -2.42), (1.68, -2.16), (1.69, -1.98)], GLD, (ex, ey, ez), 'z', 32, d=1); m.cyl((ex, ey, ez - 1.6), 1.31, .06, FLT('#0d0f12'), 'z', 30); m.lathe([(.42, 0), (.30, .42), (0, .72)], CHR, (ex, ey, ez - 1.6), 'z', 16, r=(180, 0, 0), d=1); [m.box((ex + math.cos(a) * .82, ey + math.sin(a) * .82, ez - 1.66), (.95, .16, .03), Mat('steel', '#5b6168', .8, .4, .1), r=(24, 0, math.degrees(a)), b=0, seg=1, d=1) for a in np.linspace(0, 2 * math.pi, 18, endpoint=False)]; m.lathe([(.85, 2.2), (.6, 3.2), (0, 3.9)], Mat('steel', '#6d6a66', .9, .5, .3), (ex, ey, ez), 'z', 20, d=1); m.box((ex, ey + 1.75, ez + .9), (.32, 1.1, 4.2), WHI, b=.1, seg=1, d=1); m.col((ex, ey, ez), (3.2, 3.3, 5))
        # tail and gear
        m.prism([(.6, 22.0), (9.8, 27.6), (9.8, 29.4), (.6, 27.4)], .34, WHI, (0, 6.1, 0), axis='y', r=(0, 0, 5), b=.08); m.box((3.0, 2.35, 2.2), (.28, 2.2, .3), CHR, b=.03, seg=1, d=1)
        for z in (1.4, 2.95):
            for dx in (-.42, .42): m.cyl((3.0 + dx, .64, z), .64, .42, RUB, 'x', 20, b=.1, d=1); m.cyl((3.0 + dx, .64, z), .3, .44, CHR, 'x', 14, b=.02, d=1)
        m.col((3.0, 1.2, 2.2), (1.6, 2.4, 3)); m.cyl((.32, .46, -21.4), .46, .3, RUB, 'x', 18, b=.07, d=1)
    m.box((0, 1.7, -21.4), (.22, 2.0, .24), CHR, b=.03, seg=1, d=1); m.prism([(17.4, 7.6), (23.8, 16.4), (28.6, 16.4), (27.6, 6.6)], .46, MAR, axis='x', b=.1); [crest(m, (s * .245, 12.6, 25.4), 2.0, GLD, .03, s) for s in (-1, 1)]
    m.box((0, 3.05, 0), (4.6, 1.2, 13.5), MAR, b=.5, seg=3, d=2)
    # the open door, with somebody's living room behind it
    x = -2.0; IN = Mat('fabric', '#d9c39a', 0, .8, 0); m.slab(-2.86, Y - 1.12, -20.5, 1.2, Y - 1.05, -18.0, {'*': Mat('fabric', '#7a1230', 0, .9, 0)}, col=False, d=1); m.slab(1.1, Y - 1.1, -20.5, 1.2, Y + 1.3, -18.0, {'*': IN}, col=False, d=1); m.slab(-2.6, Y - 1.1, -20.6, 1.2, Y + 1.3, -20.5, {'*': IN}, col=False, d=1); m.slab(-2.6, Y - 1.1, -18.0, 1.2, Y + 1.3, -17.9, {'*': IN}, col=False, d=1); m.slab(-2.4, Y + 1.3, -20.5, 1.2, Y + 1.38, -18.0, {'*': GLO('#ffe2ae')}, col=False, d=1); m.box((.2, Y - .1, -19.3), (.7, .5, 1.6), GLD, b=.06, seg=2, d=1); m.ball((.2, Y + .5, -19.3), .22, GLO('#ffd9a0'), 14, d=1)
    m.box((-3.1, Y + .06, -21.5), (.09, 2.3, 1.15), WHI, b=.04, seg=2, d=1); m.sock('door', (-2.95, Y - 1.05, -19.25), (-1, 0, 0)); m.sock('name', (-2.97, Y + 1.5, -8), (-1, 0, 0)); m.sock('name2', (2.97, Y + 1.5, -8), (1, 0, 0)); m.sock('engine', (9, 2.75, -6.8)); m.sock('seat', (-2.95, Y + .62, -14))
    m.col((0, 5.35, 0), (5.2, 4.6, 44)); m.col((0, 5.6, -23.6), (3.8, 3.6, 4)); m.col((0, 6, 24), (2.8, 3, 7)); m.col((0, 1.2, -21.4), (1.0, 2.4, 1)); m.col((14, 5.1, 2.6), (22, .7, 6)); m.col((-14, 5.1, 2.6), (22, .7, 6))
BRW, DRK_, CRM, BRO, YEL = FLT('#6b4c33'), FLT('#3a2a20'), FLT('#eadfc8'), FLT('#8a6545'), FLT('#d9a92e', .5)
def head(m, y, z, hood):
    m.ball((0, y, z), .052, CRM, 18, sc=(.94, 1, 1.08)); m.ball((0, y + .014, z + .008), .052, BRW, 18, sc=(.96, .92, 1.06)); 
    if hood: m.ball((0, y + .004, z - .004), .059, MAR, 18, sc=(.96, .96, 1.06)); m.cyl((0, y + .066, z), .010, .03, GLD, 'y', 10, d=1); [m.tube([(0, y + .08, z), (dx, y + .125, z + .012), (dx * 1.7, y + .15, z + .03)], .006, FLT(c), 5, d=1) for dx, c in ((-.02, '#d8a840'), (0, '#e9e1cf'), (.02, '#d8a840'))]
    else:
        for sx in both(m): m.ball((.040, y + .012, z - .026), .0135, YEL, 10, d=1); m.ball((.0435, y + .012, z - .028), .0108, BLK, 10, d=1); m.box((.038, y - .022, z - .026), (.012, .04, .014), DRK_, r=(8, 0, 8), b=.004, seg=1, d=1)
    m.ball((0, y - .002, z - .052), .016, YEL, 10, d=1); m.lathe([(.0145, 0), (.0125, .014), (.007, .026), (0, .032)], FLT('#4a4d55', .4), (0, y - .006, z - .056), 'z', 10, r=(-32 + 180, 0, 0), d=1)
def perched(m, hood=False):
    """Stands at the origin with its toes over the edge of whatever it is on. Looks toward -Z."""
    m.ground = False
    with m.at(0, .225, .02, 14): m.ball((0, 0, 0), .10, CRM, 22, sc=(.86, 1.32, .92)); m.ball((0, .02, .022), .10, BRW, 22, sc=(.90, 1.30, .90)); m.ball((0, .085, -.012), .074, CRM, 16, sc=(1, .9, .95)); [m.ball((math.sin(a) * .078, h, -math.cos(a) * (.090 - abs(h) * .12)), .0062, BRO, 6, d=1, sc=(.8, 1.7, .5)) for k, h in enumerate((-.075, -.045, -.015, .015, .045)) for a in np.linspace(-.75, .75, 6 if k % 2 else 5)]
    head(m, .395, -.012, hood)
    for sx in both(m):
        with m.at(.080, .25, .030, 15, -7, -9):
            for i, (dy, L, c) in enumerate(((0, .20, BRW), (-.045, .24, BRO), (-.09, .27, DRK_))): m.prism([(-.045 + i * .008, .115 + dy), (.052, .095 + dy), (.060, dy - L * .55), (.030 + i * .008, dy - L)], .014, c, (.008 - i * .005, 0, 0), axis='x', b=.004, seg=1, d=1 if i else 2)
        m.cyl((.034, .072, -.006), .017, .10, CRM, 'y', 10, r2=.030, d=1); m.cyl((.034, .022, -.010), .0085, .045, YEL, 'y', 8, d=1); m.cyl((.034, .034, -.010), .0125, .016, LEA, 'y', 10, d=1); [m.tube([(.034, .006, -.010), (.034 + dx, .008, -.040), (.034 + dx * 1.25, -.010, -.056)], .0055, YEL, 6, d=1) for dx in (-.018, 0, .018)]; m.tube([(.034, .03, .002), (.05, -.03, .03), (.045, -.09, .035)], .003, LEA, 5, d=1)
    m.prism([(-.028, .16), (.028, .16), (.036, -.09), (-.036, -.09)], .012, BRO, (0, .0, .085), axis='z', r=(-12, 0, 0), b=.003, seg=1); [m.box((0, -.02 - i * .03, .092 + i * .006), (.066, .008, .012), CRM, r=(-12, 0, 0), b=0, d=1) for i in range(3)]
def falcon(m): perched(m)
def falconhood(m): perched(m, True)
def falconfly(m):
    """Wings out. Nose toward -Z."""
    m.ground = False; m.ball((0, 0, .02), .075, CRM, 20, sc=(.95, .85, 2.2)); m.ball((0, .014, .03), .075, BRW, 20, sc=(.97, .85, 2.15))
    with m.at(0, .012, -.17, 0): head(m, 0, 0, False)
    for sx in both(m):
        with m.at(.05, .02, -.03, 0, 0, 7):
            m.prism([(0, -.075), (.20, -.135), (.36, -.09), (.40, .02), (.24, .085), (0, .11)], .018, BRW, axis='y', b=.005, seg=1)
            for i in range(8): a = i / 7; m.prism([(-.016, 0), (.016, 0), (.012, .26 + .07 * math.sin(a * 3)), (-.004, .29 + .07 * math.sin(a * 3))], .006, DRK_ if i % 2 else BRO, (.385 - a * .11, .002 - i * .0008, -.075 + a * .10), axis='y', r=(0, 66 - a * 52, 0), b=0, seg=1, d=1)
            m.prism([(.03, -.055), (.20, -.10), (.33, -.06), (.22, .05), (.03, .07)], .006, CRM, (0, -.012, 0), axis='y', b=0, seg=1, d=1)
        m.tube([(.03, -.05, .06), (.034, -.085, .10), (.03, -.09, .13)], .008, YEL, 6, d=1); m.tube([(.03, -.07, .10), (.035, -.11, .20), (.03, -.13, .28)], .003, LEA, 5, d=1)
    for i in range(5): m.prism([(-.018, 0), (.018, 0), (.022, .20), (-.022, .20)], .006, BRO if i % 2 else DRK_, (0, .006 - i * .001, .15), axis='y', r=(0, (i - 2) * 9, 0), b=0, seg=1, d=1)
def perch(m):
    """A block perch: a turned post, a padded top, and an opinion of the furniture around it."""
    m.lathe([(.17, 0), (.17, .02), (.05, .05), (.032, .12), (.048, .20), (.030, .30), (.055, .40), (.10, .44), (.10, .46)], GLD, seg=22); m.cyl((0, .485, 0), .105, .06, FAB('#1f5a3a'), 'y', 22, b=.02); m.tube([(.115 * math.cos(a), .455, .115 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 18, endpoint=False)], .007, GLD, 6, closed=True)
def rail(m, z0, n, dz):
    for i in range(n): z = z0 + i * dz; m.cyl((0, 1.02, z), .022, .36, GLD, 'y', 12, d=1); m.cyl((0, 1.215, z), .095, .06, FAB('#1f5a3a'), 'y', 18, b=.02)
def falcart(m):
    """Five padded seats, in one row, all of them first class."""
    m.box((0, .50, 0), (1.30, .10, 3.3), GLD, b=.02); m.box((0, .70, 0), (1.12, .30, 3.05), VEL, b=.05, seg=2); m.box((0, .86, 0), (1.18, .05, 3.12), GLD, b=.015, seg=1, d=1); [m.cyl((x, .24, z), .24, .15, RUB, 'x', 18, b=.04) for x in (-.55, .55) for z in (-1.15, 1.15)]; [m.cyl((x * 1.16, .24, z), .13, .02, GLD, 'x', 14, d=1) for x in (-.55, .55) for z in (-1.15, 1.15)]; rail(m, -1.2, 5, .6)
    for x in (-.60, .60):
        for z in (-1.52, 1.52): m.cyl((x, 1.55, z), .022, 1.42, GLD, 'y', 10, d=1); m.ball((x, 2.36, z), .05, GLD, 12, d=1)
    m.prism([(-.66, 2.24), (0, 2.56), (.66, 2.24), (.66, 2.20), (0, 2.52), (-.66, 2.20)], 3.3, MAR, axis='z', b=.004, seg=1); [m.ball((x, 2.19, -1.6 + i * .2), .03, GLD, 8, d=1) for x in (-.66, .66) for i in range(17)]; m.tube([(0, .45, -1.65), (0, .40, -2.35)], .03, CHR, 8); m.col((0, .7, 0), (1.3, 1.1, 3.3)); [m.sock(f'p{i}', (0, 1.245, -1.2 + i * .6)) for i in range(5)]
def goldtug(m):
    """A baggage tractor that somebody has been asked to make more suitable."""
    m.box((0, .62, .15), (1.34, .62, 2.5), WHI, b=.08, seg=3); m.box((0, .98, -.75), (1.30, .16, .8), MAR, b=.05, seg=2); m.box((0, .58, -1.14), (1.1, .34, .06), GLD, b=.02, seg=1, d=1); [m.cyl((x, .66, -1.16), .10, .06, GLO('#fff2cf'), 'z', 16, d=1) for x in (-.45, .45)];     m.box((0, 1.05, .62), (1.0, .16, .5), VEL, b=.05, seg=2); m.box((0, 1.38, .92), (1.0, .55, .14), VEL, b=.05, seg=2); m.tube([(0, .95, -.25), (0, 1.32, .02)], .025, BLK, 8); m.tube([(.17 * math.cos(a), 1.33 + .10 * math.sin(a), .03 + .14 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 16, endpoint=False)], .016, GLD, 6, closed=True)
    for x in (-.60, .60): m.tube([(x, .95, -.35), (x, 2.0, -.25)], .025, GLD, 8, d=1); m.tube([(x, .95, 1.2), (x, 2.0, 1.15)], .025, GLD, 8, d=1)
    m.box((0, 2.03, .45), (1.42, .06, 1.7), MAR, b=.02, seg=2); m.lathe([(.07, 0), (.07, .05), (.05, .09), (0, .10)], GLO('#ffb03a'), (0, 2.06, .4), 'y', 14, d=1); m.col((0, .8, .1), (1.34, 1.0, 2.5)); m.sock('driver', (-.05, 1.86, .60)); m.sock('hitch', (0, .42, 1.45))
    for i, z in enumerate((-.72, .92)):
        for s, x in (('L', -.58), ('R', .58)): m.node(f'w{s}{i}', (x, .34, z)); m.cyl((x, .34, z), .34, .24, RUB, 'x', 20, b=.05); m.cyl((x * 1.22, .34, z), .17, .02, GLD, 'x', 16, d=1); m.box((x * 1.24, .34, z), (.02, .22, .05), WHI, b=0, d=1)
    m.use('root')
def trunks(m):
    """Matching luggage. There are forty more."""
    m.aomin = .4; rng = np.random.default_rng(5); L = [(-.62, 0, 0, 1.1, .46, .62), (.62, 0, .05, 1.0, .52, .6), (-.55, .46, .02, .95, .36, .55), (.6, .52, 0, .8, .30, .5), (-.5, .82, .05, .6, .26, .42), (0, 0, -.85, 1.3, .5, .55), (.1, .5, -.85, .8, .4, .5), (1.25, 0, -.75, .5, .85, .45), (-1.2, 0, -.8, .45, .7, .62)]
    for x, y, z, w, h, d in L:
        with m.at(x, y + h / 2, z, 0, rng.uniform(-9, 9)): m.box((0, 0, 0), (w, h, d), LEA, b=.025, seg=2); [m.box((s * w * .30, 0, 0), (.05, h + .012, d + .012), Mat('fabric', '#a8793f', 0, .7, 0), b=.004, seg=1, d=1) for s in (-1, 1)]; [m.box((sx * w / 2, sy * h / 2, sz * d / 2), (.06, .06, .06), GLD, b=.01, seg=1, d=1) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]; m.box((0, .02, -d / 2 - .01), (.12, .08, .02), GLD, b=.004, seg=1, d=1)
    m.col((0, .5, -.4), (2.8, 1.0, 1.6))
def carpet(m): m.box((0, .012, 0), (2.2, .024, 12), Mat('fabric', '#8f1430', 0, .95, 0), b=0); [m.box((x, .015, 0), (.10, .026, 12), Mat('fabric', '#d2a545', 0, .7, 0), b=0, d=1) for x in (-1.0, 1.0)]
def stanchion(m):
    """Two posts and a velvet rope, 1.8 m."""
    for z in (-.9, .9): m.lathe([(.16, 0), (.16, .02), (.05, .05), (.022, .09), (.022, .90), (.045, .93), (.05, .97), (.03, 1.01), (0, 1.02)], GLD, (0, 0, z), 'y', 18)
    m.tube([(0, .90 - .22 * (1 - (t / .9) ** 2), t) for t in np.linspace(-.9, .9, 11)], .022, VEL, 10); m.col((0, .5, 0), (.1, 1.0, 1.9))
def limo(m):
    """Nine and a half meters. It turns corners by appointment."""
    A = PNT('#f5f2ea', .04, .28); m.prism([(-4.7, .42), (-4.75, .80), (-4.5, .95), (-3.1, 1.02), (3.6, 1.02), (4.6, .96), (4.75, .55), (4.3, .34), (-4.3, .34)], 1.86, A, b=.07, seg=3); m.prism([(-3.15, 1.0), (-2.35, 1.50), (2.75, 1.50), (3.65, 1.0)], 1.62, PANE, b=.06, seg=3); m.prism([(-2.40, 1.46), (-2.34, 1.55), (2.72, 1.55), (2.80, 1.46)], 1.50, A, b=.03); [m.box((s * .80, 1.24, z), (.05, .52, .08), A, r=(0, 0, s * 9), b=.01, seg=1, d=1) for s in (-1, 1) for z in (-1.4, .2, 1.8)]
    [m.box((s * .935, .74, 0), (.02, .035, 8.6), GLD, b=0, d=1) for s in (-1, 1)]; m.box((0, .72, -4.76), (.8, .26, .05), GLD, b=.02, seg=1, d=1); [m.cyl((s * .68, .76, -4.74), .12, .06, GLO('#fff4d8'), 'z', 16, d=1) for s in (-1, 1)]; [m.box((s * .68, .78, 4.72), (.32, .12, .04), GLO('#c22018'), b=.01, seg=1, d=1) for s in (-1, 1)]; [m.cyl((s * .84, .35, z), .35, .24, RUB, 'x', 22, b=.05) for s in (-1, 1) for z in (-3.3, 3.2)]; [m.cyl((s * .965, .35, z), .22, .02, GLD, 'x', 18, d=1) for s in (-1, 1) for z in (-3.3, 3.2)]
    with m.at(0, 1.10, -4.30):
        with m.scale(.42, .42, .42): falconfly(m)
    m.ground = True
    m.col((0, .75, 0), (1.9, .8, 9.5)); m.col((0, 1.25, .2), (1.6, .6, 6))
def spydrone(m):
    """The Ministry's eye in the sky: plywood, a camera, and a red star that was painted by hand."""
    m.ground = False; T = PNT('#b9a67a', .5, .8); D = PNT('#6a6248', .5, .8); m.lathe([(0, -1.0), (.10, -.94), (.16, -.7), (.17, .1), (.07, 1.1), (0, 1.12)], T, axis='z', seg=18); m.box((0, .12, -.15), (3.4, .04, .46), T, b=.015, seg=2); [m.box((s * 1.45, .125, -.15), (.36, .042, .40), PNT('#a01c1c', .3), b=.012, seg=1, d=1) for s in (-1, 1)]; m.box((0, .12, 1.02), (1.0, .03, .26), D, b=.01, seg=1); m.prism([(.82, .1), (1.02, .52), (1.18, .52), (1.18, .1)], .03, D, axis='x', b=.006, seg=1); m.ball((0, -.16, -.55), .10, BLK, 14); m.cyl((0, -.17, -.64), .05, .05, GLO('#ff3a22'), 'z', 12, d=1); m.box((0, 0, -1.05), (.06, .75, .02), D, r=(0, 0, 35), b=.004, seg=1, d=1)
    star(m, (.92, .15, -.15), .14, PNT('#a01c1c', .3), 'z', (-90, 0, 0)); star(m, (-.92, .15, -.15), .14, PNT('#a01c1c', .3), 'z', (-90, 0, 0))
def glove(m):
    """A left arm, held out: uniform sleeve and a falconer's glove that costs more than the car it came in."""
    m.ground = False; C = OCP; G = Mat('burlap', '#7a3a22', 0, .72, .3)
    with m.at(0, -.03, 0, 14, 0, 0):
        m.lathe([(.058, .20), (.060, .30), (.066, .52), (.060, .66)], C, axis='z', seg=18); m.lathe([(.034, -.10), (.046, -.06), (.050, .02), (.056, .12), (.074, .24), (.070, .245), (.054, .22)], G, axis='z', seg=18); m.ball((0, 0, -.09), .052, G, 14); m.lathe([(.0745, .225), (.077, .232), (.0745, .240)], GLD, axis='z', seg=18, d=1); [m.box((x, .012, -.135), (.022, .05, .05), G, r=(20, 0, 0), b=.009, seg=2, d=1) for x in (-.036, -.012, .012, .036)]; m.ball((.05, .012, -.06), .022, G, 10, d=1); m.tube([(.02, .05, -.06), (.05, -.04, .0), (.045, -.14, .02)], .004, GLD, 5, d=1)
# ---- Hog Season
VIN = lambda c, r=.26: Mat('polymer', c, 0, r, .06)
def puff(m, c, sz, mat, n=3.4, rib=0, ribn=7, axis=2, d=2, N=None):
    """Something full of air: a box that would rather be a ball, with seams across it."""
    if m.lod > d: return
    nu, nv = ((max(8, N[0] * 3 // 5), max(5, N[1] * 3 // 4)) if m.lod else N) if N else [(36, 20), (18, 10), (12, 7)][m.lod]; e = 2 / n; a, b, h = [k / 2 for k in sz]; f = lambda t: math.copysign(abs(t) ** e, t); V = []; F = []
    for j in range(nv + 1):
        p = -math.pi / 2 + math.pi * j / nv
        for i in range(nu):
            t = 2 * math.pi * i / nu; q = [f(math.cos(p)) * f(math.cos(t)), f(math.sin(p)), f(math.cos(p)) * f(math.sin(t))]
            if rib: k = 1 + rib * (abs(math.sin(q[axis] * math.pi * ribn / 2)) ** .5 - 1); q = [v if g == axis else v * k for g, v in enumerate(q)]
            V.append((c[0] + q[0] * a, c[1] + q[1] * b, c[2] + q[2] * h))
    for j in range(nv):
        for i in range(nu): k = (i + 1) % nu; F.append((j * nu + i, (j + 1) * nu + i, (j + 1) * nu + k, j * nu + k))
    m.add(V, F, mat, smooth=60)
def inflatank(m, flat=False):
    """T-Rucky 1: one tank, contents air. Correct in every detail that can be seen from an airplane."""
    m.ground = not flat; A, B, D = VIN('#8b7c50'), VIN('#7d6f47'), VIN('#3c382c', .32); W = VIN('#6f6340'); S = VIN('#a59562', .2)
    puff(m, (0, 1.02, .15), (2.75, .86, 6.5), A, 5, .06, 9)
    for s in (-1, 1):
        puff(m, (s * 1.36, .56, .1), (.80, 1.12, 6.55), D, 4, .10, 15); puff(m, (s * 1.50, 1.12, .1), (.62, .30, 6.3), B, 4, .10, 6, d=1)
        for i in range(6): puff(m, (s * 1.72, .50, -2.35 + i * .95), (.22, .80, .80), W, 2.2, d=1, N=(18, 8)); m.ball((s * 1.85, .50, -2.35 + i * .95), .07, S, 8, d=1)
    puff(m, (0, 1.78, -.1), (2.5, .82, 2.9), A, 2.8, .05, 5); puff(m, (.55, 2.24, .25), (.72, .26, .72), B, 2.4, d=1); puff(m, (-.5, 2.24, .15), (.60, .22, .60), B, 2.4, d=1)
    for i in range(7): a = math.radians(-66 + i * 22); puff(m, (math.sin(a) * 1.22, 1.74, -.35 - math.cos(a) * 1.15), (.46, .40, .30), B, 3, d=1, N=(14, 7))
    # the barrel is where it shows
    pts = [(0, 1.88, -1.35), (0, 1.90, -2.4), (0, 1.84, -3.5), (0, 1.66, -4.6), (0, 1.42, -5.35)]; m.tube([tuple(p[k] + (q[k] - p[k]) * f for k in range(3)) for p, q in zip(pts, pts[1:]) for f in (0, .18, .5, .82)] + [pts[-1]], .135, A, 14); m.ball((0, 1.40, -5.42), .165, B, 14); [m.ball(q, .158, B, 12, d=1) for q in pts[1:4]]
    puff(m, (0, 1.22, 3.25), (2.2, .52, .50), B, 3, .12, 5, axis=0, d=1); [puff(m, (x, 1.55, 2.0), (.55, .30, 1.1), B, 3, d=1, N=(14, 7)) for x in (-.9, 0, .9)]
    for z in (-2.0, -.6, .8, 2.2): m.tube([(-1.32, 1.46, z), (0, 1.475, z), (1.32, 1.46, z)], .014, S, 5, d=1)
    # a valve, a zipper, and handles for the crew
    m.cyl((1.05, 1.42, 2.9), .05, .16, WHI, 'y', 12, d=1); m.cyl((1.05, 1.51, 2.9), .065, .03, MAR, 'y', 12, d=1); m.tube([(-.95, 1.50, -2.8), (-.95, 1.505, -1.6)], .02, S, 6, d=1); [m.tube([(s * 1.79, 1.14, z - .22), (s * 1.90, 1.10, z), (s * 1.79, 1.14, z + .22)], .022, MAR, 6, d=1) for s in (-1, 1) for z in (-2, 0, 2)]
    m.col((0, .95, .1), (3.4, 1.7, 6.5))
def inflatflat(m):
    """The same tank, a little later."""
    with m.scale(1.12, .085, 1.02): inflatank(m, True)
    m.cols.clear(); m.col((0, .1, 0), (3.6, .2, 6.6))
def goat(m):
    """Neutral."""
    from zagros import sheep
    sheep(m); H = Mat('flat', '#5a4c3a', 0, .6, 0); K = Mat('fabric', '#2c2520', 0, 1, 0)
    for s in (-1, 1): m.tube([(s * .035, .93, -.52), (s * .06, 1.05, -.47), (s * .10, 1.12, -.38), (s * .14, 1.13, -.28)], .017, H, 7, d=1)
    m.tube([(0, .76, -.70), (0, .66, -.70)], .022, K, 6, d=1); m.tube([(0, .64, .46), (0, .78, .53), (0, .90, .52)], .025, K, 6, d=1)
def footpump(m):
    """Forty minutes per tank."""
    P = PNT('#8a1c18', .2); m.box((0, .03, 0), (.26, .06, .20), BLK, b=.01, seg=1); m.cyl((0, .34, 0), .055, .56, P, 'y', 14); m.cyl((0, .74, 0), .012, .30, CHR, 'y', 8); m.cyl((0, .89, 0), .018, .36, BLK, 'x', 8); m.tube([(.05, .10, 0), (.4, .03, .1), (.9, .02, -.1), (1.4, .02, .2)], .014, RUB, 6, d=1); m.col((0, .45, 0), (.3, .9, .25))
def _sack(m, C, C2, T, z0=0):
    """A canvas bag with a drawstring neck. Stands because it is full."""
    m.smooth = 60; n = (26, 16, 10)[m.lod]; prof = [(.02, .01), (.27, .03), (.335, .16), (.35, .40), (.325, .62), (.24, .80), (.13, .885), (.085, .92), (.11, .97), (.15, 1.02), (.10, 1.03), (.02, .99)]; V = []; F = []
    for j, (r, y) in enumerate(prof):
        for k in range(n):
            a = 2 * math.pi * k / n; q = 1 + (.045 * math.sin(a * 3 + j * .8) + .03 * math.sin(a * 5 - j * 1.4) if .1 < y < .85 else .16 * math.sin(a * 7) if y > .86 else 0); V.append((math.cos(a) * r * q * 1.08, y + .02 * math.sin(a * 2 + 1) * (y > .3), math.sin(a) * r * q * .86))
    for j in range(len(prof) - 1): F += [(j * n + k, (j + 1) * n + k, (j + 1) * n + (k + 1) % n, j * n + (k + 1) % n) for k in range(n)]
    m.add(V, F, C, smooth=70); m.lathe([(.090, -.018), (.104, 0), (.090, .018)], C2, (0, .92, 0), 'y', 14, d=1); m.tube([(.08, .92, -.06), (.17, .80, -.18), (.15, .66, -.27)], .008, C2, 5, d=1); m.box((.15, .63, -.285), (.07, .05, .012), T, r=(-8, 0, 6), b=.004, seg=1, d=1); m.col((0, .45, 0), (.62, .9, .52))
def mailsack(m): _sack(m, FAB('#b9b092'), FAB('#3a4a6a'), GLD)
def rsack(m): _sack(m, FAB('#8a3428'), FAB('#d8b25a'), GLD)
ENV = [Mat('flat', c, 0, .9, 0) for c in ('#efe9da', '#e4dcc4', '#dfe6ea', '#eadfc0', '#f4f1e8')]; RED_ = Mat('flat', '#a33a30', 0, .8, 0); INK = Mat('flat', '#5a6480', 0, .9, 0)
def _env(m, c, r, k, mat, d=2):
    with m.at(*c, *r):
        with m.scale(k, 1, k): m.box((0, .004, 0), (.24, .006, .16), mat, b=0, d=d); m.box((.088, .0078, -.052), (.036, .0016, .032), RED_, b=0, d=1); [m.box((.01, .0078, .012 + i * .024), (.11 - i * .02, .0016, .006), INK, b=0, d=0) for i in range(3)]
def envelope(m): _env(m, (0, 0, 0), (0, 0, 0), 1, ENV[0])
def letters(m):
    """What a mailbag looks like after the bag gives up."""
    g = np.random.default_rng(5)
    for i in range(46): a = g.uniform(0, 6.28); r = abs(g.normal(0, 1.05)) + .05; _env(m, (math.cos(a) * r * 1.5, .004 + max(0, .16 - r * .13) * g.uniform(.2, 1), math.sin(a) * r), (g.uniform(-9, 9), g.uniform(0, 360), g.uniform(-9, 9)), g.uniform(.85, 1.25), ENV[i % 5], 2 if i % 3 == 0 else 1)
def bundle(m):
    """Forty letters and a rubber band."""
    [_env(m, (.006 * math.sin(i * 2.1), .009 * i, .005 * math.cos(i * 1.7)), (0, 4 * math.sin(i * 1.3), 0), 1, ENV[i % 5], 2 if i in (0, 9) else 1) for i in range(10)]; m.box((-.03, .046, 0), (.012, .104, .172), RUB, b=0, d=1)
def sortrack(m):
    """Six holes for six kinds of soldiers, on a counter made of plywood."""
    W = Mat('planks', '#a5814f', 0, .9, .2); D = Mat('planks', '#7d5f3a', 0, .9, .2); m.box((0, .92, 0), (2.7, .05, .78), W, b=.008, seg=1); [m.box((x, .45, 0), (.07, .9, .70), D, b=.006, seg=1) for x in (-1.28, 0, 1.28)]; m.box((0, .30, .06), (2.5, .035, .58), D, b=0, d=1); m.box((0, .62, .33), (2.55, .56, .02), D, b=0, d=1)
    for y in (.96, 1.32, 1.68): m.box((0, y, .16), (2.06, .025, .40), W, b=0)
    for i in range(4): m.box((-1.03 + i * .6867, 1.32, .16), (.025, .74, .40), W, b=0)
    m.box((0, 1.32, .37), (2.06, .74, .015), D, b=0, d=1); g = np.random.default_rng(3)
    for r in range(2):
        for c in range(3):
            for k in range(int(g.integers(0, 5))): _env(m, (-.69 + c * .6867 + g.uniform(-.12, .12), 1.34 - r * .36 + k * .008, .10), (0, g.uniform(-14, 14), 0), 1, ENV[(k + c) % 5], 1)
    m.col((0, .47, 0), (2.7, .95, .78)); m.col((0, 1.33, .18), (2.1, .76, .42)); [m.sock('s%d' % (r * 3 + c + 1), (-.69 + c * .6867, .985 + (1 - r) * .36, -.045), (0, 0, -1)) for r in range(2) for c in range(3)]
def volleynet(m):
    """Nine meters, two posts, and a score nobody finished."""
    P = PNT('#d8d2c2', .5); N_ = FAB('#4a4a44'); [(m.cyl((x, 1.25, 0), .045, 2.5, P, 'y', 10), m.cyl((x, .05, 0), .34, .1, RUB, 'y', 16, b=.02), m.tube([(x, 2.3, 0), (x + sg * 1.6, .02, 0)], .008, N_, 4, d=1), m.col((x, 1.2, 0), (.14, 2.4, .14))) for x, sg in ((-4.5, -1), (4.5, 1))]
    f = lambda x: -.13 * (1 - (x / 4.5) ** 2); X = np.linspace(-4.5, 4.5, 19)
    m.tube([(x, 2.36 + f(x), 0) for x in X], .028, WHI, 6); m.tube([(x, 1.38 + f(x) * 1.4, 0) for x in X], .012, N_, 4, d=1)
    for x in np.linspace(-4.4, 4.4, 60): m.tube([(x, 2.35 + f(x), 0), (x, 1.38 + f(x) * 1.4, 0)], .0045, N_, 3, d=1)
    for k in range(1, 8): m.tube([(x, 2.36 + f(x) - k * .122 - f(x) * -.05 * k, 0) for x in X[::2]], .0045, N_, 3, d=1)
def burnbarrel(m):
    """For letters with too many words in them."""
    R_ = Mat('rust', '#7a5236', .3, .9, .6); m.lathe([(.28, 0), (.29, .02), (.285, .28), (.30, .30), (.285, .32), (.285, .58), (.30, .60), (.285, .62), (.29, .86), (.27, .86), (.265, .10), (0, .10)], R_, (0, 0, 0), 'y', 22, smooth=35); [m.box((math.sin(a) * .286, .16, math.cos(a) * .286), (.05, .09, .02), BLK, r=(0, math.degrees(a), 0), b=0, d=1) for a in np.linspace(0, 5.6, 8)]; m.ball((0, .68, 0), .24, FLT('#26221e', .95), 10, d=1); _env(m, (.08, .90, .05), (24, 30, 14), 1, ENV[1], 1); _env(m, (-.12, .87, -.04), (-18, 110, 8), 1, ENV[3], 1); m.col((0, .43, 0), (.56, .86, .56))
def bicycle(m):
    """Issued in 1961. The bell still works, which is more than can be said for the Ministry."""
    F_ = PNT('#7a2018', .4, .5); T_ = RUB; S_ = CHR; m.smooth = 50
    for z in (-.53, .53): m.lathe([(.325, -.018), (.345, 0), (.325, .018), (.300, .012), (.300, -.012)], T_, (0, .345, z), 'x', (30, 18, 12)[m.lod]); m.lathe([(.302, -.014), (.292, 0), (.302, .014)], S_, (0, .345, z), 'x', 24, d=1); m.cyl((0, .345, z), .025, .09, S_, 'x', 8, d=1); [m.tube([(0, .345, z), (0, .345 + math.sin(a) * .295, z + math.cos(a) * .295)], .0025, S_, 3, d=0) for a in np.linspace(0, 5.93, 18)]; m.tube([(0, .345 + math.sin(a) * .375, z + math.cos(a) * .375) for a in np.linspace(.1, 2.7, 10)], .022, F_, 5, d=1)
    for q in ([(0, .345, .53), (0, .30, .06), (0, .80, .20), (0, .345, .53)], [(0, .30, .06), (0, .80, -.40)], [(0, .80, .20), (0, .88, -.38)], [(0, .345, -.53), (0, .66, -.44), (0, 1.02, -.36)], [(0, .30, .06), (0, .92, .235)]): m.tube(q, .017, F_, 7)
    m.box((0, .945, .24), (.17, .06, .27), LEA, b=.028, seg=2); m.tube([(-.29, .99, -.18), (-.27, 1.05, -.31), (0, 1.03, -.36), (.27, 1.05, -.31), (.29, .99, -.18)], .012, S_, 6); [m.cyl((x, .985, -.13), .018, .11, RUB, 'z', 8, d=1) for x in (-.29, .29)]; m.ball((.12, 1.075, -.335), .034, GLD, 12, d=1); m.cyl((0, .30, .06), .09, .012, S_, 'x', 18, d=1); [m.tube([(s * .02, .30, .06), (s * .07, .30 + s * .16, .06)], .009, S_, 5, d=1) for s in (-1, 1)]; [m.box((s * .11, .30 + s * .16, .06), (.09, .02, .07), RUB, b=.005, seg=1, d=1) for s in (-1, 1)]
    m.box((0, .735, .56), (.18, .015, .42), S_, b=0, d=1); [m.box((s * .175, .56, .55), (.13, .33, .40), LEA, b=.03, seg=2) for s in (-1, 1)]; [m.box((s * .242, .62, .55), (.008, .20, .38), Mat('fabric', '#4a2c18', 0, .9, 0), b=0, d=1) for s in (-1, 1)]; m.box((0, .80, .545), (.24, .10, .30), ENV[1], r=(0, 9, 0), b=.01, seg=1, d=1); m.cyl((0, .80, -.52), .055, .07, S_, 'z', 12, d=1); m.tube([(-.05, .30, .1), (-.16, .012, .16)], .009, S_, 5, d=1); m.col((0, .5, 0), (.4, 1.0, 1.7))
def trays(m):
    """Breakfast for six at ten past six. The eggs were powder to begin with."""
    g = np.random.default_rng(8); T_ = Mat('polymer', '#6f7466', 0, .7, .2); E_ = FLT('#c9b98c', 1); C_ = PNT('#e6e2d6', .3)
    for x, z, a in ((-.95, -.17, 4), (-.32, -.19, -8), (.42, -.16, 6), (-.72, .18, 176), (.08, .20, 190), (.86, .17, 184)):
        with m.at(x, 0, z, 0, a, 0): m.box((0, .010, 0), (.36, .018, .26), T_, b=.006, seg=1); m.box((0, .021, 0), (.33, .004, .23), Mat('polymer', '#585c50', 0, .8, 0), b=0, d=1); m.ball((-.07, .028, .02), .055, E_, 9, d=1); m.box((.07, .03, .05), (.09, .02, .07), FLT('#8a6238', 1), b=.006, seg=1, d=1); m.cyl((.13, .06, -.08), .034, .08, C_, 'y', 12, d=1); m.box((.02, .026, -.07), (.012, .004, .15), CHR, r=(0, g.uniform(-30, 30), 0), b=0, d=0)
def signpost(m): m.box((0, 1.65, 0), (.10, 3.3, .10), Mat('planks', '#8d7450', 0, .9, .3), b=.008, seg=1); m.col((0, 1.65, 0), (.12, 3.3, .12))
def leanpole(m):
    """A telephone pole. All of them lean the same way."""
    from zagros import telepole
    telepole(m, False); m.cyl((0, 1.55, 0), .150, .22, Mat('flat', '#9a8f74', 0, .3, 0, emis=1), 'y', 12, d=2); m.cyl((0, 1.95, 0), .146, .10, Mat('flat', '#a83a20', 0, .3, 0, emis=1), 'y', 12, d=2)
# ---- Item 1 of 1
CLIFF = Mat('cliff', '#c98a60', 0, 1, 0)
def _rock(m, P, R, N, seed, mat, cols, seg=22, amp=.34):
    """A tube of sandstone along a path: R gives half width and half thickness, the layers stay level."""
    from soldiers import n3
    n = (N, N * 2 // 3, N // 2)[m.lod]; k = (seg, seg * 2 // 3, seg // 2)[m.lod]; T_ = np.linspace(0, 1, n + 1); C = np.array([P(t) for t in T_]); V = []
    for i, t in enumerate(T_):
        d = C[min(n, i + 1)] - C[max(0, i - 1)]; d /= np.linalg.norm(d); a = np.array([0, 0, 1.]); b = np.cross(d, a); b /= np.linalg.norm(b); rw, rt = R(t)
        for j in range(k): q = j / k * 2 * math.pi; cs, sn = math.cos(q), math.sin(q); e = .72; V.append(C[i] + a * rw * math.copysign(abs(cs) ** e, cs) + b * rt * math.copysign(abs(sn) ** e, sn))
    V = np.array(V); out = V - np.repeat(C, k, 0); L = np.linalg.norm(out, axis=1, keepdims=True); u = out / np.maximum(L, 1e-6); g = n3(V * .16 + seed); f = n3(V * .52 + seed * 2.7); lay = np.array([math.sin(y * 1.9 + 1.3 * math.sin(y * .71 + seed)) for y in V[:, 1]]); V = V + u * (g * amp * 3.2 + f * amp * 1.1 + lay * amp * .85)[:, None] * np.array([1, .55, 1])
    F = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n) for j in range(k)]; F += [tuple(range(k))[::-1], tuple(n * k + j for j in range(k))]; m.add(V, F, mat, smooth=36)
    if m.lod == 0 or True:
        for i in range(cols): t = (i + .5) / cols; c = np.array(P(t)); q = np.array(P(min(1, t + .5 / cols))) - np.array(P(max(0, t - .5 / cols))); rw, rt = R(t); m.col(tuple(c), (abs(q[0]) + rt * 1.5 * abs(q[1]) / np.linalg.norm(q), abs(q[1]) + rt * 1.5 * abs(q[0]) / np.linalg.norm(q), rw * 1.7))
def arch(m):
    """A bridge that nobody built: 38 m across, 17 m to the underside. Runs along X, you go through along Z."""
    def P(t): a = math.pi * (1 - t); return (22 * math.copysign(abs(math.cos(a)) ** .8, math.cos(a)), -5 + 25 * math.sin(a) ** .62, 1.2 * math.sin(t * 7))
    _rock(m, P, lambda t: (3.0 + 3.6 * abs(2 * t - 1) ** 2, 2.5 + 3.8 * abs(2 * t - 1) ** 2.4), 48, 3.1, CLIFF, 18)
def spire(m):
    """A tower of rock with a hat on. The wind has been working on it for a million years and isn't satisfied."""
    def P(t): return (.9 * math.sin(t * 3), -2 + 25 * t, .6 * math.cos(t * 4))
    def R(t): r = 5.2 - 3.1 * min(1, t / .55) + 2.6 * math.exp(-((t - .86) / .10) ** 2) - 1.8 * max(0, (t - .92) / .08); return (r, r * .92)
    _rock(m, P, R, 34, 9.4, CLIFF, 9, 18, .30)
def hoop(m):
    """A gate for a flying lesson: tent poles, engineer tape and two signal panels. Faces Z, center at 3.2 m."""
    P_ = PNT('#d9d6c8', .3); O_ = FLT('#ff6a1c', .7); K_ = FLT('#e83a8a', .7); T_ = np.linspace(0, 2 * math.pi, 33); m.tube([(2.5 * math.cos(a), 3.2 + 2.5 * math.sin(a), 0) for a in T_], .055, P_, 8)
    for i in range(12): a = i / 12 * 2 * math.pi; m.box((2.5 * math.cos(a), 3.2 + 2.5 * math.sin(a), 0), (.24, .46, .15), O_ if i & 1 else K_, r=(0, 0, math.degrees(a)), b=.01, seg=1, d=2)
    [m.tube([(s * 2.5, 3.2, 0), (s * 2.9, 0, .7)], .035, P_, 6, d=1) for s in (-1, 1)]; [m.tube([(s * 2.5, 3.2, 0), (s * 2.9, 0, -.7)], .035, P_, 6, d=1) for s in (-1, 1)]; m.box((0, .78, 0), (1.5, .52, .015), O_, r=(6, 0, 3), b=0, d=1); m.box((0, .52, .012), (1.5, .12, .012), K_, r=(6, 0, 3), b=0, d=1)
def halo(m):
    """The same ring without legs, for the gates that hang in the air on a tether."""
    P_ = PNT('#d9d6c8', .3); O_ = FLT('#ff6a1c', .7); K_ = FLT('#e83a8a', .7); T_ = np.linspace(0, 2 * math.pi, 33); m.ground = False; m.tube([(2.5 * math.cos(a), 2.5 * math.sin(a), 0) for a in T_], .055, P_, 8)
    for i in range(12): a = i / 12 * 2 * math.pi; m.box((2.5 * math.cos(a), 2.5 * math.sin(a), 0), (.24, .46, .15), O_ if i & 1 else K_, r=(0, 0, math.degrees(a)), b=.01, seg=1, d=2)
    [m.tube([(s * 1.1, 2.24, 0), (s * .55, 8.6, 0)], .012, FAB('#3c4038'), 4, d=1) for s in (-1, 1)]; m.ball((0, 9.6, 0), 1.15, PNT('#e9e4d4', .1), 18, sc=(1, 1.12, 1)); m.tube([(-.55, 8.6, 0), (0, 8.35, 0), (.55, 8.6, 0)], .012, FAB('#3c4038'), 4, d=1); [m.tube([(s * 1.4, -2.05, 0), (s * .6, -9, 0), (0, -26, 0)], .010, FAB('#3c4038'), 4, d=1) for s in (-1, 1)]
TGR = Mat('polymer', '#3a4246', .1, .62, .12); TDK = Mat('polymer', '#252c2e', .1, .5, .1); TCY = Mat('flat', '#8fd8e8', 0, .3, 0, emis=1); TWH = Mat('polymer', '#d9dcdc', 0, .5, 0)
def tuffcup(m): m.smooth = 50; m.lathe([(0, .012), (.055, .012), (.095, .022), (.10, .028), (.05, .018), (0, .018)], TGR, seg=26); m.lathe([(0, .02), (.028, .02), (.043, .045), (.047, .095), (.043, .095), (.039, .05), (0, .034)], TDK, seg=26); m.lathe([(0, .078), (.0425, .078)], FLT('#8a4a14', .1), seg=22, d=1); m.tube([(.045, .085, 0), (.075, .08, 0), (.078, .05, 0), (.044, .042, 0)], .006, TDK, 6, d=1); m.box((-.066, .028, .03), (.012, .004, .09), CHR, r=(0, 24, 0), b=0, d=0)
def tuffbox(m):
    """Button three."""
    m.smooth = 40; m.box((0, .11, 0), (.22, .22, .22), TGR, b=.03, seg=3); m.box((0, .11, 0), (.226, .02, .226), TDK, b=.004, d=1); [m.box((x, .16, z), (.05 if z else .006, .02, .006 if z else .05), TCY, b=0, d=1) for x, z in ((.11, 0), (-.11, 0), (0, .11), (0, -.11))]
def tuffpad(m):
    """The controller: a screen, four buttons, and one stick that is mostly for show."""
    m.smooth = 40; m.box((0, .05, 0), (.42, .07, .26), TGR, b=.03, seg=3); m.box((0, .19, -.10), (.36, .22, .02), TDK, r=(16, 0, 0), b=.012, seg=2); m.box((0, .192, -.088), (.32, .18, .006), Mat('flat', '#a9cdd2', 0, .3, 0, emis=1), r=(16, 0, 0), b=0, d=1); [m.cyl((-.06 + i * .05, .092, .06), .017, .016, TCY if i < 3 else Mat('flat', '#c8402a', 0, .4, 0, emis=1), 'y', 14, d=1) for i in range(4)]; m.cyl((-.145, .11, .03), .010, .07, TDK, 'y', 8, d=1); m.ball((-.145, .15, .03), .020, TDK, 12, d=1)
def page(m): m.box((0, .003, 0), (.21, .003, .29), Mat('flat', '#e4e8e6', 0, .9, 0), r=(1.5, 0, 2), b=0); m.box((0, .0052, -.128), (.208, .0012, .034), TDK, r=(1.5, 0, 2), b=0, d=1); m.box((0, .0052, -.035), (.17, .0012, .12), Mat('flat', '#b9c4c4', 0, .9, 0), r=(1.5, 0, 2), b=0, d=1); m.box((0, .0056, .11), (.12, .0012, .016), Mat('flat', '#9a1c14', 0, .9, 0), r=(1.5, 0, 2), b=0, d=0)
def bombshell(m):
    """A 120 mm mortar bomb, nose down."""
    O_ = PNT('#4c5238', .3, .5); m.ground = False; m.lathe([(0, -.36), (.018, -.35), (.03, -.31), (.052, -.24), (.06, -.10), (.056, .04), (.03, .20), (.018, .30), (0, .30)], O_, seg=18, smooth=50); m.cyl((0, -.335, 0), .02, .05, CHR, 'y', 12, d=1); m.cyl((0, -.10, 0), .0612, .02, PNT('#c9a227', .2), 'y', 18, d=1); [m.box((0, .28, 0), (.12, .09, .004), O_, r=(0, a, 0), b=0, d=1) for a in (0, 60, 120)]
def poundcake(m): m.box((0, .018, 0), (.13, .034, .18), Mat('fabric', '#8a6f4a', 0, .7, 0), b=.012, seg=2); m.box((0, .036, 0), (.10, .002, .10), ENV[2], b=0, d=1); m.box((0, .0375, -.02), (.07, .001, .014), BLK, b=0, d=0); m.ball((0, .037, .022), .016, PNT('#e8c22e', 0, .6), 10, d=1, sc=(1, .2, 1.2))
def washline(m):
    """Three shirts, four socks. The fourth sock is waiting."""
    W_ = Mat('planks', '#8d7450', 0, .9, .3); g = np.random.default_rng(5); f = lambda x: 1.95 - .16 * (1 - (x / 2.8) ** 2); [(m.cyl((x, 1.05, 0), .035, 2.1, W_, 'y', 8), m.col((x, 1, 0), (.1, 2, .1))) for x in (-2.8, 2.8)]; m.tube([(x, f(x), 0) for x in np.linspace(-2.8, 2.8, 13)], .006, FAB('#ddd6c2'), 4)
    for x, w in ((-1.7, .56), (-.55, .54), (.75, .58)): c = OCP; y = f(x); r = float(g.uniform(-9, 9)); m.box((x, y - .37, .01), (w, .72, .035), c, r=(r, 0, 0), b=.012, seg=1); [m.box((x + s * (w / 2 + .06), y - .24, .02), (.15, .50, .03), c, r=(r, 0, s * 13), b=.01, seg=1) for s in (-1, 1)]
    for i, x in enumerate((1.5, 1.72, 2.1)): m.box((x, f(x) - .15, 0), (.085, .28, .02), FAB('#5a5a48'), r=(float(g.uniform(-8, 8)), 0, 0), b=.008, seg=1, d=1)
PACKS = {'range': ['arch', 'spire', 'hoop', 'halo', 'tuffcup', 'tuffbox', 'tuffpad', 'page', 'bombshell', 'poundcake', 'washline'], 'mail': ['mailsack', 'rsack', 'envelope', 'letters', 'bundle', 'sortrack', 'volleynet', 'burnbarrel', 'bicycle', 'trays', 'leanpole', 'signpost'], 'hogs': ['inflatank', 'inflatflat', 'goat', 'footpump'], 'falcons': ['airliner', 'falcon', 'falconhood', 'falconfly', 'perch', 'falcart', 'goldtug', 'trunks', 'carpet', 'stanchion', 'limo', 'spydrone', 'glove']}
ALL = {k: globals()[k] for l in PACKS.values() for k in l}
