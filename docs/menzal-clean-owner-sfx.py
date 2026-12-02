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

# ---- 0-3s: dreamy pad + booking ding + coin sparkles
pad_t = t_(3.2)
pad = sum(np.sin(2*np.pi*f*pad_t) for f in (261.6, 329.6, 392.0, 523.3)) / 4
place(pad * env(len(pad_t), .6, 1.0) * .16, 0)
place(ding(), 0.5, .55)
for i in range(8):
    place(bell(1975 + (i % 4) * 160, .35), 0.9 + i * .22, .2, pan=(.4 if i % 2 else -.4))
for at in [2.85, 5.85, 8.85, 11.85, 14.85, 17.85, 20.85, 23.85, 27.35]:
    place(whoosh(), at, .9)
# ---- 3s: shock at the messy unit
slide(900, 200, .35, .3, at=3.0)
hit_t = t_(.6); place(np.sin(2*np.pi*70*hit_t*np.exp(-hit_t*2)) * np.exp(-hit_t*5), 3.05, .7)
# ---- 6-9s: frantic cleaning (vacuum, spray, scrubbing)
vt = t_(3.0); vac = (np.sin(2*np.pi*110*vt) + .5*np.sin(2*np.pi*220*vt)) * .5 + noise(3.0, lo=500, hi=4000) * .4
place(vac * env(len(vt), .15, .3) * (0.8 + .2*np.sin(2*np.pi*3*vt)), 6.0, .22)
for k in range(5):
    place(noise(.22, lo=3000) * env(int(.22*SR), .005, .15), 6.2 + k * .55, .35, pan=(.5 if k % 2 else -.5))
for k in range(int(3 / .12)):
    place(noise(.06, lo=1500, hi=6000) * env(int(.06*SR), .005, .04), 6.05 + k * .12, .18)
# ---- guest bubbles
for at in [3.4, 9.3, 12.3, 25.7]:
    place(ding(), at, .5); place(pop(), at, .5)
# ---- 9s: forced smile -> boing
boing(9.0, .5); slide(700, 1600, .3, .18, at=9.6)
# ---- 12s: discovery under the bed -> sting
for i, f in enumerate([311, 330, 349]):
    place(tone(f, .5, 'saw', r=.2) * .3, 12.05 + i * .12, .25)
# ---- 15s: collapse -> thud + sad trombone
place(noise(.4, hi=600) * np.exp(-t_(.4)*10), 15.0, .6)
for k, (f0, f1) in enumerate([(392, 370), (370, 349), (349, 330), (330, 260)]):
    slide(f0, f1, .35 if k < 3 else .9, .22, at=15.1 + k * .38)
# ---- 18.6s: subscription confirmed -> success arpeggio
place(ding(), 18.6, .45)
for i, f in enumerate([523.3, 659.3, 784.0, 1046.5]):
    place(bell(f, .9), 18.75 + i * .09, .45)
# ---- 21s: worker at the door -> knock, notification, cart rolling
for k in range(3):
    place(noise(.07, hi=900) * np.exp(-t_(.07)*60), 21.0 + k * .2, .9)
place(ding(), 21.4, .45)
rt_ = t_(1.6); place((noise(1.6, hi=300) * (0.6 + .4*np.sin(2*np.pi*9*rt_))) * env(len(rt_), .2, .4), 21.8, .35)
# ---- 24.2s: unit cleaned -> sparkle shimmer
place(ding(), 24.2, .45)
for i in range(10):
    place(bell(2093 + i * 110, .4), 24.4 + i * .06, .22, pan=(.4 if i % 2 else -.4))
# ---- 27.5-30s: end card -> warm pad + chime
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
