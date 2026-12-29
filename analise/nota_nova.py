"""Nota e leitura da 10a revisao contra a da 9a e contra vizinhos, nos mesmos dias novos.
Uso: python nota_nova.py <desenho.json> <semente> <lotes de 2000>"""
import json, sys, math, numpy as np, aberta as ab
from busca_formato import nota
r = np.random.default_rng(3); M, Z = r.normal(0, .55, 400000), r.standard_normal(400000)*.745; mu = math.log(2.5)-.496*math.hypot(.55, .745)
def aten(c): f = lambda sh: np.where(M+mu+sh+Z > math.log(2.5), math.log(c), M+mu+sh+Z).mean(); return (f(.05)-f(-.05))/.1
def caso(cap=4., rui=.697, rep=(-.105, .05), sa=None, **k): return dict(ATEN=aten(cap), SAW=rui, SA=sa or rui, REP=rep, LEIT=ab.mistura(**k))
RU = {4.: .697, 4.5: .733, 5.: .768, 5.5: .799, 6.: .828, 7.: .880}   # ruido por alvo com cada valor (valor_esgotado.py)
val = lambda c, **k: caso(c, RU[c], (-.118*aten(c), .05), **k)
C = {"10a revisao": caso(), "9a revisao": caso(2.5, .566, (0, 0), .535), "sem descontar": caso(rep=(0, 0)), "desconto solto (0, .1)": caso(rep=(0, .1)), "desconto firme (-.105, .02)": caso(rep=(-.105, .02)),
     "forca 1,2": caso(cen=1.2), "forca 1,6": caso(cen=1.6), "forca +solta": caso(larg=.75), "ruido -10%": caso(sa=.627), "ruido +10%": caso(sa=.767)}
n5 = lambda c=5., q=1.1, **k: caso(c, RU[c], k.pop("rep", (-.118*aten(c), .05)), RU[c]*q, **k)
VOLTA3 = {"10a revisao": n5(), "primeira versao (4 s)": caso(), "9a revisao": caso(2.5, .566, (0, 0), .535), "sem descontar": n5(rep=(0, 0)), "esgotado 4,5 s": n5(4.5), "esgotado 5,5 s": n5(5.5), "esgotado 6 s": n5(6.),
          "ruido +20%": n5(q=1.2), "forca 1,2": n5(cen=1.2), "forca 1,6": n5(cen=1.6), "forca +solta": n5(larg=.75), "forca +firme": n5(larg=.5)}
if len(sys.argv) > 4: C = VOLTA3
if __name__ == "__main__":
    p = json.load(open(sys.argv[1])); sem, B = int(sys.argv[2]), int(sys.argv[3]); R = {c: [[], []] for c in C}
    for b in range(B):
        for k, w in enumerate((ab.mundo, ab.mundo_livre)):
            v = w(2000, sem+20*b+7*k)
            for c, d in C.items(): ab.__dict__.update(d); R[c][k].append(nota(v, ab.simular(p, v))[4])
    R = {c: [np.concatenate(x) for x in y] for c, y in R.items()}; a = R["10a revisao"]; print(f"{sys.argv[1]} | 10a revisao {a[0].mean():.4f} / {a[1].mean():.4f} | {len(a[0])} dias")
    for c, y in R.items():
        if c != "10a revisao": d = [y[k]-a[k] for k in (0, 1)]; m, e = (d[0].mean()+d[1].mean())/2, math.hypot(d[0].std(), d[1].std())/2/len(d[0])**.5; print(f"   {c:28s} {m:+.4f}±{e:.4f} (estudo {d[0].mean():+.4f} livre {d[1].mean():+.4f}){' <<< GANHA' if m < -3*e else ''}")
