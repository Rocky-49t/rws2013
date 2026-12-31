"""Modelling kit. Y is up, -Z is forward, units are metres. Geometry is built from beveled primitives, then baked:
smoothed normals, box-projected UVs, ambient occlusion and edge wear per vertex. Writes compact packs for the game."""
import bpy, bmesh, gzip, json, math, os, sys, numpy as np
from mathutils import Vector, Matrix, Euler
from mathutils.bvhtree import BVHTree
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')); sys.path.insert(0, ROOT + '/tools/textures')
from layers import INDEX, TILE
LAY = {l['name']: l for l in json.load(open(ROOT + '/src/engine/layers.json'))}
def hexc(h): h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
class Mat:
    def __init__(s, layer, color=None, metal=0, rough=1.0, wear=.6, tint=0, emis=0, trans=0, uv=1.0, rot=0, scroll=0, win=None):
        s.layer = INDEX[layer]; s.tile = TILE[layer] * uv; s.rot = rot
        base = np.sqrt(np.array(LAY[layer]['mean'])); s.col = base if color is None else (hexc(color) if isinstance(color, str) else np.array(color, float))
        s.metal = metal; s.rough = rough; s.wear = wear; s.flags = tint * 1 + emis * 2 + trans * 4 + scroll * 8
        if win is not None: s.flags = tint | 6; s.wear = win  # a window that may be lit at night; `win` in 0..1 decides which ones
    def c(s, color=None, **k):
        import copy; m = copy.copy(s)
        if color is not None: m.col = hexc(color) if isinstance(color, str) else np.array(color, float)
        for a, b in k.items(): setattr(m, a, b)
        return m
