"""What a film crew brings to a war: a clapper, a chair, a camera on rails, and an enemy made of plywood."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from kit import *
WOD = Mat('planks', '#a5814f', 0, .85, .3); WOD2 = Mat('planks', '#c2a06a', 0, .9, .3); PLY = Mat('planks', '#c9a870', 0, .95, .2); BLK = Mat('flat', '#17171a', 0, .75, 0); WHT = Mat('flat', '#e9e4d6', 0, .8, 0)
STL = Mat('steel', '#7c8286', 1, .5, .4); BAK = Mat('polymer', '#17130f', 0, .5, .2); CAN = Mat('fabric', '#1c1a18', 0, 1, .1); RUB = Mat('polymer', '#16161a', 0, .9, .3); SIL = Mat('steel', '#d8dde2', 1, .16, .02); RED = Mat('paint', '#a3171b', .05, .6, .2)
TAN = Mat('flat', '#b89a6a', 0, .92, 0); TAN2 = Mat('flat', '#94794f', 0, .92, 0); DRK = Mat('flat', '#3a3226', 0, .92, 0); SKN = Mat('flat', '#d9a27a', 0, .9, 0); GRN = Mat('flat', '#6f6a4c', 0, .9, 0); GLS = Mat('flat', '#6fa0b4', 0, .6, 0)
P = lambda l: [(y, x) for x, y in l]

def cut(m, pts, z, mat, t=.012, d=2):
    """A flat piece of painted wood, seen from the front: x to the right, y up."""
    m.poly([(x, y, z - t / 2) for x, y in pts] + [(x, y, z + t / 2) for x, y in pts], [tuple(range(len(pts)))[::-1], tuple(range(len(pts), 2 * len(pts)))] + [(i, (i + 1) % len(pts), (i + 1) % len(pts) + len(pts), i + len(pts)) for i in range(len(pts))], mat, b=0, d=d)
def disc(m, x, y, r, z, mat, n=20, t=.012, sy=1): cut(m, [(x + r * math.cos(2 * math.pi * i / n), y + r * sy * math.sin(2 * math.pi * i / n)) for i in range(n)], z, mat, t)
def clapper(m):
    """Take four, or whatever number the chalk says."""
    m.ground = False; m.box((0, -.03, 0), (.30, .21, .010), BLK, b=.002); m.box((0, .092, 0), (.30, .026, .014), WHT, b=.001)
    [m.box((-.115 + i * .066, .092, -.0005), (.030, .0265, .0146), BLK, b=0, shear=None) for i in range(4)]
    with m.at(-.148, .108, 0, rz=17):
        m.box((.15, .013, 0), (.30, .026, .014), WHT, b=.001); [m.box((.035 + i * .066, .013, -.0005), (.030, .0265, .0146), BLK, b=0) for i in range(4)]
    m.cyl((-.146, .104, 0), .010, .020, STL, 'z', 12); [m.box((0, y, -.0055), (.27, .0025, .001), WHT, b=0, d=1) for y in (.04, -.01, -.07)]; [m.box((x, -.10, -.0055), (.0025, .058, .001), WHT, b=0, d=1) for x in (-.05, .05)]
def dchair(m):
    """The chair of the person who decides where the sun is."""
    for s in (-1, 1):
        [m.box((s * .27, .30, 0), (.026, .78, .040), WOD, r=(0, 0, 0) if False else (a, 0, 0), b=.003) for a in (43, -43)]; m.box((s * .27, .60, 0), (.045, .024, .50), WOD, b=.006); m.box((s * .27, .82, .20), (.026, .46, .032), WOD, r=(6, 0, 0), b=.003); m.box((s * .27, .025, 0), (.03, .03, .52), WOD, b=.004)
    m.box((0, .47, 0), (.55, .010, .42), CAN, b=.002); m.box((0, .92, .212), (.58, .19, .010), CAN, r=(6, 0, 0), b=.002); m.col((0, .5, 0), (.6, 1.0, .55))
def dollyrail(m):
    """Six meters of the straightest line in the war."""
    m.ground = False
    for s in (-1, 1): m.cyl((s * .42, .10, 0), .024, 6.0, STL, 'z', 12); [m.box((s * .42, .055, z), (.05, .05, .08), STL, b=.004, d=1) for z in (-2.5, -1.5, -.5, .5, 1.5, 2.5)]
    [m.box((0, .022, z), (1.10, .040, .12), WOD, b=.004) for z in (-2.5, -1.5, -.5, .5, 1.5, 2.5)]
def dolly(m):
    m.box((0, .235, 0), (1.05, .045, 1.75), PLY, b=.006); [m.box((s * .42, .19, 0), (.07, .06, 1.7), STL, b=.006) for s in (-1, 1)]
    for s in (-1, 1):
        for z in (-.7, .7): m.cyl((s * .42, .162, z), .05, .035, RUB, 'x', 16)
    m.tube([(-.42, .25, .84), (-.42, 1.02, 1.02), (.42, 1.02, 1.02), (.42, .25, .84)], .018, STL, 8); m.cyl((.22, .44, .42), .02, .38, STL, 'y', 10); m.cyl((.22, .64, .42), .17, .05, CAN, 'y', 20, b=.012); m.col((0, .3, 0), (1.05, .4, 1.75))
def reflector(m):
    """Lends the sun to people who can't get any."""
    [m.tube([(0, .95, 0), (.40 * math.cos(a), .0, .40 * math.sin(a))], .013, STL, 6) for a in (.4, 2.5, 4.6)]; m.cyl((0, 1.15, 0), .014, .6, STL, 'y', 8)
    with m.at(0, 1.72, 0, rx=-14): m.pipe((0, 0, 0), .62, .60, .02, BAK, 'z', 40); m.cyl((0, 0, 0), .60, .006, SIL, 'z', 40, b=0)
    m.col((0, 1, 0), (.8, 2, .5))
