"""Misturas da regra calculada com o g fixo, custo de troca e ordem da 1a rodada. Uso: python regra_kg2.py <kg|troca> [N] [semente]"""
import json, sys, time
import numpy as np
import aberta as ab, ataque_aberta as at, regras as rg
from busca_formato import nota
et = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 2500; sem = int(sys.argv[3]) if len(sys.argv) > 3 else 8800; at.N = N; t = time.time()
W = [("estudo", ab.mundo(N, sem)), ("livre", ab.mundo_livre(N, sem+1))]+[(n, at.C[k]()) for n, k in (("qq", "estudo, melhor em qualquer lugar"), ("x2,5", "idem, efeito x2,5"), ("antigo3", "mundo antigo (3 formas)"), ("reta", "antigo, forma reta"), ("ingr", "antigo, forma ingreme"))]
p = json.load(open("final_13.42_R5.json")); L = rg.Leitura(); O = (.5, .75, 1.05, 1.35)
def linha(nm, base, W, **k):
    L_ = k.pop("L", L); o = []; g = []
    for (w, v), b in zip(W, base): d = nota(v, rg.simular(p, v, L_, **k))[4]-b; o.append(f"{w} {d.mean():+.3f}±{d.std()/N**.5:.3f}"); g.append(d.mean())
    print(f"{nm:22s}", " ".join(o), f"| 2 mundos {(g[0]+g[1])/2:+.4f} | {time.time()-t:.0f}s", flush=True)
if et == "kg":
    base = [nota(v, rg.simular(p, v, L))[4] for _, v in W]; print("g fixo", " ".join(f"{w} {b.mean():.3f}" for (w, _), b in zip(W, base)))
    for nm, k in (("kg", {}), ("kg folga 5%", dict(folga=.05)), ("kg folga 15%", dict(folga=.15)), ("kg folga 40%", dict(folga=.4))): linha(nm, base, W, regra="kg", off=O, **k)
else:
    W = W[:3]+W[4:5]; o2 = [0, 2, 1, 1, 2, 0]; o3 = [1, 0, 2, 2, 0, 1]
    for tr in (.1, .3):
        for _, v in W: v["tro"] = np.full(N, tr)
        base = [nota(v, rg.simular(p, v, L))[4] for _, v in W]; print(f"custo de troca {tr}/ln, g fixo", " ".join(f"{w} {b.mean():.3f}" for (w, _), b in zip(W, base)))
        LT = rg.Leitura(troca=.08)
        for nm, k in (("leitura com troca", dict(L=LT)), ("ordem 0 2 1", dict(ordem=o2)), ("ordem 1 0 2", dict(ordem=o3)), ("kg", dict(regra="kg", off=O)), ("kg + leitura troca", dict(L=LT, regra="kg", off=O))): linha(nm, base, W, **k)
    for _, v in W: v.pop("tro")
    base = [nota(v, rg.simular(p, v, L))[4] for _, v in W]; print("sem custo de troca"); linha("leitura com troca", base, W, L=rg.Leitura(troca=.08))
