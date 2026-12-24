"""Populacao de curvas ln(tempo) x ln(sens) ajustada nos 13 jogadores (maxima verossimilhanca, modelo misto).
z = ln(eDPI/1039). curva_i(z) = soma_k beta_ik z^k + GP; beta_ik ~ N(mu_k, s_k^2); ruido de sessao sigma.
Compara modelos por AIC. Uso: python populacao.py"""
import json, sys
import numpy as np
from scipy.optimize import minimize
sys.stdout.reconfigure(encoding="utf-8")
J = [j for j in json.load(open("nvidia_curvas.json")) if not j["media"]]
D = [(np.log(np.array(j["edpi"])/1039), np.log(j["t"])) for j in J]
def nll(p, gra, gm, gp, dados=D, det=False):
    """gra: grau da media; graus aleatorios gm; gp: usa GP extra"""
    s = np.exp(p[:len(gm)]); sig = np.exp(p[len(gm)]); A = 0; b = 0; tot = 0; Ks = []
    for x, y in dados:
        K = sig**2*np.eye(len(x)) + 1.0*np.ones((len(x),)*2)
        for k, sk in zip(gm, s): K = K + sk**2*np.outer(x**k, x**k)
        if gp: K = K + np.exp(2*p[-2])*np.exp(-.5*((x[:, None]-x)/np.exp(p[-1]))**2)
        L = np.linalg.cholesky(K); X = np.linalg.solve(L, np.vander(x, gra+1, increasing=True)); v = np.linalg.solve(L, y)
        A = A+X.T@X; b = b+X.T@v; tot += .5*v@v+np.log(np.diag(L)).sum()+.5*len(x)*np.log(2*np.pi)
    be = np.linalg.solve(A, b); r = tot-.5*b@be
    return (r, be, np.sqrt(np.diag(np.linalg.inv(A))), s, sig) if det else r
if __name__ == "__main__":
    for gra, gm, gp in ((2, (1,), 0), (2, (1, 2), 0), (3, (1, 2), 0), (3, (1, 2, 3), 0), (4, (1, 2), 0), (4, (1, 2, 3), 0), (2, (1, 2), 1), (3, (1, 2), 1)):
        p0 = np.log([.05, .02, .01][:len(gm)]+[.05]+([.03, .7] if gp else [])); best = None
        for d in (0, .7, -.7):
            r = minimize(nll, p0+d*np.r_[np.ones(len(gm)), np.zeros(len(p0)-len(gm))], args=(gra, gm, gp), method="Nelder-Mead", options=dict(maxiter=1500, xatol=1e-3, fatol=1e-4))
            if best is None or r.fun < best.fun: best = r
        v, be, se, s, sig = nll(best.x, gra, gm, gp, det=True); k = len(best.x)+gra+1
        print(f"media grau {gra} aleat {gm} gp {gp}: AIC {2*v+2*k:7.1f} | media", " ".join(f"{a:+.4f}({b:.4f})" for a, b in zip(be[1:], se[1:])), "| dp", s.round(4), f"ruido {sig:.4f}", "gp" if gp else "", np.exp(best.x[-2:]).round(3) if gp else "")
