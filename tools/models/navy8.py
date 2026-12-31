"""The Navy: a hat, a chair, a camera, and a boat that is small enough to be honest."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from kit import *
STL = Mat('steel', '#7c8286', 1, .5, .4); DRK = Mat('steel', '#2b2f32', 1, .6, .5); GLD = Mat('steel', '#e2b04a', 1, .38, .15); GLP = Mat('paint', '#d8a640', .35, .42, .35); NVY = Mat('fabric', '#141a2c', 0, 1, .05); RED = Mat('fabric', '#9a1418', 0, .95, .05); WHT = Mat('fabric', '#efe6d6', 0, 1, .05)
WOD = Mat('planks', '#7d5633', 0, .75, .3); WDK = Mat('planks', '#4c3221', 0, .6, .25); BLK = Mat('fabric', '#121112', 0, 1, .05); PNT = Mat('paint', '#e8e4d8', .02, .6, .6); RDP = Mat('paint', '#a32620', .05, .6, .7); BLU = Mat('fabric', '#5b6f86', 0, 1, .1); GLS = Mat('flat', '#0b1018', .4, .05, 0); PAP = Mat('paint', '#f2eee4', 0, .9, .02); RUB = Mat('polymer', '#17171a', 0, .9, .3)
def _star(m, c, r, mat, d=1, dep=.006, rot=None): m.prism([(r * (1 if i % 2 == 0 else .42) * math.sin(math.pi * i / 5), r * (1 if i % 2 == 0 else .42) * math.cos(math.pi * i / 5)) for i in range(10)], dep, mat, c, axis='z', r=rot, b=.001, d=d)
def _anchor(m, c, k, mat, d=1):
    x, y, z = c; q = lambda a, b: (x + a * k, y + b * k, z); m.tube([q(0, .9), q(0, -.62)], .055 * k, mat, 8, d=d); m.tube([q(-.34, .56), q(.34, .56)], .045 * k, mat, 8, d=d); m.tube([q(.15 * math.cos(a), 1.02 + .15 * math.sin(a)) for a in [6.283 * i / 12 for i in range(13)]], .035 * k, mat, 6, d=d); m.tube([q(.62 * math.sin(a), -.08 - .56 * math.cos(a)) for a in [-1.35 + 2.7 * i / 12 for i in range(13)]], .055 * k, mat, 8, d=d)
    for s in (-1, 1): m.prism([(0, .16), (.13, -.08), (-.13, -.08)], .05 * k, mat, q(s * .62, -.14), axis='z', r=(0, 0, s * 24), b=.002, d=d)

def bicorne(m):
    """Napoleon lost with one, so the principle has been proven. The origin is the brim."""
    F = [(-.265, -.030), (-.235, .030), (-.170, .088), (-.095, .142), (0, .168), (.095, .142), (.170, .088), (.235, .030), (.265, -.030), (.175, -.012), (.085, .006), (0, .010), (-.085, .006), (-.175, -.012)]
    m.lathe([(0, .128), (.06, .118), (.098, .07), (.108, .0), (.100, -.006)][::-1], NVY, seg=24)
    for s, k in ((-1, 1.0), (1, 1.10)):
        with m.at(0, 0, s * .088, rx=s * -13):
            m.prism([(x, y * k) for x, y in F], .014, NVY, (0, 0, 0), axis='z', b=.004); m.tube([(x, y * k, s * .004) for x, y in F[:9]], .010, GLD, 8, d=2)
    for s in (-1, 1): m.box((s * .248, -.012, 0), (.045, .05, .15), NVY, r=(0, 0, s * 20), b=.02); m.tube([(s * .262, -.03, -.05), (s * .275, -.065, -.055), (s * .272, -.10, -.05)], .014, GLD, 8, d=1)
    with m.at(.055, .075, -.114, rx=13): m.lathe([(0, .012), (.018, .012), (.040, .006), (.046, 0)][::-1], RED, axis='z', r=(0, 180, 0), seg=20, d=1); m.ball((0, 0, -.012), .012, GLD, 12, d=1); m.box((0, -.052, 0), (.018, .085, .006), GLD, b=.002, d=1)
    _star(m, (-.05, .085, -.118), .030, GLD, rot=(-13, 0, 0))
    for i in range(11): u = i / 10; m.ball((0, .155 + .115 * math.sin(u * 2.3), .01 + .20 * u ** 1.25), (.020 + .026 * math.sin(math.pi * min(1, .15 + u * .85))) * (1 if i < 10 else .7), WHT if i < 7 else RED, 10, d=2 if i % 2 else 0, sc=(.75, 1, 1.25))
def throne8(m):
    """Bolted to the roof of the wheelhouse, so that the Navy can be seen from far away."""
    m.box((0, .05, 0), (1.10, .10, 1.10), WDK, b=.02); m.box((0, .11, 0), (1.0, .02, 1.0), RED, b=.004)
    for x in (-.33, .33):
        for z in (-.30, .30): m.lathe([(.0, 0), (.05, 0), (.055, .03), (.030, .06), (.038, .14), (.050, .24), (.036, .30), (.04, .34), (0, .34)], GLP, (x, .12, z), seg=14)
    m.box((0, .49, 0), (.80, .09, .74), GLP, b=.025); m.box((0, .565, -.02), (.68, .11, .62), RED, b=.045, seg=3)
    m.prism([(-.36, 0), (-.41, .62), (-.30, .82), (-.12, .90), (0, .98), (.12, .90), (.30, .82), (.41, .62), (.36, 0)], .08, GLP, (0, .52, .37), axis='z', r=(9, 0, 0), b=.02); m.prism([(-.27, .08), (-.31, .60), (-.20, .74), (0, .80), (.20, .74), (.31, .60), (.27, .08)], .05, RED, (0, .52, .335), axis='z', r=(9, 0, 0), b=.02, d=1); _anchor(m, (0, 1.62, .50), .20, GLD)
    for s in (-1, 1): m.box((s * .40, .82, .02), (.09, .07, .64), GLP, b=.025); m.box((s * .40, .865, 0), (.075, .03, .50), RED, b=.012, d=1); m.tube([(s * .40, .52, -.28), (s * .43, .66, -.31), (s * .40, .80, -.27)], .030, GLP, 10); m.ball((s * .40, .84, -.32), .055, GLD, 14); m.ball((s * .39, 1.38, .47), .045, GLD, 12, d=1)
    [m.cyl((x, .115, z), .02, .02, STL, 'y', 8, d=0) for x in (-.48, .48) for z in (-.48, .48)]; m.col((0, .5, .1), (.9, 1.0, .9))
def camera8(m):
    """Mahogany, brass, and one plate left."""
    for a in (0, 120, 240):
        t = math.radians(a); X, Z = math.sin(t), math.cos(t); m.tube([(X * .06, 1.24, Z * .06), (X * .46, .02, Z * .46)], .019, WOD, 8, d=2); m.tube([(X * .28 - Z * .03, .60, Z * .28 + X * .03), (X * .47, .02, Z * .47)], .013, WDK, 6, d=1); m.cyl((X * .47, .03, Z * .47), .012, .06, GLD, 'y', 8, d=1)
    m.cyl((0, 1.26, 0), .085, .05, GLD, 'y', 20, b=.008); m.box((0, 1.30, -.02), (.20, .03, .52), WDK, b=.006); m.box((0, 1.48, .16), (.34, .34, .12), WOD, b=.012); m.box((0, 1.48, -.22), (.24, .26, .05), WOD, b=.010)
    n = 9; [m.box((0, 1.48, .09 - i * .0325), (.29 - .010 * i - .03 * (i % 2), .29 - .010 * i - .03 * (i % 2), .034), BLK, b=.004, d=2 if i % 2 else 1) for i in range(n)]
    m.cyl((0, 1.48, -.285), .062, .09, GLD, 'z', 24, b=.006); m.pipe((0, 1.48, -.34), .074, .056, .035, GLD, 'z', 24); m.cyl((0, 1.48, -.335), .054, .01, GLS, 'z', 22, d=1); m.ball((.09, 1.40, -.26), .016, GLD, 10, d=1); [m.box((s * .175, 1.48, .16), (.012, .06, .05), GLD, b=.003, d=1) for s in (-1, 1)]
    m.prism([(-.10, .19), (.20, .20), (.27, .02), (.30, -.34), (.20, -.36), (.10, -.10), (-.02, .16), (-.10, .165)], .38, BLK, (0, 1.48, .16), axis='x', b=.02, d=2)
def _boat(m, L, B, H, mat, rim, n=15, k=9, t=.035):
    V, F, G = [], [], []; f = lambda u: max(.03, (1 - abs(2 * u - 1) ** 2.6 if u < .5 else 1 - .52 * (2 * u - 1) ** 2.2))
    for inn in (0, 1):
        for i in range(n):
            u = i / (n - 1); b = B / 2 * f(u) - inn * t; b = max(b, .012); z = -L / 2 + L * u + (inn * t * (1 if u < .5 else -1) if i in (0, n - 1) else 0); lift = .26 * max(0, 1 - u * 3) ** 2 + .05 * max(0, u * 3 - 2) ** 2; top = H + lift * .9; bot = lift + inn * t
            for j in range(k): a = math.pi * j / (k - 1); s = math.cos(a); V.append((b * (abs(s) ** .62) * (1 if s > 0 else -1), bot + (top - bot) * (1 - math.sin(a) ** .8), z))
    q = lambda inn, i, j: inn * n * k + i * k + j
    for i in range(n - 1):
        for j in range(k - 1): F.append((q(0, i, j), q(0, i, j + 1), q(0, i + 1, j + 1), q(0, i + 1, j))); F.append((q(1, i, j), q(1, i + 1, j), q(1, i + 1, j + 1), q(1, i, j + 1)))
    for i in (0, n - 1):
        for j in range(k - 1): F.append((q(0, i, j), q(1, i, j), q(1, i, j + 1), q(0, i, j + 1)) if i == 0 else (q(0, i, j), q(0, i, j + 1), q(1, i, j + 1), q(1, i, j)))
    m.poly(V, F, mat, smooth=50); [m.tube([V[q(0, i, j)] for i in range(n)], .028, rim, 8, d=2) for j in (0, k - 1)]; return V, q, n, k
def skiff(m):
    """Four meters of rowboat. Its rank is the same as that of whoever sits in it."""
    m.ground = False; V, q, n, k = _boat(m, 4.2, 1.46, .52, PNT, RDP)
    for u, w in ((.30, 1.18), (.52, 1.32), (.78, 1.12)): m.box((0, .36, -2.1 + 4.2 * u), (w, .035, .24), WOD, b=.006)
    for i in range(6): u = .16 + i * .13; m.tube([(x * .97, y + .035, z) for x, y, z in [V[q(0, int(u * (n - 1)), j)] for j in range(k)]], .015, WOD, 6, d=1)
    m.box((0, .075, .05), (.52, .02, 2.5), WOD, b=.004); [m.cyl((s * .72, .60, .18), .012, .12, GLD, 'y', 8, d=1) for s in (-1, 1)]; m.tube([(0, .74, -2.02), (.05, .5, -1.7), (.1, .18, -1.45), (-.1, .13, -1.35), (.05, .13, -1.25)], .014, WHT, 6, d=1); _star(m, (.40, .46, -1.42), .07, RDP, rot=(0, -62, 0)); m.col((0, .3, 0), (1.4, .6, 4.0))
def oar8(m):
    m.ground = False; m.tube([(0, 0, .75), (0, 0, -1.55)], .022, WOD, 10, d=2); m.prism([(-.045, 0), (-.075, -.20), (-.07, -.52), (.07, -.52), (.075, -.20), (.045, 0)], .018, PNT, (0, 0, -1.45), axis='y', b=.004, d=2); m.cyl((0, 0, .62), .028, .18, RED, 'z', 12, d=1); m.pipe((0, 0, 0), .038, .022, .05, GLD, 'z', 12, d=1)
def pbuoy(m):
    """Marks the route of a parade that has never been held on water before."""
    m.ground = False; m.lathe([(0, -.45), (.62, -.40), (.70, -.10), (.66, .22), (.40, .34), (.30, 1.5), (.18, 1.62), (0, 1.62)], RDP, seg=26); [m.pipe((0, y, 0), r + .014, r - .02, .22, GLP, 'y', 26) for y, r in ((.56, .385), (1.02, .347), (1.40, .315))]; m.cyl((0, 2.35, 0), .028, 1.5, WDK, 'y', 10); m.ball((0, 3.12, 0), .06, GLD, 12); m.prism([(0, 0), (.0, .52), (.72, .26)], .014, RED, (0, 2.50, 0), axis='z', b=.002)
    for s in (-1, 1): m.tube([(0, .80, -.375), (s * .13, .75, -.36), (s * .24, .80, -.29), (s * .28, .88, -.25)], .035, GLD, 8, d=1)
    m.col((0, .6, 0), (1.3, 2.2, 1.3))
def umast8(m):
    """What can be seen of the Unsinkable."""
    G = Mat('paint', '#6f756f', .1, .9, 1.4); R = Mat('steel', '#7a4a2c', .7, .85, 1); m.ground = False; m.tube([(0, -4, 0), (0, 3.6, 0)], .11, G, 12, d=2); m.tube([(-1.5, 1.9, 0), (1.5, 1.9, 0)], .055, R, 8, d=2); m.box((0, .62, .1), (1.5, .10, 1.2), G, b=.02); [m.tube([(s * .7, .66, z), (s * .7, 1.5, z)], .025, R, 6, d=1) for s in (-1, 1) for z in (-.45, .65)]; [m.tube([(-.7, y, -.45), (.7, y, -.45), (.7, y, .65), (-.7, y, .65), (-.7, y, -.45)], .022, R, 6, d=1) for y in (1.08, 1.5)]
    [m.box((0, -.6 + i * .34, -.17), (.36, .025, .04), R, b=.004, d=1) for i in range(12)]; m.tube([(1.45, 1.9, 0), (.9, .2, .8), (.4, -2, 1.2)], .008, R, 4, d=1); m.tube([(-1.45, 1.9, 0), (-.9, .2, .8), (-.4, -2, 1.2)], .008, R, 4, d=1); m.lathe([(0, 0), (.32, .10), (.40, .20), (0, .24)], PNT, (0, 2.9, -.2), axis='z', seg=16, d=1); m.col((0, 1, 0), (.5, 5, .5))
def cups8(m):
    """Coffee, with regards from the enemy."""
    m.box((0, .012, 0), (.46, .024, .32), DRK, b=.008); rnd = np.random.default_rng(5)
    for i in range(6): x, z = (-.15 + (i % 3) * .15, -.07 + (i // 3) * .14); m.cyl((x, .070, z), .027, .092, PAP, 'y', 16, b=.001, r2=.037); m.pipe((x, .115, z), .0395, .034, .008, PAP, 'y', 16, d=1); m.cyl((x, .1155, z), .034, .003, Mat('paint', '#2a160c', 0, .2, 0), 'y', 14, d=1); m.pipe((x, .07, z), .0375, .031, .028, Mat('paint', '#2f5f9a', 0, .7, .1), 'y', 16, d=1)
def drape8(m):
    """A Navy blanket, as worn by another navy. The origin is the top of the head."""
    m.ground = False; n, k = 26, 8; V = []; F = []; rnd = np.random.default_rng(9); w = [rnd.uniform(-1, 1) for _ in range(n)]
    P = [(.095, .100, -.235), (.200, .150, -.262), (.305, .190, -.325), (.362, .225, -.46), (.380, .245, -.68), (.388, .255, -.90), (.398, .265, -1.06), (.392, .258, -1.08)]
    for i in range(n):
        a = -2.90 + 5.80 * i / (n - 1)
        for j, (rx, rz, y) in enumerate(P): q = 1 + .04 * w[i] * j / k + .045 * math.sin(a * 9) * j / k; V.append((math.sin(a) * q * rx, y + .085 + .02 * w[i] * (j == k - 1), math.cos(a) * q * rz + .10))
    F = [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(n - 1) for j in range(k - 1)]; m.poly(V, F + [f[::-1] for f in F], BLU, smooth=70)
def medal8(m):
    """The only one that was in the budget."""
    m.box((0, .02, 0), (.16, .04, .12), WDK, b=.006); m.box((0, .042, 0), (.14, .008, .10), RED, b=.002); _star(m, (0, .05, .012), .036, GLD, rot=(90, 0, 0)); m.box((0, .05, -.032), (.03, .006, .035), RED, b=.001); m.box((0, .075, -.075), (.16, .10, .012), WDK, r=(-18, 0, 0), b=.004)
def pump8(m):
    """Two people, one lever, and as much of the Red Sea as they like."""
    m.box((0, .06, 0), (.9, .12, .5), WDK, b=.01); m.cyl((0, .36, 0), .17, .52, RDP, 'y', 24, b=.012); m.cyl((0, .64, 0), .19, .05, GLD, 'y', 24, b=.006); m.box((0, .84, 0), (.06, .36, .10), DRK, b=.008); m.tube([(-.95, .92, 0), (0, 1.0, 0), (.95, 1.08, 0)], .028, STL, 10); [m.cyl((s * .95, 1.0 + s * .08, 0), .024, .62, WOD, 'z', 12) for s in (-1, 1)]; m.tube([(0, .28, .16), (0, .28, .5), (.1, .18, .9), (.2, .05, 1.5)], .055, RUB, 12)
ALL = dict(bicorne=bicorne, throne8=throne8, camera8=camera8, skiff=skiff, oar8=oar8, pbuoy=pbuoy, umast8=umast8, cups8=cups8, drape8=drape8, medal8=medal8, pump8=pump8)
PACKS = {'navy8': list(ALL)}
