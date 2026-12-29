"""Colonna sonora originale, sound design e mix. Uso: audio.py <cartella vo> <out.wav>"""
import sys, numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly, butter, sosfilt, fftconvolve
from timeline import *
SR = 48000; N = int(END*SR); rng = np.random.RandomState(7); tt = lambda d: np.arange(int(d*SR))/SR
def filt(x, f, kind='low', o=2): return sosfilt(butter(o, np.array(f)/(SR/2), kind, output='sos'), x, axis=0)
def bus(): return np.zeros((N, 2))
def put(b, x, at, g=1, pan=0):
    i = int(at*SR); 
    if i < 0: x = x[-i:]; i = 0
    n = min(len(x), N-i)
    if n <= 0: return
    x = x[:n]; b[i:i+n] += (x if x.ndim == 2 else np.stack([x*np.sqrt((1-pan)/2), x*np.sqrt((1+pan)/2)], 1))*g
def ir(d, lp=5000):
    t = tt(d); return filt(np.stack([rng.randn(len(t)) for _ in 'LR'], 1)*np.exp(-t*6.9/d)[:, None]*np.minimum(1, t/.012)[:, None], lp)/np.sqrt(d*SR/14)
def rev(x, d=3.2, lp=5000): h = ir(d, lp); return np.stack([fftconvolve(x[:, c], h[:, c])[:len(x)] for c in (0, 1)], 1)
F = lambda m: 440*2**((m-69)/12)
def pad(m, d, bright=1200, att=.8, rel=1.2):
    t = tt(d+rel); o = np.zeros((len(t), 2))
    for c in (0, 1):
        for k in range(4): f = F(m)*(1+rng.uniform(-.0035, .0035)); ph = rng.uniform(0, 1); o[:, c] += 2*((f*t+ph) % 1)-1
    o = filt(filt(o, bright), bright*1.6); e = np.minimum(1, t/att)*np.clip((d+rel-t)/rel, 0, 1); return o*e[:, None]*.12
def pluck(m, d=1.6, b=1): t = tt(d); f = F(m); return (np.sin(2*np.pi*f*t+1.6*b*np.exp(-t*9)*np.sin(2*np.pi*2.0*f*t))*np.exp(-t*3.8)+.25*np.sin(4*np.pi*f*t)*np.exp(-t*7))*np.minimum(1, t/.003)
def kick(d=.5, f0=110, f1=43): t = tt(d); return np.sin(2*np.pi*(f1*t+(f0-f1)/28*(1-np.exp(-28*t))))*np.exp(-t*8)
def hat(d=.06): t = tt(d); return filt(rng.randn(len(t)), 8000, 'high')*np.exp(-t*70)
def boom(d=4): t = tt(d); return np.tanh(1.6*np.sin(2*np.pi*(33*t+34/7*(1-np.exp(-7*t))))*np.exp(-t*1.35))+.18*filt(rng.randn(len(t)), 420)*np.exp(-t*5)
def whoosh(d, up=.6, lo=250, hi=5000):
    t = tt(d); u = t/d; e = np.where(u < up, (u/up)**2.6, ((1-u)/(1-up))**1.8); n = rng.randn(len(t), 2); o = np.zeros_like(n); B = 14
    for k in range(B): f = lo*(hi/lo)**(k/(B-1)); pos = np.exp(-((np.log(f/lo)/np.log(hi/lo)-e*.95)/.2)**2); o += filt(n, [f*.8, min(f*1.25, 20000)], 'band', 1)*pos[:, None]
    return o*e[:, None]*.5
