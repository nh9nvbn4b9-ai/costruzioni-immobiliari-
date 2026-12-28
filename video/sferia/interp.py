"""Completa i fotogrammi mancanti (riprese lente rese a 12 fps) con interpolazione a flusso ottico bidirezionale."""
import sys, os, cv2, numpy as np
d = sys.argv[1]; I = sorted(int(f[:4]) for f in os.listdir(d) if f.endswith('.jpg') and 'i' not in f[:4])
def flow(a, b): f = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); return f.calc(a, b, None)
for a, b in zip(I, I[1:]):
    if b-a != 2: continue
    A, B = (cv2.imread(f'{d}/{x:04d}.jpg') for x in (a, b)); g, h = (cv2.cvtColor(x, cv2.COLOR_BGR2GRAY) for x in (A, B)); H, W = g.shape; X, Y = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32)); F, G = flow(g, h), flow(h, g)
    u = cv2.remap(A, X-.5*F[..., 0], Y-.5*F[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); v = cv2.remap(B, X-.5*G[..., 0], Y-.5*G[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); cv2.imwrite(f'{d}/{a+1:04d}.jpg', cv2.addWeighted(u, .5, v, .5, 0), [1, 97])
