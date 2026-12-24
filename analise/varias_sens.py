"""So varias sens fixas no teste INTEIRO (sem PSA depois), contra o PSA do modo zero, mesmo tempo real.
Leitura: parabola nas medias (K sens de 300 a 2000 eDPI, em passadas ida e volta).
'aprende': o tempo cai ate 0,38 em ln do comeco ao fim (o que ele fez em 15/12), caindo rapido no comeco.
Uso: python varias_sens.py
"""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8")
import achar_do_zero as az, otimizar_exato as oe, otimizar_real as orl
from concorrentes_rodada import simular_v
N = 100000


def fixas(s, K, m, pas, ec, aprende=0.0, ruido=1.0, sem=5):
    r = np.random.default_rng(sem); xs = np.linspace(-az.L, az.L, K); Y = np.zeros((N, K)); t = 0.0
    seq = [k for q in range(pas) for k in (range(K) if q % 2 == 0 else range(K - 1, -1, -1))]
    tot = len(seq) * (m * az.T_ALVO + 6) / 60
    for k in seq:
        sd = orl.ESC_RUIDO * ruido * s.escala * np.sqrt((.38 * (1 + .01 * t)) ** 2 / m + (.04 + .002 * t) ** 2)
        Y[:, k] += ec * oe.curva(np.full(N, xs[k]), s.x0, s.tipo) + sd * r.standard_normal(N) + aprende * math.exp(-3 * t / tot)
        t += (m * az.T_ALVO + 6) / 60
    Y /= pas
    B = np.linalg.lstsq(np.column_stack([np.ones(K), xs, xs * xs]), Y.T, rcond=None)[0]
    bom = B[2] > 1e-9
    x = np.where(bom, np.clip(-B[1] / (2 * np.where(bom, B[2], 1)), -az.L, az.L), xs[Y.argmin(1)])
    return x, t


def res(s, x, ec):
    e = x - s.x0
    return 100 * (np.exp(ec * (oe.curva(x, s.x0, s.tipo) - s.f0)) - 1).mean(), 100 * (math.exp(np.sqrt((e ** 2).mean())) - 1), 100 * (np.abs(e) < math.log(1.1)).mean()


for arq, orc in (("psa_largo_13.42_cert.json", 13.42), ("psa_largo_27.38_cert.json", 27.38)):
    p = json.load(open(arq))["desenho"]
    print(f"\n== {orc} min ==")
    for nome, mc, ap in (("curvatura calibrada", 1.0, 0.0), ("com aprendizado", 1.0, 0.38), ("curvatura x0,33", 0.33, 0.0), ("curvatura x0,33 + aprendizado", 0.33, 0.38)):
        s = az.sorteio_largo(N, 88); ec = orl.escala_curva(N) * mc
        l, m0, e = simular_v(p, s, escala_curva=ec)     # A x B na mesma rodada (ABBA) cancela o aprendizado quase todo
        a = res(s, e + s.x0, ec); print(f"{nome:30s} PSA do app      perda {a[0]:.3f}% erro {a[1]:4.1f}% dentro de 10% {a[2]:.0f}%")
        op = []
        for K in (4, 5, 6, 7, 9):
            for pas in (2, 4, 6):
                m = int((orc * 60 / (K * pas) - 6) // az.T_ALVO)
                if m < 4: continue
                x, t = fixas(s, K, m, pas, ec, ap); op.append((res(s, x, ec), K, m, pas, t))
        op.sort(key=lambda o: o[0][0])
        for b, K, m, pas, t in op[:2]:
            print(f"{'':30s} {K} sens x{pas} ({m:2d}) perda {b[0]:.3f}% erro {b[1]:4.1f}% dentro de 10% {b[2]:.0f}% ({t:.1f} min)")
