"""Encurtar a espera entre alvos atrapalha? Com menos espera a mira ainda esta andando quando o alvo aparece.
Prova: nos alvos ja jogados, a velocidade da mira nos primeiros 40 ms (antes de dar para reagir) muda o tempo ou o ruido?
Cada alvo comparado com ele mesmo na mesma rodada e sens. Uso: python espera.py <a.json> ..."""
import json, sys, math, numpy as np
from collections import defaultdict
sys.stdout.reconfigure(encoding="utf-8"); P = []; V = []
for i, arq in enumerate(sys.argv[1:]):
    s = json.load(open(arq, encoding="utf-8"))["sessao"]; G = defaultdict(list)
    for q in s["rodadas"]:
        for ib in q["blocos"]:
            b = s["blocos"][ib]; ant = None
            for d in b["duelos"]:
                if d["slot"] < 0 or d.get("t") is None or len(d.get("am") or []) < 8: continue
                A = np.array([r[:5] for r in d["am"]], float); k = A[:, 0] <= 40; v = np.hypot(np.ptp(A[k, 3]), np.ptp(A[k, 4]))/max(A[k, 0].max(), 1)*1000
                u = A[A[:, 0] >= A[-1, 0]-40]; vf = np.hypot(np.ptp(u[:, 3]), np.ptp(u[:, 4]))/max(np.ptp(u[:, 0]), 1)*1000
                V.append((v, vf)); G[q["n"], round(b["x"], 5), d["slot"]].append((v, math.log(5 if d["timeout"] else max(.05, d["t"]))))
    for w in G.values():
        for a in range(len(w)):
            for c in range(a+1, len(w)): P.append((w[a][0], w[c][0], w[a][1]-w[c][1]))
P, V = np.array(P), np.array(V); print(f"{len(V)} alvos | graus/s ao aparecer: mediana {np.median(V[:, 0]):.0f}, 75% {np.quantile(V[:, 0], .75):.0f}, 90% {np.quantile(V[:, 0], .9):.0f}, 97% {np.quantile(V[:, 0], .97):.0f} | no fim do duelo anterior: mediana {np.median(V[:, 1]):.0f}, 75% {np.quantile(V[:, 1], .75):.0f}")
l = lambda v: np.log(1+v/5); x = l(P[:, 0])-l(P[:, 1]); y = P[:, 2]-P[:, 2].mean(); b = (x@y)/(x@x); e = y-b*x; se = math.sqrt(e@e/(len(y)-2)/(x@x)); print(f"{len(P)} pares: tempo muda {b:+.3f} ± {se:.3f} por ln(1+v/5) (parado -> 40 graus/s = {b*l(40)*100:+.0f}% ± {se*l(40)*100:.0f}%)")
m = np.maximum(P[:, 0], P[:, 1]); 
for lo, hi in ((0, 2), (2, 10), (10, 30), (30, 1e9)):
    k = (m >= lo) & (m < hi)
    if k.sum() > 20: print(f"  mira ate {hi:g} graus/s: {k.sum():4d} pares, ruido por alvo {P[k, 2].std()/2**.5:.3f} ± {P[k, 2].std()/2**.5/math.sqrt(2*k.sum()):.3f}")
