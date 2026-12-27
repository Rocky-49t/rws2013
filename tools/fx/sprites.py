"""Particle and decal sheets, drawn from noise. Smoke stores a fake surface normal (RG), brightness (B) and opacity (A)."""
import numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter as G, map_coordinates
rng = np.random.default_rng(3); N = 256
def fb(n, base, oct=5, gain=.55, tile=False):
    o = np.zeros((n, n)); a = 1; s = 0
    for k in range(oct):
        c = base * 2 ** k; g = rng.uniform(-1, 1, (c + 3, c + 3)); y, x = np.mgrid[0:n, 0:n] / n * c + .5; o += a * map_coordinates(g, [y, x], order=3, mode='wrap'); s += a; a *= gain
    return o / s
yy, xx = np.mgrid[0:N, 0:N] / (N - 1) * 2 - 1; rr = np.hypot(xx, yy); sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def puff(k, wisp=0.):
    w = fb(N, 3, 5) * (.15 + .1 * wisp); w2 = fb(N, 3, 5) * (.15 + .1 * wisp); X, Y = xx + w, yy + w2; d = np.zeros((N, N))
    for i in range(15): a = rng.uniform(0, 6.28); q = rng.uniform(0, .46); s = rng.uniform(.28, .52); d = np.maximum(d, 1 - np.hypot(X - np.cos(a) * q, Y - np.sin(a) * q) / s) if i % 3 else d + .55 * np.clip(1 - np.hypot(X - np.cos(a) * q, Y - np.sin(a) * q) / s, 0, 1)
    d = np.clip(d, 0, 1.6); det = fb(N, 7, 5, .62); h = np.sqrt(np.clip(d, 0, None)) + det * .22; al = sm(.03, .62 + wisp * .4, d + det * (.26 + wisp * .35)) * sm(.99, .70, rr); hs = G(h, 1.6); gx = -np.gradient(hs, axis=1) * 26; gy = -np.gradient(hs, axis=0) * 26; nx = np.clip(gx * .55 + xx * .75, -1, 1); ny = np.clip(-gy * .55 - yy * .75, -1, 1)
    return np.dstack([nx * .5 + .5, ny * .5 + .5, np.clip(.55 + det * .62 + (hs - hs.mean()) * .25, 0, 1), al])
def cell(b, a, nx=None, ny=None): z = np.full((N, N), .5); return np.dstack([z if nx is None else nx, z if ny is None else ny, np.clip(b, 0, 1), np.clip(a, 0, 1)])
S = [puff(0), puff(1), puff(2, .4), puff(3, .9)]
for k in range(2): p = puff(k, .7); n = np.abs(fb(N, 5, 5)); p[..., 2] = np.clip(1.15 - n * 2.6 + (1 - rr) * .25, 0, 1); S.append(p)       # fire
S.append(cell(np.ones((N, N)), np.exp(-rr ** 2 * 7) * sm(1, .7, rr)))                                                                       # glow
S.append(cell(np.ones((N, N)), np.exp(-(xx * 9) ** 2) * np.exp(-(yy * 1.6) ** 4)))                                                          # streak
for k in range(2):                                                                                                                         # dirt spray, base at the bottom
    a = np.arctan2(xx, -(yy - .95)); r = np.hypot(xx, yy - .95) / 1.9; sp = fb(N, 26, 3); ray = np.interp(a, np.linspace(-1.2, 1.2, 60), np.convolve(rng.uniform(.25, 1.05, 60), [.25, .5, .25], 'same')); al = sm(1, .55, r / np.maximum(ray, .05)) * sm(.95, .55, np.abs(a)) * (.45 + .9 * (sp > -.1 + r * .55)); S.append(cell(.55 + sp * .5, G(al, .8), np.clip(.5 + a * .4, 0, 1), np.full((N, N), .7)))
