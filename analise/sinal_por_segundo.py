"""Quanto cada nota enxerga uma mudanca de 1% no tempo, por segundo de jogo, nos alvos reais dele.
Modelo: ln t latente = situacao exata + bloco + normal (censurado no limite). Uso: python sinal_por_segundo.py <json...>"""
import json, math, sys
import numpy as np
sys.stdout.reconfigure(encoding="utf-8")
L = []
for i, a in enumerate(sys.argv[1:]):
    s = json.load(open(a, encoding="utf-8"))["sessao"]
    for ib, b in enumerate(q for q in s["blocos"] if q.get("feito")):
        for d in b["duelos"]:
            if d["slot"] >= 0 and not d.get("invalido") and d.get("t") is not None: L.append((i*100+ib, s["deck"][d["slot"]]["sit"], min(2.5, max(.05, d["t"])), bool(d.get("timeout")) or d["t"] >= 2.5))
bl, st, t, ce = map(np.array, zip(*L)); y = np.log(t); n = len(y); print(f"{n} alvos, {ce.mean():.0%} no limite, tempo medio {t.mean():.2f} s")
def D(k): u = {c: j for j, c in enumerate(dict.fromkeys(k))}; M = np.zeros((n, len(u))); M[range(n), [u[c] for c in k]] = 1; return M
A = np.hstack([D(bl), D(st)]); Q = np.linalg.svd(A, full_matrices=False); r = np.linalg.matrix_rank(A); Q = Q[0][:, :r]
P = lambda v: Q@(Q.T@v); Phi = lambda x: .5*(1+np.vectorize(math.erf)(x/math.sqrt(2))); phi = lambda x: np.exp(-x*x/2)/math.sqrt(2*math.pi)
# EM do Tobit (encolhe um pouco os efeitos p/ situacao sempre no limite nao fugir)
lam = 1.0; AA = np.linalg.inv(A.T@A+lam*.3*np.eye(A.shape[1]))@A.T; mu0 = y.mean(); m = P(y); s = .6
for _ in range(400):
    k = (y-m)/s; h = phi(k)/np.maximum(1-Phi(k), 1e-9); E = np.where(ce, m+s*h, y); V = np.where(ce, s*s*(1+k*h-h*h), 0); mu0 = E.mean(); m = mu0+A@(AA@(E-mu0)); s = math.sqrt((((E-m)**2).sum()+V.sum())/(n-r*.8))
print(f"ruido latente por alvo {s:.3f} (parametros {r})")
r_ = np.random.default_rng(3); I = r_.integers(0, n, 60000); Mu = m[I]; Z = r_.standard_normal(60000)*s
def snr(g, cap, esp=.45, d=.05):
    f = lambda sh: g(np.minimum(np.exp(Mu+sh+Z), cap)); a, b = f(-d), f(d)
    # sinal: mudanca media; ruido: dentro da situacao (mesmo Mu) por reamostragem
    Z2 = r_.standard_normal((60000, 1))[:, 0]*s; c = g(np.minimum(np.exp(Mu+Z2), cap)); var = ((f(0)-c)**2).mean()/2; seg = np.minimum(np.exp(Mu+Z), cap).mean()+esp
    return (b-a).mean()/(2*d)/math.sqrt(var), seg
def tobit(cap, esp=.45):
    k = (math.log(cap)-Mu)/s; F = Phi(k); h = phi(k); I_ = (F-k*h+h*h/np.maximum(1-F, 1e-9)).mean()/s**2; return math.sqrt(I_), np.minimum(np.exp(Mu+Z), cap).mean()+esp
base = snr(np.log, 2.5); ref = base[0]**2/base[1]
for nome, g in (("ln(t) (atual)", np.log), ("t", lambda v: v), ("raiz(t)", np.sqrt), ("1/t", lambda v: 1/v), ("1/raiz(t)", lambda v: v**-.5)):
    a = snr(g, 2.5); print(f"  {nome:16s} limite 2,5: informacao por segundo x{a[0]**2/a[1]/ref:.3f}")
for cap in (1.25, 1.5, 1.75, 2, 2.25, 2.5, 3, 3.5, 4):
    a, b, c = snr(np.log, cap), tobit(cap), snr(np.sqrt, cap); print(f"  limite {cap:4.2f}: ln x{a[0]**2/a[1]/ref:.3f} | raiz x{c[0]**2/c[1]/ref:.3f} | censurado x{b[0]**2/b[1]/ref:.3f} | {a[1]:.2f} s por alvo")
for esp in (.45, .3, .2, .1): a = tobit(2.5, esp); print(f"  espera entre alvos {esp:.2f} s: censurado x{a[0]**2/a[1]/ref:.3f}")
