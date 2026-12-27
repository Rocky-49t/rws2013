"""Things from Tufflandia, which are all the same gray, and things from a garden in Riyadh, which are not."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from kit import *
G = Mat('polymer', '#3a4246', .1, .62, .12); D = Mat('polymer', '#252c2e', .1, .5, .1); E = Mat('flat', '#8fd8e8', 0, .3, 0, emis=1); GL = Mat('flat', '#0c1114', .9, .05, 0); STL = Mat('steel', '#8d9295', .8, .45, .3); PAPER = Mat('flat', '#d9dcdc', 0, .9, 0)
WOOD = Mat('planks', '#7a5f40', 0, 1, .2); CUT = Mat('planks', '#c7a06a', 0, 1, 0); SOIL = Mat('dirt', '#8f7350', 0, 1, 0); ROCK = Mat('sandstone', '#c9b48e', 0, 1, .2); GLASS = Mat('flat', '#cdd6c0', 0, .12, 0, trans=1); LEM = Mat('paint', '#e8c22e', 0, .6, 0); LID = Mat('paint', '#7d2f26', .2, .5, .4)
def tuffcrate(m):
    """The crate. Rounded, seamless, slightly warm to the touch."""
    m.smooth = 40; m.box((0, .78, 0), (2.5, 1.26, 1.5), G, b=.14, seg=4); m.box((0, .10, 0), (2.2, .16, 1.24), D, b=.03); m.box((0, 1.20, 0), (2.53, .03, 1.53), D, b=.012, d=1); m.box((0, .42, 0), (2.53, .03, 1.53), D, b=.012, d=1)
    for sx in both(m): m.box((1.0, .78, -.755), (.16, .5, .03), D, b=.01, d=1); m.box((1.0, .80, -.775), (.05, .22, .012), E, b=0, d=1); m.box((1.26, .82, 0), (.05, .16, .62), D, b=.03, d=1); m.box((.92, .10, 0), (.2, .2, 1.5), D, b=.03, d=1)
    m.box((0, .80, -.765), (.9, .44, .03), D, b=.015, d=1); m.box((0, .80, -.785), (.82, .36, .008), PAPER, b=0, d=1); [m.box((-.02, .90 - i * .055, -.791), (.62 - (i % 3) * .11, .018, .004), D, b=0, d=0) for i in range(5)]; m.col((0, .72, 0), (2.5, 1.44, 1.5))
def tuffdrone(m):
    """Item 1 of 1. Six rotors, one eye and no obvious way in."""
    m.smooth = 44; m.ground = False; m.lathe([(0, -.17), (.20, -.15), (.33, -.06), (.36, .02), (.30, .10), (.14, .15), (0, .16)], G, (0, 0, 0), 'y', 30); m.cyl((0, .01, 0), .365, .02, D, 'y', 30, d=1); m.ball((0, -.09, -.27), .085, GL, 16); m.cyl((0, -.09, -.315), .05, .01, E, 'z', 14, d=1); m.box((0, -.20, .06), (.16, .10, .34), D, b=.02, d=1); m.cyl((0, -.22, -.16), .022, .22, D, 'z', 10, d=1)
    for i in range(6):
        a = math.radians(30 + i * 60); x, z = math.cos(a), math.sin(a); m.tube([(x * .30, .02, z * .30), (x * .62, .07, z * .62)], .022, D, 8, d=1); m.cyl((x * .64, .09, z * .64), .05, .10, G, 'y', 14, d=1); m.cyl((x * .64, .02, z * .64), .02, .05, E, 'y', 8, d=1)
        m.node(f'r{i}', (x * .64, .15, z * .64)); [m.box((x * .64 + dx, .155, z * .64), (.27, .006, .034), D, r=(0, 0, 8 if dx > 0 else -8), b=0, d=2) for dx in (-.14, .14)]; m.use('root')
    m.col((0, 0, 0), (1.3, .4, 1.3)); m.sock('eye', (0, -.09, -.34)); m.sock('muzzle', (0, -.22, -.30))
def board(m):
    """A folding sign for the pavement."""
    for z, r in ((-.16, -14), (.16, 14)): m.box((0, .48, z), (.86, .96, .02), PAPER.c('#c9ced2') if z < 0 else D, r=(r, 0, 0), b=.008)
    m.col((0, .45, 0), (.86, .9, .5))
def stump(m):
    m.lathe([(.42, 0), (.55, .55), (.48, .56), (.40, .45)], Mat('brick', '#a86a48', 0, 1, .2), seg=18); m.cyl((0, .43, 0), .42, .04, SOIL, 'y', 18); m.lathe([(.09, .44), (.066, .52), (.062, .66), (0, .665)], WOOD, seg=12); m.cyl((0, .667, 0), .056, .008, CUT, 'y', 12, d=1); m.tube([(.05, .50, .02), (.12, .62, .05)], .02, WOOD, 6, d=1); m.col((0, .3, 0), (.9, .6, .9))
def grave(m):
    """Somebody took trouble over this with whatever was in the garden."""
    rng = np.random.default_rng(3); n = 22; m.ball((0, -.18, 0), 1.0, SOIL, 18, sc=(.46, .34, 1.02))
    for i in range(n): a = i / n * 2 * math.pi; r = rng.uniform(.09, .13); m.ball((math.cos(a) * .56, .05, math.sin(a) * 1.1), r, ROCK.c('#c9b48e' if i % 3 else '#a8957a'), 8, sc=(1.1, .8, 1))
    m.box((0, .26, -1.18), (.34, .56, .10), ROCK, r=(-6, 0, 0), b=.05, seg=2); m.cyl((.18, .10, .75), .045, .14, LID.c('#5d7f96'), 'y', 12, d=1); m.ball((.18, .19, .75), .042, LEM, 10, d=1)
def jar(m):
    m.smooth = 50; m.lathe([(0, 0), (.055, 0), (.06, .01), (.06, .14), (.045, .165), (.045, .175)], GLASS, seg=22); m.cyl((0, .185, 0), .05, .025, LID, 'y', 22); [m.ball((math.cos(i * 2.1) * .024, .03 + (i % 4) * .032, math.sin(i * 2.1) * .024), .027, LEM, 10) for i in range(8)]
def lemonfruit(m): m.smooth = 60; m.ball((0, .032, 0), .032, LEM, 16, sc=(1, 1, 1.25)); m.cyl((0, .032, -.042), .006, .012, WOOD, 'z', 6, d=1)
ALL = {'tuffcrate': tuffcrate, 'tuffdrone': tuffdrone, 'board': board, 'stump': stump, 'grave': grave, 'jar': jar, 'lemonfruit': lemonfruit}
PACKS = {'gray': ['tuffcrate', 'tuffdrone', 'board', 'stump', 'grave', 'jar', 'lemonfruit']}
