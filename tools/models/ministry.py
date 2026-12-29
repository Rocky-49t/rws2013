"""The Ministry of Victory, Raqhrad: the hall where the war is written down before it happens."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from buildings import *
PNT = lambda c, **k: Mat('paint', c, *(k.get('a', (.05, .7, .2)))); GLO = lambda c: Mat('flat', c, 0, .5, 0, emis=1); PAP = lambda c='#ece6d6': Mat('flat', c, 0, .9, 0); BLK = Mat('flat', '#141516', 0, .6, 0); OAK = Mat('planks', '#6e4526', 0, .5, .05); OAKL = Mat('planks', '#8a5a34', 0, .5, .05)
BRS = Mat('steel', '#c9a04a', 1, .28, .04); IRN = Mat('steel', '#2b2d2e', .6, .42, .1); GLD = Mat('steel', '#d8ae4e', 1, .3, .05); RED = Mat('fabric', '#8a1518', 0, .95, .05); GRN = PNT('#24473a')
MAR = Mat('plaster', '#cfc5ae', 0, .45, .05); MARD = Mat('plaster', '#2f4a40', 0, .32, .05); WALL = Mat('plaster', '#d9ceb2', 0, .9, .08)
X, Z, H = 8.0, 14.0, 7.2
WIN = (-11.0, -5.5, 0.0, 5.5, 11.0); COL = (-8.25, -2.75, 2.75, 8.25)
def mvhall(m):
    """North (-Z) is where the Leader hangs. The windows begin above everybody's head, on purpose."""
    T = .4
    if m.lod == 2: m.box((0, H / 2, 0), (2 * X, H, 2 * Z), WALL, b=0); return
    holes = [(z - 1.15, 2.3, z + 1.15, 6.3) for z in WIN]
    wx(m, -X - T, X + T, -Z - T / 2, 0, H, T, WALL, WALL, cell=1.4); wx(m, -X - T, X + T, Z + T / 2, 0, H, T, WALL, WALL, [(-1.2, 0, 1.2, 3.1)], flip=True, cell=1.4)
    wz(m, -Z, Z, -X - T / 2, 0, H, T, WALL, WALL, cell=1.4); wz(m, -Z, Z, X + T / 2, 0, H, T, WALL, WALL, holes, flip=True, cell=1.1)
    m.slab(-X - T, -.3, -Z - T, X + T, 0, Z + T, {'+y': Mat('tile', '#a79c86', 0, .28, .1), '*': WALL}, cell=1.0); m.slab(-X - T, H, -Z - T, X + T, H + .25, Z + T, {'-y': Mat('plaster', '#cabfa6', 0, .95, .05), '*': WALL}, cell=1.6)
    # the checkerboard, and the carpet that only goes one way
    for i in range(-5, 6):
        for j in range(-9, 10):
            if (i + j) % 2 == 0 and abs(i) > 0: m.box((i * 1.45, .002, j * 1.45), (1.02, .004, 1.02), Mat('tile', '#4a463c', 0, .25, .1), r=(0, 45, 0), b=0, d=1)
    m.box((0, .012, 1.0), (2.1, .024, 25.6), RED, b=.004, seg=1); [m.box((s * .98, .0255, 1.0), (.05, .003, 25.6), GLD, b=0, d=1) for s in (-1, 1)]
    # marble as high as a person can reach
    def dado(ax, a, b, p, s):
        c, l = (a + b) / 2, b - a; g = (lambda y, w, h, dp, mt, **k: m.box((c, y, p + s * w), (l, h, dp), mt, **k)) if ax == 'x' else (lambda y, w, h, dp, mt, **k: m.box((p + s * w, y, c), (dp, h, l), mt, **k))
        g(.82, .02, 1.64, .04, MARD, b=0); g(.10, .035, .20, .07, BLK, b=.006, seg=1, d=1); g(1.66, .035, .07, .07, GLD, b=.008, seg=1, d=1)
    dado('x', -X, X, -Z, 1); dado('x', -X, -1.35, Z, -1); dado('x', 1.35, X, Z, -1); dado('z', -Z, Z, -X, 1); dado('z', -Z, Z, X, -1)
    for y, d in ((H - .12, .30), (H - .36, .16), (H - .62, .07)):
        for s in (-1, 1): m.box((s * (X - d / 2), y, 0), (d, .22 if y > H - .2 else .10, 2 * Z), GLD if d < .1 else MAR, b=.02, seg=1, d=1); m.box((0, y, s * (Z - d / 2)), (2 * X, .22 if y > H - .2 else .10, d), GLD if d < .1 else MAR, b=.02, seg=1, d=1)
    # columns, holding up the ceiling and the tone
    for z in COL:
        for s in (-1, 1):
            x = s * (X - .34); m.box((x, .26, z), (.84, .52, .84), MARD, b=.02, seg=1); m.box((x, .55, z), (.74, .07, .74), GLD, b=.02, seg=1, d=1); m.lathe([(.30, .58), (.305, 1.2), (.30, 3.2), (.265, 6.0)], MAR, (x, 0, z), seg=22); m.lathe([(.265, 5.98), (.30, 6.02), (.30, 6.08), (.27, 6.12), (.31, 6.3), (.42, 6.44), (.42, 6.5)], GLD, (x, 0, z), seg=22); m.box((x, 6.56, z), (.9, .12, .9), MAR, b=.02, seg=1); m.col((x, 3.2, z), (.7, 6.4, .7))
        m.box((0, H - .22, z), (2 * X, .44, .5), MAR, b=.02, seg=1); m.box((0, H - .445, z), (2 * X, .02, .36), GLD, b=0, d=1)
    for z in WIN:
        frame(m, 'z', (z - 1.15, 2.3, z + 1.15, 6.3), X + T / 2, GRN, None, t=.42); [m.box((X + T / 2, 4.3, z + k), (.06, 4.0, .05), GRN, b=.006, seg=1) for k in (-.58, .58)]; [m.box((X + T / 2, y, z), (.06, .05, 2.3), GRN, b=.006, seg=1) for y in (3.3, 4.3, 5.3)]; m.box((X - .10, 2.25, z), (.36, .09, 2.5), MAR, b=.015, seg=1)
        for s in (-1, 1): [m.box((X - .16 - (k % 2) * .05, 4.25, z + s * (1.24 + k * .10)), (.07, 4.5, .11), RED, b=.03, seg=2, d=1 if k else 2) for k in range(4)]
        m.box((X - .20, 6.5, z), (.24, .34, 3.3), RED, b=.05, seg=2); m.box((X - .325, 6.34, z), (.02, .05, 3.3), GLD, b=.006, seg=1, d=1)
    # the north end: three steps, a rail, and a place for one large picture
    for k in range(3): m.box((0, .09 + k * .18, -12.1 - k * .32 + (-.0)), (10.4 - k * .6, .18, 3.8 - k * .64), MAR, b=.015, seg=1); m.col((0, .09 + k * .18, -12.1 - k * .32), (10.4 - k * .6, .18, 3.8 - k * .64))
    m.box((0, .555, -12.9), (2.1, .03, 1.9), RED, b=.004, seg=1); [m.box((0, .19 + k * .18, -10.75 - k * .64 + .20), (2.1, .03, .34), RED, b=.004, seg=1, d=1) for k in range(2)]
    m.box((0, 4.35, -Z + .06), (3.5, 4.5, .12), GLD, b=.03, seg=2); m.box((0, 4.35, -Z + .13), (3.16, 4.16, .02), BLK, b=0)
    for s in (-1, 1):
        for k in range(5): m.box((s * (2.9 + k * .26), 4.2, -Z + .10 + (k % 2) * .06), (.27, 5.6, .12), RED, b=.05, seg=2, d=1 if k % 2 else 2)
        m.box((s * 3.42, 6.95, -Z + .16), (1.6, .10, .12), GLD, b=.03, seg=1)
    # the door everybody comes in by
    for s in (-1, 1): m.box((s * 1.28, 1.6, Z + .02), (.18, 3.2, .16), GLD, b=.02, seg=1)
    m.box((0, 3.24, Z + .02), (2.74, .22, .16), GLD, b=.02, seg=1); CO = Mat('plaster', '#8f866f', 0, .9, .1); m.slab(-2.4, 0, Z + 3.4, 2.4, 4, Z + 3.6, {'*': CO}, cell=1.6); [m.slab(a, 0, Z + T, a + .2, 4, Z + 3.4, {'*': CO}, cell=1.6) for a in (-2.4, 2.2)]; m.slab(-2.4, -.3, Z + T, 2.4, 0, Z + 3.4, {'+y': Mat('tile', '#857b68', 0, .4, .1), '*': CO}, cell=1.6); m.slab(-2.4, 4, Z + T, 2.4, 4.2, Z + 3.4, {'*': CO}, cell=1.6)
    # brass running along the west wall, and up
    for k, y in enumerate((4.9, 5.12, 5.34, 5.56)): m.cyl((-X + .16, y, 0), .055, 2 * Z, BRS, 'z', 12); [m.pipe((-X + .16, y, z), .072, .05, .08, IRN, 'z', 12, d=1) for z in (-12, -9.6, -6.4, -4.1, -1.2, 1.3, 4.2, 6.6, 9.8, 12.2)]
