"""Achar a sens do ZERO (pedido dele, 13/12/2026): a pessoa nao sabe a sens dela. A melhor sens de
cada dia simulado fica em qualquer lugar de 300 a 2000 eDPI (log-uniforme), nao perto da que ela
digita. O teste comeca no meio da faixa (raiz de 300 x 2000 = 775 eDPI).
Calibrado pelo teste real (otimizar_real.py): 2,015 s por alvo, ruido x1,308, curvatura incerta.

Modelos:
  psa      : o PSA do app (desenho de uma duracao) comecando no meio da faixa
  varredura: K sens espalhadas na faixa (log), m alvos em cada, em 2 passadas (ida e volta, para
             o aprendizado/cansaco nao favorecer nenhuma); a melhor sai de uma parabola ponderada
             nos K pontos (se nao der parabola com fundo, a melhor media); depois o PSA de uma
             duracao menor afina em volta dela.
Uso: python achar_do_zero.py
"""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import otimizar_exato as oe  # noqa: E402
import otimizar_real as orl  # noqa: E402
from concorrentes_rodada import simular_v  # noqa: E402  (ja calibrado pelo otimizar_real)

BASE = os.path.dirname(os.path.abspath(__file__))
LO, HI = float(os.environ.get("ZERO_LO", "300")), float(os.environ.get("ZERO_HI", "2000"))
L = math.log(HI / LO) / 2                     # meia largura em ln (0,949)
T_ALVO = orl.T_DUELO
PAUSA = 6.0


def sorteio_largo(N, semente):
    s = oe.Sorteio(N, semente, max_blocos=64, ruido_incerto=True)
    s.x0 = np.random.default_rng(semente + 1).uniform(-L, L, N)
    s.f0 = oe.curva(s.x0, s.x0, s.tipo)
    return s


def desenho(dur):
    return json.load(open(os.path.join(BASE, f"otimo_livre_{dur}_semcusto_adapt0.json"), encoding="utf-8"))["desenho"]


def ordem_varredura(K, passadas, ordem="ida_volta"):
    ida = list(range(K))
    if ordem == "meio":            # do meio para as pontas, alternando lados
        c = K // 2; ida = [c]
        for d in range(1, K):
            for j in (c - d, c + d):
                if 0 <= j < K and j not in ida: ida.append(j)
    return ida + ida[::-1] if passadas == 2 else ida


def varredura(s, K, m, passadas, semente=7, adapta=None, ordem="ida_volta"):
    """devolve x estimado e os minutos gastos. ruido do bloco = mesmo modelo do simular_v (cansaco
    incluso); com adapta (sortear_adapt), soma o custo de trocar de sens e o aquecimento, igual ao simular_v."""
    from concorrentes_rodada import media_geom
    N = len(s.x0)
    r = np.random.default_rng(semente)
    xs = np.linspace(-L, L, K)
    esc = orl.ESC_RUIDO * s.escala
    ec = orl.escala_curva(N)
    soma = np.zeros((N, K)); minuto = 0.0
    x_ant = 0.0; n_jog = 0
    if adapta is not None:
        q_tr = np.exp(-1 / adapta["tr_k"]); q_aq = np.exp(-1 / adapta["aq_tau"])
    seq = ordem_varredura(K, passadas, ordem)
    for k in seq:
        sdd = 0.38 * (1 + 0.10 * minuto / 10); sdb = 0.04 + 0.02 * minuto / 10
        sd = esc * np.sqrt(sdd ** 2 / m + sdb ** 2)
        y = ec * oe.curva(np.full(N, xs[k]), s.x0, s.tipo) + sd * r.standard_normal(N)
        if adapta is not None:
            y = y + (adapta["tr_amp"] * abs(xs[k] - x_ant) / oe.LN3 * media_geom(q_tr, 0, m)
                     + adapta["aq_amp"] * media_geom(q_aq, n_jog, m))
        soma[:, k] += y
        x_ant = xs[k]; n_jog += m
        minuto += (m * T_ALVO + PAUSA) / 60
    y = soma / passadas
    # parabola em x (minimos quadrados, pesos iguais)
    X = np.column_stack([np.ones(K), xs, xs ** 2])
    B = np.linalg.lstsq(X, y.T, rcond=None)[0]          # 3 x N
    a2, a1 = B[2], B[1]
    xp = np.where(a2 > 1e-9, -a1 / (2 * np.maximum(a2, 1e-9)), np.nan)
    melhor = xs[np.argmin(y, axis=1)]
    x_est = np.where(np.isfinite(xp), np.clip(xp, -L, L), melhor)
    return x_est, minuto


def com_varredura(p_fino, s, K, m, passadas):
    x_est, min1 = varredura(s, K, m, passadas)
    s2 = sorteio_copia(s, s.x0 - x_est)
    p = dict(p_fino); p["aquec"] = int(round(min1 * 60 / T_ALVO))      # o cansaco continua de onde parou
    perda, minutos, err = simular_v(p, s2)
    return perda, minutos, err


class sorteio_copia:
    def __init__(self, s, x0):
        self.x0 = x0; self.tipo = s.tipo; self.Z = s.Z; self.escala = s.escala
        self.f0 = oe.curva(x0, x0, s.tipo)


def resumo(nome, perda, minutos, err):
    e = 100 * (np.exp(np.sqrt(np.mean(err ** 2))) - 1)
    dentro = 100 * np.mean(np.abs(err) < math.log(1.10))
    print(f"{nome:42s} {minutos:6.2f} min | perda {100 * perda.mean():.4f}% | erro de sens {e:5.1f}% | dentro de 10%: {dentro:5.1f}%", flush=True)
    return 100 * perda.mean()


if __name__ == "__main__":
    N = 100000
    s = sorteio_largo(N, 99)
    print(f"melhor sens em qualquer lugar de {LO:.0f} a {HI:.0f} eDPI; comeca em {math.sqrt(LO*HI):.0f}\n")
    for dur in ("8", "11.8", "16", "20", "35"):
        resumo(f"PSA do app ({dur})", *simular_v(desenho(dur), s))
    print()
    for fino in ("8", "11.8"):
        for K in (4, 5, 6, 7, 9):
            for m in (8, 12, 16):
                for pas in (1, 2):
                    resumo(f"varredura K{K} m{m} x{pas} + PSA {fino}", *com_varredura(desenho(fino), s, K, m, pas))
