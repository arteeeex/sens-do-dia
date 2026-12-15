"""Certificado de otimo local do modo 'achar do zero' (oitava revisao, 15/12/2026).

Igual ao polir_certificado.py, mas no mundo do modo zero: melhor sens em qualquer lugar de 300 a
2000 eDPI (log-uniforme), simulacao calibrada pelo teste real (2,015 s por alvo, ruido x1,308,
curvatura incerta). A cada volta: 400 mil dias NOVOS, mede todos os vizinhos do desenho; se o
melhor ganha alem do limite de Bonferroni (5% somando todos), o desenho vai para ele e repete com
dias novos. Para quando nenhum ganha: otimo local certificado em dias que a escolha nao viu.
Rodada a mais / a menos usa o tempo real por alvo (2,015 s), nao o 1,05 s antigo.

Uso: python certificado_zero.py <psa_largo_X.json> <minutos> [voltas] [--semente N]
"""
import copy, json, math, os, sys
from statistics import NormalDist
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import achar_do_zero as az  # noqa: E402  (ja troca o simular_v pelo calibrado)
from polir_certificado import vizinhos as viz_base  # noqa: E402
from concorrentes_rodada import simular_v  # noqa: E402

T = az.T_ALVO


def vizinhos(p):
    viz = [(n, q) for n, q in viz_base(p) if n not in ("uma rodada a mais", "uma rodada a menos")]
    for d in (-0.05, 0.05):          # movimentos maiores da faixa inteira (a busca larga pode querer muito mais)
        q = copy.deepcopy(p); q["Ws"] = [w + d for w in q["Ws"]]; q["W0"] = q["Ws"][0]; viz.append((f"todas as faixas {d:+.2f}", q))
    for f in (0.9, 1.1):
        q = copy.deepcopy(p); q["ks"] = [k * f for k in q["ks"]]; viz.append((f"todos os passos x{f}", q))
    q = copy.deepcopy(p)             # uma rodada a mais: repete a ultima, tira alvos das maiores para caber
    q["n"].append(q["n"][-1]); q["Ws"].append(q["Ws"][-1]); q["ks"].append(q["ks"][-1])
    for _ in range(int(np.ceil(q["n"][-1] + 6 / T))):
        q["n"][int(np.argmax(q["n"][:-1]))] -= 1
    viz.append(("uma rodada a mais", q))
    q = copy.deepcopy(p)             # uma rodada a menos: os alvos dela vao para as menores
    sobra = q["n"].pop(); q["Ws"].pop(); q["ks"].pop()
    for _ in range(int(sobra + 6 // T)):
        q["n"][int(np.argmin(q["n"]))] += 1
    viz.append(("uma rodada a menos", q))
    return viz


def main():
    arq, orc = sys.argv[1], float(sys.argv[2])
    voltas = next((int(a) for a in sys.argv[3:] if a.isdigit()), 6)
    base = int(sys.argv[sys.argv.index("--semente") + 1]) if "--semente" in sys.argv else 8_000_000
    dado = json.load(open(arq, encoding="utf-8"))
    p = dado["desenho"]
    N = 400000
    for v in range(voltas):
        s = az.sorteio_largo(N, base + 101 * v)
        l0, m0, _ = simular_v(p, s)
        res = []
        for nome, q in vizinhos(p):
            l, m, _ = simular_v(q, s)
            if m > orc + 1e-9 or min(q["n"]) < 2:
                continue
            d = l - l0
            res.append((d.mean(), d.mean() / (d.std() / np.sqrt(N)), nome, q))
        res.sort(key=lambda x: x[1])
        lim = NormalDist().inv_cdf(1 - 0.05 / len(res))
        melhor = res[0]
        print(f"volta {v + 1}: perda {100 * l0.mean():.4f}% ({m0:.2f} min) | {len(res)} vizinhos | so mexe se t < {-lim:.2f} | "
              f"melhor: {melhor[2]} {100 * melhor[0]:+.5f} ponto (t = {melhor[1]:+.1f})", flush=True)
        print("   top 5: " + " | ".join(f"{n} {100*dm:+.4f} (t {t:+.1f})" for dm, t, n, _ in res[:5]), flush=True)
        if melhor[1] < -lim:
            p = melhor[3]
            print(f"  -> mexe: {melhor[2]} | alvos {p['n']} | faixas x" + ", ".join(f"{np.exp(w):.4f}" for w in p["Ws"])
                  + " | passos " + ", ".join(f"{k:.4f}" for k in p["ks"]) + f" | gama {p['gam']:.4f} | gl0 {p.get('gl0')}", flush=True)
        else:
            print("OTIMO LOCAL CERTIFICADO: nenhum vizinho ganha alem do acaso em dias novos", flush=True)
            break
    else:
        print("parou pelo numero de voltas (ainda mexendo)", flush=True)
    dado["desenho"] = p
    dado["certificado"] = {"voltas": v + 1, "fechou": bool(melhor[1] >= -lim)}
    json.dump(dado, open(arq.replace(".json", "_cert.json"), "w", encoding="utf-8"), indent=1, default=float)


if __name__ == "__main__":
    main()
