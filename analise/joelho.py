"""Quanto cada minuto a mais de teste ainda rende? Para cada tempo, o melhor desenho entre varios (escolhido em dias fixos)
e a nota dele em dias novos. Custos do teste curto (prova_curta.py). Uso: python joelho.py <semente> <min> <min> ..."""
import sys, math, itertools, numpy as np, parar as pa, aberta as ab
from busca_formato import nota
pa.post = lambda *a, **k: (ab.ler(*a[:6]), None); z = pa.B7["z"]; s = int(sys.argv[1])
def des(mins, R, a, z2, z3, g):   # a: alvos da 1a rodada em relacao as outras
    nb = 5+3*R; tot = (mins*60-nb*pa.PAU)/(1.815*pa.PULA[0]); n = tot/(6*a+4*R)
    return dict(z=[z[0], z2, z3], n1=a*n, g=list(np.linspace(g+.2, g, R)) if R > 1 else [g+.1]*R, n=[n]*R, pula=pa.PULA, ta=1.815) if n*min(a, 1) >= 2.5 else None
T = [w(2500, 1700+o) for w, o in ((ab.mundo, 0), (ab.mundo_livre, 7))]; V = [(w(2500, s+20*b+o), k) for b in range(4) for k, (w, o) in enumerate(((ab.mundo, 0), (ab.mundo_livre, 7)))]
for m in map(float, sys.argv[2:]):
    best = min(((np.mean([nota(v, pa.joga(p, v)[0])[4].mean() for v in T]), i, p) for i, p in enumerate(des(m, R, a, z2, z3, g) for R, a, (z2, z3), g in itertools.product((1, 2, 3, 4, 5), (.45, .8), ((z[1], z[2]), (-.64, 1.12)), (.9, 1.05))) if p), key=lambda x: x[0])[2]
    r = [(nota(v, pa.joga(best, v)[0]), k) for v, k in V]; L = [np.concatenate([x[4] for x, k in r if k == q]) for q in (0, 1)]
    print(f"{m:5.2f} min | perda {L[0].mean():.4f} / {L[1].mean():.4f} media {(L[0].mean()+L[1].mean())/2:.4f} ± {math.hypot(L[0].std(), L[1].std())/2/len(L[0])**.5:.4f} | erro na sens {np.mean([x[2] for x, k in r if k == 0]):.1f}% / {np.mean([x[2] for x, k in r if k == 1]):.1f}% | dias com perda < 0,5%: {np.mean([np.mean(l < .5) for l in L]):.0%} > 2%: {np.mean([np.mean(l > 2) for l in L]):.1%} | R{len(best['n'])+1} n1 {best['n1']:.1f} n {best['n'][0]:.1f} z {best['z'][1]:.2f}", flush=True)
