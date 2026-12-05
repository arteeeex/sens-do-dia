"""Sexta revisao: o desenho reotimizado com a calibracao real (incerto_<d>.json, otimizar_real.py)
ganha do que esta no app em TODOS os mundos? Com o tempo e o ruido medidos no teste real:
dias novos com a curvatura incerta, curvatura fixa x1 / x2 / x3, e os 9 ataques do robustez_livre
(a escala de curva dos ataques multiplica a sorteada). E tambem na suposicao antiga (sem a medida real).
Todos com custo de trocar de sens e aquecimento. '*' = |t| > 3.
Uso: python robustez_real.py [duracoes]
"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import otimizar_exato as oe  # noqa: E402
import otimizar_real as orl  # noqa: E402  (troca o simular_v pelo calibrado)
from concorrentes_rodada import cenarios, sortear_adapt  # noqa: E402
sim = orl.simular_real
BASE = os.path.dirname(os.path.abspath(__file__))


def dif(p, a, s, ad, **kw):
    d = sim(p, s, adapta=ad, **kw)[0] - sim(a, s, adapta=ad, **kw)[0]
    return 100 * d.mean(), d.mean() / (d.std() / np.sqrt(len(d)))


def main():
    so = sys.argv[1].split(",") if len(sys.argv) > 1 else ["8", "11.8", "16", "20", "25", "35"]
    res = {}
    for dur in so:
        arq = os.path.join(BASE, f"incerto_{dur}.json")
        if not os.path.exists(arq):
            continue
        app = json.load(open(os.path.join(BASE, f"otimo_livre_{dur}_semcusto_adapt0.json"), encoding="utf-8"))["desenho"]
        p = json.load(open(arq, encoding="utf-8"))["desenho"]
        mb = max(64, 4 * max(len(p["n"]), len(app["n"])))
        s2 = oe.Sorteio(300000, 99, max_blocos=mb, ruido_incerto=True); ad2 = sortear_adapt(300000, semente=77)
        l_app = sim(app, s2, adapta=ad2); l_p = sim(p, s2, adapta=ad2)
        erro = lambda e: 100 * (np.exp(np.sqrt(np.mean(e ** 2))) - 1)
        linhas = [("dias novos (curva incerta)",) + dif(p, app, s2, ad2)]
        for f in (1.0, 2.0, 3.0):
            linhas.append((f"curva fixa x{f:g}",) + dif(p, app, s2, ad2, escala_curva=f))
        linhas.append(("suposicao antiga",) + dif(p, app, s2, ad2, t_duelo=1.05, escala_ruido=1.0, escala_curva=1.0))
        for i, (cn, scen, kw) in enumerate(cenarios(mb)):
            ads = sortear_adapt(len(scen.x0), semente=500 + i)
            kw = dict(kw)
            kw["escala_curva"] = kw.get("escala_curva", 1.0) * orl.escala_curva(len(scen.x0))
            if "escala_ruido" in kw:
                kw["escala_ruido"] = kw["escala_ruido"] * orl.ESC_RUIDO
            linhas.append((cn,) + dif(p, app, scen, ads, **kw))
        piores = sum(1 for _, m, t in linhas if m > 0 and t > 3)
        print(f"\n{dur} min (rotulo) | {l_p[1]:.2f} min reais | perda {100*l_p[0].mean():.4f}% contra {100*l_app[0].mean():.4f}% do app | "
              f"erro de sens {erro(l_p[2]):.1f}% (app {erro(l_app[2]):.1f}%) | pior em {piores} de {len(linhas)}")
        print("   " + " | ".join(f"{n}: {m:+.4f}{'*' if abs(t) > 3 else ''}" for n, m, t in linhas), flush=True)
        res[dur] = {"desenho": p, "minutos": l_p[1], "perda": 100 * l_p[0].mean(), "perda_app": 100 * l_app[0].mean(),
                    "linhas": [[n, m, t] for n, m, t in linhas], "piores": piores}
    json.dump(res, open(os.path.join(BASE, "robustez_real.json"), "w", encoding="utf-8"), indent=1, default=float)


if __name__ == "__main__":
    main()
