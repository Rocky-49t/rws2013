"""Cover, clutter, nature and debris."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from buildings import *
from buildings import mound
from vehicles import wheel, TYRE
OD = Mat('paint', '#5b6242', 0, 1, .8, tint=1); SBG = Mat('burlap', '#a8936c', 0, 1, 0); FAB = Mat('fabric', '#8d7f5c', 0, 1, .1, tint=1); LEAF = Mat('leaf', '#7d8a4a', 0, 1, 0, trans=1); BARK = Mat('bark', '#8a7354', 0, 1, 0); ROCK = Mat('rocky', '#b59468', 0, 1, 0); CLF = Mat('cliff', '#b8976c', 0, 1, 0); DBL = 1
def hesco(m, n=1):
    for i in range(n):
        x = (i - (n - 1) / 2) * 1.12; m.box((x, .68, 0), (1.08, 1.36, 1.08), Mat('burlap', '#b3a07a', 0, 1, 0), b=.05, seg=2); m.box((x, 1.36, 0), (.94, .10, .94), Mat('gravelsand', None, 0, 1, 0), b=.04, seg=1)
        if m.lod == 0:
            for sx in (-.548, .548):
                for k in range(5): m.box((x + sx, .14 + k * .28, 0), (.008, .008, 1.08), STL, b=0, d=0); m.box((x, .14 + k * .28, sx), (1.08, .008, .008), STL, b=0, d=0); m.box((x - .5 + k * .25, .68, sx), (.008, 1.36, .008), STL, b=0, d=0)
    m.col((0, .69, 0), (1.12 * n, 1.38, 1.1))
def jersey(m): m.prism([(-.32, 0), (.32, 0), (.32, .10), (.14, .34), (.09, .84), (-.09, .84), (-.14, .34), (-.32, .10)], 3.0, CNW, b=.02); m.col((0, .42, 0), (3.0, .84, .46))
def twall(m, h=3.4): m.prism([(-.6, 0), (.6, 0), (.6, .22), (.14, .5), (.10, h), (-.10, h), (-.14, .5), (-.6, .22)], 1.5, CNW, b=.02); m.col((0, h / 2, 0), (1.5, h, .28)); m.col((0, .15, 0), (1.5, .3, 1.1))
def sandbags(m, L=2.4, rows=5, curve=0):
    rng = np.random.default_rng(int(L * 10 + curve)); n = int(L / .48)
    for r in range(rows):
        for i in range(n + (r % 2)):
            t = (i - (n + (r % 2) - 1) / 2) * .48; a = t * curve; x, z = (t, 0) if not curve else (math.sin(math.radians(a)) * (57.3 / curve), (math.cos(math.radians(a)) - 1) * (57.3 / curve)); z = -z
            if m.lod < 2: m.box((x, .09 + r * .165, z + rng.uniform(-.02, .02)), (.52, .19, .34), SBG.c(np.array(SBG.col) * rng.uniform(.88, 1.08)), r=(rng.uniform(-3, 3), a + rng.uniform(-5, 5), rng.uniform(-3, 3)), b=.075, seg=2 if m.lod == 0 else 1)
    if m.lod == 2 and not curve: m.box((0, rows * .0825, 0), (L, rows * .165, .34), SBG, b=0)
    if m.lod == 2 and curve: [m.box((math.sin(math.radians(t * curve)) * 57.3 / curve, rows * .0825, -(math.cos(math.radians(t * curve)) - 1) * 57.3 / curve), (.8, rows * .165, .34), SBG, r=(0, t * curve, 0), b=0) for t in np.linspace(-L / 2 + .4, L / 2 - .4, 4)]
    if not curve: m.col((0, rows * .084, 0), (L, rows * .168, .42))
    else: [m.col((math.sin(math.radians(t * curve)) * 57.3 / curve, rows * .084, -(math.cos(math.radians(t * curve)) - 1) * 57.3 / curve), (.85, rows * .168, .42), (0, t * curve, 0)) for t in np.linspace(-L / 2 + .4, L / 2 - .4, 4)]
def crate(m, s=(1.2, .9, .9), mat=WOD):
    m.box((0, s[1] / 2, 0), s, mat, b=.012, seg=1); m.col((0, s[1] / 2, 0), s)
    for sy in (.05, s[1] - .05):
        for sz in (-1, 1): m.box((0, sy, sz * (s[2] / 2 + .012)), (s[0] + .04, .1, .025), mat, b=.006, seg=1, d=1); m.box((sz * (s[0] / 2 + .012), sy, 0), (.025, .1, s[2]), mat, b=.006, seg=1, d=1)
    for sx in (-1, 1): m.box((sx * (s[0] / 2 - .05), s[1] / 2, s[2] / 2 + .012), (.1, s[1], .025), mat, b=.006, seg=1, d=1); m.box((sx * (s[0] / 2 - .05), s[1] / 2, -s[2] / 2 - .012), (.1, s[1], .025), mat, b=.006, seg=1, d=1)
def ammo(m):
    crate(m, (1.0, .42, .5), OD)
    for x in (-.25, .25): m.box((x, .3, -.27), (.08, .1, .03), STL, b=.005, d=0)
    m.box((0, .47, 0), (.6, .1, .3), Mat('paint', '#d8c25a', 0, 1, .4), b=.01, seg=1, d=1)
def barrel(m, c='#5a7a8c', exp=False):
    B = Mat('paint', c, .1, .95, .9, tint=0 if exp else 1); m.lathe([(0, .01), (.27, .0), (.29, .02), (.285, .30), (.30, .32), (.285, .34), (.285, .58), (.30, .60), (.285, .62), (.29, .87), (.27, .89), (.26, .87), (0, .87)], B, seg=22); m.col((0, .44, 0), (.52, .88, .52)); m.cyl((.14, .88, 0), .03, .02, STL, 'y', 8, d=0)
    if exp: m.lathe([(.288, .40), (.291, .41), (.291, .52), (.288, .53)], Mat('paint', '#e8d9b0', 0, .9, .3), seg=22, d=1)
def container(m):
    B = Mat('corrugated', '#ffffff', .2, 1, .4, tint=1); F = Mat('paint', '#ffffff', .1, 1, .8, tint=1); m.box((0, 1.3, 0), (2.36, 2.5, 6.0), B, b=0); m.col((0, 1.3, 0), (2.44, 2.6, 6.06))
    for x in (-1.17, 1.17): [m.box((x, 1.3, z), (.12, 2.6, .12), F, b=.01, seg=1) for z in (-2.98, 2.98)]; [m.box((x, y, 0), (.1, .14, 6), F, b=.01, seg=1) for y in (.07, 2.53)]
    for z in (-2.98, 2.98): [m.box((0, y, z), (2.36, .14, .1), F, b=.01, seg=1) for y in (.07, 2.53)]
    [m.cyl((x, 1.3, 3.06), .022, 2.3, STL, 'y', 6, d=0) for x in (-.8, -.35, .35, .8)]
def generator(m): m.box((0, .75, 0), (1.1, 1.2, 2.2), OD, b=.05, seg=2); m.col((0, .7, 0), (1.1, 1.4, 2.2)); m.box((.56, .8, -.3), (.02, .7, 1.0), DRK, b=0, d=1); m.cyl((.3, 1.5, .7), .06, .35, STL, 'y', 10, d=1); m.box((0, .08, 0), (1.2, .16, 2.3), STL, b=.01, seg=1); m.box((-.56, .9, .6), (.02, .4, .4), WHT, b=0, d=1)
def tent(m):
    pts = [(-3, 0), (-3, 1.7), (0, 3.0), (3, 1.7), (3, 0)]; 
    for a, b in zip(pts, pts[1:]):
        n = (10, 5, 1)[m.lod]; V = [(p[0], p[1] - (.07 * math.sin(math.pi * k / n * 4) ** 2 if p[1] > 2 else 0), -5 + 10 * k / n) for k in range(n + 1) for p in (a, b)]; F = [(k * 2, k * 2 + 1, k * 2 + 3, k * 2 + 2) for k in range(n)]; m.add(V, F, FAB, smooth=60); m.add(V, [f[::-1] for f in F], FAB, smooth=60)
    V = [(x, y, 5) for x, y in pts]; m.add(V, [(0, 1, 2, 3, 4)], FAB); m.add(V, [(4, 3, 2, 1, 0)], FAB); [m.cyl((0, 1.5, z), .05, 3.0, WOD, 'y', 8, d=1) for z in (-4.7, 0, 4.7)]; [m.col((sx * 3, .9, 0), (.12, 1.8, 10)) for sx in (-1, 1)]; m.col((0, 1.2, 5), (6, 2.4, .12)); [m.tube([(sx * 3, 1.7, z), (sx * 4.6, 0, z)], .012, SBG, 4, d=0) for sx in (-1, 1) for z in (-4.5, -1.5, 1.5, 4.5)]
def bench(m): m.box((0, .45, 0), (1.8, .06, .4), WOD, b=.01, seg=1); [m.box((x, .22, 0), (.08, .44, .36), STL, b=.01, seg=1, d=1) for x in (-.7, .7)]; m.col((0, .24, 0), (1.8, .48, .4))
def table(m): m.box((0, .76, 0), (1.6, .05, .8), WOD, b=.01, seg=1); [m.box((x, .37, z), (.06, .74, .06), WOD, b=.006, seg=1, d=1) for x in (-.72, .72) for z in (-.33, .33)]; m.col((0, .74, 0), (1.6, .1, .8))
def desk(m): table(m); m.box((.45, .4, 0), (.5, .7, .7), WOD, b=.01, seg=1); m.box((-.2, .98, .1), (.5, .36, .05), DRK, b=.02, seg=1, d=1); m.box((-.2, .8, .1), (.2, .05, .16), DRK, b=.01, seg=1, d=0); m.box((-.2, .8, -.2), (.44, .025, .16), DRK, b=.005, seg=1, d=0); m.col((0, .4, 0), (1.6, .8, .7))
def chair(m): m.box((0, .45, 0), (.44, .05, .44), WOD, b=.01, seg=1); m.box((0, .75, .2), (.44, .5, .04), WOD, b=.01, seg=1); [m.box((x, .22, z), (.035, .45, .035), STL, b=0, d=1) for x in (-.18, .18) for z in (-.18, .18)]; m.col((0, .3, 0), (.44, .6, .44))
def locker(m): m.box((0, .95, 0), (1.2, 1.9, .5), OD, b=.01, seg=1); m.col((0, .95, 0), (1.2, 1.9, .5)); [m.box((x, .95, -.255), (.008, 1.8, .01), DRK, b=0, d=1) for x in (-.2, .2)]; [m.box((x, 1.5, -.258), (.2, .02, .005), DRK, b=0, d=0) for x in (-.4, 0, .4)]
def bunk(m):
    for y in (.45, 1.35): m.box((0, y, 0), (.95, .16, 2.0), FAB, b=.05, seg=2); m.box((0, y + .12, -.78), (.6, .1, .32), WHT, b=.04, seg=2, d=1); m.box((0, y - .1, 0), (1.0, .05, 2.06), STL, b=0, d=1)
    [m.box((x, .9, z), (.05, 1.8, .05), STL, b=0) for x in (-.48, .48) for z in (-1, 1)]; m.col((0, .3, 0), (1, .6, 2.05)); m.col((0, 1.35, 0), (1, .3, 2.05))
def floodlight(m): m.box((0, .2, 0), (1, .4, 1), CON, b=.03, seg=1); m.cyl((0, 6, 0), .1, 11.6, STL, 'y', 10, r2=.07); m.box((0, 11.8, 0), (2.2, .1, .1), STL, b=0); [m.box((x, 11.75, -.1), (.42, .34, .16), LIT, r=(28, 0, 0), b=.02, seg=1) for x in (-.85, -.28, .28, .85)]; m.col((0, 3, 0), (.3, 6, .3))
def lamp(m): m.cyl((0, 3.8, 0), .07, 7.6, STL, 'y', 10, r2=.05); m.lathe([(.2, 0), (.2, .3), (.1, .9)], STL, seg=12, d=1); m.tube([(0, 7.5, 0), (0, 7.9, -.4), (0, 8.0, -1.4)], .04, STL, 6); m.box((0, 7.97, -1.7), (.22, .1, .7), LIT, b=.02, seg=1); m.col((0, 2, 0), (.2, 4, .2)); m.sock('banner', (0, 5.2, .1), (0, 0, -1))
def fancylamp(m):
    m.lathe([(.35, 0), (.35, .5), (.2, .8), (.09, 1.2), (.08, 5.6), (.16, 5.8), (.08, 6.0)], GLD, seg=14); [m.tube([(0, 5.6, 0), (sx * .5, 5.4, 0), (sx * .8, 5.8, 0)], .035, GLD, 6, d=1) for sx in (-1, 1)]; [m.ball((sx * .8, 6.0, 0), .2, LIT, 14) for sx in (-1, 1)]; m.ball((0, 6.25, 0), .24, LIT, 14); m.col((0, 2, 0), (.4, 4, .4)); m.sock('banner', (.62, 3.9, 0), (0, 0, -1))
def speaker(m): m.cyl((0, 3, 0), .06, 6, STL, 'y', 8); [m.lathe([(.06, 0), (.12, .2), (.32, .5), (.34, .5), (.13, .15), (.0, -.1)], WHT, (0, 5.7, 0), 'z', 14, r=(0, a, 0), smooth=50) for a in (0, 120, 240)]; m.col((0, 2, 0), (.2, 4, .2))
def flagpole(m, h=9): m.cyl((0, h / 2, 0), .06, h, WHT, 'y', 10, r2=.035); m.ball((0, h + .05, 0), .1, GLD, 10, d=1); m.lathe([(.35, 0), (.35, .2), (.1, .4)], CON, seg=14, d=1); m.col((0, 2, 0), (.2, 4, .2)); m.sock('flag', (0, h - .1, 0))
def fence(m):
    for x in (-2, 2): m.cyl((x, 1.2, 0), .035, 2.4, STL, 'y', 8)
    m.tube([(-2, 2.35, 0), (2, 2.35, 0)], .022, STL, 5); m.tube([(-2, .05, 0), (2, .05, 0)], .015, STL, 4, d=1)
    n = (22, 9, 0)[m.lod]; r = (.0055, .009, 0)[m.lod]
    for i in range(-n // 2, n + n // 2):
        for s in (1, -1):
            x0 = -2 + 4 * i / n; x1 = x0 + s * 2.3; a, b = 0., 1.
            for lim in (-2, 2):
                t = (lim - x0) / (x1 - x0); (lim == -2) == (s > 0) and (a := max(a, t)) is None; (lim == 2) == (s > 0) and (b := min(b, t)) is None
            if b - a > .02: m.tube([(x0 + (x1 - x0) * a, .05 + 2.3 * a, 0), (x0 + (x1 - x0) * b, .05 + 2.3 * b, 0)], r, STL, 4, d=1)
    k = (40, 20, 10)[m.lod]; m.tube([(-2 + 4 * i / k, 2.6 + .16 * math.sin(i * 1.9), .16 * math.cos(i * 1.9)) for i in range(k + 1)], .008 if m.lod < 2 else .02, STL, 4, d=2); m.col((0, 1.2, 0), (4, 2.4, .08))
def wire(m):
    k = (90, 45, 20)[m.lod]; m.tube([(-2 + 4 * i / k, .45 + .42 * math.sin(i * 1.35), .42 * math.cos(i * 1.35)) for i in range(k + 1)], .009 if m.lod < 2 else .02, STL, 4, d=2); m.tube([(-2 + 4 * i / k, .45 + .42 * math.sin(i * 1.1 + 2), .42 * math.cos(i * 1.1 + 2)) for i in range(k + 1)], .009, STL, 4, d=0); m.col((0, .42, 0), (4, .84, .6))
def barrier(m): m.box((0, .55, 0), (2.2, 1.0, .05), Mat('paint', '#d9a92e', 0, 1, .6), b=.01, seg=1) if m.lod == 2 else [m.tube([(-1.1, .2, 0), (-1.1, 1.05, 0), (1.1, 1.05, 0), (1.1, .2, 0), (-1.1, .2, 0)], .022, GLD, 6, d=2)] + [m.box((-1.0 + i * .18, .62, 0), (.018, .85, .018), GLD, b=0) for i in range(12)]; [m.box((x, .03, 0), (.06, .04, .6), STL, b=0, d=1) for x in (-.9, .9)]; m.col((0, .55, 0), (2.2, 1.1, .15))
def gatearm(m): m.box((0, .55, 0), (.4, 1.1, .4), WHT, b=.03, seg=1); m.box((-3, 1.0, 0), (6, .12, .08), WHT, b=.01, seg=1); [m.box((-.8 - i * 1.1, 1.0, 0), (.5, .125, .085), Mat('paint', '#b01e1e', 0, 1, .4), b=0, d=1) for i in range(5)]; m.col((0, .55, 0), (.4, 1.1, .4)); m.col((-3, 1.0, 0), (6, .14, .1))
def cone(m): m.lathe([(.16, .03), (.03, .7), (0, .7)], Mat('paint', '#d9601e', 0, 1, .3), seg=14); m.box((0, .02, 0), (.4, .04, .4), DRK, b=.005, seg=1); m.lathe([(.105, .35), (.075, .5)], WHT, seg=14, d=1)
def cart(m): m.box((0, .55, 0), (1.6, .1, 3.0), STL, b=.01, seg=1); [m.cyl((x, .25, z), .24, .14, TYRE, 'x', 14, b=.03) for x in (-.65, .65) for z in (-1.1, 1.1)]; [m.box((x, 1.2, z), (.05, 1.3, .05), STL, b=0, d=1) for x in (-.76, .76) for z in (-1.45, 1.45)]; m.box((0, 1.85, 0), (1.7, .06, 3.1), Mat('paint', '#3c5a78', 0, 1, .5), b=.01, seg=1); rng = np.random.default_rng(2); [m.box((rng.uniform(-.45, .45), .75 + .32 * (i // 5), -1.1 + (i % 5) * .52), (.62, .34, .42), Mat('fabric', ['#3a3f52', '#6b2f2a', '#3f4a36', '#8a7a55'][i % 4], 0, 1, .2), r=(0, rng.uniform(-20, 20), 0), b=.05, seg=1, d=1) for i in range(9)]; m.col((0, .9, 0), (1.7, 1.8, 3.1))
def airstairs(m): stairs(m, 0, .4, 3.0, 4.2, 5.6, 1.4, STL, 0, solid=False); m.box((0, 4.1, -3.2), (1.5, .1, 1.4), STL, b=.01, seg=1); m.col((0, 4.1, -3.2), (1.5, .15, 1.4)); m.box((0, .7, -.6), (1.7, .5, 5.0), WHT, b=.04, seg=1); [m.cyl((x, .35, z), .34, .22, TYRE, 'x', 16, b=.03) for x in (-.75, .75) for z in (-2.2, 1.4)]; [m.tube([(x, .9, -3.6), (x, 4.0, -3.6)], .05, STL, 6, d=1) for x in (-.6, .6)]; m.col((0, .6, -.6), (1.7, .9, 5.0))
def pylon(m):
    H = 30
    for sx in (-1, 1):
        for sz in (-1, 1): m.tube([(sx * 3, 0, sz * 3), (sx * .9, 18, sz * .9), (sx * .5, H, sz * .5)], .11, STL, 4, d=2); m.col((sx * 2.8, 1.5, sz * 2.8), (.5, 3, .5))
    for i in range(9):
        y0, y1 = i * 2.6, (i + 1) * 2.6; w = lambda y: 3 - 2.1 * min(1, y / 18) - .4 * max(0, (y - 18) / 12)
        for a in range(4):
            with m.at(0, 0, 0, 0, 90 * a, 0): m.tube([(-w(y0), y0, w(y0)), (w(y1), y1, w(y1))], .05, STL, 4, d=1); m.tube([(w(y0), y0, w(y0)), (-w(y1), y1, w(y1))], .05, STL, 4, d=0)
    for y, L in ((20, 6), (24, 7), (28, 5)): m.tube([(-L, y, 0), (0, y + .9, 0), (L, y, 0)], .09, STL, 4, d=2); m.tube([(-L, y, 0), (L, y, 0)], .09, STL, 4, d=2); [m.cyl((x, y - .7, 0), .12, 1.3, Mat('flat', '#5c3b2a', 0, .3, 0), 'y', 8, d=1) for x in (-L + .2, L - .2)]
def mast(m):
    for i in range(3): a = i * 2.094; m.tube([(.7 * math.cos(a), 0, .7 * math.sin(a)), (.3 * math.cos(a), 26, .3 * math.sin(a))], .05, RED if 0 else Mat('paint', '#b3392c', 0, 1, .6), 5, d=2)
    for k in range(20 if m.lod == 0 else 10): y = k * 26 / (20 if m.lod == 0 else 10); r = .7 - .4 * y / 26; m.tube([(r * math.cos(i * 2.094), y + (i % 2) * .6, r * math.sin(i * 2.094)) for i in range(4)], .025, WHT, 4, d=1)
    [m.cyl((.5, y, 0), .6, .3, WHT, 'x', 18, d=2) for y in (18, 22)]; m.box((0, .3, 0), (3, .6, 3), CON, b=.05, seg=1); m.col((0, 2, 0), (1.4, 4, 1.4)); m.col((0, 15, 0), (1.1, 22, 1.1)); m.col((.5, 20, 0), (1.2, 5.4, 1.2)); m.sock('flag', (0, 26, 0))
def windsock(m): m.cyl((0, 3, 0), .05, 6, WHT, 'y', 8); [m.lathe([(.32 - .05 * i, i * .5), (.27 - .05 * i, (i + 1) * .5)], Mat('fabric', '#d9601e' if i % 2 == 0 else '#efe8d8', 0, 1, 0), (0, 5.8, 0), 'x', 12, r=(0, 20, -8)) for i in range(5)]; m.col((0, 2, 0), (.15, 4, .15))
def shellround(m): m.lathe([(0, -.30), (.05, -.30), (.055, .05), (.05, .15), (0, .42)], Mat('steel', '#8a7a50', .8, 1, .4), (0, 0, 0), 'z', 12, r=(180, 0, 0)); [m.box((0, 0, .26), (.26, .008, .12), STL, r=(0, 0, a), b=0, d=1) for a in (0, 60, 120)]
def rocketp(m): m.lathe([(0, -.4), (.03, -.4), (.035, .1), (.055, .16), (.055, .3), (0, .55)], OD, (0, 0, 0), 'z', 12, r=(180, 0, 0)); [m.box((0, 0, .36), (.3, .008, .12), STL, r=(0, 0, a), b=0, d=1) for a in (0, 90)]
def missile(m): m.lathe([(0, -1.2), (.07, -1.2), (.075, .8), (.03, 1.15), (0, 1.2)], WHT, (0, 0, 0), 'z', 14, r=(180, 0, 0)); [m.box((0, 0, z), (.44, .012, .2), WHT, r=(0, 0, a), b=0, d=1) for a in (45, 135) for z in (-.3, 1.05)]
def bomb(m): m.lathe([(0, -1.1), (.10, -1.1), (.2, -.5), (.23, .1), (.16, .7), (0, 1.1)], OD, (0, 0, 0), 'z', 16, r=(180, 0, 0)); [m.box((0, 0, .95), (.62, .02, .34), OD, r=(0, 0, a), b=0, d=1) for a in (45, 135)]
def rock(m, r, seed, mat=ROCK, sc=(1, .7, 1), n=0, sink=.25):
    import bmesh; sub = max(1, (4 if r > 1.5 else 3) - m.lod - (0 if r > .5 else 1)); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); V = np.array([v.co[:] for v in bm.verts]); F = [[v.index for v in f.verts] for f in bm.faces]; bm.free(); from soldiers import n3
    V /= np.linalg.norm(V, axis=1, keepdims=True); rng = np.random.default_rng(seed); q = V.copy()
    for _ in range(9 if n == 0 else n): d = rng.normal(size=3); d /= np.linalg.norm(d); h = rng.uniform(.55, .85); s = V @ d; V = V - np.maximum(0, s - h)[:, None] * d
    V *= (1 + .16 * n3(q * 2.2 + seed) + .07 * n3(q * 5.5 + seed * 2))[:, None]; V = V * np.array(sc) * r; V[:, 1] += r * sc[1] * (1 - sink); m.add(V, F, mat, smooth=32); a = np.ptp(V, axis=0); lo = V.min(0); m.col((0, (V[:, 1].max()) / 2 * .92, 0), (a[0] * .74, V[:, 1].max() * .92, a[2] * .74))
def outcrop(m):
    rng = np.random.default_rng(4)
    for i, (x, z, r, sy) in enumerate(((0, 0, 4.2, .85), (4.5, 1.5, 3.0, .7), (-4.0, 1.0, 3.3, 1.0), (1.5, -3.2, 2.3, .6), (-6.8, -.5, 1.8, .7))):
        with m.at(x, 0, z, 0, i * 57, 0): rock(m, r, 11 + i, CLF, (1.1, sy, .9), 12)
def palm(m, h=8.5, seed=1):
    rng = np.random.default_rng(seed); n = 12; pts = [(.5 * math.sin(i / n * 1.6) * h / 8, h * i / n, .15 * i / n) for i in range(n + 1)]; m.tube(pts, [.24 - .07 * i / n + (.018 if i % 2 else 0) for i in range(n + 1)], BARK, 9, d=2); top = np.array(pts[-1]); nf = (24, 15, 9)[m.lod]; V = []; F = []
    for k in range(nf):
        a = k * 2.399; el = .95 - 1.55 * (k / nf); L = rng.uniform(2.7, 3.5); seg = (7, 4, 2)[m.lod]; d = np.array([math.cos(a), 0, math.sin(a)]); s = np.array([-math.sin(a), 0, math.cos(a)]); P = [top + d * L * t * math.cos(el * (1 - t * .55)) + np.array([0, L * (math.sin(el) * t - .95 * t * t), 0]) for t in np.linspace(0, 1, seg + 1)]; w = lambda t: .50 * math.sin(math.pi * min(1, t * .9 + .1)) ** .7
        for i in range(seg):
            t0, t1 = i / seg, (i + 1) / seg
            for sg in (-1, 1):
                nl = (3, 1, 1)[m.lod]
                for q in range(nl):
                    u0, u1 = (i + q / nl) / seg, (i + (q + .62) / nl) / seg if nl > 1 else (i + 1) / seg; A = P[i] + (P[i + 1] - P[i]) * (u0 * seg - i); B = P[i] + (P[i + 1] - P[i]) * min(1, (u1 * seg - i)); dr = np.array([0, -.22, 0]); fwd = (P[i + 1] - P[i]) * .5; b = len(V); V += [A, B, B + s * sg * w(u1) + dr + fwd, A + s * sg * w(u0) + dr + fwd]; F += [(b, b + 1, b + 2, b + 3), (b + 3, b + 2, b + 1, b)]
    m.add(V, F, LEAF, smooth=5); m.ball(tuple(top - [0, .15, 0]), .3, BARK, 10, d=1); [m.ball(tuple(top + [math.cos(a) * .38, -.5, math.sin(a) * .38]), .2, Mat('flat', '#a8642a', 0, .7, 0), 8, d=0, sc=(1, 1.6, 1)) for a in (0, 2, 4)]; m.col((float(top[0]) * .3, h / 2, 0), (.42, h, .42))
def acacia(m):
    rng = np.random.default_rng(8); V = []; F = []; tips = []
    def br(p, d, L, r, k):
        q = p + d * L; m.tube([p, (p + q) / 2 + rng.normal(size=3) * L * .07, q], [r, r * .8, r * .6], BARK, 6, d=2 if k > 1 else 0)
        if k == 0: tips.append(q); return
        for _ in range(3): e = d + rng.normal(size=3) * .75; e[1] = abs(e[1]) * .5 + .2; br(q, e / np.linalg.norm(e), L * .72, r * .58, k - 1)
    br(np.array([0, 0, 0.]), np.array([.1, 1, 0]), 1.5, .16, 3)
    for q in tips:
        for _ in range((26, 9, 4)[m.lod]): c = q + rng.normal(size=3) * [.5, .16, .5]; s = (.10, .19, .32)[m.lod]; a, b_ = rng.normal(size=(2, 3)); a /= np.linalg.norm(a); b_ = np.cross(a, b_); b_ /= np.linalg.norm(b_); b = len(V); V += [c - a * s, c + b_ * s * .6, c + a * s, c - b_ * s * .6]; F += [(b, b + 1, b + 2, b + 3), (b + 3, b + 2, b + 1, b)]
    m.add(V, F, LEAF.c('#77804a'), smooth=5); m.col((.1, 1, 0), (.35, 2, .35))
def scrub(m):
    rng = np.random.default_rng(3); V = []; F = []
    for _ in range((46, 18, 7)[m.lod]):
        a = rng.uniform(0, 6.28); r = rng.uniform(0, .28); L = rng.uniform(.25, .62); d = np.array([math.cos(a) * .7, 1, math.sin(a) * .7]) + rng.normal(size=3) * .25; d /= np.linalg.norm(d); w = (.012, .025, .05)[m.lod]; s = np.array([-math.sin(a), 0, math.cos(a)]) * w; p = np.array([math.cos(a) * r, -.03, math.sin(a) * r]); q = p + d * L * .6; e = p + d * L + np.array([0, -.06, 0]) + d * [1, 0, 1] * .1; b = len(V); V += [p - s, p + s, q + s * .8, e, q - s * .8]; F += [(b, b + 1, b + 2, b + 3, b + 4), (b + 4, b + 3, b + 2, b + 1, b)]
    m.add(V, F, LEAF.c('#8f8a58'), smooth=5)
def bush(m):
    rng = np.random.default_rng(5); V = []; F = []
    for _ in range((330, 110, 36)[m.lod]): d = rng.normal(size=3); d /= np.linalg.norm(d); d[1] = abs(d[1]); c = d * np.array([.75, .62, .75]) * rng.uniform(.55, 1); s = (.055, .1, .19)[m.lod]; a = rng.normal(size=3) + d; a /= np.linalg.norm(a); b_ = np.cross(a, rng.normal(size=3)); b_ /= np.linalg.norm(b_); b = len(V); V += [c - a * s, c + b_ * s * .6, c + a * s, c - b_ * s * .6]; F += [(b, b + 1, b + 2, b + 3), (b + 3, b + 2, b + 1, b)]
    m.add(V, F, LEAF.c('#6f7a48'), smooth=5)
def chunk(m, seed, s, mat): rng = np.random.default_rng(seed); rock(m, s, seed, mat, tuple(rng.uniform(.5, 1.1, 3)), 7, 1.0); m.cols = []
def rubble(m, r=2.2, h=.8, seed=1):
    mound(m, r, r * .8, h, seed); rng = np.random.default_rng(seed)
    for i in range((16, 9, 4)[m.lod]): m.box((rng.uniform(-r, r) * .7, rng.uniform(.1, h), rng.uniform(-r, r) * .6), tuple(rng.uniform(.2, .7, 3) * [1.3, .5, 1]), [CNW, PLW, BRK][i % 3], r=tuple(rng.uniform(-40, 40, 3)), b=.02, seg=1)
def stall(m):
    m.box((0, .8, 0), (2.6, .08, 1.3), WOD, b=.01, seg=1); [m.box((x, 1.2, z), (.07, 2.4, .07), WOD, b=0) for x in (-1.3, 1.3) for z in (-.8, .8)]; V = [(-1.6, 2.5, -1.2), (1.6, 2.5, -1.2), (1.6, 2.1, 1.1), (-1.6, 2.1, 1.1)]; C = Mat('fabric', '#ffffff', 0, 1, 0, tint=1); m.add(V, [(3, 2, 1, 0), (0, 1, 2, 3)], C); rng = np.random.default_rng(1); [m.ball((rng.uniform(-1.1, 1.1), .92, rng.uniform(-.5, .5)), .09, Mat('flat', ['#c2571f', '#a3271f', '#d9b23a', '#5f7a2e'][i % 4], 0, .6, 0), 8, d=1) for i in range(26)]; m.col((0, .45, 0), (2.6, .9, 1.3))
def bleacher(m):
    for i in range(6): m.box((0, .45 + i * .42, i * .8), (11.6, .06, .5), WOD, b=.01, seg=1); m.box((0, .24 + i * .42, i * .8 + .42), (11.6, .05, .36), STL, b=0, d=1)
    [m.prism([(-.2, 0), (4.4, 0), (4.4, 2.6), (4.2, 2.6), (-.2, .4)], .08, STL, (x, 0, 0), b=0) for x in (-5.7, -2, 2, 5.7)]; m.col((0, 1.25, 2.1), (11.6, .2, 5.2), (-27.5, 0, 0)); m.col((0, 1.2, 4.4), (11.6, 2.4, .3))
def screen(m): m.box((0, 5.6, 0), (9.0, 5.4, .5), DRK, b=.05, seg=1); [m.box((x, 1.6, .3), (.35, 3.2, .35), STL, b=0) for x in (-3.4, 3.4)]; [m.box((x, .15, 0), (1.4, .3, 2.2), CON, b=.02, seg=1) for x in (-3.4, 3.4)]; m.box((0, 8.45, 0), (9.4, .35, .7), GLD, b=.05, seg=1); m.sock('screen', (0, 5.6, -.27), (0, 0, -1)); m.col((0, 5.6, 0), (9, 5.4, .6)); [m.col((x, 1.6, .3), (.5, 3.2, .5)) for x in (-3.4, 3.4)]
def samstatic(m): m.box((0, .5, 0), (2.6, .5, 4.2), OD, b=.04, seg=1); [m.cyl((x, .4, z), .4, .3, TYRE, 'x', 16, b=.04) for x in (-1.3, 1.3) for z in (-1.4, 1.4)]; m.box((0, 1.2, 0), (1.2, 1.0, 1.2), OD, b=.05, seg=1); [m.cyl((x, 2.1, -.2), .22, 4.4, WHT, 'z', 14, r=(28, 0, 0), b=.02) for x in (-.8, 0, .8)]; [m.lathe([(.22, 0), (.12, .4), (0, .7)], Mat('paint', '#a01c1c', 0, .9, .4), (x, 2.1 + 2.2 * math.sin(math.radians(28)), -.2 - 2.2 * math.cos(math.radians(28))), 'z', 14, r=(28 + 180, 0, 0), d=1) for x in (-.8, 0, .8)]; m.col((0, 1.2, 0), (2.6, 2.2, 4.2))
def mortar(m): m.cyl((0, .55, -.1), .05, 1.1, STL, 'y', 14, r=(-28, 0, 0)); m.cyl((0, .04, .16), .24, .05, STL, 'y', 14); [m.tube([(0, .75, -.2), (sx * .3, 0, -.5)], .015, STL, 5, d=1) for sx in (-1, 1)]; m.col((0, .4, -.1), (.5, .8, .6))
def camonet(m):
    n = (12, 6, 3)[m.lod]; V = [(-5 + 10 * i / n, 3.1 - .8 * (abs(i / n * 2 - 1) ** 3 + abs(j / n * 2 - 1) ** 3) + .12 * math.sin(i * 3.1 + j * 2), -5 + 10 * j / n) for j in range(n + 1) for i in range(n + 1)]; F = [(j * (n + 1) + i, (j + 1) * (n + 1) + i, (j + 1) * (n + 1) + i + 1, j * (n + 1) + i + 1) for j in range(n) for i in range(n)]; C = Mat('camo_rir', '#c9b48a', 0, 1, 0); m.add(V, F, C, smooth=60); m.add(V, [f[::-1] for f in F], C, smooth=60); [m.cyl((x, 1.2, z), .04, 2.4, WOD, 'y', 6) for x in (-4.6, 4.6) for z in (-4.6, 4.6)]
def pipes(m): [m.cyl((0, y, z), .22, 12, Mat('paint', '#cfc8b4', 0, 1, .6), 'x', 16, b=.01) for y, z in ((.6, -.3), (.6, .3), (1.15, 0))]; [m.box((x, .3, 0), (.2, .6, 1.4), CON, b=.02, seg=1) for x in (-5, 0, 5)]; m.col((0, .65, 0), (12, 1.3, 1.1))
def pump(m): m.box((0, .2, 0), (3, .4, 1.6), CON, b=.03, seg=1); m.cyl((-.5, .85, 0), .42, 1.5, OD, 'x', 18, b=.05); m.cyl((.8, .9, 0), .35, .8, Mat('paint', '#a83a2a', 0, 1, .5), 'x', 18, b=.05); m.tube([(1.2, .9, 0), (1.45, .9, 0), (1.45, 2, 0), (1.45, 2, 1.2)], .11, STL, 8); m.col((0, .75, 0), (3, 1.5, 1.4)); m.cyl((1.45, 1.6, 0), .2, .05, Mat('paint', '#b01e1e', 0, 1, .4), 'y', 14, d=1)
def lamb(m): m.box((0, .45, 0), (.4, .4, .8), Mat('fabric', '#e9e2d2', 0, 1, 0), b=.12, seg=3)
def wreckwing(m): m.prism([(0, 0), (6.5, 2.2), (6.5, 3.6), (0, 3.4)], .3, Mat('paint', '#8b9296', .05, 1, .5), (0, .5, 0), axis='y', r=(8, 0, 12), b=.05); m.cyl((3, .9, 1.5), .8, 2.4, WHT, 'z', 18, r=(10, 20, 0), b=.1); m.col((2.6, .8, 1.6), (6, 1.5, 3.2), (0, -14, 0))
def usarmy_board(m): m.box((0, 1.6, 0), (2.2, 1.3, .06), WHT, b=.01, seg=1); [m.box((x, .8, .05), (.08, 1.9, .08), WOD, b=0) for x in (-.9, .9)]; m.sock('sign', (0, 1.6, -.04), (0, 0, -1)); m.col((0, 1.2, 0), (2.2, 2.2, .1))
def bigsign(m): m.box((0, 5.2, 0), (10, 3.6, .3), STL, b=.02, seg=1); [m.box((x, 1.7, .1), (.35, 3.6, .35), STL, b=0) for x in (-3.6, 3.6)]; m.sock('sign', (0, 5.2, -.17), (0, 0, -1)); m.sock('sign2', (0, 5.2, .17), (0, 0, 1)); [m.col((x, 1.7, .1), (.5, 3.6, .5)) for x in (-3.6, 3.6)]
ALL = {'hesco': hesco, 'hesco4': lambda m: hesco(m, 4), 'jersey': jersey, 'twall': twall, 'sandbags': sandbags, 'sandring': lambda m: sandbags(m, 3.6, 5, 38), 'crate': crate, 'crate_l': lambda m: crate(m, (2.0, 1.5, 1.4)), 'ammo': ammo, 'barrel': barrel, 'fuelbarrel': lambda m: barrel(m, '#a5281e', True), 'container': container, 'generator': generator, 'tent': tent, 'bench': bench, 'table': table, 'desk': desk, 'chair': chair, 'locker': locker, 'bunk': bunk, 'floodlight': floodlight, 'lamp': lamp, 'fancylamp': fancylamp, 'speaker': speaker, 'flagpole': flagpole, 'fence': fence, 'wire': wire, 'barrier': barrier, 'gatearm': gatearm, 'cone': cone, 'cart': cart, 'airstairs': airstairs, 'pylon': pylon, 'mast': mast, 'windsock': windsock, 'stall': stall, 'bleacher': bleacher, 'screen': screen, 'samstatic': samstatic, 'mortar': mortar, 'camonet': camonet, 'pipes': pipes, 'pump': pump, 'wreckwing': wreckwing, 'board': usarmy_board, 'bigsign': bigsign,
       'rock_s': lambda m: rock(m, .45, 1), 'rock_m': lambda m: rock(m, 1.1, 2), 'rock_l': lambda m: rock(m, 2.2, 3, sc=(1.1, .75, .9)), 'boulder': lambda m: rock(m, 3.6, 6, CLF, (1, .85, 1.1), 12), 'outcrop': outcrop, 'palm': palm, 'palm_s': lambda m: palm(m, 5.2, 2), 'acacia': acacia, 'scrub': scrub, 'bush': bush, 'rubble': rubble, 'rubble_l': lambda m: rubble(m, 4.5, 1.7, 2),
       'chunk_a': lambda m: chunk(m, 1, .16, CNW), 'chunk_b': lambda m: chunk(m, 2, .09, PLW), 'chunk_c': lambda m: chunk(m, 3, .3, CNW), 'splinter': lambda m: m.box((0, 0, 0), (.08, .03, .7), WOD, b=0), 'metalbit': lambda m: m.box((0, 0, 0), (.42, .02, .3), Mat('paint', '#4a4640', .3, 1, 1), r=(10, 20, 0), b=0), 'case556': lambda m: m.cyl((0, 0, 0), .0048, .045, GLD, 'z', 8, r2=.0042), 'shell': shellround, 'rocket': rocketp, 'missile': missile, 'bomb': bomb}
PACKS = {'props': [k for k in ALL if k not in ('fancylamp', 'speaker', 'barrier', 'bleacher', 'screen', 'stall', 'rock_s', 'rock_m', 'rock_l', 'boulder', 'outcrop', 'palm', 'palm_s', 'acacia', 'scrub', 'bush')], 'parade': ['fancylamp', 'speaker', 'barrier', 'bleacher', 'screen', 'stall'], 'nature': ['rock_s', 'rock_m', 'rock_l', 'boulder', 'outcrop', 'palm', 'palm_s', 'acacia', 'scrub', 'bush']}
