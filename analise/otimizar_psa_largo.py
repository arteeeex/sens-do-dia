"""Concorrente do modo 'achar do zero': SO o PSA (sem varredura), otimizado para a melhor sens em
qualquer lugar de 300 a 2000 eDPI (o otimizador pode abrir a faixa e o passo o quanto quiser).
Uso: python otimizar_psa_largo.py <minutos reais> <desenho de partida> [N]
"""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import achar_do_zero as az  # noqa: E402
import otimizar_livre as ol  # noqa: E402
from concorrentes_rodada import simular_v  # noqa: E402

orc, dur = float(sys.argv[1]), sys.argv[2]
N = int(sys.argv[3]) if len(sys.argv) > 3 else 60000
s = az.sorteio_largo(N, 4242)
p0 = ol.livre_de(az.desenho(dur)); p0["adapt"] = 0; p0["aquec"] = 0
p0["Ws"] = [w * 1.6 for w in p0["Ws"]]; p0["W0"] = p0["Ws"][0]; p0["ks"] = [k * 1.5 for k in p0["ks"]]
p, v = ol.otimizar(p0, s, None, orc)
p, v = ol.otimizar(p, s, None, orc, passes=8, passo_w=0.01, passo_k=0.005, passo_g=0.05)
sv = az.sorteio_largo(300000, 99)
l, mins, e = simular_v(p, sv)
print(f"FINAL PSA largo {orc} min ({mins:.2f}): perda {100*l.mean():.4f}% | erro {100*(math.exp(np.sqrt(np.mean(e**2)))-1):.1f}% | "
      f"dentro de 10% {100*np.mean(np.abs(e)<math.log(1.1)):.1f}% | n {p['n']} | faixas {[round(math.exp(w),3) for w in p['Ws']]} | passos {p['ks']}", flush=True)
json.dump({"desenho": p, "perda": 100 * l.mean()}, open(os.path.join(az.BASE, f"psa_largo_{orc}{os.environ.get('ZERO_SUFIXO', '')}.json"), "w"), indent=1, default=float)
