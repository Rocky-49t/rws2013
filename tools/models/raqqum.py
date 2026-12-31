"""Tel Raqqum: a crossroads, a station whose clock everybody obeys, a silo without grain, and a king of 2,700 years who was there first."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from kit import *
from buildings import shell, wx, wz, frame, stairs, parapet, PLA, INT, CON, CNW, CPN, TIL, COR, STL, WHT, DRK, GLS, WOD, GLD, STN, BRK, RST, ac
import soldiers as so
PNT = lambda c, w=.6: Mat('paint', c, .05, 1.0, w); FAB = lambda c: Mat('fabric', c, 0, 1, 0); BST = Mat('sandstone', '#c9a877', 0, 1, .2); BSD = Mat('sandstone', '#a98a5c', 0, 1, .3); TERRA = Mat('brick', '#b0633f', 0, 1, .2); DOORB = Mat('planks', '#2f5a6b', 0, 1, .5); ROOF = Mat('tile', '#a8573b', 0, 1, .2); BAL = Mat('rubble', '#8c8478', 0, 1, 0); SLP = Mat('planks', '#4d3e31', 0, 1, .3); RAIL = Mat('steel', '#8a837a', .8, .55, .2); FACE = Mat('flat', '#efe4c6', 0, .35, .16, emis=1); STO1 = Mat('concworn', '#c8a878', 0, 1.1, .25); BLKF = Mat('flat', '#16150f', 0, .6, 0); GRAIN = Mat('sand', '#d8a84e', 0, 1, 0); HAZ = Mat('paint', '#d9a520', .05, 1, .7); CAR = Mat('paint', '#7a2c22', .05, 1.1, .9, tint=1); CARD = Mat('paper', '#c9a873', 0, 1, 0) if 'paper' in LAY else Mat('plaster', '#c9a873', 0, 1, 0); COP = Mat('steel', '#b8693a', 1, .35, .1); BRS = Mat('steel', '#c99a42', 1, .35, .1); LITW = Mat('flat', '#ffe6b0', 0, .5, .8, emis=1)
def arch(m, ax, c, w, y0, sp, p, mat, t=.18, d=1):
    """A half round of stone over an opening."""
    n = 9; r = w / 2 + .12
    for i in range(n):
        a = math.pi * (i + .5) / n; u, v = math.cos(a) * r, math.sin(a) * r
        q = (c + u, sp + v, p) if ax == 'x' else (p, sp + v, c + u); rr = (0, 0, math.degrees(a) - 90) if ax == 'x' else (-(math.degrees(a) - 90), 0, 0)
        m.box(q, (math.pi * r / n * 1.04, .24, t) if ax == 'x' else (t, .24, math.pi * r / n * 1.04), mat, r=rr, b=.01, seg=1, d=d)
def rstation(m):
    """A station with two platforms' worth of ambition. The clock room can be reached by anybody who has the time."""
    Y = .5; m.smooth = 35; W = 4.0; D = 4.5
    m.slab(-17.3, -1.6, -D - .3, 17.3, Y, D + .3, CNW); m.slab(-25, -1.6, D + .3, 25, Y, 9.6, {'+y': Mat('paving', '#a79c88', 0, 1, 0), '*': CNW}); m.box((0, Y + .005, 9.35), (50, .02, .5), Mat('paint', '#d8d2c0', 0, 1, .9), b=0, d=1)
    for s in both(m): m.poly([(25, -.4, D + .3), (25, Y, D + .3), (28.5, -.4, D + .3), (25, -.4, 9.6), (25, Y, 9.6), (28.5, -.4, 9.6)], [(0, 1, 2), (5, 4, 3), (1, 4, 5, 2)], CNW, b=0); m.col((26.7, -.02, 7.2), (3.9, .2, 4.8), (0, 0, -14.4))
    for i in range(3): m.box((0, Y - .17 * (i + .5) - .03, -D - .3 - .32 * (i + .5)), (5.2 + i * .3, .20, .34 + i * .02), CON, b=.015, seg=1, d=2)
    m.col((0, .19, -D - .95), (5.6, .2, 1.55), (-19, 0, 0))
    # two wings, one floor each
    for s in both(m):
        F = [(5.0, Y + 1.0, 6.5, Y + 2.9), (8.0, Y + 1.0, 9.5, Y + 2.9), (11.0, Y, 12.3, Y + 2.5), (14.0, Y + 1.0, 15.5, Y + 2.9)]; B = [(5.0, Y, 6.5, Y + 2.6), (8.6, Y + 1.0, 10.1, Y + 2.7), (12.6, Y + 1.0, 14.1, Y + 2.7)]
        wx(m, W, 17, -D + .15, Y, 4.9, .3, BST, INT, F); wx(m, W, 17, D - .15, Y, 4.9, .3, BST, INT, B, True); wz(m, -D + .3, D - .3, 17 - .15, Y, 4.9, .3, BST, INT, [(-1.0, Y + 1.0, .5, Y + 2.7)], True)
        for h in F: frame(m, 'x', h, -D + .15, DOORB); arch(m, 'x', (h[0] + h[2]) / 2, h[2] - h[0], 0, h[3] - .15, -D - .05, BSD, .16); 
        for h in B: frame(m, 'x', h, D - .15, DOORB)
        m.slab(W, 4.9, -D - .35, 17.4, 5.12, D + .35, {'-y': INT, '*': BSD}); parapet(m, W, -D - .2, 17.25, D + .2, 5.12, .55, .22, BST); wz(m, -D + .3, D - .3, 10.5, Y, 4.9, .18, INT, INT, [(-.7, Y, .7, Y + 2.3)])
        for x in (6.2, 8.0, 9.6): m.box((x, Y + .42, -2.9 if x != 8.0 else 1.2), (1.5, .07, .42), WOD, b=.01, seg=1, d=1); m.box((x, Y + .2, -2.9 if x != 8.0 else 1.2), (1.3, .4, .08), WOD, b=0, d=1); m.col((x, Y + .22, -2.9 if x != 8.0 else 1.2), (1.5, .45, .42))
    # the tower: a hall, a gallery, and the only opinion about time that counts
    TF = [(-1.5, Y, 1.5, Y + 3.0)]; L1 = [(-1.4, Y + 1.4, -.1, Y + 3.1)]
    wx(m, -W, W, -D + .15, Y, 5.0, .34, BST, INT, TF); wx(m, -W, W, D - .15, Y, 5.0, .34, BST, INT, TF, True); [wz(m, -D + .3, D - .3, s * (W - .16), Y, 5.0, .32, INT, INT, [(1.4, Y, 2.9, Y + 2.4)] if s > 0 else [(1.4, Y, 2.9, Y + 2.4)]) for s in (-1, 1)]
    up = [(-3.2, 6.0, -1.9, 8.0), (-.65, 6.0, .65, 8.0), (1.9, 6.0, 3.2, 8.0)]; shell(m, -W, -D + .15, W, D - .15, 5.0, 9.4, .34, BST, INT, up, up, [(-2.0, 6.0, -.7, 8.0), (1.2, 6.0, 2.5, 8.0)], [(-2.0, 6.0, -.7, 8.0), (1.2, 6.0, 2.5, 8.0)])
    cl = [(-3.4, 10.3, -2.2, 12.1), (2.2, 10.3, 3.4, 12.1), (-1.2, 11.1, 1.2, 13.5)]; cz = [(-3.7, 10.3, -2.5, 12.1), (2.5, 10.3, 3.7, 12.1), (-1.2, 11.1, 1.2, 13.5)]; shell(m, -W, -D + .15, W, D - .15, 9.4, 14.4, .34, BST, INT, cl, cl, cz, cz)
    for z, s in ((-D + .15, -1), (D - .15, 1)):
        frame(m, 'x', TF[0], z, DOORB); arch(m, 'x', 0, 3.0, 0, Y + 2.95, z + s * .2, BSD, .2); [frame(m, 'x', h, z, DOORB) for h in up]; [arch(m, 'x', (h[0] + h[2]) / 2, 1.3, 0, 7.9, z + s * .2, BSD, .14) for h in up]; m.cyl((0, 12.3, z + s * .15), 1.42, .10, FACE, 'z', 32, d=2); m.pipe((0, 12.3, z + s * .16), 1.62, 1.38, .22, BSD, 'z', 32, d=2)
        for i in range(12): a = i * math.pi / 6; m.box((math.sin(a) * 1.16, 12.3 + math.cos(a) * 1.16, z + s * .205), (.07 if i % 3 else .10, .22 if i % 3 else .30, .02), BLKF, r=(0, 0, -math.degrees(a)), b=0, d=1)
    for x, s in ((-W, -1), (W, 1)):
        [frame(m, 'z', h, x, DOORB) for h in [(-2.0, 6.0, -.7, 8.0), (1.2, 6.0, 2.5, 8.0)]]; m.cyl((x + s * .15, 12.3, 0), 1.42, .10, FACE, 'x', 32, d=2); m.pipe((x + s * .16, 12.3, 0), 1.62, 1.38, .22, BSD, 'x', 32, d=2)
        for i in range(12): a = i * math.pi / 6; m.box((x + s * .205, 12.3 + math.cos(a) * 1.16, math.sin(a) * 1.16), (.02, .22 if i % 3 else .30, .07 if i % 3 else .10), BLKF, r=(math.degrees(a), 0, 0), b=0, d=1)
    for y in (5.0, 9.4, 14.4): m.box((0, y + .05, 0), (8.7, .30, 9.4), BSD, b=.04, seg=1, d=2) if y > 10 else [m.box(c, z, BSD, b=.03, seg=1, d=2) for c, z in (((0, y + .05, -D - .1), (8.7, .30, .3)), ((0, y + .05, D + .1), (8.7, .30, .3)), ((-W - .16, y + .05, 0), (.34, .30, 9.0)), ((W + .16, y + .05, 0), (.34, .30, 9.0)))]
    m.slab(-W + .1, 4.85, -D + .2, W - .1, 5.0, D - .2, {'+y': WOD, '*': INT}, [(.05, 1.7, 1.75, 7.4)]); m.slab(-W + .1, 9.25, -D + .2, W - .1, 9.4, D - .2, {'+y': WOD, '*': INT}, [(6.05, 1.5, 7.75, 7.2)])
    stairs(m, -W + 1.0, Y, 2.75, 5.0, 6.0, 1.35, CNW, 0, rail=True, solid=False); stairs(m, W - 1.0, 5.0, -2.75, 9.4, 6.0, 1.35, CNW, 180, rail=True, solid=False)
    [m.box((x, y + .5, z), s, STL, b=0, d=1) or m.col((x, y + .5, z), s) for x, y, z, s in ((-W + 1.95, 5.0, 0.2, (.05, 1.0, 5.4)), (W - 1.95, 9.4, .1, (.05, 1.0, 5.4)))]
    # the works: more wheels than reasons
    m.box((0, 9.9, 0), (1.3, 1.0, .8), PNT('#3f4a3c'), b=.02, seg=1, d=1); m.col((0, 10.2, 0), (1.3, 1.6, .8)); [m.lathe([(r * .82, -.03), (r, -.03), (r, .03), (r * .82, .03)], BRS, (x, y, -.44), 'z', 26, d=1) for x, y, r in ((-.28, 10.62, .30), (.24, 10.86, .22), (.02, 11.2, .16))]; [m.box((x, y, -.44), (r * 1.7, .03, .03), BRS, b=0, d=0) for x, y, r in ((-.28, 10.62, .30), (.24, 10.86, .22))]
    m.cyl((0, 12.3, 0), .035, 8.6, STL, 'z', 8, d=1); m.cyl((0, 12.3, 0), .035, 7.8, STL, 'x', 8, d=1); m.cyl((0, 11.4, 0), .03, 1.8, STL, 'y', 8, d=1)
    # a roof that can be seen from everywhere, which was the idea
    m.poly([(-4.5, 14.6, -4.9), (4.5, 14.6, -4.9), (4.5, 14.6, 4.9), (-4.5, 14.6, 4.9), (-.5, 18.2, -.5), (.5, 18.2, -.5), (.5, 18.2, .5), (-.5, 18.2, .5)], [(4, 5, 1, 0), (5, 6, 2, 1), (6, 7, 3, 2), (7, 4, 0, 3), (7, 6, 5, 4), (0, 1, 2, 3)], ROOF, b=.02, seg=1); m.col((0, 15.4, 0), (9, 1.8, 9.8)); m.cyl((0, 19.2, 0), .04, 2.2, STL, 'y', 8, d=1); m.ball((0, 20.4, 0), .16, GLD, 12, d=1)
    # the roof of the platform
    for x in range(-21, 22, 6): m.cyl((x, 2.2, 8.5), .09, 3.4, PNT('#2f5a6b'), 'y', 10, d=2); m.tube([(x, 3.3, 8.5), (x, 3.75, 8.0), (x, 3.9, 7.2)], .05, PNT('#2f5a6b'), 6, d=1); m.tube([(x, 3.3, 8.5), (x, 3.75, 9.0), (x, 3.92, 9.5)], .05, PNT('#2f5a6b'), 6, d=1); m.col((x, 2.0, 8.5), (.2, 3.2, .2))
    m.box((0, 4.05, 7.4), (45, .07, 4.9), COR, r=(4, 0, 0), b=0, d=2); m.col((0, 4.05, 7.4), (45, .12, 4.9)); [m.box((0, 3.92, z), (45, .14, .08), STL, b=0, d=1) for z in (5.3, 7.3, 9.3)]
    for x in (-14, -9, 9, 14): m.box((x, Y + .42, 6.0), (1.8, .06, .45), WOD, b=.01, seg=1, d=1); [m.box((x + a, Y + .2, 6.0), (.06, .4, .4), STL, b=0, d=1) for a in (-.7, .7)]; m.col((x, Y + .22, 6.0), (1.8, .45, .45))
    m.sock('sign', (0, 4.25, -D - .06)); m.sock('sign2', (0, 3.4, 9.75), (0, 0, 1)); m.sock('clock', (0, 12.3, -D - .10)); m.sock('gal', (0, 9.4, 1.6))
