"""The score. Written as notes, played by sampled orchestra instruments (fluidsynth + an MIT-licensed soundfont), then mixed here.
Run: python tools/audio/music.py [track]"""
import os, struct, subprocess, sys, tempfile, concurrent.futures as cf
import numpy as np
import dsp
from dsp import SR, n, t, lp, hp, bp, noise, dec, sweep, fade, mix, encode, pack
from scipy import signal
SF = '/usr/share/sounds/sf3/MuseScore_General_Full.sf3'
N = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
def p(s):
    if isinstance(s, (int, np.integer)): return int(s)
    k = N[s[0]]; i = 1
    while s[i] in '#b': k += 1 if s[i] == '#' else -1; i += 1
    return k + 12 * (int(s[i:]) + 1)
PROG = dict(piano=0, glock=9, bells=14, organ=19, nylon=24, gtr=30, pick=34, violin=40, cello=42, bass=43, trem=44, pizz=45, harp=46, timp=47, strings=48, slow=49, choir=52, oohs=53, trumpet=56, bone=57, tuba=58, horn=60, brass=61, oboe=68, eng=69, bassoon=70, clar=71, picc=72, flute=73, sitar=104, shanai=111, taiko=116, tom=117, drums=-1)
PAN = dict(strings=-.25, trem=-.3, slow=.2, cello=.35, bass=.45, horn=-.4, trumpet=.25, bone=.4, tuba=.3, choir=0, picc=-.2, harp=-.55, glock=.5, eng=.1, oboe=-.1, nylon=-.3, piano=-.15, timp=.1, brass=.1, bells=.4, pizz=.3, shanai=.12, taiko=0, gtr=-.5, sitar=.35)
class Song:
    def __init__(s, bpm, beats): s.bpm = bpm; s.beats = beats; s.ch = {}; s.rng = np.random.default_rng(7); s.cc = {}
    def note(s, ins, at, pitch, d, v=80, hum=.012):
        a = max(0, at + (s.rng.normal(0, hum) if hum else 0)); s.ch.setdefault(ins, []).append((a, p(pitch), max(.05, d), int(np.clip(v + s.rng.normal(0, 3), 1, 127))))
    def line(s, ins, at, notes, v=80, leg=.95, tr=0):
        """notes: [(pitch or None, beats), ...]"""
        for q, d in notes:
            if q is not None: s.note(ins, at, p(q) + tr, d * leg, v if d < 1.4 else v + 4)
            at += d
        return at
    def chord(s, ins, at, ps, d, v=70, spread=0): [s.note(ins, at + i * spread, q, d, v) for i, q in enumerate(ps)]
    def swell(s, ins, at, d, a, b): s.cc.setdefault(ins, []).append((at, d, a, b))
    def midi(s, ins, passes=2):
        E = []; ch = 9 if ins == 'drums' else 0
        for k in range(passes):
            for a, q, d, v in s.ch[ins]: o = k * s.beats; E += [((a + o), 1, bytes([0x90 | ch, q, v])), (a + o + d, 0, bytes([0x80 | ch, q, 0]))]
            for at, d, a, b in s.cc.get(ins, []): E += [(k * s.beats + at + d * i / 16, 0, bytes([0xB0 | ch, 11, int(a + (b - a) * i / 16)])) for i in range(17)]
        E.sort(key=lambda e: (e[0], e[1])); out = b''; last = 0; vl = lambda x: (lambda l: bytes([(b | 0x80) for b in l[:-1]] + [l[-1]]))([(x >> 21) & 127, (x >> 14) & 127, (x >> 7) & 127, x & 127] if x > 0x1fffff else [(x >> 14) & 127, (x >> 7) & 127, x & 127] if x > 0x3fff else [(x >> 7) & 127, x & 127] if x > 127 else [x])
        if ch != 9: out += b'\0' + bytes([0xC0, PROG[ins]])
        for a, _, m in E: k = int(round(a * 480)); out += vl(k - last) + m; last = k
        out += b'\x60\xff\x2f\0'; tempo = int(60e6 / s.bpm); trk = b'\0\xff\x51\x03' + tempo.to_bytes(3, 'big') + out; return b'MThd' + struct.pack('>IHHH', 6, 0, 1, 480) + b'MTrk' + struct.pack('>I', len(trk)) + trk
    def play(s, ins, passes=2):
        with tempfile.TemporaryDirectory() as d:
            open(d + '/a.mid', 'wb').write(s.midi(ins, passes)); subprocess.run(['fluidsynth', '-ni', '-q', '-o', 'synth.dynamic-sample-loading=1', '-g', '.5', '-R', '0', '-C', '0', '-r', str(SR), '-O', 'float', '-T', 'raw', '-F', d + '/a.raw', SF, d + '/a.mid'], check=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); x = np.fromfile(d + '/a.raw', '<f4'); return x[:len(x) // 2 * 2].reshape(-1, 2).T.astype(float)
    def sec(s, b=None): return (s.beats if b is None else b) * 60 / s.bpm

HALL = None
def hall(tau=2.0, bright=4200):
    r = np.random.default_rng(3); L = n(tau * 1.6); q = np.arange(L) / SR; out = []
    for c in range(2):
        x = r.standard_normal(L); lo = signal.sosfilt(signal.butter(1, 900, 'lowpass', fs=SR, output='sos'), x) * np.exp(-q / (tau * .36)) * 1.4; hi = signal.sosfilt(signal.butter(1, bright, 'lowpass', fs=SR, output='sos'), x) * np.exp(-q / (tau * .18)); y = lo + hi; y[:n(.018)] *= np.linspace(0, 1, n(.018)) ** 2
        for at, g in [(.013 + c * .004, 5), (.021 + c * .003, 4), (.034 - c * .006, 3.4), (.047, 2.6)]: y[n(at)] += g
        y = hp(y, 130); out.append(y / np.sqrt((y ** 2).sum()))
    return np.array(out)
def conv(x, ir): m = x.shape[1]; return np.array([signal.fftconvolve(x[c], ir[c])[:m] for c in (0, 1)])
def pan(x, a): return np.array([x[0] * np.cos((a + 1) * np.pi / 4) * 1.41, x[1] * np.sin((a + 1) * np.pi / 4) * 1.41])
def hits(s, l, sec):
    """Big drums of our own under the sampled ones. l: [(beat, kind, gain)]"""
    k = {'boom': fade(sweep(1.6, 95, 38, .05) * dec(1.6, .42) + lp(noise(1.6) * dec(1.6, .06), 420) * 1.4, 0, .3), 'thud': fade(sweep(.7, 130, 56, .03) * dec(.7, .16) + bp(noise(.7) * dec(.7, .03), 200, 1500) * 1.2, 0, .1), 'tick': bp(noise(.09) * dec(.09, .012), 1800, 7000) * .7, 'snare': fade(bp(noise(.24) * dec(.24, .05), 900, 7500) + sweep(.24, 240, 180, .02) * dec(.24, .03), 0, .05), 'clank': fade(dsp.ring(.6, [212, 397, 611, 1033, 1712, 2650], [.12, .10, .08, .06, .04, .02], [1, .8, .8, .6, .5, .3]) + bp(noise(.6) * dec(.6, .02), 900, 5000), 0, .1)}
    x = np.zeros(n(sec * 2 + 2))
    for b, kd, g in l:
        for o in (0, s.beats): i = n((b + o) * 60 / s.bpm); y = k[kd]; m = min(len(y), len(x) - i); x[i:i + m] += y[:m] * g
    return np.array([x, x])
def render(s, gains, wet=.30, drums=None, dg=.35, tau=2.0, bright=4200, lpf=None):
    """Plays the loop twice and keeps the second pass, so tails wrap around the seam."""
    L = n(s.sec()); T = L * 2 + n(3); out = np.zeros((2, T)); send = np.zeros((2, T))
    for ins, (g, w) in gains.items():
        if ins not in s.ch: continue
        x = s.play(ins); m = min(x.shape[1], T); y = np.zeros((2, T)); y[:, :m] = x[:, :m]; y = pan(y, PAN.get(ins, 0)) * g; y = np.array([hp(c, 38 if ins in ('bass', 'timp', 'taiko', 'tuba', 'drums') else 90) for c in y]); out += y; send += y * w
    if drums: x = hits(s, drums, s.sec()); m = min(x.shape[1], T); out[:, :m] += x[:, :m] * dg; send[:, :m] += x[:, :m] * dg * .35
    out += conv(send, hall(tau, bright)) * wet * 6
    if lpf: out = np.array([lp(c, lpf, 1) for c in out])
    return out[:, L - n(.1):2 * L + n(.1)]
def master(x, rms=.13):
    e = np.sqrt(signal.fftconvolve((x ** 2).mean(0), np.ones(n(.25)) / n(.25), 'same').clip(1e-9)); g = np.minimum(1, (np.percentile(e, 80) / e) ** .35); x = x * g; x *= rms / np.sqrt((x ** 2).mean()); return np.tanh(x * 1.15) / np.tanh(1.15)

# ------------------------------------------------------------------ pieces
def triad(root, q='m', inv=0, o=3):
    r = p(root + str(o)); iv = {'m': (0, 3, 7), 'M': (0, 4, 7), 's': (0, 5, 7), 'd': (0, 3, 6), '7': (0, 4, 10), 'm7': (0, 3, 10), '5': (0, 7, 12)}[q]; c = [r + i for i in iv]
    for _ in range(inv): c = c[1:] + [c[0] + 12]
    return c
def menu():
    s = Song(66, 96); ch = [('D', '5'), ('Eb', 'M'), ('D', 'M'), ('C', 'm'), ('G', 'm'), ('Eb', 'M'), ('A', 'd'), ('D', 'M')] * 3
    for b, (r, q) in enumerate(ch):
        a = b * 4; k = b // 8; o = 3 if r not in ('G', 'A') else 2; s.chord('slow', a, triad(r, q, 0, o) + [p(r + str(o + 1))], 4.1, 52 + k * 9); s.note('bass', a, r + '1' if r not in ('C',) else 'C2', 4, 66 + k * 6); s.note('cello', a, r + str(2), 4, 60 + k * 8)
        if k: s.chord('horn', a + (0 if b % 2 else .02), triad(r, q, 1, o)[:3], 3.8, 44 + k * 12)
        if k == 2: s.chord('choir', a, triad(r, q, 0, 4), 4, 70); s.chord('strings', a, [p(r + '5'), p(r + '6')], 4, 60)
        for i, e in enumerate([0, 7, 12, 7, 16 if q in ('M', '7') else 15, 7, 12, 7]): s.note('nylon' if k < 2 else 'harp', a + i * .5, p(r + '3') + e, .9, 50 + (12 if i % 4 == 0 else 0) + k * 5)
    mel = [(None, 1), ('A4', 1.5), ('Bb4', .5), ('A4', 1), ('G4', 1), ('F#4', .5), ('G4', .25), ('F#4', .25), ('Eb4', 1), ('D4', 1), ('F#4', 3), ('G4', .5), ('A4', .5), ('G4', 1.5), ('Eb4', .5), ('C4', 1), ('Eb4', 1), ('Bb4', 1.5), ('A4', .5), ('G4', 1), ('A4', .5), ('Bb4', .5), ('G4', 2), ('Bb4', 1), ('C5', 1), ('C5', 1), ('A4', .5), ('Bb4', .25), ('A4', .25), ('G4', 1), ('Eb4', 1), ('D4', 4)]
    s.line('shanai', 32, [(q, d) for q, d in mel], 62, .98); s.line('eng', 0, [(q, d) for q, d in mel], 66, .98); s.line('horn', 64, mel, 92, .98); s.line('trumpet', 64, mel, 66, .98, 12); s.line('strings', 64, mel, 84, .98, 12)
    for b in range(24): s.note('timp', b * 4, 'D2' if b % 8 in (0, 2, 7) else 'G2' if b % 8 == 4 else 'A2', 1, 40 + (b // 8) * 22); 
    dr = [(b * 4 + o, 'boom', g) for b in range(8, 24) for o, g in ((0, .8), (2.5, .35))] + [(b * 4 + o, 'thud', g) for b in range(16, 24) for o, g in ((1, .4), (1.5, .3), (3, .5), (3.25, .25), (3.5, .4), (3.75, .3))]
    for a, l, v0, v1 in [(0, 32, 70, 100), (32, 32, 78, 110), (64, 28, 100, 127), (92, 4, 110, 70)]:
        for i in ('slow', 'cello', 'bass'): s.swell(i, a, l, v0, v1)
    return {'menu': master(render(s, dict(slow=(1, 1), bass=(.9, .4), cello=(.8, .8), horn=(.9, 1.2), choir=(1.0, 1.4), strings=(.8, 1), nylon=(.8, .7), harp=(.9, .8), eng=(1.2, 1.4), shanai=(.38, 1.6), trumpet=(.5, 1.2), timp=(.9, 1)), .36, dr, .30, 2.6), .12)}
def coalition():
    s = Song(104, 64); T = Song(104, 64); F = Song(104, 64); prog = [('D', 'm'), ('D', 'm'), ('Bb', 'M'), ('C', 'M'), ('D', 'm'), ('F', 'M'), ('G', 'm'), ('A', 's')] * 2; oc = lambda r: 2 if r in ('F', 'G', 'A', 'Bb') else 3
    for b, (r, q) in enumerate(prog):
        a = b * 4; o = oc(r); s.chord('slow', a, triad(r, q, 0, o) + [p(r + str(o + 1))], 4.05, 56); s.note('bass', a, r + ('1' if o == 3 else '1'), 4, 64); s.note('cello', a, r + '2', 4, 58)
        for i, e in enumerate((0, 7, 12, 14)): 
            if (b + i) % 3 != 1: s.note('piano', a + i, p(r + str(o + 1)) + e, 2.2, 38 + 9 * (i == 0))
        for i in range(16):
            acc = i % 8 in (0, 3, 6); T.note('pizz', a + i * .25, p(r + str(o)) + (0, 0, 12, 0, 0, 7, 0, 12)[i % 8], .2, 78 if acc else 54); T.note('cello', a + i * .25, p(r + '2') + (0 if i % 8 < 6 else 7), .18, 84 if acc else 58)
            F.note('strings', a + i * .25, p(r + str(o + 1)) + (0, 3 if q in ('m',) else 4 if q == 'M' else 5, 7, 12, 7, 3 if q == 'm' else 4 if q == 'M' else 5, 7, 12)[i % 8], .2, 96 if acc else 70)
        T.chord('trem', a, [p(r + '4'), p(r + '5')], 4, 48 + (b % 8) * 4); F.chord('bone', a, triad(r, '5', 0, 2), .5, 104); F.chord('bone', a + 2.5, triad(r, '5', 0, 2), .4, 92); F.chord('horn', a, triad(r, q, 1, o), 1.4, 100); F.chord('horn', a + 2.5, triad(r, q, 1, o), 1.2, 94); F.note('tuba', a, r + ('1' if o == 3 else '1'), 3.6, 98)
    hm = [('D4', 3), ('E4', .5), ('F4', .5), ('A4', 3), ('G4', 1), ('F4', 2), ('E4', 1), ('D4', 1), ('E4', 3), ('C4', 1), ('D4', 3), ('F4', 1), ('A4', 2), ('C5', 2), ('Bb4', 2), ('A4', 1), ('G4', 1), ('A4', 4)]
    s.line('horn', 32, hm, 50, .98); F.line('trumpet', 32, hm, 92, .96, 0); F.line('horn', 32, hm, 104, .96); F.line('strings', 32, hm, 90, .96, 12)
    td = [(b * 4 + o, k, g) for b in range(16) for o, k, g in ((0, 'thud', .55), (1.5, 'thud', .3), (3, 'thud', .4))] + [(i * .5, 'tick', .16 if i % 2 else .28) for i in range(128)]
    fd = [(b * 4 + o, k, g) for b in range(16) for o, k, g in ((0, 'boom', 1), (.75, 'thud', .6), (1, 'snare', .5), (1.5, 'boom', .6), (2.25, 'thud', .5), (2.5, 'boom', .8), (3, 'snare', .6), (3.5, 'thud', .6), (3.75, 'thud', .5))] + [(b * 4 + 3.5, 'clank', .3) for b in range(1, 16, 2)] + [(60 + i * .25, 'boom' if i % 2 else 'thud', .5 + i * .03) for i in range(16)]
    return {'us_calm': master(render(s, dict(slow=(1, 1.1), bass=(.8, .4), cello=(.7, .8), piano=(.8, 1.3), horn=(.8, 1.5)), .4, None, 0, 2.6), .085), 'us_tense': master(render(T, dict(pizz=(1.2, .6), cello=(1.0, .5), trem=(.6, 1.1)), .26, td, .55), .085), 'us_fight': master(render(F, dict(strings=(.9, .7), bone=(.9, .8), horn=(1.0, .9), tuba=(.9, .5), trumpet=(.7, .9)), .26, fd, .42), .135)}
def armor():
    s = Song(92, 64); T = Song(92, 64); F = Song(92, 64); prog = [('E', 'm'), ('E', 'm'), ('G', 'M'), ('F#', 'd'), ('E', 'm'), ('C', 'M'), ('A', 'm'), ('B', 's')] * 2
    for b, (r, q) in enumerate(prog):
        a = b * 4; o = 2 if r in ('G', 'A', 'B', 'F#') else 3; s.chord('slow', a, triad(r, q, 0, o), 4.1, 58); s.note('bass', a, r + '1', 4, 70); s.chord('oohs', a, triad(r, q, 1, o + 1), 4, 42 + (b % 4) * 5)
        for i in range(16):
            acc = i % 16 in (0, 3, 6, 10, 12); T.note('cello', a + i * .25, p(r + '2') + (12 if i % 16 in (6, 14) else 0), .17, 92 if acc else 56); T.note('bass', a + i * .25, p(r + '1'), .17, 88 if acc else 50)
            if i % 16 in (0, 3, 6, 10, 12): F.chord('gtr', a + i * .25, [p(r + '1') + 12, p(r + '1') + 19], .22, 88); F.chord('bone', a + i * .25, [p(r + '2'), p(r + '2') + 7], .24, 104)
            F.note('strings', a + i * .25, p(r + str(o + 1)) + (0, 7, 12, 7)[i % 4] + (12 if b % 8 > 3 else 0), .2, 92 if i % 4 == 0 else 66)
        F.chord('horn', a, triad(r, q, 1, o), 3.7, 96); F.note('tuba', a, r + '1', 3.8, 104); F.chord('choir', a, triad(r, q, 0, o + 1), 3.9, 84)
    m = [('B3', 2), ('E4', 1.5), ('F#4', .5), ('G4', 3), ('F#4', .5), ('E4', .5), ('D4', 2), ('G4', 1), ('B4', 1), ('A4', 2), ('F#4', 2), ('G4', 2), ('B4', 1.5), ('C5', .5), ('C5', 2), ('B4', 1), ('G4', 1), ('A4', 1.5), ('G4', .5), ('E4', 2), ('F#4', 2), ('B4', 2)]
    s.line('eng', 32, m, 58, .98); F.line('horn', 32, m, 112, .97); F.line('trumpet', 32, m, 100, .97, 12); F.line('strings', 32, m, 92, .97, 12); F.line('bone', 32, m, 100, .97, -12)
    td = [(b * 4 + o, k, g) for b in range(16) for o, k, g in ((0, 'boom', .8), (.75, 'thud', .35), (1.5, 'thud', .4), (2.5, 'boom', .5), (3, 'clank', .16))]
    fd = [(b * 4 + o, k, g) for b in range(16) for o, k, g in ((0, 'boom', 1.2), (.75, 'boom', .7), (1, 'snare', .5), (1.5, 'boom', .8), (2, 'clank', .22), (2.5, 'boom', .9), (3, 'snare', .7), (3.25, 'thud', .5), (3.5, 'thud', .6), (3.75, 'thud', .6))]
    return {'ar_calm': master(render(s, dict(slow=(1, 1.1), bass=(.9, .4), oohs=(.8, 1.4), eng=(1.0, 1.5)), .42, None, 0, 2.8), .085), 'ar_tense': master(render(T, dict(cello=(1.1, .5), bass=(.9, .3)), .26, td, .55), .095), 'ar_fight': master(render(F, dict(strings=(.8, .7), bone=(.8, .8), horn=(1, .9), tuba=(.9, .5), gtr=(.30, .4), choir=(.9, 1.2), trumpet=(.7, 1)), .28, fd, .42), .14)}
VERSE = [('C5', 1.5), ('C5', .5), ('F5', 2), ('E5', .75), ('F5', .25), ('G5', 1), ('C5', 2), ('F5', 1.5), ('G5', .5), ('A5', 2), ('G5', .75), ('F5', .25), ('G5', 3), ('A5', 1.5), ('A5', .5), ('Bb5', 1), ('A5', 1), ('G5', 1), ('F5', 1), ('D5', 2), ('E5', 1), ('F5', 1), ('G5', 1), ('E5', 1), ('F5', 3), ('C5', 1)]
CHOR = [('C6', 2), ('A5', 1), ('F5', 1), ('Bb5', 1.5), ('A5', .5), ('G5', 2), ('A5', 2), ('F5', 1), ('D5', 1), ('G5', 1), ('A5', .5), ('G5', .5), ('C5', 2), ('F5', 1), ('G5', 1), ('A5', 1), ('Bb5', 1), ('C6', 1.5), ('D6', .5), ('C6', 1), ('A5', 1), ('Bb5', 1), ('G5', 1), ('A5', .5), ('G5', .5), ('E5', 1), ('F5', 4)]
VC = [('F', 'M'), ('C', 'M'), ('D', 'm'), ('C', 'M'), ('F', 'M'), ('Bb', 'M'), ('C', '7'), ('F', 'M')]; CC = [('F', 'M'), ('G', 'm'), ('D', 'm'), ('C', 'M'), ('Bb', 'M'), ('F', 'M'), ('C', '7'), ('F', 'M')]
def anthem():
    """A state anthem that cannot stop rising. Each chorus climbs a semitone, because modesty is for other nations."""
    bars = 4 + 16 + 8 + 8 + 8 + 4; s = Song(114, bars * 4); dr = []
    def harm(a, r, q, tr, big):
        o = 2 if r in ('F', 'G', 'Bb') else 3; c = [x + tr for x in triad(r, q, 0, o)]; rt = p(r + '2') + tr
        for i in range(4): s.note('tuba', a + i, rt if i % 2 == 0 else rt - 5, .55, 98); s.note('bass', a + i, rt - 12 if i % 2 == 0 else rt - 5, .5, 88)
        for i in range(4): s.chord('horn', a + i + .5, [x + 12 for x in c], .3, 76)
        s.chord('bone', a, [x + 12 for x in c], 1.8 if big else .8, 92); s.chord('bone', a + 2, [x + 12 for x in c], 1.8 if big else .8, 84); s.note('timp', a, rt, .8, 90)
        if big: s.chord('choir', a, [x + 24 for x in c], 3.9, 104); s.chord('strings', a, [x + 12 for x in c], 3.9, 72)
        for o2, k, g in ((0, 'boom', .7), (2, 'boom', .5), (1, 'snare', .5), (3, 'snare', .55), (2.75, 'snare', .25), (3.5, 'snare', .35), (3.75, 'snare', .35)): dr.append((a + o2, k, g))
    for i, (c, l) in enumerate([(['C4', 'F4', 'A4'], 1.5), (['C4', 'F4', 'A4'], .5), (['F4', 'A4', 'C5'], 2), (['Db4', 'F4', 'Ab4'], 2), (['Eb4', 'G4', 'Bb4'], 2), (['F4', 'A4', 'C5'], 6), (['E4', 'G4', 'C5'], 2)]):
        a = sum([1.5, .5, 2, 2, 2, 6, 2][:i]); s.chord('trumpet', a, c, l * .93, 108); s.chord('bone', a, [p(x) - 12 for x in c], l * .93, 104); s.chord('horn', a, c, l * .93, 100); s.note('timp', a, 'F2' if i != 3 else 'Db2', .8, 104); dr.append((a, 'boom', 1))
    for i in range(32): dr.append((8 + i * .25, 'snare', .12 + i * .012))
    a = 16
    for rep in range(2):
        s.line('trumpet', a, VERSE, 96, .9, -12); s.line('clar', a, VERSE, 80, .9); s.line('picc', a, VERSE, 70 + rep * 14, .85, 0)
        if rep: s.line('choir', a, VERSE, 108, .97, -12); s.line('strings', a, VERSE, 92, .95)
        for b, (r, q) in enumerate(VC): harm(a + b * 4, r, q, 0, rep == 1)
        a += 32
    for k in range(3):
        tr = k; s.line('trumpet', a, CHOR, 112, .94, tr - 12); s.line('trumpet', a, CHOR, 96, .94, tr); s.line('choir', a, CHOR, 118, .98, tr); s.line('choir', a, CHOR, 112, .98, tr - 12); s.line('strings', a, CHOR, 100, .96, tr); s.line('glock', a, CHOR, 78, .5, tr + 12); s.line('horn', a, CHOR, 100, .95, tr - 12)
        for b, (r, q) in enumerate(CC): harm(a + b * 4, r, q, tr, True); [s.note('picc', a + b * 4 + i * .25, p('F6') + tr + (0, 2, 4, 2)[i % 4] + (0 if b % 2 else -5), .2, 66) for i in range(8, 16)]
        for b in (0, 4): s.note('bells', a + b * 4, p('F4') + tr, 6, 110); s.note('drums', a + b * 4, 49, 2, 112)
        a += 32
        if k < 2: [dr.append((a - 2 + i * .25, 'boom' if i % 2 else 'snare', .5 + i * .06)) for i in range(8)]
    for i, (r, q, l) in enumerate([('Eb', 'M', 4), ('F', 'M', 4), ('G', 'M', 4), ('C', '7', 4)]):
        c = triad(r, q, 0, 4); s.chord('trumpet', a, c, l * .95, 116); s.chord('choir', a, [x + 12 for x in c] + c, l * .98, 120); s.chord('bone', a, [x - 12 for x in c], l * .95, 112); s.chord('strings', a, [x + 12 for x in c], l, 100); s.note('tuba', a, r + '2', l * .95, 112); s.note('timp', a, r + '2', 1, 116); s.note('bells', a, r + '4', 5, 116); s.note('drums', a, 49, 3, 118)
        for j in range(16): dr.append((a + j * .25, 'snare', .25 + .03 * j)); dr.append((a, 'boom', 1.1))
        a += l
    return {'rir_anthem': master(render(s, dict(trumpet=(.85, .9), choir=(1.15, 1.2), strings=(.6, .9), horn=(.7, .9), bone=(.8, .8), tuba=(.9, .5), bass=(.6, .3), clar=(.5, .6), picc=(.42, .8), glock=(.5, .8), bells=(.7, 1.2), timp=(1, .9), drums=(.6, .8)), .32, dr, .34, 2.4), .15)}
def ririwar():
    """The same tune at war: the chorus over a galloping ostinato."""
    s = Song(140, 64); dr = []; C = Song(140, 64)
    for k in range(2):
        a = k * 32; tr = -3 + k * 2; s.line('horn', a, CHOR, 108, .95, tr - 12); s.line('trumpet', a, CHOR, 104, .95, tr); s.line('choir', a, CHOR, 116, .98, tr); s.line('strings', a, CHOR, 84, .95, tr + (12 if k else 0))
        for b, (r, q) in enumerate(CC):
            x = a + b * 4; o = 2 if r in ('F', 'G', 'Bb') else 3; c = [v + tr for v in triad(r, q, 0, o)]; s.chord('bone', x, c, .6, 104); s.chord('bone', x + 1.5, c, .4, 92); s.chord('bone', x + 2.5, c, 1.2, 98); s.note('tuba', x, p(r + '2') + tr, 3.6, 104)
            for i in range(16): s.note('cello', x + i * .25, c[(0, 0, 2, 1)[i % 4]], .18, 96 if i % 4 == 0 else 68); C.note('pizz', x + i * .25, c[(0, 2, 1, 2)[i % 4]] + 12, .2, 74 if i % 4 == 0 else 48)
            C.chord('slow', x, [v + 12 for v in c], 4, 62); C.note('bass', x, p(r + '1') + tr, 4, 74)
            dr += [(x + o2, kd, g) for o2, kd, g in ((0, 'boom', 1), (.5, 'thud', .5), (.75, 'thud', .5), (1, 'snare', .6), (1.5, 'boom', .7), (1.75, 'thud', .5), (2, 'boom', .7), (2.5, 'thud', .5), (2.75, 'thud', .5), (3, 'snare', .7), (3.5, 'boom', .6), (3.75, 'snare', .4))]
        s.note('drums', a, 49, 3, 118); s.note('bells', a, p('F4') + tr, 6, 110)
    C.line('clar', 0, CHOR, 60, .95, -15); C.line('horn', 32, CHOR, 60, .95, -13); cd = [(b * 2, 'thud', .4) for b in range(32)] + [(i * .5, 'tick', .2) for i in range(128)]
    return {'rir_fight': master(render(s, dict(horn=(1, .9), trumpet=(.75, .9), choir=(1.1, 1.2), strings=(.7, .8), bone=(.8, .7), tuba=(.9, .5), cello=(.9, .5), drums=(.6, .8), bells=(.6, 1)), .3, dr, .40, 2.2), .145), 'rir_calm': master(render(C, dict(slow=(.9, 1.1), bass=(.8, .4), pizz=(1, .7), clar=(.9, 1.1), horn=(.8, 1.2)), .34, cd, .35, 2.4), .085)}
def stingers():
    out = {}; 
    def go(nm, s, g, dr, sec, rms): x = render(s, g, .34, dr, .4, 2.6)[:, n(.1):n(.1) + n(sec)]; x = np.array([fade(c, 0, 1.6) for c in x]); out[nm] = master(x, rms)
    s = Song(84, 32); s.chord('strings', 0, ['D4', 'A4', 'D5', 'F5'], 2, 84); s.chord('horn', 0, ['D3', 'A3', 'F4'], 2, 96); s.chord('strings', 2, ['Bb3', 'F4', 'D5', 'F5'], 2, 88); s.chord('horn', 2, ['Bb2', 'F3', 'D4'], 2, 96); s.chord('strings', 4, ['D4', 'A4', 'D5', 'F#5', 'A5'], 6, 100); s.chord('horn', 4, ['D3', 'A3', 'F#4'], 6, 104); s.chord('trumpet', 4, ['D4', 'A4'], 5, 84); s.note('bass', 0, 'D2', 2, 90); s.note('bass', 2, 'Bb1', 2, 90); s.note('bass', 4, 'D2', 6, 100); s.note('timp', 4, 'D2', 2, 110); go('win_us', s, dict(strings=(1, 1), horn=(1, 1), trumpet=(.6, 1), bass=(.8, .4), timp=(1, 1)), [(0, 'boom', .7), (2, 'boom', .7), (4, 'boom', 1.2)], 9, .13)
    s = Song(114, 40); s.line('trumpet', 0, CHOR[-7:], 116, .94, -10); s.line('choir', 0, CHOR[-7:], 118, .98, 2); s.line('strings', 0, CHOR[-7:], 100, .96, 2); s.chord('trumpet', 4, ['G4', 'B4', 'D5', 'G5'], 6, 120); s.chord('bone', 0, ['D3', 'A3', 'C4'], 4, 108); s.chord('bone', 4, ['G2', 'D3', 'G3', 'B3'], 6, 116); s.note('tuba', 4, 'G2', 6, 110); s.note('bells', 4, 'G4', 8, 118); s.note('drums', 4, 49, 4, 120); go('win_rir', s, dict(trumpet=(.9, .9), choir=(1.2, 1.2), strings=(.7, .9), bone=(.8, .8), tuba=(.9, .5), bells=(.7, 1), drums=(.7, .8)), [(i * .25, 'snare', .3 + i * .03) for i in range(16)] + [(4, 'boom', 1.3), (6, 'boom', .7), (7, 'boom', .7), (8, 'boom', 1.2)], 7.5, .15)
    s = Song(60, 24); s.chord('slow', 0, ['D3', 'A3', 'F4'], 3, 70); s.chord('slow', 3, ['C#3', 'A3', 'E4'], 5, 60); s.note('bass', 0, 'D2', 3, 84); s.note('bass', 3, 'A1', 5, 80); s.line('eng', 0, [('A4', 1.5), ('G4', .5), ('F4', 1), ('E4', 4)], 66); go('fail', s, dict(slow=(1, 1.1), bass=(.9, .5), eng=(1, 1.5)), [(0, 'boom', .9), (3, 'boom', .5)], 8.5, .1)
    return out
def layers(nm, bpm, prog, mel, lead, calm, tense, fight, seed=0, low='D', fk=1.0):
    """Three layers of the same sixteen bars: quiet, uneasy, and all of it. Every campaign theme since Round 2 is built this way."""
    s = Song(bpm, 64); T = Song(bpm, 64); F = Song(bpm, 64); oc = lambda r: 2 if r in ('F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B') else 3
    for b, (r, q) in enumerate(prog):
        a = b * 4; o = oc(r); c = triad(r, q, 0, o); calm(s, a, b, r, q, o, c); tense(T, a, b, r, q, o, c); fight(F, a, b, r, q, o, c)
    for ins, at, v, tr in lead[0]: s.line(ins, at, mel, v, .98, tr)
    for ins, at, v, tr in lead[1]: F.line(ins, at, mel, v, .96, tr)
    return s, T, F
def night():
    """A city with the lights going out. The oud part is Faisal's."""
    prog = [('D', 'M'), ('Eb', 'M'), ('D', 'M'), ('C', 'm'), ('G', 'm'), ('Eb', 'M'), ('C', 'm'), ('D', 'M')] * 2
    mel = [('D4', 1), ('Eb4', .5), ('F#4', .5), ('G4', 1.5), ('F#4', .5), ('Eb4', 2), ('F#4', 1), ('D4', 1), ('A4', 1.5), ('Bb4', .5), ('A4', 1), ('G4', 1), ('F#4', .5), ('G4', .25), ('F#4', .25), ('Eb4', 1), ('D4', 2), ('G4', 1), ('A4', .5), ('Bb4', .5), ('C5', 1.5), ('Bb4', .5), ('A4', 1), ('Bb4', .5), ('A4', .5), ('G4', 2), ('Eb4', 1), ('G4', .5), ('F#4', .5), ('Eb4', 1), ('C4', 1), ('D4', 4)]
    def calm(s, a, b, r, q, o, c):
        s.chord('slow', a, c + [p(r + str(o + 1))], 4.1, 46); s.note('bass', a, r + '1' if r != 'C' else 'C2', 4, 58)
        for i, e in enumerate((0, 7, 12, 7, 15 if q == 'm' else 16, 12)): s.note('nylon', a + i * .5 + (1 if b % 2 else 0), p(r + '3') + e, .9, 42 + 8 * (i == 0))
    def tense(s, a, b, r, q, o, c):
        for i in range(16): s.note('pizz', a + i * .25, p(r + str(o)) + (0, 12, 0, 7, 0, 0, 12, 1 if r == 'D' else 7)[i % 8], .18, 76 if i % 8 in (0, 3, 6) else 48); s.note('bass', a + i * .25, p(r + '1' if r != 'C' else 'C2'), .16, 78 if i % 8 in (0, 3, 6) else 0) if i % 8 in (0, 3, 6) else None
        s.chord('trem', a, [c[0] + 12, c[2] + 12], 4, 44 + (b % 8) * 4)
    def fight(s, a, b, r, q, o, c):
        for i in range(16): s.note('strings', a + i * .25, c[(0, 1, 2, 1)[i % 4]] + 12 + (12 if i % 8 > 5 else 0), .2, 96 if i % 8 in (0, 3, 6) else 66); s.note('cello', a + i * .25, p(r + '2'), .18, 96 if i % 8 in (0, 3, 6) else 62)
        for x, d in ((0, 1.2), (1.5, .5), (2.5, 1.2)): s.chord('bone', a + x, [c[0], c[2]], d, 98); s.chord('horn', a + x, c, d, 92)
        s.note('tuba', a, r + '1' if r != 'C' else 'C2', 3.6, 100)
    s, T, F = layers('night', 96, prog, mel, ([('nylon', 0, 74, 0), ('eng', 32, 56, 0)], [('shanai', 0, 84, 0), ('horn', 32, 104, 0), ('strings', 32, 88, 12)]), calm, tense, fight)
    td = [(b * 4 + o, k, g) for b in range(16) for o, k, g in ((0, 'boom', .6), (.75, 'thud', .3), (1.5, 'thud', .45), (3, 'thud', .3))] + [(i * .5 + .25, 'tick', .14) for i in range(128)]
    fd = [(b * 4 + o, k, g) for b in range(16) for o, k, g in ((0, 'boom', 1.1), (.75, 'boom', .6), (1, 'snare', .45), (1.5, 'boom', .8), (2.25, 'thud', .6), (2.5, 'boom', .7), (3, 'snare', .6), (3.25, 'thud', .5), (3.5, 'thud', .6))]
    return {'night_calm': master(render(s, dict(slow=(.9, 1.2), bass=(.8, .4), nylon=(1.2, 1.1), eng=(.8, 1.5)), .42, None, 0, 2.8), .08), 'night_tense': master(render(T, dict(pizz=(1.1, .6), bass=(.9, .3), trem=(.6, 1.1)), .28, td, .5), .085), 'night_fight': master(render(F, dict(strings=(.8, .7), cello=(1, .5), bone=(.8, .8), horn=(.9, .9), tuba=(.9, .5), shanai=(.42, 1.3)), .28, fd, .42), .135)}
def stealth():
    """For Wren, who would prefer that nobody heard any of it."""
    prog = [('C#', 'm'), ('C#', 'm'), ('A', 'M'), ('A', 'M'), ('F#', 'm'), ('F#', 'm'), ('G#', 's'), ('G#', 'M')] * 2; N.setdefault('G', 7)
    mel = [(None, 2), ('G#4', 1), ('E4', 1), ('C#4', 3), (None, 1), ('E4', 1), ('F#4', 1), ('E4', 1), ('C#4', 1), ('A3', 4), ('C#4', 1.5), ('E4', .5), ('F#4', 2), ('A4', 1), ('G#4', 1), ('F#4', 2), ('G#4', 3), ('C#5', 1), ('C5', 4)]
    def calm(s, a, b, r, q, o, c): s.chord('slow', a, c, 4.1, 42); s.note('bass', a, r + '1', 4, 60); [s.note('piano', a + x, p(r + str(o + 1)) + e, 2.4, 40 + 6 * (x == 0)) for x, e in ((0, 0), (1.5, 7), (3, 12))]
    def tense(s, a, b, r, q, o, c):
        for i in range(16):
            if i % 16 in (0, 2, 3, 6, 8, 11, 14): s.note('bass', a + i * .25, p(r + '1') + (12 if i in (6, 14) else 0), .2, 84); s.note('cello', a + i * .25, p(r + '2') + (12 if i in (6, 14) else 0), .16, 74)
            if i % 4 == 2: s.note('glock', a + i * .25, c[(i // 4) % 3] + 24, .3, 34)
        s.chord('trem', a, [c[0] + 12, c[1] + 12], 4, 40 + (b % 8) * 4)
    def fight(s, a, b, r, q, o, c):
        for i in range(16): s.note('strings', a + i * .25, c[(0, 2, 1, 2, 0, 1, 2, 1)[i % 8]] + 12, .19, 92 if i % 16 in (0, 3, 6, 10, 12) else 62)
        for i in (0, .75, 1.5, 2.5, 3): s.chord('gtr', a + i, [p(r + '1') + 12, p(r + '1') + 19], .3, 86); s.chord('bone', a + i, [c[0], c[2]], .3, 98)
        s.chord('horn', a, c, 3.7, 92); s.note('tuba', a, r + '1', 3.6, 98)
    s, T, F = layers('stl', 112, prog, mel, ([('eng', 32, 54, 0)], [('horn', 0, 104, 0), ('trumpet', 32, 92, 12), ('horn', 32, 104, 0), ('strings', 32, 86, 12)]), calm, tense, fight)
    td = [(b * 4 + o, k, g) for b in range(16) for o, k, g in ((0, 'thud', .55), (1.5, 'thud', .3), (2.75, 'thud', .35))] + [(i * .25, 'tick', .22 if i % 4 == 0 else .10) for i in range(256)]
    fd = [(b * 4 + o, k, g) for b in range(16) for o, k, g in ((0, 'boom', 1.1), (.75, 'thud', .6), (1, 'snare', .55), (1.5, 'boom', .7), (2.5, 'boom', .8), (3, 'snare', .65), (3.5, 'thud', .6), (3.75, 'snare', .3))]
    return {'stl_calm': master(render(s, dict(slow=(.8, 1.2), bass=(.9, .4), piano=(.8, 1.4), eng=(.8, 1.6)), .44, None, 0, 3.0), .075), 'stl_tense': master(render(T, dict(bass=(1, .3), cello=(.8, .5), glock=(.5, 1.4), trem=(.5, 1.2)), .28, td, .5), .085), 'stl_fight': master(render(F, dict(strings=(.8, .7), gtr=(.3, .4), bone=(.8, .8), horn=(.9, .9), tuba=(.9, .5), trumpet=(.6, 1)), .28, fd, .42), .135)}
def final():
    """The end of the war. The first notes of the coalition theme, slowed down until they mean something else."""
    prog = [('D', 'm'), ('Bb', 'M'), ('F', 'M'), ('C', 'M'), ('G', 'm'), ('D', 'm'), ('A', 's'), ('A', 'M')] * 2
    mel = [('D4', 3), ('E4', .5), ('F4', .5), ('A4', 3), ('G4', 1), ('F4', 2), ('A4', 1), ('C5', 1), ('C5', 2), ('Bb4', 1), ('G4', 1), ('Bb4', 3), ('A4', 1), ('F4', 2), ('E4', 1), ('F4', 1), ('E4', 3), ('D4', 1), ('C#4', 4)]
    def calm(s, a, b, r, q, o, c): s.chord('slow', a, c + [c[0] + 12], 4.1, 54); s.note('cello', a, r + '2', 4, 60); s.note('bass', a, r + '1' if r != 'C' else 'C2', 4, 64); s.chord('oohs', a, [x + 12 for x in c], 4, 40)
    def tense(s, a, b, r, q, o, c):
        for i in range(16): s.note('cello', a + i * .25, p(r + '2') + (0 if i % 8 != 7 else 7), .18, 88 if i % 4 == 0 else 54)
        s.chord('trem', a, [x + 12 for x in c], 4, 48 + (b % 8) * 4); s.note('timp', a, r + '2', .8, 74)
    def fight(s, a, b, r, q, o, c):
        for i in range(16): s.note('strings', a + i * .25, c[(0, 1, 2, 1)[i % 4]] + 12 + (12 if b > 7 else 0), .2, 94 if i % 4 == 0 else 66); s.note('cello', a + i * .25, p(r + '2'), .18, 90 if i % 4 == 0 else 60)
        s.chord('choir', a, [x + 12 for x in c], 3.9, 108); s.chord('horn', a, c, 1.8, 104); s.chord('horn', a + 2, c, 1.8, 98); s.chord('bone', a, [x - 12 for x in c], 3.6, 100); s.note('tuba', a, r + '1' if r != 'C' else 'C2', 3.8, 104); s.note('timp', a, r + '2', .8, 104)
    s, T, F = layers('fin', 88, prog, mel, ([('eng', 0, 60, 0), ('horn', 32, 58, 0)], [('horn', 0, 112, 0), ('trumpet', 32, 104, 12), ('choir', 32, 118, 12), ('strings', 32, 96, 24)]), calm, tense, fight)
    td = [(b * 4 + o, k, g) for b in range(16) for o, k, g in ((0, 'boom', .8), (1.5, 'thud', .4), (2, 'thud', .3), (3, 'thud', .4), (3.5, 'thud', .25))]; fd = [(b * 4 + o, k, g) for b in range(16) for o, k, g in ((0, 'boom', 1.2), (.75, 'thud', .6), (1, 'snare', .5), (1.5, 'boom', .7), (2, 'boom', .9), (2.75, 'thud', .6), (3, 'snare', .7), (3.5, 'boom', .5), (3.75, 'thud', .6))]
    return {'fin_calm': master(render(s, dict(slow=(1, 1.2), bass=(.8, .4), cello=(.8, .9), oohs=(.7, 1.4), eng=(.9, 1.5), horn=(.8, 1.4)), .44, None, 0, 3.0), .085), 'fin_tense': master(render(T, dict(cello=(1.1, .5), trem=(.7, 1.1), timp=(.9, .9)), .3, td, .55), .09), 'fin_fight': master(render(F, dict(strings=(.8, .7), cello=(.9, .5), choir=(1.1, 1.2), horn=(1, .9), bone=(.8, .8), tuba=(.9, .5), trumpet=(.7, 1), timp=(.8, .9)), .3, fd, .42, 2.4), .145)}
def quiet():
    """After the flash, a street in Detroit, and nine years later."""
    out = {}; s = Song(50, 32)
    for i, (l, u) in enumerate([('D2', 'A2'), ('D2', 'Bb2'), ('C2', 'G2'), ('D2', 'A2')]): s.chord('slow', i * 8, [l, u], 8.4, 58); s.note('bass', i * 8, p(l) - 12, 8.2, 62); s.chord('oohs', i * 8 + 2, [p(u) + 12, p(u) + 13 if i == 1 else p(u) + 17], 6, 34)
    s.line('cello', 0, [(None, 4), ('A3', 3), ('Bb3', 1), ('A3', 4), (None, 2), ('F3', 2), ('E3', 3), ('G3', 1), ('F3', 2), ('E3', 2), ('D3', 8)], 64, .98); out['ash'] = master(render(s, dict(slow=(1, 1.3), bass=(.9, .5), oohs=(.7, 1.6), cello=(1.0, 1.7)), .5, None, 0, 3.6, 3000), .075)
    s = Song(72, 64); ch = [('G', 'M'), ('D', 'M'), ('E', 'm'), ('C', 'M'), ('G', 'M'), ('D', 'M'), ('C', 'M'), ('C', 'M')] * 2; mel = [('B4', 1.5), ('A4', .5), ('G4', 1), ('D4', 1), ('F#4', 2), ('A4', 2), ('G4', 1.5), ('F#4', .5), ('E4', 1), ('B3', 1), ('C4', 1), ('E4', 1), ('G4', 2), ('B4', 1.5), ('C5', .5), ('D5', 1), ('B4', 1), ('A4', 2), ('F#4', 1), ('D4', 1), ('E4', 2), ('G4', 2), ('E4', 4)]
    for b, (r, q) in enumerate(ch):
        a = b * 4; c = triad(r, q, 0, 2 if r in ('G',) else 3); s.note('piano', a, r + '2', 3.6, 46); [s.note('piano', a + .5 + i * .5, c[(1, 2, 0, 2, 1, 2, 0)[i]] + (12 if (1, 2, 0, 2, 1, 2, 0)[i] == 0 else 0), 1.2, 34 + (i == 1) * 6, .02) for i in range(7)]
        if b > 7: s.chord('slow', a, c, 4.1, 34)
    s.line('piano', 0, mel, 60, 1.0); s.line('piano', 32, mel, 64, 1.0, 12); s.line('cello', 32, mel, 50, .98, -12); out['detroit'] = master(render(s, dict(piano=(1.5, 1.2), slow=(.6, 1.2), cello=(.7, 1.4)), .4, None, 0, 2.8), .075)
    s = Song(66, 64); ch = [('D', 'm'), ('Bb', 'M'), ('F', 'M'), ('C', 'M'), ('G', 'm'), ('Bb', 'M'), ('F', 'M'), ('C', 'M')] * 2; mel2 = [('F4', 2), ('E4', 1), ('D4', 1), ('F4', 3), ('G4', 1), ('A4', 2), ('C5', 2), ('G4', 4), ('Bb4', 2), ('A4', 1), ('G4', 1), ('F4', 2), ('D4', 2), ('C4', 1), ('F4', 1), ('A4', 2), ('G4', 4)]
    for b, (r, q) in enumerate(ch): a = b * 4; c = triad(r, q, 0, 2 if r in ('F', 'G', 'Bb') else 3); s.chord('slow', a, c + [c[0] + 12], 4.1, 44 + (b > 7) * 10); s.note('bass', a, r + '1' if r != 'C' else 'C2', 4, 54); [s.note('harp', a + i * .5, c[i % 3] + 12 * (1 + (i // 3) % 2), 1, 36) for i in range(8)]; (s.chord('horn', a, c, 3.9, 46) if b > 7 else None)
    s.line('piano', 0, mel2, 62, 1); s.line('strings', 32, mel2, 62, .98, 12); s.line('eng', 32, mel2, 56, .98); out['after'] = master(render(s, dict(slow=(.9, 1.2), bass=(.8, .4), harp=(.9, 1.1), piano=(1.3, 1.2), horn=(.7, 1.3), strings=(.7, 1.1), eng=(.8, 1.4)), .42, None, 0, 2.8), .085); return out
P = dict(night=night, stealth=stealth, final=final, quiet=quiet, menu=menu, us=coalition, ar=armor, anthem=anthem, war=ririwar, sting=stingers)
def run(k):
    dsp.R = np.random.default_rng(5); o = P[k](); return {a: (encode(x, 88, True), x.shape[1] / SR, float(np.abs(x).max())) for a, x in o.items()}
if __name__ == '__main__':
    want = [k for k in P if len(sys.argv) < 2 or k in sys.argv[1:]]; res = {}
    with cf.ProcessPoolExecutor(3) as ex:
        for r in ex.map(run, want): res.update(r)
    os.makedirs('public/assets/audio/music', exist_ok=True)
    for k, (b, d, pk) in res.items(): open(f'public/assets/audio/music/{k}.ogg', 'wb').write(b); print(k, f'{d:.1f}s {len(b) // 1024} KB peak {pk:.2f}')
