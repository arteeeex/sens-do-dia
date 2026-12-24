"""Certificado da LEITURA: cada suposicao mudada, mesmos dias, pareado. Uso: python certificar_leitura.py <desenho.json> <semente> <lotes de 2500>"""
import json, math, sys, time
import numpy as np
import aberta as ab
from busca_formato import nota
p = json.load(open(sys.argv[1])); sem, L = int(sys.argv[2]), int(sys.argv[3]); t = time.time(); base = ab.mistura(); m0 = (ab.SDIF, ab.SA, ab.SB, ab.GL0, ab.MUP.copy())
def leit(SDIF=None, SB=None, GL0=None, MUP=None, **k):
    ab.SDIF, ab.SB, ab.GL0, ab.MUP = m0[0], m0[2], m0[3], m0[4]; ab.LEIT = ab.mistura(**k) if k else base
    return dict(SDIF=SDIF, SB=SB, GL0=GL0, MUP=MUP)
Z1 = m0[4]*np.array([0, 1, 1, 1]); Zm = m0[4]*np.array([.5, 1, 1, 1])
b_ = dict(larg=.6, MUP=Z1, forma=((.003, 1),))
if len(sys.argv) > 4 and sys.argv[4] == 'volta3': C = [('novo', b_), ('novo f.002', {**b_, 'forma': ((.002, 1),)}), ('novo f.0012', {**b_, 'forma': ((.0012, 1),)}), ('novo larg .7', {**b_, 'larg': .7}), ('novo larg .5', {**b_, 'larg': .5}), ('novo l.12', {**b_, 'loc': ((.0282, .5), (.12, .5))}), ('novo l 35/65', {**b_, 'loc': ((.0282, .35), (.09, .65))}), ('novo l 65/35', {**b_, 'loc': ((.0282, .65), (.09, .35))}), ('novo c1.2', {**b_, 'cen': 1.2}), ('novo c1.6', {**b_, 'cen': 1.6}), ('novo b1 -.5', {**b_, 'MUP': m0[4]*np.array([-.5, 1, 1, 1])}), ('novo b3 x.7', {**b_, 'MUP': m0[4]*np.array([0, 1, .7, 1])}), ('novo b3 x1.3', {**b_, 'MUP': m0[4]*np.array([0, 1, 1.3, 1])}), ('novo GL0 16', {**b_, 'GL0': 16}), ('novo SDIF .3', {**b_, 'SDIF': .3})]
elif len(sys.argv) > 4:      # 2a volta: combinacoes do que ganhou
    C = [("larg .6", dict(larg=.6)), ("b1 0", dict(MUP=Z1)), ("larg .6 b1 0", dict(larg=.6, MUP=Z1)), ("larg .5 b1 0", dict(larg=.5, MUP=Z1)), ("larg .4 b1 0", dict(larg=.4, MUP=Z1)), ("larg .6 b1 0 f.004", dict(larg=.6, MUP=Z1, forma=((.004, 1),))), ("larg .6 b1 0 f.003", dict(larg=.6, MUP=Z1, forma=((.003, 1),))), ("larg .5 b1 0 f.004", dict(larg=.5, MUP=Z1, forma=((.004, 1),))), ("larg .6 b1 0 c1.8", dict(larg=.6, MUP=Z1, cen=1.8)), ("larg .6 b1 0 c1.1", dict(larg=.6, MUP=Z1, cen=1.1)), ("larg .6 b1 meio", dict(larg=.6, MUP=Zm)), ("larg .6 b1 0 l.07", dict(larg=.6, MUP=Z1, loc=((.0282, .5), (.07, .5)))), ("larg .6 b1 0 9f", dict(larg=.6, MUP=Z1, nk=9))]
else: C = [("9 forcas", dict(nk=9)), ("7 forcas", dict(nk=7)), ("forca max 12", dict(kmax=12.)), ("forca max 6", dict(kmax=6.)), ("larg .6", dict(larg=.6)), ("larg 1.0", dict(larg=1.)), ("larg 1.4", dict(larg=1.4)), ("centro 1.0", dict(cen=1.)), ("centro 1.8", dict(cen=1.8)), ("lugar .07", dict(loc=((.0282, .5), (.07, .5)))), ("lugar .12", dict(loc=((.0282, .5), (.12, .5)))), ("lugar 35/65", dict(loc=((.0282, .35), (.09, .65)))), ("lugar 65/35", dict(loc=((.0282, .65), (.09, .35)))), ("3 lugares", dict(loc=((.0282, .4), (.07, .3), (.13, .3)))), ("forma .003", dict(forma=((.003, 1),))), ("forma .009", dict(forma=((.009, 1),))), ("GL0 4", dict(GL0=4)), ("GL0 16", dict(GL0=16)), ("media reta p/ 0", dict(MUP=m0[4]*np.array([0, 1, 1, 1]))), ("sem cubica", dict(MUP=m0[4]*np.array([1, 1, 0, 1])))]
D = {n: [] for n, _ in C}
for b in range(L):
    W = (ab.mundo(2500, sem+20*b), ab.mundo_livre(2500, sem+20*b+7)); o_ = leit(**(b_ if len(sys.argv) > 4 and sys.argv[4] == 'volta3' else {}))
    for a, x in o_.items():
        if x is not None: setattr(ab, a, x)
    r0 = [nota(v, ab.simular(p, v))[4] for v in W]
    for n, k in C:
        o = leit(**k)
        for a, x in o.items():
            if x is not None: setattr(ab, a, x)
        D[n].append([nota(v, ab.simular(p, v))[4]-x for v, x in zip(W, r0)])
g = 0
for n, _ in C:
    e, l = np.concatenate([x[0] for x in D[n]]), np.concatenate([x[1] for x in D[n]]); m = (e.mean()+l.mean())/2; s = math.hypot(e.std(), l.std())/2/len(e)**.5; g += m < -3*s
    print(f"  {n:18s} {m:+.4f}±{s:.4f} (estudo {e.mean():+.4f} livre {l.mean():+.4f}) {'<<< GANHA' if m < -3*s else ''}")
print(f"{sys.argv[1]}: ganham {g} de {len(C)} | {time.time()-t:.0f}s")
