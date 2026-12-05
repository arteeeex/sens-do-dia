"""Tempo esgotado (30,6% no 1o teste real): vale mudar o limite de 2,5 s ou tratar o esgotado como
censura (Tobit) em vez de contar 2,5 s? Modelo: ln t latente ~ N(mu_situacao + delta, sigma) por alvo,
com mu de cada situacao acertado para dar a taxa de esgotado medida (sessao 03/12) e sigma 0,606
(Tobit com situacao fixa, sessao_real). Mede a informacao sobre delta (sens) por MINUTO de teste:
(d nota / d delta)^2 / var(nota) / minutos por alvo. Nota do bloco = media ponderada (pesos das demos).
Uso: python limite_censura.py
"""
import math, sys
import numpy as np
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
SIG = 0.606
# situacao: (alvos no deck de 340, taxa de esgotado em 2,5 s, peso das demos)
SIT = {"fino": (80, .40, 24.9), "curto": (96, .38, 26.8), "rapido": (48, .38, 14.3),
       "medio": (48, .29, 12.0), "flick": (56, .07, 17.8), "virada": (12, .005, 4.2)}
from statistics import NormalDist
N01 = NormalDist()
MU = {e: math.log(2.5) - SIG * N01.inv_cdf(1 - c) for e, (_, c, _) in SIT.items()}
ESPERA = 0.45

def tobit_media(y, L, sig):
    """media latente com sigma conhecido e censura a direita em L (Newton na verossimilhanca)."""
    c = y >= L - 1e-12
    m = y.mean()
    for _ in range(25):
        z = (L - m) / sig
        pdf = np.exp(-z * z / 2) / math.sqrt(2 * math.pi)
        sf = np.clip(0.5 * np.vectorize(math.erfc)(z / math.sqrt(2)), 1e-12, None)
        lam = pdf / sf
        g = ((y[~c] - m).sum() / sig ** 2) + c.sum() * lam / sig
        h = -(~c).sum() / sig ** 2 - c.sum() * (lam * (lam - z)) / sig ** 2
        m2 = m - g / h
        if abs(m2 - m) < 1e-9: m = m2; break
        m = m2
    return m

def simula(L, metodo, delta, R=4000, n_bloco=15, semente=1):
    r = np.random.default_rng(semente)
    tot = sum(v[0] for v in SIT.values())
    notas = np.empty(R); minutos = 0.0
    for i in range(R):
        s = sw = 0.0
        for e, (q, _, w) in SIT.items():
            n = max(1, round(n_bloco * q / tot))
            lat = MU[e] + delta + SIG * r.standard_normal(n)
            y = np.minimum(lat, math.log(L))
            minutos += (np.exp(y).sum() + n * ESPERA) / 60
            nota = y.mean() if metodo == "media" else tobit_media(y, math.log(L), SIG)
            s += w * nota; sw += w
        notas[i] = s / sw
    return notas, minutos / R

if __name__ == "__main__":
    print("limite  metodo  esgotado  min/bloco  info por minuto (relativa ao app de hoje)")
    base = None
    for L in (2.5, 3.0, 3.5, 4.0, 5.0):
        for met in ("media", "tobit"):
            a, ma = simula(L, met, -0.05, semente=3)
            b, mb = simula(L, met, +0.05, semente=3)       # mesmos sorteios: derivada limpa
            inc = (b.mean() - a.mean()) / 0.10
            var = 0.5 * (a.var() + b.var())
            info = inc * inc / var / (0.5 * (ma + mb))
            base = base or info
            esg = np.mean([1 - N01.cdf((math.log(L) - MU[e]) / SIG) for e in SIT])
            print(f"{L:4.1f} s  {met:6s}  {100*esg:5.1f}%   {0.5*(ma+mb):.3f}     {info/base:.3f}")
