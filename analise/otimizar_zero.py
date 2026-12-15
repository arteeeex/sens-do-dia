"""Modo 'achar do zero': varredura (K sens na faixa 300-2000 eDPI, m alvos cada, 1 ou 2 passadas) +
PSA que afina em volta da melhor. Com a varredura fixa, otimiza o PSA (alvos, faixa e passo de cada
rodada, gama, GL0, numero de rodadas) para o que sobra de erro depois dela, sem passar do tempo total.
Mesma maquina do otimizar_livre.py, calibrada pelo teste real (otimizar_real.py).
Uso: python otimizar_zero.py <minutos reais> <K> <m> <passadas> <desenho de partida: 8|11.8|...> [N]
"""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import achar_do_zero as az  # noqa: E402  (importa o otimizar_real: simulacao calibrada)
import otimizar_livre as ol  # noqa: E402
from concorrentes_rodada import simular_v  # noqa: E402


def avaliar(p, s, K, m, pas):
    x_est, min1 = az.varredura(s, K, m, pas)
    q = dict(p); q["aquec"] = int(round(min1 * 60 / az.T_ALVO))
    return simular_v(q, az.sorteio_copia(s, s.x0 - x_est))


def main():
    orc, K, m, pas, dur = float(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    N = int(sys.argv[6]) if len(sys.argv) > 6 else 60000
    s = az.sorteio_largo(N, 4242)
    x_est, min1 = az.varredura(s, K, m, pas)
    s2 = az.sorteio_copia(s, s.x0 - x_est)
    p0 = ol.livre_de(az.desenho(dur)); p0["adapt"] = 0
    p0["aquec"] = int(round(min1 * 60 / az.T_ALVO))
    print(f"varredura K{K} m{m} x{pas}: {min1:.2f} min | partida PSA {dur}: perda {100*simular_v(p0, s2)[0].mean():.4f}%", flush=True)
    p, v = ol.otimizar(p0, s2, None, orc)
    p, v = ol.otimizar(p, s2, None, orc, passes=8, passo_w=0.01, passo_k=0.005, passo_g=0.05)
    # conferencia em 300 mil dias novos, faixa larga
    sv = az.sorteio_largo(300000, 99)
    l, mins, e = avaliar(p, sv, K, m, pas)
    la, ma, ea = simular_v(az.desenho("11.8"), sv)
    erro = lambda e: 100 * (math.exp(np.sqrt(np.mean(e ** 2))) - 1)
    dentro = lambda e: 100 * np.mean(np.abs(e) < math.log(1.10))
    res = {"varredura": {"K": K, "m": m, "passadas": pas, "lo": az.LO, "hi": az.HI}, "desenho": p, "minutos": mins,
           "perda": 100 * l.mean(), "erro_sens": erro(e), "dentro10": dentro(e),
           "app_11.8": {"perda": 100 * la.mean(), "erro_sens": erro(ea), "dentro10": dentro(ea), "minutos": ma}}
    print(f"FINAL {orc} min K{K} m{m} x{pas} ({mins:.2f} min): perda {res['perda']:.4f}% | erro {res['erro_sens']:.1f}% | "
          f"dentro de 10% {res['dentro10']:.1f}% | app 12 no mesmo mundo: {res['app_11.8']['perda']:.4f}% | n {p['n']}", flush=True)
    json.dump(res, open(os.path.join(az.BASE, f"zero_{orc}_K{K}_m{m}_x{pas}.json"), "w", encoding="utf-8"), indent=1, default=float)


if __name__ == "__main__":
    main()