def hand(l, w):
    def f(m): m.ground = False; m.ao0 = True; m.box((0, l * .42, 0), (w, l * 1.16, .02), BLKF, b=0); m.box((0, l * .92, 0), (w * 1.7, l * .16, .02), BLKF, r=(0, 0, 45), b=0, d=1); m.cyl((0, 0, 0), w * 1.1, .03, BLKF, 'z', 14, d=1)
    return f
def grainsilo(m):
    """Five towers for the harvest of 1987. One of them has a door, and lately also a voice."""
    H = 25; R = 4.1; SC = Mat('concpanel', '#cfc5b0', 0, 1, .15); SD = Mat('concworn', '#9b917f', 0, 1, .2); m.smooth = 30; m.slab(-22.4, -1.6, -4.8, 30.5, .12, 4.8, SD)
    for x in (-17, -8.5, 8.5, 17):
        m.lathe([(R, .05), (R, .6), (R, 3), (R, 6), (R, 10), (R, 14), (R, 18), (R, 22), (R, H - .9), (R, H)] if m.lod == 0 else [(R, .5), (R, H - .9)] , SC, (x, 0, 0), 'y', 28 if m.lod < 2 else 14, d=2); [m.pipe((x, y, 0), R + .05, R - .1, .16, SD, 'y', 28, d=1) for y in (.35, 8, 16, H - .3)]; m.col((x, H / 2, 0), (R * 1.7, H, R * 1.7)); m.col((x, H / 2, 0), (R * 1.7, H, R * 1.7), (0, 45, 0)); m.lathe([(0, 1.2), (.7, 1.25), (1.0, 2.4)], STL, (x, .5, -R + .3), 'z', 14, r=(0, 0, 0), d=0)
    n = 16; t = .34; w = 2 * R * math.tan(math.pi / n) + .06 # the hollow one
    for i in range(n):
        a = 360 / n * i
        with m.at(0, 0, 0, 0, a, 0):
            if i == 0: m.slab(-w / 2, 3.0, -R, w / 2, H, -R + t, {'+z': SD, '*': SC})
            elif i in (1, n - 1): m.slab(-w / 2 + (0 if i == 1 else .55), .1, -R, w / 2 - (.55 if i == 1 else 0), 3.0, -R + t, {'+z': SD, '*': SC}); m.slab(-w / 2, 3.0, -R, w / 2, H, -R + t, {'+z': SD, '*': SC})
            else: m.slab(-w / 2, .1, -R, w / 2, H, -R + t, {'+z': SD, '*': SC}) if m.lod < 2 else m.box((0, H / 2, -R + .15), (w, H, .3), SC, b=0)
    m.box((0, 3.12, -R - .02), (2.9, .26, .34), STL, b=.02, seg=1, d=1); [m.pipe((0, y, 0), R + .09, R - .02, .16, SD, 'y', 16, d=1) for y in (8, 16, H - .3)]
    m.lathe([(0, 5.8), (.9, 5.8), (.9, 6.2), (1.1, 6.2), (R - .2, 8.6)], STL, (0, 0, 0), 'y', 20, d=1); m.lathe([(2.7, .12), (2.0, .35), (.8, 1.0), (0, 1.25)], GRAIN, (.6, .1, 1.5), 'y', 20, d=1); m.col((.6, .4, 1.6), (2.2, .7, 2.0)); m.cyl((-3.0, 3.6, 1.6), .10, .12, LITW, 'y', 10, d=1); m.cyl((-3.0, 4.6, 1.6), .012, 1.9, BLKF, 'y', 5, d=1)
    # the lift tower and the gallery on top
    X = 25.6; wall = [(-2.2, y, -.9, y + 1.5) for y in (6, 11, 16, 21, 28)] + [(1.0, y, 2.3, y + 1.5) for y in (6, 11, 16, 21, 28)]
    m.slab(X - 4, .1, -4.5, X + 4, 33, 4.5, SC); m.col((X, 16, 0), (8, 33, 9)); [m.box((X + (a + c) / 2, (b + d) / 2, s * 4.51), (c - a, d - b, .05), GLS, b=0, d=2) for a, b, c, d in wall for s in (-1, 1)]; [m.box((X + 4.01, y + .7, 0), (.05, 1.5, 1.6), GLS, b=0, d=2) for y in (6, 11, 16, 21, 28)]; m.box((X, 33.2, 0), (8.6, .4, 9.6), SD, b=.03, seg=1); m.box((X, 1.6, -4.55), (2.2, 3.0, .08), COR, b=0, d=1); m.box((X, 34.6, 0), (3, 2.4, 3), SC, b=.03, seg=1, d=2)
    m.box((-1.5, H + 1.9, 0), (47, 3.6, 4.2), COR, b=.03, seg=1); m.box((-1.5, H + 3.85, 0), (47.4, .3, 4.7), SD, b=.02, seg=1); [m.box((x, H + 2.2, s * 2.12), (1.8, 1.0, .05), GLS, b=0, d=1) for x in range(-22, 20, 4) for s in (-1, 1)]; m.box((-.2, H + .06, 0), (43, .2, 8.4), SD, b=.02, seg=1)
    m.tube([(X - 4.2, 30, -3.2), (X - 8, 20, -4.4), (X - 9.2, 6, -5.6), (X - 9.2, 3.4, -5.6)], .20, STL, 8, d=1); [m.box((-12.6, y, -R - .1), (.5, .04, .04), STL, b=0, d=0) for y in [1 + .4 * k for k in range(58)]]; [m.box((-12.6 + s * .25, 12.6, -R - .1), (.05, 24, .05), STL, b=0, d=1) for s in (-1, 1)]
    m.sock('sign', (8.5, 19.0, -R - .1)); m.sock('door', (0, .12, -R))