def typer(m, at=(0, 0, 0)):
    """A machine with sixty-six letters. The Ministry removed the question mark."""
    m.ground = False
    with m.at(*at):
        m.box((0, .045, .02), (.37, .06, .36), IRN, b=.016, seg=2); m.box((0, .115, -.075), (.36, .12, .16), IRN, b=.03, seg=3, taper=(.92, .8)); m.box((0, .10, .02), (.25, .015, .10), BLK, r=(18, 0, 0), b=.004, seg=1, d=1)
        m.cyl((0, .205, -.10), .024, .40, BLK, 'x', 18); [m.cyl((s * .215, .205, -.10), .03, .024, BLK, 'x', 16, d=1) for s in (-1, 1)]; m.tube([(-.20, .215, -.07), (-.25, .24, -.02), (-.27, .245, .01)], .006, BRS, 7); m.box((0, .235, -.075), (.36, .008, .012), BRS, b=0, d=1)
        m.box((0, .30, -.125), (.215, .20, .0022), PAP('#f3eee0'), r=(-14, 0, 0), b=0); [m.box((-.012 - (i * 3 % 5) * .006, .375 - i * .017, -.1455 + (.375 - .017 * i - .30) * -.249 + .0232), (.15 - (i * 7 % 6) * .011, .0045, .0012), BLK, r=(-14, 0, 0), b=0, d=0) for i in range(6)]
        for r in range(4): [m.cyl((-.135 + k * .030 + r * .008, .086 + (3 - r) * .013, .055 + r * .031), .0105, .010, PAP('#e6dcc0') if (k + r * 3) % 9 else RED, 'y', 10, b=.002, d=0) for k in range(10)]
        m.box((0, .074, .186), (.16, .010, .018), BLK, b=.004, seg=1, d=1); m.box((0, .155, .005), (.11, .022, .004), GLD, r=(-30, 0, 0), b=0, d=1)
