"""Acabamento: g e alvos mudam em linha reta da 1a a ultima rodada (8 numeros). Dois mundos. Uso: python acabar_aberta.py <min> <R> [N] [segundos]"""
import json, math, sys, time
import numpy as np
import aberta as ab
from robusta2 import alvo, m2, ln
ab.LEIT = ab.mistura()
mins, R, N = float(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 5000; LIM = float(sys.argv[4]) if len(sys.argv) > 4 else 100
def monta(t):
    z1, z2, z3, g0, g1, l1, l2 = t; u = np.linspace(0, 1, R-1); w = np.exp(l2*u); nb = 6+4*(R-1); tot = (mins*60-nb*ab.PAUSA)/ab.TA; a = math.exp(l1); s = tot/(6*a+4*w.sum())
    return dict(z=[max(z1, ab.ZLO), z2, min(z3, ab.ZHI)], n1=a*s, g=list(g0+(g1-g0)*u), n=list(w*s))
t = [ln(280), ln(900), ln(3200), 1.05, .85, -.8, 0.]; ps = [.25, .4, .25, .2, .2, .5, .5]; f = alvo(N, 511, 512); b = m2(f(monta(t))); T = time.time(); k = 1.
while k > .2 and time.time()-T < LIM:
    mex = False
    for i in range(7):
        for sg in (1, -1):
            q = list(t); q[i] += sg*ps[i]*k; n = m2(f(monta(q)))
            if n < b-2e-5: t, b, mex = q, n, True; break
    if not mex: k /= 2
p = monta(t); p["n1"] = max(3, round(p["n1"])); p["n"] = [round(a) for a in p["n"]]
r = [alvo(8000, 7001+2*i, 7002+2*i)(p) for i in range(2)]; e = np.mean([[a[0][0], a[1][0]] for a in r], 0)
print(f"{mins} R{R}: novos: estudo {e[0]:.4f} livre {e[1]:.4f} media {e.mean():.4f} | {ab.minutos(p):.1f} min | {ab.txt(p)} | {time.time()-T:.0f}s", flush=True); json.dump(p, open(f"final_{mins:g}_R{R}.json", "w"))
