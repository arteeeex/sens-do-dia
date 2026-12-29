"""Pular as repeticoes de alvo ja esgotado (pular.py) no dia inteiro: contra o teste cheio e contra um teste com menos alvos
do MESMO tempo. Uso: python pular_dia.py <desenho.json> <semente> <lotes de 2000>"""
import json, sys, math, numpy as np, aberta as ab
from busca_formato import nota
p = json.load(open(sys.argv[1])); T, SIN, INF = .906, .937, .934; A, W = ab.ATEN, ab.SAW
nb = 2*len(p["z"])+4*len(p["n"]); C = {"cheio": (p, A, W), "pulando": (p, A*SIN, W*SIN/math.sqrt(INF)), "menos alvos, mesmo tempo": (dict(p, n1=p["n1"]*T, n=[a*T for a in p["n"]]), A, W)}
R = {c: [[], []] for c in C}
for b in range(int(sys.argv[3])):
    for k, w in enumerate((ab.mundo, ab.mundo_livre)):
        v = w(2000, int(sys.argv[2])+20*b+7*k)
        for c, (q, a, s) in C.items(): ab.ATEN, ab.SAW = a, s; R[c][k].append(nota(v, ab.simular(q, v))[4])
R = {c: [np.concatenate(x) for x in y] for c, y in R.items()}; se = lambda d: math.hypot(d[0].std(), d[1].std())/2/len(d[0])**.5
for c, y in R.items(): print(f"{c:26s} perda {y[0].mean():.4f} / {y[1].mean():.4f} | {(nb*ab.PAUSA+ab.TA*(T if c != 'cheio' else 1)*(2*len(p['z'])*p['n1']+4*sum(p['n'])))/60:.2f} min")
for a, b in (("pulando", "cheio"), ("pulando", "menos alvos, mesmo tempo")): d = [R[a][k]-R[b][k] for k in (0, 1)]; print(f"{a} - {b}: {(d[0].mean()+d[1].mean())/2:+.4f}±{se(d):.4f}")