def plytank(m):
    """An Abrams from the front, painted by somebody who has read about one. From behind it is three boards."""
    cut(m, [(-1.83, .42), (1.83, .42), (1.83, 1.18), (1.62, 1.44), (-1.62, 1.44), (-1.83, 1.18)], 0, TAN, .022); cut(m, [(-1.60, 1.44), (1.60, 1.44), (1.46, 2.12), (.95, 2.34), (-.95, 2.34), (-1.46, 2.12)], 0, TAN, .022)
    for s in (-1, 1):
        cut(m, [(s * 1.83, .0), (s * 1.83, 1.02), (s * 1.22, 1.02), (s * 1.22, .0)][::s], -.002, DRK, .026); [cut(m, [(s * 1.80, y), (s * 1.80, y + .045), (s * 1.25, y + .045), (s * 1.25, y)][::s], -.017, TAN2, .008, 1) for y in (.08, .20, .32, .44, .56, .68)]; disc(m, s * 1.42, 1.22, .085, -.014, WHT, 16)
        cut(m, [(s * .55, 1.50), (s * 1.42, 1.50), (s * 1.32, 2.06), (s * .62, 2.06)][::s], -.014, TAN2, .008)
    disc(m, 0, 1.80, .20, -.018, TAN2, 24); disc(m, 0, 1.80, .125, -.026, DRK, 24); disc(m, 0, 1.80, .085, -.032, BLK, 20); cut(m, [(-.78, .62), (.78, .62), (.66, 1.02), (-.66, 1.02)], -.014, TAN2, .008)
    cut(m, [(.42, 2.34), (.92, 2.34), (.92, 2.52), (.78, 2.60), (.56, 2.60), (.42, 2.52)], -.004, TAN2, .020); disc(m, .67, 2.78, .13, -.004, SKN, 18, .020); cut(m, [(.51, 2.80), (.83, 2.80), (.81, 2.92), (.67, 2.98), (.53, 2.92)], -.014, GRN, .010); [disc(m, .67 + s * .05, 2.775, .016, -.017, BLK, 10, .006) for s in (-1, 1)]; cut(m, [(.60, 2.715), (.74, 2.715), (.72, 2.70), (.62, 2.70)], -.017, BLK, .006)
    [m.box((s * .9, 1.12, .045), (.09, 2.2, .06), PLY, b=.004) for s in (-1, 1)]; m.box((0, 1.30, .045), (3.3, .09, .05), PLY, b=.004); [m.box((s * .9, .72, .62), (.07, 1.85, .05), PLY, r=(-42, 0, 0), b=.004) for s in (-1, 1)]; [m.box((s * .9, .03, .62), (.07, .05, 1.25), PLY, b=.004) for s in (-1, 1)]; m.col((0, 1.2, 0), (3.6, 2.4, .1))
