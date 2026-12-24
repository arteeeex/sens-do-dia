"""Otimiza a busca aberta nos dois mundos juntos (estudo + livre). Uso: python robusta2.py leitura|desenho <min> <K> <R> [N]"""
import json, math, sys, time
import numpy as np
import aberta as ab
from busca_formato import nota, ln
def alvo(N, s1, s2): 
    A, B = ab.mundo(N, s1), ab.mundo_livre(N, s2); return (lambda p: [nota(v, ab.simular(p, v)) for v in (A, B)])
m2 = lambda r: (r[0][0]+r[1][0])/2
P1 = lambda **k: ab.mistura(**{**dict(loc=((.0282, .5), (.09, .5)), forma=((.006, 1),)), **k})
ab.LEIT = P1()
if __name__ == "__main__":
    if sys.argv[1] == "leitura":
        f = alvo(3500, 401, 402); p = json.load(open("aberta_13.42_K3_R3.json"))
        for n, k in (("base .0282/.09", {}), ("larga .07", dict(loc=((.0282, .5), (.07, .5)))), ("larga .12", dict(loc=((.0282, .5), (.12, .5)))), ("70/30", dict(loc=((.0282, .7), (.09, .3)))), ("30/70", dict(loc=((.0282, .3), (.09, .7)))), ("uma so .05", dict(loc=((.05, 1),))), ("forma .003", dict(forma=((.003, 1),))), ("forma .010", dict(forma=((.010, 1),))), ("forma .015", dict(forma=((.015, 1),))), ("escala larg .7", dict(larg=.7)), ("escala larg 1.4", dict(larg=1.4)), ("escala cen 1.0", dict(cen=1.)), ("escala cen 2", dict(cen=2.)), ("9 escalas", dict(nk=9))):
            ab.LEIT = P1(**k); r = f(p); print(f"{n:16s} estudo {r[0][0]:.3f} livre {r[1][0]:.3f} media {m2(r):.4f}", flush=True); time.sleep(.05)
    else:
        mins, K, R = float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); N = int(sys.argv[5]) if len(sys.argv) > 5 else 1500; f = alvo(N, 411, 412); t = time.time()
        nb = 2*K+4*(R-1); m = (mins*60-nb*ab.PAUSA)/ab.TA/nb; p = dict(z=list(np.linspace(ln(290), ln(3800), K)), n1=m, g=[1.2-.12*i for i in range(R-1)], n=[m]*(R-1)); b = m2(f(p)); ps = 1.
        def aj(q): tot = 2*K*q["n1"]+4*sum(q["n"]); s = (tot+(mins-ab.minutos(q))*60/ab.TA)/tot; q["n1"] *= s; q["n"] = [a*s for a in q["n"]]; return q
        for vo in range(5):
            mex = False
            for ch in [("z", i) for i in range(K)]+[("g", i) for i in range(R-1)]+[("n1", 0)]+[("n", i) for i in range(R-1)]:
                if time.time()-t > 110: break
                for sg in (1, -1):
                    q = json.loads(json.dumps(p))
                    if ch[0] == "z": q["z"][ch[1]] = float(np.clip(q["z"][ch[1]]+sg*.2*ps, ab.ZLO, ab.ZHI))
                    elif ch[0] == "g": q["g"][ch[1]] = max(.2, q["g"][ch[1]]+sg*.2*ps)
                    elif ch[0] == "n1": q["n1"] *= math.exp(sg*.3*ps)
                    else: q["n"][ch[1]] *= math.exp(sg*.35*ps)
                    q = aj(q); n = m2(f(q))
                    if n < b-1e-5: p, b, mex = q, n, True; break
            if not mex: ps /= 2
        r = alvo(5000, 7001, 7002)(p); print(f"{mins} K{K} R{R}: novos: estudo {r[0][0]:.3f} livre {r[1][0]:.3f} media {m2(r):.4f} | {ab.txt(p)} | {time.time()-t:.0f}s", flush=True); json.dump(p, open(f"robusta_{mins:g}_K{K}_R{R}.json", "w"))
