"""Leitura nova x atual nos 16 ataques, pareado. Uso: python leitura_ataques.py <desenho.json> <semente> <N>"""
import json, sys, numpy as np, aberta as ab, ataque_aberta as at
from busca_formato import nota
p = json.load(open(sys.argv[1])); N = int(sys.argv[3]); A = (ab.mistura(), ab.MUP.copy()); Z1 = A[1]*np.array([0, 1, 1, 1]); F = dict(forma=((.003, 1),))
V = {"larg.6 b1 0": (ab.mistura(larg=.6), Z1), "+f.003": (ab.mistura(larg=.6, **F), Z1), "larg.6 b1 meio f.004": (ab.mistura(larg=.6, forma=((.004, 1),)), A[1]*np.array([.5, 1, 1, 1]))}; S = {k: [] for k in V}
print(f"{'':34s} atual  ", "  ".join(V))
for n, m in at.C.items():
    ab.LEIT, ab.MUP = A; v = m(); b = nota(v, ab.simular(p, v))[4]; o = []
    for k, (L, M) in V.items(): ab.LEIT, ab.MUP = L, M; d = nota(v, ab.simular(p, v))[4]-b; o.append(f"{d.mean():+.3f}±{d.std()/N**.5:.3f}"); S[k].append(d.mean()/b.mean())
    print(f"{n:34s} {b.mean():.3f}  ", "  ".join(o), flush=True)
print("mudanca relativa media:", {k: f"{100*np.mean(v):+.1f}%" for k, v in S.items()}, "| piora em", {k: sum(x > .01 for x in v) for k, v in S.items()})