def silodoor(m): m.ground = False; D = Mat('rust', '#7d5a44', .3, 1, .8); m.box((0, 1.42, 0), (2.7, 2.84, .10), D, b=.01, seg=1); [m.box((x, 1.42, -.08), (.12, 2.84, .08), STL, b=.01, seg=1, d=1) for x in (-1.25, 0, 1.25)]; [m.box((0, y, -.08), (2.6, .12, .08), STL, b=.01, seg=1, d=1) for y in (.1, 1.4, 2.7)]; m.cyl((1.0, 1.3, -.17), .13, .04, STL, 'z', 14, d=1); m.col((0, 1.42, 0), (2.7, 2.84, .2))
def slab4(m):
    """Four tons of concrete, and an invoice for them."""
    m.ground = False; m.box((0, 0, 0), (3.5, 3.1, .5), Mat('concrete', '#b7ae9d', 0, 1, .2), b=.03, seg=1); [m.tube([(x - .12, 1.5, 0), (x - .12, 1.78, 0), (x + .12, 1.78, 0), (x + .12, 1.5, 0)], .022, RST, 6, d=1) for x in (-1.1, 1.1)]; [m.box((0, y, -.255), (3.5, .30, .012), HAZ, b=0, d=1) for y in (-1.1,)]; m.col((0, 0, 0), (3.5, 3.1, .5))
