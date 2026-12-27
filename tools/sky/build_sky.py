"""Turns HDR skies into: a background image, a prefiltered reflection map, ambient light (SH9) and sun direction."""
import cv2, json, os, sys, numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')); OUT = ROOT + '/public/assets/sky/'; os.makedirs(OUT, exist_ok=True)
SKIES = {  # name: (file, ground albedo, sun irradiance relative to sky, sun colour)
    'morning': ('lonely_road_afternoon_puresky', (.40, .32, .23), 3.2, (1.0, .80, .58)),
    'golden':  ('qwantani_late_afternoon_puresky', (.44, .34, .23), 4.4, (1.0, .86, .66)),
    'night':   ('kloppenheim_02_puresky', (.30, .30, .30), 1.5, (.74, .86, 1.0)),
    'dusk':    ('qwantani_sunset_puresky', (.40, .32, .25), 2.2, (1.0, .62, .36)),
    'gray':    ('overcast_soil_puresky', (.36, .33, .29), .9, (1.0, .97, .93)),
    'dawn':    ('qwantani_sunrise_puresky', (.38, .33, .28), 1.8, (1.0, .74, .52)),
    'glory':   ('kloofendal_48d_partly_cloudy_puresky', (.42, .35, .26), 5.2, (1.0, .95, .86)),
}
def dirs(h, w):
    t = (np.arange(h) + .5) / h * np.pi; p = (np.arange(w) + .5) / w * 2 * np.pi - np.pi; T, P = np.meshgrid(t, p, indexing='ij')
    return np.stack([np.sin(T) * np.sin(P), np.cos(T), -np.sin(T) * np.cos(P)], -1), np.sin(T) * (np.pi / h) * (2 * np.pi / w)
def oct_dirs(n):
    c = (np.arange(n) + .5) / n * 2 - 1; X, Z = np.meshgrid(c, c); Y = 1 - abs(X) - abs(Z); t = np.clip(-Y, 0, 1)
    X = X + np.where(X >= 0, -t, t); Z = Z + np.where(Z >= 0, -t, t); d = np.stack([X, Y, Z], -1); return d / np.linalg.norm(d, axis=-1, keepdims=True)
def one(name):
    f, alb, sun, sc = SKIES[name]; a = cv2.imread(f'{ROOT}/.cache/hdr/{f}.hdr', -1)[..., ::-1].astype(np.float32); H, W = a.shape[:2]
    lum = a.mean(-1); i = np.unravel_index(cv2.GaussianBlur(lum, (0, 0), 4).argmax(), lum.shape); D, _ = dirs(H, W); sd = D[i]
    # remove the sun disc from the ambient part, the engine adds its own
    amb = np.minimum(a, np.percentile(lum[:H // 2], 99.3) * 1.6); s = cv2.resize(amb, (256, 128), interpolation=cv2.INTER_AREA); d, w = dirs(128, 256); up = d[..., 1] > 0
    E = (s * (w * np.clip(d[..., 1], 0, 1))[..., None]).sum((0, 1)); k = np.pi / E.mean(); s = s * k; amb = amb * k; E = E * k
    sunE = np.array(sc) * sun * np.pi; ground = np.array(alb) * (sunE * max(sd[1], .15) + E) / np.pi
    hz = s[60:64].mean((0, 1)); bl = np.clip(-d[..., 1:2] * 6, 0, 1); s = np.where(up[..., None], s, hz * (1 - bl) + ground * .8 * bl)
    x, y, z = d[..., 0], d[..., 1], d[..., 2]
    B = np.stack([.282095 + 0 * x, .488603 * y, .488603 * z, .488603 * x, 1.092548 * x * y, 1.092548 * y * z, .315392 * (3 * z * z - 1), 1.092548 * x * z, .546274 * (x * x - y * y)], -1)
    A = np.array([np.pi, *[2.094395] * 3, *[.785398] * 5]); sh = np.einsum('hwc,hwb,hw->bc', s, B, w) * A[:, None] / np.pi
    sm = cv2.resize(s.astype(np.float32), (64, 32), interpolation=cv2.INTER_AREA); sd2, sw = dirs(32, 64); fd = sd2.reshape(-1, 3); fc = sm.reshape(-1, 3); fw = sw.reshape(-1)
    mips = []
    for m, r in enumerate([0, .22, .42, .62, .82, 1.0]):
        n = 128 >> m; o = oct_dirs(n).reshape(-1, 3)
        if m == 0:
            u = (np.arctan2(o[:, 0], -o[:, 2]) / (2 * np.pi) + .5) * 256 - .5; v = np.arccos(np.clip(o[:, 1], -1, 1)) / np.pi * 128 - .5
            c = cv2.remap(np.pad(s, ((0, 0), (1, 1), (0, 0)), 'wrap').astype(np.float32), (u + 1).astype(np.float32).reshape(n, n), v.astype(np.float32).reshape(n, n), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).reshape(-1, 3)
        else:
            al = r ** 4 + 1e-4; nh = np.sqrt(np.clip((1 + o @ fd.T) / 2, 0, 1)); g = al / (np.pi * (nh * nh * (al - 1) + 1) ** 2) * np.clip(o @ fd.T, 0, 1) * fw; c = g @ fc / np.maximum(g.sum(1, keepdims=True), 1e-9)
        mips.append(np.concatenate([c, np.ones((n * n, 1))], 1).astype(np.float16))
    np.concatenate(mips).tofile(f'{OUT}{name}.env')
    # background: from zenith to a little below the horizon, square-root encoded
    M = 14.; top = amb[:int(H * .53)]; enc = lambda im: (np.clip(np.sqrt(np.clip(im / M, 0, 1)) * 255 + np.random.default_rng(1).uniform(-.5, .5, im.shape[:2])[..., None], 0, 255)).round().astype(np.uint8)[..., ::-1]
    cv2.imwrite(f'{OUT}{name}_hi.webp', enc(cv2.resize(top, (4096, 1086), interpolation=cv2.INTER_AREA)), [cv2.IMWRITE_WEBP_QUALITY, 90])
    cv2.imwrite(f'{OUT}{name}_lo.webp', enc(cv2.resize(top, (2048, 543), interpolation=cv2.INTER_AREA)), [cv2.IMWRITE_WEBP_QUALITY, 86])
    hzc = lambda th: s[58:64, [int((np.arctan2(np.sin(th), np.cos(th)) / (2 * np.pi) + .5) * 256) % 256]].mean((0, 1))
    sa = np.arctan2(sd[0], -sd[2]); return {'sh': [[round(float(v), 4) for v in r] for r in sh], 'sun': [round(float(v), 4) for v in sd], 'sunE': [round(float(v), 3) for v in np.array(sc) * sun], 'horizon': [round(float(v), 4) for v in s[56:63].mean((0, 1))], 'horizonSun': [round(float(v), 4) for v in hzc(sa)], 'horizonAway': [round(float(v), 4) for v in hzc(sa + np.pi)], 'max': M}
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    names = sys.argv[1:] or list(SKIES)
    with ProcessPoolExecutor(3) as ex: res = dict(zip(names, ex.map(one, names)))
    p = ROOT + '/src/engine/skies.json'; old = json.load(open(p)) if os.path.exists(p) else {}; old.update(res); json.dump(old, open(p, 'w'), indent=0); print({k: (v['sun'], v['horizon']) for k, v in res.items()})
