"""Characters. Bodies are signed distance fields turned into meshes, gear is modelled on top. Facing -Z, +X is the right hand."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from kit import *
from skimage import measure
D40 = math.radians(38)
J = {'hips': (0, .955, 0), 'spine': (0, 1.09, .005), 'chest': (0, 1.27, .01), 'neck': (0, 1.485, .015), 'head': (0, 1.575, .0)}
for sd, x in (('L', -1), ('R', 1)):
    sh = np.array([x * .188, 1.44, .012]); d = np.array([x * math.sin(D40), -math.cos(D40), -.06]); d /= np.linalg.norm(d); el = sh + d * .285; d2 = np.array([x * math.sin(D40 * .85), -math.cos(D40 * .85), -.22]); d2 /= np.linalg.norm(d2); wr = el + d2 * .262
    J.update({'arm' + sd: tuple(sh), 'fore' + sd: tuple(el), 'hand' + sd: tuple(wr), 'thigh' + sd: (x * .095, .92, 0), 'shin' + sd: (x * .108, .50, -.012), 'foot' + sd: (x * .114, .09, .018)}); J['_h' + sd] = tuple(d2)
BONES = ['hips', 'spine', 'chest', 'neck', 'head', 'armL', 'foreL', 'handL', 'armR', 'foreR', 'handR', 'thighL', 'shinL', 'footL', 'thighR', 'shinR', 'footR']
PAR = dict(hips=None, spine='hips', chest='spine', neck='chest', head='neck', armL='chest', foreL='armL', handL='foreL', armR='chest', foreR='armR', handR='foreR', thighL='hips', shinL='thighL', footL='shinL', thighR='hips', shinR='thighR', footR='shinR')
END = {'hips': J['spine'], 'spine': J['chest'], 'chest': J['neck'], 'neck': J['head'], 'head': (0, 1.78, 0)}
for sd in 'LR': h = np.array(J['hand' + sd]) + np.array(J['_h' + sd]) * .1; END.update({'arm' + sd: J['fore' + sd], 'fore' + sd: J['hand' + sd], 'hand' + sd: tuple(h), 'thigh' + sd: J['shin' + sd], 'shin' + sd: J['foot' + sd], 'foot' + sd: (J['foot' + sd][0], .03, -.12)})
jv = lambda n: np.array(J[n], float)
# ---- distance fields
def cap(P, a, b, ra, rb=None):
    rb = ra if rb is None else rb; a = np.asarray(a, float); b = np.asarray(b, float); ab = b - a; t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1); return np.linalg.norm(P - a - t[:, None] * ab, axis=1) - (ra + (rb - ra) * t)
def ell(P, c, r): r = np.asarray(r, float); q = (P - np.asarray(c, float)) / r; k = np.linalg.norm(q, axis=1); k2 = np.linalg.norm(q / r, axis=1) + 1e-9; return k * (k - 1) / k2
def rbox(P, c, h, r): q = np.abs(P - np.asarray(c, float)) - (np.asarray(h, float) - r); return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - r
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def smax(a, b, k): return -smin(-a, -b, k)
_L = np.random.default_rng(7).uniform(-1, 1, (32, 32, 32))
def n3(P):
    i = np.floor(P).astype(int); f = P - i; f = f * f * (3 - 2 * f); r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): r = r + _L[(i[:, 0] + a) & 31, (i[:, 1] + b) & 31, (i[:, 2] + c) & 31] * np.where(a, f[:, 0], 1 - f[:, 0]) * np.where(b, f[:, 1], 1 - f[:, 1]) * np.where(c, f[:, 2], 1 - f[:, 2])
    return r
def near(P, c, r): return np.exp(-np.sum((P - np.asarray(c, float)) ** 2, 1) / (r * r))
def folds(P, joints, amp=.007):
    w = sum(near(P, J[j], .13) for j in joints); q = P * np.array([13, 30, 13.]); a = n3(q + n3(P * 9)[:, None] * 1.6); b = n3(P * 21 + 5); return amp * (.35 + w) * (1 - np.abs(a) * 2) * .75 + .0025 * b
def mesh(f, lo, hi, res, tris):
    """Marching cubes, decimated, with smooth normals taken from the field itself."""
    import bpy; lo = np.array(lo, float); n = np.ceil((np.array(hi) - lo) / res).astype(int) + 1; g = np.stack(np.meshgrid(*[lo[i] + np.arange(n[i]) * res for i in range(3)], indexing='ij'), -1).reshape(-1, 3); v = f(g).reshape(n)
    V, F, _, _ = measure.marching_cubes(v, 0, spacing=(res,) * 3); V = V + lo; F = F[:, ::-1]
    if len(F) > tris:
        me = bpy.data.meshes.new('t'); me.from_pydata(V.tolist(), [], F.tolist()); ob = bpy.data.objects.new('t', me); bpy.context.collection.objects.link(ob); md = ob.modifiers.new('d', 'DECIMATE'); md.ratio = tris / len(F); dg = bpy.context.evaluated_depsgraph_get(); e = ob.evaluated_get(dg).to_mesh(); V = np.array([x.co[:] for x in e.vertices]); F = np.array([p.vertices[:] for p in e.polygons]); bpy.data.objects.remove(ob)
    e = res * .8; N = np.stack([f(V + np.eye(3)[k] * e) - f(V - np.eye(3)[k] * e) for k in range(3)], 1); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); 
    if ((fn * N[F[:, 0]]).sum(1) > 0).mean() < .5: F = F[:, ::-1]
    return V, F, N
# ---- groups: name -> (bones allowed, part number)
class Body(Model):
    def grp(s, name, bones, part=0):
        s.groups[name] = (bones, part); s.node(name)
        if part in (2, 3, 4, 5, 6, 7): s.ghosts = getattr(s, 'ghosts', set()) | {name}  # things not everybody wears throw no baked shade on the others
        return s
def begin(m): m.__class__ = Body; m.groups = {}; m.ground = False; m.aodist = .3; m.aomin = .05; m.smooth = 45
def T3(m, a, b, c): return (a, b, c)[m.lod]
ARMS = ['armL', 'foreL', 'handL', 'armR', 'foreR', 'handR']; LEGS = ['thighL', 'shinL', 'footL', 'thighR', 'shinR', 'footR']; TOR = ['hips', 'spine', 'chest']
def uniform(m, mat, tris, loose=1.0, dish=False):
    def f(P):
        d = ell(P, (0, 1.30, .008), (.178, .205, .122)); d = smin(d, ell(P, (0, 1.10, .0), (.158, .19, .112)), .06); d = smin(d, ell(P, (0, .955, .004), (.170, .13, .122)), .05); d = smin(d, cap(P, (-.145, 1.435, .012), (.145, 1.435, .012), .062), .06); d = smin(d, cap(P, (0, 1.45, .018), (0, 1.52, .015), .062, .058), .05)
        for sd in 'LR':
            a, e, w = jv('arm' + sd), jv('fore' + sd), jv('hand' + sd); d = smin(d, cap(P, a, e, .066 * loose, .053 * loose), .045); d = smin(d, cap(P, e, w - (w - e) * .02, .053 * loose, .040 * loose), .02)
            h, k, n = jv('thigh' + sd), jv('shin' + sd), jv('foot' + sd); d2 = cap(P, h + (0, .02, 0), k, .096 * loose, .072 * loose); d2 = smin(d2, cap(P, k, n + (0, .20, 0), .070 * loose, .063 * loose), .03); d2 = smin(d2, cap(P, n + (0, .20, 0), n + (0, .15, 0), .066, .05), .02); d = smin(d, d2, .035)
        d = smin(d, smax(np.abs(P[:, 1] - .885) - .05, np.linalg.norm(P[:, [0, 2]] / np.array([.185, .132]), axis=1) * .15 - .15, .02), .03)  # jacket hem
        if dish: y = np.clip((1.05 - P[:, 1]) / 1.0, 0, 1); d = smin(d, smax(np.linalg.norm(P[:, [0, 2]] / np.stack([.17 + .10 * y, .125 + .09 * y], 1), axis=1) * .15 - .15, np.maximum(.06 - P[:, 1], P[:, 1] - 1.1), .02), .04)
        return d + folds(P, ['foreL', 'foreR', 'shinL', 'shinR', 'thighL', 'thighR', 'armL', 'armR', 'spine'], .008 if not dish else .006)
    V, F, N = mesh(f, (-.62, .02 if dish else .2, -.30), (.62, 1.58, .25), .0125, tris); m.grp('uniform', TOR + ARMS + LEGS + ['neck']); m.add(V, F, mat, smooth=180, vn=N)
def boots(m, mat, tris, sole=Mat('polymer', '#2a2622', 0, 1.2, 0)):
    m.grp('boots', LEGS)
    for sd in 'LR':
        n = jv('foot' + sd); x = n[0]
        f = lambda P: smax(smin(smin(cap(P, n + (0, .15, .005), n + (0, .0, .008), .057, .052), cap(P, (x, .062, .045), (x, .046, -.105), .05, .046), .03), ell(P, (x, .045, -.125), (.052, .043, .062)), .025) + .0015 * np.sin(P[:, 1] * 150) * (P[:, 1] > .09), .012 - P[:, 1], .008)
        V, F, N = mesh(f, (x - .09, -.01, -.22), (x + .09, .32, .12), .0085, tris // 2); m.add(V, F, mat, smooth=180, vn=N); m.box((x, .012, -.03), (.095, .022, .27), sole, b=.008, d=1)
def hands(m, mat, tris, sleeve=None, bare=False):
    m.grp('hands', ARMS); c = .62 if bare else 1.0; tk = .86 if bare else 1.0
    for sd in 'LR':
        w = jv('hand' + sd); d = np.array(J['_h' + sd]); s = 1 if sd == 'R' else -1; fwd = np.array([0, 0, -1.]) - d * -d[2]; fwd /= np.linalg.norm(fwd); nrm = np.cross(d, fwd) * s
        # relaxed half-closed fist, reads well on a grip
        def f(P):
            r = smin(cap(P, w - d * .03, w + d * .012, .033 * tk, .031 * tk), rbox((P - (w + d * .05)) @ np.stack([d, fwd, nrm], 1), (0, 0, 0), (.046, .042 * tk, .0175 * tk), .014 * tk), .02)
            for i in range(4):
                o = fwd * (.032 - .0205 * i) * tk; k1 = w + d * (.088 - .004 * abs(i - 1.2)) + o; k2 = k1 + (d * .034 - nrm * .014 if bare else d * .022 - nrm * .026); k3 = k2 + (d * .020 - nrm * .018 if bare else -d * .024 - nrm * .012); r = smin(r, np.minimum(cap(P, w + d * .06 + o, k1, .0105), np.minimum(cap(P, k1, k2, .0102, .0095), cap(P, k2, k3, .0095, .0085))), .006)
            t0 = w + d * .02 + fwd * .035; t1 = t0 + d * .03 + fwd * .022 - nrm * .012; t2 = t1 + d * .026 - nrm * .018; return smin(r, np.minimum(cap(P, t0, t1, .0125), cap(P, t1, t2, .0115, .010)), .01)
        V, F, N = mesh(f, w + np.array([-.13, -.17, -.13]), w + np.array([.13, .06, .13]), .0048, tris // 2); m.add(V, F, mat, smooth=180, vn=N)
def head(m, tris, skin='#b98a66', beard=0, stash=False, brows='#2a1f18', hair=None, age=0, lod_eye=True, girl=False):
    c = np.array([0, 1.655, -.004])
    def f(P):
        if girl:  # softer brow, narrower jaw, smaller nose, fuller lips
            Q = P.copy(); Q[:, 0] = np.abs(Q[:, 0]); d = ell(Q, c + (0, .030, .012), (.0740, .096, .096)); d = smin(d, ell(Q, c + (0, -.040, -.033), (.0525, .066, .060)), .04); d = smin(d, cap(Q, c + (0, -.088, -.064), c + (.007, -.086, -.060), .0165), .032)
            d = smin(d, cap(Q, c + (.040, -.056, .0), c + (.016, -.086, -.052), .0165, .0145), .03); d = smin(d, ell(Q, c + (.040, -.012, -.060), (.0235, .018, .0225)), .026)
            d = smin(d, cap(Q, c + (.010, .029, -.0835), c + (.042, .028, -.069), .0085, .0075), .016); d = smax(d, -ell(Q, c + (.0315, .008, -.093), (.0205, .0135, .0145)), .010); d = smin(d, ell(Q, c + (.0315, .0075, -.0715), (.0158, .0114, .0148)), .0025)
            d = smin(d, cap(Q, c + (0, .012, -.088), c + (0, -.021, -.1025), .0062, .0080), .011); d = smin(d, ell(Q, c + (.0070, -.0255, -.0955), (.0068, .0058, .0085)), .006); d = smax(d, -ell(Q, c + (.0050, -.0315, -.101), (.0028, .0032, .004)), .0025)
            d = smin(d, ell(Q, c + (0, -.0505, -.0895), (.0205, .0062, .0092)), .006); d = smin(d, ell(Q, c + (0, -.0620, -.0880), (.0175, .0076, .0098)), .006); d = smax(d, -ell(Q, c + (0, -.0560, -.099), (.0215, .0012, .006)), .0025)
            d = smin(d, smax(ell(Q, c + (.0755, -.002, .012), (.009, .028, .017)), -ell(Q, c + (.0865, .0, .008), (.007, .018, .010)), .004), .006)
        else:
            Q = P.copy(); Q[:, 0] = np.abs(Q[:, 0]); d = ell(Q, c + (0, .028, .012), (.0765, .098, .098)); d = smin(d, ell(Q, c + (0, -.045, -.032), (.057, .070, .063)), .035); d = smin(d, cap(Q, c + (0, -.095, -.062), c + (.012, -.092, -.058), .020), .03)      # jaw, chin
            d = smin(d, cap(Q, c + (.046, -.062, -.002), c + (.02, -.094, -.05), .019, .017), .025); d = smin(d, ell(Q, c + (.043, -.012, -.062), (.024, .019, .022)), .022)                                                                             # jawline, cheekbone
            d = smin(d, cap(Q, c + (.008, .027, -.088), c + (.044, .025, -.071), .010, .009), .014); d = smax(d, -ell(Q, c + (.0315, .008, -.092), (.0195, .0125, .0145)), .010); d = smin(d, ell(Q, c + (.0315, .0075, -.0715), (.0158, .0118, .0148)), .0025)  # brow, socket, lids
            d = smin(d, cap(Q, c + (0, .016, -.092), c + (0, -.022, -.110), .0082, .0105), .010); d = smin(d, ell(Q, c + (.0095, -.027, -.100), (.0088, .0075, .010)), .006); d = smax(d, -ell(Q, c + (.0062, -.0345, -.107), (.0035, .004, .005)), .003)                  # nose
            d = smin(d, ell(Q, c + (0, -.0525, -.0905), (.0235, .0058, .0088)), .006); d = smin(d, ell(Q, c + (0, -.0635, -.089), (.0195, .0066, .009)), .006); d = smax(d, -ell(Q, c + (0, -.0578, -.099), (.024, .0014, .006)), .003)                                 # lips
            d = smin(d, smax(ell(Q, c + (.079, -.002, .012), (.010, .031, .019)), -ell(Q, c + (.090, .0, .008), (.008, .020, .011)), .004), .006)                                                                                                    # ears
        if age: d = d + .0011 * np.sin(P[:, 1] * 420 + n3(P * 40) * 2) * near(P, c + (0, .065, -.08), .045) * age + .0012 * n3(P * 90) * age
        if beard: b = np.clip((c[1] - .028 - P[:, 1]) / .02, 0, 1) * np.clip((-P[:, 2] + .015) / .03, 0, 1) * (1 - near(P, c + (0, -.058, -.1), .018) * .9); d = d - b * beard * (.010 + .004 * n3(P * 130))
        if stash: d = smin(d, cap(Q, c + (.003, -.0425, -.1045), c + (.030, -.053, -.088), .0074, .0044) + .0014 * n3(P * 300), .003)
        if hair: Q = P.copy(); Q[:, 0] = np.abs(Q[:, 0]); hd = ell(Q, c + (0, .034, .018), (.0825, .103, .103)) + .0016 * n3(P * 110); hd = smax(hd, -(P[:, 1] - c[1] - .055 + (P[:, 2] - c[2] + .035) * .9 - .03 * (np.abs(P[:, 0]) > .06)), .006); hd = smax(hd, -(P[:, 1] - c[1] + .035), .008); d = np.minimum(d, hd)
        return smin(d, cap(P, c + (0, -.06, .02), (0, 1.47, .018), .055, .060), .03)
    V, F, N = mesh(f, (-.12, 1.44, -.15), (.12, 1.80, .13), .0052 if m.lod == 0 else .008, tris); q = V - c; ax = np.abs(q[:, 0]); C = np.tile(hexc(skin), (len(V), 1)); mix = lambda col, w: C.__setitem__(slice(None), C * (1 - w[:, None]) + hexc(col) * w[:, None]); sm = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1)
    mix('#8c4f3f', .30 * near(V, c + (0, -.02, -.11), .022) + .22 * near(np.c_[ax, V[:, 1:]], c + (.045, -.02, -.07), .025)); mix('#7c4438', .75 * (near(V * [1, 2.6, 1], (c + (0, -.058, -.095)) * [1, 2.6, 1], .024) > .42)); mix('#6b4a38', .45 * near(np.c_[ax, V[:, 1:]] * [1, 1.5, 1], (c + (.0315, .006, -.085)) * [1, 1.5, 1], .018))
    st = np.clip((-.024 - q[:, 1]) / .02, 0, 1) * np.clip((-q[:, 2] + .01) / .04, 0, 1) * (1 - (near(V * [1, 2.4, 1], (c + (0, -.058, -.1)) * [1, 2.4, 1], .026) > .4)); girl or mix(brows, st * (.35 if not beard else .95)); girl and mix('#a0483f', .55 * (near(V * [1, 2.6, 1], (c + (0, -.058, -.095)) * [1, 2.6, 1], .022) > .45)); mix(brows, (.7 if girl else .92) * ((ax > .010) & (ax < .050) & (np.abs(q[:, 1] - (.0305 if girl else .0285) + (ax - .032) ** 2 * 5) < (.0034 if girl else .0052)) & (q[:, 2] < -.05)))
    if stash: mix(brows, .97 * ((ax < .034) & (q[:, 1] < -.0355 + 0 * ax) & (q[:, 1] > -.0505 - ax * .12) & (q[:, 2] < -.088 + ax * .35)))
    if hair: mix(hair, 1. * ((ell(np.c_[ax, V[:, 1:]], c + (0, .034, .018), (.0825, .103, .103)) < .0035) & (q[:, 1] > -.036) & (q[:, 1] - .05 > -(q[:, 2] + .035) * .9 - .012)))
    m.grp('head', ['neck', 'head', 'chest']); m.add(V, F, Mat('skin', skin, 0, 1.0, .1), smooth=180, vn=N, vc=C)
    if m.lod == 0 and lod_eye:
        for sx in both(m):
            with m.at(.0315, c[1] + .0075, c[2] - .0762):
                m.ball((0, 0, 0), .0126, Mat('flat', '#e9e3d9', 0, .3, 0), 16, d=0); m.cyl((-.0004, 0, -.0118), .0060, .0020, Mat('flat', '#3a2314', 0, .15, 0), 'z', 14, d=0, b=.0008); m.cyl((-.0004, 0, -.0126), .0028, .0016, Mat('flat', '#050403', 0, .1, 0), 'z', 10, d=0)
                m.ball((0, .0062, .0009), .0132, Mat('skin', skin, 0, 1, 0), 14, d=0); m.ball((0, -.0112, .0020), .0120, Mat('skin', skin, 0, 1, 0), 12, d=0)
def helmet(m, mat, kind, tris, part=1):
    c = np.array([0, 1.672, .006]); m.grp('helmet', ['head'], part)
    def f(P):
        o = ell(P, c, (.122, .128, .143)); i = ell(P, c, (.108, .114, .129)); ax = np.abs(P[:, 0]); z = P[:, 2]; y = P[:, 1] - c[1]
        cut = {'ach': y - (.022 - .055 * np.clip((z + .05) / .1, 0, 1) * 1.0 - .012 * np.clip((z - .06) / .06, 0, 1)), 'rir': y - (.012 - .034 * np.clip((z + .04) / .07, 0, 1) - .02 * (ax > .07))}[kind]
        if kind == 'rir': o = smin(o, smax(ell(P, c + (0, -.012, 0), (.142, .05, .165)), np.abs(y + .010) - .010, .006), .02)
        return smax(smax(o, -i, .003), -cut, .004)
    V, F, N = mesh(f, (-.16, 1.58, -.18), (.16, 1.83, .19), .0068, tris); m.add(V, F, mat, smooth=180, vn=N)
    B = Mat('polymer', '#3a372f', 0, 1.1, .3)
    if kind == 'ach':
        m.box((0, 1.728, -.128), (.034, .040, .014), B, r=(-24, 0, 0), b=.004, d=1); m.box((0, 1.742, .004), (.27 * .93, .008, .012), mat, b=.002, d=0)
        for sx in both(m): m.box((.121, 1.70, .02), (.007, .022, .085), B, b=.003, d=1)
        m.box((0, 1.70, .146), (.07, .03, .005), Mat('fabric', '#8a8468', 0, 1, 0), b=.001, d=0)
    else:
        with m.at(0, 1.735, -.119, -28, 0, 0): m.prism([(.021 * (1 if i % 2 == 0 else .42) * math.sin(math.pi * i / 5), .021 * (1 if i % 2 == 0 else .42) * math.cos(math.pi * i / 5)) for i in range(10)], .004, Mat('paint', '#efe9da', 0, .8, 0), axis='z', b=0, d=1)
    m.grp('strap', ['head'], part)
    for sx in both(m): m.tube([(.093, 1.655, -.02), (.078, 1.60, -.035), (.03, 1.548, -.062), (0, 1.543, -.066)], .0045, Mat('fabric', '#5b5540', 0, 1, 0), 5, d=0)
def goggles(m, part=3, up=False, lens='#1a120c'):
    m.grp('goggles', ['head'], part); y, z, r = (1.742, -.120, -32) if up else (1.662, -.097, 0); B = Mat('polymer', '#2d2b28', 0, 1, .2)
    with m.at(0, y, z, r, 0, 0):
        for sx in both(m): m.box((.034, 0, .006), (.066, .046, .026), B, r=(0, -20, 0), b=.010, seg=3, d=1); m.box((.034, 0, -.0055), (.056, .036, .008), Mat('flat', lens, .3, .22, 0), r=(0, -20, 0), b=.004, d=1)
    if not up: m.lathe([(.094, -.012), (.0955, .012)], Mat('fabric', '#4a4636', 0, 1, 0), (0, y, .006), seg=20, d=1)
def scarf(m, mat, part, tris, face=True):
    c = np.array([0, 1.52, .0])
    def f(P):
        d = smin(ell(P, (0, 1.515, -.004), (.108, .055, .105)), ell(P, (0, 1.485, -.03), (.13, .045, .105)), .03)
        if face: d = smin(d, smax(ell(P, (0, 1.60, -.02), (.0745, .085, .098)), P[:, 1] - 1.632 + np.clip(P[:, 2], 0, 1) * .25, .008), .02)
        d = smin(d, ell(P, (.02, 1.41, -.128), (.085, .085, .028)), .03); return d + .0065 * (1 - 2 * np.abs(n3(P * np.array([14, 34, 14]) + n3(P * 11)[:, None])))
    V, F, N = mesh(f, (-.2, 1.28, -.2), (.2, 1.72, .16), .0095, tris); m.grp('scarf', ['chest', 'neck', 'head'], part); m.add(V, F, mat, smooth=180, vn=N)
def vestmesh(m, mat, tris, y0, y1, th=.03, name='vest', wide=1.0):
    def f(P):
        d = smin(ell(P, (0, 1.30, .008), (.178, .205, .122)), ell(P, (0, 1.10, .0), (.158, .19, .112)), .06) - th; b = rbox(P, (0, (y0 + y1) / 2, 0), (.205 * wide, (y1 - y0) / 2, .2), .03); a = np.minimum(cap(P, jv('armL') + (-.02, .0, 0), jv('armL') + (-.12, -.08, 0), .085), cap(P, jv('armR') + (.02, .0, 0), jv('armR') + (.12, -.08, 0), .085)); return smax(smax(d, b, .012), -a, .012) + .0012 * n3(P * 30)
    V, F, N = mesh(f, (-.26, y0 - .03, -.2), (.26, y1 + .03, .2), .011, tris); m.grp(name, TOR); m.add(V, F, mat, smooth=180, vn=N)
def on(m, a, y, lift=.0, rx=.182, rz=.128):
    """Frame on the torso surface at angle a (0 = front, 90 = right)."""
    t = math.radians(a); return m.at(math.sin(t) * (rx + lift), y, -math.cos(t) * (rz + lift) + .006, 0, -a, 0)
def finish(m, extra=()):
    """Turns groups into skin weights and swaps in the skeleton."""
    o = m.o; gi = o['bone']; P = o['pos']; n = len(P); names = [k['n'] for k in m.nodes]; W = np.zeros((n, len(BONES))); part = np.zeros(n, np.uint8)
    for g, nm in enumerate(names):
        if nm not in m.groups: continue
        s = gi == g; bs, pt = m.groups[nm]; part[s] = pt; Q = P[s]
        if len(Q) == 0: continue
        for b in bs:
            a, e = np.array(J[b]), np.array(END[b]); d = cap(Q, a, e, 0)
            if b.startswith('arm'): d = np.maximum(d, .004) + np.clip((a[0] * .93 - Q[:, 0]) * np.sign(-a[0]) * -1, 0, 1) * 1.1; u = (e - a) / np.linalg.norm(e - a); t = (Q - a) @ u; d = d + np.clip(.055 - t, 0, .12) * .42  # the cap of the shoulder stays with the chest, so hanging arms leave no spikes
            if b in ('chest', 'spine', 'hips'): d = np.maximum(0, d - .085)
            if b.startswith(('thigh', 'shin')): d = np.maximum(0, d - .01)
            if nm == 'head': d = d + (np.clip(Q[:, 1] - 1.505, 0, 1) * 2.2 if b == 'chest' else np.clip(-Q[:, 2] - .035, 0, 1) * 1.6 * (Q[:, 1] > 1.525) if b == 'neck' else 0)  # a chin turns with the face, not with the shirt
            W[s, BONES.index(b)] = 1 / (d + .012) ** (5.5 if len(bs) > 1 else 1)
    idx = np.argsort(-W, 1)[:, :3]; w = np.take_along_axis(W, idx, 1); w = np.where(w < w[:, :1] * .04, 0, w); w /= w.sum(1, keepdims=True) + 1e-12; w8 = np.round(w * 255); w8[:, 0] += 255 - w8.sum(1)
    o['bi'] = np.concatenate([idx, part[:, None]], 1); o['wgt'] = np.concatenate([w8 / 255, np.zeros((n, 1))], 1)
    ap = {b: np.array(J[b]) for b in BONES}; m.nodes = [dict(n=b, p=-1 if PAR[b] is None else BONES.index(PAR[b]), t=[float(x) for x in (ap[b] - (ap[PAR[b]] if PAR[b] else 0))]) for b in BONES]; m.cols = []
OCP = Mat('camo_ucp', '#ffffff', 0, 1, .1, tint=1); RCAM = Mat('camo_rir', '#ffffff', 0, 1, .1, tint=1); COY = Mat('fabric', '#8a7552', 0, 1, .25); TANB = Mat('fabric', '#a58b63', 0, .95, .2)
for q in (OCP, RCAM): q.col = np.sqrt(np.array(LAY['camo_ucp' if q is OCP else 'camo_rir']['mean'])) * (np.array([1.36, 1.22, 1.08]) if q is OCP else 1.0)
def pouch(m, s=(.072, .125, .038), mat=COY, flap=True): m.box((0, 0, -s[2] / 2), s, mat, b=.008, seg=2); flap and (m.box((0, s[1] * .32, -s[2] / 2 - .003), (s[0] * 1.04, s[1] * .4, s[2] * 1.05), mat, b=.006, seg=2, d=1), m.box((0, s[1] * .1, -s[2] - .005), (.016, .02, .004), Mat('polymer', '#2e2a24', 0, 1, 0), b=.001, d=0))
def cvc(m, part=2):
    """Tank crew helmet: a round shell over ear cups, with a microphone on a wire."""
    c = np.array([0, 1.672, .008]); S = Mat('paint', '#5d5b40', 0, 1, .35); K = Mat('polymer', '#26251f', 0, 1, .2); L = Mat('fabric', '#6b6348', 0, 1, .2); m.grp('cvc', ['head'], part)
    def f(P):
        o = ell(P, c, (.112, .119, .132)); i = ell(P, c, (.100, .107, .120)); ax = np.abs(P[:, 0]); y = P[:, 1] - c[1]; cut = y - (.034 - .085 * np.clip((P[:, 2] + .03) / .07, 0, 1)); return smax(smax(o + .0016 * (np.abs(ax - .05) < .004), -i, .003), -cut, .004)
    V, F, N = mesh(f, (-.15, 1.56, -.17), (.15, 1.82, .18), .0068, T3(m, 900, 300, 110)); m.add(V, F, S, smooth=180, vn=N)
    for sx in both(m): m.cyl((.094, 1.648, .012), .043, .036, L, 'x', 16, d=1, b=.010); m.cyl((.114, 1.648, .012), .031, .010, K, 'x', 14, d=1, b=.003)
    m.tube([(.112, 1.630, -.006), (.108, 1.600, -.060), (.070, 1.592, -.105), (.026, 1.596, -.122)], .0032, K, 6, d=1); m.ball((.022, 1.596, -.124), .0105, K, 10, d=1, sc=(1.3, 1, .8)); m.box((0, 1.722, -.121), (.10, .010, .012), K, r=(-24, 0, 0), b=.002, d=0)
    m.grp('cvcstrap', ['head'], part)
    for sx in both(m): m.tube([(.088, 1.625, -.012), (.070, 1.580, -.038), (.03, 1.546, -.062), (0, 1.541, -.066)], .005, L, 5, d=0)
def tied(m, col, part=7):
    """Hair tied back into a regulation bun."""
    c = np.array([0, 1.655, -.004]); m.grp('tied', ['head'], part)
    def f(P):
        Q = P.copy(); Q[:, 0] = np.abs(Q[:, 0]); hd = ell(Q, c + (0, .036, .018), (.0835, .1035, .104)); hd = smax(hd, -(P[:, 1] - c[1] - .062 + (P[:, 2] - c[2] + .035) * .95 + .020 * np.clip((np.abs(P[:, 0]) - .035) / .025, 0, 1)), .006); hd = smax(hd, -(P[:, 1] - c[1] + .050), .008); hd = hd + .0012 * np.sin(P[:, 0] * 900 + P[:, 1] * 160)
        return smin(hd, ell(P, c + (0, .005, .128), (.040, .036, .030)) + .0022 * n3(P * 120), .012)
    V, F, N = mesh(f, (-.12, 1.58, -.12), (.12, 1.82, .19), .0062, T3(m, 900, 300, 100)); m.add(V, F, Mat('fabric', col, 0, .72, 0, uv=2), smooth=180, vn=N)
def us(m, girl=False):
    begin(m); uniform(m, OCP, T3(m, 3600, 1150, 300)); boots(m, Mat('fabric', '#9b8058', 0, .9, .3), T3(m, 700, 220, 70)); hands(m, Mat('fabric', '#6a5e44', 0, 1, .2), T3(m, 1500, 260, 60)); head(m, T3(m, 2400, 600, 130), '#c99a78' if girl else '#c49370', girl=girl, hair=None if girl else '#2b1e15'); girl or (helmet(m, OCP, 'ach', T3(m, 900, 300, 110)), goggles(m, 3)); vestmesh(m, OCP, T3(m, 1100, 380, 110), 1.03, 1.455)
    m.grp('gear', ['chest', 'spine']); 
    for a in (-26, 0, 26):
        with on(m, a, 1.125, .03): pouch(m, (.075, .13, .04), OCP)
    for a, s in ((58, (.08, .13, .06)), (-60, (.085, .15, .065)), (96, (.09, .11, .05)), (-98, (.09, .12, .06))):
        with on(m, a, 1.10, .024): pouch(m, s, OCP)
    with on(m, -34, 1.30, .032): m.box((0, .02, -.02), (.055, .115, .034), Mat('polymer', '#2f3028', 0, 1, .4), b=.006); m.tube([(.018, .075, -.02), (.022, .16, -.015), (.024, .235, .0)], .0032, Mat('polymer', '#1e1e1c', 0, 1, 0), 5, d=1)
    with on(m, 18, 1.33, .033): m.box((0, 0, -.004), (.12, .045, .008), OCP, b=.002, d=0); m.box((0, .0, -.009), (.05, .022, .003), Mat('fabric', '#6d6348', 0, 1, 0), b=0, d=0)
    m.box((0, 1.25, .152), (.24, .30, .022), OCP, b=.01, d=1)
    m.grp('belt', ['hips', 'spine'])
    for a, s in ((82, (.085, .15, .055)), (-84, (.09, .13, .06)), (140, (.11, .12, .06)), (-140, (.11, .12, .06))):
        with on(m, a, .955, .01, .172, .13): pouch(m, s, COY)
    m.lathe([(.160, .93), (.165, .935), (.165, .975), (.160, .98)], COY, seg=22, d=1)
    m.grp('knees', LEGS, 6)
    for sd in 'LR': k = jv('shin' + sd); m.ball((k[0], k[1] + .0, k[2] - .052), .052, Mat('polymer', '#6e6248', 0, 1, .5), 14, d=1, sc=(1.0, 1.35, .55))
    m.grp('pack', ['chest', 'spine'], 5); m.box((0, 1.24, .235), (.32, .42, .15), OCP, b=.035, seg=3); m.box((0, 1.17, .325), (.24, .22, .06), OCP, b=.02, seg=2, d=1); m.cyl((0, .985, .22), .062, .36, Mat('fabric', '#5f5a44', 0, 1, .1), 'x', 14, d=1)
    for sx in both(m): m.tube([(.105, 1.40, .16), (.115, 1.47, .05), (.11, 1.44, -.10), (.13, 1.30, -.15)], .013, COY, 6, d=0)
    cvc(m); scarf(m, Mat('fabric', '#a89a74', 0, 1, .2), 4, T3(m, 900, 300, 90)); girl and tied(m, '#4a2c1c', 1); m.bake(); finish(m)
def june(m): us(m, True)
def rir(m):
    begin(m); uniform(m, RCAM, T3(m, 3600, 1150, 300), 1.04); boots(m, Mat('fabric', '#3a2f26', 0, .8, .4), T3(m, 700, 220, 70)); hands(m, Mat('skin', '#a87550', 0, 1, .1), T3(m, 1500, 260, 60)); head(m, T3(m, 2400, 600, 130), '#a87550', beard=.0, stash=True, hair='#17110d'); helmet(m, Mat('paint', '#7a6a44', 0, 1.05, .6), 'rir', T3(m, 900, 300, 110)); goggles(m, 3, True)
    # beret with badge
    m.grp('beret', ['head'], 2); f = lambda P: smin(ell(P, (.018, 1.752, .008), (.118, .038, .125)), ell(P, (.075, 1.722, .0), (.052, .045, .085)), .03) + .002 * n3(P * 40); V, F, N = mesh(f, (-.14, 1.66, -.16), (.17, 1.81, .16), .008, T3(m, 700, 240, 70)); m.add(V, F, Mat('fabric', '#6d1616', 0, 1, .1), smooth=180, vn=N); m.lathe([(.0905, -.012), (.092, .012)], Mat('fabric', '#241414', 0, .8, 0), (0, 1.722, .008), seg=20, d=1); m.cyl((-.04, 1.752, -.104), .014, .005, Mat('steel', '#e0b040', 1, .5, 0), 'z', 10, r=(-14, 20, 0), d=1)
    scarf(m, Mat('burlap', '#a8493c', 0, 1, 0, uv=.35), 4, T3(m, 1100, 380, 100))
    # chest rig
    CN = Mat('fabric', '#6b5c3a', 0, 1, .3); m.grp('rig', ['chest', 'spine'])
    for a in (-42, -15, 15, 42):
        with on(m, a, 1.115, .004): pouch(m, (.066, .175, .045), CN)
    for a in (74, -74):
        with on(m, a, 1.09, .0): pouch(m, (.07, .11, .05), CN)
    for sx in both(m): m.tube([(.085, 1.20, -.137), (.10, 1.38, -.108), (.105, 1.495, .01), (.08, 1.40, .118), (.03, 1.2, .128)], .0125, CN, 6, d=1)
    m.lathe([(.186, 1.055), (.187, 1.085)], CN, seg=22, d=1)
    m.grp('belt', ['hips', 'spine']); m.lathe([(.160, .925), (.166, .93), (.166, .972), (.160, .977)], Mat('fabric', '#3a2c20', 0, .7, .4), seg=22, d=1); m.box((0, .95, -.138), (.055, .045, .012), Mat('steel', '#c9a44a', .9, .8, .2), b=.004, d=1)
    with on(m, 100, .93, .01, .172, .13): m.cyl((0, 0, -.04), .048, .17, Mat('paint', '#5a5a38', 0, 1, .7), 'y', 14, b=.012)
    with on(m, -110, .93, .01, .172, .13): pouch(m, (.15, .16, .07), CN)
    m.grp('knees', LEGS, 6)
    for sd in 'LR': k = jv('shin' + sd); m.ball((k[0], k[1], k[2] - .05), .05, Mat('polymer', '#4a4030', 0, 1, .5), 14, d=1, sc=(1.0, 1.3, .55))
    m.grp('pack', ['chest', 'spine'], 5); m.box((0, 1.24, .215), (.30, .36, .14), CN, b=.04, seg=3); m.cyl((0, 1.455, .2), .06, .40, Mat('fabric', '#7d3329', 0, 1, .1), 'x', 14, d=1)
    m.grp('epaul', ['chest'], 7)  # armour plate for Guard units
    m.box((0, 1.33, -.142), (.25, .24, .03), Mat('fabric', '#3a1414', 0, 1, .3), b=.012); m.box((0, 1.28, .145), (.27, .32, .03), Mat('fabric', '#3a1414', 0, 1, .3), b=.012); star(m, (0, 1.36, -.159), .05, Mat('paint', '#efe9da', 0, .8, 0))
    m.bake(); finish(m)
def kid(m):
    """Twelve. The sleeves were longer once, and will be again."""
    begin(m); uniform(m, RCAM, T3(m, 3400, 1100, 300), 1.06); boots(m, Mat('fabric', '#3a2f26', 0, .8, .4), T3(m, 700, 220, 70)); hands(m, Mat('skin', '#a87550', 0, 1, .1), T3(m, 1500, 260, 60)); head(m, T3(m, 2600, 650, 140), '#a87550', brows='#17110d', hair='#17110d', girl=True)
    m.grp('belt', ['hips', 'spine']); m.lathe([(.160, .925), (.166, .93), (.166, .972), (.160, .977)], Mat('fabric', '#3a2c20', 0, .7, .4), seg=22, d=1); m.box((0, .95, -.138), (.055, .045, .012), Mat('steel', '#c9a44a', .9, .8, .2), b=.004, d=1)
    m.bake(); finish(m)
def girl(m):
    """Nine and a half, in her best dress. The braids took an hour, and she'd like that to be known."""
    A = Mat('fabric', '#ffffff', 0, 1, 0, tint=1); HR = Mat('fabric', '#1b120d', 0, .7, .5); RB = Mat('fabric', '#e8d9b8', 0, .8, .05); begin(m); uniform(m, A, T3(m, 3000, 900, 260), 1.06, dish=True); boots(m, Mat('fabric', '#6a2420', 0, .6, .2), T3(m, 400, 140, 50)); hands(m, SKIN('#b07a54'), T3(m, 1200, 220, 50), bare=True); head(m, T3(m, 2200, 560, 120), '#b07a54', hair='#1b120d', girl=True)
    def f(P): d = ell(P, (0, 1.715, .022), (.106, .102, .116)); i = smin(ell(P, (0, 1.655, -.06), (.074, .098, .10)), ell(P, (0, 1.66, .012), (.090, .10, .104)), .01); return smax(d + .003 * n3(P * np.array([60, 9, 40])), -i, .006)
    V, F, N = mesh(f, (-.14, 1.54, -.14), (.14, 1.84, .16), .0105, T3(m, 900, 300, 90)); m.grp('hair', ['head'], 1); m.add(V, F, HR, smooth=180, vn=N)
    for sx in (-1, 1): m.ball((sx * .098, 1.655, .055), .030, RB, 10, d=2); [m.ball((sx * (.106 + .010 * math.sin(i * .8)), 1.625 - i * .036, .060 - .010 * i * .3), .024 - i * .0012, HR, 10 if i < 4 else 8, d=2 if i < 6 else 1, sc=(1, 1.1, .9)) for i in range(7)]; m.ball((sx * .108, 1.37, .046), .020, RB, 8, d=1)
    m.grp('sash', ['spine', 'hips']); m.lathe([(.150, 1.045), (.158, 1.05), (.158, 1.10), (.150, 1.105)], RB, seg=22, d=1); m.bake(); finish(m)
