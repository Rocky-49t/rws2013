"""July 8, 2013: the few things that are only needed on the evening Riyadh falls."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from buildings import *
from palace import GRY, GRF, CNW, CON, STL, DRK, CAB, OLV, BAK, WHT, RED, FAB, PNT
OAK = Mat('planks', '#8a6238', 0, .75, .1); OLI = PNT('#4c5638', a=(.05, .85, .5)); RUB = Mat('flat', '#1b1a19', 0, .85, 0); GLOW = Mat('flat', '#ffe2b0', 0, .42, 0, emis=1); GLO2 = Mat('flat', '#e8f4ff', 0, .36, 0, emis=1); GLO3 = Mat('flat', '#ffd08a', 0, .22, 0, emis=1); SHT = Mat('fabric', '#e9e6dd', 0, .95, 0)
def hosplit(m):
    """The windows of the hospital with somebody awake behind them. Sits on top of the real ones."""
    m.ground = False; H = 3.6; X, Z = 18, 10; W = [(-16.6, -14.2), (-12.6, -10.2), (-8.8, -7.0), (-5, -1.4), (1.4, 5), (7.0, 8.8), (10.2, 12.6), (14.2, 16.6)]; rng = np.random.default_rng(67)
    for f in (1, 2, 3):
        for i, (a, b) in enumerate(W):
            for sz in (-1, 1):
                if f == 1 and sz > 0 and i in (3, 4): continue
                c = [GLOW, GLO2, GLO3][int(rng.integers(0, 3))]; y0 = f * H + 1.02; m.box(((a + b) / 2, y0 + .78, sz * (Z + .05)), (b - a - .1, 1.54, .02), c, b=0, d=2)
                if m.lod < 2: m.box(((a + b) / 2, y0 + .78, sz * (Z + .062)), (.06, 1.54, .02), DRK, b=0, d=1)
        if f > 1:
            for z in (-6.5, -2, 2, 6.5):
                for sx in (-1, 1): m.box((sx * (X + .05), f * H + 1.8, z), (.02, 1.54, 1.9), [GLOW, GLO2, GLO3][int(rng.integers(0, 3))], b=0, d=2)
def jerrycan(m):
    """Twenty litres. Enough for seven people and about an hour and a half."""
    m.box((0, .235, 0), (.17, .47, .35), OLI, b=.035, seg=2)
    for s in (-1, 1): m.box((s * .088, .23, 0), (.012, .30, .05), OLI, r=(42, 0, 0), b=0, d=0); m.box((s * .088, .23, 0), (.012, .30, .05), OLI, r=(-42, 0, 0), b=0, d=0)
    [m.tube([(x, .46, -.10), (x, .53, -.07), (x, .53, .07), (x, .46, .10)], .013, OLI, 6, d=1) for x in (-.045, 0, .045)]; m.cyl((0, .49, .14), .032, .07, STL, 'y', 10, d=1)
def tankbox(m):
    """Twelve tanks. Some assembly required."""
    m.box((0, .36, 0), (1.5, .72, .9), OAK, b=.012, seg=1); m.col((0, .36, 0), (1.5, .72, .9))
    for z in (-.46, .46): [m.box((x, .36, z), (.09, .72, .02), PNT('#5f4426'), b=0, d=1) for x in (-.68, 0, .68)]; m.box((0, .66, z), (1.5, .08, .02), PNT('#5f4426'), b=0, d=1)
    for x in (-.4, .05, .42): m.box((x, .76, .05 * x), (.36, .09, .62), PNT('#6e6a3e'), r=(0, x * 20, 3), b=.03, seg=1, d=1)
    m.tube([(.3, .8, .2), (.6, .86, .3), (.86, .5, .35), (.95, .1, .5), (1.3, .03, .4)], .02, RUB, 7, d=1)
def compressor(m):
    """Everything that a tank needs and an engine does not have: air."""
    m.cyl((0, .46, 0), .26, 1.1, RED, 'z', 20); m.box((0, .82, -.1), (.36, .30, .46), GRY, b=.03, seg=1, d=1); m.cyl((.24, .84, -.1), .19, .05, DRK, 'x', 20, d=1); m.cyl((-.10, 1.0, .22), .05, .10, STL, 'y', 10, d=1); m.cyl((-.10, 1.09, .22), .075, .03, WHT, 'z', 14, d=1)
    for s in (-1, 1): m.cyl((s * .30, .20, .30), .20, .07, RUB, 'x', 18); m.cyl((s * .34, .20, .30), .09, .02, STL, 'x', 12, d=1)
    m.box((0, .13, -.44), (.05, .26, .05), STL, b=0, d=1); m.tube([(-.2, .46, .5), (-.24, .9, .62), (.24, .9, .62), (.2, .46, .5)], .02, STL, 6, d=1); m.tube([(0, .46, -.6), (0, .42, -.9), (.3, .04, -1.2), (1.0, .03, -1.1), (1.3, .03, -1.5)], .022, RUB, 7, d=1); m.col((0, .5, 0), (.7, 1.0, 1.3))
def skytube(m):
    """The long tube that looks for warm things in the sky. The battery goes in front of the grip."""
    m.ground = False; m.cyl((0, .0, 0), .062, 1.62, OLI, 'z', 18); m.cyl((0, .0, -.80), .075, .10, DRK, 'z', 18, d=1); m.cyl((0, .0, .80), .078, .09, DRK, 'z', 18, d=1); m.box((0, -.12, -.24), (.05, .16, .12), DRK, r=(14, 0, 0), b=.01, seg=1); m.box((0, -.08, -.34), (.07, .08, .22), OLI, b=.01, seg=1, d=1)
    m.cyl((0, -.13, -.52), .036, .12, DRK, 'y', 12, d=1); m.cyl((0, -.18, -.52), .02, .03, Mat('flat', '#050505', 0, 1, 0), 'y', 10, d=0); [m.box((-.075, .09, z), (.02, .09, .02), STL, b=0, d=1) for z in (-.5, .05)]; m.tube([(.07, -.02, -.6), (.12, -.22, -.1), (.07, -.02, .55)], .010, FAB('#6b6248'), 6, d=1)
def stretcher(m):
    """Somebody is under the blanket. That is all anyone needs to know."""
    for s in (-1, 1): m.cyl((s * .30, .62, 0), .022, 2.3, OAK, 'z', 8)
    m.box((0, .63, 0), (.56, .03, 1.9), FAB('#7c7a5c'), b=0); m.box((0, .75, .16), (.46, .20, 1.34), SHT, b=.09, seg=2); m.box((0, .71, -.76), (.36, .09, .26), SHT, b=.03, seg=1, d=1); m.ball((0, .80, -.74), .105, Mat('skin', '#b98c66', 0, .8, 0), 14); m.ball((0, .84, -.76), .108, DRK, 12, sc=(1.02, .8, 1.02))
    for s in (-1, 1):
        for z in (-.7, .7): m.box((s * .30, .31, z), (.03, .62, .03), STL, b=0, d=1)
def cashdrawer(m):
    """Rurri's office."""
    m.box((0, .42, 0), (.9, .84, .5), OAK, b=.01, seg=1); m.box((0, .87, 0), (1.0, .05, .6), PNT('#7d2a1e'), b=.01, seg=1); m.box((-.2, .93, -.05), (.34, .08, .26), STL, b=.01, seg=1, d=1)
    for i in range(6): m.box((.12 + (i % 3) * .11, .91 + (i // 3) * .014, -.12 + (i // 3) * .03), (.10, .012, .17), Mat('flat', '#7f9a6a', 0, .9, 0), r=(0, i * 13, 0), b=0, d=1)
    m.col((0, .45, 0), (1, .9, .6))
PACKS = {'pearl': ['hosplit', 'jerrycan', 'tankbox', 'compressor', 'skytube', 'stretcher']}
ALL = {k: globals()[k] for k in PACKS['pearl']}
