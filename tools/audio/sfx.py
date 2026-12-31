"""Every sound effect in the game, synthesised from scratch. Run: python tools/audio/sfx.py [filter]"""
import sys, concurrent.futures as cf, zlib
import numpy as np
import dsp
from dsp import *

# ---------------------------------------------------------------- weapons
def cut(x, sec): return fade(x[:n(sec)], 0, sec * .6)
def gun(crack=1.0, body=1.0, thump=1.0, f=1.0, dur=2.2, mech=.35, tail=.35, bright=1.0, sec=.75, drive=2.6, act=(.028, .055)):
    v = 1 + R.uniform(-.05, .05); f *= v
    blast = lp(friedlander(.03, dur / 1000), 9000 * bright); nose = hp(noise(.02) * dec(.02, .0018), 1800) * .9
    hi = bp(noise(.16) * dec(.16, .011), 1800 * f, 9000 * bright) * 1.3; mid = bp(noise(.3) * dec(.3, .034), 380 * f, 2100 * f) * 1.9; lo = lp(noise(.4) * dec(.4, .060), 260 * f, 3) * 5.5; th = sweep(.28, 210 * f, 46 * f, .022) * dec(.28, .062) * 1.9
    x = mix(sec, (blast, 0, 2.2 * crack), (nose, 0, crack), (hi, .0006, .8 * crack), (mid, .001, body), (lo, .002, thump), (th, .001, thump)); x = sat(x, drive)
    fs = [R.uniform(1500, 2100), R.uniform(2600, 3400), R.uniform(4100, 5200), R.uniform(6200, 7600)]; c = ring(.07, fs, [.012, .009, .007, .004], [1, .8, .6, .4]) + hp(noise(.07) * dec(.07, .004), 3000) * .6
    x = mix(sec, (x, 0, 1), (c, act[0], mech * .16), (c[::1] * .8, act[1], mech * .13)); tl = air(sec, .16, 2600, 260); x = mix(sec, (x, 0, 1), (tl, .012, tail * .22), (lp(cut(x, .12), 1500), .071, tail * .11), (lp(cut(x, .12), 1000), .128, tail * .08)); return fade(norm(x, .92), 0, .12)
def dist(f=1.0, sec=1.7, thump=1.0, tau=.42):
    x = mix(sec, (lp(noise(.12) * dec(.12, .012), 1500 * f), 0, 1.6), (lp(noise(.3) * dec(.3, .05), 420 * f, 3), .002, 4.5 * thump), (sweep(.3, 150 * f, 48, .03) * dec(.3, .07), 0, .9 * thump)); e = [(R.uniform(.09, .16), .32), (R.uniform(.22, .34), .22), (R.uniform(.42, .60), .13)]; x = echoes(x, sec, e, 900); x = mix(sec, (x, 0, 1), (air(sec, tau, 900, 150), .01, .30)); return fade(norm(sat(x, 1.4), .85), 0, .3)
def gtail(sec=2.4, tau=.55, f=1.0): x = air(sec, tau, 1500 * f, 170 * f); b = lp(noise(.05) * dec(.05, .01), 1200); return fade(norm(mix(sec, (x, 0, 1), (b, .14, 1.2), (b, .31, .8), (b, .52, .5)), .6), .01, .5)
def cannon(f=1.0, sec=2.6):
    b = lp(friedlander(.05, 7), 5000); x = mix(sec, (b, 0, 3), (hp(noise(.05) * dec(.05, .006), 1200), 0, 1.8), (bp(noise(.7) * dec(.7, .08), 200 * f, 1500 * f), .001, 3.2), (lp(noise(1.2) * dec(1.2, .20), 170 * f, 3), .002, 11), (sweep(1, 130 * f, 26 * f, .06) * dec(1, .24), 0, 4)); x = sat(x, 2.4); x = mix(sec, (x, 0, 1), (air(sec, .62, 1100, 110), .02, .34), (lp(cut(x, .3), 500), .22, .12), (lp(cut(x, .3), 380), .47, .07)); return fade(norm(x, .97), 0, .5)
def auto_cannon(sec=.9): x = gun(1.0, 1.4, 1.7, .62, 3.4, .8, .6, .85, sec, 3.0, (.05, .09)); return norm(x, .95)
def launcher(sec=2.0): w = bp(noise(sec) * dec(sec, .32, .03), 260, 3200); return fade(norm(sat(mix(sec, (gun(.8, 1.3, 1.5, .55, 5, 0, .5, .8, 1.2), 0, 1), (w, .03, .9), (lp(noise(sec) * dec(sec, .5, .1), 420), .05, 1.4)), 1.6), .95), 0, .4)
def brrt():
    sec = 4.6; x = np.zeros(n(sec)); g = [lp(gun(1, 1.6, 1.8, .5, 5, 0, .2, .6, .2), 2400) for _ in range(4)]; k = 0
    for i in range(int(2.1 * 65)): x += mix(sec, (g[i % 4], .25 + i / 65 + R.uniform(-.0008, .0008), .5 * min(1, i / 8 + .3)))
    q = t(sec); hum = np.sign(np.sin(2 * np.pi * 65 * q)) * ((q > .25) & (q < 2.4)); x = sat(x + lp(hum, 800) * .5, 1.5); return fade(norm(mix(sec, (x, 0, 1), (air(2.2, .7, 1200, 140), 2.36, .55), (lp(x, 700), .19, .25)), .97), .02, .8)
def brrt_far(): x = lp(brrt(), 900); return norm(x, .8)
def explosion(size=1.0, sec=3.4, dirt=1.0):
    f = 1 / size ** .5; x = mix(sec, (lp(friedlander(.08, 9 * size), 6000), 0, 3.5), (hp(noise(.08) * dec(.08, .008), 900), 0, 1.6), (bp(noise(1.4) * dec(1.4, .13 * size), 140 * f, 1300 * f), 0, 3.4), (lp(noise(2.2) * dec(2.2, .34 * size), 130 * f, 3), .003, 15), (sweep(1.6, 95 * f, 22, .11 * size) * dec(1.6, .36 * size), 0, 4.5)); x = sat(x, 2.7)
    cr = np.zeros(n(sec)); 
    for _ in range(int(90 * dirt)): i = R.exponential(.5) + .08; cr += mix(sec, (bp(noise(.03) * dec(.03, .004), *sorted(R.uniform(500, 5000, 2) + [0, 300])), i, R.uniform(.05, .35) * np.exp(-i * .9)))
    return fade(norm(mix(sec, (x, 0, 1), (cr, 0, .5 * dirt), (air(sec, .7 * size, 900, 100), .03, .42), (lp(cut(x, .4), 420), .26, .14)), .97), 0, .7)
def boom_far(sec=4.2): x = mix(sec, (lp(noise(2.6) * dec(2.6, .42, .012), 150, 3), 0, 10), (sweep(1.4, 70, 24, .2) * dec(1.4, .4, .01), 0, 2.2), (lp(noise(.3) * dec(.3, .05, .004), 600), 0, 1.4)); return fade(norm(mix(sec, (sat(x, 1.3), 0, 1), (air(sec, 1.1, 500, 90), .1, .45), (lp(cut(x, .7), 200), .6, .25)), .9), 0, 1.2)
def incoming(): sec = 1.35; q = t(sec); f = 1900 * np.exp(-q * .95); w = np.sin(2 * np.pi * np.cumsum(f * (1 + .012 * np.sin(q * 60))) / SR); x = (w * .5 + bp(noise(sec), 700, 3000) * .7) * (q / sec) ** 2.2; return fade(norm(x, .7), .05, .01)
def whoosh(sec, a, b, peak=.4, g=.6): q = t(sec) / sec; e = np.exp(-((q - peak) / .17) ** 2); return fade(norm(bp(noise(sec), a, b) * e, g), .01, .05)
def flyby(): sec = 7; q = t(sec); d = np.sqrt(1 + ((q - 3.0) * 2.6) ** 2); e = 1 / d ** 1.4; x = lp(noise(sec), 900) * 1.6 + bp(noise(sec), 900, 4200) * np.clip(1.5 / d, 0, 1) * .6; f = 420 - 180 / (1 + np.exp(-(q - 3.05) * 4)); wh = np.sin(2 * np.pi * np.cumsum(f * 2.2) / SR) * .12; return fade(norm(sat((x + wh) * e, 1.4), .95), .6, 1.2)