def hook8(m):
    m.ground = False; m.cyl((0, -4, 0), .018, 8, BLKF, 'y', 6); m.box((0, -8.1, 0), (.26, .42, .18), HAZ, b=.04, seg=1); m.tube([(0, -8.3, 0), (0, -8.5, 0), (.12, -8.62, 0), (.18, -8.48, 0)], .035, STL, 8, d=1); [m.tube([(0, -8.55, 0), (x, -10.1, 0)], .012, BLKF, 5, d=1) for x in (-1.1, 1.1)]
def lattice(m, p, q, w0, w1, n, mat, r=.035):
    """A beam that is mostly air."""
    p, q = np.array(p, float), np.array(q, float); ax = (q - p) / np.linalg.norm(q - p); sx = np.array([1, 0, 0.]); up = np.cross(ax, sx); c = lambda i, a, b: p + (q - p) * i / n + (sx * a + up * b) * (w0 + (w1 - w0) * i / n) / 2
    for a in (-1, 1):
        for b in (-1, 1): m.tube([c(0, a, b), c(n, a, b)], r, mat, 6 if m.lod == 0 else 4, d=2)
    for i in range(n):
        for a, b, a2, b2 in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1)): m.tube([c(i, a, b), c(i + 1, a2, b2)], r * .6, mat, 5 if m.lod == 0 else 3, d=1)
def yardcrane(m):
    """It lifts anything, as long as somebody pays for the fuel."""
    Y = Mat('paint', '#3aa39a', .05, 1.05, .8); D = Mat('paint', '#2b2d2c', .1, 1, .6)
    for s in both(m): m.box((1.45, .48, 0), (.62, .78, 4.6), D, b=.22, seg=2); [m.cyl((1.45, .40, z), .30, .66, STL, 'x', 14, d=1) for z in (-1.7, -.85, 0, .85, 1.7)]; m.col((1.45, .48, 0), (.62, .96, 4.6))
    m.box((0, .72, 0), (2.4, .5, 2.2), D, b=.04, seg=1); m.cyl((0, 1.05, 0), .95, .22, STL, 'y', 20); m.node('slew', (0, 1.16, 0)); m.box((0, 1.75, 1.0), (2.9, 1.1, 3.3), Y, b=.06, seg=1); m.box((0, 1.85, 2.85), (2.9, 1.3, .6), D, b=.05, seg=1); [m.box((x, 1.8, 1.0), (.04, .7, 2.6), D, b=0, d=1) for x in (-1.47, 1.47)]
    m.box((.92, 2.05, -1.1), (1.05, 1.75, 1.35), Y, b=.06, seg=1); m.box((.92, 2.35, -1.79), (.86, .95, .03), GLS, b=0, d=2); [m.box((.92 + s * .53, 2.35, -1.1), (.03, .9, 1.05), GLS, b=0, d=2) for s in (-1, 1)]; m.col((0, 1.9, .6), (2.9, 1.6, 4.6)); m.cyl((-.9, 2.75, 1.6), .06, .9, STL, 'y', 8, d=1); m.tube([(-.9, 2.3, 1.9), (0, 4.4, 2.3), (.9, 2.3, 1.9)], .05, Y, 6, d=2)
    m.node('boom', (0, 1.5, -.75), 'slew'); lattice(m, (-.35, 1.5, -.75), (-.35, 1.5, -18.0), 1.0, .5, (15, 9, 4)[m.lod], Y); m.cyl((-.35, 1.5, -18.1), .28, .34, D, 'x', 16, d=1); m.sock('tip', (-.35, 1.3, -18.2))
def wtower(m):
    """Whoever holds the wheel at the bottom is very popular at the top."""
    C = Mat('concworn', '#c3b9a5', 0, 1, .15); m.smooth = 30; m.lathe([(2.6, -1.5), (2.3, 0), (1.9, 3), (1.75, 19.5), (2.4, 21.5), (7.6, 26.2), (8.0, 27.0), (8.0, 31.0), (7.7, 31.4), (0, 32.6)], C, (0, 0, 0), 'y', (36, 24, 14)[m.lod]); [m.pipe((0, y, 0), r + .06, r - .1, .22, CNW, 'y', 32, d=1) for y, r in ((27.0, 8.0), (30.9, 8.0))]; m.col((0, 10, 0), (3.4, 23, 3.4)); m.col((0, 10, 0), (3.4, 23, 3.4), (0, 45, 0)); m.col((0, 28.5, 0), (13.5, 7, 13.5)); m.col((0, 28.5, 0), (13.5, 7, 13.5), (0, 45, 0))
    for i in range(12): a = i * math.pi / 6; m.box((math.cos(a) * 7.95, 29, math.sin(a) * 7.95), (.3, 3.6, .3), CNW, r=(0, -math.degrees(a), 0), b=.02, seg=1, d=1)
    m.box((0, 1.15, -1.95), (1.1, 2.2, .3), PNT('#3a5f6b'), b=.02, seg=1, d=1); [m.box((-1.9, y, 0), (.05, .04, .5), STL, b=0, d=0) for y in [2 + .45 * k for k in range(40)]]; m.tube([(1.2, 20, 0), (2.15, 18, 0), (2.25, 1.0, 0), (2.6, .75, 0), (4.4, .75, 0)], .16, PNT('#3a5f6b'), 10, d=2); m.cyl((3.4, .75, 0), .27, .5, STL, 'x', 14, d=1); m.cyl((3.4, 1.08, 0), .07, .5, STL, 'y', 8, d=1); m.col((3.4, .6, 0), (2.2, 1.2, .6))
    # the spout that fills whatever stands under it
    m.tube([(4.4, .75, 0), (5.2, .75, 0), (5.4, 1.0, 0), (5.4, 5.1, 0), (5.7, 5.4, 0), (7.6, 5.4, 0), (7.9, 5.15, 0), (7.9, 4.6, 0)], .13, PNT('#3a5f6b'), 10, d=2); m.cyl((7.9, 4.2, 0), .16, .9, FAB('#2c2c2a'), 'y', 10, d=1); m.col((5.4, 2.6, 0), (.3, 5.2, .3)); m.sock('wheel', (3.4, 1.36, 0)); m.sock('spout', (7.9, 3.7, 0))
