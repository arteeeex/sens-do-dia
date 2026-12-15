"""Ataques no modo 'achar do zero' (varredura + PSA, zero_<orc>_K<K>_m<m>_x<p>.json) contra o PSA do
app comecando no meio da faixa, nos mesmos dias. '*' = |t| > 3. Negativo = o modo novo erra menos.
Uso: python robustez_zero.py <arquivo zero_*.json ou psa_largo_*.json> [desenho do app para comparar, padrao 11.8]
"""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import achar_do_zero as az  # noqa: E402
import otimizar_exato as oe  # noqa: E402
import otimizar_real as orl  # noqa: E402
from concorrentes_rodada import simular_v, sortear_adapt  # noqa: E402

arq = sys.argv[1]
z = json.load(open(arq, encoding="utf-8"))
p, V = z["desenho"], z.get("varredura")     # sem varredura: PSA largo sozinho (otimizar_psa_largo.py)
app = az.desenho(sys.argv[2] if len(sys.argv) > 2 else "11.8")
N = 100000


def novo(s, ad=None, **kw):
    if V is None:
        return simular_v(p, s, adapta=ad, **kw)
    x_est, m1 = az.varredura(s, V["K"], V["m"], V["passadas"], adapta=ad)
    q = dict(p); q["aquec"] = int(round(m1 * 60 / az.T_ALVO))
    return simular_v(q, az.sorteio_copia(s, s.x0 - x_est), adapta=ad, **kw)


def cenario(nome, s, ad=None, **kw):
    a = simular_v(app, s, adapta=ad, **kw); b = novo(s, ad, **kw)
    d = b[0] - a[0]; t = d.mean() / (d.std() / math.sqrt(len(d)))
    er = lambda e: 100 * (math.exp(np.sqrt(np.mean(e ** 2))) - 1)
    print(f"{nome:38s} novo {100*b[0].mean():.4f}% (erro {er(b[2]):4.1f}%) | app {100*a[0].mean():.4f}% (erro {er(a[2]):4.1f}%) | dif {100*d.mean():+.4f}{'*' if abs(t) > 3 else ''}", flush=True)
    return d.mean(), t


def largo(semente, lo=az.L, hi=None, tipo=None):
    s = az.sorteio_largo(N, semente)
    s.x0 = np.random.default_rng(semente + 5).uniform(-lo, lo if hi is None else hi, N)
    if tipo is not None:
        s.tipo = tipo(np.arange(N))
    s.f0 = oe.curva(s.x0, s.x0, s.tipo)
    return s


res = []
res.append(cenario("dias novos (300 a 2000 eDPI)", largo(11)))
res.append(cenario("com custo de troca e aquecimento", largo(12), ad=sortear_adapt(N, semente=501)))
res.append(cenario("sem cansaco", largo(13), cansaco=False))
res.append(cenario("ruido x0,5", largo(14), escala_ruido=0.5 * orl.ESC_RUIDO))
res.append(cenario("ruido x2", largo(15), escala_ruido=2 * orl.ESC_RUIDO))
res.append(cenario("curva x1 (a suposta antes)", largo(16), escala_curva=1.0))
res.append(cenario("curva x3", largo(17), escala_curva=3.0))
res.append(cenario("curvas novas (reta longe, ingreme)", largo(18, tipo=lambda i: 3 + i % 2)))
res.append(cenario("melhor sens fora da faixa (200 a 3000)", largo(19, lo=math.log(775 / 200), hi=math.log(3000 / 775))))
res.append(cenario("melhor sens perto do meio (+-40%)", largo(20, lo=math.log(1.4))))
res.append(cenario("suposicao antiga (1,05 s, ruido x1, curva x1)", largo(21), t_duelo=1.05, escala_ruido=1.0, escala_curva=1.0))
print(f"\npior em {sum(1 for m, t in res if m > 0 and t > 3)} de {len(res)}")
