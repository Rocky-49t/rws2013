"""Builds the shared surface layers: downloads Poly Haven scans (CC0), generates man-made ones,
and writes two images per layer: albedo detail (mean removed) and normal.xy + roughness."""
import json, os, sys, urllib.request, numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
from scipy import ndimage as nd
sys.path.insert(0, os.path.dirname(__file__))
from layers import LAYERS
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..'))
CACHE = os.path.join(ROOT, '.cache/tex'); OUT = os.path.join(CACHE, 'out'); os.makedirs(OUT, exist_ok=True)
S = 1024
UA = {'User-Agent': 'Mozilla/5.0 (asset build)'}

def fetch(aid):
    p = os.path.join(CACHE, aid + '.json')
    if not os.path.exists(p):
        open(p, 'wb').write(urllib.request.urlopen(urllib.request.Request(f'https://api.polyhaven.com/files/{aid}', headers=UA), timeout=30).read())
    j = json.load(open(p)); out = {}
    keys = {k.lower(): k for k in j}
    def pick(*n):
        for x in n:
            if x in keys: return j[keys[x]]['1k']['jpg']['url']
    urls = {'d': pick('diffuse', 'diff', 'col_01', 'col_1', 'coll1', 'albedo'), 'n': pick('nor_gl'), 'r': pick('rough', 'arm')}
    for k, u in urls.items():
        f = os.path.join(CACHE, f'{aid}_{k}.jpg')
        if u and not os.path.exists(f):
            open(f, 'wb').write(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read())
        out[k] = f if u else None
    out['arm'] = 'rough' not in keys
    return out

rng = np.random.default_rng(2013)
fx = np.fft.fftfreq(S)[:, None] * S; fy = np.fft.fftfreq(S)[None, :] * S; fr = np.sqrt(fx * fx + fy * fy)
def noise(lo, hi, slope=1.0, sx=1.0, sy=1.0):
    """Tileable band-limited noise, zero mean, unit deviation."""
    f = np.sqrt((fx * sx) ** 2 + (fy * sy) ** 2); a = np.where((f >= lo) & (f <= hi), 1 / np.maximum(f, 1) ** slope, 0)
    n = np.fft.ifft2(np.fft.fft2(rng.standard_normal((S, S))) * a).real
    return (n - n.mean()) / (n.std() + 1e-9)
def height_to_normal(h, k):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k
    l = np.sqrt(dx * dx + dy * dy + 1); return np.stack([-dx / l, dy / l], -1)
yy, xx = np.mgrid[0:S, 0:S] / S

def g_flat():
    h = noise(20, 300, .6); return np.ones((S, S, 3)) * .5 * (1 + .025 * noise(2, 60, 1)[..., None]), height_to_normal(h, .02), .5 + .02 * noise(4, 200, .8)
def scratches(n, lmin, lmax, w):
    im = Image.new('L', (S * 2, S * 2), 0); from PIL import ImageDraw; d = ImageDraw.Draw(im)
    for _ in range(n):
        x, y, a, l = *rng.uniform(0, 2 * S, 2), rng.normal(0, .5) + (np.pi / 2 if rng.random() < .2 else 0), rng.uniform(lmin, lmax)
        d.line([x, y, x + np.cos(a) * l, y + np.sin(a) * l], fill=int(rng.uniform(80, 255)), width=w)
    a = np.asarray(im, float) / 255; return (a[:S, :S] + a[S:, :S] + a[:S, S:] + a[S:, S:]).clip(0, 1)
def g_paint():
    big = noise(1, 12, 1.1); fine = noise(80, 400, .3); sc = nd.gaussian_filter(scratches(110, 10, 110, 1), .5)
    streak = noise(3, 200, 1, sx=.08, sy=1.0)
    c = .5 * (1 + .05 * big + .015 * fine + .05 * streak.clip(-2, 1)); c = c * (1 - .16 * sc)
    chips = nd.gaussian_filter((noise(30, 160, .9) > 2.75).astype(float), .6); c = c * (1 - .35 * chips)
    return np.repeat(c[..., None], 3, 2), height_to_normal(fine * .5 - sc * 1.1 - chips * 1.8, .055), .56 + .05 * big + .04 * streak - .06 * sc
def g_steel():
    br = noise(6, 500, .5, sx=1, sy=.04); big = noise(1, 10, 1)
    c = .5 * (1 + .04 * br + .05 * big); return np.repeat(c[..., None], 3, 2), height_to_normal(br, .03), .42 + .07 * br * .5 + .05 * big
def g_polymer():
    st = nd.gaussian_filter(rng.standard_normal((S, S)), 2.2, mode='wrap'); st /= st.std()
    c = .5 * (1 + .03 * noise(1, 20, 1) + .02 * st); return np.repeat(c[..., None], 3, 2), height_to_normal(st, .22), .62 + .03 * st
def weave(n):
    u, v = xx * n, yy * n; a = np.abs(np.sin(np.pi * u)) ** .6; b = np.abs(np.sin(np.pi * v)) ** .6
    m = ((np.floor(u) + np.floor(v)) % 2); return np.where(m > 0, a * (.6 + .4 * b), b * (.6 + .4 * a))