def riser(d): t = tt(d); u = t/d; f = 110*2**(u*2.0); ph = 2*np.pi*np.cumsum(f)/SR; s = sum(np.sin(ph*k+k)/k for k in (1, 2, 3, 5)); return (np.stack([s, np.roll(s, 300)], 1)*.16+filt(rng.randn(len(t), 2), 3000, 'high')*.12*u[:, None])*(u**2.4)[:, None]
def tick(f=2600, d=.05): t = tt(d); return np.sin(2*np.pi*f*t)*np.exp(-t*110)*np.minimum(1, t/.001)
dry, wet, drums, fx = bus(), bus(), bus(), bus()
bars = [HIT_GLASS+BAR*i for i in range(-1, 16)]; beat = BAR/4
# Re minore → chiusura luminosa in Re maggiore sul logo
CH = {0: (38, 57, 62, 65), 1: (38, 57, 62, 65), 2: (34, 58, 62, 65), 3: (41, 57, 60, 65), 4: (36, 55, 60, 64), 5: (38, 57, 62, 65), 6: (34, 58, 62, 65), 7: (41, 57, 60, 65), 8: (36, 55, 60, 64), 9: (38, 57, 62, 65), 10: (34, 58, 62, 65), 11: (36, 55, 60, 67), 12: (33, 57, 61, 64), 13: (38, 57, 62, 66), 14: (43, 59, 62, 66), 15: (38, 57, 62, 66), 16: (38, 57, 62, 66)}
for i, b in enumerate(bars):
    if b >= END: break
    t = max(b, 0); lev = np.interp(b, [0, 5, 13, 20, 28, 31.8, 32, 36, 39], [.25, .4, .6, .8, .5, .5, 1.15, 1, .8]); br = np.interp(b, [0, 6, 14, 24, 28, 32, 39], [420, 800, 1300, 2000, 1100, 3200, 2200])
    for m in CH[i][1:]: put(wet, pad(m, BAR, br), t, .6*lev); put(dry, pad(m, BAR, br), t, .3*lev)
    if b >= 31: [put(wet, pad(m+12, BAR, br), t, .32) for m in CH[i][1:]]
    s = tt(BAR+.1); put(dry, np.tanh(1.5*np.sin(2*np.pi*F(CH[i][0])*s))*np.minimum(1, s/.05)*np.clip((BAR+.1-s)/.12, 0, 1), t, .16*lev)
    if 5 < b < 28 or b >= 31.8:   # arpeggio
        sc = CH[i][1:]+(CH[i][1]+12, CH[i][2]+12); pat = [0, 2, 1, 3, 2, 4, 1, 3]
        for k in range(8):
            if b+k*beat/2 > 36.6: break
            x = pluck(sc[pat[k]]+12, 1.4, np.interp(b, [6, 26], [.4, 1.5])); put(dry, x, b+k*beat/2, .055*(1.25 if k % 4 == 0 else 1), .5*(-1)**k); put(wet, x, b+k*beat/2, .06)
    if 14 < b < 27.5:             # battito dalla scena AI in poi
        for k in range(4): put(drums, kick(), b+k*beat, .3 if b < 19 else .4)
        for k in range(8): put(drums, hat(), b+(k+.5)*beat/2, .035+.02*(b > 19), .3)
        if b > 19: [put(drums, filt(rng.randn(int(.18*SR)), [900, 5000], 'band')*np.exp(-tt(.18)*26), b+k*beat, .12) for k in (1, 3)]
