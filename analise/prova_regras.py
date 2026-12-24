"""Prova pareada nos 16 mundos, dias que nenhuma busca viu. Uso: python prova_regras.py <parte 0|1> <semente> <N>"""
import json, sys, time
import numpy as np
import aberta as ab, ataque_aberta as at, regras as rg
from busca_formato import nota
parte = int(sys.argv[1]); sem = int(sys.argv[2]); N = int(sys.argv[3])   # ataque_aberta le o N de argv[3]
L = rg.Leitura(); O = (.5, .75, 1.05, 1.35); J = lambda f: json.load(open(f)); t = time.time()
def desl(n, m):          # dias novos tambem nos ataques: outra semente do mundo base
    v = m() if n not in ("mundo livre, dias novos",) else ab.mundo_livre(N, sem+1); w = ab.mundo(N, sem); return {**v, **{a: w[a] for a in ("Z", "Zr")}}
F = [("atual (fixo)", J("final_13.42_R5.json"), {}), ("fixo R4 otimo", J("part_13.42_fixo_R4.json"), {}), ("calc R4", J("part_13.42_kg_R4.json"), dict(regra="kg", off=O, folga=.15)), ("calc R5", J("part_13.42_kg_R5.json"), dict(regra="kg", off=O, folga=.15)), ("calc R5 folga 0", J("part_13.42_kg_R5.json"), dict(regra="kg", off=O))]
print(f"{'mundo':34s}", " ".join(f"{a[0]:>16s}" for a in F), flush=True); T = []
for i, (n, m) in enumerate(at.C.items()):
    if i % 2 != parte: continue
    v = desl(n, m); r = [nota(v, rg.simular(p, v, L, **k))[4] for _, p, k in F]; T.append([x.mean() for x in r])
    print(f"{n:34s} {r[0].mean():16.3f}", " ".join(f"{(x-r[0]).mean():+8.3f}±{(x-r[0]).std()/N**.5:.3f} " for x in r[1:]), f"{time.time()-t:.0f}s", flush=True)