bl = fb(N, 6, 5); al = sm(.62, .30, rr + bl * .50) * .9; [None for _ in [0]]                                                               # blood mist
for i in range(40): a = rng.uniform(0, 6.28); q = rng.uniform(.3, .85); s = rng.uniform(.012, .045); al = np.maximum(al, np.clip(1.6 - np.hypot(xx - np.cos(a) * q, yy - np.sin(a) * q) / s, 0, 1))
S.append(cell(.6 + bl * .5, al))
ang = np.arctan2(yy, xx); st = sum(np.exp(-((((ang - c + np.pi) % (2 * np.pi)) - np.pi) * w) ** 2) * np.clip(1 - rr / l, 0, 1) for c, w, l in [(0.2, 7, .95), (1.3, 8, .8), (2.4, 7, .98), (3.6, 8, .7), (4.6, 7, .92), (5.6, 9, .75)]); S.append(cell(np.ones((N, N)), np.clip(st * 1.3 + np.exp(-rr ** 2 * 14) * 1.4, 0, 1)))                                                                      # muzzle star
u = (xx + 1) / 2; w = .05 + .30 * np.sin(np.clip(u * 1.15, 0, 1) * np.pi) ** .8 * (1 - u * .5); fl = fb(N, 6, 4); S.append(cell(np.clip(1.2 - u, 0, 1), np.clip(1.5 - np.abs(yy + fl * .10 * u) / w, 0, 1) ** 1.2 * sm(1, .7, u + fl * .2)))                             # muzzle side, points to +x
S.append(cell(np.ones((N, N)), np.exp(-((rr - .82) * 13) ** 2)))                                                                             # ring
c = fb(N, 4, 3); S.append(cell(.5 + c * .4, (rr + c * .45 < .55).astype(float)))                                                             # chip
S.append(cell(.7 + fb(N, 8, 5) * .4, sm(.95, .2, rr + fb(N, 4, 5) * .45) * .55))                                                             # thin haze
A = np.zeros((N * 4, N * 4, 4))
for i, s in enumerate(S[:16]): A[(i // 4) * N:(i // 4 + 1) * N, (i % 4) * N:(i % 4 + 1) * N] = s
a = (A * 255).clip(0, 255).astype(np.uint8); im = Image.fromarray(a); im.save('public/assets/fx_hi.png', optimize=True); im.resize((512, 512), Image.LANCZOS).save('public/assets/fx_lo.png', optimize=True)
# ---- decals: colour in RGB, opacity in A
N = 128; yy, xx = np.mgrid[0:N, 0:N] / (N - 1) * 2 - 1; rr = np.hypot(xx, yy); ang = np.arctan2(yy, xx); D = []
def col(c): return np.ones((N, N, 3)) * np.array(c)
def layer(base, c, a): return base[0] * (1 - a[..., None]) + col(c) * a[..., None], np.maximum(base[1], a)
def hole(dust, core, chip=.5, r=.16):
    n = fb(N, 5, 4); b = (col(dust), np.zeros((N, N))); b = layer(b, dust, sm(chip + .18, chip - .12, rr + n * .42) * .92); b = layer(b, [v * .55 for v in dust], sm(chip * .75, chip * .55, rr + n * .5) * .7); return layer(b, core, sm(r + .07, r, rr + n * .08))
D += [hole((.74, .72, .67), (.05, .05, .05)), hole((.78, .74, .66), (.06, .05, .05), .62, .19)]; n = fb(N, 6, 4)
b = (col((.62, .62, .62)), np.zeros((N, N))); b = layer(b, (.60, .60, .60), sm(.42, .32, rr + n * .08)); b = layer(b, (.22, .21, .20), sm(.32, .26, rr) * .9); D.append(layer(b, (.01, .01, .01), sm(.22, .18, rr)))                         # metal
b = (col((.62, .46, .28)), np.zeros((N, N))); b = layer(b, (.66, .50, .32), sm(.5, .3, np.hypot(xx * .7, yy * 2.1) + n * .5)); D.append(layer(b, (.05, .03, .02), sm(.2, .14, rr + n * .1)))                                               # wood
cr = np.zeros((N, N))
for k in range(13): t = k / 13 * 6.283 + rng.uniform(-.2, .2); cr = np.maximum(cr, np.exp(-((((ang - t + np.pi + np.interp(rr, [0, 1], [0, .25]) * np.sin(rr * 9 + k)) % 6.283) - np.pi) * rr * 42) ** 2) * sm(rng.uniform(.6, 1), .2, rr))
for q in (.28, .5): cr = np.maximum(cr, .7 * np.exp(-((rr + n * .06 - q) * 42) ** 2))
b = (col((.93, .96, .97)), cr * .85); D.append(layer(b, (.02, .02, .02), sm(.13, .09, rr)))                                                    # glass
b = (col((.22, .16, .10)), np.zeros((N, N))); D.append(layer(b, (.20, .14, .09), sm(.55, .12, rr + n * .4) * .85))                                # earth
for k in range(2): n = fb(N, 4, 5); ray = .035 * np.sin(ang * 17 + fb(N, 3, 2) * 9); a = sm(1.0, .18, rr + n * .55 + ray) * .94; D.append((col((.035, .030, .026)) + np.clip(n, 0, 1)[..., None] * .06, a))                                       # scorch
for k in range(3):                                                                                                                         # blood
    n = fb(N, 5, 4); a = sm(.50, .42, rr + n * .55)
    for i in range(26): t = rng.uniform(0, 6.28); q = rng.uniform(.35, .92); s = rng.uniform(.015, .07); a = np.maximum(a, np.clip(2 - 2 * np.hypot(xx - np.cos(t) * q, yy - np.sin(t) * q) / s, 0, 1))
    D.append((col((.20, .010, .010)) * (1 + n[..., None] * .4), np.clip(a, 0, 1) * .93))
D.append((col((.03, .03, .03)), sm(.9, .3, rr + fb(N, 4, 4) * .4) * .8))                                                                     # oil
w = np.abs(xx); a = sm(.95, .8, w) * (.45 + .45 * (np.sin(yy * np.pi * 8) > -.1)) * (.6 + fb(N, 8, 3) * .5); D.append((col((.16, .12, .08)), np.clip(a, 0, 1) * .7))                                                                             # track
A = np.zeros((N * 4, N * 4, 4))
for i, (c, a) in enumerate(D[:16]): A[(i // 4) * N:(i // 4 + 1) * N, (i % 4) * N:(i % 4 + 1) * N, :3] = c; A[(i // 4) * N:(i // 4 + 1) * N, (i % 4) * N:(i % 4 + 1) * N, 3] = a
Image.fromarray((A * 255).clip(0, 255).astype(np.uint8)).save('public/assets/decals.png', optimize=True)