def vwheel(m): m.ground = False; W = PNT('#b3352b'); m.lathe([(.36, -.025), (.42, -.025), (.42, .025), (.36, .025)], W, (0, 0, 0), 'y', 24); [m.box((0, 0, 0), (.76, .03, .05), W, r=(0, a, 0), b=0) for a in (0, 60, 120)]; m.cyl((0, -.02, 0), .06, .12, STL, 'y', 10)
def rail12(m):
    """Twelve meters of railway, laid by somebody who was in a hurry."""
    m.ao0 = True; rng = np.random.default_rng(3); m.prism([(-1.75, -.35), (1.75, -.35), (1.35, .10), (-1.35, .10)], 12, BAL, (0, 0, 0), 'z', b=0)
    [m.box((rng.uniform(-.03, .03), .12, -5.7 + i * .6), (2.5, .13, .24), SLP, r=(0, rng.uniform(-1.5, 1.5), 0), b=.01, seg=1, d=1) for i in range(20)]; [m.box((s * .75, .25, 0), (.07, .14, 12), RAIL, b=.01 if m.lod == 0 else 0, seg=1) for s in (-1, 1)]; [m.box((s * .75, .19, 0), (.15, .02, 12), RST, b=0, d=0) for s in (-1, 1)]
def railx(m): m.ao0 = True; [m.box((x, .17, 0), (w, .24, 9), SLP, b=.01, seg=1) for x, w in ((0, 1.3), (-1.25, .8), (1.25, .8))]; [m.box((s * .75, .25, 0), (.07, .14, 9), RAIL, b=0) for s in (-1, 1)]; [m.poly([(s * 1.65, .29, -4.5), (s * 3.1, -.02, -4.5), (s * 3.1, -.02, 4.5), (s * 1.65, .29, 4.5)], [(0, 1, 2, 3) if s < 0 else (3, 2, 1, 0)], Mat('asphalt', None, 0, 1, 0), b=0) for s in (-1, 1)]; [m.col((s * 2.4, .08, 0), (1.6, .16, 9), (0, 0, -s * 11)) for s in (-1, 1)]; m.col((0, .19, 0), (3.3, .2, 9))
def buffer(m): [m.tube([(s * .75, .2, 1.4), (s * .75, 1.1, 0), (s * .75, .2, 0)], .06, RST, 6) for s in (-1, 1)]; m.box((0, 1.1, -.05), (2.3, .34, .2), HAZ, b=.02, seg=1); [m.cyl((s * .85, 1.1, -.35), .20, .06, STL, 'z', 16, d=1) for s in (-1, 1)]; m.col((0, .7, .4), (2.3, 1.4, 1.2))
def bogie(m, z):
    m.box((0, .62, z), (2.1, .26, 2.2), BLKF.c('#2a2725', layer=INDEX['paint']), b=.02, seg=1, d=1); [m.cyl((s * .75, .74, z + a), .44, .13, RAIL, 'x', 20 if m.lod == 0 else 10, d=2) for s in (-1, 1) for a in (-.85, .85)]; [m.box((s * 1.0, .70, z), (.10, .24, 2.5), RST, b=.02, seg=1, d=1) for s in (-1, 1)]
def under(m, L):
    [bogie(m, s * (L / 2 - 1.9)) for s in (-1, 1)]; m.box((0, 1.12, 0), (2.4, .20, L), BLKF.c('#332c28', layer=INDEX['rust']), b=.02, seg=1); [m.cyl((x, 1.05, s * (L / 2 + .24)), .17, .46, STL, 'z', 12, d=1) for x in (-.85, .85) for s in (-1, 1)]; [m.cyl((x, 1.05, s * (L / 2 + .50)), .24, .05, STL, 'z', 16, d=1) for x in (-.85, .85) for s in (-1, 1)]
def boxcar(op):
    def f(m):
        L = 10.6; under(m, L); C = CAR; X, H0, H1 = 1.42, 1.22, 3.75
        if not op: m.box((0, (H0 + H1) / 2, 0), (2 * X, H1 - H0, L), C, b=.02, seg=1); m.col((0, 2.1, 0), (2 * X, 3.6, L))
        else:
            m.slab(-X, H0 - .06, -L / 2, X, H0 + .04, L / 2, {'+y': WOD, '*': STL}); [m.slab(-X, H0, s * (L / 2 - .05) - .05, X, H1, s * (L / 2 - .05) + .05, {'*': C}) for s in (-1, 1)]; [m.slab(s * (X - .05) - .05, H0, z0, s * (X - .05) + .05, H1, z1, {('-x' if s > 0 else '+x'): WOD, '*': C}) for s in (-1, 1) for z0, z1 in ((-L / 2, -1.2), (1.2, L / 2))]; m.col((0, .7, 0), (2.2, .9, L))
        for s in (-1, 1):
            [m.box((s * (X + .03), (H0 + H1) / 2, z), (.07, H1 - H0, .10), C, b=0, d=1) for z in np.arange(-L / 2 + .1, L / 2, 1.05) if abs(z) > 1.2]; m.box((s * (X + .08), 2.42, 0 if not op else 2.45), (.06, 2.4, 2.45), C.c('#5e2019'), b=.01, seg=1, d=1); [m.box((s * (X + .12), y, 0 if not op else 2.45), (.05, .08, 2.45), STL, b=0, d=1) for y in (1.3, 3.55)]; [m.box((s * (X + .12), 2.42, (0 if not op else 2.45) + a), (.04, 2.4, .06), C, b=0, d=0) for a in (-1.1, 0, 1.1)]; m.box((s * (X + .1), 3.68, .9), (.06, .08, 4.6), STL, b=0, d=1)
        m.lathe([(1.62, .0), (1.5, .16), (.9, .36), (0, .44)], Mat('corrugated', '#8f8a80', .25, 1, .5), (0, 0, 0), 'y', 4, d=2) if False else m.prism([(-1.55, 3.72), (1.55, 3.72), (1.35, 3.90), (.7, 4.08), (0, 4.14), (-.7, 4.08), (-1.35, 3.90)], L + .2, Mat('corrugated', '#8f8a80', .25, 1, .5), (0, 0, 0), 'z', b=0); m.col((0, 3.9, 0), (2.9, .4, L)); [m.box((s * .9, y, z * (L / 2 + .05)), (.5, .04, .06), STL, b=0, d=0) for y in (1.5, 1.9, 2.3, 2.7, 3.1) for s in (1,) for z in (-1, 1)]
    return f
def tankcar(m):
    L = 10.0; under(m, L); G = Mat('paint', '#4a4d4c', .1, 1, .8, tint=1); m.cyl((0, 2.45, 0), 1.22, L - .7, G, 'z', 26 if m.lod < 2 else 14, b=.12); m.cyl((0, 3.78, 0), .38, .36, G, 'y', 16, d=1); [m.lathe([(1.23, -.05), (1.26, -.05), (1.26, .05), (1.23, .05)], STL, (0, 2.45, z), 'z', 26, d=1) for z in (-3.2, 0, 3.2)]; m.box((0, 1.4, 0), (1.5, .5, L - 1), STL, b=.02, seg=1, d=1); m.box((0, 3.72, 1.4), (.5, .04, 2.6), STL, b=0, d=1); m.tube([(1.24, 1.3, .5), (1.4, 3.1, .5), (.5, 3.8, .5)], .03, STL, 5, d=0); m.box((1.235, 2.45, 0), (.02, .5, L - .8), HAZ, b=0, d=1); m.box((-1.235, 2.45, 0), (.02, .5, L - .8), HAZ, b=0, d=1); m.col((0, 2.2, 0), (2.5, 3.2, L))
