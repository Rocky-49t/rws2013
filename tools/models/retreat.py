"""June 30, 2013: what an army takes along when it advances in the direction of supplies."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from buildings import *
import capital, zagros
PNT = lambda c, **k: Mat('paint', c, *(k.get('a', (.05, .7, .2)))); BLK = Mat('flat', '#141516', 0, .6, 0); OAK = Mat('planks', '#7a5230', 0, .7, .1); PLY = Mat('planks', '#b08a58', 0, .85, .05)
STL = Mat('steel', '#8d9094', .8, .35, .15); GLD = Mat('steel', '#d8ae4e', 1, .32, .05); OLV = PNT('#4b5536', a=(.05, .8, .45)); RED = PNT('#a81c1c', a=(0, .7, .1)); CRM = PNT('#efe4c6', a=(0, .8, .1)); GOLDP = PNT('#e0aa35', a=(0, .6, .1))
def landmine(m):
    """Green, round and patient."""
    m.ground = False; m.lathe([(0, 0), (.150, 0), (.162, .012), (.162, .075), (.150, .092), (.118, .096), (.112, .108), (0, .108)], OLV, seg=26); m.lathe([(0, .108), (.052, .108), (.050, .122), (0, .124)], Mat('steel', '#6b6f63', .7, .5, .3), seg=18); m.tube([(-.05, .045, .162), (-.05, .05, .20), (.05, .05, .20), (.05, .045, .162)], .005, STL, 6, d=1); m.box((.09, .097, 0), (.05, .003, .02), Mat('flat', '#d9a534', 0, .8, 0), b=0, d=1)
def minebox(m):
    m.col((0, .16, 0), (.9, .32, .54)); m.box((0, .02, 0), (.90, .04, .52), OAK, b=.004); [m.box((0, .14, s * .25), (.90, .24, .022), OAK, b=.004) for s in (-1, 1)]; [m.box((s * .44, .14, 0), (.022, .24, .52), OAK, b=.004) for s in (-1, 1)]; m.box((0, .33, .43), (.90, .022, .52), OAK, b=.004, r=(62, 0, 0), d=1)
    for x in (-.21, .17):
        with m.at(x, .06, 0): landmine(m)
    with m.at(-.02, .165, .01): landmine(m)
    [m.tube([(s * .455, .17, -.07), (s * .50, .15, -.07), (s * .50, .15, .07), (s * .455, .17, .07)], .008, Mat('fabric', '#6a5a3a', 0, 1, 0), 6, d=1) for s in (-1, 1)]
def gilt(m, w=.70, h=.94):
    m.box((0, h / 2, .012), (w - .08, h - .08, .012), Mat('fabric', '#7d1a14', 0, .9, 0), b=0)
    for s in (-1, 1): m.box((s * (w / 2 - .035), h / 2, 0), (.075, h, .045), GLD, b=.014, seg=2); m.box((0, h / 2 + s * (h / 2 - .035), 0), (w, .075, .045), GLD, b=.014, seg=2)
    for a in (-1, 1):
        for b in (-1, 1): m.ball((a * (w / 2 - .03), h / 2 + b * (h / 2 - .03), .012), .042, GLD, 10, sc=(1, 1, .5), d=1)
def portraits(m):
    """The essentials: nine portraits, in the order of their smiles. The picture itself faces +Z."""
    for i, (x, z, a) in enumerate([(0, 0, -9), (.05, -.10, -8), (-.06, -.20, -8), (.02, -.31, -7), (.08, -.42, -6)]):
        with m.at(x, .0, z, rx=a, ry=(i * 37 % 7) - 3, rz=0): gilt(m)
    with m.at(-.95, .0, -.25, rx=-10, ry=14, rz=0): gilt(m, .56, .76)
    m.box((-.95, .06, -.62), (.7, .12, .5), OAK, b=.01)
    for i in range(3):
        with m.at(-.95, .14 + i * .055, -.62, rx=-90, ry=i * 9 - 8, rz=0): m.box((0, 0, 0), (.6, .8, .045), GLD if i % 2 else Mat('steel', '#b98f3a', 1, .4, .1), b=.01, d=1)
    m.tube([(.36, .30, .05), (.40, .34, -.48)], .008, Mat('fabric', '#6a5a3a', 0, 1, 0), 5, d=1); m.tube([(-.36, .30, .05), (-.32, .34, -.48)], .008, Mat('fabric', '#6a5a3a', 0, 1, 0), 5, d=1)
def gramophone(m):
    """It knows one song."""
    m.box((0, .11, 0), (.42, .22, .42), OAK, b=.012); m.box((0, .235, 0), (.46, .03, .46), Mat('planks', '#4d301a', 0, .5, .05), b=.008); m.cyl((0, .262, 0), .15, .018, BLK, 'y', 26); m.cyl((0, .272, 0), .045, .004, RED, 'y', 16, d=1); m.tube([(.24, .12, 0), (.31, .12, 0), (.31, .05, 0)], .008, STL, 6, d=1)
    m.smooth = 60; m.tube([(-.15, .27, -.15), (-.15, .46, -.15), (-.10, .58, -.12), (.02, .64, -.02)], [.012, .016, .022, .03], GLD, 10); 
    with m.at(.02, .64, -.02, rx=58, ry=38, rz=0): m.lathe([(.030, 0), (.045, .08), (.085, .20), (.165, .31), (.26, .37), (.255, .376), (.155, .316), (.075, .205), (.036, .08)], GLD, seg=28)
def filmcam(m):
    """Sixteen millimeters of history. The lens looks along -Z."""
    m.col((0, .9, 0), (.5, 1.8, .5))
    for a in (90, 210, 330): t = math.radians(a); m.tube([(math.cos(t) * .05, 1.32, math.sin(t) * .05), (math.cos(t) * .50, .02, math.sin(t) * .50)], .019, OAK, 7)
    m.cyl((0, 1.34, 0), .06, .06, BLK, 'y', 16); m.box((0, 1.50, 0), (.15, .24, .34), Mat('paint', '#22262a', .1, .5, .25), b=.02, seg=2); [m.cyl((0, 1.72, z), .135, .085, Mat('paint', '#2b3034', .1, .5, .25), 'x', 26, b=.01) for z in (-.10, .13)]; [m.cyl((.048, 1.72, z), .035, .012, STL, 'x', 12, d=1) for z in (-.10, .13)]
    m.cyl((0, 1.51, -.22), .045, .13, BLK, 'z', 18); m.cyl((0, 1.51, -.31), .062, .06, BLK, 'z', 20); m.cyl((0, 1.51, -.342), .048, .004, Mat('flat', '#20303a', 0, .05, 0), 'z', 18, d=1); m.cyl((-.03, 1.55, .21), .024, .09, BLK, 'z', 12); m.tube([(.08, 1.47, .03), (.15, 1.47, .03), (.15, 1.40, .03)], .007, STL, 6, d=1); m.tube([(0, 1.34, .06), (.05, 1.30, .42)], .011, STL, 7, d=1); m.ball((.05, 1.30, .43), .02, BLK, 8, d=1); m.cyl((.078, 1.56, -.06), .012, .006, Mat('flat', '#ff2a14', 0, .4, 0, emis=1), 'x', 10, d=1)
def confsack(m):
    B = Mat('burlap', '#b79a68', 0, 1, .1, uv=1.4); rng = np.random.default_rng(4); m.smooth = 70; m.lathe([(0, 0), (.26, .0), (.33, .10), (.33, .42), (.27, .60), (.30, .72), (.26, .70), (.235, .60), (.0, .58)], B, seg=20)
    for i in range(46 if m.lod == 0 else 14): a, r = rng.uniform(0, 6.28), rng.uniform(0, .22) if i % 3 else rng.uniform(.4, .8); m.box((math.cos(a) * r, .60 + rng.uniform(-.01, .05) if r < .3 else .004, math.sin(a) * r), (.045, .004, .03), Mat('flat', ['#c8281e', '#e9b93a', '#1f6d45', '#efe4c6'][i % 4], 0, .9, 0), b=0, r=(rng.uniform(-20, 20) if r < .3 else 0, math.degrees(a) * 3, rng.uniform(-20, 20) if r < .3 else 0), d=1)
def plyarch(m):
    """A triumphal arch in plywood, painted on the side that the cameras get. Faces -Z; the road runs through it along Z."""
    W, H, P = 5.6, 5.1, 2.3
    if m.lod == 2: [m.box((s * (W + P / 2), H / 2, 0), (P, H, .5), CRM, b=0) for s in (-1, 1)]; m.box((0, H + 1.05, 0), (2 * (W + P), 2.1, .5), CRM, b=0); return
    # painted faces, one sheet of plywood thick
    for s in (-1, 1):
        m.box((s * (W + P / 2), H / 2, -.24), (P, H, .04), CRM, b=0); m.box((s * (W + P / 2), H / 2, -.21), (P, H, .02), PLY, b=0)
        for k in (-.62, .62): m.box((s * (W + P / 2) + k, H / 2, -.29), (.34, H - .7, .06), GOLDP, b=.01, seg=1); m.box((s * (W + P / 2) + k, H - .28, -.31), (.52, .16, .09), GOLDP, b=.01, seg=1, d=1); m.box((s * (W + P / 2) + k, .36, -.31), (.52, .20, .09), GOLDP, b=.01, seg=1, d=1)
        m.box((s * (W + P / 2), .12, -.30), (P + .12, .24, .16), RED, b=.01, seg=1, d=1)
    m.box((0, H + 1.05, -.24), (2 * (W + P), 2.1, .04), CRM, b=0); m.box((0, H + 1.05, -.21), (2 * (W + P), 2.1, .02), PLY, b=0); m.box((0, H + .06, -.29), (2 * (W + P) + .2, .20, .12), GOLDP, b=.01, seg=1); m.box((0, H + 2.06, -.30), (2 * (W + P) + .3, .24, .20), GOLDP, b=.01, seg=1)
    for s in (-1, 1):  # the corners of the opening are rounded by hand
        m.prism([(s * W, H - 1.5), (s * W, H), (s * (W - 1.5), H), (s * (W - .95), H - .12), (s * (W - .44), H - .44), (s * (W - .12), H - .95)][::s], .04, CRM, (0, 0, -.24), axis='z', b=0, d=1)
    n = 5; pts = [(math.cos(math.radians(90 + i * 36)) * (.95 if i % 2 == 0 else .38), math.sin(math.radians(90 + i * 36)) * (.95 if i % 2 == 0 else .38)) for i in range(10)]; m.prism(pts, .06, GOLDP, (0, H + 3.0, -.24), axis='z', b=.006, d=1); m.box((0, H + 2.4, -.18), (.12, 1.1, .06), OAK, b=0, d=1)
    for s in (-1, 1): m.col((s * (W + P / 2), H / 2, -.1), (P, H, .5))
    m.col((0, H + 1.05, -.2), (2 * (W + P), 2.1, .3))
    # and what holds it up
    for x in (-W - P + .15, -W - .15, W + .15, W + P - .15):
        m.box((x, (H + 2) / 2, -.12), (.10, H + 2, .12), OAK, b=.004, seg=1); m.box((x, 2.3, 1.02), (.10, 5.1, .12), OAK, b=.004, seg=1, r=(-26, 0, 0), d=1); m.box((x, .06, 1.05), (.10, .12, 2.4), OAK, b=.004, seg=1, d=1)
        for i in range(2): m.lathe([(0, 0), (.24, 0), (.28, .06), (.24, .14), (0, .16)], Mat('burlap', '#a98f62', 0, 1, .1), (x, .12 + i * .15, 2.0), seg=12, sc=None, d=1) if False else m.box((x, .20 + i * .15, 2.0), (.52, .15, .34), Mat('burlap', '#a98f62', 0, 1, .1), b=.06, seg=2, r=(0, i * 24, 0), d=1)
    for y in (H + .35, H + 1.75): m.box((0, y, -.13), (2 * (W + P), .10, .10), OAK, b=.004, seg=1, d=1)
    for y in (1.0, 2.6, 4.2): [m.box((s * (W + P / 2), y, -.13), (P, .10, .10), OAK, b=.004, seg=1, d=1) for s in (-1, 1)]
    for i in range(13): t = (i + .5) / 13; x = -W + 2 * W * t; y = H - .15 - 1.1 * (1 - (2 * t - 1) ** 2) * .7; m.prism([(-.17, 0), (.17, 0), (0, -.36)], .008, Mat('fabric', ['#a81c1c', '#e0aa35', '#1f6d45'][i % 3], 0, 1, 0), (x, y, -.30), axis='z', b=0, d=1)
    m.tube([(-W, H - .15, -.30)] + [(-W + 2 * W * t, H - .15 - .77 * (1 - (2 * t - 1) ** 2), -.30) for t in np.linspace(.08, .92, 9)] + [(W, H - .15, -.30)], .012, BLK, 5, d=1)
def litter(m):
    """A field stretcher."""
    [m.cyl((s * .27, .16, 0), .018, 2.2, OAK, 'z', 8) for s in (-1, 1)]; m.box((0, .165, 0), (.52, .012, 1.86), Mat('fabric', '#5d6242', 0, 1, .1), b=0); [m.box((s * .27, .07, z), (.03, .14, .05), STL, b=0, d=1) for s in (-1, 1) for z in (-.7, .7)]; m.box((0, .22, .0), (.44, .10, 1.7), Mat('fabric', '#8a8468', 0, 1, .05), b=.04, seg=2); m.box((0, .24, -.80), (.40, .10, .26), Mat('fabric', '#d9d2c0', 0, 1, 0), b=.04, seg=2)
def bkettle(m): capital.kettle(m)
def wirephone(m): zagros.fieldphone(m)
def dinars(m):
    """Five of them."""
    for i in range(5): m.box((.01 * i - .02, .004 + i * .006, .008 * (i % 2)), (.16, .005, .075), Mat('flat', '#5f7d5a' if i % 2 else '#71906a', 0, .9, 0), b=0, r=(0, i * 11 - 20, 0))
PACKS = {'retreat': ['landmine', 'minebox', 'portraits', 'gramophone', 'filmcam', 'confsack', 'plyarch', 'bkettle', 'wirephone', 'dinars', 'litter']}
ALL = {k: globals()[k] for k in PACKS['retreat']}