# ---------------------------------------------------------------- impacts
def imp_soft(lpf=2600, g=1.0): return fade(norm(mix(.34, (lp(noise(.12) * dec(.12, .012), lpf), 0, 1.4), (lp(noise(.2) * dec(.2, .03), 420), 0, 2.4), (bp(noise(.3) * dec(.3, .06, .01), 1500, 6000), .01, .18 * g)), .8), 0, .06)
def imp_hard(): return fade(norm(mix(.4, (hp(noise(.03) * dec(.03, .003), 1500), 0, 1.4), (bp(noise(.15) * dec(.15, .014), 700, 5200), 0, 1.6), (lp(noise(.1) * dec(.1, .014), 500), 0, 1.4), *[(hp(noise(.02) * dec(.02, .002), 2500), R.uniform(.05, .3), R.uniform(.05, .22)) for _ in range(8)]), .8), 0, .06)
def imp_metal(big=1.0): b = R.uniform(.8, 1.25) / big; return fade(norm(mix(.55 * big + .1, (hp(noise(.02) * dec(.02, .0015), 2000), 0, 1.2), (ring(.55 * big, [820 * b, 1380 * b, 2310 * b, 3570 * b, 5200 * b], [.07 * big, .055 * big, .04, .025, .015], [1, .8, .7, .5, .3]), 0, .6), (lp(noise(.06) * dec(.06, .01), 900), 0, 1)), .8), 0, .06)
def ricochet(): sec = R.uniform(.5, .8); q = t(sec); f0 = R.uniform(2600, 4600); f = f0 * np.exp(-q * R.uniform(.8, 2.0)) * (1 + .02 * np.sin(q * R.uniform(120, 260))); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * dec(sec, .16, .004) + bp(noise(sec), 2400, 6000) * dec(sec, .1, .004) * .5; return fade(norm(mix(sec, (x, 0, .6), (imp_hard(), 0, .4)), .7), 0, .08)
def imp_wood(): return fade(norm(mix(.3, (hp(noise(.02) * dec(.02, .002), 1200), 0, .8), (ring(.2, [310 * R.uniform(.8, 1.3), 640, 1130, 1810], [.03, .022, .014, .008], [1, .8, .5, .3]), 0, 1), (bp(noise(.2) * dec(.2, .018), 500, 3500), 0, .9)), .8), 0, .05)
def imp_flesh(): return fade(norm(mix(.26, (lp(noise(.1) * dec(.1, .016), 900), 0, 2), (sweep(.14, 210, 70, .02) * dec(.14, .035), 0, 1.0), (bp(noise(.1) * dec(.1, .012, .002), 1200, 3600), .004, .5)), .8), 0, .05)
def glass():
    sec = 1.0; p = [(hp(noise(.04) * dec(.04, .006), 2500), 0, 1.2)]
    for _ in range(38): at = R.exponential(.14); p.append((ring(.14, [R.uniform(2800, 9000), R.uniform(3500, 11000)], [.02, .012], [1, .6]), at, R.uniform(.08, .4) * np.exp(-at * 2.2)))
    return fade(norm(mix(sec, *p), .75), 0, .15)
def whiz(big=False): sec = .16 if not big else .26; c = friedlander(.006, .5 if not big else .9); return fade(norm(mix(sec, (hp(np.concatenate([c, -c * .5]), 700), 0, 1.6), (hp(noise(sec) * dec(sec, .018 if not big else .03), 2000), 0, .8), (bp(noise(sec) * dec(sec, .05, .008), 700, 2600), .004, .45)), .85), 0, .05)
def hitarm(pen): return fade(norm(mix(1.3, (imp_metal(2.4 if pen else 1.6), 0, 1), (ring(1.2, [118, 187, 263, 402, 655], [.28, .22, .2, .13, .08], [1, .9, .7, .6, .4]), 0, .8), (lp(noise(.4) * dec(.4, .06), 300), 0, 3 if pen else 1.2), (explosion(.3, .9, .2), 0, .6 if pen else 0)), .92), 0, .3)

# ---------------------------------------------------------------- feet, hands and gear
def step(kind):
    a = dict(sand=(1500, .035, .25, 0), concrete=(4200, .010, .8, 0), metal=(5000, .010, .7, 1), wood=(2200, .014, .6, 2))[kind]; sec = .32; v = R.uniform(.85, 1.15); heel = mix(sec, (lp(noise(.1) * dec(.1, a[1] * v, .002), a[0] * v), 0, 1), (lp(noise(.1) * dec(.1, .016), 190), 0, 2.6)); toe = bp(noise(.12) * dec(.12, a[1] * 1.4, .008), 500, a[0] * 1.8) * .45
    x = mix(sec, (heel, 0, 1), (toe, R.uniform(.07, .10), .8)); grit = np.zeros(n(sec))
    for _ in range(14 if kind == 'sand' else 6): grit += mix(sec, (bp(noise(.012) * dec(.012, .0016), 2200, 7500), R.uniform(0, .17), R.uniform(.05, .3)))
    x += grit * (.7 if kind == 'sand' else .35)
    if a[3] == 1: x += mix(sec, (ring(.25, [430 * v, 910 * v, 1620 * v], [.06, .04, .03], [1, .6, .5]), 0, .35))
    if a[3] == 2: x += mix(sec, (ring(.15, [170 * v, 330 * v], [.03, .02]), 0, .6))
    x += mix(sec, (bp(noise(.2) * dec(.2, .05, .03), 900, 3200), .03, .08)); return fade(norm(x, .6), .001, .06)
def click(fs, tau=.008, nz=.5, sec=.12): return fade(norm(mix(sec, (ring(sec, fs, [tau] * len(fs)), 0, 1), (hp(noise(.02) * dec(.02, .0018), 1800), 0, nz * 2)), .6), 0, .02)
def cloth(sec=.3, g=.3): return fade(norm(bp(noise(sec), 700, 3600) * lfo(sec, 26, .1, 1) * np.sin(np.linspace(0, np.pi, n(sec))), g), .02, .05)
def magout(): return fade(mix(.42, (click([1900, 3300, 5100]), .02, .8), (cloth(.25), .05, .5), (click([700, 1450, 2300], .014), .16, .55)), 0, .05)
def magin(): return fade(mix(.42, (cloth(.2), 0, .4), (click([620, 1250, 2100], .016), .10, .7), (click([1500, 2700, 4600], .009), .17, 1)), 0, .05)
def bolt(): return fade(mix(.46, (click([1300, 2600, 4100], .012), .02, .7), (bp(noise(.1) * dec(.1, .03, .02), 1500, 5200), .03, .16), (click([980, 2050, 3600, 5600], .016), .18, 1.1), (ring(.2, [2200, 3700], [.04, .03]), .18, .10)), 0, .06)
def belt(): return fade(mix(1.0, *[(click([R.uniform(1800, 2600), R.uniform(3200, 5200)], .009), .05 + i * .07 + R.uniform(-.015, .015), R.uniform(.3, .6)) for i in range(9)], (click([520, 1100, 1900], .03), .82, 1)), 0, .06)
def cover(): return fade(mix(.4, (click([430, 890, 1700, 3100], .03), .04, 1), (cloth(.2), 0, .3)), 0, .06)
def casing(): f = R.uniform(4200, 5600); return fade(norm(mix(.5, *[(ring(.12, [f, f * 1.52, f * 2.1], [.018, .012, .008], [1, .7, .4]), at, g) for at, g in [(0, 1), (R.uniform(.09, .13), .55), (R.uniform(.19, .25), .3), (R.uniform(.28, .33), .16)]]), .4), 0, .06)
def rip(): return fade(norm(mix(1.5, (bp(noise(.35), 1500, 6500) * lfo(.35, 90, .2, 1), .1, .9), (cloth(.5, 1), .5, .5), (cloth(.4, 1), 1.0, .6)), .45), .02, .1)
def heart(): return fade(norm(lp(mix(1.0, (sweep(.2, 80, 42, .03) * dec(.2, .06, .006), 0, 1), (sweep(.2, 70, 38, .03) * dec(.2, .05, .006), .22, .7)), 160), .85), 0, .1)
def ringing(): sec = 5; q = t(sec); return fade((np.sin(2 * np.pi * 4180 * q) * .5 + np.sin(2 * np.pi * 5230 * q) * .25 + np.sin(2 * np.pi * 3610 * q) * .2) * np.exp(-q / 1.5) * .5, .04, .6)
def breath(): sec = 1.7; q = t(sec); e = np.exp(-((q - .4) / .22) ** 2) + .9 * np.exp(-((q - 1.15) / .26) ** 2); return fade(norm(bp(noise(sec), 500, 2600) * e, .4), .05, .1)

# ---------------------------------------------------------------- vehicles (loops)
def engine(rpm, cyl, rough, lpf, sec=3.2, whine=0.0, clat=.3):
    q = t(sec); k = round(rpm / 60 * sec) / sec; ph = 2 * np.pi * k * q; x = np.zeros(len(q)); fire = k * cyl / 2
    for h in range(1, 26): f = round(fire * h / 2 * sec) / sec; x += np.sin(2 * np.pi * f * q + R.random() * 6.28) / h ** (1.0 if h % 2 == 0 else 1.35)
    p = (1 + rough * np.sin(ph / 2 + 1) + rough * .6 * np.sin(ph + 2)); pulse = np.abs(np.sin(np.pi * fire * q)) ** 9; nz = bp(noise(sec + .35), 150, 2400); nz = np.resize(loop(nz, .35), len(q)); x = lp(np.tile(x * p, 2), lpf)[len(q):] + nz * pulse * clat * 2.4 + lp(np.tile(nz, 2), 220)[len(q):] * 1.2
    if whine: x += sum(np.sin(2 * np.pi * round(w * sec) / sec * q) * a for w, a in [(whine, .20), (whine * 1.51, .11), (whine * 2.03, .07)]) * (1 + .1 * nz)
    return norm(sat(x, 1.2), .7)
