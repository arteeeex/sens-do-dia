"""Concorrente BAYESIANO do modo 'achar do zero' (oitava revisao, 15/12/2026).

Mesmo jogo do app (mesmas rodadas, mesmos alvos por bloco, A B B A / B A A B, mesmo tempo real),
mesmos dias simulados (melhor sens de 300 a 2000 eDPI, calibrado pelo teste real). Muda:
  sondas : 'psa'   = as do PSA do app (centro anda w*k*faixa);
           'bayes' = centro na sens de menor prejuizo esperado segundo o grid, meia faixa por
                     cronograma (fator x a meia faixa do app em cada rodada) ou c x desvio da chance.
  leitura: 'psa'   = o centro final do PSA;
           'dif'   = grid bayesiano usando so as diferencas dentro de cada rodada (offset por rodada);
           'nivel' = grid usando os NIVEIS de todos os blocos do dia (um offset so para o dia), que
                     compara tambem sens de rodadas diferentes.
O grid: melhor sens x* (de -1,4 a 1,4 em ln), curvatura de cada lado (7 x 7, de 0,07 a 2,2);
chance a priori plana dentro da faixa, caindo fora dela. A sens final e a de menor prejuizo
esperado. O ruido entra com o mesmo estimador do app (desvio dentro de cada lado + gl0).

Uso: python bayes_zero.py <psa_largo_X.json> [N] [semente]
"""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import achar_do_zero as az  # noqa: E402
import otimizar_exato as oe  # noqa: E402
import otimizar_real as orl  # noqa: E402

ORACULO = os.environ.get("BAYES_ORACULO") == "1"
CAND = np.arange(-1.4, 1.4001, 0.02)
if not ORACULO:
    XS = np.arange(-1.4, 1.4001, 0.035)
    KS = np.exp(np.linspace(np.log(0.07), np.log(2.2), 7))
    GX, GE, GD = [a.ravel() for a in np.meshgrid(XS, KS, KS, indexing="ij")]
    LOGPRIOR = np.where(np.abs(GX) <= az.L, 0.0, -0.5 * ((np.abs(GX) - az.L) / 0.15) ** 2)

    def f_grid(x):
        d = x[:, None] - GX[None, :]
        return np.where(d < 0, GE[None, :], GD[None, :]) * d * d

    D = CAND[None, :] - GX[:, None]
    FC = np.where(D < 0, GE[:, None], GD[:, None]) * D * D        # G x C: prejuizo de cada candidata em cada theta
else:
    # ORACULO: sabe a forma EXATA do mundo simulado (os 3 tipos de curva, a escala da curva log-normal,
    # a melhor sens log-uniforme em 300-2000). Teto do que qualquer leitura tiraria desses dados.
    XS = np.linspace(-az.L, az.L, 96)
    sl = math.sqrt(math.log(1 + orl.CV_C ** 2))
    qs = (np.arange(9) + 0.5) / 9
    from statistics import NormalDist
    CS = orl.MEDIA_C * np.exp(np.array([NormalDist(-sl * sl / 2, sl).inv_cdf(q) for q in qs]))
    GX, GT, GC = [a.ravel() for a in np.meshgrid(XS, np.arange(3), CS, indexing="ij")]
    LOGPRIOR = np.zeros(len(GX))

    def f_grid(x):
        return GC[None, :] * oe.curva(x[:, None], GX[None, :], GT[None, :])

    FC = np.exp(GC[:, None] * oe.curva(CAND[None, :], GX[:, None], GT[:, None])) - 1


def decide(logp):
    post = np.exp(logp - logp.max(1, keepdims=True)); post /= post.sum(1, keepdims=True)
    E = post @ FC
    return CAND[np.argmin(E, 1)], post


