"""Electricity: what carries it, who is not allowed to have any, and where all of it goes."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from kit import *
RUB = Mat('polymer', '#1b1a19', 0, .62, .35); RUB2 = Mat('polymer', '#2a2623', 0, .7, .5); YEL = Mat('paint', '#c8a02a', .05, .7, .7); STL = Mat('steel', '#6e7478', 1, .55, .45); DRK = Mat('steel', '#2c2e30', .9, .6, .4); GRY = Mat('paint', '#77807c', .15, .7, .9)
CON = Mat('concrete', '#8f8c85', 0, .92, .5); CON2 = Mat('concrete', '#6c6a65', 0, .95, .6); BRS = Mat('steel', '#c99a45', 1, .45, .3); WOD = Mat('planks', '#6b4326', 0, .85, .4); POR = Mat('paint', '#d8d2c4', .0, .35, .2); WOOL = Mat('fabric', '#b9b2a6', 0, 1, .3); CARD = Mat('burlap', '#8d6f4c', 0, 1, .3); BLK = Mat('flat', '#0c0c0d', 0, .6, 0); RED = Mat('paint', '#9a2018', .1, .5, .4)
# metal = 1 means: runs on its own battery, and does not care about the blackout
LIT = lambda c, r=.5: Mat('flat', c, 1, r, 0, emis=1)

def _run(m, x, y, r, s, band=True, wob=0.0):
    """One cable, four metres along Z, with ends that overlap the next one."""
    n = (10, 7, 5)[m.lod]; k = (5, 3, 2)[m.lod]; P = [(x + wob * math.sin(i / (k - 1) * math.pi) * s, y, -2.06 + 4.12 * i / (k - 1)) for i in range(k)]; m.tube(P, r, RUB, n, d=2)
    for z in (-2.0, 2.0): m.cyl((x, y, z), r * 1.10, r * 1.5, RUB2, 'z', n, d=1)
    if band: m.cyl((x + wob * .7 * s, y, -1.0), r * 1.05, .10, YEL, 'z', n, d=1)
def kab1(m): _run(m, 0, .028, .030, 1, False, .05)
def kab4(m): _run(m, 0, .078, .085, 1, True, .06)
def kab43(m):
    """Three of them, going the same way."""
    for i, (x, y) in enumerate(((-.19, .078), (0, .078), (.19, .078), (-.095, .225), (.10, .228))): _run(m, x, y, .085, 1 if i % 2 else -1, i % 2 == 0, .02)
    for z in (-1.2, 1.2): m.box((0, .165, z), (.62, .35, .05), STL, b=.02, d=1)
def kab49(m):
    """Eleven, on a tray, as thick as a person. Rain does not stay on it."""
    k = 0
    for row, w in enumerate((5, 4, 2)):
        for i in range(w): x = (i - (w - 1) / 2) * .215; _run(m, x, .16 + row * .185, .098, 1 if k % 2 else -1, k % 3 == 0, .012); k += 1
    m.box((0, .035, 0), (1.24, .05, 4.06), DRK, b=.01); [m.box((x, .12, 0), (.03, .20, 4.06), DRK, b=.006) for x in (-.62, .62)]
    for z in (-1.35, 0, 1.35): m.tube([(-.63, .1, z), (-.60, .42, z), (-.30, .66, z), (.30, .66, z), (.60, .42, z), (.63, .1, z)], .022, STL, 6, d=1)
    m.col((0, .33, 0), (1.26, .62, 4.0))
def jbox9(m):
    """Where one cable becomes several. The telephone on the side goes to the power plant, and so does the bill."""
    m.box((0, .12, .02), (1.30, .24, .62), CON, b=.02); m.box((0, .98, .06), (1.16, 1.50, .44), GRY, b=.02); m.box((0, 1.77, .02), (1.30, .07, .66), GRY, r=(5, 0, 0), b=.015)
    m.box((0, .98, -.165), (1.04, 1.36, .012), BLK, b=0); 
    for s in (-1, 1): m.box((s * .90, .98, -.40), (.05, 1.40, .50), GRY, b=.008, r=(0, s * 24, 0), d=2); [m.cyl((s * .60, y, -.18), .02, .10, STL, 'y', 8, d=1) for y in (.42, 1.5)]
    for i, x in enumerate((-.34, 0, .34)):
        for j, y in enumerate((1.36, .86)): m.lathe([(0, 0), (.055, 0), (.075, -.03), (.045, -.05), (.075, -.08), (.045, -.10), (.06, -.13), (0, -.13)], POR, (x, y, -.17), axis='z', seg=(14, 9, 6)[m.lod], d=1); m.cyl((x, y, -.32), .022, .06, BRS, 'z', 8, d=1)
        m.box((x, 1.11, -.325), (.05, .54, .014), BRS, b=.003, d=1); m.tube([(x, .86, -.33), (x * 1.1, .55, -.40), (x * 1.3, .24, -.44), (x * 1.5, .09, -.62), (x * 1.6, .08, -.9)], .062, RUB, (9, 6, 4)[m.lod])
    m.box((-.40, 1.62, -.168), (.16, .10, .012), LIT('#ff5a30', .5), b=.004, d=1)
    with m.at(.66, 1.18, -.02, 0, 90, 0): m.box((0, 0, 0), (.22, .30, .12), DRK, b=.02); m.tube([(-.0, .11, .09), (-.0, .13, .12), (.0, -.09, .12), (.0, -.12, .09)], .022, BLK, 7, d=1); [m.ball((0, y, .10), .036, BLK, d=1) for y in (.11, -.11)]
    m.sock('plate', (0, 1.60, -.172), (0, 0, -1)); m.col((0, .92, .06), (1.24, 1.84, .56))
def lampbox9(m):
    """A switch for one street lamp. It is locked, but only on Sundays."""
    m.cyl((0, .6, 0), .035, 1.2, STL, 'y', 9); m.box((0, 1.30, 0), (.30, .42, .17), GRY, b=.02); m.box((0, 1.53, -.02), (.36, .03, .24), GRY, b=.01, d=1); m.cyl((0, 1.26, -.10), .055, .03, BLK, 'z', 14, d=1); m.box((0, 1.29, -.13), (.028, .13, .03), RED, b=.008, d=1); m.box((0, 1.42, -.088), (.16, .05, .006), YEL, b=0, d=1); m.col((0, .75, 0), (.3, 1.5, .2))
def redlamp9(m):
    """The only light with a permit."""
    m.ground = False; m.cyl((0, .02, 0), .075, .04, DRK, 'y', 14); m.cyl((0, .12, 0), .058, .16, LIT('#ff2a14', .8), 'y', 14); m.cyl((0, .225, 0), .07, .05, DRK, 'y', 14, r2=.03); [m.tube([(math.cos(a) * .066, .03, math.sin(a) * .066), (math.cos(a) * .066, .21, math.sin(a) * .066)], .005, STL, 4, d=0) for a in (0, 1.57, 3.14, 4.71)]; m.tube([(-.06, .22, 0), (-.05, .31, 0), (.05, .31, 0), (.06, .22, 0)], .006, STL, 5, d=1)
def _battery(m, on):
    m.box((0, .24, 0), (.62, .48, .46), WOD, b=.01); m.box((0, .60, 0), (.34, .22, .20), BLK, b=.015); [m.cyl((x, .73, 0), .018, .04, BRS, 'y', 8, d=1) for x in (-.11, .11)]; m.cyl((0, .98, .16), .014, 1.0, STL, 'y', 8); m.tube([(0, 1.47, .16), (0, 1.55, .10), (0, 1.55, -.02), (0, 1.50, -.04)], .010, STL, 6)
    m.tube([(-.11, .74, 0), (-.20, .95, .06), (-.02, 1.2, .15), (0, 1.5, .02)], .007, RED, 5, d=1); m.tube([(.11, .74, 0), (.19, .92, .06), (.02, 1.1, .16), (0, 1.5, .02)], .007, BLK, 5, d=1); m.cyl((0, 1.46, -.04), .024, .06, BRS, 'y', 10); m.ball((0, 1.385, -.04), .052, LIT('#ffe2a8', 1.6) if on else Mat('flat', '#8d8d82', 0, .12, 0)); m.sock('sign', (0, .24, -.235), (0, 0, -1)); m.col((0, .36, 0), (.62, .72, .46))
def bulb9(m): _battery(m, True)
def bulb9x(m): _battery(m, False)
def gen9(m):
    """A stand for a bicycle that is not going anywhere, and what its wheel turns."""
    for s in (-1, 1): m.tube([(s * .30, .02, .72), (s * .10, .36, .56), (s * .30, .02, .38)], .016, STL, 6)
    m.box((0, .03, 1.02), (.34, .05, .40), WOD, b=.008); m.cyl((0, .22, 1.02), .11, .26, GRY, 'x', 18, b=.015); [m.cyl((x, .22, 1.02), .115, .018, DRK, 'x', 18, d=1) for x in (-.06, 0, .06)]; m.cyl((0, .24, .90), .045, .06, RUB, 'x', 12, d=1); m.tube([(.12, .26, 1.05), (.26, .08, 1.2), (.7, .02, 1.3), (1.4, .02, 1.2)], .010, BLK, 5, d=1)
def cover9(m):
    """A blanket with somebody under it. Which colour depends on the family."""
    m.ground = False; nx, nz = (13, 9, 6)[m.lod], (19, 12, 7)[m.lod]; V = []; F = []; rnd = np.random.default_rng(4); w = rnd.uniform(-1, 1, (nx, nz))
    for i in range(nx):
        for j in range(nz): u = -1 + 2 * i / (nx - 1); t = j / (nz - 1); body = .27 * (1 - .28 * abs(t - .28) - .30 * max(0, t - .5)) + (.05 if t > .92 else 0); y = body * max(0, 1 - abs(u) ** 2.6) ** .7 + .012 + .010 * w[i][j] * (1 - abs(u)); V.append((u * (.62 + .04 * math.sin(t * 9)) + .01 * w[i][j], y * 1.28, -.60 + 1.66 * t + .02 * w[i][j] * (t in (0, 1))))
    F = [(i * nz + j, i * nz + j + 1, (i + 1) * nz + j + 1, (i + 1) * nz + j) for i in range(nx - 1) for j in range(nz - 1)]; m.poly(V, F, Mat('fabric', '#ffffff', 0, 1, .3, tint=1), smooth=60)
def mat9(m):
    m.box((0, .025, 0), (.92, .045, 1.95), CARD, b=.012); m.box((0, .075, -.80), (.52, .09, .30), WOOL, b=.04, d=1)
def qhouse9(m):
    """Fourteen metres by ten, six metres high, no windows, no number. It is not on the city plan. The plan has a hole there."""
    W, D, H = 14.0, 10.0, 5.6
    # walls with a recess for the door on the -Z side
    m.box((-4.6, H / 2, -D / 2 + .25), (4.8, H, .5), CON, b=.03); m.box((4.6, H / 2, -D / 2 + .25), (4.8, H, .5), CON, b=.03); m.box((0, H - 1.15, -D / 2 + .25), (4.4, 2.3, .5), CON, b=.03); m.box((0, 1.65, -D / 2 + 1.35), (4.4, 3.3, .3), CON2, b=.02); [m.box((s * 2.35, 1.65, -D / 2 + .85), (.3, 3.3, 1.2), CON, b=.02) for s in (-1, 1)]
    m.box((0, H / 2, D / 2 - .25), (W, H, .5), CON, b=.03); [m.box((s * (W / 2 - .25), H / 2, 0), (.5, H, D - 1.0), CON, b=.03) for s in (-1, 1)]; m.box((0, H + .15, 0), (W + .7, .42, D + .7), CON2, b=.04)
    for s in (-1, 1):
        for i in range(3): m.box((s * (W / 2 + .06), H / 2 - .1, -3.0 + i * 3.0), (.34, H - .3, .42), CON, b=.03, d=2)
    for i in range(5): m.box((-5.6 + i * .62 if i < 3 else 3.7 + (i - 3) * .62, H - .9, -D / 2 - .01), (.40, .60, .06), DRK, b=.01, d=2); 
    for x in (-3.8, 0, 3.8): m.box((x, H + .85, 1.4), (2.6, 1.1, 2.6), GRY, b=.04); m.cyl((x, H + 1.44, 1.4), 1.02, .12, DRK, 'y', (22, 14, 8)[m.lod], d=2); [m.box((x, H + .5 + k * .16, .08), (2.3, .05, .04), DRK, b=0, d=1) for k in range(5)]
    # the place where eleven cables go in on the right, and a step that nobody has worn down
    m.box((4.7, .55, -D / 2 - .30), (1.7, 1.1, .75), CON2, b=.03); m.box((4.7, .50, -D / 2 - .70), (1.36, .78, .10), BLK, b=0); m.box((0, .06, -D / 2 + .1), (3.6, .12, 1.9), CON2, b=.02); m.box((0, 3.36, -D / 2 - .05), (4.6, .18, .9), CON2, b=.02)
    m.cyl((1.05, 3.05, -D / 2 + 1.10), .06, .22, DRK, 'z', 10, d=1); m.ball((1.05, 3.05, -D / 2 + .98), .085, LIT('#ff2a14', .8), d=1); m.sock('plate', (0, 2.72, -D / 2 + 1.19), (0, 0, -1))
    m.col((-4.6, H / 2, -D / 2 + .7), (4.8, H, 1.4)); m.col((4.6, H / 2, -D / 2 + .7), (4.8, H, 1.4)); m.col((0, H - 1.0, -D / 2 + .7), (4.5, 2.4, 1.4)); m.col((0, H / 2, .75), (W, H, D - 1.6)); m.col((4.7, .55, -D / 2 - .30), (1.7, 1.1, .8))
def qdoor9(m):
    """No handle on this side."""
    m.box((0, 1.12, 0), (1.24, 2.24, .10), GRY, b=.02); [m.box((0, y, -.06), (1.12, .10, .03), DRK, b=.008) for y in (.30, 1.10, 1.92)]; [m.cyl((x, y, -.075), .022, .02, STL, 'z', 8, d=0) for x in (-.5, -.25, 0, .25, .5) for y in (.30, 1.10, 1.92)]; m.box((0, 1.12, .0), (1.44, 2.44, .06), DRK, b=.015); m.box((0, 1.42, -.062), (.44, .10, .03), BLK, b=.004); m.box((0, 1.475, -.085), (.50, .035, .03), BRS, b=.006, d=1); m.box((0, .012, -.10), (1.3, .024, .16), DRK, b=.004, d=1); m.col((0, 1.12, 0), (1.44, 2.4, .14))
def trafo9(m):
    """It hums in B flat."""
    m.box((0, .12, 0), (2.5, .24, 1.9), CON, b=.03); m.box((0, 1.10, 0), (1.7, 1.6, 1.0), GRY, b=.04); [m.box((-.80 + i * .20, 1.05, s * .72), (.05, 1.3, .44), GRY, b=.01, d=2) for i in range(9) for s in (-1, 1)]; m.cyl((0, 2.36, .0), .19, 1.1, GRY, 'x', 16, d=2)
    for x in (-.55, 0, .55): m.lathe([(0, 0), (.09, 0), (.13, .05), (.07, .10), (.13, .17), (.07, .22), (.12, .29), (.06, .34), (.03, .52), (0, .52)], POR, (x, 1.90, -.30), axis='y', seg=(14, 9, 6)[m.lod]); m.tube([(x, 2.4, -.30), (x * 1.1, 2.75, -.5), (x * 1.3, 2.2, -1.1), (x * 1.3, .3, -1.25), (x * 1.3, .06, -1.6)], .034, RUB, 6, d=1)
    m.col((0, 1.1, 0), (2.4, 2.2, 1.9))
def board9(m):
    """Four switches, one bus bar, and not enough for everybody."""
    m.box((0, .06, .04), (2.10, .12, .50), CON, b=.02); m.box((0, .98, .06), (2.0, 1.76, .16), GRY, b=.02); m.box((0, 1.05, -.03), (1.84, 1.42, .02), Mat('paint', '#3d4a4c', .1, .7, .5), b=0); m.box((0, 1.92, .0), (2.12, .06, .44), GRY, r=(6, 0, 0), b=.012); [m.cyl((s * .98, .9, .16), .035, 1.8, STL, 'y', 8, d=1) for s in (-1, 1)]
    m.box((0, 1.60, -.05), (1.70, .035, .02), BRS, b=.004)
    for i in range(4):
        x = -.66 + i * .44; m.box((x, 1.52, -.05), (.05, .16, .02), BRS, b=.003, d=1); m.box((x, 1.40, -.06), (.13, .09, .04), POR, b=.01, d=1); m.box((x, .98, -.06), (.13, .09, .04), POR, b=.01, d=1); m.box((x, .72, -.05), (.05, .42, .02), BRS, b=.003, d=1); m.cyl((x, 1.74, -.045), .062, .03, STL, 'z', 16, d=1); m.box((x, .78, -.062), (.37, .15, .012), POR, b=.003, d=1)
    m.cyl((0, .28, -.05), .16, .04, STL, 'z', 24); m.cyl((0, .28, -.072), .14, .01, POR, 'z', 24, d=1)
    m.col((0, .95, .06), (2.05, 1.9, .30))
def lever9(m):
    """Pivot at the bottom. Up is on."""
    m.ground = False; [m.box((x, .21, 0), (.012, .44, .035), BRS, b=.003) for x in (-.032, .032)]; m.box((0, .40, 0), (.10, .035, .04), BLK, b=.008, d=1); m.cyl((0, .40, -.10), .020, .18, BLK, 'z', 10, d=2)
def lit9(m): m.ground = False; m.ball((0, 0, 0), .11, LIT('#ffe2b0', 1.5)); m.cyl((0, .10, 0), .05, .10, DRK, 'y', 10)
def meter9(m):
    """A clamp meter: it bites the cable and says what goes through."""
    m.ground = False; m.box((0, .09, 0), (.075, .18, .035), YEL, b=.008); m.box((0, .125, -.019), (.055, .045, .004), LIT('#a8d8a0', .8), b=.001, d=1); m.cyl((0, .065, -.02), .020, .010, BLK, 'z', 14, d=1); m.tube([(math.sin(a) * .045, .225 - math.cos(a) * .045, 0) for a in np.linspace(-2.9, 2.9, 11)], .010, RED, 6); m.box((.045, .15, 0), (.03, .05, .02), RED, b=.005, d=1)
def pilot9(m): m.ground = False; m.ball((0, 0, 0), .05, LIT('#7dff8a', .8))
def needle9(m): m.ground = False; m.box((0, .055, 0), (.010, .125, .006), Mat('paint', '#b01c12', 0, .6, 0), b=.001); m.cyl((0, 0, 0), .014, .012, BLK, 'z', 10, d=1)
def heat9(m):
    """An electric heater on a stand, for somebody who is made of gold."""
    m.box((0, .03, 0), (.7, .05, .5), DRK, b=.01); m.cyl((0, .7, .0), .03, 1.3, STL, 'y', 8); m.box((0, 1.45, 0), (.95, .52, .10), DRK, r=(-14, 0, 0), b=.02); [m.cyl((0, 1.29 + i * .105, -.075 + i * .026), .020, .84, LIT('#ff6a22', .9), 'x', 8) for i in range(4)]; m.col((0, .8, 0), (.8, 1.6, .5))
ALL = dict(lit9=lit9, meter9=meter9, board9=board9, lever9=lever9, pilot9=pilot9, needle9=needle9, heat9=heat9, kab1=kab1, kab4=kab4, kab43=kab43, kab49=kab49, jbox9=jbox9, lampbox9=lampbox9, redlamp9=redlamp9, bulb9=bulb9, bulb9x=bulb9x, gen9=gen9, cover9=cover9, mat9=mat9, qhouse9=qhouse9, qdoor9=qdoor9, trafo9=trafo9)
PACKS = {'strom9': list(ALL)}