def rot(rx=0, ry=0, rz=0): return np.array(Euler((math.radians(rx), math.radians(ry), math.radians(rz)), 'YXZ').to_matrix().to_4x4())
def T(x=0, y=0, z=0): m = np.eye(4); m[:3, 3] = (x, y, z); return m
class Model:
    def __init__(s, name, lod=0, lods=3):
        s.name = name; s.lod = lod; s.parts = []; s.nodes = [dict(n='root', p=-1, t=[0, 0, 0])]; s.cur = 0; s.stack = [np.eye(4)]; s.cols = []; s.sockets = {}; s.mirrors = [False]; s.smooth = 40; s.ground = True; s.aodist = None; s.aomin = .0
    # -- structure
    def node(s, n, t=(0, 0, 0), parent='root'):
        s.nodes.append(dict(n=n, p=next(i for i, k in enumerate(s.nodes) if k['n'] == parent), t=[float(x) for x in t])); s.cur = len(s.nodes) - 1; return s
    def use(s, n): s.cur = next(i for i, k in enumerate(s.nodes) if k['n'] == n); return s
    def at(s, x=0, y=0, z=0, rx=0, ry=0, rz=0): return _Ctx(s, T(x, y, z) @ rot(rx, ry, rz))
    def scale(s, x, y, z): return _Ctx(s, np.diag([x, y, z, 1.0]))
    def mirror(s): return _Mir(s)
    def sock(s, n, p, d=(0, 0, -1)): m = s.stack[-1]; s.sockets[n] = [*(m @ np.array([*p, 1]))[:3].round(4).tolist(), *(m[:3, :3] @ np.array(d, float)).round(4).tolist(), s.cur]
    def col(s, c, sz, r=(0, 0, 0)):
        if s.lod: return
        m = s.stack[-1] @ T(*c) @ rot(*r); q = Matrix(m[:3, :3].tolist()).to_quaternion(); s.cols.append([*[round(float(x), 3) for x in m[:3, 3]], *[round(x / 2, 3) for x in sz], *[round(x, 4) for x in (q.x, q.y, q.z, q.w)], s.cur])
    # -- primitives. `d` is the last level of detail at which the part still exists
    def add(s, V, F, mat, d=2, smooth=None, vn=None, vc=None, uvv=None):
        if s.lod > d: return
        V = np.asarray(V, float); m = s.stack[-1]; V = V @ m[:3, :3].T + m[:3, 3]; F = [tuple(f) for f in F]
        if np.linalg.det(m[:3, :3]) < 0: F = [f[::-1] for f in F]
        s.parts.append((V, F, mat, s.cur, smooth or s.smooth, vn, vc, uvv))
    def _bm(s, bm, mat, d, bevel, seg, smooth=None, angle=28):
        if s.lod > d: bm.free(); return
        if bevel and s.lod < 2 and not (s.lod and bevel < .015): # a rounding of a centimeter can't be seen from where the second model is used
            seg = 1 if s.lod else seg; e = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(angle)]
            if e: bmesh.ops.bevel(bm, geom=e, offset=bevel, offset_type='OFFSET', segments=seg, profile=.5, affect='EDGES', clamp_overlap=True)
        bm.verts.index_update(); s.add([v.co[:] for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces], mat, d, smooth); bm.free()
    def box(s, c, sz, mat, r=None, b=.004, seg=2, d=2, taper=None, shear=None):
        """taper=(tx,tz): top face scale. shear=(dx,dz): top face offset."""
        if s.lod > d: return
        x, y, z = [k / 2 for k in sz]; tx, tz = taper or (1, 1); sx, sz_ = shear or (0, 0)
        V = np.array([[-x, -y, -z], [x, -y, -z], [x, -y, z], [-x, -y, z], [-x * tx + sx, y, -z * tz + sz_], [x * tx + sx, y, -z * tz + sz_], [x * tx + sx, y, z * tz + sz_], [-x * tx + sx, y, z * tz + sz_]])
        F = [(0, 1, 2, 3), (7, 6, 5, 4), (4, 5, 1, 0), (5, 6, 2, 1), (6, 7, 3, 2), (7, 4, 0, 3)]; F = [(3, 2, 1, 0)[::-1], (4, 5, 6, 7)[::-1], (0, 1, 5, 4)[::-1], (1, 2, 6, 5)[::-1], (2, 3, 7, 6)[::-1], (3, 0, 4, 7)[::-1]]
        m = T(*c) @ (rot(*r) if r else np.eye(4)); V = V @ m[:3, :3].T + m[:3, 3]; s.poly(V, F, mat, b=min(b, min(sz) * .45), seg=seg, d=d)
    def poly(s, V, F, mat, b=0, seg=2, d=2, smooth=None):
        if s.lod > d: return
        bm = bmesh.new(); vs = [bm.verts.new(Vector([float(k) for k in v])) for v in V]
        for f in F:
            try: bm.faces.new([vs[i] for i in f])
            except ValueError: pass
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); s._bm(bm, mat, d, b, seg, smooth)
    def prism(s, pts, depth, mat, c=(0, 0, 0), axis='x', r=None, b=.003, seg=2, d=2, smooth=None):
        """Extrudes a 2D outline. axis x: points are (z, y); axis y: (x, z); axis z: (x, y)."""
        if s.lod > d: return
        n = len(pts); h = depth / 2; P = np.array(pts, float); mk = {'x': lambda p, k: (k, p[1], p[0]), 'y': lambda p, k: (p[0], k, p[1]), 'z': lambda p, k: (p[0], p[1], k)}[axis]
        V = [mk(p, -h) for p in P] + [mk(p, h) for p in P]; F = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
        m = T(*c) @ (rot(*r) if r else np.eye(4)); V = np.array(V) @ m[:3, :3].T + m[:3, 3]; s.poly(V, F, mat, b=b, seg=seg, d=d, smooth=smooth)
    def lathe(s, prof, mat, c=(0, 0, 0), axis='y', seg=24, r=None, d=2, smooth=None, arc=360):
        """prof: list of (radius, height) from bottom to top."""
        if s.lod > d: return
        seg = max(6, int(seg * (1, .6, .4)[s.lod])) if seg > 6 else seg; full = arc == 360; k = seg if full else seg + 1; V = []; F = []; idx = []
        for (ra, h) in prof:
            if ra < 1e-6: V.append((0, h, 0)); idx.append([len(V) - 1] * k)
            else:
                st = len(V)
                for i in range(k): a = math.radians(arc) * i / seg; V.append((ra * math.cos(a), h, ra * math.sin(a)))
                idx.append(list(range(st, st + k)))
        for a, b in zip(idx, idx[1:]):
            for i in range(seg if full else seg):
                j = (i + 1) % k; f = [a[i], b[i], b[j], a[j]]; g = []; [g.append(x) for x in f if x not in g]
                if len(g) > 2: F.append(tuple(g))
        R = {'y': np.eye(4), 'z': rot(90), 'x': rot(0, 0, -90)}[axis]; m = T(*c) @ (rot(*r) if r else np.eye(4)) @ R; V = np.array(V, float) @ m[:3, :3].T + m[:3, 3]; s.add(V, F, mat, d, smooth or 34)
    def cyl(s, c, ra, h, mat, axis='y', seg=24, r=None, b=.003, d=2, r2=None, cap=True):
        r2 = ra if r2 is None else r2; b = min(b, h * .3, ra * .4, max(r2, 1e-3) * .4) if s.lod < 2 else 0; p = []
        if cap: p.append((0, -h / 2))
        if b: p += [(ra - b, -h / 2), (ra, -h / 2 + b), (r2, h / 2 - b), (r2 - b, h / 2)]
        else: p += [(ra, -h / 2), (r2, h / 2)]
        if cap: p.append((0, h / 2))
        s.lathe(p, mat, c, axis, seg, r, d)
    def pipe(s, c, ro, ri, h, mat, axis='y', seg=24, r=None, d=2, b=.002):
        b = min(b, (ro - ri) * .4); s.lathe([(ri, h / 2), (ri, -h / 2), (ro - b, -h / 2), (ro, -h / 2 + b), (ro, h / 2 - b), (ro - b, h / 2), (ri, h / 2)][::1], mat, c, axis, seg, r, d)
    def ball(s, c, ra, mat, seg=20, d=2, sc=(1, 1, 1), half=False):
        if s.lod > d: return
        n = max(4, int(seg / 2 * (1, .6, .4)[s.lod])); a0 = 0 if half else -90; pr = [(max(0, ra * math.cos(math.radians(a0 + (90 - a0) * i / n))) if 0 < i < n or (half and i == 0) else 0, ra * math.sin(math.radians(a0 + (90 - a0) * i / n))) for i in range(n + 1)]
        with s.at(*c):
            with s.scale(*sc): s.lathe(pr, mat, seg=seg, d=d, smooth=80)
    def tube(s, pts, ra, mat, seg=8, d=1, closed=False):
        if s.lod > d: return
        seg = max(4, int(seg * (1, .7, .5)[s.lod])); P = np.array(pts, float); n = len(P); V = []; F = []; up = None
        for i in range(n):
            t = (P[(i + 1) % n] - P[i - 1]) if closed else (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]); t /= np.linalg.norm(t) + 1e-9
            if up is None: up = np.cross(t, [0, 1, 0] if abs(t[1]) < .9 else [1, 0, 0]); up /= np.linalg.norm(up)
            up = up - t * up.dot(t); up /= np.linalg.norm(up) + 1e-9; w = np.cross(t, up); rr = ra[i] if hasattr(ra, '__len__') else ra
            for k in range(seg): a = 2 * math.pi * k / seg; V.append(P[i] + (up * math.cos(a) + w * math.sin(a)) * rr)
        for i in range(n if closed else n - 1):
            for k in range(seg): a, b = i * seg, ((i + 1) % n) * seg; F.append((a + k, a + (k + 1) % seg, b + (k + 1) % seg, b + k))
        if not closed: F += [tuple(range(seg - 1, -1, -1)), tuple(range((n - 1) * seg, n * seg))]
        s.add(V, F, mat, d, 60)
    def plane(s, c, sx, sz, mat, r=None, d=2, cell=None):
        nx = max(1, int(sx / cell)) if cell else 1; nz = max(1, int(sz / cell)) if cell else 1; V = [(-sx / 2 + sx * i / nx, 0, -sz / 2 + sz * j / nz) for j in range(nz + 1) for i in range(nx + 1)]; F = [(j * (nx + 1) + i, (j + 1) * (nx + 1) + i, (j + 1) * (nx + 1) + i + 1, j * (nx + 1) + i + 1) for j in range(nz) for i in range(nx)]
        m = T(*c) @ (rot(*r) if r else np.eye(4)); s.add(np.array(V) @ m[:3, :3].T + m[:3, 3], F, mat, d)
    def bolts(s, pts, ra, mat, axis='y', d=0):
        for p in pts: s.cyl(p, ra, ra * .9, mat, axis, 6, d=d, b=0)
    def slab(s, x0, y0, z0, x1, y1, z1, mats, holes=(), cell=1.2, faces='all', col=True, d=2, reveal=True):
        """Axis-aligned wall or floor block, tessellated for baked shading, with rectangular openings.
        mats: one Mat or dict of side->Mat ('+x','-x','+y','-y','+z','-z'). Openings (u0,v0,u1,v1) run along the long horizontal axis and height
        (or x,z for floors), relative to the block's minimum corner."""
        lo = np.array([x0, y0, z0], float); hi = np.array([x1, y1, z1], float); sz = hi - lo; t = int(np.argmin(sz)); ax = [a for a in (0, 1, 2) if a != t]; U, V_ = (ax[0], ax[1]) if t != 0 else (2, 1)
        gm = lambda k: mats if isinstance(mats, Mat) else mats.get(k, mats.get('*')); cs = cell * (1, 1.8, 4)[s.lod]
        def cuts(L, hs, i):
            c = {0.0, float(L)}
            for h in hs: c |= {max(0., float(h[i])), min(float(L), float(h[i + 2]))}
            c = sorted(c); o = []
            for a, b in zip(c, c[1:]): n = max(1, int(round((b - a) / cs))); o += [a + (b - a) * k / n for k in range(n)]
            return o + [c[-1]]
        us, vs = cuts(sz[U], holes, 0), cuts(sz[V_], holes, 1); inside = lambda u, v: any(h[0] - 1e-6 < u < h[2] + 1e-6 and h[1] - 1e-6 < v < h[3] + 1e-6 for h in holes)
        def quad(p, mat, k, flip): (F := out.setdefault(id(mat), (mat, [], []))); n = len(F[1]); F[1].extend(p); F[2].append(tuple(n + i for i in ((0, 1, 2, 3) if flip else (3, 2, 1, 0))))
        out = {}
        for side in (0, 1):
            nm = '-+'[side] + 'xyz'[t]
            if faces != 'all' and nm not in faces: continue
            for u0, u1 in zip(us, us[1:]):
                for v0, v1 in zip(vs, vs[1:]):
                    if inside((u0 + u1) / 2, (v0 + v1) / 2): continue
                    q = []
                    for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1)): p = lo.copy(); p[U] += u; p[V_] += v; p[t] = hi[t] if side else lo[t]; q.append(p)
                    n = np.cross(q[1] - q[0], q[2] - q[0])[t]; quad(q, gm(nm), nm, (n > 0) == bool(side))
        for (u0, v0, u1, v1), own in [((0, 0, sz[U], sz[V_]), True)] + [(h, False) for h in holes if reveal]:
            for fixed, val, a, b in ((V_, v0, u0, u1), (V_, v1, u0, u1), (U, u0, v0, v1), (U, u1, v0, v1)):
                L = sz[fixed]
                if not own and (val <= 1e-6 or val >= L - 1e-6): continue
                oth = U if fixed == V_ else V_; sgn = (val > 0) if own else (val == (v0 if fixed == V_ else u0)); nm = ('+' if sgn else '-') + 'xyz'[fixed]
                if own and faces != 'all' and nm not in faces: continue
                seg = [(a, b)]
                if own:
                    seg = []; cur = a
                    for h in sorted((h for h in holes if (h[1] <= 1e-6 and val == 0 or h[3] >= sz[V_] - 1e-6 and val > 0)) if fixed == V_ else [], key=lambda h: h[0]): seg.append((cur, h[0])); cur = h[2]
                    seg.append((cur, b))
                for a_, b_ in seg:
                    if b_ - a_ < 1e-5: continue
                    n = max(1, int(round((b_ - a_) / cs)))
                    for k in range(n):
                        q = []
                        for o_, w in ((a_ + (b_ - a_) * k / n, 0), (a_ + (b_ - a_) * (k + 1) / n, 0), (a_ + (b_ - a_) * (k + 1) / n, 1), (a_ + (b_ - a_) * k / n, 1)): p = lo.copy(); p[fixed] += val; p[oth] += o_; p[t] = hi[t] if w else lo[t]; q.append(p)
                        nn = np.cross(q[1] - q[0], q[2] - q[0])[fixed]; quad(q, gm(nm), nm, (nn > 0) == sgn)
        for mat, V, F in out.values(): s.add(V, F, mat, d, 20)
        if col and not s.lod:
            if not holes: s.col((lo + hi) / 2, sz)
            else: # decompose the solid area into rectangles
                U_ = sorted({0., float(sz[U])} | {float(h[i]) for h in holes for i in (0, 2)})
                for a, b in zip(U_, U_[1:]):
                    hs = sorted([(max(0, h[1]), h[3]) for h in holes if h[0] <= a + 1e-6 and h[2] >= b - 1e-6]); cur = 0.
                    for h0, h1 in hs + [(float(sz[V_]), 0)]:
                        if h0 - cur > .02: c = lo.copy(); q = sz.copy(); c[U] += a; q[U] = b - a; c[V_] += cur; q[V_] = h0 - cur; s.col(c + q / 2, q)
                        cur = max(cur, h1)
    # -- baking
    def bake(s, rays=None):
        rays = rays or (40, 20, 10)[s.lod]; P = []; Fv = []; Fm = []; Fnode = []; Fs = []; n0 = 0; VN = []; VC = []; UV = []
        for V, F, mat, node, sm, vn, vc, uvv in s.parts:
            P.append(V); VN.append(np.zeros((len(V), 3)) if vn is None else vn); VC.append(np.full((len(V), 3), -1.) if vc is None else vc); UV.append(np.full((len(V), 2), np.nan) if uvv is None else uvv)
            for f in F: Fv.append([i + n0 for i in f]); Fm.append(mat); Fnode.append(node); Fs.append(sm)
            n0 += len(V)
        P = np.concatenate(P); fn = np.zeros((len(Fv), 3)); fc = np.zeros((len(Fv), 3))
        for i, f in enumerate(Fv):
            q = P[f]; nrm = np.zeros(3)
            for k in range(1, len(f) - 1): nrm += np.cross(q[k] - q[0], q[k + 1] - q[0])
            fn[i] = nrm; fc[i] = q.mean(0)
        area = np.linalg.norm(fn, axis=1) / 2; ok = area > 1e-10; N = fn / np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12)
        ln = np.array([len(f) for f in Fv]); cf = np.repeat(np.arange(len(Fv)), ln); cv = np.concatenate([np.array(f) for f in Fv]); keep = ok[cf]; sma = np.cos(np.radians(np.array(Fs)))
        # weld by position within a node for smoothing and convexity
        key = np.round(P / 2e-4).astype(np.int64); _, wid = np.unique(key, axis=0, return_inverse=True); wid = wid.reshape(-1); cw = wid[cv]; order = np.argsort(cw, kind='stable'); sw = cw[order]; st = np.searchsorted(sw, np.arange(wid.max() + 1)); en = np.searchsorted(sw, np.arange(wid.max() + 1), 'right')
        cn = np.zeros((len(cv), 3)); conv = np.zeros(len(cv)); nd = np.array(Fnode)
        cnt = en - st; mx = cnt.max()
        for a in range(mx): # pairwise within each weld group, vectorised by offset
            for b in range(mx):
                g = np.nonzero((cnt > a) & (cnt > b))[0]
                if not len(g): continue
                ca, cb = order[st[g] + a], order[st[g] + b]; fa, fb = cf[ca], cf[cb]; dt = (N[fa] * N[fb]).sum(1); m = (dt > sma[fa]) & ok[fb] & (nd[fa] == nd[fb]); np.add.at(cn, ca[m], N[fb[m]] * area[fb[m]][:, None])
                if a != b: e = fc[fb] - P[cv[ca]]; l = np.linalg.norm(e, axis=1) + 1e-9; cx = -(N[fa] * e).sum(1) / l; np.maximum.at(conv, ca, np.where(nd[fa] == nd[fb], cx, 0))
        cn /= np.maximum(np.linalg.norm(cn, axis=1, keepdims=True), 1e-12)
        VN = np.concatenate(VN)[cv]; h = np.abs(VN).sum(1) > .1; cn[h] = VN[h]; VC = np.concatenate(VC)[cv]
        # only narrow faces (bevels, ribs) wear; broad panels keep their paint
        per = np.array([sum(np.linalg.norm(P[f[k]] - P[f[k - 1]]) for k in range(len(f))) for f in Fv]); wd = 2 * area / np.maximum(per, 1e-9); w0 = float(np.clip(np.ptp(P, axis=0).max() * .005, .004, .03)); narrow = np.clip(1.6 - wd / w0, 0, 1)
        # attributes per corner
        lay = np.array([m.layer for m in Fm]); tile = np.array([m.tile for m in Fm]); col = np.array([m.col for m in Fm]); met = np.array([m.metal for m in Fm]); rgh = np.array([m.rough for m in Fm]); wr = np.array([m.wear for m in Fm]); fl = np.array([m.flags for m in Fm]); rt = np.array([m.rot for m in Fm])
        piv = np.array(s.abspiv()); p = P[cv]; ax = np.abs(N).argmax(1)[cf]; u = np.where(ax == 0, p[:, 2], p[:, 0]); v = np.where(ax == 1, p[:, 2], p[:, 1]); sw_ = rt[cf] == 1; u, v = np.where(sw_, v, u), np.where(sw_, u, v); uv = np.stack([u, v], 1) / tile[cf][:, None]; ue = np.concatenate(UV)[cv]; uv = np.where(np.isnan(ue), uv, ue)
        dat = np.stack([lay[cf] + 32 * (fl[cf] & 7), met[cf] * 255, np.clip(rgh[cf] * 128, 0, 255), np.where((fl[cf] & 6) == 6, wr[cf], np.clip((conv - .12) * 2.6, 0, 1) * wr[cf] * narrow[cf]) * 255], 1).round().clip(0, 255).astype(np.uint8)
        cc = np.where(VC[:, :1] >= 0, VC, col[cf]); c3 = (np.clip(cc, 0, 1) * 255).round().astype(np.uint8); tri = []; base = np.concatenate([[0], np.cumsum(ln)])
        for i, f in enumerate(Fv):
            if ok[i]:
                b = base[i]
                if len(f) == 4: # split along the shorter diagonal
                    q = P[f]; tri += [(b, b + 1, b + 2), (b, b + 2, b + 3)] if np.sum((q[0] - q[2]) ** 2) <= np.sum((q[1] - q[3]) ** 2) else [(b, b + 1, b + 3), (b + 1, b + 2, b + 3)]
                else: tri += [(b, b + k, b + k + 1) for k in range(1, len(f) - 1)]
        tri = np.array(tri); nn8 = (cn * 127).round().astype(np.int8); uq = np.round(uv * 2048).astype(np.int64); pq = np.round(p / 1e-4).astype(np.int64); rec = np.concatenate([pq, nn8.astype(np.int64), uq, c3.astype(np.int64), dat.astype(np.int64), nd[cf][:, None]], 1)
        _, first, inv = np.unique(rec, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1); tri = inv[tri]; used = np.unique(tri); mp = np.full(len(first), -1); mp[used] = np.arange(len(used)); tri = mp[tri]; sel = first[used]
        s.o = dict(scr=((fl[cf] >> 3) & 3)[sel], pos=p[sel], nrm=cn[sel], uv=uv[sel], col=c3[sel], dat=dat[sel], bone=nd[cf][sel], idx=tri); gh = {i for i, k in enumerate(s.nodes) if k['n'] in getattr(s, 'ghosts', ())}; s.o['ao'] = s.ao(P, [f for f, n in zip(Fv, Fnode) if n not in gh], rays); return s
    def ao(s, P, Fv, rays):
        o = s.o; size = np.ptp(P, axis=0).max(); D = s.aodist or min(5.0, max(.05, size * .35)); V = [Vector(p) for p in P.tolist()]; F = list(Fv)
        if s.ground: n = len(V); g = size * 2; y = P[:, 1].min() - 1e-3; V += [Vector((-g, y, -g)), Vector((g, y, -g)), Vector((g, y, g)), Vector((-g, y, g))]; F.append((n, n + 1, n + 2, n + 3))
        bvh = BVHTree.FromPolygons(V, F, all_triangles=False); rng = np.random.default_rng(5); k = np.arange(rays) + .5; r = np.sqrt(k / rays); th = np.pi * (1 + 5 ** .5) * k; H = np.stack([r * np.cos(th), r * np.sin(th), np.sqrt(1 - k / rays)], 1)
        key = np.concatenate([np.round(o['pos'] / 1e-3), np.round(o['nrm'] * 6)], 1); _, fi, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); res = np.zeros(len(fi)); bur = np.zeros(len(fi), bool); eps = max(2e-4, size * 2e-4)
        for j, i in enumerate(fi):
            n = o['nrm'][i]; a = np.cross(n, [0, 1, 0] if abs(n[1]) < .9 else [1, 0, 0]); a /= np.linalg.norm(a) + 1e-9; b = np.cross(n, a); dirs = H @ np.stack([a, b, n]); org = Vector((o['pos'][i] + n * eps).tolist()); occ = 0.; back = 0
            for d in dirs.tolist():
                h = bvh.ray_cast(org, d, D)
                if h[3] is not None: occ += 1 - (h[3] / D) ** 1.5 * .8; back += (h[1][0] * d[0] + h[1][1] * d[1] + h[1][2] * d[2]) > 0
            res[j] = 1 - occ / rays; bur[j] = back > rays * .45
        # vertices hidden inside other parts take the light level of their visible neighbours
        inv = inv.reshape(-1)
        if bur.any():
            T = inv[o['idx']]; E = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); E = np.concatenate([E, E[:, ::-1]]); known = ~bur
            for _ in range(6):
                m = known[E[:, 1]] & ~known[E[:, 0]]
                if not m.any(): break
                sm = np.zeros(len(res)); ct = np.zeros(len(res)); np.add.at(sm, E[m, 0], res[E[m, 1]]); np.add.at(ct, E[m, 0], 1); g = ct > 0; res[g] = sm[g] / ct[g]; known = known | g
            res[~known] = .75
        return np.clip(res[inv.reshape(-1)] * (1 - s.aomin) + s.aomin, 0, 1) ** 1.15
    def abspiv(s):
        o = []
        for k in s.nodes: o.append([a + b for a, b in zip(k['t'], o[k['p']] if k['p'] >= 0 else (0, 0, 0))])
        return o
