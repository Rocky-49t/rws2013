"""The telephone exchange of Raqhrad, and what is left of an army: one gun, six shells, one plunger."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from kit import *
BRS = Mat('steel', '#c99a45', 1, .45, .3); STL = Mat('steel', '#6e7478', 1, .6, .4); BAK = Mat('polymer', '#17130f', 0, .5, .2); WOD = Mat('planks', '#6b4326', 0, .8, .2); WOD2 = Mat('planks', '#8d6a42', 0, .9, .4); CRM = Mat('paint', '#cfc7a8', .05, .8, .9); GRN = Mat('paint', '#4b5536', .1, .9, 1.0); TEAL = Mat('paint', '#2f6c68', .1, .8, 1.0); RED = Mat('paint', '#a3201c', .05, .7, .7); GLD = Mat('steel', '#d8a53a', 1, .35, .2); TYR = Mat('polymer', '#22211f', 0, 1.1, .3); PAP = Mat('flat', '#e9e0c4', 0, .95, 0); DRK = Mat('flat', '#141210', 0, .8, 0); WHT = Mat('flat', '#e8e4da', 0, .4, 0); ROPE = Mat('fabric', '#a08a60', 0, 1, .1)
LIT = lambda c, e=1: Mat('flat', c, 0, .5, 0, emis=e)
CORD = [Mat('fabric', c, 0, 1, 0) for c in ('#8a2a22', '#2c5a3c', '#b98a32', '#3a4f7a', '#b9b2a0')]

def gun6(m):
    """The artillery of the Eleven Divisions. Made in 1938, painted in May, with six shells."""
    # carriage, split trail, shield
    m.box((0, .82, .10), (.62, .34, 1.1), GRN, b=.04); m.cyl((0, .62, .05), .075, 1.72, STL, 'x', 12)
    for s in (-1, 1):
        m.cyl((s * .92, .62, .05), .62, .26, TYR, 'x', (30, 18, 10)[m.lod], b=.05); m.cyl((s * 1.02, .62, .05), .34, .12, GRN, 'x', 20, b=.02, d=1); m.cyl((s * 1.09, .62, .05), .11, .06, STL, 'x', 10, d=1); [m.cyl((s * 1.085, .62 + math.cos(a) * .23, .05 + math.sin(a) * .23), .025, .03, STL, 'x', 6, d=0) for a in np.linspace(0, 6.283, 8, endpoint=False)]
        m.tube([(s * .26, .74, .5), (s * .75, .50, 2.0), (s * 1.25, .22, 3.6)], .105, GRN, 8, d=2); m.box((s * 1.32, .16, 3.85), (.34, .46, .10), STL, r=(-18, s * 14, 0), b=.01); m.tube([(s * 1.02, .50, 2.75), (s * 1.30, .52, 2.85), (s * 1.10, .42, 3.15)], .018, STL, 5, d=1)
        m.add([(s * .20, .72, -.55), (s * 1.02, .78, -.40), (s * 1.02, 1.58, -.18), (s * .74, 1.86, -.10), (s * .20, 1.80, -.12)], [(0, 1, 2, 3, 4) if s < 0 else (4, 3, 2, 1, 0)], GRN); m.add([(s * .20, .72, -.53), (s * 1.02, .78, -.38), (s * 1.02, 1.58, -.16), (s * .74, 1.86, -.08), (s * .20, 1.80, -.10)], [(4, 3, 2, 1, 0) if s < 0 else (0, 1, 2, 3, 4)], GRN); [m.cyl((s * x, y, z), .02, .02, STL, 'z', 6, d=0) for x, y, z in ((.3, .9, -.51), (.95, .95, -.36), (.95, 1.5, -.21), (.3, 1.7, -.14))]
    m.box((.62, 1.22, -.31), (.52, .26, .012), GLD, r=(-15, 0, 0), b=.004, d=1); m.sock('plate', (.62, 1.22, -.325), (0, 0, -1))
    # the tube, up at twenty-six degrees, with a counterweight that somebody made out of a safe
    m.node('tube', (0, 1.14, .15))
    with m.at(0, 1.14, .15, 26, 0, 0):
        m.lathe([(0, .55), (.17, .55), (.17, .05), (.145, .0), (.135, -1.1), (.105, -1.2), (.088, -3.1), (.13, -3.12), (.13, -3.38), (.062, -3.38), (.062, -3.0), (0, -3.0)], GRN, axis='z', seg=(26, 16, 9)[m.lod]); m.box((0, 0, .66), (.36, .38, .30), STL, b=.02); m.tube([(.18, .06, .70), (.31, .06, .74), (.31, -.10, .82)], .018, STL, 6, d=1); m.box((0, -.20, -.55), (.26, .16, 1.7), GRN, b=.03); m.cyl((0, .19, -.35), .055, 1.5, STL, 'z', 12, d=1); m.box((0, -.05, .1), (.44, .30, .5), GRN, b=.03, d=1)
        m.box((-.24, .20, .05), (.10, .16, .26), BAK, b=.015, d=1); m.cyl((-.24, .22, -.10), .03, .10, BRS, 'z', 10, d=1)
        for k in range(6): m.cyl((0, 0, -2.10 - k * .10), .098, .035, WHT, 'z', 20, d=1, b=0)
    m.use('root')
    for x, y, z in ((-.42, 1.02, .30), (.44, .95, .42)): m.cyl((x, y, z), .15, .025, STL, 'x', 18, d=1); m.cyl((x, y, z), .12, .03, DRK, 'x', 18, d=1); m.tube([(x, y + .13, z), (x + (.08 if x > 0 else -.08), y + .13, z)], .014, BAK, 5, d=0)
    m.box((-.52, .60, .75), (.34, .05, .34), WOD, b=.01, d=1); m.cyl((-.52, .5, .75), .025, .22, STL, 'y', 6, d=1)
    m.col((0, .9, .1), (2.1, 1.8, 1.1)); m.col((-.8, .4, 2.2), (.5, .6, 3.2), (0, 16, 0)); m.col((.8, .4, 2.2), (.5, .6, 3.2), (0, -16, 0))
def sixbox(m, n=6):
    """A crate for six shells. The lid says: six."""
    m.box((0, .06, 0), (1.18, .05, 1.02), WOD2, b=.006); [m.box((0, .20, z), (1.18, .28, .035), WOD2, b=.005) for z in (-.5, .5)]; [m.box((x, .20, 0), (.035, .28, 1.0), WOD2, b=.005) for x in (-.57, .57)]; [m.box((0, .24, z), (1.12, .05, .04), WOD, b=.004, d=1) for z in (-.22, .24)]
    for i in range(n): x = -.46 + i * .184; m.lathe([(0, .44), (.062, .44), (.062, .06), (.060, .02), (.066, -.02), (.066, -.18), (.050, -.32), (.012, -.45), (0, -.45)], Mat('paint', '#5c6240', .15, .7, .5), (x, .335, 0), axis='z', seg=(16, 10, 6)[m.lod], d=2); m.cyl((x, .335, .30), .064, .28, BRS, 'z', 14, d=1); m.cyl((x, .335, -.09), .067, .03, RED, 'z', 14, d=0)
    m.col((0, .22, 0), (1.2, .42, 1.05)); m.sock('lid', (0, .20, -.52), (0, 0, -1))
def sixnone(m): sixbox(m, 0)
def case6(m): m.ground = False; m.lathe([(0, .24), (.066, .24), (.066, .225), (.060, .22), (.056, -.24), (.050, -.24), (.050, .2), (0, .2)], BRS, axis='z', seg=16); m.cyl((0, 0, .245), .02, .01, STL, 'z', 8, d=1)

def swbay(m):
    """Two hundred lines. In December, eleven of them have somebody at the other end, and it is always the same person."""
    P = Mat('flat', '#1d1a18', 0, .5, 0); m.box((0, .56, .12), (2.3, 1.12, .52), WOD, b=.02); m.box((0, 1.58, .22), (2.3, .95, .32), WOD, b=.02); m.box((0, .93, -.30), (2.3, .06, .58), WOD, b=.015); m.box((0, 1.56, .05), (2.12, .80, .03), P, b=.005, d=1); m.box((0, 2.10, .20), (2.4, .10, .42), WOD, b=.02, d=1); m.box((0, .56, -.155), (2.1, .84, .02), WOD2, b=.01, d=1)
    rng = np.random.default_rng(11); J = Mat('steel', '#b98f4a', 1, .5, .2); on = {(2, 1), (4, 3), (6, 0), (9, 2), (11, 4), (13, 1), (15, 3), (16, 0), (18, 2), (20, 4), (21, 1)}
    for i in range(23):
        for j in range(6):
            x = -.99 + i * .09; y = 1.24 + j * .125
            m.cyl((x, y, .03), .017, .018, J, 'z', 7, d=0)
            if j < 5: m.cyl((x, y + .055, .028), .011, .02, LIT('#ffb040') if (i, j) in on else Mat('flat', '#4a3420', 0, .5, 0), 'z', 6, d=0 if (i, j) not in on else 1)
    for i in range(14):
        x = -.92 + i * .142; u = -.99 + rng.integers(0, 23) * .09; v = 1.24 + rng.integers(0, 6) * .125; c = CORD[i % 5]
        if i % 3 == 2: m.cyl((x, 1.0, -.36), .013, .10, BRS, 'y', 7, d=1); m.cyl((x, 1.055, -.36), .016, .05, c, 'y', 7, d=1); continue
        s = .10 + .05 * (i % 3); m.tube([(x, .96, -.36), (x * .8 + u * .2, 1.05, -.40), ((x + u) / 2, (1.0 + v) / 2 - s, -.26), (u, v - .10, -.06), (u, v, .0)], .0085, c, 6, d=1); m.cyl((u, v, -.01), .014, .07, BRS, 'z', 7, d=1)
    [m.box((-1.0 + i * .11, .965, -.50), (.032, .03, .05), BRS if i % 4 else RED, b=.004, d=0) for i in range(19)]; [m.box((x, 1.16, .03), (.60, .05, .012), PAP, b=0, d=1) for x in (-.7, 0, .7)]
    m.tube([(1.16, 1.5, -.02), (1.22, 1.5, -.06), (1.22, 1.42, -.08)], .010, STL, 5, d=1); m.sock('cards', (0, 2.0, .02), (0, 0, -1)); m.col((0, 1.05, .1), (2.4, 2.1, .75))
def relay(m):
    """It clicks. Every click used to be a conversation."""
    m.box((0, 1.1, 0), (1.3, 2.2, .06), Mat('paint', '#5b615a', .3, .8, .8), b=.004); [m.box((x, 1.1, 0), (.06, 2.24, .34), STL, b=.006) for x in (-.65, .65)]; m.box((0, 2.24, 0), (1.42, .06, .36), STL, b=.006); m.box((0, .05, 0), (1.42, .10, .5), STL, b=.01); rng = np.random.default_rng(4)
    for j in range(9):
        y = .30 + j * .215; m.box((0, y - .085, -.08), (1.24, .012, .16), STL, b=0, d=1)
        for i in range(11):
            if rng.random() < .16: continue
            x = -.55 + i * .11; m.box((x, y, -.10), (.075, .13, .13), CRM if (i + j) % 5 else BRS, b=.004, seg=1, d=2 if (i + j) % 2 else 1); m.cyl((x, y + .01, -.18), .018, .03, BRS, 'z', 6, d=0)
    for i in range(7): x = -.5 + i * .17; m.tube([(x, 2.2, .08), (x + rng.uniform(-.1, .1), 1.5, .12), (x + rng.uniform(-.1, .1), .8, .10), (x, .1, .1)], .014, CORD[i % 5], 5, d=1)
    m.tube([(-.4, 2.26, 0), (-.4, 2.7, .1), (-.2, 3.1, .1)], .03, BAK, 6, d=1); m.col((0, 1.1, 0), (1.4, 2.2, .45))
def cardline(m):
    """Eleven index cards on a string: a name, an accent, and how the family is."""
    m.ground = False; m.tube([(-1.25 + i * .25, -.03 * math.sin(math.pi * i / 10), 0) for i in range(11)], .003, ROPE, 4, d=2); rng = np.random.default_rng(3)
    for i in range(11): x = -1.13 + i * .226; m.box((x, -.09 - .03 * math.sin(math.pi * (i + .5) / 11), 0), (.17, .12, .003), PAP, r=(0, 0, rng.uniform(-5, 5)), b=0); m.box((x, -.035 - .03 * math.sin(math.pi * (i + .5) / 11), 0), (.012, .035, .012), WOD2, b=0, d=1)
    m.sock('ink', (0, -.11, -.004), (0, 0, -1))
def headset(m): m.ground = False; m.tube([(-.085, 0, 0), (-.08, .075, 0), (0, .115, 0), (.08, .075, 0), (.085, 0, 0)], .007, STL, 6); [m.cyl((s * .088, -.01, 0), .034, .024, BAK, 'x', 16) for s in (-1, 1)]; m.tube([(-.09, -.02, -.02), (-.09, -.07, -.08), (-.03, -.09, -.11)], .005, STL, 5, d=1); m.cyl((-.02, -.09, -.115), .018, .02, BAK, 'z', 12, d=1)

def plunger(m):
    """Push down once. Do not lean on it."""
    m.box((0, .19, 0), (.30, .38, .24), WOD, b=.012); m.box((0, .385, 0), (.32, .025, .26), BRS, b=.006); m.node('bar', (0, .38, 0)); m.cyl((0, .54, 0), .014, .34, STL, 'y', 10); m.cyl((0, .71, 0), .022, .34, WOD2, 'x', 12); m.use('root'); [m.cyl((x, .40, .08), .014, .04, BRS, 'y', 8, d=1) for x in (-.08, .08)]; m.tube([(.08, .40, .08), (.16, .30, .16), (.20, .02, .30)], .006, CORD[0], 5, d=1); m.tube([(-.08, .40, .08), (-.10, .25, .18), (.10, .02, .32)], .006, CORD[3], 5, d=1); m.sock('note', (0, .19, -.125), (0, 0, -1)); m.col((0, .3, 0), (.34, .6, .3))
def charge(m):
    """Four sticks, four times, and a kitchen clock that is only there for the look."""
    m.box((0, .10, 0), (.62, .20, .40), WOD2, b=.01)
    for i in range(6):
        for j in range(2): m.cyl((-.235 + i * .094, .235 + j * .075, 0), .036, .36, RED, 'z', 12, b=.004, d=2 if j else 1)
    [m.box((x, .22, 0), (.03, .22, .42), BAK, b=.004, d=1) for x in (-.15, .15)]; m.cyl((0, .36, -.04), .062, .035, BRS, 'y', 18, d=1); m.cyl((0, .379, -.04), .052, .004, WHT, 'y', 18, d=1); m.tube([(.05, .36, .05), (.22, .42, .10), (.34, .18, .22), (.40, .01, .32)], .006, CORD[0], 5, d=1); m.col((0, .18, 0), (.62, .36, .42))
def wirereel(m): m.box((0, .02, 0), (.5, .04, .5), WOD2, b=.005); [m.box((x, .30, 0), (.03, .56, .06), STL, b=.004) for x in (-.20, .20)]; m.cyl((0, .42, 0), .19, .30, CORD[0], 'x', 20); [m.cyl((x, .42, 0), .24, .02, WOD, 'x', 22) for x in (-.155, .155)]; m.tube([(.22, .42, 0), (.30, .42, 0), (.30, .28, 0), (.38, .28, 0)], .012, STL, 6, d=1); m.col((0, .3, 0), (.5, .6, .5))
def callbox(m):
    """Emergency telephone, exit nine. It has been an emergency since May."""
    m.cyl((0, 1.2, .10), .055, 2.4, STL, 'y', 12); m.box((0, 1.36, -.05), (.36, .50, .24), Mat('paint', '#d08a1c', .05, .8, 1.0), b=.02); m.box((0, 1.36, -.172), (.28, .38, .01), DRK, b=.004, d=1); m.box((0, 1.67, -.10), (.46, .03, .42), STL, r=(-9, 0, 0), b=.006); m.box((0, 2.32, -.02), (.46, .26, .10), Mat('flat', '#1d4d38', 0, .7, 0), b=.01); m.box((0, 2.32, -.074), (.40, .20, .006), LIT('#8fa294'), b=0, d=1); m.sock('sign', (0, 2.32, -.08), (0, 0, -1))
    m.tube([(-.06, 1.46, -.21), (-.085, 1.40, -.225), (-.085, 1.28, -.225), (-.06, 1.22, -.21)], .020, BAK, 8); m.tube([(-.06, 1.22, -.21), (-.02, 1.12, -.20), (.05, 1.16, -.19), (.08, 1.24, -.18)], .006, STL, 5, d=1); m.cyl((.07, 1.42, -.18), .045, .02, STL, 'z', 14, d=1); m.cyl((.07, 1.28, -.18), .022, .02, RED, 'z', 12, d=1); m.cyl((0, 0.03, .10), .16, .06, STL, 'y', 12, d=1); m.col((0, 1.2, 0), (.34, 2.4, .36))
def radio11(m):
    """A general's radio. Eleven buttons, one for each division, and none for anybody else."""
    m.ground = False; m.box((0, .17, 0), (.56, .34, .26), GRN, b=.02); m.box((0, .18, -.132), (.50, .28, .012), GLD, b=.004); [m.cyl((-.19 + (i % 6) * .066, .24 - (i // 6) * .075, -.142), .020, .018, RED if i != 6 else Mat('paint', '#e8d9a8', 0, .6, .3), 'z', 12, d=1) for i in range(11)]; m.cyl((.17, .10, -.142), .035, .025, BAK, 'z', 16, d=1); m.box((-.05, .075, -.142), (.26, .05, .01), LIT('#e0a850'), b=0, d=1); m.tube([(-.24, .33, .06), (-.26, .9, .10), (-.22, 1.5, .16)], .006, STL, 5, d=1); m.tube([(.10, .36, .02), (.12, .39, -.03), (.12, .39, -.15), (.10, .36, -.20)], .019, BAK, 8); m.tube([(.10, .36, .02), (.24, .30, .08), (.29, .16, .02)], .006, BAK, 5, d=1); m.tube([(-.28, .30, 0), (-.34, .42, 0), (.34, .42, 0), (.28, .30, 0)], .012, Mat('fabric', '#7a5a34', 0, 1, .2), 5, d=1); m.col((0, .17, 0), (.56, .34, .26))
def tray4(m):
    """Tea for whoever is over there."""
    m.ground = False; m.lathe([(0, 0), (.20, 0), (.235, .022), (.24, .022), (.205, -.006), (0, -.006)], BRS, seg=30); G = Mat('flat', '#d8e6e2', 0, .1, 0); TEA = Mat('flat', '#8a3410', 0, .15, 0)
    for x, z in ((-.09, -.08), (.09, -.07), (-.08, .09), (.09, .10)): m.lathe([(0, .008), (.026, .008), (.030, .03), (.023, .055), (.031, .092), (.029, .092), (.021, .055), (0, .03)], G, (x, 0, z), seg=16); m.lathe([(0, .078), (.0265, .078)], TEA, (x, 0, z), seg=16, d=1); m.cyl((x, .010, z), .045, .006, WHT, 'y', 18, d=1); m.box((x + .02, .016, z + .032), (.05, .003, .006), STL, r=(0, 25, 0), b=0, d=0)
ALL = dict(gun6=gun6, sixbox=sixbox, sixnone=sixnone, case6=case6, swbay=swbay, relay=relay, cardline=cardline, headset=headset, plunger=plunger, charge=charge, wirereel=wirereel, callbox=callbox, radio11=radio11, tray4=tray4)
PACKS = {'exchange': list(ALL)}
