"""Helicopters, boats and ships. Forward is -Z; ships have y = 0 at the waterline."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from vehicles import *
from kit import *
NSH = Mat('paint', '#33372f', .05, 1.05, .5, tint=1); OLV = Mat('paint', '#4d5340', .05, 1.05, .6, tint=1); INT = Mat('fabric', '#3c3f3a', 0, 1.1, .2); SEAT = Mat('fabric', '#6b5a3c', 0, 1.1, .2); GRY = Mat('paint', '#8b9599', .05, .95, .7, tint=1); DGR = Mat('paint', '#5f686c', .05, 1.05, .8); DECK = Mat('steel', '#4c5355', .2, 1.25, .9); RHUL = Mat('paint', '#7c7f74', .05, 1.05, 1.1, tint=1); HRED = Mat('paint', '#6d2a22', .05, 1.1, 1.2); RUB = Mat('polymer', '#3b4144', 0, 1.1, .2); SCR = Mat('flat', '#7fe0a0', 0, .4, 0, emis=1); YEL = Mat('paint', '#d9a92e', .05, 1, .9)
def rotor(m, name, c, n, R, w, mat=BLK, tw=.13):
    m.node(name, c); m.cyl(c, .24, .26, STL, 'y', 14); m.cyl((c[0], c[1] - .22, c[2]), .12, .3, STL, 'y', 12, d=1)
    for i in range(n):
        m.box((c[0] + math.sin(math.radians(i * 360 / n)) * .5, c[1], c[2] + math.cos(math.radians(i * 360 / n)) * .5), (.16, .10, .8), STL, r=(0, i * 360 / n, 0), b=.02, d=1)
        m.prism([(.7, -w * .42), (R * .94, -w * .5), (R, -w * .2), (R, w * .45), (.7, w * .42)], .035, mat, (c[0], c[1] + .02, c[2]), axis='y', r=(0, i * 360 / n - 90, 0), b=0)
    m.use('root')
def littlebird(m):
    """An egg with a rotor, two benches and more weapons than doors."""
    A = NSH; m.smooth = 44; m.ground = False; cy = 1.22
    # the hull behind the seats, and the bubble in front of them
    m.lathe([(.80, -.52), (.83, -.1), (.80, .45), (.62, .95), (.34, 1.35), (.20, 1.7)], A, (0, cy, 0), 'z', 30); m.lathe([(0, -1.78), (.22, -1.74), (.46, -1.56), (.64, -1.26), (.75, -.9), (.80, -.52)], GLS, (0, cy, 0), 'z', 30)
    m.lathe([(.20, 1.6), (.17, 3.0), (.11, 5.1), (0, 5.2)], A, (0, cy + .22, 0), 'z', 18); m.prism([(-.6, 1.86), (-.45, 2.28), (.75, 2.30), (1.5, 1.72), (.9, 1.5)], .52, A, axis='x', b=.10, seg=3); m.cyl((0, 2.36, .05), .10, .3, STL, 'y', 12); m.box((0, 1.98, -.55), (.34, .18, .05), GRIL, b=.02, d=1)
    for sx in both(m):
        # posts, visible from the seats as well
        m.tube([(.62, 1.56, -.62), (.50, 1.42, -1.12), (.30, 1.12, -1.60)], .022, A, 8, d=1); m.tube([(.0, 1.98, -.72), (.0, 1.72, -1.30), (.0, 1.22, -1.74)], .018, A, 8, d=1); m.box((.815, 1.20, -.46), (.05, 1.05, .07), A, b=.02, d=1); m.box((.80, 1.75, -.10), (.08, .08, .8), A, b=.02, d=1)
        m.box((.80, 1.18, -.02), (.05, .92, .80), GRIL, b=.02, d=1); m.box((.36, .98, -.34), (.46, .10, .46), SEAT, b=.03, d=1); m.box((.36, 1.30, -.12), (.44, .62, .08), SEAT, r=(-8, 0, 0), b=.03, d=1)
        # skids and benches
        m.tube([(1.02, .52, -1.55), (1.05, .22, -1.40), (1.05, .10, -1.15), (1.05, .10, 1.05), (1.05, .16, 1.22)], .045, STL, 10); [m.tube([(1.05, .10, z), (.86, .52, z), (.48, .56, z)], .035, STL, 8, d=1) for z in (-.8, .62)]
        m.box((.98, .72, .05), (.42, .06, 1.75), BLK, b=.02, d=1); [m.box((.86, .62, z), (.3, .05, .05), STL, r=(0, 0, 18), b=0, d=1) for z in (-.6, .6)]
        # minigun and rocket pod
        m.box((1.30, .86, .10), (.9, .07, .22), A, b=.02, d=1); m.cyl((1.62, .72, .15), .19, 1.35, OLV, 'z', 20, b=.02); m.cyl((1.62, .72, -.53), .165, .02, GRIL, 'z', 18, d=1); [m.cyl((1.62 + math.cos(a) * .10, .72 + math.sin(a) * .10, -.54), .034, .03, BLK, 'z', 8, d=0) for a in np.linspace(0, 6.28, 8)[:-1]]
        m.box((1.22, .70, .02), (.18, .20, .5), STL, b=.03, d=1); [m.cyl((1.22 + math.cos(a) * .035, .70 + math.sin(a) * .035, -.62), .012, .85, STL, 'z', 6, d=1) for a in np.linspace(0, 6.28, 7)[:-1]]; m.cyl((1.22, .70, -.95), .055, .05, STL, 'z', 12, d=1); m.cyl((1.22, .70, -.40), .055, .05, STL, 'z', 12, d=1)
        m.prism([(.04, 4.55), (.80, 4.72), (.80, 5.02), (.04, 5.05)], .05, A, (0, 2.32, 0), axis='y', b=.02, d=1); m.box((.80, 2.32, 4.88), (.04, .42, .34), A, b=.02, d=1)
    m.prism([(4.35, 1.40), (4.75, 2.32), (5.12, 2.32), (5.18, 1.35), (4.95, .72), (4.70, .72)], .09, A, axis='x', b=.03, d=1)
    # panel, sticks and the glow of too many instruments
    m.box((0, 1.08, -1.18), (.62, .34, .12), BLK, r=(-14, 0, 0), b=.03, d=1); [m.box((x, 1.12, -1.112), (.15, .13, .01), SCR, r=(-14, 0, 0), b=0, d=1) for x in (-.19, 0, .19)]; m.box((0, .82, -.75), (.24, .22, .8), BLK, b=.03, d=1); [m.tube([(x, .75, -.72), (x, 1.10, -.80)], .014, BLK, 6, d=1) for x in (-.36, .36)]; m.box((0, .80, -.2), (1.3, .08, 1.9), A, b=.02, d=1); m.cyl((0, .62, -1.42), .13, .16, GLS, 'y', 14, d=1)
    rotor(m, 'rotor', (0, 2.55, .05), 5, 4.15, .17); m.node('tail', (-.16, 1.44, 4.98)); m.cyl((-.16, 1.44, 4.98), .05, .12, STL, 'x', 8); [m.box((-.18, 1.44, 4.98), (.02, 1.36, .11), BLK, r=(i * 90, 0, 0), b=0, d=2) for i in range(2)]; m.use('root')
    m.sock('driver', (-.36, 1.72, -.36)); m.sock('hatch', (.36, 1.72, -.36)); m.sock('cmdr', (-.30, 1.60, -.62)); m.sock('mgeye', (0, 1.55, -.7)); m.sock('gunL', (-1.22, .70, -1.1)); m.sock('gunR', (1.22, .70, -1.1)); m.sock('podL', (-1.62, .72, -.65)); m.sock('podR', (1.62, .72, -.65)); m.sock('muzzle', (1.22, .70, -1.1)); m.sock('bench0', (-1.05, .75, -.35)); m.sock('bench1', (1.05, .75, -.35)); m.sock('bench2', (-1.05, .75, .45)); m.sock('bench3', (1.05, .75, .45))
    m.col((0, 1.35, -.15), (1.75, 1.7, 2.9)); m.col((0, 1.5, 3.2), (.5, .6, 4.0)); m.col((0, 2.5, .05), (1.0, .4, 1.0))
def blackhawk(m):
    A = OLV; m.smooth = 40; m.ground = False; F0, F1 = .62, 2.42
    # nose and cockpit
    m.prism([(-6.0, .95), (-5.95, 1.32), (-5.3, 1.66), (-4.35, 2.30), (-3.6, 2.55), (-2.0, 2.62), (-2.0, F0), (-4.6, F0), (-5.6, .70)], 2.16, A, axis='x', b=.22, seg=4); m.prism([(-5.24, 1.76), (-4.44, 2.31), (-4.50, 2.38), (-5.30, 1.83)], 1.86, GLS, axis='x', b=.02, d=1); m.prism([(-5.28, 1.76), (-4.42, 2.35), (-4.46, 2.43), (-5.34, 1.83)], .10, A, axis='x', b=.01, d=1); m.box((0, 1.86, -4.2), (1.9, .3, .6), BLK, b=.05, d=1); m.box((0, .92, -5.96), (.8, .4, .2), BLK, b=.08, d=1)
    # roof, floor and back of the cabin; the doors are open
    m.box((0, 2.56, -.35), (2.26, .22, 3.5), A, b=.08); m.box((0, .68, -.35), (2.26, .22, 3.6), A, b=.06); m.prism([(1.35, .60), (1.35, 2.66), (3.0, 2.60), (4.3, 2.35), (4.3, 1.30), (2.9, .62)], 2.16, A, axis='x', b=.18, seg=3); m.box((0, 1.6, 1.33), (2.0, 1.7, .05), INT, b=.02, d=1); m.box((0, 1.6, -1.98), (2.0, 1.7, .05), INT, b=.02, d=1)
    m.lathe([(.98, 3.6), (.70, 5.4), (.44, 8.2), (.34, 9.8)], A, (0, 1.86, 0), 'z', 22); m.prism([(-3.1, 2.55), (-2.4, 3.12), (.6, 3.22), (2.6, 3.05), (3.9, 2.45)], 1.12, A, axis='x', b=.18, seg=3)
    for sx in both(m):
        m.cyl((.80, 2.88, .55), .42, 2.8, A, 'z', 22, b=.10); m.cyl((.80, 2.88, -.88), .30, .05, GRIL, 'z', 18, d=1); m.cyl((.84, 2.88, 2.05), .30, .5, STL, 'z', 16, d=1)
        m.box((1.10, 1.95, -3.55), (.05, .62, 1.05), GLS, b=.03, d=1); m.box((1.10, 1.62, -2.35), (.06, 1.7, .5), A, b=.03, d=1); m.box((1.14, 1.62, 2.02), (.06, 1.55, 1.85), A, b=.04, d=1); [m.box((1.175, 1.95, 1.62 + i * .8), (.02, .5, .6), GLS, b=.02, d=1) for i in range(2)]
        m.box((.78, 1.06, .85), (.9, .07, .5), SEAT, b=.02, d=1); m.box((.78, 1.45, 1.12), (.9, .7, .05), SEAT, b=.02, d=1); m.box((.78, 1.06, -1.35), (.9, .07, .5), SEAT, b=.02, d=1); m.box((.78, 1.45, -1.62), (.9, .7, .05), SEAT, b=.02, d=1)
        m.tube([(.95, .72, -2.6), (1.32, .46, -2.62), (1.36, .40, -2.62)], .07, A, 10, d=1); m.cyl((1.36, .36, -2.62), .36, .26, TYRE, 'x', 20, b=.05); m.cyl((1.02, 2.0, -2.02), .05, .1, STL, 'x', 8, d=1)
        if sx < 0:
            with m.at(1.18, 1.42, -2.08, 0, 90, 0): hmg(m, 0, 0, L=.7)
    m.cyl((0, .28, 8.4), .25, .2, TYRE, 'x', 16, d=1); m.tube([(0, 1.5, 8.2), (0, .3, 8.4)], .05, STL, 8, d=1); m.prism([(9.2, 1.6), (10.3, 4.1), (10.95, 4.1), (10.4, 1.55)], .22, A, axis='x', b=.05); m.box((0, 1.72, 10.25), (4.3, .10, .95), A, b=.04)
    rotor(m, 'rotor', (0, 3.62, -.35), 4, 8.15, .52); m.node('tail', (.24, 3.86, 10.55)); m.cyl((.2, 3.86, 10.55), .10, .22, STL, 'x', 10); [m.box((.28, 3.86, 10.55), (.03, 3.3, .22), BLK, r=(i * 90 + 20, 0, 0), b=0) for i in range(2)]; m.use('root')
    m.sock('driver', (-.5, 2.1, -4.0)); m.sock('hatch', (.5, 2.1, -4.0)); m.sock('cmdr', (-.45, 2.0, -4.55)); m.sock('muzzle', (1.2, 1.4, -3.4)); m.sock('door', (1.25, .85, -.35), (1, 0, 0)); m.sock('eye', (.95, 1.75, -.3)); [m.sock(f'bench{i}', (x, .82 + .27, z)) for i, (x, z) in enumerate([(-.85, .8), (.85, .8), (-.85, -1.3), (.85, -1.3), (-.35, .8), (.35, .8)])]
    m.node('turret', (1.20, 1.10, -2.08)); m.cyl((1.20, 1.18, -2.08), .05, .26, STL, 'y', 10, d=1); m.node('gun', (1.20, 1.42, -2.08), 'turret'); m.nodes[-1]['t'] = [0, .32, 0]
    with m.at(1.20, 1.42, -2.08): hmg(m, 0, 0, L=.7)
    m.use('root'); m.col((0, 1.6, -3.9), (2.2, 2.0, 3.9)); m.col((0, .64, -.35), (2.3, .24, 3.6)); m.col((0, 2.8, 0), (2.4, .8, 5)); m.col((0, 1.7, 2.8), (2.2, 2.0, 3.0)); m.col((0, 1.9, 7), (1.0, 1.0, 5.6))
def chinook(m):
    """Walk in at the back. The ramp is down."""
    A = OLV; m.smooth = 36; m.ground = False; W = 1.72; L0, L1 = -5.4, 5.6
    m.prism([(-8.1, 1.05), (-8.0, 1.5), (-7.2, 2.2), (-6.4, 2.75), (-5.3, 3.02), (-5.3, .62), (-7.4, .62)], W * 1.92, A, axis='x', b=.35, seg=4); m.prism([(-7.80, 1.74), (-7.18, 2.26), (-6.48, 2.74), (-6.55, 2.82), (-7.26, 2.33), (-7.88, 1.80)], 2.7, GLS, axis='x', b=.03, d=1); [m.prism([(-7.82, 1.74), (-7.18, 2.28), (-6.46, 2.76), (-6.55, 2.87), (-7.30, 2.38), (-7.94, 1.80)], .10, A, (x, 0, 0), axis='x', b=.01, d=1) for x in (-.7, .7)]; m.box((0, 1.02, -7.96), (1.5, .5, .2), GLS, b=.08, d=1)
    m.box((0, 2.98, .1), (W * 2, .24, 11.2), A, b=.10); m.box((0, .72, .1), (W * 2, .24, 11.2), A, b=.08); m.slab(-1.45, .84, -5.3, 1.45, .87, 5.7, DECK, cell=1.4, d=1); m.box((0, 1.8, -5.32), (2.9, 2.0, .06), INT, b=.02, d=1)
    for sx in both(m):
        m.box((W, 1.85, .1), (.16, 2.3, 11.2), A, b=.05); m.slab(1.58, .85, -5.3, 1.62, 2.86, 5.6, INT, cell=1.6, d=1); [m.cyl((W + .085, 2.1, z), .20, .03, GLS, 'x', 18, d=1) for z in (-3.9, -2.2, -.5, 1.2, 2.9)]; m.cyl((W + .22, .92, -.6), .42, 7.0, A, 'z', 20, b=.16)
        m.box((1.22, 1.24, 0), (.55, .06, 10), Mat('fabric', '#8a2b22', 0, 1, .1), b=.02, seg=1, d=1); m.box((1.52, 1.75, 0), (.05, .8, 10), Mat('fabric', '#8a2b22', 0, 1, .1), b=.02, seg=1, d=1); m.cyl((1.62, 4.35, 5.6), .42, 2.5, A, 'z', 20, b=.12); m.cyl((1.62, 4.35, 4.3), .33, .06, GRIL, 'z', 16, d=1); m.cyl((1.62, 4.35, 6.95), .32, .3, STL, 'z', 16, d=1); m.box((1.05, 4.2, 5.6), (.8, .3, 1.2), A, b=.06, d=1)
        m.cyl((1.75, .34, -4.3), .34, .34, TYRE, 'x', 18, b=.05); m.cyl((1.75, .34, 4.4), .34, .28, TYRE, 'x', 18, b=.05); m.box((1.66, .7, -4.3), (.2, .4, .3), A, b=.03, d=1); m.box((1.66, .7, 4.4), (.2, .4, .3), A, b=.03, d=1); m.prism([(5.6, .7), (5.6, 3.0), (7.4, 3.0)], .10, A, (W - .06, 0, 0), axis='x', b=.02, d=1)
        m.col((W, 1.85, .1), (.2, 2.4, 11.2))
    m.prism([(-6.8, 3.0), (-6.5, 3.7), (-5.2, 3.9), (-4.4, 3.55), (-3.6, 3.05)], 1.3, A, axis='x', b=.20, seg=3); m.prism([(3.2, 3.0), (5.2, 4.9), (6.2, 5.25), (7.6, 5.1), (7.7, 3.3), (7.0, 2.95)], 1.25, A, axis='x', b=.22, seg=3); m.box((0, 3.2, -.6), (.7, .35, 7.0), A, b=.10, d=1)
    m.box((0, .47, 6.9), (2.9, .14, 2.9), DECK, r=(17, 0, 0), b=.03, d=2); m.col((0, .72, .1), (3.5, .28, 11.2)); m.col((0, 1.8, -6.7), (3.3, 2.4, 2.8)); m.col((0, 3.2, 0), (3.4, .6, 11.4)); [m.col((0, .72 - .14 * (i + 1), 5.9 + i * .52), (2.9, .16, .54)) for i in range(4)]; m.col((0, 4.2, 6), (1.4, 2.2, 3.4))
    rotor(m, 'rotor', (0, 4.35, -5.7), 3, 9.1, .62); rotor(m, 'rotor2', (0, 5.75, 6.4), 3, 9.1, .62); m.sock('ramp', (0, .9, 5.4)); m.sock('door', (0, .9, 7.5), (0, 0, 1)); m.sock('driver', (-.6, 2.1, -6.6)); m.sock('eye', (1.0, 1.6, 4.6)); [m.sock(f'bench{i}', ((-1.2 if i % 2 else 1.2), 1.27, -4 + (i // 2) * .9)) for i in range(18)]
# ------------------------------------------------------------ on the water
def hull(m, L, W, H, mat, low=HRED, bow=.34, dr=1.2, stern=.92, flare=1.18, n=20):
    """A ship's hull: sections from bow (-Z) to stern. The deck is left open for the caller."""
    if m.lod: n = max(6, n // (1 + m.lod))
    pr = [(-dr, .10), (-dr * .72, .72), (0, .94), (H * .55, 1.0), (H, flare if flare < 1.02 else 1.02)]; V = []; F = []; k = len(pr); z = np.linspace(-L / 2, L / 2, n + 1)
    def half(t, y): f = np.clip(t / bow, 0, 1); a = 1 - (1 - f) ** 2.1; up = max(0, y / H); a = a * (1 - .16 * (1 - up) * (1 - f)); e = np.clip((t - .82) / .18, 0, 1); return W / 2 * a * (1 - (1 - stern) * e)
    def sheer(t): return H * (1 + .26 * max(0, 1 - t / .4) ** 2)
    rows = []
    for zz in z:
        t = (zz + L / 2) / L; r = []
        for y, w in pr: yy = y * sheer(t) / H if y > 0 else y; rake = (1 - np.clip(t / .06, 0, 1)) * (-(yy + dr) / (H + dr)) * W * .28; r.append((max(.03, half(t, y) * w), yy, zz + rake))
        rows.append(r)
    for sd in (1, -1):
        for part, mt in ((range(0, 2), low), (range(2, k - 1), mat)):
            V = []; F = []; idx = {}
            def vi(i, j):
                if (i, j) not in idx: q = rows[i][j]; idx[(i, j)] = len(V); V.append((sd * q[0], q[1], q[2]))
                return idx[(i, j)]
            for i in range(n):
                for j in part: f = (vi(i, j), vi(i, j + 1), vi(i + 1, j + 1), vi(i + 1, j)); F.append(f if sd > 0 else f[::-1])
            m.add(V, F, mt, 2, 50)
    # transom and deck
    q = rows[-1]; V = [(-a[0], a[1], a[2]) for a in q] + [(a[0], a[1], a[2]) for a in q]; m.add(V, [(j, j + 1, k + j + 1, k + j) for j in range(k - 1)], mat, 2, 20); V = []; F = []
    for i, r in enumerate(rows): V += [(-r[-1][0], r[-1][1] - .02, r[-1][2]), (r[-1][0], r[-1][1] - .02, r[-1][2])]
    m.add(V, [(i * 2, i * 2 + 2, i * 2 + 3, i * 2 + 1) for i in range(n)], DECK, 2, 20); return rows
def rail(m, pts, h=1.0, step=2.0, mat=STL):
    for a, b in zip(pts, pts[1:]):
        a, b = np.array(a, float), np.array(b, float); D = np.linalg.norm(b - a); n = max(1, int(D / step))
        for y in (h, h * .5): m.tube([tuple(a + [0, y, 0]), tuple(b + [0, y, 0])], .022, mat, 6, d=1)
        for i in range(n + 1): p = a + (b - a) * i / n; m.cyl((p[0], p[1] + h / 2, p[2]), .022, h, mat, 'y', 6, d=1)
def rhib(m):
    """Eleven metres of rubber, aluminum and bad ideas."""
    A = Mat('paint', '#596266', .05, 1.05, .6, tint=1); m.smooth = 50; m.ground = False; L = 5.4; W = 1.45
    P = [(.05, .98, -L), (.62, .92, -L + .55), (1.12, .84, -L + 1.5), (W, .74, -L + 3.0), (W, .66, 0), (W, .62, L - .5), (W * .98, .62, L)]
    for sx in both(m): m.tube(P, [.20, .27, .30, .31, .31, .31, .26], RUB, 16); m.prism([(-L + .5, .75), (-L + 1.8, -.10), (-L + 3.6, -.40), (L - .2, -.42), (L - .2, .5), (0, .5)], .06, A, (.62, 0, 0), axis='x', r=(0, 0, -34), b=.01, d=1); [m.tube([(W + .30, .72 - .02 * i, -1.6 + i * 1.8), (W + .34, .80, -1.2 + i * 1.8), (W + .30, .72, -.8 + i * 1.8)], .02, BLK, 6, d=1) for i in range(3)]
    m.slab(-1.2, .30, -L + 1.6, 1.2, .38, L - .3, DECK, cell=1.4); m.prism([(-1.1, -L + 1.6), (1.1, -L + 1.6), (.1, -L + .5)], .08, DECK, (0, .36, 0), axis='y', b=.01); m.box((0, .75, L - .5), (2.5, .85, .25), A, b=.05)
    # console, seats, engine box and the frame above it
    m.box((0, .95, .55), (1.15, 1.15, .75), A, b=.08); m.box((0, 1.72, .28), (1.05, .42, .05), GLS, r=(-24, 0, 0), b=.02, d=1); m.box((0, 1.50, .72), (.9, .10, .35), BLK, r=(20, 0, 0), b=.02, d=1); [m.box((x, 1.56, .74), (.2, .01, .16), SCR, r=(20, 0, 0), b=0, d=1) for x in (-.28, .1)]; m.tube([(.0, 1.38, 1.0), (.16, 1.42, 1.02), (.16, 1.62, .96), (0, 1.66, .94), (-.16, 1.62, .96), (-.16, 1.42, 1.02), (0, 1.38, 1.0)], .016, BLK, 6, d=1)
    for sx in both(m):
        for z in (1.6, 2.5): m.box((.45, .72, z), (.42, .62, .55), BLK, b=.08); m.box((.45, 1.2, z + .24), (.42, .55, .10), BLK, b=.05, d=1)
        m.tube([(1.0, .5, 3.5), (.95, 2.5, 3.7), (.5, 2.72, 3.75), (0, 2.75, 3.75)], .035, STL, 8, d=1); m.tube([(.95, 2.5, 3.7), (1.0, .5, 4.5)], .035, STL, 8, d=1)
    m.box((0, .75, 3.9), (1.5, .8, 1.5), A, b=.10); m.box((0, 2.85, 3.75), (.7, .22, .22), WHT, b=.06, d=1); ant(m, (.6, 2.72, 3.75), 1.8); m.cyl((0, 2.98, 3.75), .06, .1, Mat('flat', '#1b2320', 0, .4, 0), 'y', 8, d=1)
    m.cyl((0, .62, -2.9), .30, .50, A, 'y', 18, b=.03); m.node('turret', (0, .86, -2.9)); m.cyl((0, .98, -2.9), .20, .22, STL, 'y', 16, d=1); m.node('gun', (0, 1.52, -3.0), 'turret'); m.nodes[-1]['t'] = [0, .66, -.1]; m.cyl((0, 1.28, -2.9), .05, .5, STL, 'y', 10, d=1)
    with m.at(0, 1.52, -3.0): hmg(m, 0, 0, shield=A)
    m.sock('muzzle', (0, 1.52, -4.3)); m.sock('mgmuzzle', (0, 1.52, -4.3)); m.use('root'); m.sock('driver', (0, 2.08, 1.15)); m.sock('hatch', (0, 1.9, -2.1)); m.sock('cmdr', (0, 2.5, 1.2)); [m.sock(f'bench{i}', (x, 1.02, z)) for i, (x, z) in enumerate([(-.45, 1.6), (.45, 1.6), (-.45, 2.5), (.45, 2.5)])]
    m.col((0, .55, 0), (3.3, .9, 10.6)); m.col((0, 1.2, .55), (1.15, .8, .8))
def gunboat(m):
    """Coastal patrol boat of the Glorious Navy of Ririqia."""
    A = RHUL; m.smooth = 40; m.ground = False; L = 19; hull(m, L, 4.6, 1.5, A, bow=.42, dr=.8)
    m.prism([(-1.6, 1.4), (-1.0, 3.2), (2.6, 3.2), (3.0, 1.4)], 2.9, A, axis='x', b=.08); m.box((0, 2.72, -1.22), (2.5, .55, .08), GLS, r=(-19, 0, 0), b=.02, d=1); m.box((0, 3.28, .8), (3.3, .12, 4.2), A, b=.04); m.box((0, 1.9, 5.0), (2.2, .8, 2.6), A, b=.08); m.cyl((0, 4.4, 1.6), .07, 2.3, STL, 'y', 10); m.box((0, 5.1, 1.6), (1.7, .10, .10), STL, b=.02, d=1); m.lathe([(0, .0), (.5, .1), (.6, .25), (0, .3)], WHT, (0, 4.4, 1.0), 'y', 16, d=1); m.box((0, 5.55, 1.6), (.5, .14, .2), DGR, b=.04, d=1)
    for sx in both(m): m.box((1.46, 2.75, .6), (.04, .5, 1.8), GLS, b=.02, d=1); rail(m, [(2.1, 1.5, 3.4), (2.05, 1.5, 9.0)], .9); m.cyl((1.7, 1.75, 7.4), .24, .8, DGR, 'z', 14, d=1); m.cyl((1.6, 3.6, 2.4), .22, .3, LAMP, 'z', 14, d=1); star(m, (2.16, .95, -4.2), .34, RED, 'z', (0, -78, 0))
    # the mustache on the bow is regulation
    for sx in both(m): m.tube([(0, 1.55, -9.75), (.42, 1.44, -9.45), (.85, 1.55, -8.95), (1.05, 1.82, -8.7)], [.10, .12, .08, .02], GOLD, 10, d=1)
    m.cyl((0, 1.75, -5.0), .75, .40, A, 'y', 24, b=.03); m.node('turret', (0, 1.95, -5.0)); m.box((0, 2.30, -4.9), (1.3, .65, 1.2), A, b=.08); m.node('gun', (0, 2.42, -5.3), 'turret'); m.nodes[-1]['t'] = [0, .47, -.3]
    for sx in both(m): m.cyl((.26, 2.42, -6.4), .035, 2.2, STL, 'z', 12); m.cyl((.26, 2.42, -7.45), .055, .22, STL, 'z', 12, d=1)
    m.sock('muzzle', (0, 2.42, -7.6)); m.use('root'); m.sock('driver', (0, 2.9, 0)); m.sock('cmdr', (0, 4, 0)); m.sock('hatch', (0, 2.6, -4.4)); m.sock('aft', (0, 1.6, 7.6)); m.col((0, .6, 0), (4.2, 2.0, 18)); m.col((0, 2.4, .8), (2.9, 1.9, 4.4)); m.col((0, 2.2, -5), (1.5, .9, 1.6))
def mine(m, c, r=.52, mat=None):
    mat = mat or Mat('steel', '#3d3c36', .3, 1.2, 1.3); m.ball(c, r, mat, 18)
    for t in ([(0, 1, 0), (.8, .6, 0), (-.8, .6, 0), (0, .6, .8), (0, .6, -.8), (1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1)] if m.lod < 2 else []): v = np.array(t, float); v /= np.linalg.norm(v); p = np.array(c) + v * r; m.tube([tuple(p), tuple(p + v * .14)], .045, STL, 6, d=1)
def minelayer(m):
    """Forty-two metres, two mine rails, one bridge you can walk into. Deck at 2.2 m."""
    A = RHUL; m.smooth = 32; m.ground = False; L, W, H = 42, 8.4, 2.2; hull(m, L, W, H, A, bow=.30, dr=1.6, stern=1.0)
    # superstructure forward: two rooms high, open doors
    D = H; m.slab(-3.0, D + 2.5, -11.6, 3.0, D + 2.66, -2.6, DECK, cell=2); m.slab(-3.4, D + 5.0, -11.8, 3.4, D + 5.16, -3.4, A, cell=2); T = .10
    def wall(x0, y0, z0, x1, y1, z1, col=True): m.slab(x0, y0, z0, x1, y1, z1, A, cell=1.6); col and m.col(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (max(.14, x1 - x0), y1 - y0, max(.14, z1 - z0)))
    wall(-3, D, -11.6, 3, D + 2.5, -11.6 + T); wall(-3, D, -11.6, -3 + T, D + 2.5, -2.6); wall(3 - T, D, -11.6, 3, D + 2.5, -7.4); wall(3 - T, D, -6.3, 3, D + 2.5, -2.6); wall(3 - T, D + 2.05, -7.4, 3, D + 2.5, -6.3); wall(-3, D, -2.6 - T, -.9, D + 2.5, -2.6); wall(.9, D, -2.6 - T, 3, D + 2.5, -2.6); wall(-.9, D + 2.05, -2.6 - T, .9, D + 2.5, -2.6)
    y = D + 2.66; wall(-2.6, y, -10.4, 2.6, y + 1.0, -10.4 + T); wall(-2.6, y, -10.4, -2.6 + T, y + 1.0, -4.6); wall(2.6 - T, y, -10.4, 2.6, y + 1.0, -6.8); wall(-2.6, y, -4.6 - T, 2.6, y + 2.34, -4.6); m.box((0, y + 1.52, -10.36), (5.1, .95, .05), GLS, b=0, d=1); m.box((-2.56, y + 1.52, -7.5), (.05, .95, 5.7), GLS, b=0, d=1); m.box((2.56, y + 1.52, -8.6), (.05, .95, 3.4), GLS, b=0, d=1); wall(2.6 - T, y, -5.4, 2.6, y + 2.34, -4.6); [m.box((x, y + 1.7, z), (.14, 1.35, .14), A, b=.01, d=1) for x in (-2.55, 2.55) for z in (-10.3, -6.8)]
    m.box((0, y + .55, -9.7), (3.8, 1.1, .7), DGR, b=.04); [m.box((x, y + 1.12, -9.62), (.5, .02, .3), SCR, r=(18, 0, 0), b=0, d=1) for x in (-1.2, 0, 1.2)]; m.col((0, y + .55, -9.7), (3.8, 1.1, .7)); m.tube([(math.cos(a) * .32, y + 1.25 + math.sin(a) * .32, -9.25) for a in np.linspace(0, 6.28, 17)], .025, BLK, 6, d=1)
    # outside stairs up to the bridge
    for i in range(11): yy = D + (i + 1) * 2.66 / 11; m.box((4.0 - .45, yy - .03, -2.9 - .30 * i), (.8, .06, .30), DECK, b=.01, seg=1, d=1); m.col((3.55, yy - .1, -2.9 - .30 * i), (.8, .2, .32))
    m.slab(3.0, y - .14, -7.4, 3.95, y, -6.1, DECK, cell=1); m.col((3.48, y - .08, -6.75), (.95, .16, 1.4)); rail(m, [(3.92, D, -2.9), (3.92, y, -6.1), (3.92, y, -7.4)], .95, 1.2)
    m.col((0, D + 2.58, -7.1), (6.0, .16, 9.0)); m.col((0, D + 5.08, -7.6), (6.8, .16, 8.4)); m.cyl((0, D + 7.0, -7.2), .13, 3.8, STL, 'y', 12); m.box((0, D + 8.0, -7.2), (3.2, .12, .12), STL, b=.02, d=1); m.lathe([(0, 0), (.9, .15), (1.1, .4), (0, .5)], WHT, (0, D + 5.2, -9.4), 'y', 20, d=1); m.box((0, D + 8.7, -7.2), (1.6, .2, .3), DGR, b=.04, d=1); m.cyl((0, D + 6.0, -4.4), .7, 1.8, A, 'y', 20, b=.05); m.cyl((0, D + 6.92, -4.4), .55, .04, GRIL, 'y', 18, d=1)
    # rails full of mines, running off the stern
    for sx in both(m):
        for dx in (-.36, .36): m.box((2.3 + dx, D + .10, 9.0), (.08, .12, 23.6), STL, b=0, d=1)
        for i in range(1, 9): z = -.4 + i * 2.0; mine(m, (2.3, D + .82, z)); m.box((2.3, D + .24, z), (.9, .16, .7), DGR, b=.03, d=1); m.col((2.3, D + .75, z), (1.1, 1.4, 1.1))
        rail(m, [(3.95, D, .15), (4.05, D, 9), (4.0, D, 20.6)], .95, 2.4)
    m.box((0, D + .13, 2.0), (1.5, .26, 2.4), DGR, b=.04); m.col((0, D + .13, 2.0), (1.5, .26, 2.4)); m.cyl((0, D + .6, 14.8), .5, 1.2, DGR, 'y', 18, b=.05); m.tube([(0, D + 1.0, 14.8), (0, D + 3.6, 14.2), (0, D + 4.2, 18.6)], [.16, .12, .08], YEL, 10); m.col((0, D + .8, 14.8), (1.0, 1.6, 1.0)); m.cyl((0, D + .55, -16.2), .6, 1.1, DGR, 'y', 20, b=.05); m.col((0, D + .55, -16.2), (1.2, 1.1, 1.2))
    with m.at(0, D + 1.35, -16.2): hmg(m, 0, 0, shield=A)
    # hull: stepped boxes to stand on and swim against; ladders at the quarter
    for z0, z1, w in [(-21.6, -18.5, 2.6), (-18.5, -14.5, 5.4), (-14.5, -9.5, 7.6), (-9.5, 21, 8.4)]: m.col((0, (D - 1.8) / 2 - .02, (z0 + z1) / 2), (w, D + 1.8, z1 - z0))
    for sx in both(m): [m.box((4.32, -.6 + i * .32, 12.0), (.06, .05, .5), YEL, b=.01, d=1) for i in range(10)]; [m.box((4.32, .95, 12.0 + s * .27), (.06, 3.2, .05), YEL, b=.01, d=1) for s in (-1, 1)]
    for sx in both(m): star(m, (3.72, 1.15, -13.2), .6, RED, 'z', (0, -76, 0))
    m.sock('bridge', (0, D + 3.9, -8.4)); m.sock('mines', (0, D + 1, 6)); m.sock('ladderL', (-4.6, 0, 12)); m.sock('ladderR', (4.6, 0, 12))
def destroyer(m):
    """Guided missile destroyer, 155 metres. Seen from a rubber boat."""
    A = GRY; m.smooth = 30; m.ground = False; L, W, H = 155, 19, 6.4; hull(m, L, W, H, A, bow=.40, dr=4, stern=.86, n=26); D = H
    def blk(z0, z1, y0, y1, w0, w1, sl=.0): m.prism([(-w0 / 2, y0), (-w1 / 2, y1), (w1 / 2, y1), (w0 / 2, y0)], z1 - z0, A, (0, 0, (z0 + z1) / 2), axis='z', b=0)
    blk(-34, -8, D, D + 8.5, 17, 13.4); blk(-32, -14, D + 8.5, D + 13, 13.0, 10.6); m.box((0, D + 11.3, -32.05), (10.6, 1.3, .1), GLS, b=0, d=1); blk(-8, 14, D, D + 5, 16.6, 14.6); blk(14, 46, D, D + 6.2, 16.8, 14.2); blk(-6, 4, D + 5, D + 12, 9, 6.4); blk(24, 33, D + 6.2, D + 12.4, 8.6, 6.2)
    for sx in both(m): m.cyl((5.2, D + 6.0, -32.6), 1.9, .2, DGR, 'z', 8, r=(0, 38, 0), d=1) if False else m.box((6.6, D + 5.3, -30.5), (.2, 3.9, 3.9), DGR, r=(0, 0, 12), b=.05, d=1); [m.cyl((x, D + 12.6, z), .8, 1.6, BLK, 'y', 14, d=1) for x in (1.2,) for z in (-3, 0)]; [m.cyl((1.1, D + 13, z), .75, 1.6, BLK, 'y', 14, d=1) for z in (27, 30)]; m.box((6.0, D + 5.7, 4), (2.2, 1.4, 6), WHT, b=.4, d=1); rail(m, [(8.4, D, 48), (8.0, D, 76)], 1.1, 6); [m.cyl((3.4, D + 13.6, z), 1.1, 1.6, WHT, 'y', 16, b=.4, d=1) for z in (-24,)]
    m.prism([(-20, D + 13), (-16.5, D + 34), (-15.5, D + 34), (-13.5, D + 13)], 1.2, A, axis='x', b=.1); [m.box((0, D + y, -17 + (y - 18) * .1), (w, .4, .7), A, b=.05, d=1) for y, w in ((19, 9), (23.5, 7), (28, 5))]; m.cyl((0, D + 34.5, -16), .5, 1.2, WHT, 'y', 12, d=1); m.lathe([(0, 0), (1.3, .3), (1.5, 1.2), (0, 2.0)], WHT, (0, D + 13, -26), 'y', 16, d=1); m.lathe([(0, 0), (1.2, .3), (1.4, 1.1), (0, 1.8)], WHT, (0, D + 12.4, 36), 'y', 16, d=1)
    m.box((0, D + .9, -45), (7, 1.0, 9), DGR, b=.1); [m.box((x, D + 1.42, z), (1.0, .06, 1.0), A, b=.03, d=0) for x in (-2.4, -.8, .8, 2.4) for z in (-48, -46, -44, -42)]; m.cyl((0, D + 7.8, 11), 1.1, 3.0, WHT, 'y', 18, b=.5, d=1); m.cyl((0, D + 8.0, 41), 1.1, 3.4, WHT, 'y', 18, b=.5, d=1); m.slab(-7.4, D + .02, 50, 7.4, D + .10, 74, DECK, cell=6); [m.box((0, D + .13, z), (8, .02, .3), WHT, b=0, d=1) for z in (56, 68)]
    m.cyl((0, D + 1.5, -57), 2.6, 1.2, A, 'y', 28, b=.1); m.node('turret', (0, D + 2.0, -57)); m.prism([(-2.6, 0), (-1.7, 3.0), (2.0, 3.2), (3.0, 0)], 4.2, A, (0, D + 2.0, -57), axis='x', b=.3); m.node('gun', (0, D + 3.6, -59.0), 'turret'); m.nodes[-1]['t'] = [0, 1.6, -2.0]; m.cyl((0, D + 3.6, -63.2), .17, 8.4, A, 'z', 14, r2=.13); m.cyl((0, D + 3.6, -60), .34, 2.2, A, 'z', 14, d=1); m.sock('muzzle', (0, D + 3.6, -67.6)); m.use('root'); m.sock('ciws', (0, D + 9, 11)); m.sock('funnel', (0, D + 13, -1)); m.sock('funnel2', (0, D + 13, 28))
    [m.box((sx * 1.4, 4.2, -60), (.06, 2.6, 1.6), WHT, r=(0, 0, 0), b=0, d=1) for sx in ()]; m.col((0, 2, 4), (18, 9, 146)); m.col((0, D + 5, -10), (15, 10, 48)); m.col((0, D + 5, 30), (15, 10, 30))
def freighter(m):
    """A bulk carrier that has been waiting for permission since May."""
    A = Mat('paint', '#2f4a5a', .05, 1.1, 1.4, tint=1); m.smooth = 30; m.ground = False; L, W, H = 118, 18, 6.5; hull(m, L, W, H, A, bow=.22, dr=3.5, stern=.95, n=22); D = H; C = [Mat('corrugated', c, .1, 1.15, 1.1) for c in ('#8a3b2a', '#3a5f7a', '#8f8a78', '#5a6b3f', '#b07a2a')]; r = np.random.default_rng(5)
    m.box((0, D + 7, 46), (15, 14, 12), WHT, b=.2); [m.box((0, D + 3 + i * 3.0, 39.95), (12.5, 1.0, .1), GLS, b=0, d=1) for i in range(4)]; m.box((0, D + 14.8, 44), (18.4, 1.2, 5), WHT, b=.1); m.box((0, D + 13, 41.4), (13, 1.5, .1), GLS, b=0, d=1); m.cyl((0, D + 16, 50), 1.6, 7, A, 'y', 20, b=.1); m.cyl((0, D + 17, -50), .35, 14, YEL, 'y', 10)
    for i in range(7):
        for j in range(6):
            for k in range(int(r.integers(1, 4))): m.box((-6.2 + j * 2.5, D + 1.5 + k * 2.6, -40 + i * 12.6), (2.42, 2.56, 12.1), C[int(r.integers(0, 5))], b=.03, seg=1)
    m.col((0, D / 2, 0), (17.6, D + 6, 112)); m.col((0, D + 7, 46), (15, 14, 12)); m.col((0, D + 3, -2), (16, 6, 88))
def crane(m):
    """Harbor gantry crane. The boom points to -Z, over the water."""
    A = Mat('paint', '#c4672a', .05, 1.05, 1.3, tint=1); m.smooth = 30
    for x in (-8, 8):
        for z in (-7, 9): m.box((x, 14, z), (1.1, 28, 1.3), A, b=.05); m.box((x, .8, z), (1.4, 1.6, 4), DGR, b=.1); m.col((x, 14, z), (1.2, 28, 1.6))
        m.box((x, 9, 1), (1.0, 1.4, 16), A, b=.05); m.box((x, 27.5, 1), (1.0, 1.6, 18), A, b=.05); m.tube([(x, 9.5, -7), (x, 26.8, 9)], .32, A, 8, d=1)
    for z in (-7, 9): m.box((0, 27.5, z), (16, 1.6, 1.0), A, b=.05); m.box((0, 15, z), (16, 1.0, .8), A, b=.05, d=1)
    for x in (-2.4, 2.4): m.box((x, 29.4, -10), (.8, 1.7, 66), A, b=.05); m.tube([(x, 30, -40), (x * .5, 44, -3)], .16, STL, 6, d=1); m.tube([(x, 30, 21), (x * .5, 44, -1)], .16, STL, 6, d=1); m.tube([(x, 28, -7), (x * .5, 44, -2)], .30, A, 8)
    [m.box((0, 29.4, z), (4.8, .5, .5), A, b=0, d=1) for z in range(-42, 24, 6)]; m.box((0, 31.8, 13), (5, 3.4, 7), WHT, b=.1); m.box((3.6, 26.8, -18), (2.2, 2.4, 2.4), GLS, b=.1, d=1); m.box((0, 28, -18), (4, 1, 3), DGR, b=.05, d=1); [m.tube([(x, 28, -18), (x, 15.6, -18)], .05, BLK, 5, d=1) for x in (-1, 1)]; m.box((0, 15.3, -18), (2.4, .5, 6), YEL, b=.05, d=1); m.box((0, 45, -2), (.6, .8, .6), Mat('flat', '#ff3a22', 0, .5, 0, emis=1), b=0, d=1)
def ribbon(m):
    """One bay of a floating bridge: 8 m wide, 6.7 m long along Z. Road at 0.62 m."""
    A = Mat('paint', '#66694c', .05, 1.1, 1.2); D2 = Mat('steel', '#5b5d54', .3, 1.2, 1.2); L = 6.7; m.smooth = 26
    m.slab(-2.05, -.55, -L / 2 + .03, 2.05, .62, L / 2 - .03, D2, cell=1.6); 
    for sx in both(m): m.prism([(2.08, .56), (4.0, .56), (4.25, .30), (3.7, -.45), (2.08, -.55)], L - .06, A, axis='z', b=.03); [m.box((2.6 + i * .5, .60, 0), (.05, .06, L - .3), D2, b=0, d=1) for i in range(3)]; m.box((1.98, .70, 0), (.10, .16, L - .1), YEL, b=.02, d=1); [m.cyl((3.6, .66, z), .09, .22, STL, 'y', 10, d=1) for z in (-2.6, 2.6)]; m.box((2.1, .64, L / 2 - .2), (.5, .08, .3), STL, b=.01, d=1)
    [m.box((0, .635, -L / 2 + .3 + i * .42), (3.7, .02, .05), STL, b=0, d=0) for i in range(15)]; m.col((0, .02, 0), (8.2, 1.2, L))
def tug(m):
    """Bridge erection boat."""
    A = Mat('paint', '#66694c', .05, 1.1, 1.2); m.smooth = 36; m.ground = False; hull(m, 8.2, 2.9, .9, A, low=A, bow=.3, dr=.5); m.box((0, 1.45, .6), (1.7, 1.2, 1.6), A, b=.06); m.box((0, 1.8, -.22), (1.5, .5, .05), GLS, r=(-10, 0, 0), b=.01, d=1); m.box((0, 2.1, .7), (1.9, .08, 1.9), A, b=.03, d=1)
    for sx in both(m): m.box((.85, 1.35, -4.0), (.26, 1.5, .24), BLK, b=.04, d=1); m.cyl((.9, 1.3, 3.2), .08, .6, STL, 'y', 8, d=1)
    m.cyl((0, 2.6, 1.2), .03, 1.0, STL, 'y', 6, d=1); m.col((0, .5, 0), (2.7, 1.4, 7.8)); m.sock('driver', (0, 2.0, .7))
def dhow(m):
    A = Mat('planks', '#8a6a48', 0, 1.1, 1.0, tint=1); m.smooth = 36; m.ground = False; hull(m, 17, 4.8, 1.7, A, low=Mat('planks', '#4d4438', 0, 1.2, 1.2), bow=.45, dr=1.0, stern=.8); W2 = Mat('planks', None, 0, 1.1, .8); m.box((0, 2.7, 5.4), (3.4, 2.0, 3.6), W2, b=.05); m.box((0, 3.76, 5.3), (3.9, .12, 4.4), W2, b=.03); m.tube([(0, 1.4, -1), (0, 9.4, -1.4)], [.17, .09], W2, 10); m.tube([(0, 4.0, -7.4), (0, 10.6, 3.6)], [.09, .05], W2, 8); m.cyl((0, 6.9, -2.2), .26, 9.5, Mat('burlap', '#cbbd9c', 0, 1, .3), 'z', 12, r=(-31, 0, 0), d=1); m.tube([(0, 2.0, -8.3), (0, 3.2, -10.4)], .13, A, 8); [m.box((x, 2.0, z), (1.0, .8, 1.0), Mat('burlap', '#a8906a', 0, 1, .4), b=.12, d=1) for x, z in ((-.9, 1.4), (.8, 2.2), (.1, .4))]; m.col((0, .5, 0), (4.4, 2.4, 15.6)); m.col((0, 2.8, 5.4), (3.4, 2.1, 3.8))
def seamine(m): m.ground = False; mine(m, (0, 0, 0), .55); m.col((0, 0, 0), (1.1, 1.1, 1.1))
def buoy(m): m.ground = False; m.smooth = 40; m.lathe([(0, -.6), (.9, -.4), (1.1, .2), (.9, .5), (.35, .7), (.25, 2.6), (0, 2.7)], Mat('paint', '#a8301f', .05, 1.05, 1.1), (0, 0, 0), 'y', 20); m.cyl((0, 2.9, 0), .14, .3, Mat('flat', '#ff4a2a', 0, .5, 0, emis=1), 'y', 10); m.col((0, .3, 0), (1.8, 1.4, 1.8))
CON = Mat('concworn', None, 0, 1.05, .9); CON2 = Mat('concrete', '#8d8a82', 0, 1.1, 1.1)
def quay(m):
    """24 m of harbor wall. The top edge is at y = 0, water toward -Z."""
    m.slab(-12, -5.5, 0, 12, -.02, 2.8, CON, cell=2.4); m.box((0, -.06, .22), (24, .34, .56), CON2, b=.05); m.box((0, -.55, -.08), (24, .5, .2), RUB, b=.06, d=1); [m.box((x, -1.5, -.14), (.5, 2.2, .3), RUB, b=.08, d=1) for x in (-9, -3, 3, 9)]
    for x in (-6, 6): m.cyl((x, .24, .62), .20, .48, STL, 'y', 14, d=1); m.box((x, .46, .62), (.62, .14, .26), STL, b=.05, d=1)
    [m.box((x, -1.9, -.18), (.05, 3.6, .05), YEL, b=.01, d=1) for x in (-.28, .28)]; [m.box((0, -3.4 + i * .32, -.18), (.56, .04, .05), YEL, b=0, d=1) for i in range(11)]; m.col((0, -2.8, 1.4), (24, 5.6, 2.8)); m.sock('ladder', (0, 0, -.5))
def pier(m):
    """24 x 14 m of deck on piles. The deck is at y = 0; long side along X."""
    m.slab(-12, -.7, -7, 12, 0, 7, CON, cell=2.4); m.col((0, -.35, 0), (24, .7, 14))
    for x in (-9, -3, 3, 9):
        m.box((x, -1.0, 0), (.9, .7, 13.4), CON2, b=.04, d=1); [(m.cyl((x, -4.2, z), .42, 6.6, CON2, 'y', 14), m.col((x, -4.2, z), (.7, 6.6, .7))) for z in (-6, 0, 6)]
    for sz in (-1, 1):
        m.box((0, -.02, sz * 6.86), (24, .30, .34), CON2, b=.04); [m.box((x, -.75, sz * 7.1), (.46, 1.5, .26), RUB, b=.07, d=1) for x in (-10, -5, 0, 5, 10)]
        for x in (-7, 7): m.cyl((x, .24, sz * 6.4), .20, .48, STL, 'y', 14, d=1); m.box((x, .46, sz * 6.4), (.62, .14, .26), STL, b=.05, d=1); m.col((x, .25, sz * 6.4), (.4, .5, .4))
    [m.box((x, -1.9, -7.2), (.05, 4.2, .05), YEL, b=.01, d=1) for x in (-.28, .28)]; [m.box((0, -3.8 + i * .32, -7.2), (.56, .04, .05), YEL, b=0, d=1) for i in range(12)]; m.sock('ladder', (0, 0, -7.5))
def gangway(m):
    """From a pier (y = 0 at +Z) up to a deck 0.62 m higher, 3.6 m long."""
    m.prism([(-1.8, .62), (1.8, .04), (1.8, -.08), (-1.8, .50)], 2.4, DECK, axis='x', b=.01); [m.box((0, .06 + .58 * (1 - i / 8), -1.7 + i * .43), (2.3, .03, .05), STL, b=0, d=1) for i in range(9)]
    for sx in both(m): m.tube([(1.18, 1.60, -1.8), (1.18, 1.02, 1.8)], .025, STL, 6, d=1); [m.cyl((1.18, .5 + .62 - .29 * i, -1.7 + 1.7 * i), .02, 1.0, STL, 'y', 6, d=1) for i in range(3)]
    [m.col((0, .60 - i * .0725 - .06, -1.575 + i * .45), (2.7, .14, .46)) for i in range(8)]
def warehouse(m):
    """36 x 20 m shed, big doors open at both ends (-Z and +Z)."""
    A = Mat('corrugated', '#9aa39a', .15, 1.1, 1.2, tint=1); m.smooth = 30; W, L, H = 10, 18, 7.0
    for sx in both(m):
        m.slab(W - .12, 0, -L, W, H, L, A, cell=3); m.box((W - .02, .45, 0), (.22, .9, 2 * L), CON2, b=.02, d=1); m.col((W - .08, H / 2, 0), (.24, H, 2 * L)); m.prism([(-.15, H - .1), (W + .7, H - .1), (0, H + 2.6)][0:0] or [(0, H + 2.5), (W + .6, H - .12), (W + .6, H - .30), (0, H + 2.3)], 2 * L + 1, A, axis='z', b=0); [m.box((W - .35, H / 2, z), (.3, H, .3), DGR, b=.02, d=1) for z in range(-15, 17, 6)]
        for sz in (-1, 1): m.slab(4.2, 0, sz * L - .06, W, H, sz * L + .06, A, cell=3); m.col(((4.2 + W) / 2, H / 2, sz * L), (W - 4.2, H, .2)); m.prism([(4.2, H), (W, H), (0, H + 2.4), (0, H)][1:] and [(0, 5.4), (4.2, 5.4), (4.2, H), (W, H), (0, H + 2.4)], .12, A, (0, 0, sz * L), axis='z', b=0); m.box((7.4, 2.6, sz * (L + .12)), (5.2, 5.2, .08), DGR, b=.02, d=1)
        [m.box((W + .01, H - 1.3, z), (.05, .9, 3.2), Mat('flat', '#ffdb9a', 0, .5, 0, win=.55), b=0, d=1) for z in (-12, -4, 4, 12)]
    [m.box((0, H - .1, z), (2 * W, .3, .22), DGR, b=.02, d=1) for z in range(-15, 17, 6)]; m.slab(-W, -.05, -L, W, .03, L, CON, cell=4, d=1); m.col((0, H + 1.4, 0), (2 * W, 2.4, 2 * L)); [m.box((0, H - .35, z), (.6, .12, .6), Mat('flat', '#fff1cf', 0, .5, 0, emis=1), b=.02, d=1) for z in (-12, 0, 12)]
def searchlight(m):
    m.box((0, 3.6, 0), (2.4, .16, 2.4), DECK, b=.02); [m.box((x, 1.8, z), (.16, 3.6, .16), STL, b=.01) for x in (-1, 1) for z in (-1, 1)]; [m.tube([(x, .2, -1), (x, 3.4, 1)], .04, STL, 6, d=1) for x in (-1, 1)]; rail(m, [(-1.1, 3.7, -1.1), (1.1, 3.7, -1.1), (1.1, 3.7, 1.1), (-1.1, 3.7, 1.1), (-1.1, 3.7, -1.1)], .9, 1.1); m.cyl((0, 4.1, 0), .10, .9, STL, 'y', 12); m.col((0, 1.9, 0), (2.2, 3.7, 2.2))
def beamlamp(m): m.ground = False; m.smooth = 40; m.cyl((0, 0, 0), .46, .7, DGR, 'z', 22, b=.05); m.cyl((0, 0, -.36), .40, .04, Mat('flat', '#f4fbff', 0, .5, 0, emis=1), 'z', 20); m.box((0, -.42, 0), (1.1, .08, .2), STL, b=.02, d=1); [m.box((x, -.2, 0), (.06, .5, .14), STL, b=.01, d=1) for x in (-.52, .52)]
def lighthouse(m): m.smooth = 40; m.lathe([(3.2, 0), (2.9, 2), (2.1, 16), (2.1, 17)], WHT, (0, 0, 0), 'y', 28); m.lathe([(2.62, 5.0), (2.36, 9.5)], RED, (0, 0, 0), 'y', 28); m.cyl((0, 17.2, 0), 3.0, .4, DGR, 'y', 26, b=.05); m.cyl((0, 18.7, 0), 1.5, 2.6, Mat('flat', '#ffe9b0', 0, .4, 0, emis=1), 'y', 20); m.lathe([(1.9, 0), (1.7, .5), (0, 1.6)], RED, (0, 20, 0), 'y', 22); rail(m, [(math.cos(a) * 2.8, 17.4, math.sin(a) * 2.8) for a in np.linspace(0, 6.28, 13)], 1, 1.6); m.col((0, 9, 0), (5, 18, 5))
def net(m):
    """8 m of harbor boom: floats on top, four meters of steel net below."""
    m.ground = False; m.smooth = 40; [m.cyl((x, .05, 0), .34, 1.5, Mat('paint', '#b4571f', .05, 1.05, 1.2), 'x', 14, b=.1) for x in (-3, -1, 1, 3)]; m.tube([(-4, .05, 0), (4, .05, 0)], .05, STL, 6)
    for i in range(17): m.box((-4 + i * .5, -2.0, 0), (.03, 4.1, .03), STL, b=0, d=1)
    for j in range(9): m.box((0, -.1 - j * .5, 0), (8, .03, .03), STL, b=0, d=1)
    m.col((0, -1.8, 0), (8, 4.6, .3))
def limpet(m): m.ground = False; m.smooth = 40; m.lathe([(0, 0), (.20, 0), (.20, .07), (.14, .11), (0, .11)], DGR, (0, 0, 0), 'y', 20); [m.box((math.cos(a) * .17, .03, math.sin(a) * .17), (.07, .06, .07), BLK, r=(0, -math.degrees(a), 0), b=.01, d=1) for a in (0, 1.57, 3.14, 4.71)]; m.cyl((0, .12, 0), .03, .03, Mat('flat', '#ff3b22', 0, .5, 0, emis=1), 'y', 10); m.tube([(-.1, .10, 0), (0, .19, 0), (.1, .10, 0)], .012, YEL, 6, d=1)
# ---- the canal crossing
def plug(m, h=17.0, wet=0, seed=3):
    """The sand between two cut faces of the rampart. Runs 72 m along X, sides hidden in the cut. `wet` counts how far the pumps have come."""
    from soldiers import n3
    nx, nz = ((40, 14), (24, 9), (12, 5))[m.lod]; V = []; F = []; W = lambda y: 7.4 + y * .62
    for i in range(nx + 1):
        x = -36 + 72 * i / nx; t = (x + 36) / 72; base = h * min(1, max(0, (x + 34) / 25)) * min(1, max(0, (36 - x) / 28)); base = base if base < h * .98 else h
        for j in range(nz + 1):
            v = j / nz * 2 - 1; P = np.array([[x * .11, v * 2.1, seed]]); y = base * (1 + .10 * float(n3(P)[0])) + .5 * float(n3(P * 3.1)[0]) * min(1, base / 3)
            if wet: y = min(y, h * (.62 + .38 * abs(v) ** 1.4) + .9 * float(n3(P * 1.7 + 4)[0])) - (.10 * h * math.exp(-(v / .28) ** 2))
            V.append((x, max(-.3, y), v * W(max(0, y))))
    for i in range(nx):
        for j in range(nz): a = i * (nz + 1) + j; F.append((a, a + 1, a + nz + 2, a + nz + 1))
    m.smooth = 70; m.ground = False; m.add(V, F, Mat('sand', '#c9935a' if not wet else '#8e6239', 0, 1.0 if not wet else .8, 0, uv=.3), smooth=70)
    n = 9
    for i in range(n):
        x = -36 + 72 * (i + .5) / n; y = h * min(1, max(0, (x + 34) / 25)) * min(1, max(0, (36 - x) / 28)); 
        if y > .7: m.col((x, y * .44, 0), (72 / n, y * .88, 2 * W(y * .5)))
def pumpraft(m):
    """A pontoon with an engine, two pumps and a water cannon somebody rescued from a fire boat."""
    A = Mat('paint', '#66694c', .05, 1.1, 1.2); R = Mat('paint', '#8c3324', .05, 1.0, .9); m.smooth = 34; m.ground = False
    for sx in both(m): m.lathe([(0, -4.6), (.42, -4.3), (.62, -3.6), (.62, 3.6), (.42, 4.3), (0, 4.6)], A, (1.55, .12, 0), 'z', 18); [m.cyl((1.55, .12, z), .64, .10, D2K, 'z', 18, d=1) for z in (-2.6, 0, 2.6)]
    m.slab(-2.1, .62, -3.9, 2.1, .78, 3.9, Mat('planks', None, 0, 1.1, 1.0), cell=1.4, col=False); m.box((0, 1.35, 1.7), (1.5, 1.1, 2.1), A, b=.06); m.box((0, 1.95, 1.7), (1.2, .12, 1.7), D2K, b=.03, d=1); m.cyl((.45, 2.3, 2.3), .07, .8, BLK, 'y', 10, d=1); [m.box((.765, 1.35, 1.1 + i * .16), (.02, .8, .07), BLK, b=0, d=0) for i in range(8)]
    for sx in both(m): m.cyl((.62, 1.14, -.2), .34, .5, R, 'x', 20); m.cyl((.62, 1.14, -.2), .16, .74, STL, 'x', 14, d=1); m.tube([(.62, 1.14, -.45), (.62, 1.14, -1.2), (.18, 1.2, -1.7), (0, 1.25, -2.0)], .11, R, 10); m.tube([(.9, 1.0, .1), (1.9, .9, .4), (2.35, .2, .5), (2.4, -.6, .5)], .13, RUB, 10, d=1)
    m.cyl((0, 1.1, -2.2), .20, .7, R, 'y', 16); m.node('gun', (0, 1.62, -2.2)); m.ball((0, 1.62, -2.2), .24, STL, 16); m.tube([(0, 1.62, -2.2), (0, 1.86, -2.8), (0, 2.12, -3.6)], [.13, .11, .07], R, 14); m.cyl((0, 2.15, -3.70), .085, .16, YEL, 'z', 14, r=(18, 0, 0), d=1); m.tube([(-.35, 1.5, -1.9), (-.35, 1.7, -1.5), (.35, 1.7, -1.5), (.35, 1.5, -1.9)], .025, STL, 6, d=1); m.sock('jet', (0, 2.2, -3.85), (0, .3, -1)); m.use('root')
    for sx in both(m): m.tube([(1.95, .78, -3.7), (1.95, 1.5, -3.7), (1.95, 1.5, 3.7), (1.95, .78, 3.7)], .022, STL, 6, d=1)
    m.col((0, .3, 0), (4.2, 1.0, 8.6)); m.col((0, 1.35, 1.7), (1.5, 1.2, 2.1)); m.sock('man', (0, .8, -1.2)); m.sock('sign', (0, 1.35, 2.76), (0, 0, 1))
D2K = Mat('steel', '#4b4e44', .3, 1.1, 1.0)
def bunker(m):
    """Built in 1968 by people who expected company from the west. Concrete, railway sleepers and stones in wire. Entrance toward +Z."""
    BC = Mat('concworn', '#b8ab93', 0, 1.1, 1.0); BC2 = Mat('concrete', '#9a9080', 0, 1.1, 1.0); WD = Mat('planks', '#6d5a44', 0, 1.15, 1.2, uv=.5); STO = Mat('rubble', '#9a8f7c', 0, 1.1, 1.0); m.smooth = 30
    m.slab(-5.2, 0, -3.6, 5.2, 2.5, -2.9, BC, [(1.0, 1.15, 4.4, 1.75), (6.0, 1.15, 9.4, 1.75)]); m.slab(-5.2, 0, -2.9, -4.6, 2.5, 3.0, BC, [(1.4, 1.15, 3.6, 1.75)]); m.slab(4.6, 0, -2.9, 5.2, 2.5, 3.0, BC); m.slab(-5.2, 0, 3.0, 5.2, 2.5, 3.6, BC, [(4.5, 0, 5.9, 2.05)]); m.slab(-4.6, -.12, -2.9, 4.6, .02, 3.0, BC2); m.slab(-5.4, 2.5, -3.8, 5.4, 2.85, 3.8, WD)
    [m.box((x, 2.42, .05), (.16, .16, 5.9), Mat('steel', '#5c4a3c', .2, 1.2, 1.3), b=.01, d=1) for x in (-3.4, -1.7, 0, 1.7, 3.4)]
    for j in range(3): m.box((0, 3.05 + j * .42, 0), (10.2 - j * 1.5, .44, 7.2 - j * 1.4), STO, b=.12, seg=2); m.box((0, 3.05 + j * .42, 0), (10.3 - j * 1.5, .03, 7.3 - j * 1.4), D2K, b=0, d=1)
    m.col((0, 3.4, 0), (9.6, 1.2, 6.6)); m.sock('sign', (0, 2.25, 3.66), (0, 0, 1)); m.sock('slit', (0, 1.45, -3.3))
    for sx in both(m): m.prism([(3.6, 0), (5.6, 0), (5.6, .5), (3.6, 2.3)], .5, BC, (1.35, 0, 0), b=.03); m.col((1.35, .7, 4.6), (.5, 1.4, 2.0))
def valve(m):
    """A forty-year-old gate valve. It wants two hands and an opinion."""
    P = Mat('rust', '#8a6a50', .2, 1.1, 1.2); R = Mat('paint', '#a8301f', .05, 1.0, 1.0); BC = Mat('concworn', '#b8ab93', 0, 1.1, 1.0); m.smooth = 36; m.cyl((0, .75, 0), .30, 3.2, P, 'x', 22); [m.cyl((x, .75, 0), .42, .12, P, 'x', 22) for x in (-1.5, -.42, .42, 1.5)]; [m.cyl((x, .75 + math.cos(a) * .35, math.sin(a) * .35), .03, .2, STL, 'x', 6, d=0) for x in (-.42, .42) for a in np.linspace(0, 5.5, 8)]
    m.lathe([(.36, .75), (.34, 1.1), (.22, 1.22), (.16, 1.5), (0, 1.52)], P, (0, 0, 0), 'y', 18); m.cyl((0, 1.75, 0), .035, .5, STL, 'y', 10); [m.box((x, .22, 0), (.3, .44, .7), BC, b=.03) for x in (-1.1, 1.1)]
    m.node('wheel', (0, 1.92, 0)); m.tube([(math.cos(a) * .42, 1.92, math.sin(a) * .42) for a in np.linspace(0, 6.2832, 25)], .032, R, 8); [m.tube([(0, 1.92, 0), (math.cos(a) * .42, 1.92, math.sin(a) * .42)], .022, R, 6, d=1) for a in (0, 1.257, 2.513, 3.770, 5.027)]; m.ball((0, 1.92, 0), .07, R, 10); m.use('root'); m.col((0, .75, 0), (3.2, .9, .8)); m.col((0, 1.5, 0), (.7, .9, .7))
def outlet(m, plugged=False):
    """Where the fuel is meant to come out. Mouth toward -Z."""
    P = Mat('rust', '#8a6a50', .2, 1.1, 1.2); BC = Mat('concworn', '#b8ab93', 0, 1.1, 1.0); m.smooth = 36; m.pipe((0, .5, -1.2), .34, .27, 3.4, P, 'z', 22); m.cyl((0, .5, -2.8), .42, .12, P, 'z', 22, d=1); m.box((0, .2, .2), (1.4, 1.0, .9), BC, b=.06)
    if plugged: m.lathe([(0, -3.02), (.16, -2.98), (.27, -2.86), (.27, -2.2)], Mat('concworn', '#b9b2a2', 0, 1.15, .4), (0, .5, 0), 'z', 18); m.ball((.05, .30, -2.94), .13, Mat('concworn', '#b9b2a2', 0, 1.15, .4), 10, d=1)
    else: m.cyl((0, .5, -1.6), .265, .02, Mat('flat', '#050505', 0, 1.4, 0), 'z', 18, d=1)
    m.col((0, .4, -.6), (.9, .9, 4.0))
def floathead(m):
    """Two metres of fiberglass Supreme Leader from the roof of the ferry terminal. Floats, which nobody had tested."""
    import soldiers as S; b = Model('s', m.lod); S.rucky(b); o = b.o; P = o['pos'].copy(); N = o['nrm'].copy(); keep = (P[:, 1] > 1.50) & (np.abs(P[:, 0]) < .17) & (np.abs(P[:, 2]) < .24); ix = np.asarray(o['idx']).reshape(-1, 3); ix = ix[keep[ix].all(1)]; used = np.unique(ix); mp = np.full(len(P), -1); mp[used] = np.arange(len(used)); Q = (P[used] - [0, 1.60, 0]) * 6.4
    m.ground = False; m.add(Q, mp[ix], Mat('paint', '#d8b46a', .1, .7, .5), vn=N[used], smooth=180); m.cyl((0, -.55, 0), .62, .5, Mat('paint', '#d8b46a', .1, .8, .8), 'y', 20); m.col((0, .35, 0), (1.3, 1.9, 1.5))
ALL = {'plug0': plug, 'plug1': lambda m: plug(m, 10.5, 1, 5), 'plug2': lambda m: plug(m, 5.0, 2, 8), 'pumpraft': pumpraft, 'bunker': bunker, 'valve': valve, 'outlet': outlet, 'outlet_p': lambda m: outlet(m, True), 'floathead': floathead, 'net': net, 'limpet': limpet, 'quay': quay, 'pier': pier, 'gangway': gangway, 'warehouse': warehouse, 'searchlight': searchlight, 'beamlamp': beamlamp, 'lighthouse': lighthouse, 'littlebird': littlebird, 'blackhawk': blackhawk, 'chinook': chinook, 'rhib': rhib, 'gunboat': gunboat, 'minelayer': minelayer, 'destroyer': destroyer, 'freighter': freighter, 'crane': crane, 'ribbon': ribbon, 'tug': tug, 'dhow': dhow, 'seamine': seamine, 'buoy': buoy}
PACKS = {'canal': ['plug0', 'plug1', 'plug2', 'pumpraft', 'bunker', 'valve', 'outlet', 'outlet_p', 'floathead'], 'harbor': ['net', 'limpet', 'quay', 'pier', 'gangway', 'warehouse', 'searchlight', 'beamlamp', 'lighthouse'], 'helis': ['blackhawk', 'chinook'], 'bird': ['littlebird'], 'boats': ['rhib', 'gunboat'], 'ships': ['minelayer', 'destroyer', 'freighter', 'crane', 'dhow', 'seamine', 'buoy'], 'span': ['ribbon', 'tug']}
