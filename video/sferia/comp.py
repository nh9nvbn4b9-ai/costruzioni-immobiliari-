"""Montaggio finale: comp.py <da> <a> <out> [passo] — fotogrammi 1080x1920 con titoli, transizioni e color grading."""
import sys, os, cv2, math, numpy as np, tour
from timeline import *; from shots import NF, TOUR
from tour import ease
cv2.setNumThreads(1); SC = os.environ['SPOT_TMP']; W, H = 1080, 1920; L = {}
def layer(n):
    if n not in L:
        a = cv2.imread(f'{SC}/layers/{n}.png', -1).astype(np.float32); al = a[..., 3:]/255; ys, xs = np.where(al[..., 0] > 0); y0, y1, x0, x1 = ys.min(), ys.max()+1, xs.min(), xs.max()+1; L[n] = (a[y0:y1, x0:x1, :3], al[y0:y1, x0:x1], x0, y0)
    return L[n]
def put(f, n, op=1, dx=0, dy=0, sc=1, blur=0, wipe=None, at=None):
    if op <= .003: return
    c, a, x0, y0 = layer(n); h, w = a.shape[:2]
    if at: x0, y0 = at[0]-w/2, at[1]-h/2
    nw, nh = w*sc, h*sc; x, y = x0+dx+(w-nw)/2, y0+dy+(h-nh)/2; M = np.float32([[sc, 0, x-math.floor(x)+30], [0, sc, y-math.floor(y)+30]]); sz = (int(nw)+62, int(nh)+62); al = a[..., 0]*op
    if wipe is not None: al = al*np.clip((wipe*1.25-np.linspace(0, 1, w))*5, 0, 1)[None].astype(np.float32)
    p = cv2.warpAffine(np.dstack([c*al[..., None], al*255]), M, sz, flags=cv2.INTER_LINEAR)
    if blur > .4: p = cv2.GaussianBlur(p, (0, 0), blur)
    X, Y = math.floor(x)-30, math.floor(y)-30; a0, b0, a1, b1 = max(0, X), max(0, Y), min(W, X+sz[0]), min(H, Y+sz[1])
    if a1 <= a0 or b1 <= b0: return
    p = p[b0-Y:b1-Y, a0-X:a1-X]; f[b0:b1, a0:a1] = f[b0:b1, a0:a1]*(1-p[..., 3:]/255)+p[..., :3]
# titoli: nome, entra, esce
TITLES = [('a1', .35, 4.95), ('a2', HIT_GLASS, 5.1), ('b1', 8.05, 11.75), ('b2', 8.35, 11.85), ('c1', 19.75, 22.75), ('c2', 20.15, 22.85), ('d1', 25.25, 27.85), ('d2', 25.55, 27.95), ('e1', 32.05, 99), ('e2', 32.95, 99), ('e3', 34.05, 99), ('e4', 35.2, 99), ('e5', 36.1, 99)]
yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
def scrim(f, t, a, b, y, w, k):
    o = ease((t-a)/.5)*ease((b-t)/.4)*k
    if o > 0: f *= 1-o*np.exp(-((yy-y)/w)**2)
def titles(f, t):
    scrim(f, t, .2, 5.1, .68, .13, .55); scrim(f, t, 7.95, 11.9, .74, .14, .62); scrim(f, t, 19.6, 22.9, .20, .13, .5); scrim(f, t, 25.1, 28, .23, .15, .5)
    for n, a, b in TITLES:
        if a <= t < b:
            u = ease((t-a)/.75); o = min(1, (t-a)/.35)*min(1, (b-t)/.28); put(f, 't_'+n, o, 0, (1-u)*46-(1-min(1, (b-t)/.28))*22, 1+.012*(t-a)/4 if b < 90 else 1, (1-u)*9, u*1.02 if n != 'e4' else None)
