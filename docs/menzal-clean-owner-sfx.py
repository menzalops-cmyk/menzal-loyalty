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

# ---- 0-3s: dreamy pad + coins sparkle + "new booking" ding
pad_t = t_(3.2)
pad = sum(np.sin(2*np.pi*f*pad_t) for f in (261.6, 329.6, 392.0, 523.3)) / 4
place(pad * env(len(pad_t), .6, 1.0) * .16, 0)
place(ding(), 0.5, .55)
for i in range(8):
    place(bell(1975 + (i % 4) * 160, .35), 0.9 + i * .22, .2, pan=(.4 if i % 2 else -.4))
# ---- cuts: whooshes
for at in [2.85, 6.85, 9.85, 12.85, 15.85, 22.25, 25.25]:
    place(whoosh(), at, .9)
# ---- 3s: shock at the messy room (record-scratch-ish + low hit)
slide(900, 200, .35, .3, at=3.0)
hit_t = t_(.6); place(np.sin(2*np.pi*70*hit_t*np.exp(-hit_t*2)) * np.exp(-hit_t*5), 3.05, .7)
# ---- 7-10s: frantic cleaning: vacuum hum, spray psst, scrubbing
vt = t_(3.0); vac = (np.sin(2*np.pi*110*vt) + .5*np.sin(2*np.pi*220*vt)) * .5 + noise(3.0, lo=500, hi=4000) * .4
place(vac * env(len(vt), .15, .3) * (0.8 + .2*np.sin(2*np.pi*3*vt)), 7.0, .22)
for k in range(5):
    place(noise(.22, lo=3000) * env(int(.22*SR), .005, .15), 7.2 + k * .55, .35, pan=(.5 if k % 2 else -.5))
for k in range(int(3 / .12)):
    place(noise(.06, lo=1500, hi=6000) * env(int(.06*SR), .005, .04), 7.05 + k * .12, .18)
# ---- bubbles: pop + notification ding
for at in [3.5, 10.3, 13.3, 16.4, 19.0, 27.6]:
    place(ding(), at, .55); place(pop(), at, .5)
# ---- 10s: forced smile -> boing
boing(10.0, .5); slide(700, 1600, .3, .18, at=10.6)
# ---- 13s: discovery under the bed -> suspense sting
for i, f in enumerate([311, 330, 349]):
    place(tone(f, .5, 'saw', r=.2) * .3, 13.05 + i * .12, .25)
# ---- 16s: collapse into laundry -> sad trombone + soft thud
place(noise(.4, hi=600) * np.exp(-t_(.4)*10), 16.0, .6)
for k, (f0, f1) in enumerate([(392, 370), (370, 349), (349, 330), (330, 260)]):
    slide(f0, f1, .35 if k < 3 else .9, .22, at=16.1 + k * .38)
# ---- 19s: door knock + suspense rise
for k in range(3):
    kn = noise(.07, hi=900) * np.exp(-t_(.07)*60); place(kn, 18.6 + k * .2, .9)
slide(120, 300, 1.5, .18, at=19.0)
# ---- 20.6s: reveal as "cleaning staff" -> impact + squeaky spray
hit_t = t_(.8); place(np.sin(2*np.pi*55*hit_t*np.exp(-hit_t*2)) * np.exp(-hit_t*4), 20.6, .9)
place(noise(.25, lo=3000) * env(int(.25*SR), .005, .15), 21.0, .35)
slide(900, 1400, .15, .2, at=21.3)
# ---- 22.9s: subscription confirmed -> success arpeggio
for i, f in enumerate([523.3, 659.3, 784.0, 1046.5]):
    place(bell(f, .9), 22.9 + i * .09, .45)
# ---- 25.9s: unit ready -> sparkle shimmer
for i in range(8):
    place(bell(2093 + i * 110, .4), 25.9 + i * .05, .22, pan=(.4 if i % 2 else -.4))
# ---- 25.4-30s: warm pad + final sparkle
pad_t = t_(4.6); pad = sum(np.sin(2*np.pi*f*pad_t) for f in (349.2, 440.0, 523.3, 698.5)) / 4
place(pad * env(len(pad_t), .8, 1.2) * .14, 25.4)
for i, at in enumerate([28.2, 28.6, 29.0]):
    place(bell([2349, 2637, 3136][i], .8), at, .18)

# ---- soft room tone under everything (like the original's quiet ambience)
rt = noise(DUR, hi=900) ; rt = rt/np.abs(rt).max()
L += rt*.035; R += np.roll(rt, 300)*.035
mx = max(np.abs(L).max(), np.abs(R).max()); L /= mx * 1.12; R /= mx * 1.12
out = np.stack([L, R], 1)
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype('<i2').tobytes())
print('ok')
