"""Building blocks for synthesised sound. Everything is mono float arrays at 48 kHz."""
import json, struct, subprocess, sys, os
import numpy as np
from scipy import signal
SR = 48000
R = np.random.default_rng(2013)
def n(sec): return int(sec * SR)
def t(sec): return np.arange(n(sec)) / SR
def noise(sec): return R.standard_normal(n(sec))
def filt(x, kind, f, order=2):
    f = np.clip(np.atleast_1d(f), 8, SR / 2 * .98); return signal.sosfilt(signal.butter(order, f if len(f) > 1 else f[0], kind, fs=SR, output='sos'), x)
def lp(x, f, o=2): return filt(x, 'lowpass', f, o)
def hp(x, f, o=2): return filt(x, 'highpass', f, o)
def bp(x, a, b, o=2): return filt(x, 'bandpass', (a, b), o)
def dec(sec, tau, att=.0004): q = t(sec); return np.exp(-q / tau) * np.clip(q / max(att, 1e-5), 0, 1)
def sweep(sec, f0, f1, tau): q = t(sec); f = f1 + (f0 - f1) * np.exp(-q / tau); return np.sin(2 * np.pi * np.cumsum(f) / SR)
def ring(sec, fs, taus, amps=None):
    q = t(sec); o = np.zeros(len(q)); amps = amps or [1] * len(fs)
    for f, k, a in zip(fs, taus, amps): o += a * np.sin(2 * np.pi * f * q + R.random() * 6.28) * np.exp(-q / k)
    return o
def mix(sec, *parts):
    """parts: (signal, offset seconds, gain)."""
    o = np.zeros(n(sec))
    for x, at, g in parts:
        i = n(at); m = min(len(x), len(o) - i)
        if m > 0: o[i:i + m] += x[:m] * g
    return o
def sat(x, k): return np.tanh(x * k) / np.tanh(k)
def norm(x, p=.9): m = np.abs(x).max(); return x * (p / m) if m > 0 else x
def fade(x, a=.0, b=.02):
    x = x.copy(); i, j = min(n(a), len(x)), min(n(b), len(x))
    if i: x[:i] *= np.linspace(0, 1, i)
    if j: x[-j:] *= np.linspace(1, 0, j) ** 1.5
    return x
def loop(x, sec=.35):
    """Cross-fades the end into the start so the sound repeats without a click."""
    k = n(sec); y = x[:-k].copy(); w = np.linspace(0, 1, k); y[:k] = y[:k] * np.sqrt(w) + x[-k:] * np.sqrt(1 - w); return y
def lfo(sec, f, lo, hi, smooth=2):
    m = max(4, int(sec * f)); p = R.uniform(lo, hi, m); p[-1] = p[0]; q = np.interp(np.linspace(0, m - 1, n(sec)), np.arange(m), p); return q
def friedlander(sec, dur, a=1.0): q = t(sec); return a * (1 - q / dur) * np.exp(-1.4 * q / dur)
def echoes(x, sec, taps, lpf=2600): return mix(sec, (x, 0, 1), *[(lp(x, lpf * (.5 + .5 * R.random())), at, g) for at, g in taps])
def air(sec, tau, f0=1600, f1=180):
    """A tail of outdoor reverberation that darkens as it fades."""
    x = noise(sec); q = t(sec); k = np.exp(-q / tau); a = lp(x, f0, 1) * np.exp(-q / (tau * .35)); b = lp(x, f1 * 3, 2) * k * 1.8; c = lp(x, f1, 2) * np.exp(-q / (tau * 1.4)) * 2.6; return (a + b + c) * np.clip(q / .02, 0, 1)
def room(x, sec, tau=.5, bright=5000, wet=.3, pre=.012):
    ir = noise(tau * 3) * dec(tau * 3, tau / 2, .002); ir = lp(hp(ir, 180), bright); ir /= np.sqrt((ir ** 2).sum()); y = np.zeros(n(sec)); d = signal.fftconvolve(x, ir)[:len(y) - n(pre)]; y[n(pre):n(pre) + len(d)] += d * wet; y[:min(len(x), len(y))] += x[:len(y)]; return y
def encode(x, kbps=48, stereo=False):
    y = np.clip(x, -1, 1); raw = (y.T if stereo and y.shape[0] == 2 else y).astype('<f4').tobytes(); p = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2' if stereo else '1', '-i', '-', '-c:a', 'libopus', '-b:a', f'{kbps}k', '-vbr', 'on', '-application', 'audio', '-f', 'ogg', '-'], input=raw, capture_output=True)
    if p.returncode: sys.exit(p.stderr.decode())
    return p.stdout
def pack(path, items, meta=None):
    """items: {name: [bytes, ...]}. One file with an index, so a mission needs one request."""
    idx, blob = {}, b''
    for k, l in items.items():
        idx[k] = []
        for b in l: idx[k].append([len(blob), len(b)]); blob += b
    j = json.dumps({'idx': idx, **(meta or {})}, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
    os.makedirs(os.path.dirname(path), exist_ok=True); open(path, 'wb').write(struct.pack('<I', len(j)) + j + blob); print(path, len(blob) // 1024, 'KB,', sum(len(l) for l in items.values()), 'sounds')
