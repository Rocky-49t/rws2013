"""Goat Pass: a gunship, a goat with somewhere to be, a rope that somebody remembered as a bridge, and a bakery."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from kit import *
from buildings import shell, frame
import soldiers as so
from craft import rotor, both
from vehicles import STL, GRIL, BLK, GLS
from zagros import STO, DRY, LIME, BEAM, MUD, DOOR, FLOOR, RST, BLK_, GLW, earthroof, lacing, window
from palace import bust
from ministry import typer
TUR = Mat('paint', '#5c6048', .05, 1.05, .7, tint=1); TAN = Mat('paint', '#7d7350', .05, 1.05, .7); GLG = Mat('flat', '#1d2a2c', .7, .08, 0); PAP = Mat('paper', '#efe9d8', 0, 1, 0) if 'paper' in LAY else Mat('plaster', '#efe9d8', 0, 1, 0); BRS = Mat('steel', '#c99a42', 1, .4, .1); ROPE = Mat('fabric', '#8d7a56', 0, 1, .1); PLK = Mat('planks', '#7c6a50', 0, 1.1, .3); CRUST = Mat('fabric', '#c08a46', 0, .9, 0); CRUST2 = Mat('fabric', '#d9a860', 0, .9, 0); FIRE = Mat('flat', '#ff8a2a', 0, 1, 0, emis=1); RED = Mat('paint', '#a8201c', .05, 1, .3)
def goatrig(m):
    """Neutral, but in motion. Every leg is its own bone, and so is the opinion at the front."""
    cap, ell, smin = so.cap, so.ell, so.smin; m.ground = False; W = Mat('fabric', '#5d4a38', 0, 1.2, 0, uv=.6); L = Mat('fabric', '#d8ccb6', 0, 1.2, 0, uv=.6); K = Mat('fabric', '#2c2520', 0, 1.1, 0); H = Mat('flat', '#5a4c3a', 0, .6, 0); res = (.018, .026, .038)[m.lod]
    def put(f, mat, lo, hi, tr): V, F, N = so.mesh(f, lo, hi, res, tr[m.lod]); m.add(V, F, mat, smooth=180, vn=N)
    wob = lambda P: .010 * np.sin(P[:, 0] * 46) * np.sin(P[:, 1] * 31) * np.sin(P[:, 2] * 38)
    put(lambda P: smin(smin(ell(P, (0, .64, .04), (.19, .22, .44)), ell(P, (0, .70, -.30), (.15, .20, .20)), .10), ell(P, (0, .68, .36), (.15, .18, .16)), .08) + wob(P), W, (-.32, .3, -.62), (.32, 1.0, .62), (1700, 560, 150))
    put(lambda P: ell(P, (0, .60, .05), (.198, .13, .26)) + wob(P), L, (-.3, .4, -.35), (.3, .8, .45), (500, 180, 60))
    m.node('head', (0, .78, -.40))
    def head(P):
        d = smin(cap(P, (0, .74, -.36), (0, .98, -.58), .105, .075), cap(P, (0, 1.00, -.58), (0, .90, -.80), .080, .046), .05)
        for s in (-1, 1): d = smin(d, cap(P, (s * .06, 1.02, -.56), (s * .18, .97, -.54), .024, .012), .02)
        return d
    put(head, W, (-.24, .6, -.92), (.24, 1.14, -.2), (900, 300, 90)); put(lambda P: ell(P, (0, .895, -.80), (.052, .048, .062)), L, (-.1, .8, -.9), (.1, 1.0, -.7), (220, 90, 30))
    for s in (-1, 1): m.tube([(s * .035, 1.05, -.56), (s * .055, 1.19, -.52), (s * .085, 1.28, -.42), (s * .12, 1.29, -.30), (s * .15, 1.23, -.22)], .019, H, 8, d=2 if s < 0 else 2); m.ball((s * .062, .985, -.66), .013, BLK_, 8, d=1)
    m.tube([(0, .86, -.79), (0, .77, -.80), (0, .72, -.78)], .020, K, 6, d=1); m.lathe([(.090, -.012), (.100, 0), (.090, .012)], Mat('fabric', '#8a2f2a', 0, 1, .1), (0, .83, -.44), 'y', 16, r=(38, 0, 0), d=1); m.lathe([(.012, .05), (.030, .045), (.036, .0), (.046, -.028), (.040, -.028)], BRS, (0, .715, -.52), 'y', 14, d=1)
    for n, x, z in (('lf', -.10, -.29), ('rf', .10, -.29), ('lb', -.11, .33), ('rb', .11, .33)):
        m.node(n, (x, .56, z)); put(lambda P, x=x, z=z: smin(cap(P, (x, .56, z), (x, .32, z + (.02 if z < 0 else -.04)), .066, .036), cap(P, (x, .32, z + (.02 if z < 0 else -.04)), (x, .05, z), .032, .024), .02), W, (x - .12, -.01, z - .14), (x + .12, .68, z + .14), (300, 110, 36)); m.cyl((x, .025, z - .006), .031, .05, K, 'y', 10, d=1)
    m.node('tail', (0, .80, .46)); m.tube([(0, .78, .46), (0, .88, .53), (0, .96, .51)], .026, K, 6, d=1); m.use('root'); m.col((0, .55, 0), (.4, .8, .9))
def cobra(m):
    """A thin helicopter that is mostly an argument."""
    A = TUR; m.smooth = 38; m.ground = False
    m.prism([(-5.2, .92), (-5.05, 1.28), (-4.2, 1.62), (-3.9, 1.72), (-1.1, 2.02), (-.4, 2.25), (1.9, 2.15), (3.0, 1.75), (3.0, 1.10), (1.6, .62), (-3.0, .55), (-4.8, .70)], .96, A, axis='x', b=.20, seg=4)
    # two people in a row, under one roof of flat panes
    m.prism([(-4.0, 1.66), (-3.4, 2.12), (-2.5, 2.22), (-2.3, 2.42), (-1.0, 2.46), (-.55, 2.18), (-1.0, 1.96)], .84, GLG, axis='x', b=.06, seg=2); [m.prism([(z, y), (z + .08, y + .02), (z + .06, 1.7), (z - .02, 1.7)], .88, A, axis='x', b=.01, d=1) for z, y in ((-3.38, 2.15), (-2.42, 2.26), (-1.02, 2.50))]; m.box((0, 2.40, -1.7), (.08, .06, 1.5), A, b=.01, d=1)
    m.prism([(-.7, 2.10), (-.2, 2.72), (1.6, 2.78), (2.9, 2.30), (2.6, 1.9)], .74, A, axis='x', b=.14, seg=3); m.prism([(2.7, 1.12), (2.7, 1.86), (8.6, 1.92), (8.6, 1.62)], .42, A, axis='x', b=.10, seg=3); m.prism([(8.0, 1.7), (9.0, 3.35), (9.75, 3.35), (9.1, 1.55)], .16, A, axis='x', b=.04); m.box((0, 1.78, 6.7), (2.1, .06, .62), A, b=.02, d=2)
    for sx in both(m):
        m.box((.98, 1.18, .30), (1.35, .10, .78), A, r=(0, 0, 4), b=.03); m.cyl((1.02, .86, .1), .20, 1.55, TAN, 'z', 18, b=.03); m.cyl((1.02, .86, -.69), .17, .03, GRIL, 'z', 16, d=1); m.cyl((1.58, .90, .15), .15, 1.75, TAN, 'z', 16, d=1); m.cyl((.46, 2.40, .15), .24, 1.7, A, 'z', 18, b=.05); m.cyl((.46, 2.40, -.72), .17, .04, GRIL, 'z', 14, d=1); m.cyl((.52, 2.36, 1.45), .17, .7, STL, 'z', 14, r=(0, 14, 0), d=1)
        m.tube([(.95, .14, -2.4), (1.0, .05, -2.1), (1.0, .05, 1.2)], .05, STL, 8); [m.tube([(1.0, .05, z), (.6, .5, z), (.3, .62, z)], .045, STL, 8, d=1) for z in (-1.3, .5)]
        m.box((.49, 1.50, 1.0), (.02, .42, .42), RED, b=.0, d=1)
    m.ball((0, .66, -4.35), .24, BLK, 16, d=1); [m.cyl((math.cos(a) * .045, .60 + math.sin(a) * .045, -4.95), .016, .9, STL, 'z', 6, d=1) for a in np.linspace(0, 6.28, 4)[:-1]]; m.ball((0, 1.02, -5.2), .20, GLG, 14, d=1)
    m.cyl((0, 3.0, .35), .11, .7, STL, 'y', 12); rotor(m, 'rotor', (0, 3.35, .35), 2, 6.9, .72); m.node('tail', (.18, 2.95, 9.35)); m.cyl((.12, 2.95, 9.35), .07, .2, STL, 'x', 8); [m.box((.20, 2.95, 9.35), (.03, 2.4, .24), BLK, r=(i * 90, 0, 0), b=0, d=2) for i in range(2)]; m.use('root')
    m.sock('driver', (0, 1.95, -1.6)); m.sock('hatch', (0, 1.70, -2.95)); m.sock('cmdr', (0, 1.95, -1.9)); m.sock('mgeye', (0, 1.5, -4.0)); m.sock('muzzle', (0, .60, -5.4)); m.sock('gunL', (0, .60, -5.4)); m.sock('gunR', (0, .60, -5.4)); m.sock('podL', (-1.02, .86, -.8)); m.sock('podR', (1.02, .86, -.8)); [m.sock(f'bench{i}', (0, 1.2, .5)) for i in range(4)]
    m.col((0, 1.45, -1.2), (1.1, 1.9, 7.6)); m.col((0, 1.75, 5.9), (.6, .8, 6.4)); m.col((0, 2.6, .8), (.9, .7, 3.4))
def ropebridge(m, L=88.0, sag=7.0):
    """Eighty-eight meters of rope and good intentions. The deck hangs lowest in the middle, at zero minus the sag."""
    m.ground = False; m.smooth = 50; n = (44, 22, 11)[m.lod]; y = lambda x: -sag * (1 - (2 * x / L) ** 2); X = np.linspace(-L / 2, L / 2, n + 1)
    for s in (-1, 1):
        m.tube([(x, y(x), s * .55) for x in X], .035, ROPE, (6, 5, 4)[m.lod], d=2); m.tube([(x, y(x) + 1.05 - .10 * math.sin(i * 1.7), s * .72) for i, x in enumerate(X)], .030, ROPE, (6, 5, 4)[m.lod], d=2)
        for i, x in enumerate(np.linspace(-L / 2, L / 2, 59)): m.tube([(x, y(x), s * .55), (x + .12, y(x) + 1.0, s * .72)], .010, ROPE, 4, d=0 if i % 2 else 1)
        for e in (-1, 1): m.cyl((e * (L / 2 + .3), .6, s * .72), .13, 3.4, BEAM, 'y', 10); m.tube([(e * L / 2, 1.05, s * .72), (e * (L / 2 + 6), -.6, s * 1.1)], .03, ROPE, 5, d=1)
    rng = np.random.default_rng(6)
    for i in range(int(L / .52)):
        x = -L / 2 + .26 + i * .52
        if rng.random() < .09: continue
        t = math.degrees(math.atan2(8 * sag * x / L / L, 1)); m.box((x, y(x) + .04, rng.uniform(-.05, .05)), (.36, .045, rng.uniform(1.10, 1.35)), PLK, r=(0, rng.uniform(-5, 5), t), b=0, d=1 if i % 2 else 2)
    for i in range(16): x = -L / 2 + L * (i + .5) / 16; m.col((x, y(x) + .45, 0), (L / 16 + .3, 1.2, 1.4), (0, 0, math.degrees(math.atan2(8 * sag * x / L / L, 1))))
def breads(m, x, z, y, n, r=.34, seed=1):
    rng = np.random.default_rng(seed)
    for i in range(n): a = rng.uniform(0, 360); m.lathe([(0, .055), (.10, .058), (.155, .040), (.17, .015), (.15, 0), (0, 0)], CRUST if i % 3 else CRUST2, (x + rng.uniform(-r, r), y + .012 * (i % 3), z + rng.uniform(-r * .5, r * .5)), 'y', 14, r=(rng.uniform(-8, 8), a, rng.uniform(-8, 8)), d=1)
def bakehouse(m):
    """One room, one oven, nineteen years of flour. Nobody ever told him that it wasn't there."""
    X, Z, H, t = 5.0, 4.1, 2.85, .5; D = (-.7, 0, .7, 2.15); W = [(-3.9, .95, -2.5, 2.0), (1.9, .85, 3.9, 2.05)]; m.smooth = 40
    shell(m, -X, -Z, X, Z, 0, H, t, STO, LIME, [W[0], D, W[1]], [], (), [(-.5, 1.0, .5, 1.95)]); m.slab(-X + .25, -.4, -Z + .25, X - .25, .05, Z - .25, FLOOR); m.slab(-X - .3, -1.8, -Z - .3, X + .3, .0, Z + .3, DRY); window(m, 'x', W[0], -Z); window(m, 'z', (-.5, 1.0, .5, 1.95), X); frame(m, 'x', D, -Z, mat=DOOR, t=.2); m.box((-.68, 1.08, -Z + .82), (.06, 2.05, 1.26), DOOR, b=.01, d=1)
    lacing(m, X, Z, (.45, 2.42), [(.1, .8, -.8, .8)]); earthroof(m, X + .2, Z + .2, H, roller=False); m.box((0, .02, -Z - .55), (1.9, .16, .7), DRY, b=.04, seg=1, d=1)
    # the open side: a shelf under a cloth, so that people can buy bread without coming in
    m.slab(1.8, .80, -Z - .55, 4.0, .88, -Z + .45, BEAM); breads(m, 2.4, -Z - .1, .885, 6, .42, 3); breads(m, 3.35, -Z - .1, .885, 6, .42, 4)
    c0 = (1.4, 4.4); [m.box(((c0[0] + (k + .5) * .5), 2.42 - .20, -Z - .82), (.5, .03, 1.45), Mat('fabric', '#b3352b' if k % 2 else '#e9dfc8', 0, 1, 0), r=(-16, 0, 0), b=0, d=2) for k in range(6)]; [m.cyl((x, 1.0, -Z - 1.42), .035, 2.05, BEAM, 'y', 8, d=1) for x in c0]
    # the oven: brick, clay and an opinion about temperature
    m.lathe([(0, 1.62), (.7, 1.55), (1.25, 1.25), (1.5, .80), (1.52, .0)], MUD, (-2.6, .05, 2.2), 'y', 26); m.box((-2.6, .45, .82), (1.9, .9, .5), STO, b=.03, d=1); m.lathe([(.42, .0), (.36, .16), (0, .22)], BLK_, (-2.6, .98, .80), 'z', 16, r=(180, 0, 0), d=1); m.cyl((-2.6, .98, .74), .34, .02, FIRE, 'z', 18, d=2); m.pipe((-2.6, .98, .70), .46, .34, .14, STO, 'z', 18, d=1); m.cyl((-2.6, 2.9, 2.6), .30, 2.9, STO, 'y', 14, b=.03); m.box((-2.6, 4.4, 2.6), (.86, .14, .86), STO, b=.02, d=1); m.col((-2.6, .85, 2.2), (2.9, 1.7, 2.9)); m.col((-2.6, 3.4, 2.6), (.6, 2.0, .6))
    # a bench, a trough, trays and a long wooden shovel
    m.box((1.9, .82, 1.0), (2.6, .08, 1.0), PLK, b=.01, d=2); [m.box((1.9 + a, .42, 1.0 + b), (.09, .78, .09), PLK, b=0, d=1) for a in (-1.2, 1.2) for b in (-.42, .42)]; m.col((1.9, .45, 1.0), (2.6, .9, 1.0)); breads(m, 1.3, 1.0, .865, 5, .4, 5); m.lathe([(0, .10), (.16, .09), (.21, .03), (.18, 0), (0, 0)], LIME, (2.6, .86, 1.0), 'y', 16, d=1); [m.box((4.45, 1.0 + i * .5, 2.0), (.5, .04, 2.6), PLK, b=0, d=1) for i in range(3)]; [breads(m, 4.45, 1.2 + k * .55, 1.025 + i * .5, 3, .2, 10 + i * 5 + k) for i in range(3) for k in range(4)]; m.col((4.45, 1.0, 2.0), (.5, 2.0, 2.6))
    m.tube([(-.8, .10, 3.3), (-.62, 2.3, 3.62)], .018, BEAM, 6, d=1); m.box((-.60, 2.42, 3.64), (.26, .44, .02), BEAM, r=(8, 0, -5), b=0, d=1); [m.box((x, .33, 3.1), (.6, .55, .4), Mat('fabric', '#d9cdb0', 0, 1, 0), b=.12, seg=2, d=1) for x in (.6, 1.3)]; m.box((.95, .82, 3.1), (.6, .45, .4), Mat('fabric', '#d9cdb0', 0, 1, 0), b=.12, seg=2, d=1); [m.cyl((-4.3 + (i % 4) * .22, .16 + (i // 4) * .20, .2), .10, .9, BEAM, 'z', 8, d=1) for i in range(12)]
def formstick(m):
    """Form 9: here is not a mine."""
    m.box((0, .42, 0), (.025, .86, .012), PLK, b=0); m.box((0, .74, -.012), (.21, .28, .004), PAP, r=(0, 0, 4), b=0); [m.box((0, .82 - i * .035, -.0155), (.15 - .05 * (i % 2), .006, .001), BLK_, r=(0, 0, 4), b=0, d=0) for i in range(5)]; m.box((0, .855, -.0155), (.19, .022, .001), RED, r=(0, 0, 4), b=0, d=1)
def shizdoor(m):
    """The sliding door of a Shizzleflop, no longer attached."""
    m.ground = False; A = Mat('paint', '#8c7a4e', .05, 1.05, .9); m.box((0, 0, 0), (.06, 1.5, 1.7), A, b=.04); m.box((.0, .28, .30), (.075, .46, .5), GLS, b=.03, d=1); m.box((.05, -.05, -.62), (.05, .06, .22), STL, b=.01, d=1); [m.box((0, y, 0), (.08, .05, 1.74), STL, b=.01, d=1) for y in (-.74, .74)]; m.col((0, 0, 0), (.1, 1.5, 1.7))
def rack(m):
    """A television transmitter: warm, humming, and tuned to a hospital."""
    G = Mat('paint', '#7f8a86', .1, 1, .5); D = Mat('paint', '#3c4442', .1, 1, .4)
    for i, x in enumerate((-.62, .02, .66)):
        m.box((x, 1.0, 0), (.60, 2.0, .62), G, b=.015); m.box((x, 1.0, -.315), (.52, 1.86, .02), D, b=0, d=1); [m.box((x, .32 + k * .30, -.33), (.46, .22, .02), G if (k + i) % 2 else BLK_, b=.005, d=1) for k in range(6)]; [m.cyl((x - .15 + j * .1, .36 + k * .60, -.345), .016, .02, BRS if j % 2 else STL, 'z', 8, d=0) for k in range(3) for j in range(4)]; m.box((x + .12, 1.52, -.345), (.13, .10, .01), GLW, b=0, d=0)
    m.box((.02, 1.16, -.345), (.34, .10, .03), BLK_, b=.005, d=1); m.box((.02, 1.16, -.362), (.22, .025, .004), GLW, b=0, d=1); m.cyl((.66, 1.94, -.1), .04, 1.2, BLK_, 'y', 8, d=1); m.col((.02, 1.0, 0), (1.9, 2.0, .62))
def basket(m):
    m.lathe([(0, .02), (.22, .02), (.30, .24), (.33, .25), (.31, .27), (.27, .24), (.2, .05), (0, .05)], ROPE, (0, 0, 0), 'y', 18); breads(m, 0, 0, .20, 8, .16, 8); m.tube([(-.30, .24, 0), (-.2, .46, 0), (0, .53, 0), (.2, .46, 0), (.30, .24, 0)], .014, ROPE, 6, d=1); m.col((0, .15, 0), (.6, .3, .6))
def crown(m, blobs, c0, n, s0, cols, seed, core):
    """Leaves as cards on the outside of a few round shapes, lit as if the crown were one."""
    rng = np.random.default_rng(seed); LF = Mat('leaf', cols[0], 0, 1, 0); [m.ball(c, q * .76, LF.c(core), (10, 7, 5)[m.lod], sc=(1, k, 1)) for c, q, k in blobs]
    for i in range(n[m.lod]):
        c, q0, k = blobs[rng.integers(len(blobs))]; c = np.array(c); d = rng.normal(size=3); d /= np.linalg.norm(d); p = c + d * np.array([1, k, 1]) * q0 * rng.uniform(.9, 1.14); d = d * .6 + (p - np.array(c0)) / 3.0; d /= np.linalg.norm(d); s = s0[m.lod] * rng.uniform(.7, 1.25); a = rng.normal(size=3); a = a - d * a.dot(d) * .7; a /= np.linalg.norm(a); b = np.cross(d, a) + rng.normal(size=3) * .3; b /= np.linalg.norm(b); m.add([p + a * s * .5, p + b * s * .42, p - a * s * .5, p - b * s * .42], [(0, 1, 2, 3), (3, 2, 1, 0)], LF.c(cols[i % len(cols)]), smooth=180, vn=np.tile(d, (4, 1)))
def soak(m):
    """The oak of these slopes, in August: short, wide and older than the border."""
    B = Mat('bark', '#6f6456', 0, 1, 0); m.tube([(0, -.4, 0), (.12, .9, .06), (.02, 1.9, 0)], .24, B, (9, 6, 4)[m.lod], d=2); [m.tube([(.02, 1.6, 0), (math.cos(a) * .7, 2.4, math.sin(a) * .7), (math.cos(a) * 1.3, 3.1, math.sin(a) * 1.3)], .09, B, 5, d=1) for a in (.4, 2.3, 4.4)]
    crown(m, [((0, 3.7, 0), 1.75, .72), ((1.35, 3.1, .3), 1.25, .75), ((-.9, 3.2, 1.0), 1.3, .75), ((-.6, 3.0, -1.2), 1.3, .72), ((.8, 3.35, -1.0), 1.1, .8)], (0, 2.6, 0), (640, 240, 40), (.44, .74, 1.7), ('#4c6330', '#5c7238', '#6d7d3f', '#43582b'), 3, '#33441f'); m.col((0, 1.2, 0), (.5, 2.6, .5))
def spoplar(m):
    """Stands by the water in a row and whispers about it."""
    B = Mat('bark', '#8f8a7c', 0, 1, 0); m.tube([(0, -.4, 0), (.05, 3, .03), (0, 9.5, 0)], [.17, .13, .03], B, (8, 6, 4)[m.lod], d=2)
    crown(m, [((0, 2.9, 0), .85, 1.5), ((.12, 5.2, .08), 1.15, 1.7), ((-.08, 7.6, -.05), .95, 1.8), ((.03, 9.8, 0), .55, 2.1)], (0, 5.4, 0), (620, 230, 38), (.38, .64, 1.5), ('#5d7f3a', '#6f9146', '#82a055', '#4f6f33'), 5, '#3d5626'); m.col((0, 2, 0), (.4, 4, .4))
ALL = dict(soak=soak, spoplar=spoplar, goatrig=goatrig, cobra=cobra, ropebridge=ropebridge, bakehouse=bakehouse, formstick=formstick, shizdoor=shizdoor, rack7=rack, basket=basket, bust7=bust, typer7=typer)
PACKS = {'goatpass': ['soak', 'spoplar', 'goatrig', 'ropebridge', 'bakehouse', 'formstick', 'shizdoor', 'rack7', 'basket', 'bust7', 'typer7'], 'gunship': ['cobra']}
