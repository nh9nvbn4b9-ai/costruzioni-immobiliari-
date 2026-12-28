"""Visita virtuale: proiezioni dalle vere fotografie sferiche."""
import numpy as np, cv2, math
from timeline import *; from shots import TOUR
P = {}
def pano(k, SC):
    if k not in P: im = cv2.imread(f'{SC}/pano/{k}.jpg'); P[k] = np.concatenate([im, im[:, :4]], 1)
    return P[k]
def ease(t): t = max(0., min(1., t)); return t*t*t*(t*(6*t-15)+10)
def rays(w, h, vfov):
    f = h/2/math.tan(math.radians(vfov)/2); x, y = np.meshgrid(np.arange(w)-w/2+.5, h/2-.5-np.arange(h)); return np.stack([x/f, np.ones_like(x), y/f], -1).astype(np.float32), f
def look(d, yaw, pitch, roll=0):
    cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch)); cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); cr, sr = math.cos(math.radians(roll)), math.sin(math.radians(roll))
    Rr = np.array([[cr, 0, sr], [0, 1, 0], [-sr, 0, cr]]); Rp = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]]); Ry = np.array([[cy, sy, 0], [-sy, cy, 0], [0, 0, 1]]); return d @ (Ry @ Rp @ Rr).T.astype(np.float32)
def sample(im, d):
    H, W = im.shape[0], im.shape[1]-4; n = np.linalg.norm(d, axis=-1); lon = np.arctan2(d[..., 0], d[..., 1]); lat = np.arcsin(np.clip(d[..., 2]/n, -1, 1))
    return cv2.remap(im, ((lon/(2*np.pi)+.5)*W % W).astype(np.float32), np.clip((.5-lat/np.pi)*H, 0, H-1).astype(np.float32), cv2.INTER_CUBIC)
def persp(k, SC, w, h, yaw, pitch, vfov): d, f = rays(w, h, vfov); return sample(pano(k, SC), look(d, yaw, pitch))
def project(yaw, pitch, v, w, h):
    """Posizione sullo schermo di un punto (yaw, pitch) con vista v=(yaw,pitch,vfov)."""
    a, b = math.radians(yaw), math.radians(pitch); p = np.array([math.sin(a)*math.cos(b), math.cos(a)*math.cos(b), math.sin(b)]); y, q = math.radians(v[0]), math.radians(v[1])
    p = np.array([p[0]*math.cos(y)-p[1]*math.sin(y), p[0]*math.sin(y)+p[1]*math.cos(y), p[2]]); p = np.array([p[0], p[1]*math.cos(q)+p[2]*math.sin(q), -p[1]*math.sin(q)+p[2]*math.cos(q)])
    if p[1] < .1: return None
    f = h/2/math.tan(math.radians(v[2])/2); return w/2+f*p[0]/p[1], h/2-f*p[2]/p[1], f
# regia dello sguardo: (tempo, yaw, pitch); hotspot verso la stanza successiva
LOOK = dict(living=[(5.6, -72, 1), (7.75, -46, 0), (9.55, 3, -3)], kitchen=[(9.35, 96, -4), (10.95, 176, -3)], bed=[(10.75, -34, -8), (12.15, 24, -8)], bath=[(11.95, -62, -6), (13.3, -142, -10)])
HOT = dict(living=('kitchen', 6, -9), kitchen=('bed', 171, -11), bed=('bath', 29, -13)); END_ = dict(living=9.45, kitchen=10.85, bed=12.05, bath=13.3)
def view(k, t):
    L = LOOK[k]; T = [p[0] for p in L]
    if len(L) == 3: from scipy.interpolate import PchipInterpolator as I; y = float(I(T, [p[1] for p in L])(min(max(t, T[0]), T[-1]))); pi = float(I(T, [p[2] for p in L])(min(max(t, T[0]), T[-1])))
    else: u = (t-T[0])/(T[1]-T[0]); u = u+.13*math.sin(2*math.pi*u)*-1 if 0 < u < 1 else min(1, max(0, u)); y = L[0][1]+(L[1][1]-L[0][1])*u; pi = L[0][2]+(L[1][2]-L[0][2])*u
    fov = 88; e = END_[k]; 
    if k != 'bath': fov -= 40*max(0, min(1, (t-e+.32)/.42))**2
    s = dict(TOUR_INV)[k]
    if k != 'living': fov += 26*(1-ease((t-s+.12)/.65))
    return y, pi, fov
TOUR_INV = [(k, t) for t, k in TOUR]
def planet(k, SC, w, h, R, spin, tilt, zoom):
    """Proiezione stereografica: la casa intera richiusa in una sfera di raggio R px."""
    x, y = np.meshgrid(np.arange(w)-w/2+.5, np.arange(h)-h/2+.5); r = np.hypot(x, y)/R; a = np.arctan2(x, -y); c = 2*np.arctan(r*zoom); lat = c-np.pi/2
    d = np.stack([np.sin(a)*np.cos(lat), np.cos(a)*np.cos(lat), np.sin(lat)], -1).astype(np.float32); return sample(pano(k, SC), look(look(d, 0, tilt), spin, 0)), r