def turbine(f, sec=3.2): q = t(sec); L = lambda x: loop(x, .35)[:len(q)]; w = sum(np.sin(2 * np.pi * round(f * a * sec) / sec * q + .4 * np.sin(2 * np.pi * round(3 * sec) / sec * q)) * b for a, b in [(1, .3), (1.33, .16), (2.0, .16), (2.71, .1), (4.02, .05)]); return norm(w * .55 + L(bp(noise(sec + .35), 300, 5200)) * .55 + L(lp(noise(sec + .35), 170)) * 3.4, .7)
def tracks(sec=2.4):
    k = 26; x = np.zeros(n(sec) * 2)
    for i in range(k): 
        c = mix(.2, (ring(.18, [R.uniform(300, 420), R.uniform(800, 1000), R.uniform(1700, 2300), 3300], [.03, .02, .012, .006], [1, .8, .5, .3]), 0, .5), (bp(noise(.1) * dec(.1, .012), 400, 3600), 0, .8), (lp(noise(.15) * dec(.15, .03), 180), 0, 2)); at = n(sec) * i // k
        for o in (0, n(sec)): m = min(len(c), len(x) - at - o); x[at + o:at + o + m] += c[:m] * R.uniform(.7, 1)
    y = x[n(sec):]; y += loop(bp(noise(sec + .35), 200, 2600), .35)[:len(y)] * .16; return norm(y, .65)
def turret(sec=1.6): q = t(sec); f = round(210 * sec) / sec; x = np.sign(np.sin(2 * np.pi * f * q)) * .3 + np.sin(2 * np.pi * f * 3 * q) * .4 + np.sin(2 * np.pi * f * 5 * q) * .2; return norm(lp(np.tile(x, 2), 1900)[len(q):] + loop(bp(noise(sec + .35), 600, 2600), .35)[:len(q)] * .22, .4)
def heli(sec=2.0):
    k = 10; x = np.zeros(n(sec) * 2)
    for i in range(k):
        c = mix(.28, (lp(noise(.2) * dec(.2, .035, .008), 260, 2), 0, 5), (sweep(.2, 95, 45, .05) * dec(.2, .06, .006), 0, 1.6), (bp(noise(.15) * dec(.15, .02, .004), 500, 2300), .004, .5)); at = n(sec) * i // k
        for o in (0, n(sec)): m = min(len(c), len(x) - at - o); x[at + o:at + o + m] += c[:m]
    y = x[n(sec):]; q = t(sec); return norm(y + loop(bp(noise(sec + .35), 250, 1800), .35)[:len(y)] * .4 + np.sin(2 * np.pi * round(740 * sec) / sec * q) * .06, .8)
def jet(sec=4): x = noise(sec + .5); y = lp(x, 420) * 2.2 + bp(x, 420, 2600) * .7; q = t(sec + .5); y += np.sin(2 * np.pi * 1180 * q) * .05 + np.sin(2 * np.pi * 1740 * q) * .035; return norm(loop(y, .5), .7)

# ---------------------------------------------------------------- places (loops, stereo-safe mono)
def wind(sec=14, lo=140, hi=620, gust=.6): x = noise(sec + 2); a = lp(x, lo, 2) * 2.6; b = bp(x, lo, hi) * lfo(sec + 2, .9, .2, 1) * 1.3; c = bp(x, 900, 2600) * lfo(sec + 2, 1.4, 0, 1) ** 2 * .22; return norm(loop((a + b + c) * lfo(sec + 2, .5, 1 - gust, 1), 2), .55)
def battle(sec=22):
    x = np.zeros(n(sec + 3)); e = [lp(dist(R.uniform(.6, .9)), 800) for _ in range(5)] + [lp(boom_far(), 260) for _ in range(3)]
    for _ in range(16): 
        at = R.uniform(0, sec); g = R.uniform(.1, .35)
        for i in range(R.integers(2, 9)): x += mix(sec + 3, (e[R.integers(0, 5)], at + i * .11, g * .5))
    for _ in range(9): x += mix(sec + 3, (e[5 + R.integers(0, 3)], R.uniform(0, sec), R.uniform(.35, 1)))
    return norm(loop(x + lp(noise(sec + 3), 110) * .05, 3), .6)
def voice_like(sec, f0, form, vib=5.5):
    q = t(sec); f = f0 * (1 + .012 * np.sin(2 * np.pi * vib * q + R.random() * 6)) * (1 + lfo(sec, 3, -.02, .02)); ph = 2 * np.pi * np.cumsum(f) / SR; src = sum(np.sin(ph * h + R.random() * 6) / h for h in range(1, int(4800 / f0))); return sum(bp(src, c * .86, c * 1.16, 1) * a for c, a in form)
AH = [(760, 1), (1180, .7), (2600, .28), (3400, .15)]; EH = [(560, 1), (1750, .6), (2500, .3)]; OH = [(480, 1), (860, .7), (2500, .16)]
def crowd(sec=14, k=150, excite=1.0, chant=False):
    x = np.zeros(n(sec + 1.5)); bank = [voice_like(1.4, R.uniform(105, 330) * (1 + .25 * excite), [AH, EH, OH][R.integers(0, 3)]) * np.sin(np.linspace(0, np.pi, n(1.4))) ** .7 for _ in range(26)]
    for _ in range(int(k * sec / 5)): b = bank[R.integers(0, len(bank))]; s = b[::1] if R.random() < .5 else signal.resample(b, int(len(b) * R.uniform(.8, 1.25))); x += mix(sec + 1.5, (s, R.uniform(0, sec), R.uniform(.05, .4)))
    x += bp(noise(sec + 1.5), 500, 3400) * lfo(sec + 1.5, 2, .5, 1) * np.abs(x).max() * .10 * excite; wh = np.zeros(len(x))
    for _ in range(int(sec * .9 * excite)): d = R.uniform(.3, .8); q = t(d); f = R.uniform(1900, 3100) * (1 + .15 * np.sin(q / d * 3.1)); wh += mix(sec + 1.5, (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.linspace(0, np.pi, len(q))), R.uniform(0, sec), .08))
    x = norm(x) + wh * .5; return norm(loop(room(x, sec + 1.5, .8, 4200, .5), 1.5), .7)
def applause(sec=8):
    x = np.zeros(n(sec + 1)); c = [bp(noise(.05) * dec(.05, .007), R.uniform(700, 1100), R.uniform(2200, 3800)) for _ in range(14)]
    for _ in range(70):
        p = R.uniform(.17, .27); at = R.uniform(0, p)
        while at < sec + .9: k = n(at + R.normal(0, .008) + .01); b = c[R.integers(0, 14)]; m = min(len(b), len(x) - k); x[k:k + m] += b[:m] * R.uniform(.2, 1); at += p
    return norm(loop(room(x, sec + 1, .7, 5000, .4), 1), .6)
def fireloop(sec=6):
    x = lp(noise(sec + .8), 380) * lfo(sec + .8, 7, .5, 1) * 1.8 + bp(noise(sec + .8), 500, 2200) * lfo(sec + .8, 9, .1, .5) * .6
    for _ in range(int(sec * 22)): x += mix(sec + .8, (hp(noise(.02) * dec(.02, .0018), 1400), R.uniform(0, sec + .7), R.uniform(.3, 2.2)))
    return norm(loop(x, .8), .6)
def marching(sec=4):
    """Hundreds of boots, two steps a second."""
    x = np.zeros(n(sec) * 2 + n(1)); 
    for i in range(16):
        for _ in range(34): x += mix(len(x) / SR, (step('concrete'), i * .5 + abs(R.normal(0, .018)), R.uniform(.05, .3)))
        x += mix(len(x) / SR, (lp(noise(.2) * dec(.2, .03), 150), i * .5 + .012, 3.0))
    return norm(room(x, len(x) / SR, .6, 4000, .35)[n(sec):n(sec) * 2], .75)
def alarm(sec=4): q = t(sec); f = 420 + 380 * (.5 - .5 * np.cos(2 * np.pi * q / 4)); x = sat(np.sin(2 * np.pi * np.cumsum(f) / SR), 3); return norm(room(lp(x, 2600), sec, .9, 2400, .5), .5)

# ---------------------------------------------------------------- Round 2: nights, water, the strike, and one afternoon in Detroit
def nuke():
    sec = 13; q = t(sec); x = mix(sec, (lp(friedlander(.5, 60), 2400), 0, 3), (lp(noise(12) * dec(12, 2.6, .02), 90, 3), 0, 26), (bp(noise(9) * dec(9, 1.3, .03), 70, 900), .01, 5), (sweep(8, 60, 13, 1.4) * dec(8, 2.6), 0, 6), (hp(noise(.5) * dec(.5, .05), 600), 0, 1.6)); x = sat(x, 3.2); cr = np.zeros(n(sec))
    for _ in range(90): cr += mix(sec, (bp(noise(.1) * dec(.1, .02), 300, 3000), R.exponential(1.8) + .1, R.uniform(.02, .22)))
    return fade(norm(x + cr * np.exp(-q / 5) + lp(noise(sec), 60, 3) * np.exp(-q / 7) * 5, .98), 0, 3)