def lamp(m, x, y, z):
    with m.at(x, y, z): m.cyl((0, .01, 0), .075, .02, BRS, 'y', 20); m.cyl((0, .16, 0), .008, .30, BRS, 'y', 8, d=1); m.lathe([(.02, .37), (.05, .365), (.085, .33), (.10, .285), (.095, .283), (.075, .325), (.04, .355)], GRN, seg=20); m.ball((0, .30, 0), .032, GLO('#ffdf9c'), 10, d=1)
def desk_(m, mine=False):
    m.box((0, .745, 0), (1.5, .045, .78), OAKL, b=.008); m.box((0, .775, -.02), (1.36, .004, .60), Mat('fabric', '#274d3c', 0, .9, 0), b=0, d=1); m.box((0, .52, -.355), (1.4, .42, .025), OAK, b=.004, seg=1)
    for s in (-1, 1):
        if mine and s > 0: [m.box((s * .53 + a, .37, 0), (.02, .70, .70), OAK, b=.004, seg=1) for a in (-.19, .19)]; m.box((.53, .02, 0), (.38, .04, .70), OAK, b=0); m.box((.53, .37, -.34), (.38, .70, .02), OAK, b=0); m.box((.53, .52, 0), (.38, .015, .70), OAK, b=0)
        else: m.box((s * .53, .37, 0), (.40, .72, .70), OAK, b=.006, seg=1)
        for i in range(3):
            if mine and s > 0 and i == 2: continue
            m.box((s * .53, .14 + i * .235, .352), (.35, .21, .02), OAKL, b=.006, seg=1, d=1); m.ball((s * .53, .14 + i * .235, .372), .014, BRS, 10, d=1)
    typer(m, (0, .775, .0)); lamp(m, -.40, .767, -.24)
    for x, z, n, a in ((.50, -.10, 11, 4), (.50, .22, 3, -3), (-.52, .14, 7, -5)): [m.box((x + math.sin(k * 2.1) * .006, .779 + k * .0062, z), (.215, .0056, .285), PAP(('#efe7d2', '#e6dcc0', '#f4efe2')[k % 3]), r=(0, a + math.sin(k * 1.9) * 3, 0), b=.001, seg=1, d=0 if k < n - 1 else 2) for k in range(n)]
    m.pipe((.33, .815, -.26), .034, .030, .09, GRN, 'y', 14); [m.cyl((.33 + math.cos(a) * .014, .855, -.26 + math.sin(a) * .014), .0035, .15, c, 'y', 6, r=(9 * math.cos(a), 0, 9 * math.sin(a)), d=0) for a, c in ((0, PNT('#a81c1c')), (2, PNT('#a81c1c')), (4, PNT('#d8a52a')))]
    # the pipe that brings the war in
    m.tube([(-.66, 7.1, -.62), (-.66, 1.55, -.62), (-.66, 1.30, -.60), (-.66, 1.18, -.50), (-.66, 1.13, -.36)], .052, BRS, 12, d=2); [m.pipe((-.66, y, -.62), .068, .048, .07, IRN, 'y', 12, d=1) for y in (1.7, 3.4, 5.2, 6.9)]; m.lathe([(.050, 0), (.075, .01), (.082, .04), (.070, .05), (.052, .03)], GLD, (-.66, 1.13, -.36), 'z', 18, d=1); m.col((-.66, 1.6, -.62), (.1, 3.2, .1)); m.box((-.66, .44, -.46), (.05, .88, .05), IRN, b=.006, seg=1, d=1)
    m.col((0, .385, 0), (1.5, .77, .78))
