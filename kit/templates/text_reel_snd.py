import sys, re, json, subprocess, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve
D_ = sys.argv[1]; MOOD = sys.argv[2] if len(sys.argv) > 2 else 'lofi'
html = open(f'/home/claude/work/{D_}/scene.html').read()
DUR = float(re.search(r'const DUR=([\d.]+)', html).group(1))
subs = [float(x) for x in re.findall(r'\[([\d.]+),[\d.]+,\'', html)]
scs = [float(x) for x in re.findall(r'\[([\d.]+),[\d.]+,s\w+\]', html)][1:]
SR = 48000; D = DUR + 0.3; N = int(SR * D); rng = np.random.default_rng(7)
def lp(x, f): return sosfilt(butter(2, f, 'low', fs=SR, output='sos'), x)
def bp(x, a, b): return sosfilt(butter(2, [a, b], 'band', fs=SR, output='sos'), x)
fx = np.zeros(N); mus = np.zeros(N)
def put(buf, x, t, gn):
    i = int(t * SR); x = x[:max(0, N - i)]; buf[i:i + len(x)] += x * gn
ir = rng.standard_normal(int(1.2 * SR)) * np.exp(-np.linspace(0, 8, int(1.2 * SR))); ir = lp(ir, 6000)
def rev(x, w=.25): y = fftconvolve(x, ir)[:len(x)]; return x + w * y / (np.abs(y).max() + 1e-9) * np.abs(x).max()
def whoosh(L=.4):
    L = int(L * SR); n = rng.standard_normal(L); y = np.zeros(L); fr = np.linspace(.02, .45, L) ** 1.5
    for i in range(1, L): y[i] = y[i - 1] + fr[i] * (n[i] - y[i - 1])
    return y / np.abs(y).max() * np.sin(np.linspace(0, np.pi, L)) ** 2
def pop(f0=900, L=.09):
    t = np.arange(int(L * SR)) / SR; return np.sin(2 * np.pi * (f0 * t + (f0 * 1.5) * t * t / L * 0.5)) * np.exp(-t * 45)
def ding(f=1320):
    t = np.arange(int(1.2 * SR)) / SR; return rev(sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * k) for a, r, k in [(1, 1, 4), (.5, 2.0, 6), (.3, 3.0, 9)]), .3)
for c in scs: put(fx, whoosh(), c - 0.25, .09)
for t in subs: put(fx, pop(rng.uniform(700, 1100)), t, .1)
put(fx, ding(1320), DUR - 2.6, .07)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def pluck(f, L=.9, amp=.3):
    n = int(SR / f); buf = rng.uniform(-1, 1, n); out = np.zeros(int(L * SR))
    for i in range(len(out)):
        out[i] = buf[i % n]; buf[i % n] = 0.5 * (buf[i % n] + buf[(i + 1) % n]) * 0.996
    return lp(out, 3500) * amp
def bell(f, L=1.4):
    t = np.arange(int(L * SR)) / SR; return sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * k) for a, r, k in [(1, 1, 3), (.4, 2.76, 5), (.25, 5.4, 8)]) * .12
bpm = 96 if MOOD == 'lofi' else 108; b = 60 / bpm
chords = [[57, 60, 64, 67], [53, 57, 60, 64], [60, 64, 67, 71], [55, 59, 62, 65]] if MOOD == 'lofi' else [[60, 64, 67, 72], [57, 60, 64, 69], [53, 57, 60, 65], [55, 59, 62, 67]]
t = 0; k = 0
while t < D:
    ch = chords[k % 4]
    for j in range(8):
        put(mus, pluck(hz(ch[[0, 2, 1, 3, 2, 1, 3, 2][j]] + 12), .8, .16), t + j * b / 2, 1)
        if MOOD == 'xmas' and j % 2 == 0: put(mus, bell(hz(ch[[3, 2, 1, 2][j // 2]] + 24)), t + j * b / 2, 1)
    put(mus, pluck(hz(ch[0] - 12), 1.6, .35), t, 1); put(mus, pluck(hz(ch[0] - 12), 1.6, .25), t + 2 * b, 1)
    for j in range(4):
        kk = np.arange(int(.15 * SR)) / SR; put(mus, np.sin(2 * np.pi * 55 * kk) * np.exp(-kk * 25) * .5, t + j * b, 1)
        sh = bp(rng.standard_normal(int(.05 * SR)), 6000, 12000) * np.exp(-np.arange(int(.05 * SR)) / 600) * (.25 if MOOD == 'xmas' else .15)
        put(mus, sh, t + j * b + b / 2, 1)
    t += 4 * b; k += 1
mus = rev(mus, .2); tt = np.linspace(0, D, N); mus *= np.minimum(1, tt / 0.6) * np.minimum(1, (D - tt) / 1.5)
mus = mus / np.abs(mus).max() * .55
mix = mus + fx; mix = mix / max(1, np.abs(mix).max() / 0.95)
wavfile.write(f'/home/claude/work/{D_}/mix.wav', SR, (np.clip(mix, -1, 1) * 32767).astype(np.int16))