def g_fabric():
    w = weave(64); big = noise(1, 14, 1.1); wr = noise(2, 26, 1.4, sx=.5)
    c = .5 * (.86 + .22 * w + .05 * big); return np.repeat(c[..., None], 3, 2), height_to_normal(w * .8 + wr * 2.2, .20), .86 + .02 * big
def camo(cols, thr, lo, hi, sx, pix=0):
    c = np.zeros((S, S, 3)) + np.array(cols[0])
    for col, t in zip(cols[1:], thr):
        n = noise(lo, hi, 1.35, sx=sx, sy=1)
        if pix: n = n[::pix, ::pix].repeat(pix, 0).repeat(pix, 1)
        c = np.where((n > t)[..., None], np.array(col), c)
    w = weave(200)[..., None]; c = c / 255 * (.88 + .16 * w) * (1 + .04 * noise(1, 9, 1)[..., None])
    wr = noise(3, 30, 1.5, sx=.6); return c, height_to_normal(weave(200) * .35 + wr * 2.4, .20), np.full((S, S), .88)
def g_camo_us(): return camo([(150, 140, 112), (118, 116, 84), (88, 78, 58), (178, 165, 134), (62, 58, 44)], [.35, .85, 1.0, 1.55], 3, 40, .45)
def g_camo_rir(): return camo([(176, 150, 104), (142, 104, 62), (112, 104, 66), (92, 40, 32), (206, 184, 140)], [.3, .8, 1.45, 1.2], 2, 26, .7)
def g_skin():
    p = noise(60, 260, .4); c = .5 * (1 + .04 * noise(2, 18, 1)[..., None] * np.array([1.2, .9, .8]) - .02 * p[..., None]); return c, height_to_normal(p, .06), .52 + .04 * p
def g_leaf():
    r = np.abs(np.sin(np.pi * xx * 16)); c = .5 * (1 + .12 * r + .1 * noise(2, 40, 1)); return np.stack([c * 1.05, c, c * .85], -1), height_to_normal(r * 2, .25), .55 + .05 * noise(2, 20, 1)
GEN = {k[2:]: v for k, v in globals().items() if k.startswith('g_')}

def build(i):
    name, src, tile, natural, rs = LAYERS[i]; meta = {'name': name, 'tile': tile}
    if src.startswith('gen:'):
        c, n, r = GEN[src[4:]](); lin = np.clip(c, 0, 1) if natural == 0 else np.clip(c, 0, 1) ** 2.2
        if natural == 0: lin = c * 1.0
    else:
        f = fetch(src); op = lambda p: np.asarray(Image.open(p).convert('RGB').resize((S, S), Image.LANCZOS), float) / 255
        lin = op(f['d']) ** 2.2; nn = op(f['n']); n = nn[..., :2] * 2 - 1; r = op(f['r'])[..., 1 if f['arm'] else 0]
    mean = lin.reshape(-1, 3).mean(0); meta['mean'] = [round(float(x), 4) for x in mean]; meta['rough'] = round(float(r.mean()), 3)
    # divide out the mean so vertex colours carry the hue; flatten large blotches that would reveal tiling
    d = lin / mean * .5
    if natural:
        L = d.mean(-1); lowf = nd.gaussian_filter(L, 90, mode='wrap'); d = d * (.5 / np.maximum(lowf, .05))[..., None] ** .7
    a = (np.clip(d, 0, 1) ** (1 / 2.2) * 255).round().astype(np.uint8)
    N = np.dstack([n[..., 0] * .5 + .5, n[..., 1] * .5 + .5, np.clip(r, 0, 1)]); N = (N.clip(0, 1) * 255).round().astype(np.uint8)
    for sz in (1024, 512):
        Image.fromarray(a).resize((sz, sz), Image.LANCZOS).save(f'{OUT}/a{i:02d}_{sz}.png'); Image.fromarray(N).resize((sz, sz), Image.LANCZOS).save(f'{OUT}/n{i:02d}_{sz}.png')
    return meta
if __name__ == '__main__':
    with ThreadPoolExecutor(12) as ex: list(ex.map(fetch, [l[1] for l in LAYERS if not l[1].startswith('gen:')]))
    metas = [build(i) for i in range(len(LAYERS))]
    json.dump(metas, open(os.path.join(ROOT, 'src/engine/layers.json'), 'w'), indent=0)
    W = Image.new('RGB', (8 * 160, 8 * 160))
    for i in range(len(LAYERS)):
        m = np.array(metas[i]['mean']) * 2; a = np.asarray(Image.open(f'{OUT}/a{i:02d}_512.png').resize((160, 160)), float) / 255
        W.paste(Image.fromarray((np.clip(a ** 2.2 * m, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)), (i % 8 * 160, i // 8 * 320)); W.paste(Image.open(f'{OUT}/n{i:02d}_512.png').resize((160, 160)), (i % 8 * 160, i // 8 * 320 + 160))
    W.save(CACHE + '/sheet.png')
