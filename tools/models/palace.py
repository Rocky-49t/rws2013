"""Rucky's palace, everything in it, and the bunker underneath. Front doors face -Z."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from buildings import *
FAB = lambda c: Mat('fabric', c, 0, 1, 0); PNT = lambda c, **k: Mat('paint', c, *(k.get('a', (.05, .8, .3))), tint=k.get('tint', 0)); WAL = lambda c: Mat('plaster', c, 0, .9, 0); GLO = Mat('flat', '#ffd890', 0, .5, 0, emis=1); GOL = Mat('steel', '#e9b440', 1, .28, .04); CRM = Mat('plaster', '#e9dfc6', 0, .9, 0); BLK = Mat('flat', '#0f0f10', 0, .8, 0); LEAFG = Mat('scrub', '#4f6b34', 0, 1, 0, trans=1); WTR = Mat('flat', '#2c4a4a', .1, .06, 0); EBO = Mat('planks', '#2c1a12', 0, .5, .1); CRY = Mat('flat', '#fff2d2', .1, .08, 0, emis=1); JWL = lambda c: Mat('flat', c, .4, .08, 0); BAK = Mat('polymer', '#1a1614', 0, .5, .2); CAB = Mat('polymer', '#151617', 0, .7, .1); CBR = Mat('polymer', '#5a1410', 0, .7, .1); OLV = Mat('paint', '#5a6450', .05, .8, .4); ENM = Mat('paint', '#c9cdb8', .02, .5, .3); GRY = Mat('concworn', '#8f8d86', 0, 1, .1); GRF = Mat('concrete', '#77756f', 0, .8, .1)
F, C, TOP = 1.6, 9.6, 20.5
def ring(m, x0, z0, x1, z1, y, h, d, mat, dd=1):
    """Trim around the inside of a room."""
    for z, s in ((z0, 1), (z1, -1)): m.box(((x0 + x1) / 2, y, z + s * d / 2), (x1 - x0, h, d), mat, b=0, d=dd)
    for x, s in ((x0, 1), (x1, -1)): m.box((x + s * d / 2, y, (z0 + z1) / 2), (d, h, z1 - z0), mat, b=0, d=dd)
def pillar(m, x, z, y0, y1, r, mat=MRB, seg=22):
    m.cyl((x, (y0 + y1) / 2, z), r, y1 - y0, mat, 'y', seg if m.lod == 0 else 10, r2=r * .88, b=0); m.box((x, y0 + .22, z), (r * 2.7, .44, r * 2.7), mat, b=.03, seg=1, d=1); m.lathe([(r * .9, y1 - 1.0), (r * 1.0, y1 - .9), (r * 1.35, y1 - .25), (r * 1.45, y1 - .2), (r * 1.45, y1)], GLD, (x, 0, z), seg=18, d=1); m.col((x, (y0 + y1) / 2, z), (r * 1.8, y1 - y0, r * 1.8))
def rail(m, x0, z0, x1, z1, y, mat=MRB):
    L = math.hypot(x1 - x0, z1 - z0); al = abs(x1 - x0) > abs(z1 - z0); c = ((x0 + x1) / 2, (z0 + z1) / 2); m.box((c[0], y + 1.0, c[1]), (L, .14, .34) if al else (.34, .14, L), GLD, b=.02, seg=1); m.box((c[0], y + .06, c[1]), (L, .12, .30) if al else (.30, .12, L), mat, b=.01, seg=1, d=1); m.col((c[0], y + .52, c[1]), (L, 1.06, .2) if al else (.2, 1.06, L)); n = max(1, int(L / .42))
    for i in range(n): t = (i + .5) / n; m.box((x0 + (x1 - x0) * t, y + .53, z0 + (z1 - z0) * t), (.17, .84, .17), mat, b=.03, seg=1, d=0)
    if m.lod == 1: m.box((c[0], y + .53, c[1]), (L, .84, .06) if al else (.06, .84, L), mat, b=0)
def win(m, h, p, s):
    """A tall window without its glass: gilded frame, crossbars, stone surround."""
    frame(m, 'x', h, p, GLD, None, t=.2); a, b, c, d = h; m.box(((a + c) / 2, d - 1.3, p), (c - a, .07, .07), GLD, b=0, d=1); m.box(((a + c) / 2, b - .06, p + s * .34), (c - a + .5, .16, .34), MRB, b=.02, seg=1, d=1); m.box(((a + c) / 2, d + .16, p + s * .30), (c - a + .5, .32, .14), MRB, b=.02, seg=1, d=1)
def winz(m, h, p, s):
    frame(m, 'z', h, p, GLD, None, t=.2); a, b, c, d = h; m.box((p + s * .34, b - .06, (a + c) / 2), (.34, .16, c - a + .5), MRB, b=.02, seg=1, d=1)
def door(m, ax, h, p):
    """A doorway tall enough for a crown."""
    a, b, c, d = h; mk = (lambda u, y: (u, y, p)) if ax == 'x' else (lambda u, y: (p, y, u)); sz = (lambda l, hh, dd: (l, hh, dd)) if ax == 'x' else (lambda l, hh, dd: (dd, hh, l))
    for u in (a - .12, c + .12): m.box(mk(u, (b + d) / 2), sz(.3, d - b, .74), GLD, b=.02, seg=1, d=1)
    m.box(mk((a + c) / 2, d + .2), sz(c - a + .9, .4, .84), GLD, b=.03, seg=1, d=1); m.ball(mk((a + c) / 2, d + .55), .24, GLD, 12, d=1)
WF = [-40, -35, -30, -25, -19]
def palaceopen(m):
    """The palace with its doors open."""
    L = m.lod; RDW, GRW, BLW, CRW, PKW, TLW, THR = WAL('#8f2a22'), WAL('#3a5a44'), WAL('#2c425f'), WAL('#d6c49a'), WAL('#8a4a60'), Mat('tile', '#5fa5a2', 0, .5, 0), WAL('#86201c'); KTL = Mat('tile', '#d9d8cf', 0, .6, 0); PAR = Mat('planks', '#8a5a34', 0, .5, .05)
    if L == 2:
        m.box((0, 11, 3), (88, 19, 24), STN, b=0); m.box((0, 5.6, 22), (88, 10, 14), STN, b=0); m.box((0, 8, 37), (30.5, 15, 16), STN, b=0); m.box((0, .8, 7), (92, 1.6, 46), MRB, b=0); m.box((0, 16.3, -11.6), (90, 1.5, 6.4), MRB, b=0); m.box((0, 21, 3), (90.5, 1.2, 26), MRB, b=0); [m.box((x + 2.4, 8.6, -13.4), (1.3, 14, 1.3), MRB, b=0) for x in np.linspace(-41, 41, 18) if x < 40]; [m.box((x, y, -9.1), (2.3, h, .1), GLS, b=0) for x in np.linspace(-41, 41, 18) for y, h in ((5.6, 5.5), (13.6, 4.2))]
    else:
        m.slab(-46, 0, -16, 46, F, 30, {'+y': MRB, '*': MRB}, cell=4); m.slab(-16, 0, 30, 16, F, 46, MRB, cell=4)
        for i in range(6): m.box((0, .2 + i * .27, -17.5 - (5 - i) * .5 + 1.0), (40 + (5 - i) * .8, .28, 1.2), MRB, b=.02, seg=1, d=1)
        m.col((0, .7, -18.2), (40, .2, 5.6), (-18, 0, 0))
        for x, z in ((-37, 30), (24, 30)): m.box((x, .8, z + 1.0), (3.4, 1.6, 2.0), CON, b=.02, seg=1); m.col((x, .8, z + 1.0), (3.4, 1.6, 2.0)); [m.box((x, .15 + k * .27, z + 2.1 + (5 - k) * .32), (3.4, .27, .5), CON, b=.01, seg=1, d=1) for k in range(5)]; m.col((x, .68, z + 3.1), (3.4, .2, 3.0), (32, 0, 0))
        # outer walls below, with openings
        fw = [(x - 1.15, 2.85, x + 1.15, 7.7) for x in WF]; fe = [(x - 1.15, 2.85, x + 1.15, 7.7) for x in sorted(-x for x in WF)]; fr = [(-9.15, 2.85, -6.85, 7.7), (-2.6, F, 2.6, 8.6), (6.85, 2.85, 9.15, 7.7)]
        wx(m, -44, -13, -8.75, F, C, .5, STN, RDW, fw, cell=1.5); wx(m, 13, 44, -8.75, F, C, .5, STN, BLW, fe, cell=1.5); wx(m, -13, 13, -8.75, F, TOP, .5, STN, CRM, fr, cell=1.7); [win(m, h, -8.75, -1) for h in fw + fe + fr[:1] + fr[2:]]; door(m, 'x', fr[1], -8.75); wx(m, -44, -13, -8.75, C, TOP, .5, STN, DRK, cell=4); wx(m, 13, 44, -8.75, C, TOP, .5, STN, DRK, cell=4)
        for s, a, b in ((-1, RDW, GRW), (1, BLW, CRW)):
            for z0, z1, mt, hs in ((-8.5, 1.75, a, [(-5.6, 2.85, -3.4, 7.7)]), (1.75, 15, b, [(4.6, 2.85, 6.8, 7.7), (9.6, 2.85, 11.8, 7.7)])): wz(m, z0, z1, s * 43.75, F, C, .5, STN if s < 0 else mt, mt if s < 0 else STN, hs, cell=1.5); [winz(m, h, s * 43.75, s) for h in hs]
            wz(m, -8.5, 15, s * 43.75, C, TOP, .5, STN, STN, cell=4); mt = KTL if s < 0 else TLW; hs = [(20.6, F if s < 0 else 2.85, 22.2, 4.4 if s < 0 else 6.4)]; wz(m, 15, 28.75, s * 43.75, F, 10.6, .5, STN if s < 0 else mt, mt if s < 0 else STN, hs, cell=1.6); winz(m, hs[0], s * 43.75, s) if s > 0 else door(m, 'z', hs[0], s * 43.75)
        # rear wings
        kb = [(-41, 2.85, -39.4, 6.4), (-37.9, F, -36.1, 4.4), (-34.4, 2.85, -32.8, 6.4)]; pb = [(-24, 5, -21, 6.6)]; bb = [(18.4, 2.85, 20.6, 7.0), (22.7, F, 25.3, 6.0), (27.4, 2.85, 29.6, 7.0)]; tb = [(36.4, 5.2, 40, 7.4)]
        wx(m, -44, -30, 28.75, F, 10.6, .5, KTL, STN, kb, cell=1.5); wx(m, -30, -15, 28.75, F, 10.6, .5, INT, STN, pb, cell=1.8); wx(m, 15, 32, 28.75, F, 10.6, .5, PKW, STN, bb, cell=1.5); wx(m, 32, 44, 28.75, F, 10.6, .5, TLW, STN, tb, cell=1.5); [win(m, h, 28.75, 1) for h in (kb[0], kb[2], pb[0], bb[0], bb[2], tb[0])]; door(m, 'x', kb[1], 28.75); door(m, 'x', bb[1], 28.75)
        # walls between the rooms
        d = lambda x, w=1.6, t=6.0: (x - w, F, x + w, t); A = [(d(-3.4), d(8.4)), (d(-3.4), d(8.4))]
        wz(m, -8.5, 1.75, -13.25, F, TOP, .5, RDW, CRM, [d(-3.4)], cell=1.7); wz(m, 1.75, 14.75, -13.25, F, TOP, .5, GRW, CRM, [d(8.4)], cell=1.7); wz(m, -8.5, 1.75, 13.25, F, TOP, .5, CRM, BLW, [d(-3.4)], cell=1.7); wz(m, 1.75, 14.75, 13.25, F, TOP, .5, CRM, CRW, [d(8.4)], cell=1.7); void = A
        wx(m, -43.5, -13.5, 1.75, F, C, .4, RDW, GRW, [d(-37.5), d(-21)], cell=1.6); wx(m, 13.5, 43.5, 1.75, F, C, .4, BLW, CRW, [d(21), d(37.5)], cell=1.6); [door(m, 'x', h, 1.75) for h in (d(-37.5), d(-21), d(21), d(37.5))]; [door(m, 'z', d(z), x) for x in (-13.25, 13.25) for z in (-3.4, 8.4)]
        wx(m, -43.5, -30, 15, F, C, .5, GRW, KTL, [d(-37.5, 1.0, 4.4)], cell=1.6); wx(m, -30, -13.5, 15, F, C, .5, GRW, INT, [d(-22.5, 1.0, 4.4)], cell=1.6); wx(m, 13.5, 32, 15, F, C, .5, CRW, PKW, [d(24)], cell=1.6); wx(m, 32, 43.5, 15, F, C, .5, CRW, TLW, [], cell=1.8); [door(m, 'x', h, 15) for h in (d(-37.5, 1, 4.4), d(-22.5, 1, 4.4), d(24))]
        wx(m, -13.5, 13.5, 15, F, TOP, .5, CRM, THR, [(-2.6, F, 2.6, 6.6)], cell=1.7); door(m, 'x', (-2.6, F, 2.6, 6.6), 15); wx(m, -44, -13.5, 15, C, TOP, .5, DRK, STN, cell=4); wx(m, 13.5, 44, 15, C, TOP, .5, DRK, STN, cell=4)
        wz(m, 15.25, 28.5, -30, F, C, .4, KTL, INT, [d(22, 1.0, 4.4)], cell=1.6); wz(m, 15.25, 28.5, 32, F, C, .4, PKW, TLW, [d(22, 1.1, 4.8)], cell=1.6); door(m, 'z', d(22, 1, 4.4), -30); door(m, 'z', d(22, 1.1, 4.8), 32)
        hi = [(z - 1, 11.2, z + 1, 14.4) for z in (19, 25, 31, 37)]; wz(m, 15.25, 45, -15.25, F, 16, .5, INT, THR, [d(24, 1.5, 5.2)] + hi, cell=1.7); wz(m, 15.25, 45, 15.25, F, 16, .5, THR, PKW, [d(24, 1.5, 5.2)] + hi, cell=1.7); door(m, 'z', d(24, 1.5, 5.2), -15.25); door(m, 'z', d(24, 1.5, 5.2), 15.25); [frame(m, 'z', h, x, GLD, t=.2) for h in hi for x in (-15.25, 15.25)]; wx(m, -15.5, 15.5, 45.25, F, 16, .5, THR, STN, cell=1.7)
        for s in (-1, 1): wz(m, 29, 45.5, s * 15.56, F, 10.6, .1, STN, STN, cell=4, col=False); wz(m, 15.2, 45.5, s * 15.56, 10.6, 16, .1, STN, STN, hi, cell=4, col=False)
        # floors, ceilings, roofs
        for x0, z0, x1, z1, fm, wl in ((-43.5, -8.5, -13.5, 1.55, PAR, GLD), (-43.5, 1.95, -13.5, 14.75, MRB.c('#b9c2b0'), GLD), (13.5, -8.5, 43.5, 1.55, MRB.c('#a8b0bc'), GLD), (13.5, 1.95, 43.5, 14.75, PAR, GLD), (-13, -8.5, 13, 14.75, MRB, None), (-43.5, 15.25, -30.2, 28.5, KTL, None), (-29.8, 15.25, -15.5, 28.5, TIL, None), (15.5, 15.25, 31.8, 28.5, PAR, GLD), (32.2, 15.25, 43.5, 28.5, TLW, GLD), (-15, 15.25, 15, 45, MRB.c('#cfc0a6'), GLD)):
            m.slab(x0, F - .1, z0, x1, F + .02, z1, {'+y': fm, '*': fm}, cell=1.5, faces=('+y',), col=False)
            if x0 == -13 or z1 == 45: continue
            m.slab(x0 - .2, C, z0 - .2, x1 + .2, C + .2, z1 + .2, {'-y': CRM, '*': CON}, cell=1.7)
            if wl: ring(m, x0, z0, x1, z1, C - .16, .32, .22, GLD); ring(m, x0, z0, x1, z1, C - .55, .10, .08, GLD, 0); n = max(2, round((x1 - x0) / 5)); [m.box((x0 + (x1 - x0) * (i + 1) / n, C - .1, (z0 + z1) / 2), (.3, .2, z1 - z0), MRB, b=0, d=1) for i in range(n - 1)]; [m.box(((x0 + x1) / 2, C - .1, z0 + (z1 - z0) * k), (x1 - x0, .2, .3), MRB, b=0, d=1) for k in (.33, .67)]
        for s in (-1, 1): a, b = sorted((s * 44.2, s * 15.4)); m.slab(a, 10.3, 14.9, b, 10.6, 29.2, CNW, cell=4); parapet(m, a, 15.3, b, 29.2, 10.6, .7, .25, STN); a, b = sorted((s * 44, s * 13.2)); m.slab(a, TOP - .2, -9, b, TOP, 15.2, CNW, cell=5)
        m.slab(-15.5, 16, 15, 15.5, 16.3, 45.5, {'-y': CRM, '*': CNW}, cell=1.8); ring(m, -15, 15.25, 15, 45, 15.8, .4, .3, GLD); [m.box((0, 15.86, z), (30, .28, .5), GLD, b=0, d=1) for z in (21, 27, 33, 39)]; [m.box((x, 15.88, 30), (.5, .24, 29.6), MRB, b=0, d=1) for x in (-9, 0, 9)]; parapet(m, -15.6, 15.4, 15.6, 45.6, 16.3, .8, .25, STN)
        # throne room
        for z in (19, 25, 31, 37):
            for s in (-1, 1): pillar(m, s * 9.4, z, F, 15.8, .72)
        for i in range(4): m.slab(-9 + i * .7, F, 35.6 + i * .8, 9 - i * .7, F + .22 * (i + 1), 44.9, {'+y': THR if i == 3 else MRB, '*': MRB} if i < 3 else {'+y': FAB('#7a1216'), '*': MRB}, cell=2)
        # rotunda: columns, balcony, two stairs
        for s in (-1, 1):
            for z in (-6.0, 1.2, 11.7): pillar(m, s * 10.5, z, F, 20.1, .62)
            m.slab(*sorted((s * 13, s * 10.4))[:1], 6.9, -8.5, *sorted((s * 13, s * 10.4))[1:], 7.2, 11.6, {'-y': CRM, '+y': MRB, '*': GLD}, cell=1.6); rail(m, s * 10.45, -6.2, s * 10.45, 11.5, 7.2); stairs(m, s * 7.5, F, -.4, 7.2, 12, 3.2, MRB, 180, rail=False, solid=False); a = math.degrees(math.atan2(5.6, 12))
            for q in (-1.62, 1.62): m.box((s * 7.5 + q, 4.0, 5.6), (.12, .5, 13.3), GLD, r=(-a, 0, 0), b=.02, seg=1, d=1); m.box((s * 7.5 + q, 5.35, 5.6), (.2, .14, 13.3), GLD, r=(-a, 0, 0), b=.02, seg=1); m.col((s * 7.5 + q, 4.95, 5.6), (.12, 1.0, 13.3), (-a, 0, 0)); [m.box((s * 7.5 + q, F + .75 + 5.6 * k / 26, -.4 + 12 * k / 26), (.14, 1.2, .14), MRB, b=.02, seg=1, d=0) for k in range(27)]
            m.box((s * 7.5, 3.95, 5.6), (3.2, .1, 13.0), CRM, r=(-a, 0, 0), b=0, d=1); [m.box((s * 7.5 + q, F + .8, -.75), (.5, 1.6, .5), MRB, b=.03, seg=1, d=1) or m.ball((s * 7.5 + q, F + 1.85, -.75), .3, GOL, 16, d=1) or m.col((s * 7.5 + q, F + .8, -.75), (.5, 1.6, .5)) for q in (-1.62, 1.62)]
            rail(m, s * 9.3, 11.55, s * 10.4, 11.55, 7.2); rail(m, *((0, 11.55, 5.7, 11.55) if s > 0 else (-5.7, 11.55, 0, 11.55)), 7.2)
        m.slab(-13, 6.9, 11.6, 13, 7.2, 14.75, {'-y': CRM, '+y': MRB, '*': GLD}, cell=1.6); m.slab(-10.4, 6.9, -8.5, 10.4, 7.2, -6.2, {'-y': CRM, '+y': MRB, '*': GLD}, cell=1.6); rail(m, -10.4, -6.25, 10.4, -6.25, 7.2)
        n = 32; cx, cz, R = 0, 3.1, 11.6; inner = [(R * math.cos(2 * math.pi * k / n), cz + R * math.sin(2 * math.pi * k / n)) for k in range(n)]; hx, hz = 13, 11.65; outer = []
        for k in range(n): c_, s_ = math.cos(2 * math.pi * k / n), math.sin(2 * math.pi * k / n); q = min(hx / abs(c_) if abs(c_) > 1e-6 else 1e9, hz / abs(s_) if abs(s_) > 1e-6 else 1e9); outer.append((c_ * q, cz + s_ * q))
        for a, b, y, mt, fl in ((inner, outer, 20.1, CRM, 1),): V = [(x, y, z) for x, z in a + b]; Fc = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]; m.add(V, [f if fl else f[::-1] for f in Fc], mt, smooth=1)
        for sx in both(m): [m.add([(13, 20.1, z0), (13, 20.1, z1), (hz / math.tan(math.radians(z2)) if False else 11.6, 20.1, z1)], [(0, 1, 2)], CRM) for z0, z1, z2 in ()]
        m.pipe((0, 20.25, cz), R + .5, R - .02, .5, GLD, 'y', 40, d=1); [m.box((x, 19.6, 3.1), (.5, 1.0, 23.2), GLD, b=0, d=1) for x in (-12.76, 12.76)]; [m.box((0, 19.6, z), (26, 1.0, .5), GLD, b=0, d=1) for z in (-8.26, 14.5)]
    # roof line, dome with its drum of open windows
    if L < 2: m.slab(-45.2, TOP, -10, 45.2, TOP + 1.1, -8.9, MRB, cell=6, col=False); m.slab(-45.2, TOP, 14.9, 45.2, TOP + 1.1, 16.0, MRB, cell=6, col=False); [m.slab(*sorted((s * 45.2, s * 44)) [:1], TOP, -9, *sorted((s * 45.2, s * 44))[1:], TOP + 1.1, 15, MRB, cell=6, col=False) for s in (-1, 1)]
    hs = np.linspace(-41, 41, 18)
    if L < 2:
        for x in hs:
            y, h = 13.6, 4.2; m.box((x, y, -9.06), (2.3, h, .12), GLS, b=0); m.box((x, y - h / 2 - .1, -9.2), (2.9, .22, .5), MRB, b=.02, seg=1, d=1); m.cyl((x, y + h / 2, -9.05), 1.15, .1, GLS, 'z', 18, d=1); m.pipe((x, y + h / 2, -9.12), 1.45, 1.15, .22, GLD, 'z', 18, d=1)
            if x < 40: m.cyl((x + 2.4, 8.6, -13.4), .75, 14, MRB, 'y', 20 if L == 0 else 10, b=0); m.col((x + 2.4, 8.6, -13.4), (1.3, 14, 1.3)); m.lathe([(.75, 0), (1.15, .5), (1.2, .9), (.9, 1.0)], GLD, (x + 2.4, 14.6, -13.4), seg=16, d=1); m.box((x + 2.4, 1.9, -13.4), (2, .6, 2), MRB, b=.05, seg=1, d=1)
        m.box((0, 16.3, -11.6), (90, 1.5, 6.4), MRB, b=.08, seg=1); m.box((0, 17.2, -14.5), (90, .35, .6), GLD, b=.05, seg=1, d=1)
        for k in range(16): a = 2 * math.pi * k / 16; m.box((12.1 * math.cos(a), 24.8, 3.1 + 12.1 * math.sin(a)), (.9, 5.6, 2.5), STN, r=(0, -math.degrees(a), 0), b=.03, seg=1); m.box((12.62 * math.cos(a), 24.8, 3.1 + 12.62 * math.sin(a)), (.25, 5.4, .5), GLD, r=(0, -math.degrees(a), 0), b=0, d=1)
        m.pipe((0, 21.4, 3.1), 12.7, 11.6, 1.7, STN, 'y', 40); m.pipe((0, 28.0, 3.1), 12.9, 11.6, 1.2, STN, 'y', 40); m.pipe((0, 28.5, 3.1), 13.3, 11.6, .4, GLD, 'y', 40, d=1)
        inn = [(11.62 * math.cos(t) ** .82, 28.4 + 14 * math.sin(t)) for t in np.linspace(math.pi / 2 - .001, 0, 12)]; m.lathe(inn, WAL('#1d2c52'), (0, 0, 3.1), seg=40); rng = np.random.default_rng(8)
        for k in range(12): a = 2 * math.pi * k / 12; m.tube([(math.cos(a) * r * .985, y, 3.1 + math.sin(a) * r * .985) for r, y in inn[1:]], .13, GLD, 5, d=1)
        for _ in range(90): t = rng.uniform(.12, 1.25); a = rng.uniform(0, 6.28); r, y = 11.35 * math.cos(t) ** .82, 28.4 + 13.75 * math.sin(t); m.ball((math.cos(a) * r, y, 3.1 + math.sin(a) * r), rng.uniform(.05, .13), GLO, 6, d=0)
        m.cyl((0, 42.2, 3.1), 1.7, .25, GLD, 'y', 24, d=1)
    else: m.cyl((0, 25, 3), 12.5, 7, STN, 'y', 24)
    pr = [(13.2 * math.cos(t) ** .82 * (1 + .10 * math.sin(2 * t)), 28.6 + 15 * math.sin(t)) for t in np.linspace(0, math.pi / 2 - .02, 12)]; m.lathe(pr + [(0, 44)], GLD, (0, 0, 3.1), seg=44); m.lathe([(.9, 43.5), (1.3, 44.4), (.5, 45.2), (.8, 46), (.3, 47), (0, 50)], GLD, (0, 0, 3.1), seg=16, d=1)
    for sx in both(m): m.cyl((40, 27, 3), 4, 12, STN, 'y', 26, b=.05); m.lathe([(4.6 * math.cos(t) ** .82 * (1 + .1 * math.sin(2 * t)), 33 + 5.6 * math.sin(t)) for t in np.linspace(0, math.pi / 2 - .02, 9)] + [(0, 39.5)], GLD, (40, 0, 3), seg=26); m.lathe([(0, 38.5), (.4, 39), (0, 42)], GLD, (40, 0, 3), seg=10, d=1)
    m.sock('flag', (0, 21.6, -9)); m.sock('sign', (0, 18.6, -14.9), (0, 0, -1))
# ---- furniture
def leg(m, x, z, h, mat=GOL, r=.035): m.lathe([(r * .7, 0), (r * 1.3, .04), (r * .6, .12), (r * 1.25, h * .6), (r, h)], mat, (x, 0, z), seg=10, d=1)
def throne(m):
    R_ = FAB('#8a1216'); m.box((0, .52, 0), (1.35, .16, 1.1), GOL, b=.03); m.box((0, .66, -.03), (1.1, .18, .95), R_, b=.07, seg=3); [leg(m, x, z, .46, GOL, .07) for x in (-.55, .55) for z in (-.42, .42)]; m.box((0, 1.65, .47), (1.3, 2.1, .14), GOL, b=.05); m.box((0, 1.55, .39), (1.0, 1.6, .06), R_, b=.03, seg=2)
    for s in both(m): m.box((.62, 1.02, -.02), (.16, .12, .98), GOL, b=.04, seg=2); m.box((.62, .8, -.44), (.12, .4, .12), GOL, b=.03, seg=1, d=1); m.ball((.62, 1.12, -.5), .13, GOL, 14); m.lathe([(.05, 0), (.11, .3), (.05, .9), (.12, 1.1), (0, 1.25)], GOL, (.66, 1.75, .47), seg=12, d=1)
    m.lathe([(.0, 0), (.32, .02), (.36, .22), (.30, .26), (0, .26)], GOL, (0, 2.72, .47), seg=20); [m.box((.33 * math.cos(a), 3.08, .47 + .33 * math.sin(a)), (.10, .28, .04), GOL, r=(0, 90 - math.degrees(a), 0), taper=(.1, 1), b=.01, seg=1, d=1) for a in np.linspace(0, 6.28, 9)[:-1]]; [m.ball((x, y, .30), .05, JWL(c), 10, d=0) for x, y, c in ((-.35, 2.4, '#b01818'), (.35, 2.4, '#1848b0'), (0, 2.5, '#18904a'))]; m.col((0, .5, 0), (1.4, 1.0, 1.1)); m.col((0, 1.7, .47), (1.4, 2.2, .2)); m.sock('seat', (0, .72, -.1))
def chandelier(m):
    m.ground = False; m.cyl((0, 1.8, 0), .03, 3.4, GOL, 'y', 8); m.lathe([(0, -.55), (.12, -.4), (.26, -.1), (.10, .3), (.2, .6), (.05, .9), (0, .95)], GOL, seg=16)
    for r, y, n in ((1.35, 0, 12), (.8, .5, 8)):
        m.lathe([(r - .03, y - .03), (r + .03, y), (r - .03, y + .03)], GOL, seg=36, d=1)
        for k in range(n):
            a = 2 * math.pi * k / n; c_, s_ = math.cos(a), math.sin(a); m.tube([(c_ * .15, y - .15, s_ * .15), (c_ * r * .6, y - .26, s_ * r * .6), (c_ * r, y, s_ * r)], .018, GOL, 5, d=1); m.cyl((c_ * r, y + .10, s_ * r), .025, .16, CRM, 'y', 8, d=1); m.ball((c_ * r, y + .22, s_ * r), .045, GLO, 8, d=2, sc=(1, 1.6, 1)); [m.ball((c_ * r * q, y - .12 - .10 * j - (.1 if q < 1 else 0), s_ * r * q), .03, CRY, 5, d=0) for j in range(3) for q in (1, .62)]
def feast(m):
    """Four metres of the victory dinner. The food is painted plaster."""
    W = FAB('#efe8d8'); m.box((0, .76, 0), (4.0, .05, 1.5), W, b=.01, seg=1); [m.box((0, .5, s * .76), (4.0, .5, .02), W, b=0, d=1) for s in (-1, 1)]; [m.box((x, .37, 0), (.1, .74, 1.1), EBO, b=.01, seg=1, d=1) for x in (-1.7, 1.7)]; m.box((0, .787, 0), (4.0, .005, .34), FAB('#8a1216'), b=0, d=1); m.col((0, .4, 0), (4.0, .8, 1.5)); rng = np.random.default_rng(3)
    for i in range(5):
        x = -1.6 + i * .8
        for s in (-1, 1): m.lathe([(0, 0), (.13, .008), (.15, .02), (.12, .014), (0, .012)], MRB, (x, .785, s * .52), seg=18, d=1); m.lathe([(0, 0), (.035, .004), (.008, .02), (.008, .09), (.04, .12), (.045, .2), (.036, .2), (.0, .12)], GOL, (x + .24, .785, s * .42), seg=12, d=1); [m.box((x + q, .79, s * .52), (.012, .006, .18), GOL, b=0, d=0) for q in (-.19, .185)]
    m.ball((0, .84, 0), .30, Mat('paint', '#a8622a', 0, .3, 0), 18, sc=(1.2, .6, .8)); m.lathe([(0, 0), (.42, .02), (.46, .05), (.40, .04), (0, .03)], GOL, (0, .785, 0), seg=24, d=1)
    for x, c in ((-1.3, '#b8342a'), (1.25, '#c8a030')): m.lathe([(0, 0), (.16, .01), (.05, .08), (.22, .18), (.24, .2), (0, .16)], GOL, (x, .785, 0), seg=18, d=1); [m.ball((x + rng.uniform(-.13, .13), .99 + rng.uniform(0, .08), rng.uniform(-.13, .13)), .062, Mat('paint', c, 0, .4, 0), 10, d=1) for _ in range(11)]
    for x in (-.72, .72): m.lathe([(0, 0), (.1, .01), (.025, .05), (.025, .32), (.05, .34), (0, .34)], GOL, (x, .785, 0), seg=12, d=1); m.cyl((x, 1.24, 0), .02, .24, CRM, 'y', 8, d=1)
def gchair(m):
    R_ = FAB('#8a1216'); m.box((0, .46, 0), (.5, .07, .48), GOL, b=.02, seg=1); m.box((0, .52, 0), (.46, .09, .44), R_, b=.04, seg=2); [leg(m, x, z, .43) for x in (-.21, .21) for z in (-.2, .2)]; m.box((0, .92, .22), (.48, .78, .06), GOL, b=.03, seg=1); m.box((0, .94, .185), (.38, .58, .03), R_, b=.02, seg=1, d=1); m.ball((0, 1.34, .22), .05, GOL, 10, d=1); m.col((0, .5, .05), (.5, 1.0, .5))
def shoulders(m):
    with m.at(0, 1.26, 0):
        with m.scale(1, 1, .58): m.lathe([(0, 0), (.16, 0), (.27, .10), (.295, .18), (.27, .25), (.16, .30), (.08, .33), (0, .33)], GOL, seg=24, smooth=60)
def bust(m):
    """The likeness that was approved."""
    m.box((0, .06, 0), (.62, .12, .62), MRB, b=.02, seg=1); m.box((0, .62, 0), (.46, 1.0, .46), MRB.c('#5a2a28'), b=.02, seg=1); m.box((0, 1.16, 0), (.6, .1, .6), MRB, b=.02, seg=1); m.col((0, .62, 0), (.5, 1.24, .5)); m.col((0, 1.62, 0), (.46, .8, .34))
    m.lathe([(0, 0), (.13, 0), (.10, .08), (.11, .12)], GOL, (0, 1.21, 0), seg=16); shoulders(m); m.cyl((0, 1.58, 0), .075, .16, GOL, 'y', 14); m.ball((0, 1.76, 0), .135, GOL, 22, sc=(.86, 1.12, 1)); m.box((0, 1.74, -.14), (.035, .07, .05), GOL, b=.012); [m.ball((s * .035, 1.692, -.135), .034, GOL, 12, sc=(1.5, .5, .7)) for s in (-1, 1)]; [m.ball((s * .125, 1.75, .01), .03, GOL, 8, sc=(.4, 1, .7), d=1) for s in (-1, 1)]; [m.box((s * .045, 1.80, -.122), (.055, .014, .03), GOL, b=.004, d=1) for s in (-1, 1)]
    m.lathe([(.128, 0), (.135, .06), (.12, .06), (.115, 0)], GOL, (0, 1.85, 0), seg=20); [m.box((.128 * math.cos(a), 1.94, .128 * math.sin(a)), (.05, .10, .012), GOL, r=(0, 90 - math.degrees(a), 0), taper=(.1, 1), b=0, d=1) for a in np.linspace(0, 6.28, 9)[:-1]]
def missile_(m, x, y, z, s, a, b):
    m.lathe([(0, 0), (.10, 0), (.10, 1.05), (.085, 1.22), (.045, 1.42), (0, 1.55)], a, (x, y, z), seg=(16 if s > .3 else 8), d=1 if s < .3 else 2, r=None) if s == 1 else m.lathe([(0, 0), (.10 * s, 0), (.10 * s, 1.05 * s), (.085 * s, 1.22 * s), (.045 * s, 1.42 * s), (0, 1.55 * s)], a, (x, y, z), seg=(14 if s > .3 else 5), d=2 if s > .3 else 1); [m.box((x + .125 * s * math.cos(q), y + .14 * s, z + .125 * s * math.sin(q)), (.16 * s, .26 * s, .012 * s + .002), b, r=(0, -math.degrees(q), 0), b=0, d=1) for q in ((0, math.pi / 2, math.pi, -math.pi / 2) if s > .3 else (0, math.pi / 2))]; m.cyl((x, y + .80 * s, z), .1015 * s, .09 * s, b, 'y', 14 if s > .3 else 5, d=1, b=0)
def vitrine(m):
    """One of a great many cabinets. Two hundred and forty missiles, each the length of a finger."""
    A, B = PNT('#e8e0cc'), PNT('#9c1414'); m.box((0, .3, 0), (2.0, .6, .6), EBO, b=.01, seg=1); m.box((0, 2.44, 0), (2.0, .12, .6), EBO, b=.01, seg=1); [m.box((x, 1.5, z), (.05, 1.8, .05), GOL, b=0) for x in (-.97, .97) for z in (-.27, .27)]; m.box((0, 1.5, .28), (1.9, 1.8, .02), FAB('#5a1014'), b=0); m.col((0, 1.25, 0), (2.0, 2.5, .6))
    for j in range(6):
        y = .62 + j * .30; m.box((0, y, 0), (1.9, .018, .52), Mat('flat', '#7a8a8a', .3, .1, 0), b=0, d=1)
        for i in range(16 if m.lod == 0 else 8): [missile_(m, -.87 + i * (.116 if m.lod == 0 else .24), y + .01, z, .16, A if (i + j) % 5 else B, B) for z in ((-.14, .08) if m.lod == 0 else (-.14,))]
def showmissile(m):
    """The only display model that is the right size, which is why it is behind a rope."""
    A, B = PNT('#e8e0cc'), PNT('#9c1414'); m.cyl((0, .2, 0), .9, .4, MRB, 'y', 28, b=.03); m.cyl((0, .42, 0), .8, .05, GOL, 'y', 28, d=1); missile_(m, 0, .44, 0, 3.4, A, B); m.col((0, .2, 0), (1.6, .4, 1.6)); m.col((0, 2.6, 0), (.6, 5.2, .6)); [m.lathe([(.16, 0), (.16, .03), (.025, .06), (.025, .9), (.06, .95), (0, 1.0)], GOL, (1.5 * math.cos(a), 0, 1.5 * math.sin(a)), seg=12, d=1) for a in np.linspace(0, 6.28, 7)[:-1]]
    for k in range(6): a, b = 2 * math.pi * k / 6, 2 * math.pi * (k + 1) / 6; m.tube([(1.5 * (math.cos(a) * (1 - t) + math.cos(b) * t), .86 - .22 * math.sin(math.pi * t), 1.5 * (math.sin(a) * (1 - t) + math.sin(b) * t)) for t in np.linspace(0, 1, 7)], .025, FAB('#8a1216'), 6, d=1)
def crown_(m, x, y, z, s, vel):
    m.lathe([(.100, 0), (.108, .05), (.100, .05), (.093, 0)], GOL, (x, y, z), seg=18, d=1) if s == 1 else m.lathe([(.100 * s, 0), (.108 * s, .05 * s), (.100 * s, .05 * s), (.093 * s, 0)], GOL, (x, y, z), seg=18, d=1); m.ball((x, y + .05 * s, z), .088 * s, FAB(vel), 12, sc=(1, .85, 1)); [m.box((x + .102 * s * math.cos(a), y + .085 * s, z + .102 * s * math.sin(a)), (.045 * s, .08 * s, .008), GOL, r=(0, 90 - math.degrees(a), 0), taper=(.1, 1), b=0, d=1) for a in np.linspace(0, 6.28, 8)[:-1]]
def crownrack(m):
    """One for every day, and one for indoors."""
    m.box((0, 1.1, .2), (2.4, 2.2, .06), EBO, b=.01, seg=1); [m.box((x, 1.1, 0), (.06, 2.2, .46), EBO, b=.01, seg=1) for x in (-1.2, 0, 1.2)]; m.col((0, 1.1, 0), (2.4, 2.2, .5)); vel = ['#8a1216', '#1a2f6a', '#1f5a34', '#4a1a5a', '#111111', '#8a6a1a', '#e2dccb', '#8a1216']
    for j in range(4):
        y = .28 + j * .52; m.box((0, y, 0), (2.36, .05, .44), EBO, b=.01, seg=1)
        for i, x in enumerate((-.6, .6)):
            if j == 3 and i == 1: m.ball((x, y + .05, 0), .15, FAB('#8a1216'), 12, sc=(1, .35, 1)); continue
            m.ball((x, y + .05, 0), .15, FAB('#8a1216'), 12, sc=(1, .35, 1), d=1); crown_(m, x, y + .09, 0, 1.25, vel[j * 2 + i])
def crownbed(m):
    R_ = FAB('#8a1216'); W = FAB('#efe6d2'); m.cyl((0, .3, 0), 1.75, .6, GOL, 'y', 36, b=.04); m.cyl((0, .68, 0), 1.66, .24, W, 'y', 36, b=.08); m.cyl((0, .80, .25), 1.5, .1, R_, 'y', 36, b=.05, d=1); [m.box((x, .92, 1.0), (.7, .2, .42), W, r=(-14, 0, 0), b=.09, seg=3) for x in (-.42, .42)]; m.col((0, .42, 0), (3.0, .84, 3.0)); m.box((0, 1.5, 1.72), (3.0, 2.1, .16), GOL, b=.06); m.box((0, 1.4, 1.62), (2.5, 1.5, .08), R_, b=.03, seg=2); m.col((0, 1.4, 1.72), (3.0, 2.2, .2)); [m.lathe([(.05, 0), (.09, .8), (.05, 2.6), (.10, 2.7), (.0, 2.9)], GOL, (1.72 * math.cos(a), .3, 1.72 * math.sin(a)), seg=12) for a in (-.75, -2.39, .75, 2.39)]; m.lathe([(1.86, 3.0), (1.92, 3.06), (1.92, 3.2), (1.86, 3.26), (1.80, 3.12)], GOL, seg=36); [m.box((1.88 * math.cos(a), 3.46, 1.88 * math.sin(a)), (.5, .5, .05), GOL, r=(0, 90 - math.degrees(a), 0), taper=(.1, 1), b=.01, seg=1, d=1) for a in np.linspace(0, 6.28, 13)[:-1]]; m.lathe([(1.84, 3.1), (1.0, 3.7), (0, 4.0)], R_, seg=30, d=1); m.lathe([(0, 3.98), (1.0, 3.68), (1.84, 3.08)], R_, seg=30, d=1)
def goldtub(m):
    m.pipe((0, .42, 0), 2.6, 2.15, .84, GOL, 'y', 44); m.cyl((0, .62, 0), 2.2, .02, WTR, 'y', 40); m.lathe([(2.66, .84), (2.38, .94), (2.1, .84)], GOL, seg=44, d=1); m.col((0, .42, 0), (3.7, .84, 5.0)); m.col((0, .42, 0), (5.0, .84, 3.7)); m.box((0, 1.15, 2.4), (.5, .5, .24), GOL, b=.08); m.tube([(0, 1.2, 2.3), (0, 1.6, 2.0), (0, 1.5, 1.6), (0, 1.3, 1.52)], .07, GOL, 10); [m.ball((.34 * s, 1.1, 2.36), .10, JWL(c), 12, d=1) for s, c in ((-1, '#1848b0'), (1, '#b01818'))]; Y = PNT('#e2b21b', a=(0, .4, .05)); m.ball((.7, .70, -.6), .13, Y, 14, sc=(1, .75, 1.25)); m.ball((.7, .86, -.70), .08, Y, 12); m.box((.7, .855, -.79), (.05, .02, .05), PNT('#d06a1a'), b=.005, d=1); crown_(m, .7, .92, -.70, .55, '#8a1216')
def globe(m):
    """Two metres of world. Most of it has been corrected in red."""
    B_, G_, R_ = PNT('#3a6a86', a=(0, .4, .1)), PNT('#b9a46a', a=(0, .5, .1)), PNT('#a01818', a=(0, .5, .1)); [m.tube([(.5 * math.cos(a), .02, .5 * math.sin(a)), (.7 * math.cos(a), .5, .7 * math.sin(a)), (1.12 * math.cos(a), 1.1, 1.12 * math.sin(a))], .05, EBO, 8) for a in (0, 1.57, 3.14, 4.71)]; m.lathe([(1.08, -.05), (1.18, -.05), (1.18, .05), (1.08, .05)], GOL, (0, 1.2, 0), seg=40, d=1); m.ball((0, 1.3, 0), 1.0, B_, 36); m.col((0, 1.1, 0), (1.9, 2.2, 1.9)); rng = np.random.default_rng(5)
    for k in range(13):
        a, t, r = rng.uniform(0, 6.28), rng.uniform(-.7, 1.0), rng.uniform(.2, .42); n = 14; d = np.array([math.cos(t) * math.cos(a), math.sin(t), math.cos(t) * math.sin(a)]); u = np.cross(d, [0, 1, .1]); u /= np.linalg.norm(u); v = np.cross(u, d); V = [d * 1.012]
        for w in (.5, 1):
            for i in range(n): q = w * r * (1 + .28 * math.sin(i * .9 + k) + .12 * math.sin(i * 1.8 + k * 2)); p = d + (u * math.cos(2 * math.pi * i / n) + v * math.sin(2 * math.pi * i / n)) * q; V.append(p / np.linalg.norm(p) * 1.012)
        Fc = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + i, 1 + n + i, 1 + n + (i + 1) % n, 1 + (i + 1) % n) for i in range(n)]; m.add([(x, y + 1.3, z) for x, y, z in V], Fc if np.dot(np.cross(V[1] - V[0], V[2] - V[0]), d) > 0 else [f[::-1] for f in Fc], R_ if k % 4 else G_, smooth=40)
def curtain(m):
    R_ = FAB('#7a1014'); V, Fc = [], []; n = 40
    for s in (-1, 1):
        o = len(V)
        for i in range(n + 1): u = i / n; [V.append((s * (.95 + u * (.75 - .35 * math.sin(math.pi * min(1, max(0, (1 - y) * 1.0))) * .6)), y * 5.4, -.06 * math.sin(i * 1.55) - .05)) for y in (0, .25, .4, .7, 1)]
        for i in range(n): [Fc.append((o + i * 5 + j, o + (i + 1) * 5 + j, o + (i + 1) * 5 + j + 1, o + i * 5 + j + 1)) for j in range(4)]
    m.add(V, Fc, R_, smooth=60); m.add([(x, y, z + .01) for x, y, z in V], [f[::-1] for f in Fc], R_, smooth=60); m.cyl((0, 5.46, -.08), .05, 3.9, GOL, 'x', 10); [m.ball((s * 1.98, 5.46, -.08), .1, GOL, 10, d=1) for s in (-1, 1)]; [m.box((s * 1.24, 2.1, -.06), (.66, .09, .2), GOL, b=.02, d=1) for s in (-1, 1)]
def stove(m):
    m.box((0, .45, 0), (2.4, .9, .9), STL.c('#8a8c8c'), b=.02, seg=1); m.box((0, .92, 0), (2.44, .05, .94), BLK, b=.01, seg=1); [m.pipe((x, .96, z), .14, .10, .03, STL, 'y', 16, d=1) for x in (-.8, 0, .8) for z in (-.22, .22)]; [m.box((x, .42, -.46), (.7, .5, .02), BLK, b=.01, d=1) for x in (-.78, 0, .78)]; m.box((0, 2.5, 0), (2.6, .5, 1.0), STL.c('#8a8c8c'), taper=(.6, .5), b=.02, seg=1, d=1); m.cyl((-.8, 1.12, .22), .17, .28, GOL, 'y', 20); m.cyl((.8, 1.06, -.2), .2, .16, STL.c('#a8aaaa'), 'y', 20, d=1); m.col((0, .47, 0), (2.4, .94, .9))
# ---- the gardens
def lip(m, k, y0, mat, jit=0, seed=6):
    """The mustache, as a solid. Four metres wide at k = 1."""
    n = (40, 22, 10)[m.lod]; seg = (12, 8, 6)[m.lod]; V = []; Fc = []; rng = np.random.default_rng(seed)
    for i in range(n + 1):
        u = i / n * 2 - 1; s = abs(u); x = u * 2.0; y = .32 * math.exp(-((s - .22) / .17) ** 2) - .2 * math.exp(-(s / .07) ** 2) - .5 * s ** 1.5 + 1.5 * max(0, s - .62) ** 1.6 * 2.0; r = max(.05, .52 * (1 - s ** 2.4) ** .8)
        for q in range(seg): a = 2 * math.pi * q / seg; j = rng.uniform(1 - jit, 1 + jit) if jit else 1; V.append((x * k, y0 + (y + math.sin(a) * r * j) * k, math.cos(a) * r * .8 * j * k))
    for i in range(n): [Fc.append((i * seg + q, i * seg + (q + 1) % seg, (i + 1) * seg + (q + 1) % seg, (i + 1) * seg + q)) for q in range(seg)]
    m.add(V, Fc, mat, smooth=70)
def topmush(m):
    """The national plant."""
    m.box((0, .3, 0), (3.4, .6, 1.3), MRB, b=.05, seg=1); m.box((0, .62, 0), (3.1, .06, 1.0), Mat('dirt', None, 0, 1, 0), b=0, d=1); m.cyl((0, 1.1, 0), .09, 1.2, WOD, 'y', 10); m.col((0, .3, 0), (3.4, .6, 1.3)); lip(m, 1, 2.05, LEAFG, .1)
    m.col((0, 2.1, 0), (3.6, .9, .8))
def yew(m):
    m.box((0, .28, 0), (1.0, .56, 1.0), MRB, b=.04, seg=1); m.lathe([(.55, .56), (.62, .75), (.5, 1.4), (.33, 2.2), (.14, 2.9), (0, 3.2)], LEAFG, seg=(16, 10, 7)[m.lod]); m.ball((0, 3.2, 0), .12, GOL, 10, d=1); m.col((0, .28, 0), (1.0, .56, 1.0)); m.col((0, 1.4, 0), (.8, 2.0, .8))
def hedge(m):
    rng = np.random.default_rng(2); n = (14, 6, 2)[m.lod]; V = []; Fc = []
    for i in range(n + 1): x = -2 + 4 * i / n; [V.append((x, y + rng.uniform(-.03, .03) * (y > 0), z + rng.uniform(-.03, .03))) for y, z in ((0, -.42), (.55, -.45), (1.05, -.38), (1.1, 0), (1.05, .38), (.55, .45), (0, .42))]
    for i in range(n): [Fc.append((i * 7 + k, i * 7 + k + 1, (i + 1) * 7 + k + 1, (i + 1) * 7 + k)) for k in range(6)]
    m.add(V, Fc, LEAFG, smooth=50); [m.add([(s * 2, .0, -.42), (s * 2, 1.05, -.38), (s * 2, 1.05, .38), (s * 2, 0, .42)], [(0, 1, 2, 3) if s < 0 else (3, 2, 1, 0)], LEAFG) for s in (-1, 1)]; m.col((0, .54, 0), (4.0, 1.08, .8))
def fountain(m):
    """Drained in October, when the pump was needed elsewhere."""
    m.pipe((0, .4, 0), 7.0, 6.4, .8, MRB, 'y', 48); m.cyl((0, .10, 0), 6.5, .12, Mat('tile', '#4f8f96', 0, .3, .1), 'y', 48); m.lathe([(7.1, .8), (6.7, .92), (6.3, .8)], MRB, seg=48, d=1); m.lathe([(1.5, .1), (1.2, .4), (.55, .8), (.5, 1.9), (2.5, 2.3), (2.7, 2.5), (2.4, 2.45), (.45, 2.2), (.35, 3.4), (1.2, 3.7), (1.3, 3.85), (0, 3.7)], MRB, seg=32)
    for k in range(20): a = 2 * math.pi * k / 20; c_, s_ = math.cos(a), math.sin(a); m.col((6.7 * c_, .42, 6.7 * s_), (.7, .84, 2.2), (0, -math.degrees(a), 0))
    m.col((0, 1.2, 0), (1.4, 2.4, 1.4))
    for k in range(4): a = math.pi / 4 + math.pi / 2 * k; missile_(m, 3.9 * math.cos(a), .16, 3.9 * math.sin(a), 1.5, GOL, GOL)
    lip(m, .62, 4.15, GOL)
def palwall(m):
    m.box((0, .5, 0), (8.0, 1.0, .8), MRB, b=.03, seg=1); m.box((0, 1.06, 0), (8.0, .14, .95), MRB, b=.02, seg=1, d=1); m.box((-4, 1.9, 0), (.8, 3.8, .8), MRB, b=.03, seg=1); m.ball((-4, 4.1, 0), .36, GOL, 14, d=1); [m.box((-3.5 + i * .29, 2.2, 0), (.04, 2.2, .04), GLD, b=0, d=(1 if i % 2 == 0 else 0)) for i in range(25)]; [m.box((-3.5 + i * .29, 3.42, 0), (.09, .26, .05), GLD, taper=(.1, 1), b=0, d=0) for i in range(25)]; [m.box((0, y, 0), (7.4, .07, .06), GLD, b=0, d=1) for y in (1.3, 3.2)]; m.box((.25, 2.2, 0), (7.3, 2.0, .01), Mat('flat', '#5a4a24', .4, .5, 0), b=0) if m.lod == 2 else None; m.col((0, .56, 0), (8.0, 1.12, .8)); m.col((-4, 1.9, 0), (.8, 3.8, .8)); m.col((.2, 2.2, 0), (7.4, 2.2, .06))
def palgate(m):
    """Triumphal arch over the drive, eleven metres clear. One of its gates is lying in the garden."""
    for s in both(m): m.box((9.2, 4.6, 0), (5.4, 9.2, 4.6), STN, b=.05, seg=1); m.col((9.2, 4.6, 0), (5.4, 9.2, 4.6)); m.box((9.2, .5, 0), (5.9, 1.0, 5.1), MRB, b=.04, seg=1, d=1); [m.cyl((x, 5.0, z), .42, 7.4, MRB, 'y', 16) for x in (7.2, 11.2) for z in (-2.7, 2.7)]; [m.box((x, 8.85, z), (1.1, .4, 1.1), GLD, b=.02, seg=1, d=1) for x in (7.2, 11.2) for z in (-2.7, 2.7)]; m.box((9.2, 4.2, -2.34), (1.7, 3.0, .1), DRK, b=0, d=1)
    m.box((0, 10.6, 0), (24.4, 2.8, 5.0), STN, b=.05, seg=1); m.col((0, 10.6, 0), (24.4, 2.8, 5.0)); m.box((0, 12.2, 0), (25.4, .5, 6.0), MRB, b=.04, seg=1); m.box((0, 9.25, 0), (24.8, .3, 5.4), GLD, b=.03, seg=1, d=1); m.box((0, 12.9, 0), (12, 1.0, 4), STN, b=.04, seg=1, d=1)
    lip(m, 2.7, 14.6, GOL)
    m.sock('sign', (0, 10.7, -2.54), (0, 0, -1)); m.sock('sign2', (0, 10.7, 2.54), (0, 0, 1))
# ---- below
H = 3.3
def underpal(m):
    """Concrete, paint and cable. All the cable goes the same way."""
    L = m.lod; WD = Mat('planks', '#6a4a30', 0, .7, .05); c = 1.3; dr = lambda z, w=.85: (z - w, 0, z + w, 2.25)
    if L == 2: m.box((1, 1.6, -11), (38, 3.2, 80), GRY, b=0); return
    def wall(ax, a, b, p, o, i, hs=(), **k): (wx if ax == 'x' else wz)(m, a, b, p, 0, H, .4, o, i, hs, cell=c, **k); [fr(ax, h, p) for h in hs if h[1] == 0]
    def fr(ax, h, p):
        a, b, e, d = h; mk = (lambda u, y: (u, y, p)) if ax == 'x' else (lambda u, y: (p, y, u)); sz = (lambda l, hh, dd: (l, hh, dd)) if ax == 'x' else (lambda l, hh, dd: (dd, hh, l)); [m.box(mk(u, d / 2), sz(.12, d, .5), STL, b=.01, seg=1, d=1) for u in (a, e)]; m.box(mk((a + e) / 2, d), sz(e - a + .12, .12, .5), STL, b=.01, seg=1, d=1)
    G = GRY
    # lobby
    wall('x', -6.2, 6.2, 28.2, G, G); wall('z', 18, 28, -6.2, G, G); wall('z', 18, 28, 6.2, G, G); wall('x', -15.2, 13.2, 18.2, G, G, [(-1.3, 0, 1.3, 2.5)])
    # spine and the rooms on both sides
    wall('z', -14, 18, -2.0, G, G, [dr(13), dr(5), dr(-1), dr(-8.5)]); wall('z', -14, 18, 2.0, G, G, [dr(13), dr(2), dr(-9)])
    wall('z', 8.2, 18, -15.2, G, G); wall('x', -17.2, -2.2, 8.2, WD, G); wall('z', -3.8, 8, -17.2, G, WD); wall('x', -17.2, -2.2, -3.8, G, WD, [(-13.9, 0, -12.2, 2.25)]); wall('z', -14, -4, -17.2, G, G)
    wall('z', 8.2, 18, 13.2, G, G); wall('x', 2.2, 19.2, 8.2, Mat('concworn', '#6e7a86', 0, 1, .1), G, [(9.2, 0, 10.9, 2.25)]); wall('z', -3.8, 8, 19.2, Mat('concworn', '#6e7a86', 0, 1, .1), G); wall('x', 2.2, 19.2, -3.8, G, Mat('concworn', '#6e7a86', 0, 1, .1), [(14.2, 0, 15.9, 2.25)]); wall('z', -14, -4, 19.2, G, G)
    wall('x', -17.2, 19.2, -14.3, G, G, [(-1.5, 0, 1.5, 2.7)])
    # the cable gallery, the vestibule, the last room
    wall('z', -34.2, -14.5, -2.8, G, G); wall('z', -34.2, -14.5, 2.8, G, G); wall('x', -4.8, 4.8, -34.2, G, G, [(-1.5, 0, 1.5, 2.5)]); wall('z', -40.4, -34.4, -4.8, G, G); wall('z', -40.4, -34.4, 4.8, G, G); wall('x', -5.4, 5.4, -40.6, G, G, [(-.95, 0, .95, 2.3), (2.6, 1.0, 3.2, 1.45)]); wall('z', -50, -40.8, -5.4, G, G); wall('z', -50, -40.8, 5.4, G, G); wall('x', -5.6, 5.6, -50.2, G, G)
    for x0, z0, x1, z1, f in ((-6, 18.4, 6, 28, TIL.c('#8a8a80')), (-1.8, -14.1, 1.8, 18.1, GRF), (-15, 8.4, -2.2, 18, GRF), (-17, -3.6, -2.2, 8, Mat('planks', '#5a3a24', 0, .6, .05)), (-17, -14.1, -2.2, -4, GRF), (2.2, 8.4, 13, 18, GRF), (2.2, -3.6, 19, 8, BLK.c('#2a2a2c')), (2.2, -14.1, 19, -4, GRF), (-2.6, -34, 2.6, -14.5, GRF), (-4.6, -40.4, 4.6, -34.4, GRF), (-5.2, -50, 5.2, -40.8, GRF.c('#8a877c'))):
        m.slab(x0 - .2, -.1, z0 - .2, x1 + .2, .02, z1 + .2, f, cell=c, faces=('+y',), col=False); m.slab(x0 - .3, H, z0 - .3, x1 + .3, H + .4, z1 + .3, {'-y': GRY, '*': CNW}, cell=c * 1.4); m.col(((x0 + x1) / 2, -.1, (z0 + z1) / 2), (x1 - x0 + .4, .24, z1 - z0 + .4))
        for z, q in ((z0, 1), (z1, -1)): m.box(((x0 + x1) / 2, H - .1, z + q * .05), (x1 - x0, .2, .1), CON, b=0, d=0)
    band = lambda x0, z0, x1, z1: m.box(((x0 + x1) / 2, 1.28, (z0 + z1) / 2), (max(.012, abs(x1 - x0)), .06, max(.012, abs(z1 - z0))), PNT('#7a1a14'), b=0, d=1)
    for s in (-1, 1): band(s * 1.795, -14, s * 1.795, 18) if False else [band(s * 1.79, a, s * 1.79, b) for a, b in (((-14, -9.4), (-7.6, -1.9), (-.1, 4.1), (5.9, 12.1), (13.9, 18)) if s < 0 else ((-14, -9.9), (-8.1, 1.1), (2.9, 12.1), (13.9, 18)))]; band(s * 2.59, -34, s * 2.59, -14.6)
    # elevator that will not be coming
    m.box((0, 1.25, 27.93), (2.4, 2.5, .1), STL, b=.02, seg=1); [m.box((s * .55, 1.2, 27.86), (1.06, 2.3, .05), STL.c('#8d8d88'), b=.01, seg=1) for s in (-1, 1)]; m.box((1.6, 1.25, 27.95), (.2, .32, .06), GOL, b=.01, d=1); m.ball((1.6, 1.3, 27.9), .035, DRK, 8, d=1)
    # trays and cable: thin at the start, a river at the end
    rng = np.random.default_rng(9)
    def cable(pts, r, mt=CAB): m.tube(pts, r, mt, 8 if L == 0 else 5, d=1 if r > .03 else 0)
    def tray(x, z0, z1, y, n, r):
        m.box((x, y - .02, (z0 + z1) / 2), (n * r * 2.3 + .1, .03, abs(z1 - z0)), STL, b=0, d=1); [m.box((x, (y + H) / 2, z), (.03, H - y, .03), STL, b=0, d=0) for z in np.arange(min(z0, z1) + 1, max(z0, z1), 3)]
        for i in range(n): xx = x + (i - (n - 1) / 2) * r * 2.25; zs = np.linspace(z0, z1, max(3, int(abs(z1 - z0) / 2.4))); cable([(xx + rng.uniform(-.02, .02), y + r + rng.uniform(0, .02), z) for z in zs], r, CBR if i % 4 == 1 else CAB)
    tray(-1.2, 18, -14.4, 2.9, 5, .035); tray(1.2, -8, -14.4, 2.75, 7, .055); m.box((1.62, 2.9, -7.6), (.5, .5, .8), STL, b=.02, d=1)
    for s in (-1, 1): tray(s * 1.95, -14.4, -40.7, 2.75, 7, .07); tray(s * 2.2, -14.4, -34, 2.1, 5, .06)
    for i in range(9): x = -1.9 + i * .10 if i < 5 else 1.45 + (i - 5) * .12; cable([(x + .10 * math.sin(z * .4 + i), .075, z) for z in np.linspace(-14.4, -41.0, 18)], .062, CBR if i % 3 == 0 else CAB)
    for s in (-1, 1): m.col((s * 1.72, .05, -27), (.6, .1, 25))
    # every one of them ends here
    for i in range(12):
        s = -1 if i % 2 else 1; x0 = s * (1.45 + (i // 2) * .10); a = rng.uniform(.3, 1.2); x1, z1 = s * rng.uniform(1.4, 4.4), -rng.uniform(42.6, 47.6); cable([(x0, .07, -40.8), (x0 + s * .1, .07, -41.6), ((x0 + x1) / 2 + rng.uniform(-.4, .4), .07, (z1 - 41.6) / 2 - .2), (x1, .07, z1), (x1 + .4 * math.cos(a), .07, z1 - .4 * math.sin(a))], .062, CBR if i % 3 == 0 else CAB); e = (x1 + .5 * math.cos(a), .08, z1 - .5 * math.sin(a)); m.box(e, (.24, .14, .17), BAK, r=(0, math.degrees(a), 0), b=.03, d=1); [m.cyl((e[0] + .16 * math.cos(a) + q * math.sin(a), .08, e[2] - .16 * math.sin(a) + q * math.cos(a)), .013, .10, GOL, 'x', 8, r=(0, math.degrees(a), 0), d=1) for q in (-.045, .045)]
    for x, z in ((-8.5, 13.2), (7.6, 13.2), (-9.6, 2), (10.6, 2), (-9.6, -9), (10.6, -9)): m.cyl((x, 3.12, z), .09, 9.0, STL, 'x', 10, d=1); m.cyl((x, 3.1, z + .24), .05, 9.0, CBR, 'x', 8, d=0)
def curve(P, n=5):
    P = [np.array(p, float) for p in P]; o = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for k in range(n): t = k / n; o.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return o + [tuple(P[-1])]
def wheelh(m, z, r=.26): m.pipe((0, 1.3, z), r, r - .05, .05, STL, 'z', 28); [m.box((0, 1.3, z), (r * 1.9, .05, .04), STL, r=(0, 0, a), b=.01, d=1) for a in (0, 60, 120)]; m.cyl((0, 1.3, z + .08), .06, .2, STL, 'z', 14)
def blastdoor(m):
    Y = PNT('#c9a227', a=(0, .9, .6)); m.box((0, 1.38, 0), (3.2, 2.76, .32), OLV, b=.03); [m.box((x, 1.38, -.18), (.16, 2.6, .06), OLV, b=.01, d=1) for x in (-1.35, -.7, .7, 1.35)]; [m.box((0, y, -.18), (3.0, .16, .06), OLV, b=.01, d=1) for y in (.35, 2.4)]; [m.box((-1.4 + i * .4, .12, -.215), (.2, .2, .012), Y if i % 2 == 0 else BLK, b=0, d=1) for i in range(8)]; wheelh(m, -.32, .36); m.col((0, 1.38, 0), (3.2, 2.76, .34))
def vault(m):
    m.box((0, 1.18, 0), (2.06, 2.36, .26), OLV, b=.06, seg=3); m.box((0, 1.18, .15), (1.7, 2.0, .08), STL, b=.04, d=1); wheelh(m, .34); [m.cyl((s * .97, y, .10), .07, .3, STL, 'y', 14, d=1) for s in (-1,) for y in (.5, 1.85)]; [m.cyl((.92, y, .16), .045, .22, GOL, 'x', 12, d=1) for y in (.4, .9, 1.7, 2.1)]; m.cyl((0, 1.95, .2), .06, .05, GLS, 'z', 14, d=1); m.col((0, 1.18, 0), (2.06, 2.36, .28))
def breaker(m):
    """Four switches the size of a forearm. Only one of them is down."""
    m.box((0, 1.25, 0), (3.2, 2.3, .22), OLV, b=.02, seg=1); m.box((0, 1.35, -.12), (3.0, 1.7, .03), BAK, b=.01, d=1); m.col((0, 1.25, 0), (3.2, 2.5, .3)); 
    for i in range(4): x = -1.1 + i * .73; [m.box((x, y, -.16), (.16, .12, .06), GOL, b=.01, d=1) for y in (1.0, 1.75)]; m.box((x, .92, -.17), (.24, .06, .08), STL, b=.01, d=1); m.cyl((x, 2.24, -.13), .055, .05, Mat('flat', '#e0281c' if i < 3 else '#46d05a', 0, .4, 0, emis=1), 'z', 16, d=1); m.cyl((x, 2.24, -.12), .075, .04, STL, 'z', 16, d=1)
    for i in range(3): m.cyl((-1 + i * 1.0, .42, -.13), .16, .05, WHT, 'z', 24, d=1); m.pipe((-1 + i * 1.0, .42, -.14), .18, .155, .07, BLK, 'z', 24, d=1); m.box((-1 + i * 1.0 + .03, .46, -.165), (.012, .13, .008), RED if i == 1 else BLK, r=(0, 0, (30, -58, 10)[i]), b=0, d=1)
def knife(m): m.ground = False; [m.box((s * .05, -.33, 0), (.022, .7, .05), GOL, b=.004) for s in (-1, 1)]; m.box((0, -.68, 0), (.17, .05, .05), BAK, b=.01); m.cyl((0, -.68, -.12), .035, .22, BAK, 'z', 14)
def dynamo(m):
    G = PNT('#4a5a4c', a=(.05, .9, .5)); m.box((0, .16, 0), (3.4, .32, 1.2), CON, b=.02, seg=1); m.box((-.55, .92, 0), (1.7, 1.1, .8), G, b=.04); [m.cyl((-1.15 + i * .4, 1.55, 0), .15, .22, STL, 'y', 14, d=1) for i in range(4)]; m.cyl((.95, .85, 0), .48, 1.0, G, 'x', 28, b=.03); [m.box((.62 + i * .16, .85, 0), (.05, 1.0, 1.0), G, b=.02, d=1) for i in range(5)]; m.cyl((-1.55, .85, 0), .5, .1, STL, 'x', 28); m.tube([(-.3, 1.5, .3), (-.3, 2.4, .3), (-.3, 3.3, .3)], .09, RST, 10); m.box((.1, 1.72, -.1), (.5, .5, .3), OLV, b=.02, d=1); [m.cyl((q, 1.8, -.26), .07, .03, WHT, 'z', 16, d=1) for q in (0, .2)]; m.col((0, .8, 0), (3.4, 1.6, 1.2))
def cabtable(m):
    """Seven places. Nobody has been sitting in them for long."""
    m.box((0, .74, 0), (4.2, .06, 1.7), EBO, b=.02); m.box((0, .70, 0), (4.0, .05, 1.5), EBO, b=.01, d=1); [m.box((x, .36, 0), (.5, .7, .9), EBO, b=.02, seg=1) for x in (-1.4, 1.4)]; m.box((0, .772, 0), (3.9, .004, .7), FAB('#24452f'), b=0, d=1); m.col((0, .39, 0), (4.2, .78, 1.7)); rng = np.random.default_rng(12)
    for s in (-1, 1):
        for x in (-1.5, -.5, .5, 1.5): m.box((x, .775, s * .58), (.24, .003, .32), Mat('flat', '#efe9da', 0, .9, 0), r=(0, rng.uniform(-14, 14), 0), b=0, d=1); m.box((x + .02, .80, s * .30), (.22, .06, .04), Mat('flat', '#efe9da', 0, .9, 0), taper=(1, .1), b=0, d=1); m.cyl((x + .3, .83, s * .5), .03, .11, Mat('flat', '#bfcfd0', .2, .1, 0), 'y', 12, d=1)
def ophone(m, c='#8a1216'): B_ = Mat('polymer', c, 0, .4, .05); m.ground = False; m.box((0, .05, 0), (.22, .10, .20), B_, taper=(.7, .7), b=.02, seg=2); m.cyl((0, .105, -.035), .055, .015, WHT, 'y', 20, r=(18, 0, 0), d=1); m.tube([(-.11, .13, .04), (-.05, .155, .04), (.05, .155, .04), (.11, .13, .04)], .020, B_, 10); [m.cyl((s * .11, .115, .04), .032, .035, B_, 'y', 14) for s in (-1, 1)]
def bunkbed(m):
    for y in (.42, 1.42): m.box((0, y, 0), (.86, .06, 1.96), STL, b=.01, seg=1); m.box((0, y + .10, 0), (.82, .15, 1.9), FAB('#5a5f50'), b=.05, seg=2); m.box((0, y + .21, .74), (.6, .12, .36), FAB('#cfc8b4'), b=.05, seg=2); m.box((0, y + .19, -.35), (.84, .05, 1.1), FAB('#7a6a4a'), b=.02, seg=1, d=1)
    [m.cyl((x, .95, z), .022, 1.9, STL, 'y', 10) for x in (-.42, .42) for z in (-.97, .97)]; m.col((0, .3, 0), (.9, .6, 2.0)); m.col((0, 1.48, 0), (.9, .3, 2.0))
def studiocam(m):
    [m.tube([(0, .9, 0), (math.cos(a) * .55, .08, math.sin(a) * .55)], .03, STL, 7) for a in (0, 2.09, 4.19)]; [m.ball((math.cos(a) * .55, .06, math.sin(a) * .55), .06, BLK, 10, d=1) for a in (0, 2.09, 4.19)]; m.cyl((0, 1.05, 0), .06, .4, STL, 'y', 12); m.box((0, 1.5, .05), (.34, .42, .9), PNT('#5d6468'), b=.03); m.cyl((0, 1.5, -.55), .13, .34, BLK, 'z', 22, r2=.10); m.cyl((0, 1.5, -.73), .11, .01, GLS, 'z', 22); m.box((0, 1.82, .3), (.28, .2, .34), BLK, b=.02, d=1); m.cyl((.10, 1.76, -.36), .025, .04, Mat('flat', '#e0281c', 0, .4, 0, emis=1), 'z', 12, d=1); m.box((0, 1.15, -.62), (.5, .02, .36), BLK, r=(-60, 0, 0), b=0, d=1); m.col((0, .9, 0), (.6, 1.8, .7))
def studiolamp(m): [m.tube([(0, .8, 0), (math.cos(a) * .5, .03, math.sin(a) * .5)], .018, BLK, 6) for a in (0, 2.09, 4.19)]; m.cyl((0, 1.5, 0), .02, 1.8, STL, 'y', 8); m.cyl((0, 2.35, 0), .2, .3, BLK, 'z', 20, r=(-14, 0, 0)); m.cyl((0, 2.31, -.155), .17, .01, GLO, 'z', 20, r=(-14, 0, 0)); [m.box((s * .24, 2.33, -.24), (.02, .34, .3), BLK, r=(-14, s * 24, 0), b=0, d=1) for s in (-1, 1)]; m.col((0, 1.2, 0), (.3, 2.4, .3))
def fan(m): m.pipe((0, 1.1, 0), .72, .68, .3, STL, 'z', 30); [m.box((.34 * math.cos(a), 1.1 + .34 * math.sin(a), 0), (.6, .2, .02), PNT('#7a8a90'), r=(22, 0, math.degrees(a)), b=.01, d=1) for a in np.linspace(0, 6.28, 6)[:-1]]; m.cyl((0, 1.1, 0), .1, .2, BLK, 'z', 14); m.box((0, .2, 0), (1.0, .4, .6), OLV, b=.02, d=1); [m.box((0, 1.1, s * .16), (1.36, .015, .015), STL, r=(0, 0, a), b=0, d=0) for a in (0, 45, 90, 135) for s in (-1, 1)]; m.col((0, .9, 0), (1.4, 1.8, .5))
def bulb(m): m.ground = False; m.box((0, 0, -.03), (.2, .3, .06), STL, b=.02, seg=1); m.ball((0, 0, -.10), .085, GLO, 14, sc=(.9, 1.35, .7)); [m.tube([(math.cos(a) * .10, -.14, -.06), (math.cos(a) * .10, 0, -.17 - .02 * abs(math.sin(a))), (math.cos(a) * .10, .14, -.06)], .007, STL, 5, d=1) for a in (0, .9, 2.24, 3.14)]
def bulbr(m): m.ground = False; m.box((0, 0, -.03), (.2, .3, .06), STL, b=.02, seg=1); m.ball((0, 0, -.10), .085, Mat('flat', '#ff3a22', 0, .4, 0, emis=1), 14, sc=(.9, 1.35, .7)); [m.tube([(math.cos(a) * .10, -.14, -.06), (math.cos(a) * .10, 0, -.17), (math.cos(a) * .10, .14, -.06)], .007, STL, 5, d=1) for a in (0, .9, 2.24, 3.14)]
def qmachine(m):
    """Nobody has been able to say what this is. It hums."""
    E = ENM; m.box((0, .10, 0), (1.5, .14, .95), BLK, b=.03, seg=1); [m.cyl((x, .03, z), .07, .06, BLK, 'y', 14, d=1) for x in (-.6, .6) for z in (-.34, .34)]; m.box((0, .78, 0), (1.42, 1.22, .86), E, b=.10, seg=4); m.box((0, 1.46, 0), (1.1, .16, .66), E, b=.06, seg=3); m.pipe((0, .86, -.44), .30, .24, .08, GOL, 'z', 32); m.cyl((0, .86, -.445), .245, .02, Mat('flat', '#ffcf7a', 0, .3, 0, emis=1), 'z', 30); [m.box((0, .86, -.47), (.012, .46, .012), BRS_, r=(0, 0, a), b=0, d=1) for a in (0, 60, 120)]
    for i in range(3): x = -.52; y = .5 + i * .28; m.cyl((x, y, -.445), .075, .04, BLK, 'z', 20, d=1); m.cyl((x, y, -.468), .062, .01, WHT, 'z', 20, d=1); m.box((x + .015, y + .012, -.476), (.006, .05, .003), BLK, r=(0, 0, (-40, 0, 25)[i]), b=0, d=1)
    for i in range(6): m.box((.42 + (i % 2) * .16, .52 + (i // 2) * .15, -.45), (.10, .07, .05), (BAK, WHT, BAK, BAK, CBR, BAK)[i], b=.01, d=1)
    m.box((.5, 1.12, -.44), (.34, .12, .03), BLK, b=.01, d=1); m.box((.5, 1.11, -.52), (.16, .002, .20), Mat('flat', '#efe9da', 0, .9, 0), b=0, d=1); [m.cyl((x, 1.62, 0), .05, .22, BAK, 'y', 14) for x in (-.36, .36)]; m.lathe([(.16, 0), (.18, .03), (.10, .10), (.08, .14)], GOL, (0, 1.53, 0), seg=24); m.ball((0, 1.92, 0), .22, Mat('flat', '#ffe6b0', 0, .06, 0, emis=1), 24); m.tube(curve([(-.36, 1.72, 0), (-.34, 1.95, 0), (-.2, 2.2, 0), (0, 2.28, 0), (.2, 2.2, 0), (.34, 1.95, 0), (.36, 1.72, 0)], 6 - m.lod * 2), .018, GOL, 8)
    for s in (-1, 1): [m.box((s * .715, .55 + i * .07, 0), (.02, .03, .5), BLK, b=0, d=1) for i in range(7)]
    m.tube(curve([(.55, .22, .40), (.7, .10, .7), (1.2, .04, .8), (1.7, .04, .2), (1.6, .04, -.7), (1.15, .04, -1.05)], 6 - m.lod * 2), .022, BAK, 8); m.box((1.10, .05, -1.13), (.07, .06, .10), BAK, r=(0, 28, 0), b=.012); [m.cyl((1.05 + s * .022, .05, -1.215 - s * .01), .006, .05, GOL, 'z', 6, r=(0, 28, 0), d=1) for s in (-1, 1)]; m.col((0, .8, 0), (1.5, 1.6, .95)); m.sock('tag', (.5, .34, -.47), (0, 0, -1))
BRS_ = Mat('steel', '#a87a2c', 1, .5, .2)
def qring(m): m.ground = False; m.lathe([(.36, -.02), (.40, 0), (.36, .02), (.34, 0)], GOL, seg=44); [m.ball((.38 * math.cos(a), 0, .38 * math.sin(a)), .035, GOL, 10) for a in (0, 2.09, 4.19)]
def cup(m):
    m.ground = False; W = Mat('paint', '#f2ecdc', 0, .25, 0); m.lathe([(0, .004), (.045, .004), (.085, .018), (.088, .022), (.05, .012), (0, .010)], W, seg=30); m.lathe([(0, .012), (.024, .012), (.027, .018), (.040, .045), (.046, .076), (.043, .076), (.037, .046), (.02, .022), (0, .02)], W, seg=30); m.cyl((0, .066, 0), .0425, .002, Mat('flat', '#7a3a12', 0, .05, 0), 'y', 26); m.tube([(.043, .064, 0), (.066, .060, 0), (.066, .036, 0), (.038, .034, 0)], .005, W, 8); m.lathe([(.0875, .021), (.0885, .0225), (.0875, .024)], GOL, seg=30, d=1); m.lathe([(.0455, .0755), (.0465, .077), (.0445, .077)], GOL, seg=30, d=1); m.tube([(-.06, .026, .02), (-.02, .028, .055), (.03, .027, .066)], .003, STL.c('#c8c8c8'), 6, d=1)
def teacart(m): [m.box((0, y, 0), (.8, .04, .5), WOD, b=.01, seg=1) for y in (.32, .78)]; [m.cyl((x, .45, z), .018, .82, GOL, 'y', 10) for x in (-.37, .37) for z in (-.22, .22)]; [m.cyl((x, .05, z), .05, .03, BLK, 'z', 14, d=1) for x in (-.37, .37) for z in (-.22, .22)]; m.lathe([(0, 0), (.12, 0), (.14, .06), (.10, .16), (.05, .2), (0, .21)], ENM, (-.16, .80, 0), seg=22); m.tube([(-.28, .86, 0), (-.36, .92, 0), (-.38, .98, 0)], .015, ENM, 8, d=1); [m.lathe([(0, 0), (.02, 0), (.04, .05), (.045, .07), (0, .06)], Mat('paint', '#f2ecdc', 0, .25, 0), (x, .80, z), seg=14, d=1) for x, z in ((.10, -.10), (.24, .08), (.08, .12))]; m.col((0, .42, 0), (.8, .84, .5))
def teacrate(m):
    m.box((0, .35, 0), (1.0, .7, .7), Mat('planks', '#a8824e', 0, 1, .1), b=.01, seg=1); [m.box((0, y, s * .355), (1.02, .07, .02), Mat('planks', '#7a5a34', 0, 1, .1), b=0, d=1) for y in (.06, .64) for s in (-1, 1)]; [m.box((x, .35, -.36), (.07, .68, .02), Mat('planks', '#7a5a34', 0, 1, .1), b=0, d=1) for x in (-.46, .46)]; m.box((0, .36, -.352), (.36, .2, .006), PNT('#8a1216'), b=0, d=1); m.col((0, .35, 0), (1.0, .7, .7))
def baton(m):
    # handed over on a Tuesday; about as long as a forearm, and lying on its side
    R_ = PNT('#8a1216'); m.ground = False; m.cyl((0, .027, 0), .021, .40, R_, 'x', 16); [m.cyl((x, .027, 0), .027, .045, GOL, 'x', 16) for x in (-.20, .20)]; [m.cyl((x, .027, 0), .0235, .012, GOL, 'x', 16, d=1) for x in (-.10, 0, .10)]
UP = ['baton', 'palaceopen', 'throne', 'chandelier', 'feast', 'gchair', 'bust', 'vitrine', 'showmissile', 'crownrack', 'crownbed', 'goldtub', 'globe', 'curtain', 'stove', 'topmush', 'yew', 'hedge', 'fountain', 'palwall', 'palgate']
LOW = ['underpal', 'blastdoor', 'vault', 'breaker', 'knife', 'dynamo', 'cabtable', 'ophone', 'bunkbed', 'studiocam', 'studiolamp', 'fan', 'bulb', 'bulbr', 'qmachine', 'qring', 'cup', 'teacart', 'teacrate']
ALL = {n: globals()[n] for n in UP + LOW}
PACKS = {'palace': UP, 'bunker': LOW}
