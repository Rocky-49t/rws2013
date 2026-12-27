"""Room B-14, Washington, D.C., 2022: the last office that is still looking. Also what hangs in its photographs."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from buildings import *
PNT = lambda c, **k: Mat('paint', c, *(k.get('a', (.05, .7, .25)))); PLA = lambda c, w=.05: Mat('polymer', c, 0, .55, w); FAB = lambda c: Mat('fabric', c, 0, 1, 0); GLO = lambda c: Mat('flat', c, 0, .5, 0, emis=1); PAP = lambda c='#ece6d6': Mat('flat', c, 0, .9, 0); CHR = Mat('steel', '#b9bec2', 1, .3, .05); BLK = Mat('flat', '#141516', 0, .7, 0); OAK = Mat('planks', '#a87c4e', 0, .6, .05); GRY_ = PNT('#8d9490'); BRS = Mat('steel', '#c49a4a', 1, .32, .05)
H = 2.75
def b14(m):
    """The room looks along its north wall (-Z), which is all cork."""
    W1, W2, T = Mat('plaster', '#c9cbbd', 0, .9, .1), Mat('paint', '#7f9186', 0, .75, .15), .25; X, Z = 4.2, 3.2
    if m.lod == 2: m.box((0, 1.4, 0), (8.6, 2.9, 6.6), W1, b=0); return
    wx(m, -X - T, X + T, -Z - T / 2, 0, H, T, W1, W1, cell=1.0); wx(m, -X - T, X + T, Z + T / 2, 0, H, T, W1, W1, cell=1.0)
    wz(m, -Z, Z, -X - T / 2, 0, H, T, W1, W1, [(-1.9, 1.86, -.7, 2.48), (.5, 1.86, 1.7, 2.48)], cell=1.0); wz(m, -Z, Z, X + T / 2, 0, H, T, W1, W1, [(1.35, 0, 2.31, 2.12)], flip=True, cell=1.0)
    m.slab(-X - T, -.2, -Z - T, X + T, 0, Z + T, {'+y': Mat('tile', '#9a968a', 0, .55, .15), '*': W1}, cell=1.0); m.slab(-X - T, H, -Z - T, X + T, H + .2, Z + T, {'-y': Mat('plaster', '#d9d9d0', 0, .95, .05), '*': W1}, cell=1.2)
    # green paint up to the shoulder, the way every public basement has it
    for z, s in ((Z, -1),): m.box((0, .58, z + s * .006), (8.4, 1.16, .012), W2, b=0); m.box((0, 1.18, z + s * .012), (8.4, .05, .024), OAK, b=.004, seg=1, d=1)
    m.box((-X + .006, .58, 0), (.012, 1.16, 6.4), W2, b=0); m.box((-X + .012, 1.18, 0), (.024, .05, 6.4), OAK, b=.004, seg=1, d=1); m.box((X - .006, .58, -.93), (.012, 1.16, 4.54), W2, b=0); m.box((X - .012, 1.18, -.93), (.024, .05, 4.54), OAK, b=.004, seg=1, d=1); m.box((X - .006, .58, 2.78), (.012, 1.16, .84), W2, b=0); m.box((0, .58, -Z + .006), (8.4, 1.16, .012), W2, b=0)
    for a, b, c, d in ((0, -Z + .02, 8.4, .03), (0, Z - .02, 8.4, .03), (-X + .02, 0, .03, 6.4)): m.box((a, .06, b), (c, .12, d), BLK, b=0, d=1)
    m.box((X - .02, .06, -.93), (.03, .12, 4.5), BLK, b=0, d=1)
    # cork, and the strings that somebody was once very sure about
    m.box((-.1, 1.62, -Z + .025), (7.0, 1.72, .05), Mat('burlap', '#a9855a', 0, 1, 0), b=0); [m.box((-.1, y, -Z + .03), (7.1, .05, .07), OAK, b=.006, seg=1) for y in (.75, 2.49)]; [m.box((x, 1.62, -Z + .03), (.05, 1.79, .07), OAK, b=.006, seg=1) for x in (-3.62, 3.42)]
    # window wells: brick, snow and a little sky
    for z in (-1.3, 1.1):
        frame(m, 'z', (z - .6, 1.86, z + .6, 2.48), -X - T / 2, PNT('#5b625e'), None, t=.3); BR = Mat('brick', '#7a4a3a', 0, 1, .2); m.box((-X - .72, 2.12, z - .75), (.95, 1.0, .1), BR, b=0); m.box((-X - .72, 2.12, z + .75), (.95, 1.0, .1), BR, b=0); m.box((-X - 1.2, 1.95, z), (.1, .66, 1.6), BR, b=0); m.box((-X - 1.3, 2.62, z), (.06, .95, 2.0), GLO('#26344f'), b=0); m.box((-X - .72, 3.08, z), (1.2, .04, 1.6), GLO('#1b2740'), b=0); SN = Mat('plaster', '#e6edf5', 0, .9, 0); m.ball((-X - .82, 1.72, z + .1), .62, SN, 18, sc=(.72, .42, 1.25)); m.ball((-X - 1.0, 1.86, z - .4), .4, SN, 14, sc=(.6, .45, 1)); m.box((-X - 1.2, 2.31, z), (.16, .07, 1.6), SN, b=.03, seg=2)
        [m.cyl((-X - .28, 2.17, z - .5 + i * .2), .012, .62, BLK, 'y', 8, d=1) for i in range(6)]
    # pipes
    for y, z, r, c in ((2.52, 2.86, .06, '#b9b5a6'), (2.58, 2.70, .035, '#8a3a2a')): m.cyl((0, y, z), r, 8.4, PNT(c), 'x', 14); [m.pipe((x, y, z), r + .012, r - .002, .05, CHR, 'x', 14, d=1) for x in (-3.2, -1, 1.4, 3.4)]
    m.cyl((3.9, 1.38, 2.94), .05, 2.76, PNT('#b9b5a6'), 'y', 14); m.box((-2.2, 2.66, 2.6), (.5, .02, .4), PNT('#a08a58'), b=.01, d=1)
    # a doorway into a corridor
    for z in (1.33, 2.33): m.box((X + T / 2, 1.06, z), (T + .06, 2.12, .06), OAK, b=.01, seg=1)
    m.box((X + T / 2, 2.15, 1.83), (T + .06, .08, 1.08), OAK, b=.01, seg=1); CO = Mat('plaster', '#b5b8a8', 0, .9, .1); m.slab(X + T, 0, .3, X + 2.4, H, .5, {'*': CO}, cell=1.2); m.slab(X + T, 0, 5.4, X + 2.4, H, 5.6, {'*': CO}, cell=1.2); m.slab(X + 2.2, 0, .3, X + 2.4, H, 5.6, {'*': CO}, cell=1.2); m.slab(X + T, -.2, .3, X + 2.4, 0, 5.6, {'+y': Mat('tile', '#7d7a70', 0, .5, .15), '*': CO}, cell=1.2); m.slab(X + T, H, .3, X + 2.4, H + .1, 5.6, {'-y': CO, '*': CO}, cell=1.2); wz(m, Z + T, 5.4, X + T / 2, 0, H, T, CO, CO, cell=1.2)
def door22(m):
    """Hinged at the origin; it opens into the corridor."""
    m.ground = False; D = Mat('planks', '#7a5636', 0, .55, .05); m.box((0, .48, .47), (.045, .94, .94), D, b=.006, seg=1); m.box((0, 2.02, .47), (.045, .14, .94), D, b=.006, seg=1); [m.box((0, 1.45, z), (.045, 1.02, .12), D, b=.006, seg=1) for z in (.06, .88)]; m.box((0, 1.45, .47), (.012, 1.02, .74), Mat('flat', '#aab9b4', 0, .25, 0, trans=1), b=0); [m.ball((s * .055, 1.02, .87), .028, BRS, 12) for s in (-1, 1)]; m.col((0, 1.05, .47), (.06, 2.1, .94))
def tube22(m): m.ground = False; m.box((0, -.03, 0), (1.3, .06, .22), PNT('#d5d8d6'), b=.01, seg=1); [m.cyl((0, -.075, z), .016, 1.18, GLO('#eef6ff'), 'x', 10) for z in (-.05, .05)]; [m.box((x, -.07, 0), (.03, .05, .18), PNT('#d5d8d6'), b=0, d=1) for x in (-.61, .61)]
def desk22(m):
    m.box((0, .735, 0), (1.7, .04, .8), OAK, b=.006); [m.box((x, .36, 0), (.42, .70, .72), PNT('#767d7a'), b=.008, seg=1) for x in (-.6, .6)]; [m.box((x, .16 + i * .23, .365), (.38, .20, .02), PNT('#868d8a'), b=.006, seg=1, d=1) for x in (-.6, .6) for i in range(3)]; [m.box((x, .20 + i * .23, .38), (.10, .02, .02), CHR, b=.004, seg=1, d=1) for x in (-.6, .6) for i in range(3)]; m.box((0, .45, -.33), (.8, .5, .02), PNT('#767d7a'), b=0)
    # a monitor from 2009, turned away from the wall
    with m.at(.44, .755, -.18, 0, -16): m.cyl((0, .008, 0), .11, .016, BLK, 'y', 22); m.box((0, .11, -.02), (.05, .2, .03), BLK, b=.006, seg=1); m.box((0, .33, 0), (.50, .32, .03), BLK, b=.008, seg=1); m.box((0, .335, .0165), (.465, .275, .002), GLO('#3d5f86'), b=0); [m.box((-.205 + (.05 + (i * 37 % 13) * .014) / 2, .44 - i * .038, .0185), (.05 + (i * 37 % 13) * .014, .008, .001), GLO('#bcd4ea'), b=0, d=1) for i in range(6)]
    m.box((.40, .765, .16), (.42, .018, .14), BLK, b=.005, seg=1); [m.box((.40 - .19 + (i % 14) * .0292, .777, .115 + (i // 14) * .03), (.024, .008, .024), PLA('#26282a'), b=.002, seg=1, d=0) for i in range(56)]; m.ball((.70, .768, .17), .034, BLK, 12, sc=(.8, .5, 1.25))
    # papers that have been waiting
    for i, (x, z, a, n) in enumerate(((-.66, -.22, 6, 9), (-.36, -.26, -4, 5))): [m.box((x + math.sin(k * 2.3) * .008, .757 + k * .012, z), (.235, .011, .315), PAP(('#d8c08a', '#e2cf9e', '#cfb37a')[k % 3]), r=(0, a + math.sin(k * 1.7) * 3, 0), b=.002, seg=1, d=1 if k < n - 1 else 2) for k in range(n)]
    m.pipe((-.12, .81, -.28), .038, .034, .11, PLA('#30506a'), 'y', 18); [m.cyl((-.12 + math.cos(a) * .015, .85, -.28 + math.sin(a) * .015), .0035, .15, c, 'y', 6, r=(10 * math.cos(a), 0, 10 * math.sin(a)), d=1) for a, c in ((0, PNT('#d8a52a')), (2, PNT('#a82a22')), (4, BLK))]
    m.col((0, .375, 0), (1.7, .75, .8)); m.col((.44, 1.05, -.18), (.5, .5, .1))
def desk22b(m):
    m.box((0, .715, 0), (1.15, .03, .6), PNT('#b7b1a0'), b=.005); [m.tube([(x, 0, z), (x, .70, z)], .016, CHR, 8) for x in (-.54, .54) for z in (-.27, .27)]
    with m.at(-.16, .732, .02, 0, 10): m.box((0, .008, .02), (.33, .014, .23), PLA('#9aa0a6'), b=.005, seg=1); m.box((0, .0165, .0), (.28, .002, .10), BLK, b=0); m.box((0, .115, -.135), (.33, .215, .009), PLA('#9aa0a6'), r=(-16, 0, 0), b=.004, seg=1); m.box((0, .117, -.1295), (.305, .19, .002), GLO('#7a96b8'), r=(-16, 0, 0), b=0)
    m.box((.32, .76, -.05), (.30, .05, .30), PAP('#c8a878'), r=(0, -9, 0), b=.004, seg=1); m.cyl((.10, .78, -.19), .036, .095, PAP('#f2efe6'), 'y', 18, r2=.044); m.pipe((.10, .80, -.19), .043, .036, .04, PAP('#9a6a44'), 'y', 18, d=1); m.col((0, .37, 0), (1.15, .74, .6))
def filecab(m):
    C = PNT('#7c8784'); m.box((0, .67, 0), (.47, 1.34, .62), C, b=.008); [m.box((0, .19 + i * .32, -.316), (.43, .30, .02), PNT('#89948f'), b=.006, seg=1) for i in range(4)]; [m.box((0, .22 + i * .32, -.336), (.13, .022, .02), CHR, b=.005, seg=1, d=1) for i in range(4)]; [m.box((0, .275 + i * .32, -.329), (.125, .058, .006), CHR, b=0, d=1) for i in range(4)]; m.cyl((.18, 1.27, -.317), .012, .02, CHR, 'z', 12, d=1); m.col((0, .67, 0), (.47, 1.34, .64))
def drawer22(m): m.ground = False; C = PNT('#89948f'); m.box((0, 0, -.316), (.43, .30, .02), C, b=.006, seg=1); m.box((0, .03, -.336), (.13, .022, .02), CHR, b=.005, seg=1); m.box((0, -.13, 0), (.40, .01, .60), GRY_, b=0); [m.box((s * .20, -.05, 0), (.01, .17, .60), GRY_, b=0) for s in (-1, 1)]; m.box((0, -.05, .30), (.40, .17, .01), GRY_, b=0)
def fullrow(m): m.ground = False; [m.box((0, -.005, -.27 + i * .042), (.34, .21, .012), PAP(('#d8c08a', '#e2cf9e', '#cfb37a', '#c9b07c')[i % 4]), r=(-6 + (i * 7 % 5), 0, 0), b=.002, seg=1) for i in range(13)]
def folder(m): m.ground = False; [m.box((0, .004 + k * .005, 0), (.24, .005, .32), PAP(c), r=(0, a, 0), b=.001, seg=1) for k, (c, a) in enumerate((('#d2b77e', 0), ('#f3efe4', 1.5), ('#d8c08a', 0)))]; m.box((.07, .012, -.166), (.07, .004, .02), PAP('#d8c08a'), b=0)
def stampr(m): m.ground = False; W_ = Mat('planks', '#5a3520', 0, .4, 0); m.box((0, .018, 0), (.085, .03, .04), W_, b=.005, seg=1); m.box((0, .002, 0), (.08, .006, .036), Mat('flat', '#8a1512', 0, .7, 0), b=0); m.lathe([(0, .125), (.018, .118), (.022, .10), (.016, .08), (.010, .06), (.012, .035), (.02, .03)], W_, seg=20)
def inkpad(m): m.ground = False; m.box((0, .008, 0), (.12, .015, .08), BLK, b=.004, seg=1); m.box((0, .0165, 0), (.10, .003, .06), Mat('flat', '#7a1210', 0, .8, 0), b=0); m.box((0, .035, -.055), (.12, .065, .008), BLK, r=(-14, 0, 0), b=.003, seg=1)
def phone22(m):
    m.ground = False; B = PLA('#1d1f21'); m.prism([(-.10, 0), (.10, 0), (.10, .035), (-.10, .075)], .22, B, axis='x', b=.006); m.box((-.075, .085, 0), (.052, .034, .21), B, r=(-11, 0, 0), b=.012, seg=3); [m.box((.012 + (i % 3) * .026, .071 - (i // 3) * .0052, -.012 + (i // 3) * .026), (.019, .008, .018), PLA('#c9cccb'), r=(-11, 0, 0), b=.002, seg=1, d=1) for i in range(12)]; m.box((.045, .0755, -.062), (.10, .004, .036), GLO('#6f8a72'), r=(-11, 0, 0), b=0); [m.box((.096, .070 - i * .0055, -.03 + i * .024), (.012, .006, .012), GLO('#ff3a22') if i == 0 else PLA('#5a5d5f'), r=(-11, 0, 0), b=0, d=1) for i in range(4)]; m.tube([(-.10, .05, .09), (-.15, .01, .12), (-.17, .006, .02), (-.13, .01, -.08), (-.09, .02, -.10)], .004, BLK, 6)
def desklamp(m): m.ground = False; G = PNT('#2e5a48'); m.cyl((0, .012, 0), .085, .024, BRS, 'y', 26); m.cyl((0, .17, 0), .008, .30, BRS, 'y', 10); m.lathe([(.028, .385), (.05, .38), (.085, .335), (.105, .29), (.10, .288), (.08, .33), (.045, .37)], G, seg=28); m.ball((0, .315, 0), .035, GLO('#ffdf9c'), 14)
def swivel(m): F_ = FAB('#3b4650'); m.box((0, .48, 0), (.50, .08, .48), F_, b=.03, seg=3); m.box((0, .86, .24), (.44, .50, .07), F_, r=(8, 0, 0), b=.03, seg=3); m.box((0, .60, .27), (.06, .30, .03), BLK, b=.008, seg=1); m.cyl((0, .28, 0), .028, .34, CHR, 'y', 14); [m.tube([(0, .12, 0), (math.cos(a) * .27, .075, math.sin(a) * .27)], .017, BLK, 7) for a in np.linspace(0, 6.283, 6)[:-1]]; [m.ball((math.cos(a) * .28, .035, math.sin(a) * .28), .035, BLK, 10, d=1) for a in np.linspace(0, 6.283, 6)[:-1]]; m.col((0, .3, 0), (.5, .6, .5))
def coats(m):
    m.cyl((0, .9, 0), .018, 1.76, OAK, 'y', 12); [m.tube([(0, .30, 0), (math.cos(a) * .24, .02, math.sin(a) * .24)], .016, OAK, 7) for a in (0, 1.57, 3.14, 4.71)]; [m.tube([(0, 1.62, 0), (math.cos(a) * .13, 1.68, math.sin(a) * .13), (math.cos(a) * .16, 1.76, math.sin(a) * .16)], .010, OAK, 7) for a in (0, 1.57, 3.14, 4.71)]
    for a, c, l in ((0, '#3a4048', .98), (150, '#8a3b34', .74)):
        with m.at(0, 0, 0, 0, a): m.lathe([(.0, 1.66), (.06, 1.62), (.17, 1.50), (.19, 1.2), (.21, 1.66 - l), (.19, 1.66 - l), (.15, 1.3), (0, 1.55)], FAB(c), (.20, 0, 0), seg=16); [m.cyl((.20 + .02, 1.22, s * .20), .048, .56, FAB(c), 'y', 12, r=(s * 5, 0, 0)) for s in (-1, 1)]
    m.lathe([(0, 1.9), (.07, 1.88), (.095, 1.80), (.10, 1.76), (.085, 1.76), (.08, 1.82)], FAB('#c9a640'), (0, 0, 0), seg=20); m.ball((0, 1.915, 0), .035, FAB('#c9a640'), 10); m.tube([(.10, 1.60, .08), (.20, 1.35, .10), (.18, 1.0, .12)], .028, FAB('#c9a640'), 8); m.col((0, .9, 0), (.4, 1.8, .4))
def radiator(m): [m.box((0, .40, -.5 + i * .085), (.13, .62, .06), PNT('#d3d2c6'), b=.022, seg=2, d=1 if i % 2 else 2) for i in range(13)]; m.cyl((0, .62, .62), .018, .22, CHR, 'z', 10); m.cyl((0, .30, .73), .018, .62, CHR, 'y', 10); m.ball((0, .62, .70), .035, PNT('#8a2a20'), 12, d=1); m.col((0, .4, 0), (.16, .75, 1.15))
def lemonpot(m):
    """It sulks. Water it in the evening, and not too much."""
    rng = np.random.default_rng(9); ST = Mat('steel', '#a3a7a8', 1, .45, .25); LEAF_ = Mat('leaf', '#5d8a3a', 0, .8, 0, trans=1); m.lathe([(0, 0), (.17, 0), (.185, .02), (.19, .26), (.205, .27), (.205, .285), (.18, .285), (.175, .24), (0, .24)], ST, seg=30); [m.tube([(s * .19, .20, -.05), (s * .25, .21, -.03), (s * .25, .21, .03), (s * .19, .20, .05)], .010, ST, 7) for s in (-1, 1)]; m.cyl((0, .245, 0), .175, .02, Mat('dirt', '#4a3626', 0, 1, 0), 'y', 24)
    m.tube([(0, .24, 0), (.02, .5, .01), (-.01, .78, .0), (.02, 1.0, .02)], .016, Mat('bark', '#6e5a3c', 0, 1, 0), 8, d=2); tips = []
    for i in range(9): a = i * 2.4; y = .72 + i * .045; r = rng.uniform(.16, .30); t = (math.cos(a) * r, y + rng.uniform(.10, .26), math.sin(a) * r); tips.append(t); m.tube([(0, y, 0), (t[0] * .5, y + .10, t[2] * .5), t], .006, Mat('bark', '#6e5a3c', 0, 1, 0), 5, d=1)
    for t in tips:
        for k in range(16 if m.lod == 0 else 7): u = rng.uniform(-.13, .13, 3); a, b = rng.uniform(0, 360), rng.uniform(-60, 60); m.plane((t[0] + u[0], t[1] + u[1] * .8, t[2] + u[2]), .045, .085, LEAF_, r=(b, a, 0))
    for x, y, z in ((.16, .88, .10), (-.18, .98, -.04), (.05, .80, -.20), (-.08, 1.12, .16)): m.ball((x, y, z), .030, Mat('flat', '#e8c21c', 0, .6, 0), 14, sc=(1, 1.25, 1))
    m.col((0, .2, 0), (.4, .4, .4))
def dome22(m): m.ground = False; m.cyl((0, .02, 0), .13, .04, Mat('planks', '#4a2f1c', 0, .4, 0), 'y', 30, b=.008); m.lathe([(.112, .04), (.112, .17), (.095, .215), (.05, .245), (0, .252)], Mat('flat', '#cfe0e4', 0, .05, 0, trans=1), seg=32) if False else None; [m.box((x, .15, z), (.006, .22, .006), BRS, b=0) for x in (-.09, .09) for z in (-.09, .09)]; [m.box((0, y, s * .09), (.186, .006, .006), BRS, b=0) for y in (.043, .26) for s in (-1, 1)]; [m.box((s * .09, y, 0), (.006, .006, .186), BRS, b=0) for y in (.043, .26) for s in (-1, 1)]
def flake(m): m.ground = False; m.ball((0, 0, 0), .011, GLO('#c9d8ee'), 6)
def snowman(m):
    """Lead number four hundred and twelve."""
    S = Mat('plaster', '#eef3f8', 0, .95, 0); m.ball((0, .42, 0), .52, S, 26, sc=(1, .88, 1)); m.ball((0, 1.08, 0), .37, S, 24, sc=(1, .92, 1)); m.ball((0, 1.58, 0), .26, S, 22); C_ = Mat('flat', '#141312', 0, 1, 0); [m.ball((s * .09, 1.65, -.235), .028, C_, 10) for s in (-1, 1)]; [m.ball((0, y, -.355 + abs(y - 1.1) * .15), .028, C_, 10, d=1) for y in (.95, 1.1, 1.24)]; m.cyl((0, 1.58, -.36), .028, .24, Mat('flat', '#d8741c', 0, .8, 0), 'z', 12, r2=.006, r=(0, 180, 0))
    for s in (-1, 1): m.tube([(s * .01, 1.505, -.265), (s * .07, 1.52, -.27), (s * .13, 1.495, -.245), (s * .185, 1.535, -.20)], .026, C_, 9); m.tube([(s * .30, 1.12, 0), (s * .52, 1.25, -.05), (s * .74, 1.50, -.10)], .016, Mat('bark', '#4e3a28', 0, 1, 0), 7); m.tube([(s * .62, 1.36, -.07), (s * .74, 1.36, -.16)], .010, Mat('bark', '#4e3a28', 0, 1, 0), 6, d=1)
    G_ = Mat('flat', '#d9a82c', 0, .8, 0); m.pipe((0, 1.80, 0), .20, .19, .10, G_, 'y', 26); [m.box((math.cos(a) * .195, 1.90, math.sin(a) * .195), (.012, .13, .10), G_, r=(0, -math.degrees(a), 0), taper=(1, .1), b=0) for a in np.linspace(0, 6.283, 8)[:-1]]; m.tube([(-.30, 1.28, -.16), (0, 1.05, -.40), (.27, .82, -.36)], .035, FAB('#a8141c'), 8); m.pipe((0, 1.37, 0), .27, .19, .09, FAB('#a8141c'), 'y', 26)
def duster(m):
    """A crop duster. It has two wings, one seat, and an opinion about fences."""
    Y, K = PNT('#e2b024'), PNT('#1f2a44'); n = 26 if m.lod == 0 else 12; m.lathe([(0, -3.1), (.30, -3.05), (.52, -2.8), (.56, -2.2), (.55, -1.2), (.52, .2), (.36, 2.2), (.14, 4.1), (0, 4.2)], Y, (0, 1.55, 0), 'z', n); m.box((0, 1.72, 0), (.045, .04, 6.2), K, b=0, d=1); m.lathe([(0, -3.42), (.10, -3.36), (.17, -3.15), (.16, -3.05)], CHR, (0, 1.55, 0), 'z', 18); [m.box((0, 1.55 + s * .72, -3.22), (.16, 1.25, .035), BLK, r=(0, s * 18, 0), b=.01, seg=1) for s in (-1, 1)]
    for y, z, w in ((1.02, -.75, 10.2), (2.72, -1.15, 11.0)):
        m.box((0, y, z), (w, .13, 1.45), Y, b=.05, seg=2); [m.box((s * (w / 2 - .5), y + .002, z), (.9, .136, 1.46), K, b=.05, seg=2, d=1) for s in (-1, 1)]
    for s in (-1, 1): [m.tube([(s * x, 1.05, -.95 + d), (s * x, 2.68, -1.30 + d)], .028, K, 7) for x in (3.4,) for d in (-.25, .65)]; m.tube([(s * .4, 1.95, -1.6), (s * .75, 2.66, -1.6)], .025, K, 7); m.tube([(s * .4, 1.95, -.5), (s * .75, 2.66, -.7)], .025, K, 7); [m.tube(p, .006, CHR, 4, d=1) for p in (((s * .5, 1.1, -.9), (s * 3.4, 2.65, -1.2)), ((s * .7, 2.65, -1.2), (s * 3.4, 1.1, -.9)))]; m.box((s * 1.3, 1.75, 3.65), (2.2, .07, .85), Y, b=.03, seg=1); m.tube([(s * .35, 1.1, -1.6), (s * 1.0, .42, -1.75)], .05, K, 8); m.cyl((s * 1.08, .36, -1.75), .36, .18, BLK, 'x', 22); m.cyl((s * 1.18, .36, -1.75), .16, .04, CHR, 'x', 16, d=1); m.cyl((s * 2.6, .84, -.05), .02, 4.6, CHR, 'x', 7, d=1); [m.cyl((s * (.6 + i * .5), .78, .0), .014, .10, BLK, 'y', 6, d=0) for i in range(9)]
    m.box((0, 2.35, 3.75), (.08, 1.35, .95), Y, b=.03, seg=1, shear=None); m.ball((0, .55, 3.75), .14, BLK, 12); m.tube([(0, 1.3, 3.6), (0, .6, 3.75)], .03, K, 7); m.box((0, 2.22, .35), (.78, .62, .95), Mat('flat', '#2b3f4c', .3, .12, 0), b=.10, seg=2, taper=(.7, .7)); m.box((0, 2.55, .35), (.52, .05, .7), Y, b=.02, seg=1); m.col((0, 1.5, .5), (1.2, 1.2, 7)); m.col((0, 1.02, -.75), (10.2, .15, 1.45)); m.col((0, 2.72, -1.15), (11, .15, 1.45))
def loaf(m): m.ground = False; B = Mat('sand', '#b8793a', 0, .85, 0); m.ball((0, .055, 0), .11, B, 18, sc=(.95, .62, 1.35)); [m.box((0, .115, z), (.10, .012, .016), Mat('flat', '#e6c48a', 0, .9, 0), r=(0, 24, 0), b=.004, seg=1, d=1) for z in (-.07, 0, .07)]
PHX, PHY = (-2.95, -1.55, -.15, 1.25, 2.65), (2.02, 1.24)
def yarns(m):
    """Red string between the photographs, relative to the foot of the wall. Somebody was very sure about each of these."""
    m.ground = False; Y = FAB('#b3202a'); top = lambda i, j: (PHX[i], PHY[j] + .235, .035)
    for a, b in (((0, 0), (2, 0)), ((0, 0), (1, 0)), ((2, 0), (1, 1)), ((3, 0), (3, 1)), ((3, 1), (4, 1)), ((4, 0), (2, 1)), ((0, 1), (3, 0)), ((1, 0), (2, 1))): p, q = top(*a), top(*b); c = tuple((p[k] + q[k]) / 2 - (.05 if k == 1 else 0) for k in range(3)); m.tube([p, c, q], .0028, Y, 5)
    for i in range(5):
        for j in range(2): x, y, z = top(i, j); m.ball((x, y, z + .008), .011, Mat('flat', '#c22a20', 0, .35, 0), 10); m.cyl((x, y, z), .004, .02, CHR, 'z', 6, d=1)
def glim(m): m.ground = False; m.box((0, 0, 0), (.02, .012, 1.0), GLO('#7f9cc8'), b=0)
def teaglass22(m):
    """What is in the drawer marked IT WAS HIM: four boxes of tea and a spoon."""
    m.ground = False
    for x, z, c, l in ((-.09, -.16, '#a8312a', '#e8d9a8'), (.08, -.15, '#2f6b4a', '#e8d9a8'), (-.08, -.02, '#c89a35', '#5a2320'), (.09, 0, '#34506e', '#e8d9a8')): m.box((x, -.06, z), (.13, .12, .085), PAP(c), r=(0, x * 40, 0), b=.003, seg=1); m.box((x, .0015, z), (.09, .002, .05), PAP(l), r=(0, x * 40, 0), b=0)
    m.box((0, -.115, .14), (.02, .006, .14), CHR, r=(0, 30, 0), b=.002, seg=1)
def pushpin(m): m.ground = False; m.cyl((0, 0, .012), .004, .02, Mat('flat', '#b8241c', 0, .4, 0), 'z', 10); m.ball((0, 0, .024), .007, Mat('flat', '#b8241c', 0, .4, 0), 10)
ALL = {k: v for k, v in list(globals().items()) if k in ('b14', 'door22', 'tube22', 'desk22', 'desk22b', 'filecab', 'drawer22', 'fullrow', 'folder', 'stampr', 'inkpad', 'phone22', 'desklamp', 'swivel', 'coats', 'radiator', 'lemonpot', 'dome22', 'flake', 'snowman', 'duster', 'pushpin', 'loaf', 'yarns', 'glim', 'teaglass22')}
PACKS = {'b14': list(ALL)}
