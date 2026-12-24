"""Decisao: atual x regra calculada, so os 2 mundos principais, muitos dias. Uso: python decide.py <semente> <N>"""
import json, sys, time
import numpy as np
import aberta as ab, regras as rg
from busca_formato import nota
sem, N = int(sys.argv[1]), int(sys.argv[2]); L = rg.Leitura(); J = lambda f: json.load(open(f)); t = time.time(); O = (.5, .75, 1.05, 1.35)
A = J("final_13.42_R5.json"); K5 = J("part_13.42_kg_R5.json"); K6 = J("part_13.42_kg_R6.json")
D = {}
for s in range(sem, sem+3):
    W = (ab.mundo(N, s*10), ab.mundo_livre(N, s*10+1)); b = [nota(v, rg.simular(A, v, L))[4] for v in W]
    for nm, p, k in (("calc R5", K5, {}), ("calc R6", K6, {}), ("calc R5, 0,35 a 1,8", K5, dict(off=(.35, .6, .9, 1.25, 1.8)))):
        r = [nota(v, rg.simular(p, v, L, "kg", **{"off": O, **k}))[4] for v in W]; D.setdefault(nm, []).append([x-y for x, y in zip(r, b)])
for nm, d in D.items():
    e, l = np.concatenate([x[0] for x in d]), np.concatenate([x[1] for x in d]); f = lambda x: f"{x.mean():+.4f}±{x.std()/len(x)**.5:.4f}"
    print(f"{nm:20s} estudo {f(e)} livre {f(l)} media {(e.mean()+l.mean())/2:+.4f}±{np.hypot(e.std(), l.std())/2/len(e)**.5:.4f} ({len(e)} dias) {time.time()-t:.0f}s", flush=True)