def storm(sec=12): x = noise(sec + 2); a = lp(x, 180, 2) * 3; b = bp(x, 300, 1500) * lfo(sec + 2, 1.1, .35, 1) * 1.5; c = bp(noise(sec + 2), 1500, 6000) * lfo(sec + 2, 2.4, .1, 1) * .5; return norm(loop(a + b + c, 2), .75)
def geiger(rate, sec=6):
    x = np.zeros(n(sec) * 2); at = 0
    while at < sec: k = n(at); c = click([3300, 5200], .0012, .9, .012); [x.__setitem__(slice(k + o, k + o + len(c)), x[k + o:k + o + len(c)] + c * .8) for o in (0, n(sec)) if k + o + len(c) < len(x)]; at += R.exponential(1 / rate)
    return norm(x[n(sec):], .5)
def crickets(sec=9):
    x = np.zeros(n(sec + 1))
    for f, r, g, d in ((4300, 1.9, .5, .03), (4850, 1.4, .3, .04), (3900, 2.6, .22, .025)):
        at = R.uniform(0, .5)
        while at < sec + .7:
            for i in range(4): x += mix(sec + 1, (np.sin(2 * np.pi * f * t(d)) * np.sin(np.linspace(0, np.pi, n(d))), at + i * d * 1.5, g * R.uniform(.7, 1)))
            at += 1 / r * R.uniform(.85, 1.2)
    return norm(loop(x + lp(noise(sec + 1), 300) * .05, 1), .3)
def sea(sec=14):
    x = noise(sec + 2); y = lp(x, 260) * 2.2 * lfo(sec + 2, .5, .4, 1) + bp(x, 400, 3000) * lfo(sec + 2, .7, .02, .5) ** 1.5
    for _ in range(int(sec * 3)): d = R.uniform(.08, .3); y += mix(sec + 2, (bp(noise(d) * np.sin(np.linspace(0, np.pi, n(d))), 500, 2600), R.uniform(0, sec + 1.4), R.uniform(.1, .6)))
    return norm(loop(y, 2), .55)
def under(sec=8): x = lp(noise(sec + 1), 220, 3) * 3; b = np.zeros(n(sec + 1)); [b.__iadd__(mix(sec + 1, (sweep(.12, 300, R.uniform(600, 1100), -.12 if False else .08) * dec(.12, .03, .01), R.uniform(0, sec), R.uniform(.05, .25)))) for _ in range(26)]; return norm(loop(x + b, 1), .6)
def splash(big=1.0): sec = .9 + big * .6; return fade(norm(mix(sec, (lp(noise(.3) * dec(.3, .05 * big, .004), 700), 0, 2.4 * big), (bp(noise(sec) * dec(sec, .16 * big + .08, .03), 600, 5200), .02, 1), *[(sweep(.09, 500, R.uniform(900, 1700), .05) * dec(.09, .02, .008), R.uniform(.1, sec - .2), R.uniform(.05, .22)) for _ in range(14)]), .8), 0, .3)
def boat(sec=2.4): x = engine(2300, 6, .18, 1500, sec, clat=.35); w = loop(bp(noise(sec + .4), 300, 3200) * lfo(sec + .4, 5, .5, 1), .4); return norm(x[:len(w)] + w[:len(x)] * .5, .75)
def ship(sec=4): return norm(lp(engine(260, 8, .22, 420, sec, clat=.2), 500)[:n(sec)] + lp(noise(sec), 90)[:n(sec)] * .4, .6)
def siren(sec=8):
    q = t(sec); f = 330 + 170 * (.5 - .5 * np.cos(2 * np.pi * q / sec)) ** .6; ph = 2 * np.pi * np.cumsum(f) / SR; x = np.sign(np.sin(ph)) * .4 + np.sin(ph) + .4 * np.sin(ph * 1.2); return norm(room(lp(x, 1500), sec, 1.6, 1500, .8), .55)
def horn(): sec = 1.9; q = t(sec); e = np.clip(q / .05, 0, 1) * np.clip((sec - q) / .25, 0, 1); return fade(norm(room(lp(sum(np.sign(np.sin(2 * np.pi * f * q)) for f in (220, 277, 330)) * e, 1900), sec, .5, 2200, .4), .8), .01, .2)
def phone(): return fade(norm(mix(2.4, *[(ring(.05, [1450, 1980, 2900], [.05, .04, .02], [1, .8, .3]) * 1, .0 + i * .045, 1) for i in range(20)]), .45), 0, .3)
def birds(sec=11):
    x = np.zeros(n(sec + 1))
    for _ in range(26):
        at = R.uniform(0, sec); f = R.uniform(2300, 5200); k = R.integers(1, 6); g = R.uniform(.05, .4)
        for i in range(k): d = R.uniform(.05, .13); u = t(d) / d; x += mix(sec + 1, (np.sin(2 * np.pi * np.cumsum(f * (1 + R.uniform(-.25, .25) * np.sin(u * 3))) / SR) * np.sin(u * np.pi) ** 2, at + i * R.uniform(.1, .17), g))
    return norm(loop(x + bp(noise(sec + 1), 200, 900) * .012, 1), .4)
def city(sec=12): x = lp(noise(sec + 2), 300, 2) * lfo(sec + 2, .4, .6, 1); c = np.zeros(n(sec + 2)); [c.__iadd__(mix(sec + 2, (whoosh(2.6, 200, 1200, .5, .6), R.uniform(0, sec - 1), R.uniform(.15, .5)))) for _ in range(5)]; return norm(loop(x * 1.4 + c, 2), .4)
def dog(): return fade(norm(room(mix(1.5, *[(bp(voice_like(.16, 300 * R.uniform(.9, 1.1), [(700, 1), (1500, .8), (2600, .3)]) + noise(.16) * .3, 400, 3200) * np.sin(np.linspace(0, np.pi, n(.16))) ** .5, a, g) for a, g in ((0, 1), (.33, .8), (.95, 1))]), 1.5, .6, 2200, .8), .5), 0, .3)
def powerdown(): sec = 3.4; q = t(sec); f = 118 * np.exp(-np.clip(q - .15, 0, 9) * .9) + 6; h = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-q / 1.1); return fade(norm(mix(sec, (lp(h, 700), 0, 1), (hitarm(False), .02, .8), (bp(noise(.4) * dec(.4, .06), 1500, 7000), 0, 1), (lp(noise(1.4) * dec(1.4, .3), 160), .02, 2.4)), .85), 0, .6)
def hum(sec=6): q = t(sec); R2 = lambda f: round(f * sec) / sec; x = sum(np.sin(2 * np.pi * R2(f) * q + p) * a * (1 + .2 * np.sin(2 * np.pi * R2(m) * q)) for f, a, m, p in ((60, 1, .33, 0), (120, .7, .5, 1), (181, .4, .17, 2), (307, .16, 1, .4), (613, .07, .67, 3), (1226, .03, 1.5, 1))); return norm(x + loop(lp(noise(sec + .5), 400), .5)[:len(x)] * .06, .5)
def drone(sec=2.0): return norm(sum(turbine(f, sec)[:n(sec)] for f in (190, 197, 204)) + sum(np.sin(2 * np.pi * round(f * sec) / sec * t(sec)) * .4 for f in (380, 394, 760)), .5)
def knock(): return fade(norm(mix(1.1, *[(mix(.2, (ring(.18, [170, 320, 610], [.05, .03, .02], [1, .7, .4]), 0, 1), (lp(noise(.05) * dec(.05, .008), 900), 0, 2)), a, g) for a, g in ((0, .9), (.2, 1), (.42, 1))]), .75), 0, .2)
def falcon(): sec = 1.5; q = t(sec); f = 2700 * (1 + .10 * np.sin(q * 5)) * (1 - .12 * q); x = np.sin(2 * np.pi * np.cumsum(f) / SR) + .5 * np.sin(4 * np.pi * np.cumsum(f) / SR); g = (np.sin(2 * np.pi * 5.2 * q) > -.4) * 1.0; return fade(norm(room(lp(x * lp(g, 60) + bp(noise(sec), 2000, 6000) * .12, 7000), sec, .9, 5000, .5), .4), .02, .3)
def collapse(): x = mix(5.5, (explosion(1.4, 4.4, 1.8), 0, 1), *[(imp_hard() if i % 3 else imp_metal(2.6), .3 + R.exponential(.8), R.uniform(.2, .8)) for i in range(46)], (lp(noise(4) * dec(4, .9, .3), 200), .4, 5)); return fade(norm(sat(x, 1.4), .95), 0, 1)
def rain(sec=11):
    x = noise(sec + 2); y = bp(x, 900, 7000) * .55 + bp(x, 250, 900) * .5 * lfo(sec + 2, .5, .6, 1)
    for _ in range(int(sec * 60)): f = R.uniform(700, 3600); y += mix(sec + 2, (ring(.05, [f, f * 1.7], [.008, .004], [1, .4]) * .6 + bp(noise(.05) * dec(.05, .006), 1200, 6000) * .7, R.uniform(0, sec + 1.9), R.uniform(.05, .55)))
    return norm(loop(y, 2), .5)
