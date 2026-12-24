"""Finalistas em dias novos (sementes que a busca nunca viu), pareados. Uso: python finalistas.py <min> <semente> [N]"""
import sys, math, time
import numpy as np
import busca_formato as bf
from busca_formato import mundo, joga, Leitor, nota, plano, fixo, ln, TA, PAUSA
mins, sem, N = float(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 6000
V = lambda: mundo(N, sem); ler = Leitor()
def recentra(fases):
    """fases: lista de (niveis relativos ao centro, passadas, fracao dos alvos, divisao). A 1a usa o centro da faixa."""
    v = V(); nb = sum(len(z)*p for z, p, *_ in fases); tot = (mins*60-nb*PAUSA)/TA; X = Y = None; ms = []; c = np.zeros(N)
    allms = []
    for z, p, fr, dv in fases:
        d = np.array(dv, float)/sum(dv); s = [k for q in range(p) for k in (range(len(z)) if q % 2 == 0 else range(len(z)-1, -1, -1))]; allms.append((np.array(z)[s], np.maximum(d[s]*tot*fr/p, 2)))
    T = sum(m.sum() for _, m in allms)
    for i, (s, m) in enumerate(allms):
        x = np.clip(c[:, None]+s, ln(260), ln(4800)); y = joga(v, x, m, sum(ms), T); ms = ms+list(m); X = x if X is None else np.hstack([X, x]); Y = y if Y is None else np.hstack([Y, y]); c = ler(X, Y, ms)
    return c
L3 = [ln(300), ln(1250), ln(4200)]; L4 = [ln(270), ln(530), ln(2400), ln(4300)]; g = math.log(3.3); C = {}
import json
from formatos_pop import psa
C["PSA do app"] = psa(V(), json.load(open("psa_largo_13.42_cert.json" if mins < 20 else "psa_largo_27.38_cert.json"))["desenho"])[0]
C["sem testar"] = np.full(N, -.08)
C["3 sens x4 (40/20/40)"] = fixo(V(), L3, 4, mins, ler, [2, 1, 2]); C["3 sens x6 (40/20/40)"] = fixo(V(), L3, 6, mins, ler, [2, 1, 2]); C["3 sens x8 (40/20/40)"] = fixo(V(), L3, 8, mins, ler, [2, 1, 2])
C["4 sens x4"] = fixo(V(), L4, 4, mins, ler, [3, 2, 2, 3]); C["4 sens x6"] = fixo(V(), L4, 6, mins, ler, [3, 2, 2, 3])
C["3 largas + 2 a 3,3x"] = recentra([(L3, 2, .4, [2, 1, 2]), ([-g, g], 5, .6, [1, 1])])
C["3 largas + 3 a 3,3x"] = recentra([(L3, 2, .4, [2, 1, 2]), ([-g, 0, g], 4, .6, [2, 1, 2])])
C["3 larg + 3,3x + 3,3x"] = recentra([(L3, 2, .34, [2, 1, 2]), ([-g, g], 3, .33, [1, 1]), ([-g, g], 3, .33, [1, 1])])
C["4 largas + 2 a 3,3x"] = recentra([(L4, 2, .5, [3, 2, 2, 3]), ([-g, g], 4, .5, [1, 1])])
R = {k: nota(V(), x) for k, x in C.items()}; ref = R["3 sens x6 (40/20/40)"][4]
for k, a in sorted(R.items(), key=lambda o: o[1][0]): d = a[4]-ref; print(f"  {k:24s} perda {a[0]:.4f}%  dif {d.mean():+.4f} +-{d.std()/math.sqrt(N):.4f}  95% {a[1]:.2f}  erro {a[2]:.1f}%  ate10 {a[3]:.0f}%")