def flatcar(m): L = 11; under(m, L); m.slab(-1.4, 1.2, -L / 2, 1.4, 1.34, L / 2, {'+y': WOD, '*': STL}); [m.box((s * 1.42, 1.6, z), (.08, .8, .1), RST, b=0, d=1) for s in (-1, 1) for z in (-4.4, -2.2, 0, 2.2, 4.4)]; m.col((0, .75, 0), (2.7, 1.0, L))
def locoq(m):
    """Shunter number 6. It has been to four different countries without leaving the yard."""
    B = Mat('paint', '#8f1d1d', .1, 1.0, .8, tint=1); L = 9.4; under(m, L); m.box((0, 2.05, -1.3), (1.9, 1.7, 6.2), B, b=.07, seg=2); m.box((0, 2.95, -1.3), (1.5, .16, 5.8), B, b=.05, seg=1, d=1); m.box((0, 2.65, 3.0), (2.8, 2.9, 2.6), B, b=.06, seg=1); m.box((0, 4.2, 3.0), (3.1, .22, 3.0), DRK, b=.06, seg=1); [m.box((s * 1.41, 3.2, 3.0), (.03, .95, 1.8), GLS, b=0) for s in (-1, 1)]; [m.box((s * .8, 3.3, 1.69), (.8, .8, .03), GLS, b=0) for s in (-1, 1)]; [m.box((s * .8, 3.3, 4.31), (.8, .8, .03), GLS, b=0) for s in (-1, 1)]
    [m.box((s * .96, 2.0, z), (.03, 1.0, .75), DRK, b=0, d=1) for s in (-1, 1) for z in (-3.8, -2.8, -1.8, -.8, .2)]; m.box((0, 2.0, -4.42), (1.3, 1.1, .04), DRK, b=0, d=1); m.cyl((0, 3.5, -2.6), .16, 1.0, DRK, 'y', 12, d=1); m.cyl((0, 2.85, -4.46), .20, .10, LITW, 'z', 16, d=1); m.box((0, 1.28, -4.65), (2.5, .5, .12), HAZ, b=.02, seg=1); m.box((0, 1.28, 4.65), (2.5, .5, .12), HAZ, b=.02, seg=1); [m.tube([(s * 1.3, 1.2, z), (s * 1.3, 2.3, z)], .025, HAZ, 5, d=1) for s in (-1, 1) for z in (-4.5, -2.5, -.5, 1.4)]; [m.tube([(s * 1.3, 2.3, -4.5), (s * 1.3, 2.3, 1.4)], .025, HAZ, 5, d=1) for s in (-1, 1)]; m.col((0, 1.9, -1.3), (2.3, 2.4, 6.4)); m.col((0, 2.4, 3.0), (2.9, 3.8, 2.8)); m.sock('sign', (.99, 2.25, -1.3), (1, 0, 0))
def lamassu(m):
    """The king of the four corners of the world. Four thousand years of visitors, and nobody ever asked him anything."""
    cap, ell, smin = so.cap, so.ell, so.smin; S = STO1; res = (.055, .085, .14)[m.lod]
    def body(P):
        d = smin(ell(P, (0, 1.95, .15), (.62, .78, 1.75)), ell(P, (0, 2.15, -1.15), (.66, .95, .80)), .3); d = smin(d, ell(P, (0, 1.9, 1.4), (.66, .80, .75)), .25)
        for x, z, zz in ((-.38, -1.35, -1.5), (.38, -1.35, -1.25), (-.38, 1.45, 1.3), (.38, 1.45, 1.65)): d = smin(d, cap(P, (x, 1.6, z), (x, .18, zz), .33, .20), .14); d = smin(d, ell(P, (x, .10, zz - .06), (.26, .16, .34)), .06)
        
        for s in (-1, 1): d = smin(d, ell(P, (s * .56, 2.42, -.82), (.24, .56, .40)), .10)
        return smin(d, cap(P, (0, 2.0, 2.1), (.1, .5, 2.35), .11, .10), .08)
    V, F, N = so.mesh(body, (-1.1, -.12, -2.4), (1.1, 3.4, 2.7), res, (2600, 900, 260)[m.lod]); m.add(V, F, S, smooth=180, vn=N)
    def head(P):
        d = smin(ell(P, (0, 3.35, -1.62), (.43, .55, .46)), cap(P, (0, 2.6, -1.25), (0, 3.1, -1.5), .46, .36), .16); d = smin(d, ell(P, (0, 3.32, -2.08), (.075, .13, .10)), .05); d = smin(d, ell(P, (0, 3.50, -1.99), (.30, .06, .10)), .05); d = smin(d, ell(P, (0, 2.62, -1.95), (.36, .62, .24)), .06)
        for s in (-1, 1): d = smin(d, ell(P, (s * .44, 3.0, -1.45), (.18, .48, .30)), .06); d = smin(d, ell(P, (s * .20, 3.40, -1.99), (.10, .045, .06)), .012)
        return d
    V, F, N = so.mesh(head, (-.9, 1.8, -2.4), (.9, 4.1, -.7), res * .62, (2400, 800, 220)[m.lod]); m.add(V, F, S, smooth=180, vn=N)
    m.lathe([(.47, 3.68), (.50, 3.74), (.49, 4.35), (.55, 4.42), (.55, 4.52), (0, 4.52)], S, (0, 0, -1.55), 'y', 22, d=2); [m.pipe((0, y, -1.55), .515, .46, .05, BSD, 'y', 22, d=1) for y in (3.86, 4.06, 4.26)]; [m.box((math.sin(a) * .54, 4.62, -1.55 + math.cos(a) * .54), (.12, .22, .04), S, r=(0, math.degrees(a), 0), b=0, d=1) for a in np.arange(0, 6.28, .42)]; [m.tube([(s * .36, 3.76, -1.9), (s * .50, 3.92, -2.02), (s * .30, 4.12, -2.06)], .055, S, 7, d=1) for s in (-1, 1)]
    for j in range(6): [m.box((x, 2.86 - j * .17, -2.13 + abs(x) * .22 + j * .012), (.12, .15, .09), S, b=.03, seg=1, d=0) for x in (-.26, -.13, 0, .13, .26)]
    for s in both(m): # wings along both sides, feather by feather
        for r in range(3):
            for i in range(9 - r):
                a = -8 + i * 7.5; x = .70 + r * .035; L = 1.75 - r * .42 + i * .07; c = (x, 2.45 - r * .06, -.75); m.box((c[0], c[1] + math.sin(math.radians(a)) * L * .55 + .1, c[2] + math.cos(math.radians(a)) * L * .55), (.07, .20, L), S if (i + r) % 2 else S.c('#c4a273'), r=(-a, 0, 0), b=.02, seg=1, d=1 if r else 2)
    m.box((0, -.55, .1), (1.7, 1.0, 5.0), BSD, b=.05, seg=1); m.col((0, 1.6, .1), (1.5, 3.4, 4.4)); m.col((0, 3.4, -1.6), (1.1, 2.6, 1.0))
