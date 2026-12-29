"""Alvo que esgota o tempo: contar como 2,5 s (hoje) ou como 'passou de 2,5' (censurado)? Verossimilhanca com alvo aleatorio,
nos alvos reais. Sinal = quanto a conta enxerga (sens: z, z2 por dia; repeticao: ln da vez). Uso: python esgotou.py <alvos.json>"""
import json, sys, math, numpy as np
from collections import defaultdict
from scipy.optimize import minimize
from scipy.stats import norm
sys.stdout.reconfigure(encoding="utf-8"); T = json.load(open(sys.argv[1])); G = defaultdict(list)
for q in T: G[q["dia"], q["rod"], q["slot"]].append(q)
g = {}; 
for k in G:
    for i, q in enumerate(sorted(G[k], key=lambda q: q["pos"])): q["vez"] = math.log(i+1); q["g"] = g.setdefault(k, len(g))
gi = np.array([q["g"] for q in T]); t = np.array([q["t"] for q in T]); z = np.array([math.log(q["s0"]/1039)+q["x"] for q in T]); dia = np.array([q["dia"] for q in T]); e = np.array([q["e"] for q in T]); vz = np.array([q["vez"] for q in T])
Xb = np.c_[np.eye(dia.max()+1)[dia], np.stack([(e == c)*1. for c in sorted(set(e))[1:]], 1)]; Xs = np.c_[z, z*z]; Q, W = np.polynomial.hermite_e.hermegauss(15); W = W/W.sum()
def ll(X, cap, cens):
    y = np.log(np.minimum(t, cap)); c = (t >= cap-1e-9) & cens; d = X.shape[1]
    def f(p):
        b, sa, s = p[:d], math.exp(p[d]), math.exp(p[d+1]); r = (y-X@b)[:, None]-sa*Q
        L = np.where(c[:, None], norm.logsf(r/s), norm.logpdf(r/s)-math.log(s)); M = np.zeros((len(g), 15)); np.add.at(M, gi, L); m = M.max(1, keepdims=True)
        P = np.exp(M-m)*W; N = P.sum(1); pg = (P/N[:, None])[gi]; u = r/s; h = np.where(c[:, None], np.exp(norm.logpdf(u)-norm.logsf(u)), u)
        gr = np.r_[-(X.T@(pg*h/s).sum(1)), -(pg*h/s*sa*Q).sum(), -(pg*np.where(c[:, None], h*u, u*u-1)).sum()]
        return -(np.log(N)+m[:, 0]).sum(), gr
    p0 = np.r_[np.linalg.lstsq(X, y, rcond=None)[0], -.7, -.6]; o = minimize(f, p0, jac=True, method="BFGS"); return o
for cap in (2.5, 2.0, 1.5):
    for cens in (False, True):
        a = ll(np.c_[Xb, Xs, vz], cap, cens); s = ll(np.c_[Xb, vz], cap, cens); v = ll(np.c_[Xb, Xs], cap, cens); d = Xb.shape[1]
        print(f"limite {cap} {'censurado' if cens else 'como hoje':10s} sens: LR {2*(s.fun-a.fun):5.2f} (z {a.x[d]:+.3f}, z2 {a.x[d+1]:+.3f}, fundo {1039*math.exp(-a.x[d]/2/a.x[d+1]):.0f}) | repeticao: LR {2*(v.fun-a.fun):5.2f} ({a.x[d+2]:+.3f}) | ruido {math.exp(a.x[-1]):.3f}", flush=True)
