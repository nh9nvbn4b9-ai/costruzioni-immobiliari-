"""taglia.py <take.wav>...: allinea le battute con l'ASR, le ritaglia e misura espressivita'."""
import sys, glob, os, re, difflib, unicodedata, numpy as np, sherpa_onnx as so
from scipy.io import wavfile; from scipy.signal import resample_poly
P = [('a1','sei sicuro che il modo in cui presenti i tuoi immobili sia ancora al passo con il futuro'),('b1','immagina che i tuoi clienti possano entrare in un immobile esplorarlo in ogni dettaglio e visitarlo da qualsiasi luogo'),('c1','e non finisce qui'),('c2','un assistente ai vocale permette ai tuoi clienti di parlare direttamente con la tecnologia e ottenere informazioni sugli immobili in modo naturale'),('d1',"tutto questo in un'unica piattaforma progettata per le agenzie immobiliari"),('e1','il futuro delle visite immobiliari e gia qui'),('e2','entra in sferia'),('e3','le prime cento agenzie possono provarla gratuitamente per sette giorni')]
n = lambda s: re.sub(r"[^a-z0-9' ]", ' ', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode()).replace("'", ' ').split()
if False: pass
d = glob.glob(os.path.dirname(os.path.abspath(__file__))+'/../pk/sherpa*/')[0]
rec = so.OfflineRecognizer.from_transducer(encoder=d+'encoder.int8.onnx', decoder=d+'decoder.int8.onnx', joiner=d+'joiner.int8.onnx', tokens=d+'tokens.txt', model_type='nemo_transducer', num_threads=2)
def f0(y, sr):
    y = resample_poly(y, 8000, sr) if 8000 % sr else y; o = []; W = 400
    for i in range(0, len(y)-W, 120):
        x = y[i:i+W]; e = np.sqrt((x**2).mean())
        if e < .02: continue
        x = (x-x.mean())*np.hanning(W); a = np.fft.irfft(abs(np.fft.rfft(x, 1024))**2)[:W]; a = a/a[0]; L = slice(8000//420, 8000//62); k = np.argmax(a[L])+L.start
        if a[k] > .45: o.append(8000/k)
    return np.array(o)
for f in sys.argv[1:]:
    sr, y = wavfile.read(f); y = y/32768 if y.dtype == np.int16 else y; y = y.astype(np.float64); y = y/abs(y).max()*.9
    s = rec.create_stream(); s.accept_waveform(16000, resample_poly(np.r_[y, np.zeros(sr//2)], 16000, sr).astype(np.float32)); rec.decode_stream(s); r = s.result; w = []
    for t, a in zip(r.tokens, r.timestamps):
        if t.startswith((' ', '▁')) or not w: w.append([t.strip(' ▁'), a])
        else: w[-1][0] += t
    A = [(q, a) for t, a in w for q in n(t)]; B = [(q, k) for k, t in P for q in n(t)]; m = difflib.SequenceMatcher(None, [a for a, _ in A], [b for b, _ in B], False); st = {}; hit = 0
    for i, j, z in m.get_matching_blocks():
        for k in range(z): st.setdefault(B[j+k][1], []).append(A[i+k][1]); hit += 1
    e = np.sqrt(np.convolve(y**2, np.ones(sr//50)/(sr//50), 'same')); quiet = e < .012; p = f0(y, sr); se = 12*np.log2(p/np.median(p)); od = os.path.splitext(f)[0]+'_v'; os.makedirs(od, exist_ok=True)
    print('==', os.path.basename(f), round(len(y)/sr, 1), 's | parole', f'{hit}/{len(B)}', '| tono', round(np.median(p)), 'Hz | escursione', round(np.percentile(se, 95)-np.percentile(se, 5), 1), 'semitoni'); print('  ', r.text)
    ks = [k for k, _ in P]; c = [0]
    for a, b in zip(ks, ks[1:]):   # taglio al centro della pausa piu' lunga fra le due battute
        if a not in st or b not in st: c.append(c[-1]); continue
        i, j = int(st[a][-1]*sr), int((st[b][0]+.15)*sr); q = quiet[i:j].astype(int); best = (0, j)
        z = np.flatnonzero(np.diff(np.r_[0, q, 0])); best = max(((v-u, (u+v)//2+i) for u, v in zip(z[::2], z[1::2])), default=best); c.append(best[1])
    c.append(len(y)); D = []
    for k, a, b in zip(ks, c, c[1:]):
        x = y[a:b]; g = np.flatnonzero(e[a:b] > .012)
        if not len(g): D.append((k, 0)); continue
        x = x[max(0, g[0]-int(.03*sr)):g[-1]+int(.12*sr)].copy(); h = int(.012*sr); x[:h] *= np.linspace(0, 1, h); x[-4*h:] *= np.linspace(1, 0, 4*h); wavfile.write(f'{od}/vo_{k}.wav', sr, (x*32767).astype(np.int16)); D.append((k, round(len(x)/sr, 2)))
    print('  ', D)