def soukroof(m):
    """Shade, by the meter."""
    m.ground = False; rng = np.random.default_rng(6); P = [(-3.4, -2.6), (3.4, -2.6), (-3.4, 2.6), (3.4, 2.6)]; [m.cyl((x, 1.75, z), .045, 3.5, SLP, 'y', 7, d=2) or m.col((x, 1.7, z), (.12, 3.4, .12)) for x, z in P]
    n = (10, 6, 3)[m.lod]; g = lambda i, j: (-3.6 + 7.2 * i / n, 3.5 - .55 * math.sin(math.pi * i / n) * math.sin(math.pi * j / n) + .06 * math.sin(i * 2.1 + j), -2.8 + 5.6 * j / n); V = [g(i, j) for i in range(n + 1) for j in range(n + 1)]; q = [(i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j) for i in range(n) for j in range(n)]; C = [Mat('fabric', c, 0, 1, 0, tint=1) for c in ('#e4d6b4', '#d3b27c', '#c9826a')]; k = max(1, n // 3)
    for a, mt in enumerate(C): f = [q[i * n + j] for i in range(n) for j in range(n) if (i // k) % 3 == a]; m.add(V, f, mt, smooth=60) if f else None; m.add([(x, y - .015, z) for x, y, z in V], [t[::-1] for t in f], mt, smooth=60) if f else None
    [m.tube([(x, 3.45, z), (x * 1.28, .05, z * 1.3)], .010, SLP, 4, d=0) for x, z in P]
def heap(m, x, z, y, c, n, r, seed, mat=None):
    rng = np.random.default_rng(seed); M = mat or Mat('flat', c, 0, .55, 0); n = n if m.lod == 0 else n // 2
    if m.lod == 2: m.box((x, y + r, z), (.52, r * 2.4, .56), M, b=0); return
    [m.ball((x + rng.uniform(-.22, .22), y + r + rng.uniform(0, r * 1.6), z + rng.uniform(-.24, .24)), r * rng.uniform(.85, 1.1), M, 7 if m.lod == 0 else 5, d=1) for _ in range(n)]
def stall_v(m):
    """Vegetables. The war has not reached the tomatoes."""
    [m.box((s * 1.35, .42, z), (.07, .84, .07), WOD, b=0, d=1) for s in (-1, 1) for z in (-.5, .6)]; m.box((0, .66, 0), (2.8, .05, 1.35), WOD, r=(-14, 0, 0), b=.01, seg=1); m.col((0, .5, 0), (2.8, 1.0, 1.3)); cs = [('#b9281c', 13, .055), ('#d9b02a', 11, .06), ('#3f6b2a', 12, .055), ('#46264f', 9, .07), ('#d8772a', 13, .05), ('#7c9a3a', 10, .06), ('#b9281c', 13, .055), ('#e9e0c8', 9, .06)]
    for i in range(8):
        x = -1.02 + (i % 4) * .68; k = i // 4; z = -.32 + k * .64; y = .70 - z * .25 * -1 * 1; y = .70 + z * .25; m.box((x, y + .04, z), (.62, .10, .58), CARD if i % 3 else WOD, r=(-14, 0, 0), b=0, d=1); heap(m, x, z, y + .05, cs[i][0], cs[i][1], cs[i][2], i + 3)
    m.box((1.7, .28, .1), (.55, .5, .5), WOD, b=.01, seg=1, d=1); heap(m, 1.7, .1, .5, '#c9b28a', 8, .06, 21); m.box((-.4, 1.25, .62), (.30, .02, .02), STL, b=0, d=0); m.cyl((-.4, 1.18, .62), .11, .015, BRS, 'y', 12, d=1)
def stall_p(m):
    """Copper pots, kettles and lamps. Half of them have been polished for a visitor who was a sergeant."""
    m.box((0, .40, 0), (2.6, .80, 1.1), FAB('#7a2f2a'), b=.02, seg=1); m.box((0, .82, 0), (2.7, .04, 1.2), WOD, b=.01, seg=1); m.col((0, .5, 0), (2.7, 1.0, 1.2)); rng = np.random.default_rng(4)
    for i in range(9): x = -1.1 + i * .275; z = (-.3, .1, .36)[i % 3]; r = rng.uniform(.09, .15); m.lathe([(0, 0), (r * .8, 0), (r, r * .8), (r * .7, r * 1.7), (r * .8, r * 1.9), (r * .62, r * 1.85), (r * .8, r * .8), (0, .03)], COP if i % 2 else BRS, (x, .84, z), 'y', 12, d=1)
    [m.cyl((s * 1.3, 1.5, .55), .03, 1.4, WOD, 'y', 6, d=1) for s in (-1, 1)]; m.cyl((0, 2.15, .55), .025, 2.7, WOD, 'x', 6, d=1); [m.lathe([(0, .0), (.10, .03), (.12, .16), (.05, .26), (.02, .42)], COP if i % 2 else BRS, (-1.1 + i * .44, 1.68, .55), 'y', 10, d=1) for i in range(6)]
def stall_c(m):
    """Cloth by the arm. Whose arm is a matter of negotiation."""
    m.box((0, .40, 0), (2.6, .8, 1.0), WOD, b=.01, seg=1); m.col((0, .55, 0), (2.6, 1.1, 1.0)); cs = ['#8a2435', '#2c5a78', '#c99a2e', '#4c6b3a', '#6a3a6b', '#c96a3a', '#e6dcc4', '#25465a']
    for i in range(14): k = i // 7; m.cyl((-1.05 + (i % 7) * .35 + k * .1, .92 + k * .24, 0), .14, .96, FAB(cs[(i * 3 + k) % 8]), 'z', 10, d=1)
    [m.cyl((s * 1.25, 1.45, .5), .03, 1.6, WOD, 'y', 6, d=1) for s in (-1, 1)]; m.cyl((0, 2.2, .5), .025, 2.6, WOD, 'x', 6, d=1); [m.box((-.95 + i * .48, 1.72, .5 + (i % 2) * .03), (.44, .96, .012), FAB(cs[(i * 5 + 1) % 8]), r=(2, 0, 0), b=0, d=2) for i in range(5)]
def carton(m): m.ground = False; m.box((0, .035, 0), (.27, .07, .085), PNT('#b3221c', .2), b=.003, seg=1); m.box((0, .036, 0), (.10, .0725, .0875), PNT('#efe6cc', .2), b=0, d=1); m.box((0, .0725, 0), (.12, .002, .03), GLD, b=0, d=0)
def cigstall(m):
    """Eleven thousand cartons, one umbrella and one former captain."""
    R_ = PNT('#b3221c', .2); W_ = PNT('#efe6cc', .2); rng = np.random.default_rng(8)
    def wall(x0, z0, nx, ny, nz, ry=0):
        with m.at(x0, 0, z0, 0, ry, 0):
            if m.lod == 2: m.box((nx * .14, ny * .055, 0), (nx * .28, ny * .11, nz * .19), R_, b=0); return
            for i in range(nx):
                for j in range(ny):
                    if rng.random() < .05 and j == ny - 1: continue
                    m.box((i * .28 + .14, j * .11 + .055, rng.uniform(-.01, .01)), (.27, .10, nz * .19), R_ if (i + j) % 3 else W_, b=0, d=1); m.box((i * .28 + .14, j * .11 + .055, -nz * .095 - .008), (.10, .101, .004), W_ if (i + j) % 3 else R_, b=0, d=0)
            m.col((nx * .14, ny * .055, 0), (nx * .28, ny * .11, nz * .19))
    wall(-1.4, -.55, 10, 8, 2); wall(-1.55, .55, 4, 17, 3, 90); wall(1.55, -.6, 4, 14, 3, -90); m.box((0, .905, -.52), (2.9, .05, .62), WOD, b=.01, seg=1); wall(-1.4, 1.45, 10, 21, 2)
    m.cyl((.2, 1.4, .3), .03, 2.8, STL, 'y', 8, d=1); n = 8; V = [(.2, 2.85, .3)] + [(.2 + math.cos(i * math.tau / n) * 1.9, 2.35, .3 + math.sin(i * math.tau / n) * 1.9) for i in range(n)]; [m.add(V, [(0, 1 + (i + 1) % n, 1 + i), (0, 1 + i, 1 + (i + 1) % n)], FAB('#b3221c' if i % 2 else '#efe6cc'), smooth=0) for i in range(n)]
    m.box((-.9, 1.02, -.5), (.34, .20, .24), PNT('#3a5f4a'), b=.02, seg=1, d=1); m.cyl((-.72, 1.25, -.44), .008, .5, STL, 'y', 5, r=(0, 0, -20), d=0); m.lathe([(0, 0), (.14, 0), (.13, .03), (.05, .05), (.04, .10), (0, .11)], BRS, (.95, .93, -.5), 'y', 14, d=1); m.box((.35, .94, -.55), (.32, .015, .24), CARD, b=0, d=1); [m.cyl((.62 + i * .06, .945, -.66), .022, .012, GLD, 'z', 10, d=0) for i in range(4)]
def parcel7(m): m.ground = False; m.box((0, .07, 0), (.26, .14, .18), CARD, b=.01, seg=1); m.box((0, .07, 0), (.264, .144, .02), Mat('fabric', '#7d6a48', 0, 1, 0), b=0, d=1); m.box((0, .07, 0), (.02, .144, .184), Mat('fabric', '#7d6a48', 0, 1, 0), b=0, d=1); m.box((.06, .1415, .04), (.09, .002, .06), WHT, b=0, d=0)
def watch7(m): m.ground = False; m.cyl((0, 0, 0), .021, .010, GLD, 'z', 24); m.cyl((0, 0, -.0055), .018, .002, FACE, 'z', 20); [m.box((0, s * .042, .002), (.018, .045, .004), GLD, b=.001, seg=1) for s in (-1, 1)]; m.box((-.0045, .004, -.007), (.012, .0016, .001), BLKF, r=(0, 0, -40), b=0, d=0); m.box((.006, -.006, -.0072), (.017, .001, .001), BLKF, r=(0, 0, -34), b=0, d=0)
def tannur(m):
    """A clay oven, a board, and a line of people who are officially at war with each other."""
    MUD = Mat('plaster', '#a8794e', 0, 1, .2); m.lathe([(.78, 0), (.80, .5), (.62, .95), (.36, 1.02), (.33, .95), (.42, .5), (.40, .1), (0, .1)], MUD, (-.9, 0, .1), 'y', 22); m.cyl((-.9, .16, .1), .36, .05, Mat('flat', '#ff7a26', 0, 1, .9, emis=1), 'y', 14, d=1); m.col((-.9, .5, .1), (1.4, 1.0, 1.4)); m.box((.9, .82, 0), (1.9, .07, .8), WOD, b=.01, seg=1); [m.box((.9 + a, .4, b), (.08, .8, .08), WOD, b=0, d=1) for a in (-.85, .85) for b in (-.32, .32)]; m.col((.9, .45, 0), (1.9, .9, .8)); CR = Mat('plaster', '#c98d4c', 0, 1, 0)
    [m.lathe([(0, 0), (.15, 0), (.16, .008), (.13, .018), (0, .02)], CR if i % 3 else Mat('plaster', '#b8772f', 0, 1, 0), (.35 + (i % 5) * .30, .855 + (i // 5) * .022, -.12 + (i % 2) * .22), 'y', 12, r=(3 * (i % 3), 40 * i, 0), d=1) for i in range(15)]; [m.box((x, .3, .75), (.55, .55, .38), FAB('#d9cdb0'), b=.12, seg=2, d=1) for x in (.4, 1.1)]
def goods7(m):
    """What is left of a freight wagon: cartons, a scale and a mattress."""
    rng = np.random.default_rng(2); [m.box((x, y, z), (.58, .42, .40), CARD, r=(0, rng.uniform(-6, 6), 0), b=.01, seg=1, d=2) for x, y, z in ((-.7, .21, 0), (0, .21, .05), (.68, .21, -.03), (-.4, .63, .02), (.3, .63, 0), (0, 1.05, .02))]; [m.box((x, y, z - .203), (.22, .16, .004), PNT('#b3221c', .2), b=0, d=1) for x, y, z in ((-.7, .21, 0), (0, .21, .05), (.68, .21, -.03), (-.4, .63, .02), (.3, .63, 0))]; m.col((0, .5, 0), (2, 1.0, .5))
ALL = dict(rstation=rstation, clockh=hand(.72, .10), clockm=hand(1.08, .07), grainsilo=grainsilo, silodoor=silodoor, slab4=slab4, hook8=hook8, yardcrane=yardcrane, wtower=wtower, vwheel=vwheel, rail12=rail12, railx=railx, buffer=buffer, boxcar=boxcar(False), boxcaro=boxcar(True), tankcar=tankcar, flatcar=flatcar, locoq=locoq, lamassu=lamassu, soukroof=soukroof, stall_v=stall_v, stall_p=stall_p, stall_c=stall_c, carton=carton, cigstall=cigstall, parcel7=parcel7, watch7=watch7, tannur=tannur, goods7=goods7)
PACKS = {'raqqum': list(ALL)}