def mdesk(m): desk_(m)
def mdeskr(m): desk_(m, True)
def mdrawer(m):
    """The top right-hand drawer. Its origin is the middle of its front; it slides toward +z."""
    m.ground = False; m.box((0, 0, 0), (.35, .21, .02), OAKL, b=.006, seg=1); m.ball((0, 0, .02), .014, BRS, 12); m.box((0, -.085, -.30), (.33, .01, .60), OAK, b=0); [m.box((s * .165, -.02, -.30), (.012, .14, .60), OAK, b=0) for s in (-1, 1)]; m.box((0, -.02, -.595), (.33, .14, .012), OAK, b=0); m.cyl((.06, -.072, -.20), .0036, .17, PNT('#a81c1c'), 'x', 6, r=(0, 24, 0)); m.cyl((.02, -.072, -.16), .0036, .15, PNT('#d8a52a'), 'x', 6, r=(0, -12, 0)); m.box((-.10, -.072, -.12), (.045, .014, .022), PNT('#c86a5a'), r=(0, 30, 0), b=.004, seg=1)
def mchair(m): m.box((0, .455, 0), (.44, .05, .42), OAK, b=.014, seg=2); m.box((0, .485, 0), (.38, .03, .36), RED, b=.012, seg=2); [m.box((x, .22, z), (.04, .44, .04), OAK, b=.006, seg=1, d=1) for x in (-.18, .18) for z in (-.17, .17)]; [m.box((x, .70, .19), (.04, .52, .035), OAK, r=(7, 0, 0), b=.006, seg=1) for x in (-.18, .18)]; [m.box((0, y, .19 + (y - .5) * .12), (.36, .07, .02), OAK, r=(7, 0, 0), b=.006, seg=1, d=1) for y in (.66, .80, .92)]; m.col((0, .3, 0), (.44, .6, .44))
def capsule(m): m.ground = False; m.cyl((0, 0, 0), .040, .17, Mat('flat', '#d9c9a0', 0, .25, 0), 'x', 18); [m.cyl((s * .095, 0, 0), .047, .035, RED, 'x', 18) for s in (-1, 1)]; [m.cyl((s * .118, 0, 0), .040, .014, BRS, 'x', 18) for s in (-1, 1)]
def globes(m): m.ground = False; m.cyl((0, -.55, 0), .012, 1.1, BRS, 'y', 8, d=1); m.lathe([(0, -1.02), (.10, -1.03), (.13, -1.08), (.11, -1.12)], BRS, seg=20); m.ball((0, -1.30, 0), .21, GLO('#ffe9bd'), 22); m.ball((0, -1.52, 0), .02, BRS, 10, d=1); m.cyl((0, -.02, 0), .10, .04, BRS, 'y', 18, d=1)
def numboard(m):
    """Five windows. For most of history, three were enough."""
    m.ground = False; m.box((0, 0, 0), (3.0, 1.15, .16), OAK, b=.03, seg=2); m.box((0, 0, .075), (2.82, .97, .03), BLK, b=.01, seg=1)
    for i in range(5): x = (i - 2) * .53; m.box((x, -.10, .092), (.47, .68, .012), GLD, b=.008, seg=1); m.box((x, -.10, .099), (.42, .63, .006), PAP('#16130f'), b=0)
    m.box((0, .62, .0), (1.2, .12, .10), GLD, b=.03, seg=2)
