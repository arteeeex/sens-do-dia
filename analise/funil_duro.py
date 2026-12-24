"""O 'funil' que ele pediu (15/12/2026): cada rodada compara uma sens baixa com uma alta, o centro vai
INTEIRO para o lado que ganhou (sem olhar por quanto ganhou) e a faixa encolhe. Mesmo tempo, mesmos
alvos por rodada e mesmos dias do modo zero (300 a 2000 eDPI, calibrado pelo teste real). Para dar a
melhor chance ao funil, testa uma grade de faixa inicial, encolhimento e passo e pega o melhor.
Uso: python funil_duro.py <psa_largo_X_cert.json>
"""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import achar_do_zero as az  # noqa: E402
from concorrentes_rodada import simular_v  # noqa: E402

p = json.load(open(sys.argv[1], encoding="utf-8"))["desenho"]
R = len(p["n"])
s = az.sorteio_largo(40000, 2024)
er = lambda e: 100 * (math.exp(np.sqrt(np.mean(e ** 2))) - 1)
l0, m0, e0 = simular_v(p, s)
print(f"PSA do app ({m0:.1f} min): perda {100*l0.mean():.4f}% | erro {er(e0):.1f}%", flush=True)
melhor = None
for W0 in (math.log(6.3), math.log(4), math.log(3)):
    for rho in (0.5, 0.6, 0.7, 0.8, 0.9):
        for k in (0.25, 0.35, 0.5):
            q = dict(p); q["gam"] = 1e-9; q["Ws"] = [W0 * rho ** r for r in range(R)]; q["W0"] = W0; q["ks"] = [k] * R
            l, m, e = simular_v(q, s)
            if melhor is None or l.mean() < melhor[0]:
                melhor = (l.mean(), W0, rho, k, q)
_, W0, rho, k, q = melhor
sv = az.sorteio_largo(300000, 31)
l0, _, e0 = simular_v(p, sv); l1, m1, e1 = simular_v(q, sv)
print(f"melhor funil: 1a rodada x{math.exp(W0):.1f}, faixa x{rho} por rodada, centro anda {k} da faixa para quem ganhou")
print(f"300 mil dias novos: PSA {100*l0.mean():.4f}% (erro {er(e0):.1f}%, dentro de 10% {100*np.mean(np.abs(e0)<math.log(1.1)):.1f}%) | "
      f"funil {100*l1.mean():.4f}% (erro {er(e1):.1f}%, dentro de 10% {100*np.mean(np.abs(e1)<math.log(1.1)):.1f}%)")