def tape(sec=5): q = t(sec); w = sum(np.sin(2 * np.pi * round(f * sec) / sec * q) * a for f, a in ((50, .5), (100, .35), (232, .12))); x = norm(w, .3) + loop(hp(noise(sec + .5), 2600), .5)[:len(w)] * .05; [x.__iadd__(mix(sec, (click([1400, 2700], .003, .5, .02), i / 3, .16 * (1 if i % 3 else 1.6)))[:len(x)]) for i in range(int(sec * 3))]; return norm(x, .4)
def cadence(sec=8, solo=True):
    """A street beat, eight beats of it, on a drum that is a little too big for whoever is playing it."""
    x = np.zeros(n(sec) * 2 + n(.6)); one = lambda g: norm(bp(noise(.22) * dec(.22, .04), 700, 6500) + sweep(.22, 235, 175, .02) * dec(.22, .035) * 1.3 + ring(.22, [410, 688], [.03, .02], [.4, .2]), g)
    for k in (0, 1):
        for b in range(16):
            for o, g in (((0, 1), (.5, .5), (.75, .5)) if b % 4 != 3 else ((0, 1), (.25, .45), (.5, .6), (.75, .8))): x += mix(len(x) / SR, (one(1), k * sec + (b + o) * sec / 16 + abs(R.normal(0, .014)), g * R.uniform(.75, 1)))
    return norm(room(x, len(x) / SR, .8, 4200, .3)[n(sec):n(sec) * 2], .7)
def band():
    """The state anthem, without the state: nine players who have kept their places, in the rain, a little behind each other."""
    import music as M
    s = M.Song(88, 64); g = R
    def part(ins, at, l, v, tr, lag, miss):
        for q, d in l:
            if q is not None and g.random() > miss: s.note(ins, at + lag + g.normal(0, .035), M.p(q) + tr, d * g.uniform(.7, .94), v + int(g.normal(0, 9)), 0)
            at += d
    part('trumpet', 0, M.VERSE, 96, -12, 0, .02); part('trumpet', 32, M.CHOR, 104, -12, 0, .03); part('clar', 0, M.VERSE, 80, -12, .09, .10); part('clar', 32, M.CHOR, 84, -12, .10, .08); part('bone', 32, M.CHOR, 92, -24, .07, .12); part('picc', 32, M.CHOR, 70, 0, .05, .3)
    for i, (r, q) in enumerate(M.VC + M.CC):
        for b in range(4):
            if g.random() > .08: s.note('tuba', i * 4 + b + .05, M.p(r + '2') - (0 if b % 2 == 0 else 5), .5, 96, .03)
            if b % 2 and g.random() > .15: s.chord('horn', i * 4 + b + .04, [x + 12 for x in M.triad(r, q, 0, 2 if r in ('F', 'G', 'Bb') else 3)], .4, 70)
    x = M.render(s, dict(trumpet=(.9, .5), clar=(.7, .4), bone=(.7, .4), picc=(.35, .4), tuba=(.9, .3), horn=(.5, .4)), .12, None, 0, .9, 5200).mean(0); L = n(s.sec()); x = x[n(.1):n(.1) + L]
    w = 1 + .0022 * np.sin(2 * np.pi * np.arange(L) / L * 23); k = np.cumsum(w); k = k / k[-1] * (L - 1); return norm(np.interp(k, np.arange(L), x), .75)
def thump(): return fade(norm(mix(1.5, (hitarm(False), 0, .7), (lp(noise(.7) * dec(.7, .09), 170, 2), 0, 5), (sweep(.6, 90, 34, .05) * dec(.6, .15), 0, 2), (bp(noise(1.2) * dec(1.2, .22, .01), 300, 2600), .03, .4)), .95), 0, .3)
# ---------------------------------------------------------------- interface
def blip(f, sec=.09, tau=.02, g=.4, h=.3): return fade(norm(ring(sec, [f, f * 2, f * 3.01], [tau, tau * .6, tau * .4], [1, h, h * .5]), g), .001, .02)
def seq(l, sec, tau=.09, g=.4, h=.35): return fade(norm(room(mix(sec, *[(ring(.6, [f, f * 2, f * 3], [tau, tau * .6, tau * .35], [1, h, h * .4]) * np.clip(t(.6) / .002, 0, 1), at, v) for at, f, v in l]), sec, .5, 6000, .22), g), 0, .2)
def radio(on=True): sec = .16; x = bp(noise(sec), 700, 2900) * np.exp(-t(sec) / (.05 if on else .03)); return fade(norm(mix(sec, (x, 0, 1), (click([1500, 2300], .004, 1, .05), 0, .8), (blip(1900 if on else 1500, .05, .012), .02, .25)), .35), .001, .03)
def static(sec=3): return norm(loop(bp(noise(sec + .4), 500, 3000) * lfo(sec + .4, 30, .6, 1) * lfo(sec + .4, 3, .4, 1), .4), .3)
def fanfare(l, sec):
    x = np.zeros(n(sec))
    for at, f, d in l:
        q = t(d); e = np.clip(q / .03, 0, 1) * np.clip((d - q) / .08, 0, 1); b = np.clip(q / .12, 0, 1); y = sum(np.sin(2 * np.pi * f * h * q * (1 + .001 * np.sin(q * 34))) / h ** (1.9 - .9 * b) for h in range(1, 13)); x += mix(sec, (y * e, at, 1))
    return fade(norm(room(lp(x, 5200), sec, .8, 5200, .4), .6), 0, .3)

