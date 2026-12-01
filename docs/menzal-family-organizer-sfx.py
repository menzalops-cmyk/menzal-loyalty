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

# ---- 0-3s: dreamy pad + sparkles
pad_t = t_(3.2)
pad = sum(np.sin(2*np.pi*f*pad_t) for f in (261.6, 329.6, 392.0, 523.3)) / 4
place(pad * env(len(pad_t), .6, 1.0) * .16, 0)
for i, at in enumerate([0.3, 0.8, 1.3, 1.9, 2.4]):
    place(bell([1568, 2093, 1760, 2349, 2637][i], .7), at, .22, pan=(-.5 if i % 2 else .5))

# ---- cuts: whooshes
for at in [2.85, 6.85, 9.85, 15.85, 22.25, 25.25]:
    place(whoosh(), at, .9)

# ---- 3-7s: frantic multitasking (typing clicks, calculator beeps, paper rustles)
for k in range(int(4 / 0.07)):
    at = 3 + k * 0.07 + rng.uniform(0, .02)
    click = noise(.012, lo=2000) * env(int(.012*SR), .0005, .008)
    place(click, at, .35, pan=rng.uniform(-.6, .6))
for k in range(14):
    place(tone(rng.choice([1200, 1500, 1800]), .05, 'square', r=.02), 3.1 + k * .28, .06)
for k in range(6):
    place(noise(.25, lo=800, hi=6000) * env(int(.25*SR), .03, .15), 3.3 + k * .62, .25)
slide(300, 900, .25, .25, at=3.0)

# ---- bubbles: notification dings
for at in [7.5, 10.3, 13.3, 14.6, 16.4, 19.0, 27.6]:
    place(ding(), at, .55); place(pop(), at, .5)

# ---- 10s: forced smile -> cartoon boing + squeak
boing(10.0, .5)
slide(700, 1600, .3, .18, at=10.6)
# ---- 13-16s: phone buzzing
for k in range(5):
    b = tone(150, .35, 'square', a=.005, r=.05) * (0.5 + 0.5*np.sign(np.sin(2*np.pi*20*t_(.35))))
    place(b, 13.0 + k * .55, .12)
# ---- 16s: sad trombone descending glide
for k, (f0, f1) in enumerate([(392, 370), (370, 349), (349, 330), (330, 260)]):
    slide(f0, f1, .35 if k < 3 else .9, .22, at=16.05 + k * .38)
# ---- 19s: suspense rise while peeking
slide(120, 300, 1.5, .18, at=19.0)
# ---- 20.6s: manager reveal impact
hit_t = t_(.8); hit = np.sin(2*np.pi*55*hit_t*np.exp(-hit_t*2)) * np.exp(-hit_t*4)
place(hit, 20.6, .9); place(noise(.3, hi=3000) * np.exp(-t_(.3)*12), 20.6, .5)
slide(500, 1000, .12, .25, at=20.75)
# ---- 22.9s: booking confirmed -> success arpeggio
for i, f in enumerate([523.3, 659.3, 784.0, 1046.5]):
    place(bell(f, .9), 22.9 + i * .09, .45)
# ---- 25.9s: points -> coin sparkle
for i in range(6):
    place(bell(1975 + i * 120, .35), 25.9 + i * .06, .25, pan=(.4 if i % 2 else -.4))
# ---- 25.4-30s: warm pad + final sparkle
pad_t = t_(4.6); pad = sum(np.sin(2*np.pi*f*pad_t) for f in (349.2, 440.0, 523.3, 698.5)) / 4
place(pad * env(len(pad_t), .8, 1.2) * .14, 25.4)
for i, at in enumerate([28.0, 28.4, 28.8, 29.2]):
    place(bell([2093, 2349, 2637, 3136][i], .8), at, .18)

# ---- soft room tone under everything (like the original's quiet ambience)
rt = noise(DUR, hi=900) ; rt = rt/np.abs(rt).max()
L += rt*.035; R += np.roll(rt, 300)*.035
mx = max(np.abs(L).max(), np.abs(R).max()); L /= mx * 1.12; R /= mx * 1.12
out = np.stack([L, R], 1)
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype('<i2').tobytes())
print('ok')