def rd(k, i):
    i = max(0, min(NF[k]-1, i)); f = cv2.imread(f'{SC}/r_{k}/{i:04d}.jpg')
    if f.shape[1] != W: f = cv2.resize(f, (W, H), interpolation=cv2.INTER_LANCZOS4); g = cv2.GaussianBlur(f, (0, 0), 1.3); f = cv2.addWeighted(f, 1.45, g, -.45, 0)
    return f.astype(np.float32)
def zoomblur(f, s, n=9):
    if s < .004: return f
    o = np.zeros_like(f)
    for j in range(n): z = 1+s*j/(n-1); o += cv2.warpAffine(f, np.float32([[z, 0, W/2*(1-z)], [0, z, H*.52*(1-z)]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    return o/n
def tourf(t):
    def one(k):
        v = tour.view(k, t); f = tour.persp(k, SC, W, H, *v).astype(np.float32); s = dict(tour.TOUR_INV)[k]
        if k in tour.HOT:
            n, y, p = tour.HOT[k]; q = tour.project(y, p, v, W, H); o = ease((t-s-.25)/.4)
            if q: put(f, 'h_'+n, o, sc=(.92+.05*math.sin(t*7))*(1+.35*max(0, 1-abs(t-tour.END_[k]+.28)/.12)*-.4), at=(q[0], q[1]))
        put(f, 'v_'+k, 1); return zoomblur(f, .16*max(0, 1-abs(t-tour.END_[k]-.02)/.24) if k != 'bath' else 0)
    ks = [k for _, k in TOUR]; i = max(j for j in range(4) if t >= TOUR[j][0]-.09 or j == 0); f = one(ks[i])
    if i and t < TOUR[i][0]+.09: m = (t-TOUR[i][0]+.09)/.18; f = one(ks[i-1])*(1-m)+f*m
    return f
gx, gy = np.meshgrid(np.linspace(-1, 1, W), np.linspace(-1, 1, H)); rad = np.hypot(gx*.75, gy).astype(np.float32); yb = np.array([26, 15, 9], np.float32); yc = np.array([62, 38, 25], np.float32)
bgv = (yb+(yc-yb)*np.exp(-((np.hypot(gx*.8, (gy+.25)*1.1))/.62)**2)[..., None]).astype(np.float32); CY = 620
rs = np.random.RandomState(5); DU = rs.rand(90, 5)
def finale(t):
    f = bgv.copy(); 
    for a, b, c, d, e in DU:
        x, y = (a+.012*math.sin(t*.7+e*9))*W, ((b-t*.012*(.4+d)) % 1)*H; r = 1.2+3.2*c**3; o = .10+.35*(.5+.5*math.sin(t*(1+d)+e*20))*c; cv2.circle(f, (int(x), int(y)), int(r*2), tuple(float(q) for q in f[int(y) % H, int(x) % W]+np.array([95, 170, 215])*o*.55), -1, cv2.LINE_AA)
    p0 = CUT['s5']; 
    if t < HIT_LOGO+.05:
        u = ease((t-p0)/2.1); R = 1500*(1-u)+330*u; c = ease((t-(HIT_LOGO-.62))/.62); R = R*(1-c)+58*c; cy = H/2*(1-u)+CY*u; zo = 1.0*(1-u)+1.32*u
        im, r = tour.planet('living', SC, W, H, max(R, 40)*1.0, 40+(t-p0)*38+c*120, 0, zo); M = np.float32([[1, 0, 0], [0, 1, cy-H/2]]); im = cv2.warpAffine(im, M, (W, H), borderMode=cv2.BORDER_REFLECT).astype(np.float32); r = cv2.warpAffine(r.astype(np.float32), M, (W, H), borderMode=cv2.BORDER_REPLICATE)
        ed = 1.0+2.2*(1-u)**2*1.0; pr = max(R, 40); al = np.clip((ed-r)*pr/2.0, 0, 1); sh = np.where(r < ed, 1-.55*u*np.clip(r/ed, 0, 1)**5, 1); rim = np.exp(-((r-ed)*pr/14)**2)*u; halo = np.exp(-np.clip(r-ed, 0, 9)*pr/110)*(r >= ed)*.5*u
        f = f*(1-al[..., None])+im*(sh*al)[..., None]*(1+1.2*c); f += (rim*.75+halo*.42)[..., None]*np.array([95, 175, 230], np.float32)
    k = int(round((t-(HIT_LOGO-.6))*FPS))
    if k >= 0:
        g = cv2.imread(f'{SC}/r_logo/{min(k, NF["logo"]-1):04d}.png', -1).astype(np.float32); s = 700; g = cv2.resize(g, (s, s), interpolation=cv2.INTER_AREA); o = ease((k/FPS)/.55); a = g[..., 3:]/255*o; y0, x0 = CY-s//2, W//2-s//2
        f[y0:y0+s, x0:x0+s] = f[y0:y0+s, x0:x0+s]*(1-a)+g[..., :3]*a
    fl = math.exp(-max(0, t-HIT_LOGO)*3.4) if t >= HIT_LOGO else ease((t-HIT_LOGO+.3)/.3)*.8
    if fl > .01: d = np.hypot(gx*W/2, gy*H/2+H/2-CY); f += (fl*(170*np.exp(-d/90)+80*np.exp(-d/330)+95*np.exp(-np.abs(gy*H/2+H/2-CY)/5-np.abs(gx)*2.4)))[..., None]*np.array([.62, .86, 1], np.float32)
    return f
def grade(f, t, i):
    s = cv2.resize(np.clip(f-168, 0, 255), (W//4, H//4), interpolation=cv2.INTER_AREA); s = cv2.GaussianBlur(s, (0, 0), 7)+.7*cv2.GaussianBlur(s, (0, 0), 26); f = f+cv2.resize(s, (W, H))*np.array([.30, .36, .42], np.float32)
    x = np.clip(f/255, 0, 1); x = x*(1-.16*(rad**2.6))[..., None]; x = x+.055*(x-.5)*(1-np.abs(2*x-1))*2; lum = x.mean(-1, keepdims=True); x = lum+(x-lum)*1.05; x = x*(1-(1-lum)**3*np.array([-.05, .0, .03], np.float32))
    n = np.random.RandomState(i).randn(H//2, W//2).astype(np.float32); x += cv2.resize(n, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]*.011; return x*255
def frame(i):
    t = i/FPS; X = CUT
    if t < X['s2']: f = rd('s1', i); f = zoomblur(f, .20*max(0, 1-abs(t-HIT_GLASS)/.16)) 
    elif t < X['tour']: f = rd('s2', i-round(X['s2']*FPS))
    elif t < X['s3a']: f = tourf(t); m = ease(1-(t-X['tour'])/.12); f = f*(1-m)+rd('s2', NF['s2']-1)*m if m > 0 else f
    elif t < X['s5']:
        k = next(q for q, e in (('s3a', 's3b'), ('s3b', 's3c'), ('s3c', 's4'), ('s4', 's5')) if t < X[e]); f = rd(k, i-round(X[k]*FPS)); 
    else: f = finale(t)
    if abs(t-HIT_GLASS-.02) < .14: f = f+(1-abs(t-HIT_GLASS-.02)/.14)*np.array([70, 85, 95], np.float32)
    if X['s5'] <= t < X['s5']+.3: m = 1-ease((t-X['s5'])/.3); f = f*(1-m)+rd('s4', NF['s4']-1)*m
    for c in ('s2', 's3a', 's4'):   # brevi dissolvenze luminose sui cambi di scena
        d = t-X[c]
        if 0 <= d < .17: f = f*(1+.35*(1-d/.17))
    f = f.astype(np.float32); titles(f, t); f = grade(f, t, i); f *= min(1, .35+t*6)*min(1, max(0, (END-t)/.5)); return np.clip(f, 0, 255).astype(np.uint8)
if __name__ == '__main__':
    a, b, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]; st = int(sys.argv[4]) if len(sys.argv) > 4 else 1; os.makedirs(out, exist_ok=True)
    for i in range(a, min(b, int(END*FPS)), st): cv2.imwrite(f'{out}/{i:04d}.jpg', frame(i), [1, 97])