PAD = .1  # loops carry a little of themselves on both ends, so the codec cannot spoil the seam
S = {}
def add(name, f, k=1, kbps=48): S[name] = (f, k, kbps)
add('m4', lambda: gun(1.1, .95, .85, 1.12, 1.7, .45, .4, 1.1), 4, 64); add('m249', lambda: gun(1.0, 1.1, 1.0, .98, 2.0, .7, .4, 1.0), 4, 64); add('ak', lambda: gun(1.0, 1.25, 1.25, .84, 2.5, .6, .45, .9), 4, 64); add('carbine', lambda: gun(1.2, .8, .7, 1.24, 1.4, .5, .35, 1.2), 4, 64); add('pkm', lambda: gun(1.0, 1.3, 1.35, .78, 2.7, .7, .5, .9), 4, 64); add('dmr', lambda: gun(1.2, 1.35, 1.5, .72, 3.0, .5, .9, .95, 1.1), 3, 64); add('pistol', lambda: gun(1.1, .8, .7, 1.05, 1.5, .5, .25, 1.0, .5), 3, 64); add('supreme', lambda: gun(1.2, 1.3, 1.6, .68, 3.2, .7, .8, 1.0, 1.0), 3, 64); add('m2', lambda: gun(1.1, 1.5, 1.8, .60, 3.8, .9, .6, .8, .9), 4, 64)
add('c25', auto_cannon, 3, 64); add('aa', lambda: gun(1.1, 1.4, 1.5, .70, 3.0, .6, .5, .9, .7), 3, 64); add('tank', lambda: cannon(1.0), 2, 64); add('tank2', lambda: cannon(.86), 2, 64); add('launcher', launcher, 2, 56); add('supp', lambda: fade(norm(mix(.4, (lp(gun(.4, .6, .6, .8, 2, 0, .1, .5, .4), 1800), 0, .7), (bolt(), .01, .5)), .5), 0, .1), 2)
add('mini', lambda: fade(gun(.9, .9, .55, 1.1, 1.0, .1, .12, 1.05)[:int(.26 * SR)], 0, .12), 5, 64); add('far_rifle', lambda: dist(1.0), 4, 32); add('far_mg', lambda: dist(.8, 1.7, 1.3), 3, 32); add('far_big', lambda: boom_far(), 3, 32); add('tail', gtail, 3, 32); add('tail_big', lambda: gtail(3.6, 1.0, .6), 2, 32); add('brrt', brrt, 1, 64); add('brrt_far', brrt_far, 1, 32)
add('boom', lambda: explosion(1.0), 3, 64); add('boom_s', lambda: explosion(.55, 2.2), 3, 56); add('boom_l', lambda: explosion(1.7, 4.6, 1.4), 2, 64); add('incoming', incoming, 2); add('flyby', flyby, 2, 56); add('debris', lambda: explosion(.3, 1.6, 2.2) * .5, 2)
add('i_sand', imp_soft, 4, 40); add('i_hard', imp_hard, 4, 40); add('i_metal', imp_metal, 4, 40); add('i_wood', imp_wood, 3, 40); add('i_flesh', imp_flesh, 3, 40); add('glass', glass, 2, 48); add('ric', ricochet, 5, 40); add('whiz', whiz, 5, 48); add('whizb', lambda: whiz(True), 2, 48); add('v_pen', lambda: hitarm(True), 2, 56); add('v_hit', lambda: hitarm(False), 3, 56); add('crash', lambda: hitarm(False) * .8, 2); add('crackup', lambda: fade(norm(mix(1.4, *[((imp_wood if i % 2 else imp_hard)(), R.exponential(.12), R.uniform(.3, 1)) for i in range(16)]), .85), 0, .2), 3)
for k in ('sand', 'concrete', 'metal', 'wood'): add('s_' + k, (lambda k: lambda: step(k))(k), 6, 32)
add('magout', magout, 2); add('magin', magin, 2); add('bolt', bolt, 2); add('belt', belt, 1); add('cover', cover, 2); add('casing', casing, 4, 32); add('casing_big', lambda: fade(norm(mix(1.4, *[(ring(.6, [610, 1320, 2210, 3480], [.16, .10, .07, .04], [1, .7, .5, .3]), a, g) for a, g in [(0, 1), (.26, .5), (.44, .3)]]), .6), 0, .2), 1); add('swap', lambda: mix(.4, (cloth(.35, .5), 0, .8), (click([900, 1900], .01), .2, .3)), 2); add('dry', lambda: click([2300, 3900], .004, .8, .08), 1); add('mode', lambda: click([3100, 4700], .003, .6, .06), 1); add('pin', lambda: mix(.4, (click([3400, 5200, 6900], .03), .02, .7), (click([2100, 3300], .008), .22, .6)), 1); add('throw', lambda: mix(.4, (whoosh(.35, 400, 2200, .4, .5), 0, 1), (click([2600, 4100], .02), .02, .5)), 2); add('dress', rip, 1); add('melee', lambda: whoosh(.32, 500, 2600, .35, .6), 2); add('stab', lambda: mix(.4, (imp_flesh(), .02, 1), (cloth(.2), 0, .4)), 2)
add('land', lambda: mix(.4, (step('sand'), 0, 1.2), (cloth(.25, .6), .02, .8), (sweep(.2, 110, 50, .03) * dec(.2, .05), 0, .4)), 2); add('slide', lambda: fade(norm(bp(noise(.9), 500, 3600) * dec(.9, .35, .05) * lfo(.9, 30, .5, 1), .5), .02, .2), 1); add('vault', lambda: mix(.6, (cloth(.4, .6), 0, 1), (step('wood'), .12, .8), (step('sand'), .40, .7)), 2); add('ammo', lambda: mix(.6, (magin(), 0, .8), (click([1500, 2800], .01), .3, .6), (cloth(.3), .1, .5)), 1); add('hatch', lambda: fade(norm(mix(1.0, (ring(.9, [160, 311, 523, 871, 1420], [.22, .16, .1, .07, .04], [1, .8, .7, .5, .4]), .05, 1), (lp(noise(.2) * dec(.2, .03), 400), .05, 2), (click([900, 1700, 3000], .02), 0, .5)), .7), 0, .2), 1); add('breech', lambda: fade(norm(mix(1.7, (cover(), .1, .7), (whoosh(.5, 200, 1200, .6, .5), .5, .6), (ring(.7, [140, 283, 471, 780, 1390], [.16, .12, .09, .06, .04], [1, .9, .7, .6, .4]), .95, 1), (lp(noise(.2) * dec(.2, .03), 350), .95, 2.4), (click([1100, 2300, 3700], .02), 1.25, .8)), .8), 0, .2), 1); add('smokepop', lambda: fade(norm(mix(1.6, (gun(.4, .8, 1.2, .6, 3, 0, .2, .5, .4), 0, .8), (bp(noise(1.5) * dec(1.5, .5, .05), 1200, 5200), .05, .35)), .7), 0, .4), 2)
add('heart', heart, 1, 32); add('ringing', ringing, 1, 32); add('breath', breath, 1, 32)
for nme, f in dict(diesel_lo=lambda: engine(700, 12, .30, 700), diesel_hi=lambda: engine(1750, 12, .16, 1500, clat=.45), turbine_lo=lambda: turbine(520), turbine_hi=lambda: turbine(980), car_lo=lambda: engine(850, 8, .2, 900, clat=.35), car_hi=lambda: engine(2600, 8, .1, 2200, clat=.45), truck_lo=lambda: engine(720, 6, .32, 800, clat=.5), truck_hi=lambda: engine(1900, 6, .2, 1700, whine=1500, clat=.5), tracks=tracks, turret=turret, heli=heli, jet=jet, wind=wind, windhi=lambda: wind(14, 220, 1100, .85), battle=battle, fire=fireloop, static=static, crowd=lambda: crowd(), crowd_wild=lambda: crowd(12, 260, 1.8), applause=applause, marching=marching, alarm=alarm).items(): add('l_' + nme, f, 1, 40)
add('u_hover', lambda: blip(1500, .05, .008, .16, .1), 1, 32); add('u_click', lambda: mix(.12, (blip(900, .1, .02, .35), 0, 1), (click([2400, 3800], .004, .6, .05), 0, .5)), 1, 32); add('u_back', lambda: blip(560, .12, .03, .35), 1, 32); add('u_obj', lambda: seq([(0, 587, .7), (.13, 880, 1)], 1.3), 1); add('u_done', lambda: seq([(0, 587, .7), (.11, 740, .8), (.22, 880, 1), (.22, 1174, .5)], 1.7, .16), 1); add('u_check', lambda: seq([(0, 440, .8), (.12, 659, .8)], 1.2, .14, .28), 1); add('u_fail', lambda: seq([(0, 330, 1), (.2, 311, .9), (.42, 233, 1)], 2, .3, .45, .6), 1); add('u_note', lambda: blip(1174, .16, .05, .3), 1, 32); add('u_bad', lambda: seq([(0, 220, 1), (.12, 208, 1)], .6, .06, .4, .8), 1, 32); add('hit', lambda: fade(norm(mix(.07, (hp(noise(.03) * dec(.03, .002), 2600), 0, 1), (ring(.06, [2700, 4100], [.007, .004]), 0, .5)), .4), 0, .02), 1, 32); add('head', lambda: fade(norm(ring(.16, [3100, 4650, 6200], [.03, .022, .012], [1, .7, .4]), .42), .0005, .03), 1, 32); add('kill', lambda: fade(norm(mix(.2, (ring(.16, [1250, 1880], [.03, .02]), 0, 1), (hp(noise(.03) * dec(.03, .003), 2200), 0, .8), (sweep(.15, 170, 80, .03) * dec(.15, .04), 0, 1)), .5), 0, .04), 1, 32); add('vhit', lambda: fade(norm(ring(.3, [740, 1490, 2230], [.07, .05, .03]), .4), .001, .06), 1, 32); add('vnopen', lambda: fade(norm(ring(.22, [330, 495], [.05, .03]), .35), .001, .05), 1, 32)
add('mark', lambda: seq([(0, 1318, 1), (.06, 1760, .7)], .4, .04, .3), 1, 32); add('radio_on', lambda: radio(True), 2, 32); add('radio_off', lambda: radio(False), 2, 32); add('type', lambda: click([2500, 3700], .003, .7, .05) * .4, 2, 32)
add('nuke', nuke, 1, 80); add('beep', lambda: mix(.22, (blip(2093, .1, .03, .5, .2), 0, 1), (blip(2093, .1, .03, .5, .2), .11, .8)), 1, 32); add('splash', lambda: splash(1.0), 3); add('splash_s', lambda: splash(.35), 3, 40); add('horn', horn, 1); add('phone', phone, 1, 40); add('dog', dog, 2, 40); add('power', powerdown, 1); add('knock', knock, 1, 40); add('falcon', falcon, 2, 40); add('collapse', collapse, 1, 64); add('tap', lambda: mix(.5, (click([1900, 3300], .006), .02, .7), (click([1200, 2600], .01), .22, .7), (blip(1320, .12, .05, .3), .34, 1)), 1, 32)
for nme, f in dict(storm=storm, geiger=lambda: geiger(5), geiger_hi=lambda: geiger(26), crickets=crickets, sea=sea, under=under, boat_lo=lambda: norm(lp(boat(), 900), .7), boat_hi=boat, ship=ship, siren=siren, birds=birds, city=city, hum=hum, drone=drone, rain=rain, tape=tape, snare=cadence).items(): add('l_' + nme, f, 1, 40)
add('l_band', band, 1, 56); add('thump', thump, 2, 48)
# Item 1 of 1: it plays a tune while people wait, and every verse is a little sadder than the last
def verse(k):
    M = {0: [67, 72, 76, 74, 72, 69, 67, 64], 1: [65, 69, 72, 74, 72, 69, 67, 67], 2: [64, 67, 71, 72, 71, 67, 65, 64], 3: [62, 65, 69, 72, 71, 67, 74, 72]}[k]; B = {0: [48, 45], 1: [53, 48], 2: [52, 45], 3: [50, 48]}[k]; h = lambda m: 440 * 2 ** ((m - 69) / 12); sec = 5.2; x = np.zeros(n(sec)); q = .30
    T_ = [0, 1, 2, 3, 4, 5, 6, 8]
    for i, m in zip(T_, M): f = h(m + 12); x += mix(sec, (ring(1.6, [f, f * 2.0, f * 3.01, f * 4.98], [.42, .22, .12, .05], [1, .30, .16, .08]) * np.clip(t(1.6) / .003, 0, 1), .05 + i * q, 1))
    for i, m in zip((0, 4), B):
        for j, o in enumerate((0, 7, 12, 16, 12, 7)): f = h(m + 12 + o); x += mix(sec, (ring(1.0, [f, f * 2, f * 3], [.30, .14, .06], [1, .25, .10]) * np.clip(t(1.0) / .004, 0, 1), .05 + (i + j * .667) * q, .34))
    w = 1 + .0025 * np.sin(2 * np.pi * 5.1 * t(sec)); ix = np.clip(np.cumsum(w) - 1, 0, len(x) - 1); return fade(norm(room(bp(np.interp(ix, np.arange(len(x)), x), 260, 5200), sec, .5, 5200, .16), .55), 0, .5)
