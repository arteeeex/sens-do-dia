"""O bayesiano oraculo (sabe a forma do mundo simulado) nos ataques: mundo diferente do que ele supoe."""
import json, math, os, sys
import numpy as np
os.environ["BAYES_ORACULO"] = "1"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import bayes_zero as bz, achar_do_zero as az, otimizar_exato as oe, otimizar_real as orl  # noqa
import concorrentes_rodada as cr

p = json.load(open("psa_largo_20.4.json"))["desenho"]
N = int(sys.argv[1]) if len(sys.argv) > 1 else 3000


def mundo(sem, tipo=None, lo=az.L, hi=None):
    s = az.sorteio_largo(N, sem)
    s.x0 = np.random.default_rng(sem + 5).uniform(-lo, lo if hi is None else hi, N)
    if tipo is not None:
        s.tipo = tipo(np.arange(N))
    s.f0 = oe.curva(s.x0, s.x0, s.tipo)
    return s


def teste(nome, s, ec_mult=1.0, ruido=1.0):
    ec = orl.escala_curva(N) * ec_mult
    # PSA do app
    l_psa = cr.simular_v(p, s, escala_curva=ec, escala_ruido=ruido * orl.ESC_RUIDO)[0]
    outs = {}
    for i in range(0, N, 1000):
        idx = np.arange(i, min(N, i + 1000))
        o, _ = bz.rodar(p, s, idx, sondas="psa", ec=ec, escala_ruido=ruido * orl.ESC_RUIDO)
        for k, v in o.items():
            outs.setdefault(k, []).append(v)
    for k in ("psa", "nivel"):
        xh = np.concatenate(outs[k])
        l = np.exp(ec * (oe.curva(xh, s.x0, s.tipo) - s.f0)) - 1
        d = l - l_psa
        print(f"{nome:34s} leitura {k:5s} perda {100*l.mean():.4f}% | x PSA {100*d.mean():+.4f} +- {100*d.std()/math.sqrt(N):.4f}", flush=True)


teste("modelo", mundo(31))
teste("curvas novas (reta, ingreme)", mundo(32, tipo=lambda i: 3 + i % 2))
teste("so curva reta longe", mundo(33, tipo=lambda i: np.full(len(i), 3)))
teste("curva x0,5 da suposta", mundo(34), ec_mult=0.5)
teste("curva x1,5 da suposta", mundo(35), ec_mult=1.5)
teste("ruido x2", mundo(36), ruido=2.0)
teste("fora da faixa (200-3000)", mundo(37, lo=math.log(775 / 200), hi=math.log(3000 / 775)))
