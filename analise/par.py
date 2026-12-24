"""Dois desenhos, mesmos dias novos. Uso: python par.py <a.json> <b.json> <semente> <lotes>"""
import json, sys, math, numpy as np, aberta as ab
from busca_formato import nota
a, b = (json.load(open(x)) for x in sys.argv[1:3]); D = []
for i in range(int(sys.argv[4])):
    s = int(sys.argv[3])+20*i; D.append([nota(v, ab.simular(b, v))[4]-nota(v, ab.simular(a, v))[4] for v in (ab.mundo(2500, s), ab.mundo_livre(2500, s+7))])
e, l = (np.concatenate([x[k] for x in D]) for k in (0, 1)); print(f"b - a: {(e.mean()+l.mean())/2:+.4f}±{math.hypot(e.std(), l.std())/2/len(e)**.5:.4f} em {len(e)} dias | {ab.minutos(a):.2f} x {ab.minutos(b):.2f} min")