def mtv(m):
    m.box((0, .28, 0), (.9, .05, .5), OAK, b=.01, seg=1); [m.tube([(x, 0, z), (x * .85, .70, z * .85)], .02, BRS, 8) for x in (-.42, .42) for z in (-.22, .22)]; m.box((0, 1.12, 0), (1.12, .84, .52), OAKL, b=.03, seg=3); m.box((-.10, 1.13, .262), (.84, .68, .02), BLK, b=.03, seg=3); m.box((-.10, 1.13, .275), (.76, .58, .012), GLO('#8fa6a0'), b=.02, seg=2)
    [m.cyl((.45, y, .27), .035, .03, BRS, 'z', 18, d=1) for y in (1.38, 1.24)]; [m.box((.45, .90 + i * .03, .264), (.13, .010, .01), GLD, b=0, d=1) for i in range(6)]; [m.tube([(0, 1.54, 0), (s * .34, 2.06, -.04)], .005, BRS, 6, d=1) for s in (-1, 1)]; m.ball((0, 1.55, 0), .04, BLK, 14); m.col((0, .8, 0), (1.12, 1.5, .52))
def lectern(m): m.box((0, .06, 0), (.7, .12, .55), OAK, b=.01, seg=1); m.box((0, .60, 0), (.50, .98, .34), OAKL, b=.012, seg=1); m.box((0, 1.12, .02), (.72, .05, .52), OAK, r=(16, 0, 0), b=.012, seg=2); m.box((0, .68, -.176), (.30, .30, .012), GLD, b=.01, seg=1, d=1); m.tube([(-.2, 1.18, -.10), (-.2, 1.40, -.05), (-.17, 1.44, .02)], .008, BRS, 7); m.ball((-.16, 1.44, .05), .028, BLK, 12); m.col((0, .6, 0), (.6, 1.2, .45))
def wordbin(m):
    """Improper words, to be collected on Thursdays."""
    m.lathe([(0, 0), (.20, 0), (.21, .02), (.25, .58), (.27, .60), (.27, .63), (.24, .63), (.19, .06), (0, .06)], BRS, seg=26); rng = np.random.default_rng(4)
    for i in range(60 if m.lod == 0 else 16): a, r = rng.uniform(0, 6.28), rng.uniform(0, .21); m.box((math.cos(a) * r, .56 + rng.uniform(0, .10), math.sin(a) * r), (rng.uniform(.05, .11), .002, .022), PAP(('#f3eee0', '#e6dcc0')[i % 2]), r=(rng.uniform(-30, 30), rng.uniform(0, 180), rng.uniform(-30, 30)), b=0)
    m.box((0, .36, .232), (.24, .10, .004), PAP('#e6dcc0'), r=(4, 0, 0), b=0); m.col((0, .3, 0), (.5, .62, .5))