def plyman(m):
    """One American. He is standing next to four others who have the same face."""
    cut(m, [(-.20, .0), (-.03, .0), (-.02, .78), (.02, .78), (.03, .0), (.20, .0), (.21, .86), (.27, 1.06), (.25, 1.42), (.08, 1.50), (-.08, 1.50), (-.25, 1.42), (-.27, 1.06), (-.21, .86)], 0, TAN, .020)
    disc(m, 0, 1.60, .105, -.002, SKN, 20, .022, 1.15); cut(m, [(-.135, 1.63), (.135, 1.63), (.13, 1.72), (.07, 1.79), (-.07, 1.79), (-.13, 1.72)], -.012, GRN, .010); [disc(m, s * .04, 1.60, .013, -.014, BLK, 10, .006) for s in (-1, 1)]; cut(m, [(-.045, 1.535), (.045, 1.535), (.03, 1.52), (-.03, 1.52)], -.014, RED, .006)
    cut(m, [(-.17, 1.02), (.17, 1.02), (.18, 1.40), (-.18, 1.40)], -.012, GRN, .008); cut(m, [(-.40, 1.12), (.34, 1.24), (.34, 1.29), (-.40, 1.18)], -.018, BLK, .010); [disc(m, x, y, .045, -.022, SKN, 12, .008) for x, y in ((-.14, 1.17), (.12, 1.23))]; [cut(m, [(s * .02, .0), (s * .22, .0), (s * .22, .11), (s * .04, .12)][::s], -.012, DRK, .008) for s in (-1, 1)]
    m.box((0, .75, .035), (.07, 1.4, .04), PLY, b=.003); m.box((0, .36, .28), (.05, .92, .04), PLY, r=(-38, 0, 0), b=.003); m.col((0, .9, 0), (.5, 1.8, .08))
def costumes(m):
    """Two armies on one rail."""
    [m.box((s * .95, .95, 0), (.04, 1.9, .04), STL, b=.004) for s in (-1, 1)]; [m.box((s * .95, .03, 0), (.05, .05, .62), STL, b=.004) for s in (-1, 1)]; m.cyl((0, 1.86, 0), .016, 1.94, STL, 'x', 10)
    for i in range(9):
        x = -.78 + i * .19; c = (TAN, GRN, RED, TAN2, TAN, WHT, GRN, TAN2, RED)[i]
        with m.at(x, 1.80, 0, ry=6 * math.sin(i * 2.1)): m.poly([(-.05, -.10, -.21), (.05, -.10, -.21), (.05, -.10, .21), (-.05, -.10, .21), (-.055, -.86, -.25), (.055, -.86, -.25), (.055, -.86, .25), (-.055, -.86, .25)], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], c, b=.02, smooth=60); m.tube([(0, .06, 0), (0, -.02, 0), (0, -.10, .18)], .005, STL, 5); m.box((0, -.40, -.25), (.075, .62, .08), c, r=(7, 0, 0), b=.02); m.box((0, -.40, .25), (.075, .62, .08), c, r=(-7, 0, 0), b=.02)
    m.box((-.5, .18, 0), (.62, .32, .42), WOD, b=.006); [m.ball((-.68 + i * .18, .36, .02 * (-1) ** i), .125, GRN if i % 2 else TAN2, 18, sc=(1, .8, 1.1), half=True) for i in range(3)]; m.col((0, 1, 0), (2, 2, .5))
def filmcan(m):
    """A battle, wound up. The label says which one."""
    m.ground = False; m.cyl((0, .022, 0), .19, .042, SIL, 'y', 40, b=.004); m.cyl((0, .046, 0), .193, .010, STL, 'y', 40, b=.003); m.pipe((0, .053, 0), .13, .12, .004, SIL, 'y', 32); m.box((.02, .0525, .03), (.15, .003, .08), WHT, r=(0, 12, 0), b=0); m.box((-.03, .054, -.09), (.20, .002, .025), RED, r=(0, -20, 0), b=0, d=1)
ALL = dict(filmcan=filmcan, clapper=clapper, dchair=dchair, dollyrail=dollyrail, dolly=dolly, reflector=reflector, plytank=plytank, plyman=plyman, costumes=costumes)
PACKS = {'filmset': list(ALL)}
