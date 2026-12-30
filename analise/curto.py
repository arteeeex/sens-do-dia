"""Melhor desenho com o tempo REAL (pausa curta, blocos juntos, alvo morto pulado). Descida em dias fixos, prova em dias novos.
Uso: python curto.py <minutos> <rodadas depois da 1a> <segundos>"""
import json, sys, math, time, numpy as np, parar as pa, aberta as ab
from busca_formato import nota
mins, R, LIM = float(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]); u = np.linspace(0, 1, R)
def monta(t):
    z1, z2, z3, g0, g1, l1, l2 = t; w = np.exp(l2*u); a = math.exp(l1); nb = 5+3*R; k = (mins*60-nb*pa.PAU)/(pa.TAL*pa.PULA[0])/(6*a+4*w.sum())
    return dict(z=[max(z1, ab.ZLO), min(z2, ab.ZHI), min(z3, ab.ZHI)], n1=max(3, a*k), g=list(g0+(g1-g0)*u), n=list(w*k), pula=pa.PULA)
def f(p, N=1500, s=1300): return np.mean([nota(v, pa.joga(p, v)[0])[4].mean() for v in W])
W = (ab.mundo(3000, 1300), ab.mundo_livre(3000, 1307)); post = pa.post; pa.post = lambda *a, **k: (ab.ler(*a[:6]), None)   # sem parar no meio: leitura simples
t = [*pa.B7["z"], 1.25, 1.05, math.log(.45), 0.]; ps = [.2, .4, .25, .2, .2, .4, .4]; b = f(monta(t)); T = time.time(); k = 1.
while k > .2 and time.time()-T < LIM:
    mex = False
    for i in range(7):
        for sg in (1, -1):
            q = list(t); q[i] += sg*ps[i]*k; n = f(monta(q))
            if n < b-2e-5: t, b, mex = q, n, True; break
    if not mex: k /= 2
p = monta(t); p["n1"] = max(3, round(p["n1"])); p["n"] = [round(a) for a in p["n"]]; D = []; m = None
for s in range(4):
    for w, o in ((ab.mundo, 0), (ab.mundo_livre, 7)): v = w(2500, 1400+20*s+o); x, m = pa.joga(p, v); y, _ = pa.joga(dict(pa.B7), v); D.append((nota(v, x)[4], nota(v, y)[4]))
d = np.concatenate([a-b for a, b in D]); print(f"{mins} R{R+1}: {m.mean():.2f} min | perda {np.mean([a.mean() for a, _ in D]):.4f} (hoje {np.mean([b.mean() for _, b in D]):.4f}, diferenca {d.mean():+.4f}±{d.std()/len(d)**.5:.4f}) | {ab.txt(p)}", flush=True); json.dump(p, open(f"curto_{mins:g}_R{R+1}.json", "w"))
