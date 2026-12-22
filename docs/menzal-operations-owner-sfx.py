# Procedural cartoon sound design for the 30s "family trip organizer" video.
import numpy as np, wave, sys
SR = 44100
DUR = 30.0
N = int(SR * DUR)
L = np.zeros(N); R = np.zeros(N)
rng = np.random.default_rng(7)

def t_(d): return np.arange(int(SR * d)) / SR
def env(n, a=0.005, r=0.1):
    e = np.ones(n); na = max(1, int(a * SR)); nr = max(1, int(r * SR))
    e[:na] = np.linspace(0, 1, na); e[-nr:] *= np.linspace(1, 0, nr); return e
def place(sig, at, gain=1.0, pan=0.0):
    i = int(at * SR); j = min(N, i + len(sig)); s = sig[:j - i] * gain
    L[i:j] += s * (1 - max(0, pan)); R[i:j] += s * (1 + min(0, pan))
def tone(f, d, shape='sine', a=0.005, r=0.1):
    t = t_(d)
    if callable(f): ph = 2 * np.pi * np.cumsum(f(t)) / SR
    else: ph = 2 * np.pi * f * t
    s = np.sin(ph) if shape == 'sine' else (2 * (ph / (2 * np.pi) % 1) - 1 if shape == 'saw' else np.sign(np.sin(ph)))
    return s * env(len(t), a, r)
def bell(f, d=0.9):
    t = t_(d); s = sum(np.sin(2*np.pi*f*k*t) * w for k, w in [(1, 1), (2.01, .4), (3.02, .2), (4.2, .1)])
    return s * np.exp(-t * 5) * env(len(t), .002, .05) * .5
def noise(d, lo=None, hi=None):
    n = rng.standard_normal(int(SR * d))
    if hi:  # crude low-pass
        k = max(1, int(SR / hi)); n = np.convolve(n, np.ones(k) / k, 'same')
    if lo:  # crude high-pass
        k = max(1, int(SR / lo)); n = n - np.convolve(n, np.ones(k) / k, 'same')
    return n
def whoosh(d=0.45, up=True):
    t = t_(d); n = noise(d, lo=300); sh = np.sin(np.pi * t / d) ** 2
    return n * sh * .35
def ding():
    return np.concatenate([bell(1318, .14) * 1.0, bell(1760, .6)]) * .9
def pop():
    return tone(lambda t: 900 - 3000 * t, .08, a=.001, r=.05) * .6
def boing(at, gain=.5):
    s = tone(lambda t: 220 + 140 * np.sin(2*np.pi*14*t) * np.exp(-t*5) + 600 * t, .6, r=.3)
    place(s, at, gain)
def slide(f0, f1, d, gain=.35, at=0):
    s = tone(lambda t: f0 * (f1 / f0) ** (t / d), d, r=.08) * (1 + .3*np.sin(2*np.pi*6*t_(d)))
    place(s, at, gain)

# ---- 0-3s: dreamy pad + coin sparkles
pad_t = t_(3.2)
pad = sum(np.sin(2*np.pi*f*pad_t) for f in (261.6, 329.6, 392.0, 523.3)) / 4
place(pad * env(len(pad_t), .6, 1.0) * .16, 0)
for i in range(10):
    place(bell(1975 + (i % 4) * 160, .35), 0.4 + i * .24, .2, pan=(.4 if i % 2 else -.4))
for at in [2.85, 5.85, 8.85, 11.85, 14.85, 17.85, 20.85, 23.85, 27.35]:
    place(whoosh(), at, .9)
# ---- 3-6s: doing everything: camera shutters, typing, calculator beeps
for k in range(5):
    sh = noise(.05, lo=2000) * np.exp(-t_(.05)*80); place(sh, 3.1 + k*.55, .6); place(sh, 3.18 + k*.55, .4)
for k in range(int(3 / .07)):
    place(noise(.012, lo=2000) * env(int(.012*SR), .0005, .008), 3 + k * .07, .3, pan=rng.uniform(-.6, .6))
for k in range(10):
    place(tone(rng.choice([1200, 1500, 1800]), .05, 'square', r=.02), 3.2 + k * .28, .06)
# ---- 6s: 3am phone buzz in the dark
for k in range(3):
    b = tone(150, .3, 'square', a=.005, r=.05) * (0.5 + 0.5*np.sign(np.sin(2*np.pi*20*t_(.3))))
    place(b, 6.0 + k * .45, .12)
# ---- guest bubbles
for at in [6.4, 9.3, 12.3, 25.6]:
    place(ding(), at, .5); place(pop(), at, .5)
# ---- 9s: forced smile -> boing
boing(9.0, .5); slide(700, 1600, .3, .18, at=9.6)
# ---- 12s: AC sprays water
place(noise(1.2, lo=1500, hi=7000) * env(int(1.2*SR), .05, .4), 12.4, .3); slide(800, 300, .3, .2, at=12.2)
# ---- 15.4s: bad review sting
place(ding(), 15.4, .4)
for i, f in enumerate([311, 294, 262]):
    place(tone(f, .45, 'saw', r=.2) * .3, 15.6 + i * .18, .25)
# ---- 18s: collapse -> thud + sad trombone
place(noise(.4, hi=600) * np.exp(-t_(.4)*10), 18.0, .6)
for k, (f0, f1) in enumerate([(392, 370), (370, 349), (349, 330), (330, 260)]):
    slide(f0, f1, .35 if k < 3 else .9, .22, at=18.1 + k * .38)
# ---- 21.4s: Menzal takes over -> success arpeggio
place(ding(), 21.4, .45)
for i, f in enumerate([523.3, 659.3, 784.0, 1046.5]):
    place(bell(f, .9), 21.55 + i * .09, .45)
# ---- 24.2s: monthly report -> coins
place(ding(), 24.2, .45)
for i in range(8):
    place(bell(1975 + i * 120, .35), 24.4 + i * .06, .25, pan=(.4 if i % 2 else -.4))
# ---- 27.5-30s: end card
pad_t = t_(2.5); pad = sum(np.sin(2*np.pi*f*pad_t) for f in (349.2, 440.0, 523.3, 698.5)) / 4
place(pad * env(len(pad_t), .3, .8) * .16, 27.5)
for i, f in enumerate([784.0, 1046.5, 1318.5]):
    place(bell(f, 1.0), 27.6 + i * .12, .35)
place(pop(), 28.5, .5)

# ---- soft room tone under everything (like the original's quiet ambience)
rt = noise(DUR, hi=900) ; rt = rt/np.abs(rt).max()
L += rt*.035; R += np.roll(rt, 300)*.035
mx = max(np.abs(L).max(), np.abs(R).max()); L /= mx * 1.12; R /= mx * 1.12
out = np.stack([L, R], 1)
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype('<i2').tobytes())
print('ok')
