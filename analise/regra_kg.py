"""A regra que calcula o par mais informativo ganha do g fixo? Diferenca pareada (mesmos dias) com erro. Uso: python regra_kg.py [N] [semente]"""
import json, sys, time
import numpy as np
import aberta as ab
import regras as rg
from busca_formato import nota
N = int(sys.argv[1]) if len(sys.argv) > 1 else 2000; sem = int(sys.argv[2]) if len(sys.argv) > 2 else 8800
import ataque_aberta as at; at.N = N
W = [("estudo", ab.mundo(N, sem)), ("livre", ab.mundo_livre(N, sem+1))]+[(n, at.C[k]()) for n, k in (("qq lugar", "estudo, melhor em qualquer lugar"), ("x2,5", "idem, efeito x2,5"), ("antigo3", "mundo antigo (3 formas)"), ("reta", "antigo, forma reta"), ("ingreme", "antigo, forma ingreme"))]
p = json.load(open("final_13.42_R5.json")); L = rg.Leitura(); t = time.time(); base = []
for w, v in W: base.append(nota(v, rg.simular(p, v, L))[4])
print("g fixo          ", " ".join(f"{w} {b.mean():.3f}" for (w, _), b in zip(W, base)), f"{time.time()-t:.0f}s", flush=True)
for nm, off in (("kg .3-1.35", rg.OFF), ("kg .5-1.35", (.5, .75, 1.05, 1.35)), ("kg .5-1.6", (.5, .7, .9, 1.1, 1.35, 1.6)), ("kg .7-1.35", (.7, .9, 1.1, 1.35))):
    o = []
    for (w, v), b in zip(W, base):
        d = nota(v, rg.simular(p, v, L, "kg", off))[4]-b; o.append(f"{w} {d.mean():+.3f}±{d.std()/N**.5:.3f}")
    print(f"{nm:16s}", " ".join(o), f"{time.time()-t:.0f}s", flush=True)
