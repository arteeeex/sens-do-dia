"""Que valor dar ao alvo que esgota os 2,5 s (hoje: 2,5)? Sinal/ruido (ao quadrado = informacao) por valor.
teoria: alvos do modelo ajustado nos dados reais; dados: F da sens e da repeticao, alvo como efeito fixo por rodada."""
import json, sys, math, numpy as np
from collections import defaultdict
sys.stdout.reconfigure(encoding="utf-8"); T = json.load(open(sys.argv[1])); G = defaultdict(list); r_ = np.random.default_rng(3)
for q in T: G[q["dia"], q["rod"], q["slot"]].append(q)
L = []
for i, k in enumerate(G):
    for j, q in enumerate(sorted(G[k], key=lambda q: q["pos"])): L.append((i, math.log(j+1), math.log(q["s0"]/1039)+q["x"], q["t"], q["to"], q["dia"]))
g, vz, z, t, to, dia = np.array(L).T; g = g.astype(int); n = np.bincount(g); to = to > 0
def dentro(X): return X-(np.stack([np.bincount(g, X[:, j]) for j in range(X.shape[1])], 1)/n[:, None])[g]
XS, XV = dentro(np.c_[z, z*z]), dentro(vz[:, None])
def rss(X, y): b = np.linalg.lstsq(X, y, rcond=None)[0]; return ((y-X@b)**2).sum(), b
# teoria: latente ln t = alvo + ruido, com medias por alvo como as reais (desvio .55 entre alvos, ruido .745, media que esgota 31%)
M = r_.normal(0, .55, 400000); Z, Z2 = r_.standard_normal((2, 400000))*.745; mu = math.log(2.5)-.496*math.hypot(.55, .745)
def teo(c, forca=.05):
    f = lambda sh, z_: np.where(M+mu+sh+z_ > math.log(2.5), c, np.clip(M+mu+sh+z_, math.log(.05), None)); return ((f(forca, Z)-f(-forca, Z)).mean()/(2*forca))**2/((f(0, Z)-f(0, Z2)).var()/2)
b0 = teo(math.log(2.5))
for v in (2.5, 2.75, 3, 3.5, 4, 5, 6, 8):
    y = np.where(to, math.log(v), np.log(t)); Y = dentro(y[:, None])[:, 0]; a, b = rss(np.c_[XS, XV], Y); s = rss(XV, Y)[0]; w = rss(XS, Y)[0]; gl = len(y)-len(n)-3
    print(f"esgotado = {v:4.2f} s | teoria x{teo(math.log(v))/b0:.3f} | dados: sens qui2 {(s-a)/(a/gl):5.2f}, repeticao {(w-a)/(a/gl):5.2f} | z2 {b[1]:.3f} fundo {1039*math.exp(-b[0]/2/b[1]):.0f} | ruido por alvo {math.sqrt(a/gl):.3f}")