def chirp(l, sec, g=.4):
    x = np.zeros(n(sec))
    for at, a, b, d in l: q = t(d); f = a + (b - a) * q / d; y = np.sin(2 * np.pi * np.cumsum(f) / SR); x += mix(sec, ((y + .22 * np.sin(4 * np.pi * np.cumsum(f) / SR)) * np.clip(q / .008, 0, 1) * np.clip((d - q) / .02, 0, 1), at, 1))
    return fade(norm(x, g), 0, .03)
def pour(): sec = 2.2; q = t(sec); f = 480 + 520 * q / sec; g = np.zeros(n(sec)); [g.__iadd__(mix(sec, (ring(.05, [R.uniform(.8, 1.25) * f[min(n(sec) - 1, n(a))]], [.014], [1]), a, R.uniform(.2, .8)))) for a in np.sort(R.uniform(.15, 1.8, 120))]; e = np.clip((q - .1) / .1, 0, 1) * np.clip((1.95 - q) / .2, 0, 1); return fade(norm(mix(sec, (g, 0, 1), (bp(noise(sec), 700, 3600) * e, 0, .25), (bp(noise(sec), 180, 520) * e, 0, .5), (click([2600, 4100], .02), 2.0, .5)), .6), .01, .1)
for i in range(4): add(f'tune{i}', (lambda i: lambda: verse(i))(i), 1, 48)
add('chirp', lambda: chirp([(0, 880, 1320, .09), (.12, 1180, 1760, .11)], .3), 1, 32); add('chirp_sad', lambda: chirp([(0, 990, 780, .16), (.2, 740, 520, .28)], .55), 1, 32); add('chirp_q', lambda: chirp([(0, 880, 860, .10), (.14, 900, 1480, .20)], .4), 1, 32); add('pour', pour, 1, 40)
# the Mint: what a leader sounds like when he is empty, and when he is not
def bong(f=1.0, sec=2.6, tau=.75, g=.95): k = f * R.uniform(.94, 1.06); q = t(sec); w = 1 + .10 * np.sin(2 * np.pi * 5.2 * q) * np.exp(-q / .6); return fade(norm(sat(mix(sec, (ring(sec, [86 * k, 143 * k, 211 * k, 296 * k, 402 * k, 561 * k, 813 * k, 1180 * k], [tau, tau * .9, tau * .8, tau * .6, tau * .42, tau * .28, tau * .16, tau * .08], [1, .9, .8, .65, .5, .35, .25, .18]) * w, 0, 1), (lp(noise(.12) * dec(.12, .014), 700), 0, 1.6), (hp(noise(.03) * dec(.03, .003), 1800), 0, .35)), 1.3), g), 0, .5)
def thunk(): return fade(norm(mix(.5, (lp(noise(.14) * dec(.14, .016), 420, 3), 0, 6), (sweep(.2, 120, 58, .02) * dec(.2, .035), 0, 1.6), (hp(noise(.02) * dec(.02, .0018), 1500), 0, .4), (ring(.12, [410, 733], [.012, .009], [1, .6]), 0, .25)), .85), 0, .1)
def creak(): sec = R.uniform(1.6, 2.3); q = t(sec); f = 95 * R.uniform(.8, 1.3) * (1 + .35 * np.sin(2 * np.pi * R.uniform(.35, .7) * q + R.uniform(0, 6)) + .12 * np.sin(2 * np.pi * 2.3 * q)); s = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)); s = np.diff(s, prepend=0) * R.uniform(.5, 1, n(sec)); b = ring(.4, [240, 415, 690, 1130, 1870], [.05, .04, .03, .02, .012], [1, .9, .7, .5, .3]); x = np.convolve(s, b)[:n(sec)] * np.sin(np.pi * q / sec) ** .7; return fade(norm(sat(mix(sec, (x, 0, 1), (air(sec, .8, 500, 80), 0, .15)), 1.6), .85), .05, .4)
def snap(): sec = 1.6; q = t(sec); tw = np.sin(2 * np.pi * np.cumsum(620 * np.exp(-q * 1.2) * (1 + .05 * np.sin(2 * np.pi * 31 * q))) / SR) * dec(sec, .25, .002); return fade(norm(sat(mix(sec, (hp(friedlander(.01, 1.4), 500), 0, 3), (hp(noise(.05) * dec(.05, .006), 900), 0, 2), (tw, .004, .8), (whoosh(.5, 900, 5200, .3, 1), .03, .7), (imp_metal(1.6), .42, .6)), 1.5), .95), 0, .3)
def ding(): return fade(norm(ring(1.9, [2093, 4186, 5610, 6980], [.55, .30, .16, .08], [1, .45, .25, .12]) + mix(1.9, (click([5200, 7100], .01), 0, .4)), .5), 0, .3)
add('bong', lambda: bong(), 4, 48); add('dong', lambda: bong(2.1, 1.1, .26, .7), 5, 40); add('thunk', thunk, 3, 40); add('creak', creak, 3, 40); add('snap', snap, 1, 48); add('ding', ding, 1, 32)
# a cold diesel: the electric motor strains, the engine coughs twice, and then it catches; and the same engine being told to be quiet
def starter():
    sec = 1.5; q = t(sec); f = np.where(q < .62, 88 + 70 * np.clip(q / .5, 0, 1) + 9 * np.sin(2 * np.pi * 8.5 * q), 0); w = lp(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)), 1500) * np.clip(q / .03, 0, 1) * np.clip((.66 - q) / .05, 0, 1); x = mix(sec, (w, 0, .5), (click([700, 1500, 2600], .02), 0, .6))
    for a, g in ((.40, .5), (.54, .8), (.64, 1), (.72, 1), (.795, 1), (.865, .95), (.93, .9), (.99, .85), (1.05, .8), (1.11, .7), (1.17, .6), (1.23, .5), (1.29, .4), (1.35, .3)): x += mix(sec, (lp(noise(.12) * dec(.12, .03, .004), 520, 2), a, 5 * g), (sweep(.12, 120, 52, .03) * dec(.12, .04), a, 1.1 * g), (bp(noise(.06) * dec(.06, .012), 700, 2600), a, .5 * g))
    return fade(norm(sat(x, 1.3), .8), .002, .16)
def stall():
    sec = 1.5; x = np.zeros(n(sec)); a = 0.0; d = .062; g = 1.0
    while a < 1.05: x += mix(sec, (lp(noise(.13) * dec(.13, .032, .004), 460, 2), a, 5 * g), (sweep(.13, 104, 44, .03) * dec(.13, .045), a, 1.0 * g)); a += d; d *= 1.21; g *= .86
    return fade(norm(mix(sec, (sat(x, 1.2), 0, 1), (bp(noise(.9) * dec(.9, .3, .1), 500, 2400), .1, .10), (click([430, 880, 1700], .05), 1.02, .22)), .7), .002, .2)
