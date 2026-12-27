"""First-person arms. Hands are sculpted already closed around a grip, sleeves have real folds, cuffs and seams.
Hand space: the thing being held passes through the origin, -Z points where the weapon points, +Y is up."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from soldiers import *
LODS = 1; V3 = lambda *a: np.array(a, float)
W = {'R': V3(.030, -.030, .108), 'L': V3(-.040, -.052, .088)}; FD = {'R': V3(.16, -.26, 1.), 'L': V3(-.42, -.62, 1.)}
for k in 'RL': FD[k] /= np.linalg.norm(FD[k])
EL = {k: W[k] + FD[k] * .27 for k in 'RL'}
def chain(P, pts, rs, k=.004):
    d = None
    for a, b, r0, r1 in zip(pts, pts[1:], rs, rs[1:]): c = cap(P, a, b, r0, r1); d = c if d is None else smin(d, c, k)
    return d
# finger joints, knuckle first
FR = [[V3(.036, .034, .034), V3(.0335, .036, -.012), V3(.0275, .033, -.036), V3(.010, .030, -.056)], [V3(.037, .013, .034), V3(.0365, .013, -.020), V3(.010, .010, -.040), V3(-.0165, .009, -.030)], [V3(.036, -.0095, .034), V3(.0365, -.010, -.018), V3(.010, -.013, -.037), V3(-.0175, -.013, -.026)], [V3(.034, -.031, .034), V3(.034, -.032, -.012), V3(.010, -.035, -.032), V3(-.015, -.034, -.022)]]
TR = [V3(.012, .020, .066), V3(-.014, .040, .044), V3(-.0275, .038, .012), V3(-.0285, .031, -.012)]
FL = [[V3(.026, -.012, z), V3(.041, .012, z - .003), V3(.0345, .035, z - .006), V3(.0175, .0455, z - .008)] for z in (-.034, -.0115, .011, .032)]
TL = [V3(-.026, -.020, .030), V3(-.042, .004, .010), V3(-.0405, .028, -.012), V3(-.0275, .044, -.028)]
RF = [(.0118, .0112, .0102, .0088), (.0122, .0114, .0104, .0090), (.0118, .0110, .0100, .0088), (.0108, .0100, .0092, .0080)]
def handf(P, sd, g=1.0):
    F, T_ = (FR, TR) if sd == 'R' else (FL, TL); w = W[sd]; f = FD[sd]
    if sd == 'R': d = smin(rbox(P @ np.eye(3), (.0265, .000, .056), (.0145, .043, .036), .013), ell(P, (.012, .014, .066), (.023, .030, .026)), .016); d = smin(d, cap(P, V3(.028, -.012, .080), w + f * .02, .029, .0285), .02)
    else: d = smin(rbox(P, (.002, -.0255, .004), (.036, .0125, .045), .0115), ell(P, (-.019, -.024, .026), (.022, .021, .027)), .016); d = smin(d, cap(P, V3(-.018, -.036, .046), w + f * .02, .027, .0280), .02)
    for q, r in zip(F, RF): d = smin(d, chain(P, q, [x * g for x in r]), .0055); d = smin(d, ell(P, q[0] + (.002 if sd == 'R' else 0, 0, 0), (.0125 * g,) * 3), .006); d = smin(d, ell(P, q[1], (.0121 * g,) * 3), .003); d = smin(d, ell(P, q[2], (.0108 * g,) * 3), .003)
    return smin(d, chain(P, T_, [.0165 * g, .0138 * g, .0122 * g, .0100 * g]), .008)
def sleevef(P, sd, loose=1.0):
    w, f = W[sd], FD[sd]; t = (P - w) @ f; Q = P - w - t[:, None] * f; r = np.linalg.norm(Q, axis=1); a = np.arctan2(Q[:, 1], Q[:, 0]); R = np.interp(t, [.0, .05, .16, .27, .40], [.0385, .041, .050, .057, .060]) * loose
    fold = .0042 * (1 - 2 * np.abs(n3(np.stack([t * 34 + np.sin(a * 2 + t * 20) * .8, np.cos(a) * 1.3, np.sin(a) * 1.3], 1) + 3))) * np.clip(t / .05, .2, 1) + .0016 * n3(P * 95)
    d = r - R - fold; d = smin(d, np.maximum(np.abs(t - .022) - .021, r - .0405 * loose), .003); return smax(smax(d, .000 - t, .004), t - .40, .004), t, r
def arm(m, sd, kind):
    m.ground = False; m.aodist = .06; m.aomin = .12; m.smooth = 60; us_ = kind == 'us'; lo, hi = (V3(-.055, -.09, -.08), V3(.075, .075, .16)) if sd == 'R' else (V3(-.10, -.11, -.075), V3(.07, .07, .14)); w, f = W[sd], FD[sd]; mir = 1 if sd == 'R' else -1
    m.node('hand'); g = lambda P: handf(P, sd, 1.09 if us_ else 1.0)
    def full(P):
        d = g(P)
        if us_:  # glove: panel seams, padded knuckles, wrist strap
            d = d + .0005 * n3(P * 260) + .0004 * np.sin(P[:, 2] * 900) * near(P, W[sd], .03); F = FR if sd == 'R' else FL
            for q in F[:4]: d = smin(d, ell(P, q[0] + ((.0065, 0, .002) if sd == 'R' else (.002, -.0045, 0)), (.0105, .0105, .0115)), .003)
        else: d = d + .00035 * n3(P * 300)
        t = (P - w) @ f; return smax(d, t - .05, .003)
    V, F, N = mesh(full, lo, hi, .0023, 5200 if us_ else 5200); C = None; F0 = FR if sd == 'R' else FL
    if us_:
        base = hexc('#8d7855'); C = np.tile(base, (len(V), 1)); dk = hexc('#4e4330'); palm = np.clip(((-V[:, 0] + .020) if sd == 'R' else (V[:, 1] + .010)) / .010, 0, 1); C = C * (1 - .75 * palm[:, None]) + dk * .75 * palm[:, None]
        for q in F0:
            for j, rr in ((1, .010), (2, .009)): k = .45 * near(V, q[j], rr); C = C * (1 - k[:, None]) + dk * k[:, None]
        k = .8 * (np.abs((V - w) @ f - .004) < .0085); C = C * (1 - k[:, None]) + hexc('#3a3226') * k[:, None]; mat = Mat('fabric', '#8d7855', 0, .92, .3)
    else:
        sk = hexc('#a87550'); C = np.tile(sk, (len(V), 1)); red = hexc('#8a5038'); T_ = TR if sd == 'R' else TL
        for q in [*F0, T_]:
            for p, rr in ((q[1], .010), (q[2], .009), (q[3], .010)): k = .35 * near(V, p, rr); C = C * (1 - k[:, None]) + red * k[:, None]
        for q in [*F0, T_]:  # nails sit on the back of the last joint
            d = q[3] - q[2]; d /= np.linalg.norm(d); c = q[3] + d * .0035 + ((.0, 0, -.0068) if q is F0[0] and sd == 'R' else (-.0072, 0, -.002) if sd == 'R' else (0, .0078, 0)); k = .8 * (near(V, c, .0062) > .45); C = C * (1 - k[:, None]) + hexc('#d2a488') * k[:, None]
        gl = np.ones(len(V))
        for q in [*F0, T_]: d = q[2] - q[1]; L = np.linalg.norm(d); d = d / L; s_ = (V - q[1]) @ d; near_ = np.linalg.norm(V - q[1] - np.clip(s_, 0, L)[:, None] * d, axis=1); d2 = q[3] - q[2]; s2 = np.clip((V - q[2]) @ d2 / (d2 @ d2), 0, 1); n2 = np.linalg.norm(V - q[2] - s2[:, None] * d2, axis=1); gl = np.where((np.minimum(near_, n2) < .0145) & ((s_ > L * .30) | (n2 < near_)), 0, gl)
        C = np.where(gl[:, None] > .5, hexc('#3c3a2c') * (1 + .12 * n3(V * 220))[:, None], C); mat = Mat('skin', '#a87550', 0, 1, .1)
    m.add(V, F, mat, smooth=180, vn=N, vc=C)
    m.node('fore', parent='hand'); sl = lambda P: sleevef(P, sd, 1.0 if us_ else 1.06)[0]; e = w + f * .40; pad = .085
    V, F, N = mesh(sl, np.minimum(w, e) - pad, np.maximum(w, e) + pad, .0050, 3400); m.add(V, F, OCP if us_ else RCAM, smooth=180, vn=N)
    ax = f; u = np.cross(ax, V3(0, 1, 0)); u /= np.linalg.norm(u); v = np.cross(u, ax); fr = lambda t, a, r: w + ax * t + (u * math.cos(a) + v * math.sin(a)) * r
    if sd == 'L':  # something on the wrist: a watch for the Coalition, a portrait badge for Ririqia
        from kit import Matrix; M_ = np.eye(4); n = (u * math.cos(1.9) + v * math.sin(1.9)); M_[:3, 0] = np.cross(n, ax); M_[:3, 1] = n; M_[:3, 2] = ax; M_[:3, 3] = w + ax * .004 + n * .0355; m.use('hand'); m.stack.append(m.stack[-1] @ M_)
        try:
            if us_: m.cyl((0, .0035, 0), .0195, .010, Mat('polymer', '#23221f', 0, .9, .3), 'y', 26, d=0, b=.002); m.cyl((0, .0092, 0), .0150, .0016, Mat('flat', '#0c120d', 0, .2, 0), 'y', 24, d=0); m.box((0, .0102, 0), (.015, .0004, .0062), Mat('flat', '#7d8c6a', 0, .4, 0), b=.0001, d=0); m.box((0, -.002, -.020), (.017, .006, .016), Mat('polymer', '#23221f', 0, 1, .2), b=.002, d=0); m.box((0, -.002, .020), (.017, .006, .016), Mat('polymer', '#23221f', 0, 1, .2), b=.002, d=0)
            else: m.cyl((0, .003, 0), .0175, .005, Mat('steel', '#b98a35', 1, .5, .2), 'y', 26, d=0, b=.001); star(m, (0, .0, 0), .001, Mat('paint', '#efe9da', 0, .8, 0), 0); m.prism([(.0125 * (1 if i % 2 == 0 else .42) * math.sin(math.pi * i / 5), .0125 * (1 if i % 2 == 0 else .42) * math.cos(math.pi * i / 5)) for i in range(10)], .0016, Mat('paint', '#7d1716', 0, .6, 0), (0, .0062, 0), axis='y', b=0, d=0)
        finally: m.stack.pop()
        m.lathe([(.0415, -.010), (.0425, -.006), (.0425, .006), (.0415, .010)], Mat('fabric', '#2c2a24', 0, 1, .2), tuple(w + ax * .004), axis='z', seg=30, r=(math.degrees(math.asin(-ax[1])) * -1 * -1, math.degrees(math.atan2(ax[0], ax[2])), 0), d=0) if False else None
    m.bake(); o = m.o; P = o['pos']; t = (P - w) @ f; k = np.clip(.5 - (t - .006) / .05, 0, 1); k = k * k * (3 - 2 * k); sv = o['bone'] == next(i for i, q in enumerate(m.nodes) if q['n'] == 'fore'); k = np.where(sv, np.minimum(k, .92) * (t < .05), np.where(t < -.02, 1, k)); w8 = np.round(np.stack([1 - k, k, 0 * k], 1) * 255); w8[:, 0] = 255 - w8[:, 1]
    o['bi'] = np.tile(np.array([0, 1, 0, 0]), (len(P), 1)); o['wgt'] = np.concatenate([w8 / 255, np.zeros((len(P), 1))], 1); el = EL[sd]; m.nodes = [dict(n='fore', p=-1, t=[float(x) for x in el]), dict(n='hand', p=0, t=[float(x) for x in w - el])]; m.cols = []; m.sockets = {'wrist': [*map(float, w), *map(float, f), 1]}
ALL = {'arm_us_R': lambda m: arm(m, 'R', 'us'), 'arm_us_L': lambda m: arm(m, 'L', 'us'), 'arm_rir_R': lambda m: arm(m, 'R', 'rir'), 'arm_rir_L': lambda m: arm(m, 'L', 'rir')}
PACKS = {'arms': list(ALL)}