def rodar(p, s, idx, sondas="psa", h_fator=1.0, c_sd=None, ec=None, escala_ruido=orl.ESC_RUIDO, t=orl.T_DUELO):
    n, gam, gl0, Ws, ks = p["n"], p["gam"], p.get("gl0", oe.GL0), p["Ws"], p["ks"]
    x0, tipo, Z = s.x0[idx], s.tipo[idx], s.Z[idx]
    esc = escala_ruido * s.escala[idx]
    ecd = ec[idx]
    N = len(idx); G = len(GX)
    c = np.zeros(N); soma2 = np.zeros(N); gl_med = 0
    minuto = p.get("aquec", 0) * t / 60; kb = 0
    S0 = 0.0; S1 = np.zeros((N, G)); S2 = np.zeros((N, G)); Qr = np.zeros((N, G))
    sig2 = np.full(N, oe.SIGMA0 ** 2)
    for r, nd in enumerate(n):
        if sondas == "bayes" and r > 0:
            Q = S2 - S1 ** 2 / S0
            c, post = decide(LOGPRIOR - 0.5 * Q / sig2[:, None])
            if c_sd is not None:
                sd_x = np.sqrt(np.maximum((post * GX ** 2).sum(1) - (post * GX).sum(1) ** 2, 0))
                h = np.clip(c_sd * sd_x, 0.03, Ws[0] / 2)
            else:
                h = np.full(N, h_fator * Ws[r] / 2)
        else:
            h = np.full(N, (h_fator if sondas == "bayes" else 1.0) * Ws[r] / 2)
        a, b = c - h, c + h
        w = nd / 24
        R0 = 0.0; R1 = np.zeros((N, G)); R2 = np.zeros((N, G))
        ys = {"A": [], "B": []}
        for lado in ("ABBA" if r % 2 == 0 else "BAAB"):
            x = a if lado == "A" else b
            sdd = 0.38 * (1 + 0.10 * minuto / 10); sdb = 0.04 + 0.02 * minuto / 10
            y = ecd * oe.curva(x, x0, tipo) + esc * np.sqrt(sdd ** 2 / nd + sdb ** 2) * Z[:, kb]
            ys[lado].append(y)
            res = y[:, None] - f_grid(x)
            S0 += w; S1 += w * res; S2 += w * res * res
            R0 += w; R1 += w * res; R2 += w * res * res
            kb += 1; minuto += (nd * t + 6) / 60
        Qr += R2 - R1 ** 2 / R0
        e24 = np.sqrt(nd / 24)
        for lado in "AB":
            v = np.array(ys[lado]) * e24
            soma2 += ((v - v.mean(0)) ** 2).sum(0); gl_med += v.shape[0] - 1
        gl = gl_med + gl0
        sig24 = np.sqrt((soma2 + gl0 * oe.SIGMA0 ** 2) / gl)
        sig2 = sig24 ** 2
        se = sig24 / e24 * np.sqrt(1 / 2 + 1 / 2)
        delta = np.mean(ys["B"], 0) - np.mean(ys["A"], 0)
        if sondas == "psa":
            ww = np.clip(delta / (gam * oe.t975(gl) * se), -1, 1)
            c = c - ww * ks[r] * (2 * h)
    out = {"psa": c}
    out["dif"] = decide(LOGPRIOR - 0.5 * Qr / sig2[:, None])[0]
    out["nivel"] = decide(LOGPRIOR - 0.5 * (S2 - S1 ** 2 / S0) / sig2[:, None])[0]
    return out, minuto


def avaliar(p, s, N, bloco=1000, **kw):
    ec = orl.escala_curva(len(s.x0))
    outs = {}
    for i in range(0, N, bloco):
        idx = np.arange(i, min(N, i + bloco))
        o, mins = rodar(p, s, idx, ec=ec, **kw)
        for k, v in o.items():
            outs.setdefault(k, []).append(v)
    perdas = {}
    for k, v in outs.items():
        xh = np.concatenate(v)
        perdas[k] = (np.exp(ec[:N] * (oe.curva(xh, s.x0[:N], s.tipo[:N]) - s.f0[:N])) - 1, xh - s.x0[:N])
    return perdas, mins


def linha(nome, l, e, ref=None):
    er = 100 * (math.exp(np.sqrt(np.mean(e ** 2))) - 1)
    t = ""
    if ref is not None:
        d = l - ref
        t = f" | x PSA do app {100 * d.mean():+.4f} +- {100 * d.std() / math.sqrt(len(d)):.4f}"
    print(f"  {nome:44s} perda {100 * l.mean():.4f}% | erro {er:4.1f}% | dentro de 10% {100 * np.mean(np.abs(e) < math.log(1.1)):5.1f}%{t}", flush=True)


if __name__ == "__main__":
    p = json.load(open(sys.argv[1], encoding="utf-8"))["desenho"]
    N = int(sys.argv[2]) if len(sys.argv) > 2 else 10000
    sem = int(sys.argv[3]) if len(sys.argv) > 3 else 5150
    s = az.sorteio_largo(N, sem)
    from concorrentes_rodada import simular_v
    l_ref = simular_v(p, s)[0]
    print(f"{sys.argv[1]}: {N} dias | PSA do app pelo simular_v: {100 * l_ref.mean():.4f}%", flush=True)
    per, mins = avaliar(p, s, N, sondas="psa")
    print(f"sondas do PSA ({mins:.2f} min):", flush=True)
    for k in ("psa", "dif", "nivel"):
        linha(f"leitura {k}", *per[k], ref=l_ref)
    for hf in (0.6, 0.8, 1.0, 1.25):
        per, _ = avaliar(p, s, N, sondas="bayes", h_fator=hf)
        print(f"sondas bayes, meia faixa x{hf} a do app:", flush=True)
        for k in ("dif", "nivel"):
            linha(f"leitura {k}", *per[k], ref=l_ref)
    for csd in (1.0, 1.5, 2.5):
        per, _ = avaliar(p, s, N, sondas="bayes", c_sd=csd)
        print(f"sondas bayes, meia faixa = {csd} x desvio da chance:", flush=True)
        for k in ("dif", "nivel"):
            linha(f"leitura {k}", *per[k], ref=l_ref)
