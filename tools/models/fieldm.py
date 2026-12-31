"""What a field marshal is given: a baton, a crown that somebody else is wearing, soup, and an umbrella."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from kit import *
GOL = Mat('steel', '#e0b045', 1, .32, .2); BRS = Mat('steel', '#c99a45', 1, .45, .3); STL = Mat('steel', '#8a9094', 1, .5, .3); CHR = Mat('steel', '#c8ccd0', 1, .22, .1); BAK = Mat('polymer', '#17130f', 0, .5, .2); WOD = Mat('planks', '#6b4326', 0, .8, .2); WOD2 = Mat('planks', '#8d6a42', 0, .9, .4)
VEL = Mat('fabric', '#7c1016', 0, 1, .05); RED = Mat('paint', '#8a1216', .05, .55, .35); BLK = Mat('fabric', '#1b1b20', 0, 1, .1); WHT = Mat('flat', '#ece6d8', 0, .35, 0); PAP = Mat('flat', '#e9dfc4', 0, .95, 0); SOUP = Mat('flat', '#b5642a', 0, .25, 0); GRN = Mat('paint', '#5c6549', .1, .8, .9)

def batonw(m):
    """About as long as a forearm. Held at one end, and pointed at whoever is still listening."""
    m.ground = False; r = 24 if m.lod == 0 else 14
    with m.at(0, 0, 0, rx=52):
        m.cyl((0, 0, -.14), .0185, .40, RED, 'z', r, b=.002); [m.cyl((0, 0, z), .0235, .045, GOL, 'z', r, b=.003) for z in (.075, -.355)]; [m.cyl((0, 0, z), .0205, .011, GOL, 'z', r, b=.002) for z in (.04, -.07, -.18, -.29)]
        for k in range(3):
            for i in range(6): a = i * math.pi / 3 + k * .5; m.prism([(.0075 * (1 if j % 2 == 0 else .42) * math.sin(math.pi * j / 5), .0075 * (1 if j % 2 == 0 else .42) * math.cos(math.pi * j / 5)) for j in range(10)], .0014, GOL, (.0187 * math.cos(a), .0187 * math.sin(a), -.015 - k * .11), axis='x', r=(0, 0, math.degrees(a)), b=0, d=2)
        m.ball((0, 0, -.385), .017, GOL, 16); m.ball((0, 0, .102), .015, GOL, 14)
    m.sock('muzzle', (0, .24, -.24)); m.sock('eye', (0, .09, .16)); m.sock('grip', (0, -.03, .02)); m.sock('fore', (-.24, -.34, .10))
def umbrella(m):
    """The Ministry's own. It keeps the rain off about two thirds of one person."""
    n = 8; R = .56; top = 1.02
    ring = lambda ra, y: [(ra * math.cos(2 * math.pi * k / n), y, ra * math.sin(2 * math.pi * k / n)) for k in range(n)]
    rows = [ring(.02, top), ring(R * .42, top - .05), ring(R * .78, top - .155), ring(R, top - .29)]; V = [p for q in rows for p in q]; F = [(a * n + k, a * n + (k + 1) % n, (a + 1) * n + (k + 1) % n, (a + 1) * n + k) for a in range(3) for k in range(n)]
    m.add(V, F, BLK, smooth=60); m.add([(x, y - .004, z) for x, y, z in V], [f[::-1] for f in F], BLK, smooth=60)
    for k in range(n): a = 2 * math.pi * k / n; m.tube([(0, top - .02, 0), (R * .42 * math.cos(a), top - .062, R * .42 * math.sin(a)), (R * math.cos(a), top - .30, R * math.sin(a))], .0035, STL, 4, d=1)
    m.cyl((0, .54, 0), .0085, .98, STL, 'y', 10); m.cyl((0, top + .035, 0), .006, .07, STL, 'y', 8); m.tube([(0, .10, 0), (0, .0, 0), (0, -.05, .02), (0, -.065, .055), (0, -.04, .085)], .0135, WOD, 10); m.ground = False
def crownhat(m):
    """The ninth. It is a little large for a quartermaster."""
    m.ground = False; m.lathe([(.118, 0), (.126, .012), (.126, .05), (.118, .058), (.112, .05), (.112, .006)], GOL, seg=32); m.ball((0, .055, 0), .108, VEL, 22, sc=(1, .78, 1), half=True)
    for i in range(8):
        a = i * math.pi / 4; c, s_ = math.cos(a), math.sin(a); m.box((.121 * c, .092, .121 * s_), (.042, .09, .006), GOL, r=(0, 90 - math.degrees(a), 0), taper=(.12, 1), b=.001); m.ball((.123 * c, .145, .123 * s_), .0095, GOL, 10); m.ball((.128 * c, .03, .128 * s_), .008, (RED, Mat('paint', '#1f4a8a', .1, .3, 0), Mat('paint', '#1f6a3c', .1, .3, 0))[i % 3], 10, d=1)
    m.lathe([(.119, -.012), (.131, -.012), (.131, .012), (.119, .012)], WHT, seg=26, d=1); m.cyl((0, .142, 0), .004, .03, GOL, 'y', 8); m.ball((0, .165, 0), .014, GOL, 14)