def canknock(): b = R.uniform(.96, 1.05); return fade(norm(mix(1.0, *[(mix(.4, (ring(.38, [412 * b, 655 * b, 1130 * b, 1980 * b], [.07, .05, .03, .015], [1, .8, .5, .3]), 0, 1), (lp(noise(.04) * dec(.04, .006), 2400), 0, 1.5)), o, g) for o, g in ((0, .9), (.27, 1), (.54, .85))]), .75), 0, .15)
add('starter', starter, 2, 48); add('stall', stall, 2, 48); add('canknock', canknock, 2, 40)
# the Ministry of Victory: sixty-six letters, a red stamp, and a pipe that brings the news in
def key(): return fade(norm(mix(.16, (hp(noise(.012) * dec(.012, .0014), 1700), .004, 1.5), (ring(.12, [R.uniform(1500, 1900), R.uniform(2900, 3500), 5200], [.010, .007, .004], [1, .6, .3]), .004, .8), (lp(noise(.05) * dec(.05, .010), 900), .006, 2.4), (click([R.uniform(700, 900), 2100], .006, .2), .05, .25)), .55), 0, .03)
def carriage(): z = np.zeros(n(.5)); [z.__iadd__(mix(.5, (click([2300, 3900], .004, .6), i * .011, .22 + .1 * (i % 3 == 0)))) for i in range(30)]; return fade(mix(1.25, (norm(ring(1.0, [2637, 5274, 7100], [.32, .16, .08], [1, .4, .2]), .5), 0, .55), (z, .26, 1), (bp(noise(.36) * np.sin(np.linspace(0, np.pi, n(.36))), 900, 4200), .26, .16), (imp_metal(.7), .62, .7)), 0, .12)
def stamp(): return fade(norm(sat(mix(.6, (lp(noise(.12) * dec(.12, .018), 360, 3), 0, 8), (sweep(.2, 150, 62, .02) * dec(.2, .045), 0, 2.2), (ring(.3, [196, 341, 590], [.05, .04, .02], [1, .6, .4]), 0, .6), (hp(noise(.02) * dec(.02, .002), 1300), 0, .5), (cloth(.2), .16, .25)), 1.5), .9), 0, .1)
def scratch(): sec = R.uniform(.26, .36); q = t(sec); e = np.sin(np.pi * np.clip(q / sec, 0, 1)) ** .6; return fade(norm(bp(noise(sec), 2100, 7600) * e * lfo(sec, 55, .35, 1) + bp(noise(sec), 500, 1300) * e * .3, .4), .004, .04)
def paper_(): sec = R.uniform(.34, .5); x = bp(noise(sec), 1500, 8200) * lfo(sec, 38, .0, 1) ** 1.6 * np.sin(np.linspace(0, np.pi, n(sec))) ** .7; return fade(norm(mix(sec, (x, 0, 1), *[(hp(noise(.012) * dec(.012, .0015), 2500), R.uniform(.03, sec - .05), R.uniform(.3, 1.0)) for _ in range(9)]), .4), .01, .08)
def drawer(): sec = .62; q = t(sec); e = np.exp(-((q - .20) / .13) ** 2); return fade(norm(mix(sec, (bp(noise(sec), 180, 1100) * e * lfo(sec, 40, .5, 1), 0, 1.2), (ring(.2, [240, 460, 910], [.035, .025, .012], [1, .7, .4]), .40, 1.0), (lp(noise(.06) * dec(.06, .012), 500), .40, 3.0)), .7), .01, .08)
def tube(): sec = 1.9; q = t(sec); e = np.clip(q / 1.05, 0, 1) ** 2.2 * (q < 1.12); f = 260 + 520 * np.clip(q / 1.1, 0, 1) ** 2; w = np.sin(2 * np.pi * np.cumsum(f) / SR) * .22 + bp(noise(sec), 350, 2600); r = np.zeros(n(sec)); [r.__iadd__(mix(sec, (imp_metal(.5), a, .10 + .2 * a))) for a in (.34, .6, .8, .95)]; return fade(norm(mix(sec, (w * e, 0, .8), (r, 0, .7), (thunk(), 1.10, 1.5), (bp(noise(.5) * dec(.5, .12, .01), 700, 4200), 1.14, .4)), .85), .01, .15)
def typing(sec=11):
    x = np.zeros(n(sec)); w = int(sec * 58)
    for a in R.uniform(0, sec - .2, w): d = R.uniform(.12, 1) ** 2; x += mix(sec, (lp(key(), 1400 + 5200 * d), a, .10 + .5 * d))
    for a in R.uniform(0, sec - 1.4, 7): x += mix(sec, (lp(carriage(), 3800), a, R.uniform(.06, .22)))
    return x
def hall(): sec = 11; x = typing(sec + 1); return norm(loop(room(x, sec + 1, 1.1, 3000, .30), 1), .5)
add('key', key, 6, 32); add('carriage', carriage, 1, 40); add('stamp', stamp, 2, 40); add('scratch', scratch, 4, 32); add('paper', paper_, 3, 32); add('drawer', drawer, 2, 40); add('tube', tube, 1, 48); add('l_typing', hall, 1, 56)
# one goat, and what it wears
def bleat():
    sec = R.uniform(.55, .95); q = t(sec); f = R.uniform(390, 470) * (1 + .10 * np.sin(np.pi * q / sec)) * (1 + .035 * np.sin(2 * np.pi * R.uniform(9, 12) * q)); ph = 2 * np.pi * np.cumsum(f) / SR; src = sum(np.sin(ph * k) / k ** .8 for k in range(1, 14)); e = np.clip(q / .05, 0, 1) * np.clip((sec - q) / .16, 0, 1) * (.62 + .38 * np.sign(np.sin(2 * np.pi * R.uniform(9, 12) * q)) * np.clip(q / .15, 0, 1)); x = lp(np.abs(e), 60) * src
    return fade(norm(mix(sec, (bp(x, 700, 1300), 0, 1.2), (bp(x, 1700, 2600), 0, .8), (bp(x, 250, 600), 0, .5), (bp(noise(sec), 1200, 4200) * lp(np.abs(e), 60), 0, .22)), .7), .01, .08)
def gbell(): f = R.uniform(610, 690); return fade(norm(mix(.8, (ring(.8, [f, f * 1.52, f * 2.31, f * 3.4], [.16, .12, .07, .04], [1, .7, .5, .3]), 0, 1), (ring(.5, [f * 1.01, f * 1.55, f * 2.36], [.10, .08, .05], [1, .7, .5]), R.uniform(.09, .16), .55), (click([2300, 4100], .006), 0, .35)), .5), 0, .1)
add('bleat', bleat, 4, 40); add('gbell', gbell, 5, 32)
# a traffic policeman, and nobody is faster than his whistle
def whistle():
    sec = R.uniform(.62, .95); q = t(sec); f = R.uniform(2650, 2800); w = f * (1 + .012 * np.sin(2 * np.pi * 31 * q)); a = .62 + .38 * np.sign(np.sin(2 * np.pi * R.uniform(29, 34) * q)); ph = 2 * np.pi * np.cumsum(w) / SR; x = (np.sin(ph) + .34 * np.sin(ph * 1.5) + .16 * np.sin(2 * ph)) * lp(a, 240) + .16 * bp(noise(sec), 2200, 5200)
    return fade(norm(verb(x, .5, 3400, .14) if 'verb' in globals() else x, .6), .012, .09)
add('whistle', whistle, 3, 40)
# one bugler on a very large ship, at sunset
def bugle():
    L = [(392, .5), (523, 1.5), (392, .4), (523, .45), (659, 2.0), (523, .5), (659, .55), (784, 2.3), (659, .5), (523, .5), (392, 1.7), (392, .5), (523, .5), (659, 1.0), (523, 1.0), (392, 1.1), (523, 3.0)]; sec = sum(d for _, d in L) + 1.6; x = np.zeros(n(sec)); at = .05
    for f, d in L:
        q = t(d); e = np.clip(q / .045, 0, 1) * np.clip((d - q) / .11, 0, 1) * (.80 + .20 * np.sin(np.pi * np.clip(q / d, 0, 1))); vb = 1 + .0035 * np.sin(2 * np.pi * 5.2 * q) * np.clip((q - .5) / .5, 0, 1); ph = 2 * np.pi * np.cumsum(f * vb * (1 - .012 * np.exp(-q / .03))) / SR; b = np.clip(q / .10, 0, 1); y = sum(np.sin(ph * h) / h ** (2.1 - .8 * b) for h in range(1, 12)); x += mix(sec, (y * e, at, 1)); at += d
    return fade(norm(room(bp(x, 220, 4200), sec, 1.7, 3600, .42), .6), .01, .8)
add('bugle', bugle, 1, 56)
G4, C5, E5, G5, C6 = 392, 523, 659, 784, 1047
add('m_small', lambda: fanfare([(0, C5, .16), (.13, E5, .16), (.26, G5, .5)], 1.4), 1); add('m_big', lambda: fanfare([(0, G4, .16), (.16, C5, .16), (.32, E5, .16), (.48, G5, .34), (.84, E5, .14), (1.0, G5, 1.1), (1.0, C5, 1.1), (1.0, C6, 1.1)], 3.2), 1); add('m_bell', lambda: fade(norm(ring(2.6, [392, 588, 784, 1097, 1568, 2210], [.9, .6, .6, .35, .25, .15], [1, .5, .8, .4, .3, .2]), .5), .001, .5), 1)

def one(nm):
    f, k, br = S[nm]; dsp.R = np.random.default_rng(zlib.crc32(nm.encode())); globals()['R'] = dsp.R; out = []
    for _ in range(k): x = np.nan_to_num(np.asarray(f(), float)); x = np.concatenate([x[-n(PAD):], x, x[:n(PAD)]]) if nm.startswith('l_') else x; out.append((encode(x, br), float(np.abs(x).max()), len(x) / SR))
    return nm, out
if __name__ == '__main__':
    want = [k for k in S if len(sys.argv) < 2 or sys.argv[1] in k]
    with cf.ProcessPoolExecutor(4) as ex: res = dict(ex.map(one, want))
    if len(sys.argv) > 1: print({k: [(round(p, 2), round(d, 2), len(b)) for b, p, d in v] for k, v in res.items()})
    else: pack('public/assets/audio/sfx.pak', {k: [b for b, _, _ in v] for k, v in res.items()}, {'pad': PAD})
