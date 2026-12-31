"""The southern marshes: reeds, houses made of reeds, buffalo that have seen all of this before, and a road with four thousand people on it."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from kit import *
import soldiers as so
from vehicles import STL, GRIL, BLK, GLS
from buildings import wx, wz
REED = Mat('burlap', '#b89a5e', 0, 1, .5); REED2 = Mat('burlap', '#9c7f48', 0, 1, .7); REED3 = Mat('burlap', '#cdb277', 0, 1, .3); MAT_ = Mat('burlap', '#c4a566', 0, 1, .4); DARK = Mat('flat', '#1c1610', 0, 1, 0); TYRE = Mat('polymer', '#23221f', 0, 1.2, .2); PLK = Mat('planks', '#7c6a50', 0, 1.1, .5); TAR = Mat('planks', '#2b2723', 0, 1.0, .6)
CON = Mat('concworn', None, 0, 1.05, .9); CON2 = Mat('concrete', '#8d8a82', 0, 1.1, 1.1); RUST = Mat('rust', None, .3, 1.1, .4); RAIL = Mat('paint', '#7f8a86', .3, .9, 1.0); ROPE = Mat('fabric', '#a08a60', 0, 1, .1)
CLOTH = [Mat('fabric', c, 0, 1, .1) for c in ('#8a3a32', '#3f5870', '#b08a42', '#6a6f4a', '#7a5470', '#a89c84', '#4d6a68')]

# ---------------------------------------------------------------- what grows
def blades(m, spots, h, n, w, cols, plume, lean=.16, seed=1):
    """Reeds: a stem that is only a line, long leaves that hang to one side, and a plume that the wind made up its mind about."""
    rng = np.random.default_rng(seed); G = [Mat('leaf', c, 0, 1, 0, trans=1) for c in cols]; P = Mat('leaf', plume, 0, 1, 0, trans=1); parts = [([], []) for _ in G]; PV = []; PF = []; pk = min(1, h / 2.7) if h > .6 else 0
    def quad(V, F, pts): b = len(V); V.extend(pts); k = tuple(range(b, b + len(pts))); F.append(k); F.append(k[::-1])
    for i in range(n[m.lod]):
        x, z, r = spots[int(rng.integers(len(spots)))]; a = rng.uniform(0, 6.283); q = r * math.sqrt(rng.uniform(0, 1)); p = np.array([x + math.cos(a) * q, -.5, z + math.sin(a) * q]); H = h * rng.uniform(.72, 1.12) + .5; ww = w[m.lod] * rng.uniform(.75, 1.3); b = rng.uniform(0, 6.283); s = np.array([math.cos(b), 0, math.sin(b)]) * ww; l = np.array([.9 + rng.normal() * .5, 0, .35 + rng.normal() * .5]) * lean * H; c = p + np.array([l[0] * .35, H * .55, l[2] * .35]); t = p + np.array([l[0], H, l[2]]); V, F = parts[i % len(G)]
        if m.lod: quad(V, F, [p - s * .8, p + s * .8, t])  # farther away a reed is one triangle, and there are fewer of them
        else: quad(V, F, [p - s * .5, p + s * .5, c + s * .55, c - s * .55]); quad(V, F, [c - s * .55, c + s * .55, t + s * .12, t - s * .12])
        if m.lod == 0:
            for k in range(2): e = rng.uniform(0, 6.283); y = rng.uniform(.4, .85); o = p + (t - p) * y; d = np.array([math.cos(e), .35, math.sin(e)]) * H * .20; u = np.array([-math.sin(e), 0, math.cos(e)]) * .035; quad(V, F, [o - u, o + u, o + d + u * .4 - [0, H * .02, 0], o + d - u * .4 - [0, H * .02, 0]])
        if not pk: continue
        if i % 3 == 0 and m.lod == 2: g = s / ww * .11 * pk; quad(PV, PF, [t - g + [0, -.1 * pk, 0], t + g + [0, -.1 * pk, 0], t + [l[0] * .05, .38 * pk, 0]])
        elif i % 3 == 0: d = np.array([l[0], -.12 * H, l[2]]) / H * .9; g = s / ww * (.055, .08, .17)[m.lod] * pk; d = d * pk; quad(PV, PF, [t - g * .4, t + g * .4, t + np.array([0, .24 * pk, 0]) + g + d * .3, t + np.array([0, .44 * pk, 0]) + d * .5, t + np.array([0, .24 * pk, 0]) - g + d * .3])
    for (V, F), g in zip(parts, G):
        if V: m.add(V, F, g, smooth=5)
    if PV: m.add(PV, PF, P, smooth=5)
GREEN = ('#6f7a3c', '#8a8a48', '#a3955a', '#5d6b36'); DRY = ('#a08c52', '#b59d62', '#8c7a48', '#767a44')
def reeds(m): blades(m, [(0, 0, 1.7), (1.6, .8, 1.3), (-1.5, .9, 1.4), (.3, -1.7, 1.3)], 3.3, (230, 74, 20), (.05, .13, .40), GREEN, '#c9b48c', seed=3); m.cols = []
def reeds_d(m): blades(m, [(0, 0, 1.5), (1.4, -.9, 1.2), (-1.3, 1.1, 1.2)], 2.9, (190, 60, 17), (.05, .13, .38), DRY, '#d8c7a2', .24, seed=5); m.cols = []
def reedbank(m):
    """Twelve meters of it in a row, for the edge of the water."""
    blades(m, [(x, .5 * math.sin(x * 2.1), 1.25) for x in np.linspace(-5.4, 5.4, 9)], 3.5, (460, 150, 42), (.05, .14, .42), GREEN, '#c9b48c', seed=8); m.cols = []
def reeds_s(m): blades(m, [(0, 0, .9), (.8, .5, .6)], 1.35, (90, 30, 9), (.035, .10, .24), GREEN, '#b8a67c', .3, seed=9); m.cols = []
def stubble(m): blades(m, [(0, 0, 1.6)], .42, (70, 24, 7), (.05, .12, .26), DRY, '#a89668', .1, seed=11); m.cols = []

# ---------------------------------------------------------------- what is built out of it
def vault(n, W, H, k=.62):
    """The curve of a bundle of reeds that was bent while it was still willing."""
    r = []
    for i in range(n + 1):
        a = math.pi * i / n; c, s = math.cos(a), math.sin(a); r.append((W * math.copysign(abs(c) ** k, c), H * s ** .82))
    return r
def reedhall(m, W, H, L, arches, front=True, name='mudhif'):
    n = (22, 14, 8)[m.lod]; P = vault(n, W, H); V = []; F = []; nz = arches - 1 if m.lod < 2 else 2; zs = np.linspace(-L / 2, L / 2, nz + 1); m.smooth = 60
    for z in zs: V += [(x, y, z) for x, y in P]
    for j in range(nz):
        for i in range(n): a = j * (n + 1) + i; F.append((a, a + 1, a + n + 2, a + n + 1))
    m.add(V, F, MAT_, smooth=60); m.add([(x * .975, y * .975, z) for x, y, z in V], [f[::-1] for f in F], REED2, smooth=60)
    for z in np.linspace(-L / 2, L / 2, arches): m.tube([(x * 1.03, y * 1.02 - .05, z) for x, y in P], [.24 - .12 * math.sin(math.pi * i / n) for i in range(n + 1)], REED, (10, 7, 4)[m.lod], d=2)
    if m.lod < 2:
        for y in np.linspace(.35, .97, 6):
            for s in (-1, 1): q = next((p for p in P if p[1] / H >= y), P[n // 2]); m.tube([(-s * abs(q[0]) * 1.0, q[1], -L / 2), (-s * abs(q[0]) * 1.0, q[1], L / 2)], .05, REED3, 5, d=1)
    for e, z in enumerate((-L / 2, L / 2)):
        s = -1 if z < 0 else 1; dw, dh = (.62, 1.75) if front and s < 0 else (0, 0)
        def wall(m2, off, mat, flip):
            VV = []; FF = []
            for i in range(n):
                (x0, y0), (x1, y1) = P[i], P[i + 1]
                lo0 = dh if abs(x0) <= dw + .001 or abs(x1) <= dw + .001 else 0; b = len(VV); VV += [(x0 * .98, min(lo0, y0), z + off), (x1 * .98, min(lo0, y1), z + off), (x1 * .98, y1 * .98, z + off), (x0 * .98, y0 * .98, z + off)]; f = (b, b + 1, b + 2, b + 3); FF.append(f if (s > 0) == flip else f[::-1])
            m2.add(VV, FF, mat, smooth=5)
        wall(m, s * -.04, MAT_, False); wall(m, s * -.10, REED2, True)
        if m.lod < 2:
            # the lattice above the door, which is a family's handwriting
            for k in range(9):
                y = H * (.30 + k * .072); x = W * .92 * math.sqrt(max(0, 1 - (y / H) ** 2.2))
                if x > .2: m.box((0, y, z + s * .03), (2 * x, .05, .07), REED3, b=0, d=1)
            for k in range(-7, 8):
                x = k * W / 8.6; y1 = H * .95 * (max(0, 1 - (abs(x) / W) ** 2)) ** .5
                if y1 > H * .32: m.box((x, (H * .30 + y1) / 2, z + s * .05), (.05, y1 - H * .30, .05), REED3, b=0, d=1)
        for x in ((-W * .55, W * .55, -W * .92, W * .92) if front and s < 0 else (-W * .92, W * .92)): h = H * (1.22 if abs(x) < W * .6 else .8); m.tube([(x, -.2, z + s * .28), (x * .985, h * .6, z + s * .26), (x * .96, h, z + s * .22)], [.30, .25, .12], REED, (10, 7, 4)[m.lod], d=2); [m.cyl((x * (1 - .02 * q), h * q, z + s * .26), .31 - .12 * q, .07, ROPE, 'y', 10, d=0) for q in (.2, .4, .6, .8)]
        if front and s < 0: m.box((0, dh / 2, z + .1), (dw * 2, dh, .02), DARK, b=0, d=2) if m.lod == 2 else None; [m.tube([(x, 0, z - .08), (x, dh, z - .08)], .08, REED, 6, d=1) for x in (-dw, dw)]; m.tube([(-dw, dh, z - .08), (dw, dh, z - .08)], .08, REED, 6, d=1)
    for s in (-1, 1): m.col((s * W * .93, H * .30, 0), (.3, H * .62, L)); m.col((s * W * .72, H * .74, 0), (.3, H * .5, L), (0, 0, s * 38))
    m.col((0, H * .97, 0), (W * 1.1, .2, L)); m.col((0, H * .45, L / 2), (W * 1.9, H * .9, .2)); [m.col((s * (W * .5 + .35), H * .45, -L / 2), (W - .62, H * .9, .2)) for s in ((-1, 1) if front else ())]; m.sock('door', (0, 0, -L / 2 - .4)); m.sock('hearth', (0, 0, 0))
def mudhif(m):
    """A guest house. Nobody owns it, and everybody is one."""
    reedhall(m, 3.3, 4.4, 17, 9)
def reedhut(m): reedhall(m, 1.9, 2.5, 6.4, 5)
def reedpile(m):
    rng = np.random.default_rng(4); m.smooth = 40
    for i in range((16, 9, 5)[m.lod]): y = .14 + (i // 6) * .24; x = ((i % 6) - 2.5) * .30 + rng.uniform(-.05, .05); a = rng.uniform(-6, 6); m.cyl((x, y, 0), .15, rng.uniform(3.2, 4.0), [REED, REED2, REED3][i % 3], 'z', (9, 6, 5)[m.lod], r=(0, a, 0), d=2)
    m.col((0, .4, 0), (1.8, .8, 3.4))
def mashoof(m):
    """A canoe that has been the same shape for five thousand years, because it's right."""
    L = 7.4; N = (18, 12, 7)[m.lod]; V = []; F = []; m.ground = False; m.smooth = 50
    def sec(t): f = abs(2 * t - 1); w = .52 * (1 - f ** 2.6); up = .95 * f ** 4 * (1.25 if t < .5 else .8); return max(.02, w), up
    for i in range(N + 1):
        t = i / N; w, up = sec(t); z = -L / 2 + L * t; V += [(-w, .30 + up, z), (-w * .82, .02 + up * .9, z), (0, -.10 + up * .82, z), (w * .82, .02 + up * .9, z), (w, .30 + up, z)]
    for i in range(N):
        for j in range(4): a = i * 5 + j; F.append((a, a + 1, a + 6, a + 5))
    m.add(V, F, TAR, smooth=50); m.add([(x * .92, y + .035, z) for x, y, z in V], [f[::-1] for f in F], PLK, smooth=50)
    for s in (0, 4): m.tube([V[i * 5 + s] for i in range(N + 1)], .035, PLK, (6, 4, 3)[m.lod], d=2)
    [m.box((0, .24, z), (.92 - abs(z) * .1, .04, .2), PLK, b=.01, seg=1, d=1) for z in (-1.6, 0, 1.6)]; m.col((0, .1, 0), (1.0, .5, 6.2)); m.sock('seat', (0, .3, 0))