class _Ctx:
    def __init__(s, m, t): s.m, s.t = m, t
    def __enter__(s): s.m.stack.append(s.m.stack[-1] @ s.t)
    def __exit__(s, *a): s.m.stack.pop()
class _Mir(_Ctx):
    """Runs nothing by itself: use `for _ in m.both():` for mirrored pairs."""
def both(m):
    for sx in (1, -1):
        m.stack.append(m.stack[-1] @ np.diag([sx, 1., 1., 1.])); yield sx; m.stack.pop()
class Pack:
    def __init__(s): s.j = {'models': {}}; s.b = bytearray()
    def put(s, a):
        while len(s.b) % 4: s.b.append(0)
        o = len(s.b); s.b += np.ascontiguousarray(a).tobytes(); return o
    def add(s, name, lods, extra=None):
        L = []
        for m in lods:
            o = m.o; lo = o['pos'].min(0); sc = np.maximum(np.ptp(o['pos'], axis=0), 1e-6); nv = len(o['pos']); q = np.zeros((nv, 4), np.uint16); q[:, :3] = np.round((o['pos'] - lo) / sc * 65535); n = np.zeros((nv, 4), np.int8); n[:, :3] = np.round(o['nrm'] * 127)
            e = dict(nv=nv, ni=int(o['idx'].size), lo=[round(float(x), 5) for x in lo], sc=[round(float(x), 5) for x in sc], pos=s.put(q), nrm=s.put(n), uv=s.put(o['uv'].astype(np.float32)), col=s.put(np.concatenate([o['col'], (o['ao'][:, None] * 255).round().astype(np.uint8)], 1)), dat=s.put(o['dat']), idx=s.put(o['idx'].astype(np.uint16 if nv < 65536 else np.uint32)))
            if 'wgt' in o: e['bone'] = s.put(o['bi'].astype(np.uint8)); e['wgt'] = s.put(np.round(o['wgt'] * 255).astype(np.uint8))
            elif len(m.nodes) > 1: b = np.zeros((nv, 4), np.uint8); b[:, 0] = o['bone']; b[:, 1] = o['scr']; e['bone'] = s.put(b)
            L.append(e)
        m = lods[0]; P = m.o['pos']; s.j['models'][name] = dict(lods=L, nodes=m.nodes, cols=m.cols, sockets=m.sockets, min=[round(float(x), 3) for x in P.min(0)], max=[round(float(x), 3) for x in P.max(0)], **(extra or {}))
    def save(s, name):
        h = json.dumps(s.j, separators=(',', ':')).encode(); h += b' ' * (-len(h) % 4); p = ROOT + f'/public/assets/models/{name}.pak'; os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(gzip.compress(len(h).to_bytes(4, 'little') + h + bytes(s.b), 9)); return os.path.getsize(p)
def build(fn, name, nlod=3, **k):
    out = []
    for l in range(nlod): m = Model(name, l); fn(m, **k); out.append(m.bake())
    return name, out