def fbin(m): m.lathe([(0, 0), (.17, 0), (.20, .05), (.21, .5), (.19, .5), (.17, .08), (0, .08)], IRN, seg=22); [m.cyl((math.cos(a) * .200, .16, math.sin(a) * .200), .014, .02, GLO('#ff7a22'), 'z', 8, r=(0, 90 - math.degrees(a), 0), d=1) for a in np.linspace(0, 6.283, 13)[:-1]]; m.ball((0, .16, 0), .15, GLO('#ff6a1a'), 14, sc=(1, .4, 1)); m.col((0, .25, 0), (.42, .5, .42))
def mphone(m):
    """Red. It only rings."""
    m.ground = False; R_ = Mat('polymer', '#9c1512', 0, .18, .02); m.box((0, .035, 0), (.20, .07, .17), R_, b=.025, seg=3, taper=(.8, .75)); m.box((0, .085, .012), (.12, .05, .05), R_, b=.016, seg=2); m.cyl((0, .066, -.05 + .10), .042, .012, Mat('steel', '#d8ae4e', 1, .3, .05), 'y', 24, r=(30, 0, 0)) ; m.tube([(-.115, .125, .012), (-.06, .150, .012), (.06, .150, .012), (.115, .125, .012)], .014, R_, 10); [m.cyl((s * .115, .112, .012), .028, .036, R_, 'y', 18, b=.008) for s in (-1, 1)]
    m.tube([(-.115, .10, .02), (-.17, .02, .05), (-.16, .008, -.06), (-.10, .012, -.09)], .005, BLK, 6, d=1)
def pages(m): m.ground = False; [m.box((0, .003 + k * .006, 0), (.215, .0056, .285), PAP(('#efe7d2', '#f4efe2')[k % 2]), r=(0, math.sin(k * 2.2) * 3, 0), b=.001, seg=1) for k in range(4)]
def phonecone(m):
    """A megaphone. It has a very good voice."""
    m.ground = False; W_ = Mat('polymer', '#e6dfcc', 0, .4, .04); R_ = Mat('polymer', '#9c1512', 0, .3, .04); m.lathe([(.020, 0), (.030, .02), (.034, .10), (.050, .17), (.082, .235), (.112, .262), (.115, .268), (.104, .262), (.074, .23), (.040, .165), (.012, .11), (0, .11)], W_, (0, .115, -.12), axis='z', seg=36); m.lathe([(.034, .0), (.040, .004), (.040, .055), (.034, .06)], R_, (0, .115, -.075), axis='z', seg=30, d=1); m.lathe([(.111, 0), (.1185, .003), (.1185, .012), (.111, .014)], R_, (0, .115, .138), axis='z', seg=36, d=1); m.box((0, .045, -.05), (.026, .085, .034), BLK, r=(12, 0, 0), b=.008, seg=2); m.box((0, .060, -.028), (.010, .022, .012), R_, b=.003, seg=1, d=1)
ALL = {k: globals()[k] for k in ('mvhall', 'typer', 'mdesk', 'mdeskr', 'mdrawer', 'mchair', 'capsule', 'globes', 'numboard', 'mtv', 'lectern', 'wordbin', 'fbin', 'mphone', 'pages', 'phonecone')}
PACKS = {'ministry': list(ALL)}