def soup(m):
    """Lentils. One of sixty seven."""
    m.lathe([(.0, .0), (.045, .0), (.05, .012), (.085, .032), (.105, .062), (.108, .064), (.100, .062), (.08, .04), (.0, .028)], WHT, seg=30); m.lathe([(.0, .046), (.088, .046)], SOUP, seg=26); m.lathe([(.106, .0615), (.109, .0655), (.104, .0655)], RED, seg=30, d=1)
    m.tube([(.03, .05, .02), (.10, .078, .045), (.17, .085, .07)], .0042, CHR, 6); m.ball((.022, .049, .017), .018, CHR, 12, sc=(1.4, .3, .9)); m.ground = False
def hatchd(m):
    """A small steel flap, one cup wide."""
    m.ground = False; m.box((0, 0, 0), (.62, .47, .035), GRN, b=.006); m.box((0, 0, .02), (.50, .35, .012), STL, b=.004, d=1); m.tube([(-.07, -.10, .025), (-.07, -.10, .06), (.07, -.10, .06), (.07, -.10, .025)], .009, BRS, 8); [m.cyl((x, .225, .02), .013, .10, STL, 'x', 10, d=1) for x in (-.2, .2)]; m.bolts([(x, y, .026) for x in (-.22, .22) for y in (-.14, .14)], .010, STL, 'z')
def mike12(m):
    """It has heard forty speeches about the weather."""
    m.lathe([(.0, 0), (.088, 0), (.09, .012), (.05, .024), (.018, .034), (.0, .034)], BAK, seg=28); m.cyl((0, .13, 0), .0085, .20, CHR, 'y', 12)
    with m.at(0, .275, 0, rx=-12):
        m.box((0, 0, 0), (.072, .115, .052), CHR, b=.020, seg=4); [m.box((0, -.036 + i * .0145, 0), (.074, .0048, .054), BAK, b=.001, d=1) for i in range(6)]; m.box((0, 0, 0), (.012, .118, .056), CHR, b=.004, d=1)
def penset(m):
    """Two golden pens on a marble foot. Neither has ever been asked to write."""
    m.box((0, .012, 0), (.24, .024, .13), Mat('marble', '#2e4a3a', 0, .3, 0), b=.004); [m.lathe([(.0, .024), (.013, .024), (.017, .05), (.012, .052), (.0, .045)], GOL, (x, 0, -.015), seg=16) for x in (-.07, .07)]
    for x in (-.07, .07): m.cyl((x * 1.12, .125, -.045), .0055, .17, GOL, 'y', 12, r=(-24, 0, -x * 170)); m.ball((x * 1.33, .20, -.082), .0085, GOL, 10, d=1)
    m.ball((0, .045, .01), .022, GOL, 18)
def formpile(m):
    """The only paper that Department Q did not ask for."""
    rnd = np.random.default_rng(4); [m.box((rnd.uniform(-.008, .008), .010 + i * .0205, rnd.uniform(-.008, .008)), (.24, .019, .32), PAP, r=(0, rnd.uniform(-4, 4), 0), b=.001, seg=1, d=2 if i % 2 else 1) for i in range(12)]; m.box((0, .125, 0), (.27, .004, .022), Mat('fabric', '#a08a60', 0, 1, .1), b=0, d=1); [m.box((0, .125, s * .163), (.02, .25, .003), Mat('fabric', '#a08a60', 0, 1, .1), b=0, d=1) for s in (-1, 1)]
def spike12(m):
    """A film light, borrowed from the Ministry. The bulb is real."""
    [m.tube([(0, 1.05, 0), (.42 * math.cos(a), .0, .42 * math.sin(a))], .013, STL, 6) for a in (.4, 2.5, 4.6)]; m.cyl((0, 1.35, 0), .014, .75, STL, 'y', 8)
    with m.at(0, 1.78, 0, rx=-10): m.cyl((0, 0, .02), .15, .26, BAK, 'z', 26, b=.01); m.cyl((0, 0, -.115), .135, .02, Mat('flat', '#fff2cf', 0, .2, 0, emis=5), 'z', 26); m.pipe((0, 0, -.13), .155, .135, .06, STL, 'z', 26); [m.box((0, s * .175, -.215), (.27, .004, .16), BAK, r=(s * 24, 0, 0), b=0, d=1) for s in (-1, 1)]; [m.box((s * .175, 0, -.215), (.004, .27, .16), BAK, r=(0, -s * 24, 0), b=0, d=1) for s in (-1, 1)]
    m.col((0, .9, 0), (.5, 1.8, .5))
ALL = dict(umbrella=umbrella, crownhat=crownhat, soup=soup, hatchd=hatchd, mike12=mike12, penset=penset, formpile=formpile, spike12=spike12)
PACKS = {'fieldm': list(ALL)}
