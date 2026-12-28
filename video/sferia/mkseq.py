"""Prepara le schermate animate da mappare su monitor e telefoni."""
import sys, os, json, subprocess, numpy as np
from timeline import *; from shots import NF
SC = os.environ['SPOT_TMP']; what = sys.argv[1:]; env = np.load(f'{SC}/vo/env.npy'); HERE = os.path.dirname(os.path.abspath(__file__))
def go(kind, k, F): json.dump(F, open(f'{SC}/{k}.json', 'w')); os.system(f'rm -rf {SC}/seq_{k}'); subprocess.run(['node', f'{HERE}/ui/shot.js', kind, f'{SC}/seq_{k}', f'{SC}/{k}.json'], check=True); print(k, len(F))
def lev(i): a = env[max(0, i-2):i+3]; return float(min(1, .10+.9*(a.mean()/.15)**.8)) if len(a) else .1
if 'call' in what:
    for k, off in (('s3b', 0), ('s3c', 3.75)):
        f0 = round(CUT[k]*FPS); go('call', k, [[3+off+i/FPS, lev(f0+i), float(np.clip((off+i/FPS-1.0)/.5, 0, 1))] for i in range(NF[k]+4)])
if 'dash' in what: go('dash', 's4', [[i/FPS] for i in range(NF['s4']+4)])
if 'mon' in what:
    import cv2, tour; d = f'{SC}/seq_s2'; os.system(f'rm -rf {d}; mkdir -p {d}'); u = cv2.imread(f'{SC}/layers/w_living.png', -1).astype(np.float32); a = u[..., 3:]/255
    for i in range(NF['s2']+4): t = CUT['s2']+i/FPS; f = tour.persp('living', SC, 1920, 1080, *tour.view('living', t)); cv2.imwrite(f'{d}/{i+1:04d}.jpg', (f*(1-a)+u[..., :3]*a).astype(np.uint8), [1, 95])
if 'thumbs' in what:
    import cv2, tour
    for k, n, v in (('living', 'living', (-66, -5, 74)), ('kitchen', 'kitchen', (118, -6, 80)), ('bed', 'bed', (24, -8, 72)), ('bath', 'bath', (-148, -9, 72))): cv2.imwrite(f'{HERE}/ui/img/{n}.jpg', tour.persp(k, SC, 960, 600, *v), [1, 93])
