"""Ripete singole battute con la stessa voce di una ripresa. rifai.py <cartella _v di riferimento> <battute riferimento> <battute> <giri> <seme>"""
import sys, time, os, torch, numpy as np, soundfile as sf
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(4)
P = {'a1': "Sei sicuro che il modo in cui presenti i tuoi immobili sia ancora al passo con il futuro?", 'b1': "Immagina che i tuoi clienti possano entrare in un immobile, esplorarlo in ogni dettaglio e visitarlo da qualsiasi luogo.", 'c1': "E non finisce qui.",
 'c2': "Un assistente AI vocale permette ai tuoi clienti di parlare direttamente con la tecnologia e ottenere informazioni sugli immobili in modo naturale.", 'd1': "Tutto questo, in un'unica piattaforma progettata per le agenzie immobiliari.", 'e1': "Il futuro delle visite immobiliari è già qui.", 'e2': "Entra in Sferia.", 'e3': "Le prime cento agenzie possono provarla gratuitamente per sette giorni."}
d, ref, K, G, S = sys.argv[1], sys.argv[2].split(','), sys.argv[3].split(','), int(sys.argv[4]), int(sys.argv[5]); t = time.time()
A = []; 
for k in ref: y, sr = sf.read(f'{d}/vo_{k}.wav'); A += [y, np.zeros(int(.3*sr))]
m = Qwen3TTSModel.from_pretrained('m-1.7B-Base', device_map='cpu', dtype=torch.bfloat16); pr = m.create_voice_clone_prompt(ref_audio=(np.concatenate(A).astype(np.float32), sr), ref_text=' '.join(P[k] for k in ref)); o = d.replace('_v', '_r'); os.makedirs(o, exist_ok=True)
for g in range(G):
    torch.manual_seed(S+g); w, sr = m.generate_voice_clone(text=[P[k] for k in K], language=['Italian']*len(K), voice_clone_prompt=pr*len(K), max_new_tokens=140)
    for k, y in zip(K, w): sf.write(f'{o}/{k}_{S+g}.wav', y, sr, subtype='PCM_16'); print(k, S+g, round(len(y)/sr, 2), round(time.time()-t), flush=True)