def star(m, c, r, mat, d=1): m.prism([(r * (1 if i % 2 == 0 else .40) * math.sin(math.pi * i / 5), r * (1 if i % 2 == 0 else .40) * math.cos(math.pi * i / 5)) for i in range(10)], .004, mat, c, axis='z', b=0, d=d)
def dress(m, mat, trim, medals=0, skin='#a87550', rucky=False):
    uniform(m, mat, T3(m, 4200, 1200, 300), .98); boots(m, Mat('fabric', '#15110e', 0, .35, .4), T3(m, 800, 220, 70)); hands(m, Mat('fabric', '#efe9dd', 0, .9, 0) if rucky else Mat('skin', skin, 0, 1, .1), T3(m, 1500, 260, 60))
    G = Mat('steel', '#e6b548', 1, .5, .1); m.grp('dress', ['chest', 'spine', 'hips'])
    for sx in both(m): m.box((.145, 1.507, .012), (.115, .016, .072), Mat('fabric', trim, 0, .9, 0), r=(0, 0, -14), b=.006, d=1); m.box((.17, 1.51, .012), (.05, .012, .06), G, r=(0, 0, -14), b=.004, d=1); m.prism([(.012, .0), (.075, -.115), (.042, -.128), (.0, -.05)], .008, Mat('fabric', trim, 0, 1, 0), (.004, 1.50, -.118), axis='z', r=(-6, 0, 0), b=.002, d=1)
    for i in range(5):
        with on(m, 0, 1.36 - i * .078, .004): m.cyl((0, 0, -.004), .010, .006, G, 'z', 10, d=0)
    if rucky:
        GF = Mat('fabric', '#d9a638', .5, .55, .3)
        for sx in both(m):
            with m.at(.183, 1.508, .012, 0, 0, -20):
                m.ball((.008, .004, 0), .052, G, 18, sc=(1.0, .26, 1.0), d=1); m.box((-.05, .002, 0), (.09, .012, .055), G, b=.005, d=1)
                for i in range(15): a = math.radians(-105 + i * 15); m.tube([(.008 + .050 * math.cos(a), .004, .050 * math.sin(a)), (.008 + .058 * math.cos(a), -.012, .058 * math.sin(a)), (.008 + .058 * math.cos(a), -.045, .058 * math.sin(a))], .0058, GF, 5, d=1)
    m.lathe([(.166, .975), (.172, .98), (.172, 1.025), (.166, 1.03)], Mat('fabric', '#1a1410', 0, .4, .4), seg=24, d=1); m.box((0, 1.002, -.135), (.06, .05, .014), G, b=.004, d=1); m.tube([(-.13, 1.02, -.09), (-.03, 1.2, -.137), (.10, 1.40, -.105), (.135, 1.47, -.03)], .012, Mat('fabric', '#1a1410', 0, .4, .3), 6, d=1)
    cols = ['#a11d1d', '#1d3f8a', '#d9b13a', '#f0ead8', '#1f6b35', '#5a2a7a']
    for i in range(medals):
        with on(m, -30 + (i % 5) * 7.0 - 8, 1.385 - (i // 5) * .042, .006): m.box((0, 0, -.003), (.022, .012, .004), Mat('fabric', cols[(i * 7) % 6], 0, 1, 0), b=0, d=0); (i % 3 == 0 or rucky) and m.cyl((0, -.022, -.004), .010, .004, G, 'z', 10, d=0)
def officer(m):
    begin(m); dress(m, Mat('fabric', '#6e6440', 0, 1, .1, tint=1), '#8a1a1a', 14); head(m, T3(m, 2600, 640, 130), '#a87550', stash=True, hair='#1d1713', age=.6)
    m.grp('cap', ['head'], 1); C = Mat('fabric', '#5d5434', 0, 1, .1); m.lathe([(.0, .062), (.10, .062), (.140, .052), (.142, .044), (.096, .004), (.094, -.018), (.090, -.018)][::-1], C, (0, 1.735, .008), seg=26, r=(-7, 0, 0)); m.lathe([(.0955, -.018), (.0965, .006)], Mat('fabric', '#8a1a1a', 0, 1, 0), (0, 1.735, .008), seg=26, r=(-7, 0, 0), d=1); m.prism([(-.082, -.02), (-.05, -.13 + .02), (0, -.132), (.05, -.11), (.082, -.02)], .006, Mat('polymer', '#0e0d0c', 0, .3, .2), (0, 1.713, .0), axis='y', r=(-20, 0, 0), b=.002, d=1); star(m, (0, 1.778, -.112), .02, Mat('steel', '#e6b548', 1, .5, 0))
    m.grp('beret', ['head'], 2); f = lambda P: smin(ell(P, (.018, 1.752, .008), (.118, .038, .125)), ell(P, (.075, 1.722, .0), (.052, .045, .085)), .03) + .002 * n3(P * 40); V, F, N = mesh(f, (-.14, 1.66, -.16), (.17, 1.81, .16), .008, T3(m, 700, 240, 70)); m.add(V, F, Mat('fabric', '#1b1a1a', 0, 1, .1), smooth=180, vn=N); m.cyl((-.04, 1.752, -.104), .014, .005, Mat('steel', '#e0b040', 1, .5, 0), 'z', 10, r=(-14, 20, 0), d=1)
    goggles(m, 3, False, '#0a0a0c'); m.bake(); finish(m)
def rucky(m):
    begin(m); dress(m, Mat('fabric', '#f1ead9', 0, .9, 0), '#8a0f0f', 28, '#b0805c', True); head(m, T3(m, 3400, 800, 160), '#b0805c', stash=True, beard=.0, hair='#17110e', age=1.0); G = Mat('steel', '#f0bd45', 1, .42, .1); RV = Mat('fabric', '#8a0f14', 0, .8, 0)
    # crown
    m.grp('crown', ['head']); 
    with m.at(0, 1.752, .010, -6, 0, 0):
        m.lathe([(.090, -.014), (.097, -.014), (.099, -.006), (.096, .004), (.097, .022), (.092, .024), (.089, .0)], G, seg=32); m.lathe([(0, .078), (.05, .070), (.084, .035), (.088, .0)][::-1], RV, seg=24)
        for i in range(8):
            a = 45 * i
            with m.at(0, 0, 0, 0, a, 0): m.prism([(-.026, .018), (.026, .018), (.007, .052), (0, .068), (-.007, .052)], .006, G, (0, 0, -.0955), axis='z', b=.001, d=1); m.ball((0, .072, -.0955), .0072, G, 10, d=1); m.ball((0, .004, -.0985), .0075, Mat('flat', ['#b0101c', '#1450b0'][i % 2], .2, .15, 0), 10, d=0); m.tube([(0, .02, -.094), (0, .068, -.082), (0, .098, -.045), (0, .102, 0)], .0048, G, 6, d=1)
        m.ball((0, .112, 0), .014, G, 12, d=1); m.box((0, .138, 0), (.008, .034, .006), G, b=.001, d=1); m.box((0, .142, 0), (.026, .008, .006), G, b=.001, d=1)
    # cloak with fur collar
    m.grp('cloak', ['chest', 'spine', 'hips', 'shinL', 'shinR']);
    def f(P):
        y = np.clip((1.46 - P[:, 1]) / 1.30, 0, 1); a = np.arctan2(P[:, 0], P[:, 2]); rx = .235 + .13 * y; rz = .165 + .20 * y; pl = .012 * np.cos(a * 13 + y * 1.5) * y; d = np.linalg.norm(P[:, [0, 2]] / np.stack([rx, rz], 1), axis=1) * .2 - .2 - pl; sh = np.abs(d) - .009; d2 = smax(sh, np.maximum(P[:, 1] - 1.47, .15 - P[:, 1]), .01); return smax(d2, -(P[:, 2] + .02 - .06 * y) + np.abs(P[:, 0]) * -.12, .012)
    V, F, N = mesh(f, (-.42, .1, -.2), (.42, 1.52, .45), .013, T3(m, 3200, 900, 220)); yy = V[:, 1]; vc = np.where((yy < .23)[:, None], hexc('#efe8d8'), hexc('#7d0d12')); m.add(V, F, RV, smooth=180, vn=N, vc=vc)
    ring = [(-.085, 1.345, -.150), (-.120, 1.43, -.115), (-.142, 1.495, -.02), (-.110, 1.535, .075), (0, 1.55, .115), (.110, 1.535, .075), (.142, 1.495, -.02), (.120, 1.43, -.115), (.085, 1.345, -.150)]
    f = lambda P: np.minimum.reduce([cap(P, a, b, .040, .040) for a, b in zip(ring, ring[1:])]) + .007 * n3(P * 60) + .004 * n3(P * 130); V, F, N = mesh(f, (-.24, 1.28, -.22), (.24, 1.62, .19), .008, T3(m, 2200, 600, 120)); m.grp('collar', ['chest']); sp = n3(V * 26) > .55; m.add(V, F, Mat('fabric', '#efe8d8', 0, 1.1, 0), smooth=180, vn=N, vc=np.where(sp[:, None], hexc('#1c1816'), hexc('#efe8d8')))
    m.bake(); finish(m)
def shirt(m):
    """He looks a lot like him. People say so."""
    begin(m); uniform(m, Mat('fabric', '#ece6d8', 0, 1, 0), T3(m, 4000, 1200, 300), 1.0); boots(m, Mat('fabric', '#3a2c22', 0, .7, .3), T3(m, 700, 220, 70)); hands(m, Mat('skin', '#b0805c', 0, 1, .1), T3(m, 1500, 260, 60)); head(m, T3(m, 3400, 800, 160), '#b0805c', stash=True, beard=.0, hair='#17110e', age=1.0); BR = Mat('fabric', '#4a2a22', 0, .8, .1); G = Mat('steel', '#c9a24a', 1, .5, .2)
    m.grp('belt', ['chest', 'spine', 'hips'])
    for sx in both(m): m.tube([(.085, .985, -.135), (.088, 1.16, -.150), (.092, 1.34, -.132), (.098, 1.46, -.070), (.090, 1.485, .010), (.070, 1.40, .105), (.040, 1.18, .125), (.030, .99, .130)], .0085, BR, 6, d=1); m.box((.086, 1.075, -.150), (.026, .022, .008), G, b=.002, d=0)
    m.lathe([(.158, .955), (.164, .96), (.164, .995), (.158, 1.0)], Mat('fabric', '#2a211b', 0, .6, .3), seg=22, d=1); m.bake(); finish(m)
def civ(m):
    begin(m); uniform(m, Mat('fabric', '#ffffff', 0, 1, 0, tint=1), T3(m, 3000, 900, 260), 1.05, dish=True); boots(m, Mat('fabric', '#4a382a', 0, .8, .2), T3(m, 400, 140, 50)); hands(m, Mat('skin', '#a87550', 0, 1, .1), T3(m, 1200, 220, 50), bare=True); head(m, T3(m, 2200, 560, 120), '#a87550', hair='#1d1713', stash=True)
    # head cloth
    def f(P): d = ell(P, (0, 1.70, .012), (.098, .098, .112)); d = smin(d, smax(cap(P, (0, 1.64, .05), (0, 1.42, .07), .10, .15), -(P[:, 2] - .0), .02), .03); i = ell(P, (0, 1.69, .01), (.088, .092, .10)); return smax(d + .004 * n3(P * np.array([24, 9, 24])), -i, .004)
    V, F, N = mesh(f, (-.2, 1.30, -.14), (.2, 1.82, .24), .0105, T3(m, 900, 300, 90)); m.grp('cloth', ['head', 'chest', 'neck'], 1); m.add(V, F, Mat('burlap', '#f3efe6', 0, 1, 0, uv=.35), smooth=180, vn=N); m.lathe([(.098, -.008), (.104, 0), (.098, .008)], Mat('fabric', '#191614', 0, 1, 0), (0, 1.742, .010), seg=22, r=(-8, 0, 0), d=1)
    m.bake(); finish(m)
def split(m, V, F, N, f, mats, planes=()):
    """Dresses one body in several materials; `f` maps face centres to an index. Vertices on a seam are moved onto its plane, so hems are straight."""
    F = np.asarray(F); V = np.array(V); c = V[F].mean(1); k = f(c)
    for pt, nr, who in planes:
        lo, hi = np.full(len(V), 99), np.full(len(V), -1); np.minimum.at(lo, F.ravel(), np.repeat(k, 3)); np.maximum.at(hi, F.ravel(), np.repeat(k, 3)); s = (lo != hi) & who(V); t = (V - pt) @ nr; V[s] -= np.clip(t[s], -.028, .028)[:, None] * nr
    for i, q in enumerate(mats):
        s = F[k == i]
        if len(s): u, inv = np.unique(s, return_inverse=True); m.add(V[u], inv.reshape(s.shape), q, smooth=180, vn=N[u])
WHT = Mat('paint', '#e8e4da', 0, .6, .2)
SKIN = lambda c='#c49370': Mat('skin', c, 0, 1, .1)
def western(m, shirt, legs, skin, hair, sleeve=True, long=False, beard=0, girl=False):
    begin(m); uniform_split(m, shirt, legs, SKIN(skin), T3(m, 3200, 950, 260), sleeve); boots(m, Mat('fabric', '#3a3430', 0, .8, .2), T3(m, 400, 140, 50)); hands(m, SKIN(skin), T3(m, 1200, 220, 50), bare=True); head(m, T3(m, 2200, 560, 120), skin, hair=hair, beard=beard, girl=girl)
    if long:
        def f(P): d = ell(P, (0, 1.70, .02), (.098, .10, .112)); d = smin(d, cap(P, (0, 1.68, .075), (0, 1.40, .085), .072, .062), .03); i = smin(ell(P, (0, 1.665, -.035), (.079, .115, .10)), cap(P, (0, 1.62, -.02), (0, 1.40, .0), .065, .085), .02); return smax(d + .003 * n3(P * np.array([40, 6, 40])), -i, .006)
        V, F, N = mesh(f, (-.2, 1.28, -.14), (.2, 1.84, .2), .0105, T3(m, 700, 240, 70)); m.grp('hairl', ['head', 'neck'], 1); m.add(V, F, Mat('fabric', hair, 0, .8, 0, uv=2), smooth=180, vn=N)
    m.bake(); finish(m)
def uniform_split(m, shirt, legs, skin, tris, sleeve):
    q = []; o = m.add; m.add = lambda V, F, mat, smooth=180, vn=None: q.append((np.asarray(V), F, np.asarray(vn))); uniform(m, shirt, tris, 1.0); m.add = o; V, F, N = q[0]
    el, wr = np.array(J['foreL']), np.array(J['handL']); d = (wr - el) / np.linalg.norm(wr - el); L = np.linalg.norm(wr - el); cut = .10 * L; flip = np.array([-1., 1., 1.]); sg = np.sign(el[0])
    al = lambda c: np.maximum((c - el) @ d * (np.sign(c[:, 0]) == sg), (c - el * flip) @ (d * flip) * (np.sign(c[:, 0]) == -sg)); arm = lambda c: (np.abs(c[:, 0]) > .20) & (c[:, 1] > .7)
    def f(c): return np.where(arm(c) & (al(c) > cut) & (not sleeve), 2, np.where(arm(c), 0, np.where(c[:, 1] < .93, 1, 0)))
    split(m, V, F, N, f, [shirt, legs, skin], [((0, .93, 0), np.array([0, 1., 0]), lambda v: ~arm(v))] + ([] if sleeve else [(el + d * cut, d, lambda v: arm(v) & (np.sign(v[:, 0]) == sg)), ((el + d * cut) * flip, d * flip, lambda v: arm(v) & (np.sign(v[:, 0]) == -sg))]))
    m.grp('trim', ['hips', 'spine']); m.lathe([(.158, .915), (.163, .92), (.163, .945), (.158, .95)], Mat('fabric', '#2c2119', 0, .7, .3), seg=22, d=1); m.box((0, .932, -.135), (.045, .034, .010), Mat('steel', '#b9b2a4', .9, .6, .2), b=.003, d=1)
    m.grp('collar', ['neck', 'chest']); 
    for sx in both(m): m.tube([(.012, 1.472, -.098), (.048, 1.498, -.070), (.069, 1.520, -.010), (.050, 1.532, .058), (0, 1.536, .078)], .0105, shirt, 6, d=1)
def man_w(m): western(m, Mat('fabric', '#ffffff', 0, 1, 0, tint=1), Mat('fabric', '#39455a', 0, 1, .2), '#8a5a3e', '#17120f', False)
def woman_w(m): western(m, Mat('fabric', '#ffffff', 0, 1, 0, tint=1), Mat('fabric', '#4a5a7a', 0, 1, .2), '#c79a78', '#3a241a', False, True, girl=True)
def woman(m):
    A = Mat('fabric', '#ffffff', 0, 1, 0, tint=1); begin(m); uniform(m, A, T3(m, 3000, 900, 260), 1.12, dish=True); boots(m, Mat('fabric', '#2a2422', 0, .8, .2), T3(m, 300, 120, 40)); hands(m, SKIN('#b98560'), T3(m, 1200, 220, 50), bare=True); head(m, T3(m, 2200, 560, 120), '#b98560', hair='#1d1713', girl=True)
    def f(P): d = ell(P, (0, 1.695, .016), (.100, .106, .116)); d = smin(d, cap(P, (0, 1.62, .02), (0, 1.46, .02), .098, .145), .04); d = smin(d, smax(ell(P, (0, 1.40, .004), (.198, .16, .142)), 1.25 - P[:, 1], .02), .05); i = smin(ell(P, (0, 1.665, -.05), (.066, .094, .10)), ell(P, (0, 1.68, .01), (.086, .09, .10)), .01); return smax(d + .005 * n3(P * np.array([22, 9, 22])), -i, .005)
    V, F, N = mesh(f, (-.26, 1.22, -.2), (.26, 1.84, .24), .0115, T3(m, 1200, 400, 110)); m.grp('cloth', ['head', 'chest', 'neck'], 1); m.add(V, F, Mat('fabric', '#d9d2c6', 0, 1, 0, uv=.6), smooth=180, vn=N); m.bake(); finish(m)
def fireman(m):
    T = Mat('fabric', '#a08556', 0, 1, .2); Y = Mat('paint', '#d8e04a', 0, .6, 0); S = Mat('paint', '#c9ced2', .3, .4, 0); begin(m); uniform(m, T, T3(m, 3400, 1000, 280), 1.16); boots(m, Mat('polymer', '#211f1d', 0, .8, .3), T3(m, 600, 200, 60)); hands(m, Mat('fabric', '#5a4a34', 0, 1, .2), T3(m, 1200, 220, 50)); head(m, T3(m, 2400, 600, 130), '#c49370', hair='#4a3624', stash=True)
    m.grp('bands', ['hips', 'spine', 'chest'])
    for y, a, b in ((1.00, .186, .139), (1.27, .196, .140)):
        for w, q in ((.030, Y), (.012, S)): m.poly([(math.sin(t) * a * (1 + .02 * (q is S)), y + h, -math.cos(t) * b * (1 + .03 * (q is S)) + .008) for t in np.linspace(0, 6.283, 25)[:-1] for h in (-w, w)], [(2 * i, 2 * i + 1, (2 * i + 3) % 48, (2 * i + 2) % 48) for i in range(24)], q)
    m.grp('helm', ['head'], 1); K = Mat('paint', '#b01f1c', 0, .5, .4); m.lathe([(0, .125), (.06, .118), (.105, .075), (.122, .01), (.168, -.008), (.172, -.016), (.118, -.012), (.110, .0)], K, (0, 1.735, .012), seg=26, r=(-6, 0, 0)); m.box((0, 1.79, -.118), (.075, .085, .012), WHT, r=(-22, 0, 0), b=.004, d=1); [m.box((0, 1.85 - abs(z) * .25, .01 + z), (.012, .03, .06), K, b=.003, d=1) for z in (-.08, -.03, .03, .08)]; m.bake(); finish(m)
def tuff(m):
    """Advisor from Tufflandia. Everything they own is the same gray."""
    G = Mat('fabric', '#3a4144', 0, .7, 0); D = Mat('polymer', '#252c2e', .1, .5, .1); E = Mat('flat', '#8fd8e8', 0, .3, 0, emis=1); begin(m); uniform(m, G, T3(m, 3600, 1100, 300), .98); boots(m, D, T3(m, 700, 220, 70)); hands(m, D, T3(m, 1400, 260, 60)); m.grp('helm', ['head', 'neck'], 1)
    def f(P): d = ell(P, (0, 1.67, -.012), (.108, .138, .126)); d = smin(d, rbox(P, (0, 1.60, -.05), (.06, .055, .075), .03), .04); return smin(d, cap(P, (0, 1.56, .02), (0, 1.48, .02), .07, .082), .03)
    V, F, N = mesh(f, (-.16, 1.4, -.2), (.16, 1.86, .18), .009, T3(m, 1500, 420, 110)); split(m, V, F, N, lambda c: ((np.abs(c[:, 1] - 1.675) < .022 + .03 * np.clip(.07 - np.abs(c[:, 0]), 0, 1)) & (c[:, 2] < -.06)).astype(int), [D, Mat('flat', '#0c1114', .9, .05, 0)]); m.box((.085, 1.74, -.05), (.012, .03, .06), E, b=.003, d=1); vestmesh(m, D, T3(m, 1100, 380, 110), 1.03, 1.46)
    m.grp('gear', ['chest', 'spine']); m.box((0, 1.27, -.165), (.13, .07, .02), D, b=.008, seg=2); m.box((0, 1.27, -.177), (.09, .008, .004), E, b=0, d=1); m.box((0, 1.24, .20), (.27, .36, .10), D, b=.04, seg=3); [m.box((x, 1.24, .252), (.012, .24, .006), E, b=0, d=1) for x in (-.07, .07)]
    m.grp('exo', LEGS + ARMS, 5)
    for sd in 'LR':
        s = -1 if J['thigh' + sd][0] < 0 else 1; h, k, n = jv('thigh' + sd), jv('shin' + sd), jv('foot' + sd); m.tube([(h[0] + s * .115, h[1] - .02, h[2]), (k[0] + s * .09, k[1], k[2]), (n[0] + s * .08, n[1] + .05, n[2])], .013, D, 7, d=1); [m.cyl((p[0] + s * o, p[1], p[2]), .036, .03, D, 'x', 14, d=1) for p, o in ((h, .11), (k, .09), (n + (0, .06, 0), .08))]
    m.bake(); finish(m)
def satchel(m, mat, badge=None, part=5):
    """A mailbag on a strap that crosses the chest."""
    m.grp('satchel', ['hips', 'spine', 'chest'], part); D = Mat('fabric', '#3a2a1c', 0, .7, .4)
    with m.at(.232, .930, .02, 0, 90, -5):
        m.box((0, 0, 0), (.30, .25, .095), mat, b=.028, seg=3); m.box((0, .042, .050), (.306, .165, .016), mat, b=.010, seg=2); [m.box((x, -.030, .061), (.022, .060, .006), D, b=.002, d=0) for x in (-.085, .085)]; badge and m.box((0, .045, .0595), (.105, .068, .004), badge, b=.002, d=1)
        m.box((.02, .128, -.005), (.21, .022, .055), Mat('flat', '#e8e0cc', 0, 1, 0), r=(0, 0, 4), b=.002, d=1); m.box((-.03, .134, .012), (.17, .026, .012), Mat('flat', '#d8ccb0', 0, 1, 0), r=(0, 0, -6), b=.001, d=1)
    m.tube([(.236, 1.055, -.075), (.170, 1.180, -.130), (.055, 1.330, -.150), (-.070, 1.460, -.105), (-.105, 1.512, .005), (-.050, 1.425, .125), (.085, 1.240, .152), (.200, 1.100, .115), (.238, 1.055, .075)], .0145, D, 6, d=1)
def patrol(m, mat, part=1):
    m.grp('patrol', ['head'], part)
    with m.at(0, 1.722, .008, -6, 0, 0): m.lathe([(0, .074), (.070, .074), (.098, .066), (.101, .058), (.101, -.012), (.097, -.014)][::-1], mat, (0, 0, 0), seg=26); m.lathe([(.1015, -.012), (.1035, -.010), (.1035, .016), (.1015, .018)], mat, (0, 0, 0), seg=26, d=0); m.prism([(-.082, -.050), (-.074, -.105), (-.040, -.138), (0, -.146), (.040, -.138), (.074, -.105), (.082, -.050)], .007, mat, (0, -.010, 0), axis='y', r=(9, 0, 0), b=.002)
def banks(m):
    """The mail clerk: patrol cap, dark hair, and a bag instead of a pack. Vest and pouches come with the knee pads."""
    S = '#8d5c3e'; begin(m); uniform(m, OCP, T3(m, 3600, 1150, 300), .96); boots(m, Mat('fabric', '#9b8058', 0, .9, .3), T3(m, 700, 220, 70)); hands(m, Mat('skin', S, 0, 1, .05), T3(m, 1500, 260, 60), bare=True); head(m, T3(m, 2600, 640, 130), S, girl=True, brows='#1c130e'); tied(m, '#1a120d', 0); patrol(m, OCP, 1)
    m.grp('tabs', ['chest', 'spine'])
    for x, w in ((-.075, .095), (.075, .095)): m.box((x, 1.375, -.1290), (w, .022, .006), Mat('fabric', '#6d6348', 0, 1, 0), r=(-7, -x * 130, 0), b=.001, d=0)
    vestmesh(m, OCP, T3(m, 1100, 380, 110), 1.03, 1.46); m.groups['vest'] = (TOR, 6); m.ghosts = getattr(m, 'ghosts', set()) | {'vest'}; m.grp('gear', ['chest', 'spine'], 6)
    for a in (-26, 0, 26):
        with on(m, a, 1.125, .03): pouch(m, (.075, .13, .04), OCP)
    with on(m, -34, 1.30, .032): m.box((0, .02, -.02), (.055, .115, .034), Mat('polymer', '#2f3028', 0, 1, .4), b=.006); m.tube([(.018, .075, -.02), (.022, .16, -.015), (.024, .235, .0)], .0032, Mat('polymer', '#1e1e1c', 0, 1, 0), 5, d=1)
    m.grp('knees', LEGS, 6)
    for sd in 'LR': k = jv('shin' + sd); m.ball((k[0], k[1], k[2] - .052), .052, Mat('polymer', '#6e6248', 0, 1, .5), 14, d=1, sc=(1.0, 1.35, .55))
    m.grp('belt', ['hips', 'spine']); m.lathe([(.160, .93), (.165, .935), (.165, .975), (.160, .98)], COY, seg=22, d=1); satchel(m, Mat('fabric', '#4e5a4a', 0, 1, .2), Mat('flat', '#dfe6ea', 0, 1, 0)); scarf(m, Mat('fabric', '#a89a74', 0, 1, .2), 4, T3(m, 900, 300, 90)); m.bake(); finish(m)
def mailman(m):
    """Ririqian Field Post. The cap is older than the war, and so is the mustache."""
    S = '#a06f4c'; RD = Mat('fabric', '#7d1f1a', 0, .95, .2); G = Mat('steel', '#e0b040', 1, .5, .1); begin(m); uniform(m, RCAM, T3(m, 3600, 1150, 300), 1.03); boots(m, Mat('fabric', '#3a2f26', 0, .9, .7), T3(m, 700, 220, 70)); hands(m, Mat('skin', S, 0, 1, .1), T3(m, 1500, 260, 60), bare=True); head(m, T3(m, 2800, 680, 130), S, stash=True, hair='#8d877e', brows='#7a746b', age=1.0)
    m.grp('cap', ['head'], 1); m.lathe([(.0, .066), (.10, .066), (.134, .056), (.137, .047), (.096, .006), (.094, -.018), (.090, -.018)][::-1], RD, (0, 1.735, .008), seg=26, r=(-7, 0, 0)); m.lathe([(.0955, -.018), (.0965, .006)], Mat('fabric', '#2a1712', 0, .8, 0), (0, 1.735, .008), seg=26, r=(-7, 0, 0), d=1); m.prism([(-.082, -.02), (-.05, -.11), (0, -.132), (.05, -.11), (.082, -.02)], .006, Mat('polymer', '#17110d', 0, .35, .1), (0, 1.716, .0), axis='y', r=(14, 0, 0), b=.002, d=1)
    with m.at(0, 1.772, -.1235, -38, 0, 0): m.box((0, 0, 0), (.054, .036, .008), G, b=.002, d=1); m.tube([(-.023, .015, -.004), (0, -.003, -.005), (.023, .015, -.004)], .0016, Mat('flat', '#5a1210', 0, 1, 0), 4, d=1)
    m.grp('coat', ['chest', 'spine'])
    for sx in both(m): m.box((.085, 1.352, -.1235), (.095, .085, .010), RCAM, r=(-8, -15, 0), b=.004, d=1)
    m.box((-.150, 1.300, .010), (.012, .001, .001), RD, b=0, d=0); m.grp('band', ['armL']); a, e = jv('armL'), jv('foreL'); c = a + (e - a) * .5; d = (e - a) / np.linalg.norm(e - a); m.tube([tuple(c - d * .035), tuple(c + d * .035)], .073, RD, 16, d=1)
    m.grp('belt', ['hips', 'spine']); m.lathe([(.160, .925), (.166, .93), (.166, .972), (.160, .977)], Mat('fabric', '#3a2c20', 0, .7, .4), seg=22, d=1); m.box((0, .95, -.138), (.055, .045, .012), G, b=.004, d=1)
    satchel(m, Mat('fabric', '#8a5a34', 0, .75, .7), G); scarf(m, Mat('burlap', '#8f8570', 0, 1, 0, uv=.35), 4, T3(m, 1100, 380, 100), False); m.bake(); finish(m)
def specs(m, w=.022, col='#c9a04a', z=-.1035):
    """Spectacles, for people who read small numbers."""
    m.grp('specs', ['head']); R = Mat('steel', col, 1, .4, .05); y = 1.6615
    for sx in both(m):
        m.tube([(.0325 + math.cos(t) * w, y + math.sin(t) * w * .86, z + .006 * abs(math.cos(t))) for t in np.linspace(0, 6.283, 17)], .0017, R, 5, d=1); m.tube([(.0325 + w, y + .003, z + .006), (.079, y + .006, -.045), (.082, y + .002, .012)], .0016, R, 4, d=1)
    m.tube([(-.0105, y + .004, z), (0, y + .008, z - .004), (.0105, y + .004, z)], .0017, R, 5, d=1)
def assayer(m):
    """Mr. Wazzan: a white thobe, a gray beard, and thirty-one years of Thursdays."""
    S = '#a4744f'; begin(m); uniform(m, Mat('fabric', '#f3efe4', 0, 1, 0, tint=1), T3(m, 3200, 950, 260), 1.05, dish=True); boots(m, Mat('fabric', '#4a3020', 0, .7, .3), T3(m, 400, 140, 50)); hands(m, Mat('skin', S, 0, 1, .1), T3(m, 1500, 260, 60), bare=True); head(m, T3(m, 3200, 760, 150), S, beard=.85, stash=True, hair='#cfcac0', brows='#c4beb2', age=1.6); specs(m)
    def f(P): d = ell(P, (0, 1.70, .012), (.098, .098, .112)); d = smin(d, smax(cap(P, (0, 1.64, .05), (0, 1.42, .07), .10, .15), -(P[:, 2] - .0), .02), .03); i = ell(P, (0, 1.69, .01), (.088, .092, .10)); return smax(d + .004 * n3(P * np.array([24, 9, 24])), -i, .004)
    V, F, N = mesh(f, (-.2, 1.30, -.14), (.2, 1.82, .24), .0105, T3(m, 1100, 340, 100)); m.grp('cloth', ['head', 'chest', 'neck'], 1); m.add(V, F, Mat('burlap', '#f6f3ea', 0, 1, 0, uv=.35), smooth=180, vn=N); m.lathe([(.098, -.008), (.104, 0), (.098, .008)], Mat('fabric', '#191614', 0, 1, 0), (0, 1.742, .010), seg=22, r=(-8, 0, 0), d=1); m.lathe([(.099, -.008), (.105, 0), (.099, .008)], Mat('fabric', '#191614', 0, 1, 0), (0, 1.757, .013), seg=22, r=(-8, 0, 0), d=1)
    m.grp('pen', ['chest']); [m.cyl((x, 1.352, -.134), .0036, .075, Mat('steel', c, 1, .4, 0), 'y', 8, r=(-7, 0, 0), d=1) for x, c in ((.070, '#d8b04a'), (.082, '#b9bcc0'))]; m.bake(); finish(m)
def clerk(m):
    """Qilo: a green eyeshade, a red tie, and two pencils."""
    S = '#b88a63'; SH = Mat('fabric', '#ffffff', 0, 1, 0, tint=1); RD = Mat('fabric', '#8a1c1c', 0, .7, 0); BK = Mat('fabric', '#1d1b1a', 0, .8, 0); begin(m); uniform_split(m, SH, Mat('fabric', '#4d4636', 0, 1, .1), SKIN(S), T3(m, 3200, 950, 260), True); boots(m, Mat('fabric', '#241d18', 0, .6, .2), T3(m, 400, 140, 50)); hands(m, SKIN(S), T3(m, 1500, 260, 60), bare=True); head(m, T3(m, 3000, 720, 140), S, hair='#2a1d13', brows='#2a1d13', age=.4); specs(m, .0235, '#2a2623')
    m.grp('shade', ['head'], 1); m.lathe([(.0985, -.014), (.1015, -.012), (.1015, .012), (.0985, .014)], BK, (0, 1.735, .012), seg=26, r=(-6, 0, 0)); m.prism([(-.088, -.045), (-.080, -.112), (-.044, -.158), (0, -.168), (.044, -.158), (.080, -.112), (.088, -.045)], .004, Mat('flat', '#1f7a45', .2, .18, 0, trans=1), (0, 1.727, .012), axis='y', r=(11, 0, 0), b=.001, d=1)
    m.grp('tie', ['chest', 'spine']); m.prism([(-.012, .02), (.012, .02), (.009, -.012), (-.009, -.012)], .014, RD, (0, 1.468, -.112), axis='z', r=(-14, 0, 0), b=.002, d=1); m.prism([(-.010, .17), (.010, .17), (.024, -.12), (0, -.155), (-.024, -.12)], .007, RD, (0, 1.285, -.1435), axis='z', r=(-3.5, 0, 0), b=.002, d=1)
    for sd in 'LR':
        m.grp('band' + sd, ['arm' + sd]); a, e = jv('arm' + sd), jv('fore' + sd); c = a + (e - a) * .72; d = (e - a) / np.linalg.norm(e - a); m.tube([tuple(c - d * .009), tuple(c + d * .009)], .061, BK, 16, d=1)
    m.grp('pencils', ['chest']); [m.cyl((x, 1.350, -.134), .0036, .080, Mat('flat', '#e0a52c', 0, .6, 0), 'y', 6, r=(-7, 0, 0), d=1) for x in (.074, .086)]; m.bake(); finish(m)
def padded(m, part=1):
    """A tanker's leather helmet: thick ribs from front to back, and ear cups with a throat microphone."""
    c = np.array([0, 1.672, .008]); L = Mat('fabric', '#2a211b', 0, .62, .5); K = Mat('polymer', '#17130f', 0, .8, .2); m.grp('padded', ['head'], part)
    def f(P):
        ax = np.abs(P[:, 0]); y = P[:, 1] - c[1]; rib = .0085 * np.abs(np.sin(P[:, 0] * 92 + math.pi / 2)) ** .7 * np.clip(y * 14, 0, 1); o = ell(P, c, (.103, .110, .121)) - rib; i = ell(P, c, (.095, .102, .113)); cut = y - (.034 - .125 * np.clip((P[:, 2] + .045) / .05, 0, 1)); flap = smax(np.minimum(cap(P * [1, 1, 1], (.092, 1.70, .010), (.086, 1.595, .000), .030), cap(P, (-.092, 1.70, .010), (-.086, 1.595, .000), .030)), -i, .003); return smin(smax(smax(o, -i, .003), -cut, .004), flap, .008)
    V, F, N = mesh(f, (-.15, 1.54, -.17), (.15, 1.82, .18), .0064, T3(m, 1500, 420, 120)); m.add(V, F, L, smooth=180, vn=N)
    for sx in both(m): m.cyl((.112, 1.652, .010), .030, .018, K, 'x', 16, d=1, b=.004)
    m.box((0, 1.728, -.108), (.12, .022, .016), L, r=(-20, 0, 0), b=.007, seg=2, d=1); m.tube([(.115, 1.630, .0), (.098, 1.560, -.030), (.060, 1.505, -.075), (.010, 1.497, -.085)], .0036, K, 6, d=1); m.grp('padstrap', ['head'], part)
    for sx in both(m): m.tube([(.088, 1.605, -.012), (.070, 1.570, -.040), (.03, 1.540, -.062), (0, 1.535, -.066)], .006, L, 5, d=0)
def coverall(m, col, belt='#2a1d14'):
    """Overalls with a zipper, a wide belt and pockets full of things that belong to the tank."""
    G = Mat('steel', '#b9b2a4', .9, .7, .2); P = Mat('fabric', col, 0, 1, .2, tint=1); m.grp('zip', ['chest', 'spine', 'hips']); m.tube([(0, 1.44, -.112), (0, 1.36, -.128), (0, 1.22, -.131), (0, 1.08, -.128), (0, .99, -.129)], .0045, G, 5, d=0)
    for sx in both(m): m.box((.085, 1.345, -.1245), (.085, .075, .010), P, r=(-8, -15, 0), b=.004, d=1); m.box((.085, 1.378, -.1265), (.09, .018, .010), P, r=(-8, -15, 0), b=.003, d=0)
    m.grp('belt', ['hips', 'spine']); m.lathe([(.160, .925), (.167, .93), (.167, .978), (.160, .983)], Mat('fabric', belt, 0, .6, .5), seg=22, d=1); m.box((0, .953, -.139), (.06, .048, .012), Mat('steel', '#c9a44a', .9, .7, .2), b=.004, d=1)
    with on(m, 96, .915, .008, .172, .13): m.box((0, -.01, -.03), (.060, .155, .048), Mat('fabric', belt, 0, .6, .5), b=.012, seg=2); m.box((0, .075, -.034), (.030, .045, .036), Mat('steel', '#2a2a2c', .7, .6, .3), b=.006, d=1)
    with on(m, -100, .93, .008, .172, .13): m.box((0, 0, -.025), (.13, .11, .045), Mat('fabric', '#6b5c3a', 0, 1, .3), b=.012, seg=2, d=1)
def zarqa(m):
    """Major Zarqa Qirmiz. Without the scarf, the ribbons and the rank, and with spectacles, the same coverall fits Rima the gunner."""
    S = '#a87250'; begin(m); uniform(m, Mat('fabric', '#4c4a33', 0, 1, .2, tint=1), T3(m, 3600, 1150, 300), 1.02); boots(m, Mat('fabric', '#1f1814', 0, .55, .5), T3(m, 700, 220, 70)); hands(m, Mat('fabric', '#33271d', 0, .8, .4), T3(m, 1500, 260, 60)); head(m, T3(m, 3200, 760, 150), S, girl=True, brows='#170f0b'); tied(m, '#150e0b', 5); padded(m, 1); coverall(m, '#4c4a33')
    m.grp('gog', ['head'], 1); B = Mat('polymer', '#2d2b28', 0, 1, .2)
    with m.at(0, 1.742, -.124, -32, 0, 0):
        for sx in both(m): m.box((.034, 0, .006), (.066, .046, .026), B, r=(0, -20, 0), b=.010, seg=3, d=1); m.box((.034, 0, -.0065), (.056, .036, .008), Mat('flat', '#3a1d0c', .4, .12, 0), r=(0, -20, 0), b=.004, d=1)
    scarf(m, Mat('fabric', '#8a1c1a', 0, .9, .1), 2, T3(m, 1100, 380, 100), False); m.grp('rank', ['chest'], 3); G = Mat('steel', '#e0b040', 1, .5, .1); R = Mat('fabric', '#8a1a1a', 0, .9, 0)
    for sx in both(m): m.box((.145, 1.507, .012), (.105, .016, .060), R, r=(0, 0, -14), b=.006, d=1); star(m, (0, 0, 0), .001, G) if False else m.box((.150, 1.517, .012), (.022, .006, .022), G, r=(0, 45, -14), b=.002, d=1)
    for i in range(6):
        with on(m, -24 + (i % 3) * 7.0, 1.405 - (i // 3) * .020, .006): m.box((0, 0, -.003), (.022, .013, .004), Mat('fabric', ['#a11d1d', '#d9b13a', '#1f6b35', '#f0ead8', '#1d3f8a', '#a11d1d'][i], 0, 1, 0), b=0, d=1)
    m.grp('specs', ['head'], 4); W = Mat('steel', '#5a5652', 1, .4, .05); w = .0225; z = -.1015; y = 1.6615
    for sx in both(m): m.tube([(.0325 + math.cos(t) * w, y + math.sin(t) * w * .92, z + .006 * abs(math.cos(t))) for t in np.linspace(0, 6.283, 17)], .0018, W, 5, d=1); m.tube([(.0325 + w, y + .003, z + .006), (.075, y + .006, -.045), (.078, y + .002, .012)], .0016, W, 4, d=1)
    m.tube([(-.0105, y + .004, z), (0, y + .008, z - .004), (.0105, y + .004, z)], .0018, W, 5, d=1); m.bake(); finish(m)
def tanker(m):
    """Everybody else who lives in a tank."""
    begin(m); uniform(m, Mat('fabric', '#3f4032', 0, 1, .3, tint=1), T3(m, 3400, 1100, 300), 1.05); boots(m, Mat('fabric', '#1f1814', 0, .55, .5), T3(m, 700, 220, 70)); hands(m, Mat('skin', '#9a6a48', 0, 1, .2), T3(m, 1500, 260, 60), bare=True); head(m, T3(m, 2600, 640, 130), '#a06f4c', stash=True, hair='#6b645c', brows='#5a534c', age=1.0); padded(m, 1); coverall(m, '#3f4032'); scarf(m, Mat('burlap', '#c9bfa2', 0, 1, 0, uv=.35), 2, T3(m, 1100, 380, 100), False)
    m.grp('rag', ['hips'], 3)
    with on(m, 140, .90, .012, .172, .13): m.box((0, -.05, -.01), (.09, .19, .02), Mat('burlap', '#b5a88a', 0, 1, .4), b=.008, seg=2)
    m.bake(); finish(m)
def scribe(m):
    """The writing hall, third floor: a cream blouse, a green tie, and hair pinned up with a pencil."""
    H_ = '#1b120d'; begin(m); uniform_split(m, Mat('fabric', '#ffffff', 0, 1, 0, tint=1), Mat('fabric', '#2f3d36', 0, 1, .1), SKIN('#b07a55'), T3(m, 3000, 900, 250), True); boots(m, Mat('fabric', '#1c1714', 0, .6, .2), T3(m, 380, 130, 45)); hands(m, SKIN('#b07a55'), T3(m, 1400, 240, 55), bare=True); head(m, T3(m, 2600, 640, 130), '#b07a55', hair=H_, girl=True)
    m.grp('bun', ['head'], 1); m.ball((0, 1.752, .105), .046, Mat('fabric', H_, 0, .8, 0, uv=2), 18, sc=(1, .92, .85)); m.cyl((0, 1.760, .118), .0036, .17, Mat('flat', '#e0a52c', 0, .6, 0), 'x', 6, r=(0, 0, 24), d=1)
    m.grp('tie', ['chest', 'spine']); G = Mat('fabric', '#1f5f45', 0, .8, 0); m.prism([(-.011, .02), (.011, .02), (.008, -.012), (-.008, -.012)], .014, G, (0, 1.468, -.112), axis='z', r=(-14, 0, 0), b=.002, d=1); m.prism([(-.009, .13), (.009, .13), (.019, -.08), (0, -.104), (-.019, -.08)], .007, G, (0, 1.325, -.1425), axis='z', r=(-3.5, 0, 0), b=.002, d=1); m.bake(); finish(m)
def dirra(m):
    """Miss Dirra has been winning the same battle since 1991."""
    H_ = '#cfcac2'; S = '#b58a6a'; begin(m); uniform_split(m, Mat('fabric', '#5b3a52', 0, 1, 0), Mat('fabric', '#2b2529', 0, 1, .1), SKIN(S), T3(m, 3000, 900, 250), True); boots(m, Mat('fabric', '#1c1714', 0, .6, .2), T3(m, 380, 130, 45)); hands(m, SKIN(S), T3(m, 1400, 240, 55), bare=True); head(m, T3(m, 3200, 760, 150), S, hair=H_, brows='#a8a29a', age=1.7, girl=True); specs(m, .0215, '#c9a04a')
    m.grp('bun', ['head'], 1); m.ball((0, 1.772, .092), .052, Mat('fabric', H_, 0, .8, 0, uv=2), 18, sc=(1.05, .9, .9)); m.cyl((0, 1.785, .10), .0036, .19, Mat('flat', '#a81c1c', 0, .6, 0), 'x', 6, r=(0, 0, -20), d=1)
    def f(P): o = smin(ell(P, (0, 1.285, .006), (.232, .26, .176)), ell(P, (0, 1.418, .012), (.246, .112, .132)), .05); o = smin(o, cap(P, (0, 1.47, .02), (0, 1.505, .02), .092, .080), .03); d = smax(o, 1.205 + .012 * np.cos(P[:, 0] * 30) + .30 * np.abs(P[:, 0]) - P[:, 1], .008); i = smin(o + .017, cap(P, (0, 1.44, -.02), (0, 1.64, -.03), .070, .10), .015); return smax(d + .0018 * np.sin(P[:, 0] * 95 + 5 * P[:, 1]), -i, .004)
    V, F, N = mesh(f, (-.29, 1.12, -.22), (.29, 1.62, .24), .0105, T3(m, 1700, 520, 130)); m.grp('shawl', ['chest', 'neck', 'spine']); m.add(V, F, Mat('fabric', '#6f8f7a', 0, 1, .05, uv=.7), smooth=180, vn=N); m.bake(); finish(m)
def qalam(m):
    """The supervisor. A black suit, a gold star, and the look of a man who counts the exits."""
    B = Mat('fabric', '#23211f', 0, .95, .05); S = '#a87a58'; begin(m); uniform(m, B, T3(m, 3200, 950, 260), 1.02); boots(m, Mat('fabric', '#0f0d0c', 0, .35, .1), T3(m, 400, 140, 50)); hands(m, SKIN(S), T3(m, 1500, 260, 60), bare=True); head(m, T3(m, 3200, 760, 150), S, stash=True, hair='#4a443e', brows='#3a342e', age=1.0); specs(m, .0225, '#1c1a18')
    m.grp('shirt', ['chest', 'spine', 'neck']); W_ = Mat('fabric', '#f2ede0', 0, .9, 0); m.prism([(-.046, .165), (.046, .165), (.010, -.13), (-.010, -.13)], .008, W_, (0, 1.335, -.1385), axis='z', r=(-4, 0, 0), b=.002, d=2); R_ = Mat('fabric', '#8a1518', 0, .7, 0); m.prism([(-.012, .02), (.012, .02), (.009, -.012), (-.009, -.012)], .014, R_, (0, 1.468, -.118), axis='z', r=(-14, 0, 0), b=.002, d=1); m.prism([(-.010, .17), (.010, .17), (.019, -.10), (0, -.125), (-.019, -.10)], .006, R_, (0, 1.300, -.1480), axis='z', r=(-3.5, 0, 0), b=.002, d=1); m.lathe([(.056, 1.488), (.060, 1.49), (.062, 1.525), (.058, 1.527)], W_, (0, 0, .012), seg=20, d=1)
    for sx in both(m): m.prism([(0, .16), (.050, .13), (.020, -.15), (0, -.16)], .006, B, (.012, 1.325, -.146), axis='z', r=(-4, 0, 0), b=.002, d=1)
    m.grp('star', ['chest']); star(m, (.092, 1.372, -.142), .024, Mat('steel', '#e6b548', 1, .4, 0)); m.bake(); finish(m)
ALL = {'scribe': scribe, 'dirra': dirra, 'qalam': qalam, 'assayer': assayer, 'clerk': clerk, 'banks': banks, 'mailman': mailman, 'us': us, 'june': june, 'rir': rir, 'kid': kid, 'girl': girl, 'officer': officer, 'rucky': rucky, 'shirt': shirt, 'civ': civ, 'woman': woman, 'man_w': man_w, 'woman_w': woman_w, 'fireman': fireman, 'tuff': tuff, 'zarqa': zarqa, 'tanker': tanker}
PACKS = {'soldiers': ['us', 'rir'], 'cast': ['officer', 'rucky', 'civ'], 'people': ['woman', 'man_w', 'woman_w'], 'fire': ['fireman'], 'tuff': ['tuff'], 'crew': ['june'], 'kid': ['kid'], 'girl': ['girl'], 'shirt': ['shirt'], 'clerks': ['banks', 'mailman'], 'assay': ['assayer', 'clerk'], 'fleet': ['zarqa', 'tanker'], 'scribes': ['scribe', 'dirra', 'qalam', 'clerk']}
