"""Riyadh, the pumping station on the border, and one street in Detroit. Front doors face -Z."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from buildings import *
from vehicles import wheel, LAMP, RLMP, GRIL, BLK, hatch
from props import palm
AL = Mat('steel', '#8d9194', .7, .7, .3); FAB = lambda c: Mat('fabric', c, 0, 1, 0); PNT = lambda c, **k: Mat('paint', c, *(k.get('a', (0, .8, .5))), tint=k.get('tint', 0)); BRR = Mat('brick', '#9a5a48', 0, 1, .1); BRT = Mat('brick', '#b08a68', 0, 1, .1); WDW = Mat('planks', '#d8d2c4', 0, .9, .3, tint=1); SHG = Mat('corrugated', '#4a4642', 0, 1.2, .1, tint=1); LEAF = Mat('scrub', '#5f8a3c', 0, 1, 0, trans=1); GRA = Mat('concrete', '#8d8a82', 0, 1, .1)
def WIN(r, c='#26323a'): return Mat('flat', c, .5, .10, win=float(r))
def pane(m, ax, h, p, r, d=2):
    a, b, c, e = h; m.box(((a + c) / 2, (b + e) / 2, p) if ax == 'x' else (p, (b + e) / 2, (a + c) / 2), (c - a - .1, e - b - .1, .012) if ax == 'x' else (.012, e - b - .1, c - a - .1), WIN(r), b=0, d=d)
# ---- Riyadh
def hospital(m):
    """Four floors, two of them open: a lobby, a corridor of wards, and stairs at the back."""
    H = 3.6; X, Z = 18, 10; t = .3; A = SHP; rng = np.random.default_rng(12); W = [(-16.6, -14.2), (-12.6, -10.2), (-8.8, -7.0), (7.0, 8.8), (10.2, 12.6), (14.2, 16.6)]
    for f in range(2):
        y = f * H; fy = y + (.04 if f == 0 else .1); cy = y + H - .1; F = [(a, y + 1, b, y + 2.6) for a, b in W]; B = [(a, y + 1, b, y + 2.4) for a, b in W]; mid = [(-5.2, 0, -1.6, 2.9), (-1.2, 0, 1.2, 2.6), (1.6, 0, 5.2, 2.9)] if f == 0 else [(-5, y + .9, -1.4, y + 2.6), (1.4, y + .9, 5, y + 2.6)]; F[3:3] = mid
        if f == 0: B[3:3] = [(1.6, 0, 3.0, 2.3)]
        shell(m, -X, -Z, X, Z, y, y + H, t, A, INT, F, B, [(-.8, y + (0 if f == 0 else 1), .8, y + 2.4)], [(-.8, y + 1, .8, y + 2.4)])
        for h in F: frame(m, 'x', h, -Z, STL)
        for h in B: frame(m, 'x', h, Z)
        for h in W: pane(m, 'x', (h[0], y + 1, h[1], y + 2.6), -Z + .1, rng.random(), 1) if f else None
        if f == 0: m.slab(-X + .15, -.1, -Z + .15, X - .15, .04, Z - .15, TIL)
        else: m.slab(-X + .15, y - .1, -Z + .15, X - .15, y + .1, Z - .15, {'+y': TIL, '*': INT}, [(X - 3.3 - .15, Z - .15 + 2.6, X - .9 - .15, Z - .15 + 8.6)])
        d = lambda x: (x - .75, fy, x + .75, y + 2.3)
        for z in (-1.3, 1.3):
            for s in (-1, 1): a, b = sorted((s * 5.9, s * (X - .15))); wx(m, a, b, z, fy, cy, .14, INT, INT, [d(s * 8.2), d(s * 14.0)])
        wx(m, -5.9, 5.9, -1.3, fy, cy, .14, INT, INT, [(-4.6, fy, -1.0, y + 2.6), (1.0, fy, 4.6, y + 2.6)]); wx(m, -5.9, 5.9, 1.3, fy, cy, .14, INT, INT, [(-4.2, fy, -1.4, y + 2.6), d(3.4)])
        for x in (-11.4, -5.9, 5.9, 11.4):
            wz(m, -Z + .15, -1.3, x, fy, cy, .14, INT, INT, []); wz(m, 1.3, Z - .15, x, fy, cy, .14, INT, INT, [])
        for x in (-14, -8.5, 0, 8.5, 14): m.box((x, cy - .03, 0), (1.3, .05, .3), LIT, b=0, d=1)
    wz(m, 1.3, Z - .15, -.4, .04, 2 * H - .1, .14, INT, INT, []); stairs(m, -2.1, .04, 2.7, H + .1, 5.9, 2.2, CNW, 180, solid=False)
    y = 2 * H; m.slab(-X + .15, y - .1, -Z + .15, X - .15, y + .1, Z - .15, {'-y': INT, '*': CNW}); shell(m, -X, -Z, X, Z, y, y + 2 * H, t, A, INT); m.slab(-X, 4 * H - .2, -Z, X, 4 * H, Z, CNW)
    for f in (2, 3):
        for a, b in W + [(-5, -1.4), (1.4, 5)]:
            for sz in (-1, 1): pane(m, 'x', (a, f * H + 1, b, f * H + 2.6), sz * (Z + .012), rng.random(), 1); m.box(((a + b) / 2, f * H + .95, sz * (Z + .06)), (b - a + .2, .09, .16), CON, b=0, d=0)
        for z in (-6.5, -2, 2, 6.5):
            for sx in (-1, 1): pane(m, 'z', (z - 1, f * H + 1, z + 1, f * H + 2.6), sx * (X + .012), rng.random(), 1)
    parapet(m, -X - .1, -Z - .1, X + .1, Z + .1, 4 * H, .9, .25, A); m.box((0, 3.35, -Z - 2.4), (15, .35, 4.8), CON, b=.03, seg=1); m.col((0, 3.35, -Z - 2.4), (15, .35, 4.8)); [m.cyl((x, 1.6, -Z - 4.4), .16, 3.2, WHT, 'y', 14) or m.col((x, 1.6, -Z - 4.4), (.3, 3.2, .3)) for x in (-7, 7)]; m.box((0, 3.18, -Z - 2.4), (9, .03, .3), LIT, b=0, d=1); m.box((0, 13.0, -Z - .12), (3.2, 3.2, .16), WHT, b=.04, seg=1, d=1)
    R = Mat('flat', '#d02a22', 0, .4, 0, emis=1); m.cyl((0, 13.0, -Z - .24), 1.15, .05, R, 'z', 30, d=1); m.cyl((.42, 13.0, -Z - .255), .92, .05, WHT, 'z', 30, d=1); m.sock('sign', (0, 3.36, -Z - 4.84), (0, 0, -1)); [m.box((x, 4 * H + 1.2, 3), (3, 1.9, 2.4), STL, b=.05, seg=1, d=1) for x in (-9, 9)]; m.cyl((0, 4 * H + 1.4, 3), 1.4, 2.6, STL, 'y', 20, d=1)
def ambulance(m):
    car(m, PNT('#efece4', a=(.1, .5, .5)), 'van'); R = Mat('paint', '#c2281f', 0, .4, .1); [m.box((s * .965, 1.12, .35), (.03, .16, 3.4), R, b=0, d=1) for s in (-1, 1)]; [m.box((s * .3, 2.12, -.55), (.42, .13, .24), Mat('flat', c, 0, .3, 0, emis=1), b=.02, d=1) for s, c in ((-1, '#e03020'), (1, '#e03020'))]; [m.cyl((s * .97, 1.55, 1.0), .22, .03, R, 'x', 18, d=1) for s in (-1, 1)]
PANE = Mat('flat', '#0c1012', 0, .35, 0)
def flat4(m):
    """Three floors with two flats each around an open stairwell, and a roof worth holding."""
    H = 3.2; N = 3; X, Z = 8, 6; t = .3; rng = np.random.default_rng(4); top = H * N
    for f in range(N):
        y = f * H; F = [(-7.0, y + 1, -5.6, y + 2.3), (-4.0, y + 1, -2.6, y + 2.3), (2.6, y + 1, 4.0, y + 2.3), (5.6, y + 1, 7.0, y + 2.3)]; F.insert(2, (-.8, y, .8, y + 2.4) if f == 0 else (-.6, y + .9, .6, y + 2.3))
        if f: F[1] = (-4.2, y + .1, -2.4, y + 2.3); F[3] = (2.4, y + .1, 4.2, y + 2.3)
        B = [(-6.6, y + 1, -5.2, y + 2.3), (-3.8, y + 1, -2.6, y + 2.3), (2.6, y + 1, 3.8, y + 2.3), (5.2, y + 1, 6.6, y + 2.3)]; 
        if f == 0: B[1] = (-3.9, 0, -2.6, 2.25)
        S = [(-4.0, y + 1, -2.7, y + 2.3), (2.4, y + 1, 3.7, y + 2.3)]
        if m.lod == 2: # nobody can tell an open window from a dark one at this distance
            for z, s_, hs in ((-Z, -1, F), (Z, 1, B)): [m.add([(u, v, z + s_ * .17) for u, v in ((h[0], h[1]), (h[2], h[1]), (h[2], h[3]), (h[0], h[3]))], [(0, 1, 2, 3) if s_ > 0 else (3, 2, 1, 0)], PANE) for h in hs]
            for x, s_ in ((-X, -1), (X, 1)): [m.add([(x + s_ * .17, v, u) for u, v in ((h[0], h[1]), (h[2], h[1]), (h[2], h[3]), (h[0], h[3]))], [(3, 2, 1, 0) if s_ > 0 else (0, 1, 2, 3)], PANE) for h in S]
            for x in ((-3.3, 3.3) if f else ()): m.box((x, y + .01, -6.65), (3.2, .18, 1.0), CON, b=0); m.box((x, y + 1.02, -7.1), (3.2, .06, .06), STL, b=0)
            continue
        shell(m, -X, -Z, X, Z, y, y + H, t, PLA, INT, F, B, S, S)
        for h in F: frame(m, 'x', h, -Z, sill=-.16 if h[1] - y > .5 else None)
        for h in B: frame(m, 'x', h, Z, sill=.16 if h[1] - y > .5 else None)
        for h in S: frame(m, 'z', h, -X); frame(m, 'z', h, X)
        # floor with a hole for the stairs, and the inner walls
        if f == 0: m.slab(-7.85, -.1, -5.85, 7.85, .04, 5.85, TIL)
        else:
            m.slab(-7.85, y - .1, -5.85, 7.85, y + .1, 5.85, {'+y': TIL, '*': INT}, [(6.45, 7.35, 9.25, 11.55)])
        fy = y + (.04 if f == 0 else .1); cy = y + H - .1
        for sx in (-1, 1): wz(m, -5.85, 5.85, sx * 1.55, fy, cy, .16, INT, INT, [(-.48, fy, .85, y + 2.25)], d=1); 
        wx(m, -7.85, -1.63, -.6, fy, cy, .14, INT, INT, [(-6.8, fy, -5.4, y + 2.2)], d=1); wx(m, 1.63, 7.85, -.6, fy, cy, .14, INT, INT, [(5.4, fy, 6.8, y + 2.2)], d=1); wz(m, -.5, 5.85, -4.7 if f % 2 else 4.7, fy, cy, .12, INT, INT, [(1.2, fy, 2.6, y + 2.2)], d=1)
        stairs(m, -.72, fy, 1.45, y + 1.6, 2.6, 1.36, CNW, 180, rail=False, solid=f == 0); m.slab(-1.45, y + 1.42, 4.05, 1.45, y + 1.6, 5.6, CNW); stairs(m, .72, y + 1.6, 4.05, y + H + .1, 2.6, 1.36, CNW, 0, rail=False, solid=False); m.box((0, y + 1.7, 2.75), (.06, 1.0, 2.5), STL, r=(0, 0, 0), b=0, d=1)
        if f:
            for x in (-3.3, 3.3):
                m.slab(x - 1.6, y - .08, -7.15, x + 1.6, y + .1, -6.15, CON); m.box((x, y + 1.02, -7.1), (3.2, .06, .06), STL, b=0, d=1); m.col((x, y + .55, -7.1), (3.2, 1.0, .08)); [m.box((x + q, y + .55, -7.1), (.03, .95, .03), STL, b=0, d=0) for q in np.linspace(-1.55, 1.55, 14)]
                for q in (-1.57, 1.57): m.box((x + q, y + .55, -6.62), (.04, .95, .95), STL, b=0, d=1)
            ac(m, (7.4, y + .5, -6.32)); ac(m, (-7.35, y + .4, -6.32))
    if m.lod == 2: E, G = X + .15, Z + .15; [m.slab(*q, PLA, cell=1.1, faces=(n,)) for n, q in (('-z', (-E, 0, -G, E, top, -G + .3)), ('+z', (-E, 0, G - .3, E, top, G)), ('-x', (-E, 0, -G, -E + .3, top, G)), ('+x', (E - .3, 0, -G, E, top, G)))]
    # roof
    m.slab(-8.2, top, -6.2, 8.2, top + .25, 6.2, {'-y': INT, '*': CNW}, [(6.8, 7.65, 9.6, 11.9)]); parapet(m, -8.2, -6.2, 8.2, 6.2, top + .25, .95, .2, PLA)
    shell(m, -1.75, 1.2, 1.75, 5.9, top + .25, top + 2.9, .2, PLA, INT, [(-.35, top + .25, 1.35, top + 2.35)]); m.slab(-2.0, top + 2.9, 1.0, 2.0, top + 3.1, 6.1, CNW); 
    for p in ((-5.8, top + .25, 3.2), (-4.4, top + .25, 3.4), (5.6, top + .25, -3.4)): tank(m, p)
    for x, z in ((4.6, 3.6), (-3.2, -4.2), (6.6, 2.0)): m.cyl((x, top + 1.1, z), .5, .05, WHT, 'y', 16, r=(50, 40, 0), d=0); m.box((x, top + .7, z), (.05, .8, .05), STL, b=0, d=0)
    m.box((0, 2.75, -6.55), (3.0, .12, 1.0), CON, b=.02, d=1); m.sock('sign', (0, 3.0, -6.2), (0, 0, -1))
SHP = Mat('plaster', '#cdbb9c', 0, 1, .25, tint=1)
def shops(m):
    """Three small shops under one roof. Some shutters are down, the back doors lead to the alley."""
    X, Z, H = 9, 4.2, 3.7; F = [(-8.5, 0, -3.5, 2.9), (-2.5, 0, 2.5, 2.9), (3.5, 0, 8.5, 2.9)]; B = [(-7.2, 0, -5.9, 2.2), (-.65, 0, .65, 2.2), (5.9, 0, 7.2, 2.2)]; shell(m, -X, -Z, X, Z, 0, H, .3, SHP, INT, F, B); m.slab(-8.85, -.1, -4.35, 8.85, .04, 4.05, TIL)
    for x in (-3, 3): wz(m, -4.05, 4.05, x, .04, H, .18, INT, INT, [(1.4, .04, 2.8, 2.2)])
    m.slab(-9.2, H, -4.4, 9.2, H + .25, 4.4, {'-y': INT, '*': CNW}); parapet(m, -9.2, -4.4, 9.2, 4.4, H + .25, .8, .2, SHP)
    for i, h in enumerate(F):
        frame(m, 'x', h, -Z, STL); c = (h[0] + h[2]) / 2; dn = (.0, .55, .25)[i]; m.box((c, 2.9 - .2 - 1.35 * dn, -Z + .08), (4.95, .4 + 2.7 * dn, .05), COR, b=0); m.col((c, 2.9 - .2 - 1.35 * dn, -Z + .08), (4.95, .4 + 2.7 * dn, .06)); m.box((c, 3.35, -Z - .2), (5.2, .8, .12), PNT(('#1f5a4a', '#8a2a22', '#24406a')[i]), b=.02, seg=1); m.sock(f'sign{i}', (c, 3.35, -Z - .28), (0, 0, -1))
        m.box((c, 2.95, -Z - .8), (5.2, .05, 1.3), FAB(('#8a2a22', '#a8823a', '#2f5a4a')[i]), r=(-14, 0, 0), b=0, d=1); m.box((c, 2.9, .4), (1.2, .06, .3), LIT, b=0, d=1)
    for x in (-6, 0, 6): ac(m, (x + 1.8, 2.7, 4.42), 180)
def goods(m, seed):
    rng = np.random.default_rng(seed); cs = ['#b8432f', '#d9a92e', '#2f6a8a', '#e0dccf', '#3f7a4a', '#8a4a7a', '#c97a2e']
    return lambda x0, x1, y, z, h=.26: [m.box((x, y + hh / 2, z + rng.uniform(-.05, .05)), (w * .92, hh, .22), PNT(cs[rng.integers(len(cs))]), b=.01, seg=1, d=0) for x, w, hh in [(x0 + (i + .5) * (x1 - x0) / 7, (x1 - x0) / 7, rng.uniform(.5, 1) * h) for i in range(7)]]
def shelf(m):
    m.box((0, 1.0, .2), (2.0, 2.0, .04), WHT, b=.01, seg=1); [m.box((x, 1.0, 0), (.04, 2.0, .42), STL, b=0) for x in (-1, 1)]; g = goods(m, 7)
    for y in (.12, .6, 1.08, 1.56): m.box((0, y, 0), (2.0, .03, .42), WHT, b=0); g(-.95, .95, y + .02, -.02)
    m.col((0, 1.0, 0), (2.04, 2.0, .44))
def counter(m): m.box((0, .5, 0), (2.4, 1.0, .6), WOD, b=.02, seg=1); m.box((0, 1.02, 0), (2.5, .05, .7), MRB, b=.01, seg=1); m.box((.7, 1.2, .05), (.34, .32, .3), DRK, b=.03, seg=1, d=1); m.col((0, .52, 0), (2.5, 1.04, .7))
def yardwall(m): m.slab(-2, 0, -.12, 2, 2.3, .12, PLA); m.box((0, 2.34, 0), (4.0, .1, .34), CON, b=.02, seg=1); m.box((-2, 1.2, 0), (.3, 2.5, .34), PLA, b=.02, seg=1, d=1)
def yardgate(m):
    [m.box((x, 1.3, 0), (.42, 2.6, .42), PLA, b=.02, seg=1) or m.col((x, 1.3, 0), (.42, 2.6, .42)) or m.box((x, 2.65, 0), (.52, .1, .52), CON, b=.01, seg=1) for x in (-1.79, 1.79)]; G = PNT('#2f6b4e'); 
    for s, a in ((-1, 74), (1, -80)):
        with m.at(s * 1.56, 0, 0, 0, a, 0): m.box((-s * .74, 1.15, 0), (1.46, 2.1, .05), G, b=.01, seg=1); m.col((-s * .74, 1.15, 0), (1.46, 2.1, .06)); [m.box((-s * (.2 + i * .27), 1.15, -.035), (.03, 2.0, .02), STL, b=0, d=0) for i in range(5)]; m.ball((-s * 1.3, 1.1, -.06), .045, GLD, 8, d=1)
def lemon(m):
    rng = np.random.default_rng(12); m.lathe([(.42, 0), (.55, .55), (.48, .56), (.40, .45)], Mat('brick', '#a86a48', 0, 1, .2), seg=18); m.col((0, .3, 0), (.9, .6, .9)); m.tube([(0, .45, 0), (.04, 1.0, .03), (-.03, 1.6, 0)], .06, Mat('planks', '#6b5236', 0, 1, 0), 8, d=2)
    n = (60, 24, 9)[m.lod]
    for i in range(n):
        d = rng.normal(size=3); d /= np.linalg.norm(d); p = np.array([0, 2.0, 0]) + d * np.array([.85, .7, .85]) * rng.uniform(.55, 1); s = (.34, .5, .85)[m.lod]; a = rng.normal(size=3); a /= np.linalg.norm(a); b = np.cross(a, d); b /= np.linalg.norm(b) + 1e-6; q = [p + a * s * .5, p + b * s * .4, p - a * s * .5, p - b * s * .4]; m.add(q, [(0, 1, 2, 3), (3, 2, 1, 0)], LEAF.c('#4f7a34' if i % 3 else '#6d9440'), smooth=180, vn=np.tile(d, (4, 1)))
    for i in range(14): d = rng.normal(size=3); d /= np.linalg.norm(d); d[1] = -abs(d[1]) * .5; m.ball(tuple(np.array([0, 2.0, 0]) + d * np.array([.82, .7, .82])), .055, PNT('#e8c22e'), 8, d=1)
def ceil(m): m.cyl((0, -.05, 0), .16, .1, WHT, 'y', 16); m.cyl((0, -.13, 0), .14, .06, LIT, 'y', 16)
def lantern(m): m.cyl((0, .03, 0), .11, .06, STL, 'y', 14); m.cyl((0, .2, 0), .075, .26, LIT.c('#ffb35a'), 'y', 12); m.cyl((0, .36, 0), .10, .05, STL, 'y', 14); m.tube([(-.09, .06, 0), (-.12, .3, 0), (0, .48, 0), (.12, .3, 0), (.09, .06, 0)], .007, STL, 5, d=1)
def sofa(m):
    C = FAB('#7a3a34'); m.box((0, .22, 0), (2.2, .34, .85), C, b=.05, seg=2); m.box((0, .62, .36), (2.2, .62, .2), C, b=.06, seg=2); [m.box((x, .48, 0), (.2, .3, .85), C, b=.05, seg=2) for x in (-1.0, 1.0)]; [m.box((x, .46, -.05), (.86, .16, .68), C.c('#8a463e'), b=.05, seg=2, d=1) for x in (-.45, .45)]; [m.box((x, .68, .16), (.36, .34, .14), FAB('#d0a860'), r=(-16, 0, 8), b=.05, seg=2, d=1) for x in (-.6,)]; m.col((0, .3, 0), (2.2, .6, .85)); m.col((0, .62, .36), (2.2, .64, .2))
def rug(m): C = FAB('#7d2a26'); m.box((0, .012, 0), (3.0, .02, 2.0), C, b=0); m.box((0, .024, 0), (2.7, .004, 1.7), FAB('#c9a468'), b=0, d=1); m.box((0, .027, 0), (2.5, .004, 1.5), FAB('#5a1f24'), b=0, d=1); [m.box((x, .031, 0), (.42, .003, .42), FAB('#c9a468'), r=(0, 45, 0), b=0, d=0) for x in (-.8, 0, .8)]
def bed(m): m.box((0, .25, 0), (1.5, .3, 2.0), WOD, b=.02, seg=1); m.box((0, .47, 0), (1.44, .2, 1.94), FAB('#e2dccb'), b=.05, seg=2); m.box((0, .56, .3), (1.5, .08, 1.35), FAB('#3f5a74'), b=.03, seg=2); [m.box((x, .62, -.72), (.6, .14, .36), FAB('#f0ece0'), b=.05, seg=2, d=1) for x in (-.36, .36)]; m.box((0, .7, -1.0), (1.5, .8, .06), WOD, b=.02, seg=1); m.col((0, .3, 0), (1.5, .62, 2.0))
def tv(m): m.box((0, .28, .05), (1.5, .5, .45), WOD, b=.02, seg=1); m.box((0, .92, 0), (1.15, .68, .07), DRK, b=.015, seg=1); m.box((0, .92, -.04), (1.07, .60, .01), LIT.c('#4a6a9a'), b=0); m.col((0, .5, .02), (1.5, 1.0, .45))
def fridge(m): m.box((0, .92, 0), (.75, 1.84, .7), WHT, b=.04, seg=2); m.box((0, 1.2, -.355), (.72, .012, .01), DRK, b=0, d=1); m.box((-.3, 1.35, -.38), (.03, .3, .04), STL, b=.01, seg=1, d=1); m.col((0, .92, 0), (.75, 1.84, .7))
def bags(m): rng = np.random.default_rng(2); [m.box((x, h / 2, z), (w, h, d), FAB(c), r=(0, a, 0), b=.05, seg=2) for x, z, w, h, d, c, a in ((0, 0, .7, .5, .3, '#4a3a5a', 10), (.55, .2, .5, .7, .28, '#7a2f2a', -20), (-.6, .15, .55, .4, .4, '#3a5a4a', 35), (.1, .5, .6, .34, .45, '#a08a5a', 70))]; m.col((0, .3, .2), (1.6, .6, .8))
def trafficlight(m): m.cyl((0, 2.8, 0), .08, 5.6, STL, 'y', 10, r2=.06); m.tube([(0, 5.4, 0), (0, 5.9, -.6), (0, 5.9, -4.2)], .05, STL, 7); [(m.box((0, 5.45, z), (.34, .95, .26), DRK, b=.03, seg=1), [m.cyl((-.18, 5.75 - i * .3, z), .1, .03, LIT.c(c) if i == 2 else Mat('flat', c, 0, .4, 0), 'x', 12, d=1) for i, c in enumerate(('#5a1410', '#5a4410', '#30e070'))]) for z in (-2.6, -4.1)]; m.box((-.02, 2.2, 0), (.3, .8, .3), DRK, b=.03, seg=1, d=1); m.lathe([(.2, 0), (.2, .25), (.09, .5)], CON, seg=12, d=1); m.col((0, 1.5, 0), (.2, 3, .2))
def dumpster(m): C = PNT('#3f6a4a', tint=1); m.box((0, .72, 0), (1.8, 1.1, 1.0), C, taper=(1.08, 1.12), b=.02, seg=1); m.box((0, 1.32, .06), (1.95, .06, 1.1), DRK, r=(6, 0, 0), b=.02, seg=1); [m.cyl((x, .1, z), .1, .08, BLK, 'x', 10, d=1) for x in (-.7, .7) for z in (-.35, .35)]; m.col((0, .7, 0), (1.9, 1.3, 1.1))
def curb(m): m.box((0, .06, 0), (8.0, .20, .32), CON, b=.03 if m.lod < 1 else 0, seg=1)
def kiosk(m): A = PNT('#b8c4c0', tint=1); m.box((0, 1.3, 0), (3.0, 2.6, 2.2), A, b=.05, seg=1); m.box((0, 1.65, -1.12), (2.4, 1.0, .03), LIT.c('#ffe2ae'), b=0); m.box((0, 1.05, -1.25), (2.6, .06, .4), AL, b=0, d=1); m.box((0, 2.35, -1.5), (3.0, .05, .9), FAB('#2f5a4a'), r=(-14, 0, 0), b=0, d=1); m.box((0, 2.75, 0), (3.2, .2, 2.4), CON, b=.03, seg=1, d=1); m.box((-.7, 1.35, -1.2), (.5, .4, .2), PNT('#c9782a'), b=.02, seg=1, d=0); m.box((.6, 1.3, -1.2), (.7, .3, .2), PNT('#4a6a9a'), b=.02, seg=1, d=0); m.col((0, 1.35, 0), (3.0, 2.7, 2.2))
def powerbox(m): m.box((0, .8, 0), (1.6, 1.5, .7), PNT('#7f8a80'), b=.03, seg=1); m.box((0, .8, -.36), (.03, 1.3, .02), BLK, b=0, d=0); m.box((-.4, 1.1, -.365), (.3, .3, .01), Mat('flat', '#e0b52a', 0, .5, 0), b=0, d=0); m.box((0, .06, 0), (1.8, .14, .9), CON, b=0); m.col((0, .8, 0), (1.6, 1.6, .7))
def busstop(m): [m.box((x, 1.25, .7), (.08, 2.5, .08), AL, b=0) for x in (-1.9, 1.9)]; m.box((0, 2.55, 0), (4.2, .1, 1.7), AL, b=.02, seg=1); m.box((0, 1.3, .72), (3.7, 1.9, .03), Mat('flat', '#8fa6a8', .4, .1, 0), b=0); m.box((0, 2.47, 0), (3.6, .04, .3), LIT.c('#dff2ff'), b=0, d=1); m.box((0, .48, .4), (2.6, .06, .4), AL, b=.01, seg=1); [m.box((x, .24, .4), (.06, .48, .3), AL, b=0, d=1) for x in (-1, 1)]; m.col((0, 1.25, .72), (3.8, 2.5, .08)); m.sock('sign', (1.95, 1.35, -.1), (1, 0, 0))
def car(m, A, kind):
    m.smooth = 34
    if kind == 'suv': L, W, r = 4.7, 1.86, .38; body = [(-2.3, .5), (-2.33, .98), (-2.1, 1.08), (-1.15, 1.14), (2.25, 1.14), (2.34, .9), (2.3, .5), (1.9, .42), (-1.9, .42)]; cab = [(-1.2, 1.12), (-.55, 1.72), (2.0, 1.74), (2.24, 1.12)]; ax = (-1.45, 1.45); roof = (-.6, 2.05, 1.72)
    elif kind == 'van': L, W, r = 5.0, 1.9, .36; body = [(-2.4, .45), (-2.45, .95), (-2.1, 1.15), (2.45, 1.15), (2.5, .45), (2.0, .38), (-2.0, .38)]; cab = [(-2.05, 1.13), (-1.35, 2.0), (2.42, 2.05), (2.48, 1.13)]; ax = (-1.6, 1.5); roof = (-1.4, 2.45, 2.02)
    else: L, W, r = 4.5, 1.76, .33; body = [(-2.2, .45), (-2.24, .78), (-2.05, .90), (-.95, .98), (1.55, .98), (2.18, .92), (2.24, .5), (1.8, .36), (-1.8, .36)]; cab = [(-1.0, .96), (-.32, 1.42), (.95, 1.42), (1.62, .96)]; ax = (-1.38, 1.35); roof = (-.36, 1.0, 1.43)
    glass = GLS if A is not BURNT else DRK; m.prism(body, W - .04, A, b=.06, seg=2); m.prism(cab, W - .28 if kind != 'van' else W - .12, glass if kind != 'van' else A, b=.05, seg=2); m.box((0, roof[2], (roof[0] + roof[1]) / 2), (W - .36 if kind != 'van' else W - .18, .07, roof[1] - roof[0]), A, b=.03, seg=1)
    if kind == 'van': m.box((0, 1.62, -1.72), (W - .3, .62, .05), GLS, r=(-38, 0, 0), b=0); [m.box((s * (W / 2 - .055), 1.55, -1.0), (.03, .5, .9), GLS, b=0) for s in (-1, 1)]
    for sx in both(m):
        if kind != 'van': m.box((W / 2 - .15, (cab[0][1] + cab[1][1]) / 2, .3), (.05, cab[1][1] - cab[0][1], .07), A, r=(0, 0, 8), b=0, d=1); kind == 'suv' and m.box((W / 2 - .15, 1.43, 1.4), (.05, .6, .08), A, r=(0, 0, 8), b=0, d=1)
        m.box((W / 2 - .28, body[1][1] - .08, body[1][0] - .0), (.38, .14, .06), LAMP, b=.03, d=1); m.box((W / 2 - .22, .84, -body[1][0] + .02), (.30, .14, .05), RLMP, b=.02, d=1); m.box((W / 2 + .04, body[2][1] + .1, -.75 if kind != 'van' else -1.5), (.14, .12, .1), A, b=.02, seg=1, d=1); m.box((W / 2 - .015, .80, .15), (.02, .02, .16), AL, b=0, d=0)
        for z in ax: m.cyl((W / 2 - .13, r, z), r, .22, TYRE_, 'x', (20, 14, 8)[m.lod], b=.03); m.cyl((W / 2 - .02, r, z), r * .62, .03, AL, 'x', 14, d=1)
    m.box((0, .62, -L / 2 - .02), (.9, .12, .03), GRIL, b=0, d=1); h = cab[1][1]; m.col((0, .72, 0), (W, .8, L)); m.col((0, h * .5 + .4, (cab[0][0] + cab[3][0]) / 2 + .1), (W - .25, h - .8, (cab[3][0] - cab[0][0]) * .78))
TYRE_ = Mat('polymer', '#1d1c1b', 0, 1.1, 0); BURNT = Mat('rust', '#4a3a32', .1, 1.2, .4)
def bus(m):
    A = PNT('#e4ddc8', tint=1); m.box((0, 1.75, 0), (2.5, 2.7, 11.4), A, b=.12, seg=2); m.box((0, 2.2, 0), (2.53, .95, 10.6), GLS, b=0); [m.box((s * 1.27, 2.2, z), (.03, .97, .12), A, b=0, d=1) for s in (-1, 1) for z in np.linspace(-5.2, 5.2, 9)]; m.box((0, 2.1, -5.72), (2.2, 1.3, .05), GLS, b=.02); m.box((0, 2.95, -5.71), (1.6, .3, .06), LIT.c('#ffb84a'), b=0, d=1); m.box((0, 1.05, 0), (2.54, .3, 11.42), PNT('#2f7a5a'), b=0, d=1); m.box((0, .7, -5.74), (2.2, .3, .08), DRK, b=.02, seg=1, d=1)
    for sx in both(m): [m.cyl((1.08, .5, z), .5, .3, TYRE_, 'x', (20, 14, 8)[m.lod], b=.04) or m.cyl((1.24, .5, z), .28, .03, AL, 'x', 14, d=1) for z in (-3.6, 3.4)]; m.box((.9, .95, -5.73), (.4, .2, .06), LAMP, b=.03, d=1); m.box((1.0, 1.1, 5.72), (.25, .4, .05), RLMP, b=.02, d=1)
    m.box((0, 3.2, 1.2), (1.6, .22, 2.6), WHT, b=.05, seg=1, d=1); m.col((0, 1.7, 0), (2.5, 2.8, 11.4)); m.col((0, .5, 0), (2.2, .8, 10.8))
def bridge(m):
    """20 m of road deck along Z. The road surface is at y = 0, the piers reach 12 m down."""
    m.slab(-7, -.55, -10, 7, 0, 10, {'+y': Mat('asphalt', '#6d6a64', 0, 1, 0), '*': CNW}, cell=2.5); [m.box((x, -1.1, 0), (.7, 1.2, 20), CON, b=.03, seg=1) for x in (-5, -1.7, 1.7, 5)]
    for sx in both(m): m.box((6.75, .45, 0), (.4, .9, 20), CNW, b=.04, seg=1); m.col((6.75, .45, 0), (.4, .95, 20)); m.box((6.75, 1.12, 0), (.08, .08, 20), STL, b=0, d=1); [m.box((6.75, 1.0, z), (.06, .3, .06), STL, b=0, d=0) for z in np.linspace(-9, 9, 10)]; m.box((6.0, .06, 0), (1.1, .12, 20), CON, b=.02, seg=1); m.box((3.0, .008, 0), (.12, .012, 20), WHT, b=0, d=1)
    [m.box((0, .008, z), (.12, .012, 2.4), WHT, b=0, d=1) for z in (-7.5, -2.5, 2.5, 7.5)]; m.box((0, -2.1, 0), (12.6, .9, 1.6), CON, b=.05, seg=1); [m.cyl((x, -7.2, 0), .65, 9.6, CNW, 'y', 18) or m.col((x, -7.2, 0), (1.2, 9.6, 1.2)) for x in (-4, 4)]; m.col((0, -2.1, 0), (12.6, .9, 1.6))
def landmark(m):
    """A tower to steer by. The opening at the top is generous."""
    H = 150; n = (14, 8, 4)[m.lod]; rng = np.random.default_rng(8); C = Mat('concpanel', '#9fb0b8', .3, .35, 0)
    def w(y): return 15 - 5.5 * (y / H) ** 2
    ys = np.linspace(0, H, n + 1)
    for a, b in zip(ys, ys[1:]):
        for sx in ((-1, 1) if a > H * .70 else (0,)):
            W, W2 = w(a), w(b); 
            if sx: k = lambda y: 9 * math.sin(math.pi * min(1, (y - H * .70) / (H * .26))) ** .7 * .8 if y < H * .965 else 0; x0, x1 = k(a + .01), k(b); V = [(sx * x0, a, -7), (sx * W, a, -7), (sx * W2, b, -7), (sx * x1, b, -7), (sx * x0, a, 7), (sx * W, a, 7), (sx * W2, b, 7), (sx * x1, b, 7)]
            else: V = [(-W, a, -8), (W, a, -8), (W2, b, -8), (-W2, b, -8), (-W, a, 8), (W, a, 8), (W2, b, 8), (-W2, b, 8)]
            F = [(0, 1, 2, 3), (5, 4, 7, 6), (1, 5, 6, 2), (4, 0, 3, 7), (3, 2, 6, 7), (0, 4, 5, 1)]; F = [f[::-1] for f in F] if sx >= 0 else F; m.add(V, F, C, smooth=20)
    if m.lod < 2:
        for y in np.arange(6, H * .69, 5.0):
            W = w(y) - .6; k = 7
            for i in range(k):
                for z in (-8.06, 8.06): m.box((-W + (i + .5) * 2 * W / k, y, z), (2 * W / k * .84, 2.6, .05), WIN(rng.random()), b=0)
    m.box((0, 2.5, 0), (40, 5, 26), CNW, b=.1, seg=1); m.col((0, H / 2, 0), (28, H, 16)); m.col((0, 2.5, 0), (40, 5, 26))
# ---- pumping station and pipeline
def pipeline(m):
    P = PNT('#cfc6b0', a=(.1, .85, .6), tint=1); m.cyl((0, 1.35, 0), .62, 12, P, 'x', (24, 14, 8)[m.lod], b=0, cap=False); [m.cyl((x, 1.35, 0), .72, .12, P, 'x', (24, 14, 8)[m.lod], d=1) for x in (-5.9, 5.9)]
    for x in (-3, 3): m.box((x, .4, 0), (.5, .8, 1.5), CNW, b=.04, seg=1); m.lathe([(.66, -.15), (.7, -.15), (.7, .15), (.66, .15)], STL, (x, 1.35, 0), 'x', 20, d=1); m.col((x, .4, 0), (.5, .8, 1.5))
    m.col((0, 1.35, 0), (12, 1.05, 1.15))
def pipejoin(m):
    P = PNT('#cfc6b0', a=(.1, .85, .6), tint=1); m.cyl((0, 1.35, 0), .62, 5, P, 'x', 24, b=0, cap=False); [m.cyl((x, 1.35, 0), .78, .1, P, 'x', 24, d=1) for x in (-1.4, -1.2, 1.2, 1.4)]; m.ball((0, 1.35, 0), .86, PNT('#a8432e'), 20); m.cyl((0, 2.5, 0), .1, 1.4, STL, 'y', 10); m.lathe([(.46, -.03), (.52, 0), (.46, .03), (.42, 0)], PNT('#a8432e'), (0, 3.15, 0), seg=24); [m.box((0, 3.15, 0), (.92, .04, .05), STL, r=(0, a, 0), b=0, d=1) for a in (0, 60, 120)]; m.box((0, .35, 0), (2.0, .7, 1.6), CNW, b=.05, seg=1); m.col((0, 1.1, 0), (2.4, 2.2, 1.7)); m.col((0, 1.35, 0), (5, 1.1, 1.15))
def pipearch(m):
    """Lifts the pipe over a road. Eight metres of room underneath, five high."""
    P = PNT('#cfc6b0', a=(.1, .85, .6), tint=1); m.tube([(-8, 1.35, 0), (-6.6, 1.35, 0), (-5.9, 1.9, 0), (-5.6, 2.8, 0), (-5.6, 5.0, 0), (-5.3, 5.9, 0), (-4.4, 6.3, 0), (4.4, 6.3, 0), (5.3, 5.9, 0), (5.6, 5.0, 0), (5.6, 2.8, 0), (5.9, 1.9, 0), (6.6, 1.35, 0), (8, 1.35, 0)], .62, P, (20, 12, 7)[m.lod], d=2)
    for x in (-4.6, 4.6): [m.box((x, 2.9, z), (.25, 5.8, .25), STL, b=.02, seg=1) for z in (-.8, .8)]; [m.box((x, y, 0), (.12, .12, 1.7), STL, b=0, d=1) for y in (1.5, 3.2, 5.0)]; m.box((x, .15, 0), (1.0, .3, 2.4), CNW, b=.03, seg=1, d=1); m.col((x - math.copysign(.5, -x), 3, 0), (1.7, 6, 1.9))
    m.box((0, 6.95, .0), (9, .06, .5), STL, b=0, d=1); m.box((0, 5.45, -.7), (3.2, .55, .05), PNT('#d9b23a'), b=0, d=1); m.col((0, 6.3, 0), (11, 1.3, 1.2)); [m.col((s * 7.2, 1.35, 0), (1.8, 1.2, 1.2)) for s in (-1, 1)]
def pumphall(m):
    X, Z, H = 13, 7, 7.2; F = [(-10.5, 0, -6.5, 4.6), (-2.6, 3.6, 2.6, 5.4), (6.5, 0, 10.5, 4.6)]; B = [(-9.4, 3.6, -6, 5.4), (-1.0, 0, 1.0, 2.5), (6, 3.6, 9.4, 5.4)]; S = [(-.9, 0, .9, 2.5), (3.2, 3.6, 5.6, 5.2)]; shell(m, -X, -Z, X, Z, 0, H, .35, CPN, INT, F, B, S, S, cell=1.8); m.slab(-12.8, -.1, -6.8, 12.8, .03, 6.8, CON, cell=2.5)
    for h in F + B: frame(m, 'x', h, -Z if h in F else Z, STL, None)
    [m.box((0, H + .55 - abs(s) * 0, s * 3.75), (27, .14, 7.9), COR, r=(s * 8.5, 0, 0), b=.01, seg=1) or m.col((0, H + .55, s * 3.75), (27, .16, 7.9), (s * 8.5, 0, 0)) for s in (-1, 1)]; [m.poly([(x, H, -7), (x, H, 7), (x, H + 1.1, 0), (x + .2, H, -7), (x + .2, H, 7), (x + .2, H + 1.1, 0)], [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], CPN) for x in (-13.1, 12.9)]
    for x in (-7.5, 0, 7.5):
        m.box((x, .25, 1.0), (4.6, .5, 2.6), CNW, b=.04, seg=1); m.cyl((x - 1.0, 1.35, 1.0), .75, 2.0, PNT('#3f6a5a'), 'x', 24, b=.08); m.cyl((x + .9, 1.35, 1.0), .6, 1.4, PNT('#a8432e'), 'x', 24, b=.06); m.cyl((x, 1.35, 1.0), .16, 3.6, STL, 'x', 12); m.tube([(x + .9, 1.9, 1.0), (x + .9, 3.2, 1.0), (x + .9, 3.6, 1.6), (x + .9, 3.6, 6.8)], .3, PNT('#cfc6b0'), 14, d=2); m.col((x, 1.0, 1.0), (4.6, 2.0, 2.2)); [m.box((x + q, 1.35, 1.0), (.05, 1.56, 1.56), PNT('#3f6a5a'), b=0, d=0) for q in np.linspace(-1.9, -.2, 7)]
    # catwalk along the back with stairs at one end
    m.slab(-12.8, 3.05, 4.9, 9.2, 3.2, 6.8, STL, cell=2.5); stairs(m, 12.2 - .1, .03, 5.9, 3.2, 5.0, 1.4, STL, 0, solid=False) if False else None
    with m.at(12.3, .03, 5.85, 0, 90, 0): stairs(m, 0, 0, 0, 3.17, 3.2, 1.6, STL, 0, solid=False)
    m.box((-1.8, 4.2, 4.95), (22, .05, .05), STL, b=0, d=1); m.col((-1.8, 3.7, 4.95), (22, 1.0, .08)); [m.box((x, 3.7, 4.95), (.05, 1.0, .05), STL, b=0, d=1) for x in np.linspace(-12.5, 9, 14)]; [m.box((x, 1.5, 5.1), (.18, 3.1, .18), STL, b=0) or m.col((x, 1.5, 5.1), (.2, 3.1, .2)) for x in (-9, -3, 3, 9)]
    [m.box((x, 7.0, 0), (.25, .5, 13.6), STL, b=0, d=1) for x in (-8, -3, 3, 8)]; [m.box((x, 6.6, -2), (1.8, .08, .4), LIT, b=0, d=1) for x in (-7, 0, 7)]; m.sock('sign', (0, 6.3, -7.3), (0, 0, -1))
def pillbox(m):
    shell(m, -2.8, -2.4, 2.8, 2.4, 0, 2.4, .5, CNW, CON, [(-2.0, 1.15, 2.0, 1.65)], [(-.7, 0, .7, 2.0)], [(-1.4, 1.15, 1.4, 1.65)], [(-1.4, 1.15, 1.4, 1.65)]); m.slab(-3.1, 2.4, -2.7, 3.1, 2.95, 2.7, CNW); m.slab(-2.3, -.1, -1.9, 2.3, .03, 1.9, CON); m.box((0, 2.0, 3.6), (2.6, .3, .1), CNW, b=.02, seg=1, d=1)
def hedgehog(m): [m.box((0, .62, 0), (.16, .16, 2.0), RST, r=r, b=.01, seg=1) for r in ((45, 0, 0), (45, 120, 0), (45, 240, 0))]; m.col((0, .5, 0), (1.0, 1.0, 1.0))
def flare(m): m.cyl((0, 14, 0), .32, 28, STL, 'y', 14, r2=.22); [m.tube([(0, 24, 0), (math.cos(a) * 11, 0, math.sin(a) * 11)], .025, STL, 4, d=1) for a in (0, 2.09, 4.19)]; m.lathe([(.24, 0), (.5, .8), (.5, 1.6), (.44, 1.6), (.4, .8)], RST, (0, 27.6, 0), seg=16); m.box((0, .4, 0), (2.4, .8, 2.4), CNW, b=.04, seg=1); m.col((0, 14, 0), (.7, 28, .7)); m.col((0, .4, 0), (2.4, .8, 2.4)); m.sock('top', (0, 29.4, 0))
# ---- Detroit
def gable(m, w, d, y, h, over, mat, wall):
    a = math.degrees(math.atan2(h, d / 2)); L = math.hypot(h, d / 2) + over
    for s in (-1, 1): m.box((0, y + h / 2 - over * .18, s * (d / 4 + over * .32)), (w + .7, .14, L), mat, r=(s * a, 0, 0), b=.01, seg=1)
    for x in (-w / 2, w / 2 - .25): m.poly([(x, y, -d / 2), (x, y, d / 2), (x, y + h, 0), (x + .25, y, -d / 2), (x + .25, y, d / 2), (x + .25, y + h, 0)], [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], wall)
    m.col((0, y + h * .4, 0), (w, h * .8, d * .55))
def window(m, x, y, z, w, h, r, s=-1, ax='x', trim=WHT):
    p = (lambda a, b, c: (x + a, y + b, z + s * c)) if ax == 'x' else (lambda a, b, c: (x + s * c, y + b, z + a)); q = (lambda a, b, c: (a, b, c)) if ax == 'x' else (lambda a, b, c: (c, b, a))
    m.box(p(0, 0, .03), q(w, h, .06), WIN(r), b=0); m.box(p(0, h / 2 + .06, .06), q(w + .24, .12, .12), trim, b=0, d=1); m.box(p(0, -h / 2 - .06, .08), q(w + .3, .1, .18), trim, b=0, d=1); [m.box(p(a, 0, .05), q(.08, h, .1), trim, b=0, d=1) for a in (-w / 2, w / 2)]; m.box(p(0, 0, .06), q(w, .05, .06), trim, b=0, d=1)
def dhouse(m, wall, two, seed, trim=WHT):
    """A Detroit house with a porch. The front door stands open on some of them, the inside stays private."""
    rng = np.random.default_rng(seed); W, D, H = 7.6, 10, 6.0 if two else 3.4; m.box((0, .3, 0), (W + .1, .6, D + .1), GRA, b=.02, seg=1); m.box((0, .6 + H / 2, 0), (W, H, D), wall, b=.01, seg=1); m.col((0, (H + .6) / 2, 0), (W, H + .6, D)); gable(m, W, D, .6 + H, 2.9 if two else 2.6, .55, SHG, wall if not two else WDW); r = lambda: rng.random()
    # porch
    m.slab(-W / 2, 0, -D / 2 - 2.3, W / 2, .55, -D / 2, GRA); [m.box((-1.6, .55 - .18 * (i + 1) + .09, -D / 2 - 2.45 - i * .28), (1.8, .18, .3), GRA, b=0, d=1) for i in range(3)]; m.col((-1.6, .22, -D / 2 - 2.75), (1.8, .2, 1.1), (-28, 0, 0)); [m.box((x, 1.85, -D / 2 - 2.1), (.34, 2.6, .34), wall if x != 0 else trim, b=.02, seg=1) or m.col((x, 1.85, -D / 2 - 2.1), (.34, 2.6, .34)) for x in (-W / 2 + .2, W / 2 - .2)]; m.box((0, 3.3, -D / 2 - 1.2), (W + .6, .16, 2.9), SHG, r=(-9, 0, 0), b=.01, seg=1); m.box((0, 3.02, -D / 2 - 2.2), (W, .3, .2), trim, b=.01, seg=1); m.box((1.4, .95, -D / 2 - 2.15), (W - 3.6, .5, .12), trim, b=0, d=1); m.col((1.4, .95, -D / 2 - 2.15), (W - 3.6, .8, .12))
    m.box((-1.6, 1.62, -D / 2 - .03), (1.0, 2.1, .08), PNT(('#6a2f2a', '#2f4a5a', '#3f5a3a', '#7a5a2a')[seed % 4]), b=.02, seg=1); window(m, 1.6, 1.8, -D / 2, 2.0, 1.4, r(), trim=trim)
    if two: [window(m, x, 5.0, -D / 2, 1.1, 1.4, r(), trim=trim) for x in (-1.9, 1.9)]; window(m, 0, 7.5, -D / 2 + .0, .8, .8, r(), trim=trim) if False else None
    for s in (-1, 1): [window(m, s * W / 2, y, z, 1.0, 1.3, r(), s, 'z', trim) for z in (-2.8, .2, 3.0) for y in ((1.9, 5.0) if two else (1.9,))]
    m.box((W * .28, .6 + H + 2.4, 1.6), (.7, 2.4, .7), BRR, b=.02, seg=1); [m.box((x, .5, -D / 2 - 2.9), (1.1, .7, .7), LEAF.c('#48692f'), b=.18, seg=2, d=1) for x in (1.0, 2.6)]
def firehouse(m):
    X, Z, H = 9, 9, 8.2; F = [(-8.0, 0, -4.2, 4.2), (-2.6, 0, 1.2, 4.2), (4.6, 0, 6.0, 2.5)]; shell(m, -X, -Z, X, Z, 0, H, .4, BRR, INT, F, [(-6.5, 0, -5.2, 2.3), (3, 1.2, 5, 2.6)], [(-3, 1.4, -1, 2.8), (3, 1.4, 5, 2.8)], [(-3, 1.4, -1, 2.8), (3, 1.4, 5, 2.8)], cell=1.8); m.slab(-8.8, -.1, -8.8, 8.8, .03, 8.8, CON, cell=2.5); m.slab(-8.8, 4.7, -8.8, 8.8, 5.0, 8.8, INT, cell=2.5); m.slab(-9.3, H, -9.3, 9.3, H + .3, 9.3, CNW, cell=3); parapet(m, -9.3, -9.3, 9.3, 9.3, H + .3, .8, .35, BRR); wz(m, -8.8, 8.8, 2.6, .03, 4.7, .2, INT, INT, [(-7.0, .03, -5.6, 2.3), (4, .03, 5.4, 2.3)]); wx(m, 2.7, 8.8, 0, .03, 4.7, .2, INT, INT, [(5, .03, 6.4, 2.3)])
    R = PNT('#9c1f1c'); 
    for h in F[:2]: c = (h[0] + h[2]) / 2; m.box((c, 4.45, -Z - .05), (4.4, .5, .5), GRA, b=.03, seg=1); m.box((c, 4.0, -Z + .3), (3.7, .35, .08), R, b=0); m.box((c, 4.55, -6.8), (3.7, .08, 3.6), R, b=0, d=1); [m.box((c + s * 2.05, 2.1, -Z - .05), (.3, 4.2, .5), GRA, b=.03, seg=1, d=1) for s in (-1, 1)]
    frame(m, 'x', F[2], -Z, WHT); [window(m, x, 6.6, -Z - .2, 1.3, 1.7, .1 * i, trim=GRA) for i, x in enumerate((-7.2, -5, -1.8, .4, 4, 6.6))]; [window(m, s * (X + .2), 6.6, z, 1.2, 1.6, .5, s, 'z', GRA) for s in (-1, 1) for z in (-6, -2, 2, 6)]; m.box((0, 5.35, -Z - .28), (17.4, .62, .16), GRA, b=.02, seg=1); m.sock('sign', (0, 5.35, -Z - .38), (0, 0, -1)); m.cyl((1.6, 2.4, 7.4), .06, 4.7, GLD, 'y', 12); m.cyl((1.6, 4.72, 7.4), .6, .06, DRK, 'y', 20, d=1)
    for i in range(6): m.box((-8.55, 1.0, -5 + i * 1.3), (.5, 2.0, 1.2), WOD, b=.01, seg=1); m.box((-8.28, 1.2, -5 + i * 1.3), (.1, .9, .5), FAB('#4a4030' if i % 2 else '#5a4a34'), b=.04, seg=1, d=1); m.ball((-8.4, 2.12, -5 + i * 1.3), .16, PNT('#1f1f1f' if i else '#9c1f1c'), 10, d=1, half=True)
    m.col((-8.55, 1.0, -1.75), (.5, 2.0, 7.8)); m.box((0, 4.62, -2), (1.6, .06, .3), LIT, b=0, d=1); m.box((-5, 4.62, 2), (1.6, .06, .3), LIT, b=0, d=1); m.box((5.6, 4.62, -4), (1.6, .06, .3), LIT, b=0, d=1)
def engine23(m):
    R = PNT('#a51d1b', a=(.1, .45, .4)); m.smooth = 34; m.box((0, .75, .2), (2.2, .3, 8.4), DRK, b=.02, seg=1); m.prism([(-4.7, .75), (-4.75, 2.0), (-4.5, 2.95), (-1.6, 3.0), (-1.6, .75)], 2.42, R, b=.06, seg=2); m.box((0, 2.35, -4.66), (2.1, .85, .05), GLS, r=(-13, 0, 0), b=.02); m.box((0, 1.35, -4.77), (1.6, .5, .05), AL, b=.02, seg=1, d=1); m.box((0, .75, -4.95), (2.5, .35, .4), AL, b=.05, seg=1); m.box((0, 1.65, 1.6), (2.42, 1.9, 6.0), R, b=.04, seg=2); m.box((0, 1.72, -4.79), (2.3, .14, .03), WHT, b=0, d=1); m.box((0, 1.62, 1.6), (2.45, .16, 6.02), WHT, b=0, d=1); m.box((0, 2.72, 1.8), (1.5, .3, 5.0), DRK, b=.03, seg=1, d=1)
    for sx in both(m):
        m.box((1.215, 2.3, -3.6), (.03, .75, .9), GLS, b=.01); m.box((1.215, 2.3, -2.3), (.03, .75, .8), GLS, b=.01); [m.box((1.22, 1.55, z), (.03, 1.3, 1.1), AL, b=.01, seg=1, d=1) for z in (-.6, .7, 2.9, 4.0)]; [m.box((1.24, 1.55 + q, z), (.02, .02, 1.0), DRK, b=0, d=0) for z in (-.6, .7, 2.9, 4.0) for q in np.linspace(-.5, .5, 6)]; m.box((.95, 1.35, -4.79), (.34, .3, .05), LAMP, b=.03, d=1); m.box((1.0, 1.4, 4.63), (.3, .5, .04), RLMP, b=.02, d=1); [m.cyl((1.02, .55, z), .55, .34, TYRE_, 'x', (22, 14, 8)[m.lod], b=.04) or m.cyl((1.2, .55, z), .32, .04, AL, 'x', 16, d=1) for z in (-3.3, 2.0)]; m.box((.95, 2.9, 1.6), (.12, .3, 4.8), AL, b=.01, seg=1, d=1)
    m.box((0, 3.1, -2.6), (1.9, .2, .42), RLMP, b=.05, seg=1); m.box((0, 3.1, -2.6), (.4, .21, .43), WHT, b=.03, seg=1, d=1); [m.box((x, 3.1, 1.6), (.06, .1, 5.6), AL, b=0, d=1) for x in (-.32, .32)]; [m.box((0, 3.1, -1 + i * .37), (.62, .05, .05), AL, b=0, d=0) for i in range(15)]
    for i in range(3): m.cyl((1.26 if i % 2 else -1.26, 1.0, -.6 + i * .1), .1, .12, AL, 'x', 12, d=1)
    m.sock('sign', (0, 1.75, -4.82), (0, 0, -1)); m.col((0, 1.6, .2), (2.5, 2.8, 9.6))
def maple(m):
    rng = np.random.default_rng(21); B = Mat('planks', '#5a4a3a', 0, 1.1, 0); m.tube([(0, 0, 0), (.1, 1.8, .05), (0, 3.4, 0)], .24, B, (10, 7, 5)[m.lod], d=2); br = [(0, 3.2, 0)]
    for i in range(6): a = i * 1.05 + .3; e = (math.cos(a) * rng.uniform(1.2, 2.2), rng.uniform(4.4, 6.2), math.sin(a) * rng.uniform(1.2, 2.2)); m.tube([(0, 2.9 + i * .1, 0), (e[0] * .5, 4.0, e[2] * .5), e], .09, B, 5, d=1); br.append(e)
    blobs = [((0, 6.0, 0), 2.2)] + [((math.cos(a) * 1.7, 5.2 + (i % 3) * .75, math.sin(a) * 1.7), 1.45 + .25 * (i % 2)) for i, a in enumerate(np.linspace(0, 6.283, 8)[:-1])]
    [m.ball(c, q, LEAF.c('#2f4a20'), (12, 8, 6)[m.lod], sc=(1, .85, 1)) for c, q in (blobs if m.lod < 2 else blobs[:4])]
    n = (1100, 380, 70)[m.lod]; s0 = (.5, .85, 1.9)[m.lod]
    for i in range(n):
        c, q0 = blobs[rng.integers(len(blobs))]; c = np.array(c); d = rng.normal(size=3); d /= np.linalg.norm(d); p = c + d * np.array([1, .85, 1]) * q0 * rng.uniform(.92, 1.16); d = d * .5 + (p - np.array([0, 5.0, 0])) / 3.4; d /= np.linalg.norm(d); s = s0 * rng.uniform(.7, 1.2); a = rng.normal(size=3); a = a - d * a.dot(d) * .7; a /= np.linalg.norm(a); b = np.cross(d, a) + rng.normal(size=3) * .3; b /= np.linalg.norm(b); q = [p + a * s * .5, p + b * s * .42, p - a * s * .5, p - b * s * .42]; dk = .62 + .38 * np.clip((p[1] - 3.4) / 4.6, 0, 1); m.add(q, [(0, 1, 2, 3), (3, 2, 1, 0)], LEAF.c(tuple(np.array(hexc('#5d8a38') if i % 4 else hexc('#7a9c42')) * dk)), smooth=180, vn=np.tile(d, (4, 1)))
    m.col((0, 1.6, 0), (.5, 3.2, .5))
def hydrant(m): R = PNT('#b8352a'); m.lathe([(.17, 0), (.17, .06), (.11, .08), (.11, .55), (.15, .57), (.15, .62), (.10, .72), (.04, .78), (0, .8)], R, seg=16); [m.cyl((s * .15, .42, 0), .055, .12, R, 'x', 10, d=1) for s in (-1, 1)]; m.cyl((0, .42, -.15), .07, .12, R, 'z', 10, d=1); m.col((0, .4, 0), (.3, .8, .3))
def powerpole(m): W = Mat('planks', '#5f4a36', 0, 1.1, 0); m.cyl((0, 4.6, 0), .16, 9.2, W, 'y', 10, r2=.11); m.box((0, 8.4, 0), (2.4, .14, .14), W, b=.01, seg=1); [m.cyl((x, 8.55, 0), .05, .16, WHT, 'y', 8, d=1) for x in (-1.1, -.4, .4, 1.1)]; m.cyl((.32, 7.0, 0), .26, .9, STL, 'y', 14, d=1); [m.tube([(x, 8.6 - .9 * math.sin(math.pi * k / 8), -32 * k / 8) for k in range(9)], .012, DRK, 3, d=1) for x in (-1.1, -.4, .4, 1.1)]; m.col((0, 2, 0), (.34, 4, .34))
def diner(m):
    X, Z, H = 11, 5, 4.6; m.box((0, H / 2, 0), (2 * X, H, 2 * Z), BRT, b=.02, seg=1); m.col((0, H / 2, 0), (2 * X, H, 2 * Z)); m.box((0, H + .2, 0), (2 * X + .3, .5, 2 * Z + .3), GRA, b=.03, seg=1); m.box((0, 3.6, -Z - .1), (2 * X, .9, .2), PNT('#2a4a7a'), b=.02, seg=1); m.sock('sign', (0, 3.6, -Z - .22), (0, 0, -1))
    for i in range(5): m.box((-X + 2.2 + i * 4.4, 1.7, -Z - .02), (3.6, 2.4, .06), WIN(.1 + i * .17), b=0) if i != 2 else m.box((0, 1.5, -Z - .02), (1.2, 2.7, .08), PNT('#7a2a22'), b=.02, seg=1); m.box((-X + 2.2 + i * 4.4, 3.0, -Z - .7), (3.8, .05, 1.3), FAB('#b8352a' if i % 2 else '#e9e2d2'), r=(-20, 0, 0), b=0, d=1)
    for x in (-6, 5): ac(m, (x, H + .8, 1))
def skyline(m):
    """Downtown across the river of rooftops: round glass towers around a taller one, and brick from better decades."""
    rng = np.random.default_rng(5); G = Mat('flat', '#5a7486', .6, .16, 0); 
    for x, z, r, h in ((0, 0, 15, 220), (-32, -14, 13, 159), (32, -14, 13, 159), (-32, 20, 13, 159), (32, 20, 13, 159)): m.cyl((x, h / 2, z), r, h, G, 'y', (28, 18, 10)[m.lod], b=0); [m.cyl((x, y, z), r + .25, .9, DRK, 'y', (28, 18, 10)[m.lod], b=0, d=0) for y in np.arange(14, h, 14)]; m.cyl((x, h + 2, z), r * .6, 4, STL, 'y', 14, d=1)
    for i in range(16): x = -420 + i * 62 + rng.uniform(-14, 14); x += 95 * (1 if x > 0 else -1) * (abs(x) < 70); h = rng.uniform(34, 150) * (1 if i % 5 else 1.35); w, d = rng.uniform(24, 44), rng.uniform(20, 36); z = rng.uniform(-50, 60); C = (BRT, GRA, CPN, BRR)[i % 4]; m.box((x, h / 2, z), (w, h, d), C, b=0); m.box((x, h + 4, z), (w * .6, 9, d * .6), C, b=0); m.lod < 2 and [m.box((x + q * w / 2 * .98, h / 2, z), (.4, h * .94, d * .8), G, b=0) for q in (-1.02, 1.02)]; m.lod < 2 and [m.box((x, y, z), (w + .3, 1.5, d + .3), G, b=0, d=0) for y in np.arange(6, h, 7)]
def hoop(m): m.cyl((0, 1.6, 0), .06, 3.2, STL, 'y', 10); m.tube([(0, 3.1, 0), (0, 3.4, -.3), (0, 3.4, -.7)], .05, STL, 6); m.box((0, 3.5, -.75), (1.6, 1.0, .05), WHT, b=.02, seg=1); m.box((0, 3.35, -.785), (.55, .4, .01), PNT('#b8352a'), b=0, d=1); m.lathe([(.225, 0), (.235, .012), (.225, .024), (.215, .012)], PNT('#d9601e'), (0, 3.05, -1.05), seg=20, d=1); m.col((0, 1.6, 0), (.2, 3.2, .2))
def bike(m): F = PNT('#2f6a9a'); [m.lathe([(.27, -.02), (.29, 0), (.27, .02), (.25, 0)], TYRE_, (0, .29, z), 'x', 20) for z in (-.45, .45)]; m.tube([(0, .29, .45), (0, .62, .2), (0, .66, -.3), (0, .29, -.45)], .016, F, 6); m.tube([(0, .62, .2), (0, .3, .02), (0, .66, -.3)], .016, F, 6); m.tube([(-.24, .86, -.28), (0, .84, -.36), (.24, .86, -.28)], .013, STL, 5, d=1); m.box((0, .74, .24), (.13, .05, .24), DRK, b=.02, seg=1)
def siren(m): m.cyl((0, 5, 0), .14, 10, STL, 'y', 10); [m.lathe([(.1, 0), (.18, .25), (.42, .7), (.46, .72), (.2, .2), (0, -.05)], PNT('#d9b23a'), (0, 10.2, 0), 'z', 16, r=(0, a, 0), smooth=50) for a in (0, 180)]; m.col((0, 2, 0), (.3, 4, .3))
def ball(m): O = PNT('#c9641c', a=(0, 1.1, .1)); m.ball((0, 0, 0), .122, O, (20, 12, 8)[m.lod], d=2); [m.lathe([(.1225, -.0022), (.1235, 0), (.1225, .0022)], DRK, (0, 0, 0), ax, 24, d=1) for ax in 'xyz']
def chute(m):
    """A gray bomb under one large parachute."""
    m.lathe([(0, -1.7), (.26, -1.45), (.36, -.9), (.36, .9), (.24, 1.5), (0, 1.55)], Mat('paint', '#4a4d48', 0, .8, .3), (0, 0, 0), 'y', 18, d=2, smooth=60); [m.box((math.cos(a) * .36, 1.3, math.sin(a) * .36), (.40, .6, .03), Mat('paint', '#7a1512', 0, .8, .2), r=(0, -math.degrees(a), 0), b=0, d=1) for a in (0, math.pi / 2, math.pi, -math.pi / 2)]
    F = Mat('fabric', '#d8cfbc', 0, 1, 0); P = [(6.2, 13.0), (5.9, 14.6), (4.9, 16.1), (3.2, 17.2), (1.4, 17.7), (.5, 17.8)]; m.lathe(P + [(.46, 17.7), (1.35, 17.6), (3.1, 17.1), (4.8, 16.0), (5.8, 14.55), (6.1, 13.0)], F, (0, 0, 0), 'y', (32, 20, 12)[m.lod], d=2, smooth=70)
    for i in range(12): a = i * math.pi / 6; m.tube([(math.cos(a) * 6.15, 13.0, math.sin(a) * 6.15), (0, 1.6, 0)], .02, DRK, 3, d=1)
def mower(m):
    R = PNT('#2f6a3a'); m.box((0, .24, 0), (.52, .16, .60), R, b=.05, seg=2); m.cyl((0, .40, 0), .15, .16, DRK, 'y', 14, b=.02); m.box((0, .50, .02), (.2, .06, .2), STL, b=.02, seg=1, d=1); [m.cyl((x, .12, z), .12, .06, TYRE_, 'x', 14) for x in (-.29, .29) for z in (-.24, .24)]
    [m.tube([(x, .3, .28), (x, .62, .62), (x, .98, .98)], .014, STL, 5) for x in (-.2, .2)]; m.tube([(-.2, .98, .98), (.2, .98, .98)], .017, DRK, 6); m.box((0, .36, .52), (.36, .34, .44), FAB('#2a2c2a'), r=(20, 0, 0), b=.06, seg=2)
def deadtree(m): return maple(m)
P_ = lambda c: PNT(c, a=(.1, .5, .5), tint=1)
ALL = {'ball': ball, 'chute': chute, 'mower': mower, 'curb': curb, 'kiosk': kiosk, 'powerbox': powerbox, 'hospital': hospital, 'ambulance': ambulance, 'flat4': flat4, 'shops': shops, 'shelf': shelf, 'counter': counter, 'yardwall': yardwall, 'yardgate': yardgate, 'lemon': lemon, 'ceil': ceil, 'lantern': lantern, 'sofa': sofa, 'rug': rug, 'bed': bed, 'tv': tv, 'fridge': fridge, 'bags': bags, 'trafficlight': trafficlight, 'dumpster': dumpster, 'busstop': busstop, 'car_a': lambda m: car(m, P_('#e6e2d8'), 'sedan'), 'car_b': lambda m: car(m, P_('#e6e2d8'), 'suv'), 'van': lambda m: car(m, P_('#e6e2d8'), 'van'), 'wreck_a': lambda m: car(m, BURNT, 'sedan'), 'wreck_b': lambda m: car(m, BURNT, 'suv'), 'bus': bus, 'bridge': bridge, 'landmark': landmark,
       'pipeline': pipeline, 'pipejoin': pipejoin, 'pipearch': pipearch, 'pumphall': pumphall, 'pillbox': pillbox, 'hedgehog': hedgehog, 'flare': flare,
       'dhouse_a': lambda m: dhouse(m, BRR, True, 1), 'dhouse_b': lambda m: dhouse(m, WDW, True, 6), 'dhouse_c': lambda m: dhouse(m, BRT, False, 11), 'firehouse': firehouse, 'engine23': engine23, 'maple': maple, 'hydrant': hydrant, 'powerpole': powerpole, 'diner': diner, 'skyline': skyline, 'hoop': hoop, 'bike': bike, 'siren': siren}
PACKS = {'city': ['hospital', 'flat4', 'shops', 'yardwall', 'yardgate', 'lemon', 'landmark', 'bridge', 'trafficlight', 'busstop', 'hoop', 'hedgehog', 'curb', 'kiosk', 'powerbox'], 'home': ['shelf', 'counter', 'ceil', 'lantern', 'sofa', 'rug', 'bed', 'tv', 'fridge', 'bags'], 'cars': ['car_a', 'car_b', 'van', 'wreck_a', 'wreck_b', 'bus', 'dumpster', 'ambulance'], 'plant': ['pipeline', 'pipejoin', 'pipearch', 'pumphall', 'pillbox', 'hedgehog', 'flare', 'chute'], 'detroit': ['dhouse_a', 'dhouse_b', 'dhouse_c', 'firehouse', 'engine23', 'maple', 'hydrant', 'powerpole', 'diner', 'skyline', 'hoop', 'bike', 'siren', 'ball', 'mower']}