def bpile(m, seed=2, n=9):
    """What people take: bedding, first of all."""
    rng = np.random.default_rng(seed); m.smooth = 40
    for i in range(n): r = .30 * (1 - .3 * (i / n)); a = i * 2.4; y = .24 + .32 * (i // 4); q = .46 - .1 * (i // 4); m.ball((math.cos(a) * q, y, math.sin(a) * q * 1.3), r, CLOTH[int(rng.integers(len(CLOTH)))], (14, 9, 6)[m.lod], sc=(1.25, .72, 1.1), d=2)
    m.box((.1, .95, 0), (.95, .16, 1.2), CLOTH[5], b=.06, r=(6, 12, 4), d=1); m.tube([(-.6, .1, .2), (-.3, .95, .1), (.4, 1.02, .1), (.62, .1, .2)], .015, ROPE, 4, d=0); m.cyl((.45, 1.12, -.2), .13, .24, STL, 'y', 12, d=1); m.col((0, .5, 0), (1.2, 1.0, 1.4))
def handcart(m):
    m.box((0, .62, .1), (1.15, .07, 1.9), PLK, b=.01, seg=1); [m.box((s * .56, .78, .1), (.05, .26, 1.9), PLK, b=.01, seg=1) for s in (-1, 1)]; m.box((0, .78, 1.03), (1.15, .26, .05), PLK, b=.01, seg=1)
    for s in (-1, 1):
        m.pipe((s * .70, .44, .25), .44, .385, .07, TYRE, 'x', (22, 14, 8)[m.lod]); m.cyl((s * .70, .44, .25), .06, .12, STL, 'x', 8, d=1); [m.box((s * .70, .44, .25), (.03, .80, .035), STL, r=(k * 45, 0, 0), b=0, d=1) for k in range(4)]; m.tube([(s * .5, .6, -.6), (s * .42, .92, -1.7)], .03, PLK, 6, d=2)
    m.tube([(-.42, .92, -1.7), (.42, .92, -1.7)], .03, PLK, 6, d=2)
    with m.at(0, .62, .1): bpile(m, 6, 10)
    m.cols = []; m.col((0, .8, .1), (1.4, 1.5, 2.0))
def crutch(m):
    """Somebody made it out of a rifle rest, a mop, and the sleeve of a uniform."""
    m.cyl((0, .66, 0), .017, 1.28, PLK, 'y', (10, 6, 4)[m.lod], b=.003); m.box((0, 1.31, 0), (.05, .05, .24), PLK, b=.015, seg=1); m.cyl((0, 1.335, 0), .034, .22, Mat('fabric', '#7a7450', 0, .95, .8), 'z', (10, 6, 4)[m.lod], b=.01); m.cyl((0, .02, 0), .024, .04, BLK, 'y', 8, d=1); m.cyl((0, .92, .05), .013, .13, PLK, 'z', 6, d=1)
    m.cols = []
def logbook(m):
    """Rima's book, open. It is a school exercise book, and it balances."""
    PG = Mat('flat', '#e6dcc0', 0, .95, 0); INK = Mat('flat', '#39405a', 0, .9, 0); CV = Mat('fabric', '#39583f', 0, .9, .2)
    for q in (-1, 1): m.box((q * .086, .005, 0), (.168, .008, .238), CV, b=.002, r=(0, 0, q * 7)); m.box((q * .084, .014, 0), (.160, .010, .228), PG, b=.002, r=(0, 0, q * 7))
    if m.lod < 2:
        for q in (-1, 1): [m.box((q * .082, .0205 + abs(q) * .0, -.095 + i * .017), (.13 * (.55 + .45 * abs(math.sin(i * 2.3 + q))), .0012, .0022), INK, b=0, r=(0, 0, q * 7)) for i in range(12)]
    m.cyl((.10, .034, .05), .0035, .15, Mat('paint', '#c98a2a', 0, .8, .1), 'x', 6, d=1); m.cols = []
def stopline(m):
    """The line at a checkpoint that is not there any more."""
    W = Mat('flat', '#cfccc0', 0, .95, 0); rng = np.random.default_rng(4); x = -2.05
    while x < 2.0: w = rng.uniform(.25, .7); d = rng.uniform(.30, .44); m.box((x + w / 2, 0, rng.uniform(-.03, .03)), (w - rng.uniform(.01, .06), .012, d), W, b=0); x += w
    m.cols = []
def wheel(m, x, y, z, r, w, hub='#a8321f'):
    m.cyl((x, y, z), r, w, TYRE, 'x', (22, 14, 8)[m.lod], b=.05); m.cyl((x, y, z), r * .56, w + .03, Mat('paint', hub, .1, .9, .9), 'x', (16, 10, 6)[m.lod], b=.01); m.cyl((x, y, z), r * .16, w + .1, STL, 'x', 8, d=1)
    if m.lod == 0: [m.box((x + s * w * .27, y + math.sin(a) * r, z + math.cos(a) * r), (w * .5, .05, .07), TYRE, r=(-math.degrees(a), s * 24, 0), b=0) for i in range(18) for s, a in ((-1, i * .349), (1, i * .349 + .17))]
def tractor(m):
    """It was a gift from a country that no longer exists. It starts every time."""
    B = Mat('paint', '#a83a24', .1, .95, .9, tint=1); m.box((0, 1.12, -.75), (.66, .62, 1.7), B, b=.08); m.box((0, 1.05, -1.64), (.56, .56, .08), GRIL, b=.02, d=1); m.box((0, .78, .1), (.5, .5, 2.6), STL, b=.05); [m.cyl((s * .24, 1.10, -1.70), .075, .06, Mat('flat', '#e8e2c8', 0, .3, 0), 'z', 10, d=1) for s in (-1, 1)]; m.cyl((.18, 1.72, -.9), .035, .85, RUST, 'y', 8, d=2)
    for s in (-1, 1): wheel(m, s * .78, .74, .62, .74, .36); wheel(m, s * .66, .42, -1.32, .42, .2); m.lathe([(.86, -.2), (.88, 0), (.86, .2)], B, (s * .78, .74, .62), 'x', (18, 12, 6)[m.lod], arc=150, r=(-15 if s > 0 else -15, 0, 0), d=2)
    m.box((0, 1.22, .72), (.5, .10, .46), BLK, b=.04, d=1); m.box((0, 1.46, .96), (.5, .40, .08), BLK, b=.04, d=1); m.tube([(0, 1.25, .02), (0, 1.62, .22)], .025, STL, 6, d=1); m.pipe((0, 1.63, .23), .20, .175, .03, BLK, 'y', 14, r=(28, 0, 0), d=1); m.sock('seat', (0, 1.22, .70)); m.sock('hitch', (0, .6, 1.5)); m.col((0, .95, -.3), (1.7, 1.5, 3.0))
def trailer(m):
    m.box((0, 1.0, .3), (2.2, .12, 4.6), PLK, b=.02, seg=1); [m.box((s * 1.08, 1.32, .3), (.06, .5, 4.6), PLK, b=.01, seg=1) for s in (-1, 1)]; m.box((0, 1.32, 2.58), (2.2, .5, .06), PLK, b=.01, seg=1); m.box((0, .86, .3), (.9, .16, 4.4), RUST, b=.02, d=1); [wheel(m, s * 1.02, .46, 1.1, .46, .24, '#6a6a60') for s in (-1, 1)]; m.tube([(-.4, .88, -1.9), (0, .62, -3.2), (.4, .88, -1.9)], .05, RUST, 6, d=2)
    for i, (x, z, k) in enumerate(((-.45, 1.7, 3), (.5, 1.4, 5), (-.4, .2, 7))):
        with m.at(x, 1.05, z): bpile(m, k, 8)
    m.box((.45, 1.42, -.1), (.8, .7, .6), CLOTH[1], b=.04, d=1); m.cols = []; m.col((0, 1.2, .3), (2.2, 1.4, 4.6)); m.sock('seat_a', (-.55, 1.06, -1.1)); m.sock('seat_b', (.55, 1.06, -1.5)); m.sock('seat_c', (.2, 1.06, -.95))

# ---------------------------------------------------------------- the ones who were here first
def buffalobody(m, wet):
    cap, ell, smin = so.cap, so.ell, so.smin; K = Mat('fabric', '#2f2a28', 0, .72, 0, uv=.5); H = Mat('flat', '#4a443c', 0, .55, 0); Y = 1.02; m.ground = not wet
    def f(P):
        d = ell(P, (0, Y, .10), (.40, .42, .86)); d = smin(d, ell(P, (0, Y + .10, -.55), (.32, .38, .40)), .14); d = smin(d, ell(P, (0, Y + .04, .70), (.35, .37, .34)), .12); d = smin(d, cap(P, (0, Y + .12, -.80), (0, Y + .10, -1.22), .26, .17), .12); d = smin(d, cap(P, (0, Y + .12, -1.24), (0, Y - .14, -1.62), .155, .10), .06); d = smin(d, ell(P, (0, Y - .17, -1.67), (.11, .085, .07)), .03)
        for s in (-1, 1):
            d = smin(d, cap(P, (s * .17, Y + .14, -1.16), (s * .36, Y + .08, -1.10), .05, .02), .04); d = smin(d, cap(P, (s * .20, Y - .22, -.56), (s * .19, .10, -.58), .125, .062), .06); d = smin(d, cap(P, (s * .20, Y - .18, .74), (s * .19, .10, .80), .15, .064), .08); d = smin(d, ell(P, (s * .19, .055, -.61), (.075, .06, .095)), .02); d = smin(d, ell(P, (s * .19, .055, .77), (.075, .06, .095)), .02)
        d = smin(d, cap(P, (0, Y + .2, .98), (0, Y - .5, 1.06), .03, .035), .04)
        return d + .012 * so.n3(P * np.array([9, 9, 9.])) + .004 * so.n3(P * 30)
    V, F, N = so.mesh(f, (-.62, .28 if wet else -.02, -1.82), (.62, 1.62, 1.18), (.026, .036, .05)[m.lod], (3600, 1200, 340)[m.lod]); m.add(V, F, K, smooth=180, vn=N)
    for s in (-1, 1): m.tube([(s * .10, Y + .24, -1.16), (s * .34, Y + .30, -1.06), (s * .50, Y + .32, -.84), (s * .50, Y + .40, -.62)], [.058, .052, .036, .012], H, (8, 6, 4)[m.lod], d=2); m.ball((s * .125, Y + .09, -1.36), .022, BLK, 8, d=0)
    m.col((0, 1.0, .05), (.75, .8, 2.0)); m.col((0, 1.0, -1.3), (.35, .5, .7))
def buffalo(m): buffalobody(m, False)
def buffalo_w(m):
    with m.at(0, -1.02, 0): buffalobody(m, True)
    m.cols = []

# ---------------------------------------------------------------- the road
def mspan(m):
    """Twelve meters of a small bridge. The deck is at y = 0. There are three of these in every bridge and three bridges on the road."""
    W = 9.0; L = 12.0; m.ground = False; m.slab(-W / 2 + .58, -.42, -L / 2, W / 2 - .58, 0, L / 2, Mat('asphalt', '#8d8b86', 0, 1, .4), cell=3); [m.box((x, -.85, 0), (.45, .8, L), CON, b=.03, seg=1) for x in (-3.4, -1.15, 1.15, 3.4)]
    for s in (-1, 1):
        m.box((s * (W / 2 - .28), .12, 0), (.56, .28, L), CON2, b=.04, seg=1); m.box((s * (W / 2 - .06), -.30, 0), (.14, .7, L), CON2, b=.02, seg=1)
        for z in np.linspace(-L / 2 + .9, L / 2 - .9, 6): m.box((s * (W / 2 - .16), .66, z), (.14, .84, .14), CON2, b=.015, seg=1, d=2)
        for y in (.62, 1.0): m.tube([(s * (W / 2 - .16), y, -L / 2), (s * (W / 2 - .16), y, L / 2)], .045, RAIL, (8, 5, 4)[m.lod], d=2)
        m.col((s * (W / 2 - .2), .5, 0), (.3, 1.1, L))
    m.col((0, -.55, 0), (W, 1.1, L))
def mspanb(m):
    """The same twelve meters, afterwards."""
    rng = np.random.default_rng(12); m.ground = False
    with m.at(0, 0, 0, 13, 0, 5):
        W = 9.0
        for i, (z0, z1) in enumerate(((-6, -1.6), (-.6, 3.0))):
            with m.at(0, -.8 * i, 0, -20 * i, 0, 7 * i): m.box((0, -.21, (z0 + z1) / 2), (W, .42, z1 - z0), Mat('asphalt', '#8d8b86', 0, 1, .6), b=.05, seg=1); [m.box((x, -.8, (z0 + z1) / 2), (.45, .8, z1 - z0 - .4), CON, b=.06, seg=1) for x in (-3.4, -1.15, 1.15, 3.4)]; [m.box((s * 4.2, .12, (z0 + z1) / 2), (.56, .28, z1 - z0), CON2, b=.05, seg=1) for s in (-1, 1)]; [m.tube([(s * 4.34, .3, z0 + .3), (s * 4.34 + s * .2, .95, z0 + .6), (s * 4.5, 1.0, z1 - .4)], .045, RAIL, 5, d=1) for s in (-1, 1)]
        for i in range((26, 14, 6)[m.lod]): x = rng.uniform(-4, 4); m.tube([(x, -.3, -1.7), (x + rng.normal() * .2, -.4 + rng.normal() * .25, -1.0 + rng.uniform(0, .6))], .018, RUST, 4, d=1)
    [m.box((rng.uniform(-4.5, 4.5), -1.6 + rng.uniform(0, .5), rng.uniform(-6, 6)), tuple(rng.uniform(.4, 1.5, 3) * [1, .5, 1]), [CON, CON2][i % 2], r=tuple(rng.uniform(-35, 35, 3)), b=.05, seg=1, d=1) for i in range(12)]; m.col((0, -.9, 0), (9, 1.4, 11), (10, 0, 5))
def mpier(m):
    m.ground = False; m.box((0, -1.62, 0), (8.6, .6, 1.2), CON, b=.05, seg=1); [m.cyl((x, -4.6, 0), .48, 5.6, CON, 'y', (18, 12, 8)[m.lod], b=.02) for x in (-3.1, 0, 3.1)]; [m.box((x, -3.2, 0), (2.4, .3, .5), CON2, b=.03, seg=1, d=1) for x in (-1.55, 1.55)]; m.col((0, -3.4, 0), (8.6, 4.2, 1.1))
def mabut(m):
    """Where the bridge meets the bank. The deck side is -Z."""
    m.ground = False; m.slab(-5.4, -4.2, 0, 5.4, -.44, 2.4, CON, cell=2.4); m.box((0, -.23, 2.9), (9.0, .46, 5.8), Mat('asphalt', '#8d8b86', 0, 1, .4), b=0); [m.box((s * 4.9, .16, 1.0), (.85, 1.1, 2.8), CON2, b=.05, seg=1) for s in (-1, 1)]; [m.prism([(0, -4.2), (4.6, -4.2), (0, .1)], .5, CON, (s * 5.2, 0, 1.6), b=.03, seg=1) for s in (-1, 1)]; m.col((0, -2.2, 1.2), (10.8, 4.4, 2.4)); m.col((0, -.3, 2.9), (9.0, .6, 5.8)); [m.col((s * 4.9, .2, 1.0), (.85, 1.2, 2.8)) for s in (-1, 1)]
def shell(m):
    """One of nineteen."""
    BR = Mat('steel', '#b08a3e', 1, .35, .5); m.smooth = 40; m.lathe([(.0, 0), (.066, 0), (.066, .03), (.0615, .05), (.0615, .40), (.058, .43)], BR, seg=(20, 12, 8)[m.lod]); m.lathe([(.058, .43), (.061, .46), (.061, .74), (.050, .86), (.026, .97), (0, 1.02)], Mat('paint', '#5b6048', .1, .9, .6), seg=(20, 12, 8)[m.lod]); m.pipe((0, .56, 0), .0625, .055, .025, Mat('paint', '#d9b13a', .1, .9, .3), 'y', 16, d=1); m.cols = []
def pumpstation(m):
    """It used to decide how high the marsh was."""
    P = Mat('plasterworn', '#c9bda0', 0, 1, .8); m.slab(-5, 0, -3.4, 5, 4.4, 3.4, [P, P], cell=2.2, holes=[]) if False else None
    m.box((0, 2.2, 0), (10, 4.4, 6.8), P, b=.03, seg=1); m.box((0, 4.5, 0), (10.7, .24, 7.5), CON2, b=.04, seg=1); m.box((0, .25, 0), (10.4, .5, 7.2), CON, b=.04, seg=1); [m.box((x, 2.7, -3.42), (1.3, 1.5, .1), Mat('flat', '#26323a', .4, .15, 0), b=.01, seg=1) for x in (-3.4, 3.4)]; m.box((0, 1.35, -3.43), (1.5, 2.3, .1), Mat('planks', '#2f6c80', 0, 1, .6), b=.02, seg=1); [m.box((x, 3.55, -3.5), (1.6, .14, .3), CON2, b=.02, seg=1, d=1) for x in (-3.4, 3.4)]
    for x in (-3, 0, 3): m.tube([(x, 1.0, 3.2), (x, 1.0, 4.4), (x, .2, 5.4), (x, -2.4, 6.6)], .36, Mat('paint', '#5d7f86', .3, .95, 1.2), (14, 9, 6)[m.lod], d=2); m.pipe((x, 1.0, 4.0), .5, .36, .1, RUST, 'z', 14, d=1)
    m.box((0, -.2, 5.2), (10.4, .3, 3.0), CON, b=.04, seg=1); m.col((0, 2.3, 0), (10.4, 4.6, 7.0)); m.col((0, .3, 5), (8, 1.6, 2.6))
def watertank(m):
    S = Mat('paint', '#8fa0a0', .3, .95, 1.1); [m.tube([(sx * 1.9, 0, sz * 1.9), (sx * 1.35, 9.4, sz * 1.35)], .12, RUST, (8, 6, 4)[m.lod], d=2) for sx in (-1, 1) for sz in (-1, 1)]
    for y in (3.2, 6.4):
        w = 1.9 - .055 * y; [m.tube([(-w, y, s * w), (w, y, s * w)], .05, RUST, 5, d=1) for s in (-1, 1)]; [m.tube([(s * w, y, -w), (s * w, y, w)], .05, RUST, 5, d=1) for s in (-1, 1)]; [m.tube([(-w, y, s * w), (w, y - 3.1, s * w)], .025, RUST, 4, d=0) for s in (-1, 1)]
    m.smooth = 40; m.lathe([(0, 9.3), (1.9, 9.4), (2.05, 9.6), (2.05, 11.9), (1.9, 12.1), (0, 12.7)], S, seg=(26, 16, 9)[m.lod]); m.cyl((0, 4.7, 0), .14, 9.4, RUST, 'y', 8, d=1); m.col((0, 10.9, 0), (4, 3.2, 4)); [m.col((sx * 1.7, 4, sz * 1.7), (.3, 8, .3)) for sx in (-1, 1) for sz in (-1, 1)]
def kmstone(m): m.box((0, .45, 0), (.42, .9, .22), CON2, b=.08, seg=2); m.box((0, .74, 0), (.43, .22, .23), Mat('paint', '#a01c1c', 0, .9, .8), b=.07, seg=2, d=1); m.col((0, .45, 0), (.45, .9, .25))
def carpet19(m): m.box((0, .012, 0), (4.6, .024, 1.7), Mat('fabric', '#8a2f2a', 0, 1, .2), b=0); m.box((0, .018, 0), (4.1, .024, 1.25), Mat('fabric', '#2d3f56', 0, 1, .2), b=0, d=1); [m.box((x, .024, 0), (.42, .024, .42), Mat('fabric', '#c9a25a', 0, 1, .2), b=0, r=(0, 45, 0), d=1) for x in (-1.4, -.7, 0, .7, 1.4)]; m.cols = []
ALL = dict(reeds=reeds, reeds_d=reeds_d, reedbank=reedbank, reeds_s=reeds_s, stubble=stubble, mudhif=mudhif, reedhut=reedhut, reedpile=reedpile, mashoof=mashoof, bpile=bpile, handcart=handcart, tractor=tractor, trailer=trailer, buffalo=buffalo, buffalo_w=buffalo_w, mspan=mspan, mspanb=mspanb, mpier=mpier, mabut=mabut, shell125=shell, pumpstation=pumpstation, watertank=watertank, kmstone=kmstone, carpet19=carpet19, crutch=crutch, logbook=logbook, stopline=stopline)
PACKS = {'marsh': list(ALL)}
