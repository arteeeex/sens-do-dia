"""A sens faz diferenca nos testes dele? Alvo por alvo: ln(tempo) ~ situacao + rodada + h*x + g*x^2
(cada rodada com o seu nivel cancela o aprendizado). E a forca do teste: com a curvatura suposta,
em quantos testes isso apareceria. Uso: python prova_sens.py <a.json> [b.json ...]
"""
import json, math, sys
import numpy as np
sys.stdout.reconfigure(encoding="utf-8")
obs = []
for i, arq in enumerate(sys.argv[1:]):
    s = json.load(open(arq, encoding="utf-8"))["sessao"]
    for b in s["blocos"]:
        if not b.get("feito"): continue
        x = math.log(s["sens0"] * s["dpi"] / 774.6) + b["x"]
        for d in b["duelos"]:
            if d.get("adapt") or d["slot"] < 0 or d.get("invalido") or d.get("t") is None: continue
            obs.append((i, b["rodada"], s["deck"][d["slot"]]["sit"], x, math.log(min(2.5, max(.05, d["t"]))), d["timeout"]))


def ajusta(ob, k):
    y = np.array([o[k] for o in ob], float); x = np.array([o[3] for o in ob])
    def dum(ch):
        u = {c: j for j, c in enumerate(dict.fromkeys(ch))}; D = np.zeros((len(ch), len(u))); D[np.arange(len(ch)), [u[c] for c in ch]] = 1; return D
    F = np.hstack([dum([(o[0], o[1]) for o in ob]), dum([o[2] for o in ob])])
    def rss(X):
        r = y - X @ np.linalg.lstsq(X, y, rcond=None)[0]; return r @ r
    X = np.column_stack([F, x, x * x]); gl = len(y) - np.linalg.matrix_rank(X)
    r1 = rss(X); r0 = rss(F); Fv = (r0 - r1) / 2 / (r1 / gl)
    c = np.linalg.pinv(X.T @ X) * r1 / gl; be = np.linalg.lstsq(X, y, rcond=None)[0]
    return be[-2], be[-1], math.sqrt(c[-1, -1]), Fv, math.exp(-Fv), math.sqrt(r1 / gl), len(y)


for nome, ob in [(f"teste {i+1}", [o for o in obs if o[0] == i]) for i in range(len(sys.argv) - 1)] + [("todos", obs)]:
    for k, q in ((4, "ln tempo"), (5, "esgotou")):
        h, g, sg, F, pv, sd, n = ajusta(ob, k)
        v = f"{774.6*math.exp(-h/(2*g)):.0f} eDPI" if g > 0 else "sem fundo"
        print(f"{nome:8s} {q:9s} n {n:4d} | curvatura {g:+.3f} +- {sg:.3f} | fundo {v} | F {F:.2f}, p {pv:.2f} | ruido por alvo {sd:.3f}")
