"""Qual medida enxerga melhor a sens? Usa a trajetoria da mira dos testes exportados. Cada medida:
y ~ situacao + (teste, rodada) + x + x^2. F alto = a sens aparece na medida acima do ruido.
Uso: python sinais.py <a.json> [b.json ...]"""
import json, math, sys
import numpy as np
sys.stdout.reconfigure(encoding="utf-8")
L = []
for i, arq in enumerate(sys.argv[1:]):
    s = json.load(open(arq, encoding="utf-8"))["sessao"]
    for ib, b in enumerate(s["blocos"]):
        if not b.get("feito"): continue
        x = math.log(s["sens0"] * s["dpi"] / 774.6) + b["x"]
        for d in b["duelos"]:
            if d["slot"] < 0 or d.get("invalido") or d.get("t") is None or len(d.get("am") or []) < 20: continue
            a = np.array([r[:5] for r in d["am"]], float); t, ex, ey, yaw, pit = a.T
            r = np.hypot(ex, ey); rn = np.hypot(ex / d["ax0"], ey / d["ay0"]); fim = t[-1]
            dt = np.diff(t); v = np.hypot(np.diff(yaw), np.diff(pit)) / np.maximum(dt, 1) * 1000
            vs = np.convolve(v, np.ones(5) / 5, "same")
            j = np.nonzero(rn <= 1)[0]; ton = t[j[0]] / 1000 if len(j) else 2.5
            j2 = np.nonzero(rn <= 2)[0]; ton2 = t[j2[0]] / 1000 if len(j2) else 2.5
            w = (t >= 250) & (t <= 1500)
            mov = vs > 8; sub = int(((~mov[:-1]) & mov[1:]).sum()); on = t[1:][mov]
            graus = float((v * dt / 1000).sum())
            L.append(dict(s=i, r=b["rodada"], b=(i, ib), sit=s["deck"][d["slot"]]["sit"], x=x,
                tempo=math.log(min(2.5, max(.05, d["t"]))), chegou=math.log(max(.05, ton)), chegou2=math.log(max(.05, ton2)),
                erro=float(np.log(np.maximum(rn[w], .2)).mean()) if w.sum() > 5 else None,
                fora=float((rn[w] > 1).mean()) if w.sum() > 5 else None,
                pico=math.log(max(vs.max(), 1)), reacao=on[0] / 1000 if len(on) else None,
                submov=sub / (fim / 1000), caminho=math.log(max(graus, .1) / max(r[0], .5)), tiros=d["tiros"],
                tremor=float(np.log(np.std(np.diff(vs[-40:])) + .5))))
def F(k):
    ob = [o for o in L if o[k] is not None]; y = np.array([o[k] for o in ob], float); x = np.array([o["x"] for o in ob])
    def dum(ch):
        u = {c: j for j, c in enumerate(dict.fromkeys(ch))}; D = np.zeros((len(ch), len(u))); D[range(len(ch)), [u[c] for c in ch]] = 1; return D
    A = np.hstack([dum([(o["s"], o["r"]) for o in ob]), dum([o["sit"] for o in ob])])
    q = np.linalg.qr(A)[0] if np.linalg.matrix_rank(A) == A.shape[1] else np.linalg.svd(A, full_matrices=False)[0][:, :np.linalg.matrix_rank(A)]
    P = lambda M: M - q @ (q.T @ M)
    X = P(np.column_stack([x, x * x])); y = P(y); be, *_ = np.linalg.lstsq(X, y, rcond=None); e = y - X @ be; gl = len(y) - q.shape[1] - 2
    s2 = e @ e / gl; C = np.linalg.inv(X.T @ X) * s2; f = (y @ y - e @ e) / 2 / s2
    return len(ob), be[0] / math.sqrt(C[0, 0]), be[1], be[1] / math.sqrt(C[1, 1]), f, math.exp(-f), math.sqrt(s2), be[0]
print(f"{'medida':9s} {'n':>4s} {'t(linear)':>9s} {'t(curva)':>9s} {'F':>6s} {'p':>8s}  minimo/maximo em eDPI")
for k in ("tempo", "chegou", "chegou2", "erro", "fora", "pico", "reacao", "submov", "caminho", "tiros", "tremor"):
    n, tl, c, tc, f, p, sd, b = F(k)
    print(f"{k:9s} {n:4d} {tl:+9.1f} {tc:+9.1f} {f:6.1f} {p:8.1e}  {774.6*math.exp(max(-3,min(3,-b/(2*c)))):6.0f} ({'fundo' if c>0 else 'topo'}) ruido {sd:.3f}")
