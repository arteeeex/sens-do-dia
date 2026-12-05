"""O tempo esgotado tratado como censura (Tobit, todos os alvos juntos) ganha da media de ln t
limitada mesmo se o modelo estiver errado? Mesmo jogo do limite_censura.py, em 3 mundos:
  certo    : a sens so desloca o ln t latente (o que o Tobit supoe);
  erro_fixo: a chance de esgotar NAO muda com a sens (esgota por errar tiro), so os kills mudam;
  cauda    : ruido com cauda pesada (t de Student, 4 gl) em vez de normal.
Compara com a media SEM peso (o Tobit junto nao tem peso de situacao) e com a media com peso (app).
Uso: python censura_robusta.py
"""
import math, sys
import numpy as np
from math import erfc
sys.path.insert(0, __file__.rsplit("\\", 1)[0].rsplit("/", 1)[0])
import limite_censura as lc
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
LN = math.log(2.5)


def bloco(r, delta, mundo, n_bloco=15):
    tot = sum(v[0] for v in lc.SIT.values())
    ys, mus, ws = [], [], []
    for e, (q, c, w) in lc.SIT.items():
        n = max(1, round(n_bloco * q / tot))
        if mundo == "cauda":
            z = r.standard_t(4, n) / math.sqrt(2)
        else:
            z = r.standard_normal(n)
        if mundo == "erro_fixo":
            esg = r.random(n) < c                    # esgota com a mesma chance em qualquer sens
            lat = np.where(esg, LN + 1, np.minimum(lc.MU[e] + delta + lc.SIG * z, LN - 1e-6))
        else:
            lat = lc.MU[e] + delta + lc.SIG * z
        ys += list(np.minimum(lat, LN)); mus += [lc.MU[e]] * n; ws += [w / n] * n
    return np.array(ys), np.array(mus), np.array(ws)


def tobit(y, mu):
    c = y >= LN - 1e-12; m = 0.0; S = lc.SIG
    for _ in range(30):
        z = (LN - mu - m) / S
        pdf = np.exp(-z * z / 2) / math.sqrt(2 * math.pi)
        sf = np.clip(0.5 * np.vectorize(erfc)(z / math.sqrt(2)), 1e-12, None); lam = pdf / sf
        g = (y - mu - m)[~c].sum() / S ** 2 + lam[c].sum() / S
        h = -(~c).sum() / S ** 2 - (lam * (lam - z))[c].sum() / S ** 2
        m -= g / h
    return m


def info(mundo, R=3000):
    out = {}
    for nome in ("peso", "sem_peso", "tobit"):
        v = []
        for delta in (-0.05, 0.05):
            r = np.random.default_rng(5)
            a = np.empty(R)
            for i in range(R):
                y, mu, w = bloco(r, delta, mundo)
                a[i] = (w * y).sum() / w.sum() if nome == "peso" else (y.mean() if nome == "sem_peso" else tobit(y, mu))
            v.append(a)
        out[nome] = ((v[1].mean() - v[0].mean()) / 0.1) ** 2 / (0.5 * (v[0].var() + v[1].var()))
    return out


if __name__ == "__main__":
    for mundo in ("certo", "erro_fixo", "cauda"):
        o = info(mundo)
        print(f"{mundo:10s} informacao relativa ao app (media com peso): sem peso {o['sem_peso']/o['peso']:.3f} | Tobit junto {o['tobit']/o['peso']:.3f}")
