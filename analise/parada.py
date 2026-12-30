"""Desenhos com alvos inteiros em cada tempo, contra o teste do app (8, 17, 17), nos mesmos dias novos.
Escolha em dias fixos, prova em outros. Uso: python parada.py <minutos> <semente da prova> <lotes>"""
import sys, math, itertools, json, numpy as np, parar as pa, aberta as ab
from busca_formato import nota
pa.post = lambda *a, **k: (ab.ler(*a[:6]), None); T, s, B = float(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]); C = dict(pula=pa.PULA, ta=1.815)
app = dict(pa.B7, n1=8, n=[17, 17], **C); M = ((ab.mundo, 0), (ab.mundo_livre, 7)); V = [w(2500, 1800+o) for w, o in M]; c = []
for R, n1, g0, dg in itertools.product((2, 3, 4), (4, 5, 6, 8), (.9, 1.05, 1.2), (0, .2)):
    n = round(((T*60-(5+3*R)*pa.PAU)/(1.815*pa.PULA[0])-6*n1)/(4*R))
    if n >= 4: c.append(dict(z=pa.B7["z"], n1=n1, n=[n]*R, g=list(np.linspace(g0+dg, g0, R)), **C))
c.sort(key=lambda p: np.mean([nota(v, pa.joga(p, v)[0])[4].mean() for v in V])); c = [app]+c[:3]; L = [[[], []] for _ in c]; m = [0]*len(c)
for b in range(B):
    for k, (w, o) in enumerate(M):
        v = w(2500, s+20*b+o)
        for i, p in enumerate(c): x, q = pa.joga(p, v); m[i] = q.mean(); L[i][k].append(nota(v, x)[4])
L = [[np.concatenate(a) for a in q] for q in L]
for i, p in enumerate(c):
    d = [a-b for a, b in zip(L[i], L[0])]; print(f"{'app ' if i == 0 else 'novo'} {m[i]:.2f} min | {L[i][0].mean():.4f} / {L[i][1].mean():.4f} media {np.mean([a.mean() for a in L[i]]):.4f} | contra o app {np.mean([a.mean() for a in d]):+.4f} ± {math.hypot(d[0].std(), d[1].std())/2/len(d[0])**.5:.4f} | n1 {p['n1']} n {p['n']} g {np.round(p['g'], 3).tolist()}", flush=True)
json.dump(c[1], open(f"parada_{T:g}.json", "w"))
