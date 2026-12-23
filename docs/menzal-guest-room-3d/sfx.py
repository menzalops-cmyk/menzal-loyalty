# Procedural cartoon sound design for the 30s "family trip organizer" video.
import numpy as np, wave, sys
SR = 44100
DUR = 57.9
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

def thud(at,g=.8,f=60):
    tt=t_(.5); place(np.sin(2*np.pi*f*tt*np.exp(-tt*3))*np.exp(-tt*7),at,g); place(noise(.12,hi=1500)*np.exp(-t_(.12)*30),at,g*.5)
def steps(a,b,rate=.32,g=.25):
    k=0
    while a+k*rate<b:
        place(noise(.05,hi=1200)*np.exp(-t_(.05)*60),a+k*rate,g,pan=(.3 if k%2 else -.3)); k+=1
def knock(at,n=3):
    for k in range(n): place(noise(.07,hi=900)*np.exp(-t_(.07)*60),at+k*.18,.9)
# arrival: door knock + steps
knock(0.05,2); steps(0.3,2.3,.34,.22)
# mattress lands
thud(3.96,.5,90)
# back pain: comic descending boing
slide(600,180,.45,.25,at=6.9)
# bed crashes in
thud(9.35,1.0,50); place(noise(.4,hi=4000)*np.exp(-t_(.4)*8),9.4,.35)
# lifting the sofa (effort whoosh)
place(whoosh(.5),12.1,.8)
# walls rising
for at in [15.35,15.55,15.8,16.0]: thud(at,.5,80); slide(200,420,.18,.12,at=at)
# bed slides into the new room
place(noise(.9,hi=800)*env(int(.9*SR),.1,.3),16.8,.3)
# hurried footsteps to the far bathroom
steps(17.9,21.3,.22,.28)
# bathroom pops in
thud(22.05,.55,85); place(pop(),22.1,.4)
# water leaking
wt=t_(2.2); place(noise(2.2,lo=800,hi=6000)*env(len(wt),.3,.6)*(0.6+.4*np.sin(2*np.pi*7*wt)),23.9,.25)
for i in range(6): place(tone(lambda t:900+600*t,.06,r=.03),24.0+i*.3,.12)
# night crickets + stomach growl
for k in range(14): place(tone(4200,.05,'square',r=.02)*.3,25.9+k*.26,.05,pan=.4)
gt=t_(.9); place(np.sin(2*np.pi*(70+20*np.sin(2*np.pi*3*gt))*gt)*env(len(gt),.1,.3),27.0,.35)
# kitchen pops in + sizzling + aroma whoosh
thud(29.95,.5,90); place(pop(),30.0,.4)
st=t_(4.0); place(noise(4.0,lo=2500)*env(len(st),.4,.6)*(0.7+.3*np.sin(2*np.pi*13*st)),30.4,.12)
place(whoosh(.8),32.6,.7)
# private door + relatives arriving
thud(34.62,.45,110); knock(35.2,3); steps(37.3,39.2,.24,.24)
# floors drop + reception
thud(39.38,1.0,45); thud(40.52,1.0,45)
place(pop(),41.4,.45); place(bell(1318,.6),41.55,.3)
# celebration
place(noise(.25,lo=1500)*np.exp(-t_(.25)*14),43.55,.6)
for i,f in enumerate([523.3,659.3,784.0,1046.5,1318.5]): place(bell(f,.9),43.7+i*.1,.35)
# wifi error buzzer
for k in range(2): place(tone(180,.22,'square',r=.04)*.6,48.45+k*.28,.25)
# self-built hotel collapses, Menzal apartment appears
place(noise(1.0,hi=700)*env(int(1.0*SR),.02,.6),49.95,.6); slide(500,120,.8,.2,at=49.95)
for i,f in enumerate([784.0,987.8,1174.7,1568.0]): place(bell(f,.9),50.75+i*.09,.35)
# end card
for i,f in enumerate([784.0,1046.5,1318.5]): place(bell(f,1.0),54.25+i*.12,.33)
place(pop(),55.3,.45)

# ---- soft room tone under everything (like the original's quiet ambience)
rt = noise(DUR, hi=900) ; rt = rt/np.abs(rt).max()
L += rt*.035; R += np.roll(rt, 300)*.035
mx = max(np.abs(L).max(), np.abs(R).max()); L /= mx * 1.12; R /= mx * 1.12
out = np.stack([L, R], 1)
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype('<i2').tobytes())
print('ok')
