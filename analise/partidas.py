"""Busca com varias partidas. Formatos: fixo (par), tres (3 sens por rodada), kg (par calculado). Alvo = media do mundo do
estudo e do mundo livre. Uso: python partidas.py <min> <formato> <R> [N] [segundos]"""
import json, math, sys, time
import numpy as np
import aberta as ab, regras as rg
from busca_formato import nota, ln
mins, fo, R = float(sys.argv[1]), sys.argv[2], int(sys.argv[3]); N = int(sys.argv[4]) if len(sys.argv) > 4 else 2500; LIM = float(sys.argv[5]) if len(sys.argv) > 5 else 50
L = rg.Leitura(); q4 = 6 if fo == "tres" else 4; kw = dict(regra="kg", off=(.5, .75, 1.05, 1.35), folga=.15) if fo == "kg" else {}
def monta(t):
    zs, g0, g1, l1, l2 = sorted(t[:-4]), *t[-4:]; K = len(zs); u = np.linspace(0, 1, max(R-1, 1)); w = np.exp(l2*u); nb = 2*K+q4*(R-1); tot = (mins*60-nb*ab.PAUSA)/ab.TA; a = math.exp(l1); s = tot/(2*K*a+q4*w.sum())
    return dict(z=[float(np.clip(z, ab.ZLO, ab.ZHI)) for z in zs], n1=max(3., a*s), g=[max(.15, g0+(g1-g0)*x) for x in u], n=list(np.maximum(w*s, 3)), tres=int(fo == "tres"))
def alvo(N, s): A, B = ab.mundo(N, s), ab.mundo_livre(N, s+1); return lambda p: [nota(v, rg.simular(p, v, L, **kw))[4] for v in (A, B)]
f = alvo(N, 611); F = lambda t: sum(x.mean() for x in f(monta(t)))/2; T = time.time(); r = np.random.default_rng(int(mins*100)+R); saida = []
ini = [[ln(280), ln(560), ln(3000), 1.05, .9, -.7, .1], [ln(280), ln(1000), ln(4000), .8, .5, .3, .5], [ln(350), ln(1100), ln(2600), 1.4, 1.1, -.3, -.3], [ln(280), ln(700), ln(1700), ln(4200), 1., .7, -.8, .2]]
for j, t in enumerate(ini):
    if fo == "kg" and j in (1, 2): continue
    t0 = time.time(); ps = [.3]*(len(t)-4)+[.2, .2, .5, .5]; b = F(t); k = 1.; m = len(ini) if fo != "kg" else 2
    while k > .2 and time.time()-t0 < LIM/m:
        mex = False
        for i in r.permutation(len(t)):
            if fo == "kg" and time.time()-t0 > LIM/m: break
            for sg in (1, -1):
                q = list(t); q[i] += sg*ps[i]*k; n = F(q)
                if n < b-2e-5: t, b, mex = q, n, True; break
        if not mex: k /= 2
    saida.append((b, j, t))
saida.sort(key=lambda a: a[0]); p = monta(saida[0][2]); p["n1"] = int(round(p["n1"])); p["n"] = [int(round(a)) for a in p["n"]]
e = [x for s in (9301, 9401) for x in [alvo(4000, s)(p)]]; es, li = np.r_[e[0][0], e[1][0]], np.r_[e[0][1], e[1][1]]
print(f"{mins} {fo:5s} R{R}: novos: estudo {es.mean():.4f} livre {li.mean():.4f} media {(es.mean()+li.mean())/2:.4f}±{math.hypot(es.std(), li.std())/2/len(es)**.5:.4f} | partidas {' '.join(f'{b:.3f}({j})' for b, j, _ in saida)} | {ab.txt(p)} | {time.time()-T:.0f}s", flush=True)
json.dump(p, open(f"part_{mins:g}_{fo}_R{R}.json", "w"))