for b in (0, 1.25, 4.4, 5.02): put(drums, kick(.7, 70, 38), b+.05, .32)
# effetti
put(fx, riser(1.85), .05, .7); put(fx, whoosh(2.2, .82), HIT_GLASS-1.8, .9); put(fx, boom(4), HIT_GLASS, .62)
for f, g in ((3136, .05), (4699, .035), (6272, .02)): t = tt(2.2); put(wet, np.sin(2*np.pi*f*t)*np.exp(-t*3.2), HIT_GLASS, g)
for c, d, g in (('tour', 1.5, .8), ('s3a', 1.0, .4), ('s4', 1.1, .5)): put(fx, whoosh(d, .6), CUT[c]-d*.6, g)
from shots import TOUR
for r in TOUR[1:]: put(fx, whoosh(.8, .55, 400, 7000), r[0]-.42, .5); put(wet, tick(1900, .08), r[0]-.3, .16)
for k, f in enumerate((74, 81)): put(wet, pluck(f+5, 1.2, .3), CUT['s3b']-.55+k*.13, .22); put(fx, pluck(f+5, .5, .3), CUT['s3b']-.55+k*.13, .1)
for x in (2.0, 3.3): put(fx, tick(2100, .04), CUT['s4']+x, .15); put(wet, pluck(86, .5, .1), CUT['s4']+x+.05, .07)
put(fx, riser(3.4), HIT_LOGO-3.45, .8); put(fx, whoosh(1.6, .85), HIT_LOGO-1.35, .7); put(fx, boom(5), HIT_LOGO, .95); put(wet, boom(3), HIT_LOGO, .25)
for m in (74, 78, 81, 86): put(wet, pluck(m, 3, .5), HIT_LOGO, .15)
put(wet, pluck(86, 3, .3), 37.6, .12); put(wet, pluck(90, 3, .3), 37.75, .1)
# voce
vo = np.zeros(N)
SLOT = dict(a1=5.45, b1=7.2, c1=1.3, c2=8.7, d1=5.0, e1=2.9, e2=1.35, e3=4.7)   # spazio massimo di ogni battuta
def adatta(y, k):
    """Accorcia solo le pause interne; se non basta, tempo leggermente piu' svelto senza cambiare il tono."""
    e = np.sqrt(np.convolve(y**2, np.ones(960)/960, 'same')) < .012; z = np.flatnonzero(np.diff(np.r_[0, e, 0])); G = [(u, v) for u, v in zip(z[::2], z[1::2]) if v-u > .24*SR and u > 0 and v < len(y)-1]
    ov = len(y)-SLOT[k]*SR; tot = sum(v-u-.24*SR for u, v in G)
    if ov > 0 and tot > 0:
        q = min(1, ov/tot); o = []; p = 0; f = 480
        for u, v in G: c = int((v-u-.24*SR)*q); m = (u+v)//2; o.append(y[p:m-c//2]); p = m-c//2+c
        o.append(y[p:]); r = o[0]
        for x in o[1:]: w = np.linspace(0, 1, f); r = np.r_[r[:-f], r[-f:]*(1-w)+x[:f]*w, x[f:]]
        y = r
    t = len(y)/SR/SLOT[k]
    if t > 1.005:
        import subprocess; y = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f64le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', f'rubberband=tempo={t:.4f}:pitchq=quality:formant=preserved', '-f', 'f64le', '-'], input=y.astype(np.float64).tobytes(), capture_output=True, check=True).stdout, np.float64)
    return y, max(1, t)
for k, at in VO.items():
    r, y = wavfile.read(f'{sys.argv[1]}/vo_{k}.wav'); y = resample_poly(y/32768, SR, r) if SR % r else resample_poly(y/32768, SR//r, 1)
    y, t = adatta(y, k); i = int(at*SR); y = y[:N-i]; y = y/np.sqrt(np.mean(y[abs(y) > .03]**2))*.13; vo[i:i+len(y)] += y; print(k, at, '->', round(at+len(y)/SR, 2), 'tempo x%.2f' % t)
vo = filt(vo, 60, 'high'); vo += .16*filt(vo, [90, 200], 'band', 1)+.12*filt(vo, [3000, 6500], 'band', 1)   # solo corpo e aria: la dinamica resta quella dell'interprete
env = np.sqrt(np.maximum(1e-9, filt(vo**2, 12, o=1))); vo *= (np.maximum(env, .06)/.06)**-.20*1.4
V = np.stack([vo, vo], 1); V += .07*rev(V, 1.1, 4200)
duck = filt((env > .012).astype(float), 2.2, o=1); duck = np.clip(np.maximum(duck, np.r_[duck[int(.12*SR):], np.zeros(int(.12*SR))]), 0, 1)
mus = dry+rev(wet, 4.2)*1.15+drums+rev(drums, 1.2)*.12; mus = filt(mus, 28, 'high'); fxb = fx+rev(fx, 3)*.35
mid = filt(mus, [500, 4500], 'band', 1); mus = mus-mid*(duck*.45)[:, None]
bed = mus*.62*(1-.50*duck)[:, None]+fxb*.55*(1-.38*duck)[:, None]; mix = bed+V
fade = np.interp(np.arange(N)/SR, [0, .04, END-1.6, END], [0, 1, 1, 0])[:, None]; mix = np.tanh(mix*fade*1.05); act = env > .03
R = lambda x: 20*np.log10(np.sqrt(np.mean(x[act]**2))+1e-9); print('voce/letto durante il parlato: %.1f dB' % (R(V)-R(bed)))
wavfile.write(sys.argv[2], SR, (mix/abs(mix).max()*.94*32767).astype(np.int16)); np.save(sys.argv[1]+'/env.npy', env[::SR//FPS])
