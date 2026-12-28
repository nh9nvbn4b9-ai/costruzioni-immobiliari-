"""Narrazione: Supertonic 3 (sherpa-onnx 1.13.8), voce maschile 7. Uso: voce.py <cartella modello> <out>"""
import sys, numpy as np, sherpa_onnx as so
from scipy.io import wavfile
d, out = sys.argv[1].rstrip('/')+'/', sys.argv[2]
m = so.OfflineTtsSupertonicModelConfig(*[d+x for x in ('duration_predictor.int8.onnx', 'text_encoder.int8.onnx', 'vector_estimator.int8.onnx', 'vocoder.int8.onnx', 'tts.json', 'unicode_indexer.bin', 'voice.bin')])
t = so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(supertonic=m, num_threads=4)))
P = {'a1': ("Sei sicuro che il modo in cui presenti i tuoi immobili, sia ancora al passo con il futuro?", 1.08),
 'b1': ("Immagina che i tuoi clienti possano entrare in un immobile, esplorarlo in ogni dettaglio, e visitarlo da qualsiasi luogo.", 1.08),
 'c1': ("E non finisce qui.", .9),
 'c2': ("Un assistente AI vocale permette ai tuoi clienti di parlare direttamente con la tecnologia, e ottenere informazioni sugli immobili in modo naturale.", 1.08),
 'd1': ("Tutto questo, in un'unica piattaforma progettata per le agenzie immobiliari.", 1.05), 'e1': ("Il futuro delle visite immobiliari è già qui.", .98),
 'e2': ("Entra in Sferia.", .92), 'e3': ("Le prime cento agenzie possono provarla gratuitamente per sette giorni.", 1.0)}
for k, (x, sp) in P.items():
    g = so.GenerationConfig(); g.sid = 7; g.num_steps = 24; g.speed = sp; g.extra = {'lang': 'it'}
    a = t.generate(x, g); y = np.array(a.samples); r = a.sample_rate; e = np.where(abs(y) > .006*abs(y).max())[0]; y = y[max(0, e[0]-900):e[-1]+4000]
    wavfile.write(f'{out}/vo_{k}.wav', r, (y/abs(y).max()*30000).astype(np.int16)); print(k, round(len(y)/r, 2), flush=True)
