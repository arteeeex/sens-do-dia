"""Candidatos de 5 min contra o teste de 5,6 min. Uso: python prova_5.py dias <semente> <lotes> | ataques <parte 0 ou 1>"""
import sys, math, numpy as np, parar as pa, aberta as ab
from busca_formato import nota
pa.post = lambda *a, **k: (ab.ler(*a[:6]), None); d = lambda n1, n, g: dict(pa.B7, n1=n1, n=n, g=g, pula=pa.PULA, ta=1.815); g4 = [1.25, 1.15, 1.05]
app = d(8, [17, 17], pa.B7["g"]); C = {"5; 11 11 11": d(5, [11]*3, g4), "7; 16 16": d(7, [16]*2, pa.B7["g"]), "7; 15 15": d(7, [15]*2, pa.B7["g"])}; k = int(sys.argv[2])
if sys.argv[1] == "dias":
    D = {c: [[], []] for c in C}; A = []; M = {}
    for b in range(int(sys.argv[3])):
        for i, w in enumerate((ab.mundo, ab.mundo_livre)):
            v = w(2500, k+20*b+7*i); a = nota(v, pa.joga(app, v)[0])[4]; A.append(a.mean())
            for c, p in C.items(): x, m = pa.joga(p, v); M[c] = m.mean(); D[c][i].append(nota(v, x)[4]-a)
    print(f"app 5.56 min, perda {np.mean(A):.4f}")
    for c, q in D.items(): e, l = map(np.concatenate, q); print(f"  {c:12s} {M[c]:.2f} min | {(e.mean()+l.mean())/2:+.4f} ± {math.hypot(e.std(), l.std())/2/len(e)**.5:.4f} | {2*len(e)} dias")
else:
    sys.argv = ["x", "", "", "2500"]; import ataque_aberta as aa
    for n, m in list(aa.C.items())[k::2]:
        a = nota(m(), pa.joga(app, m())[0])[0]; print(f"{n:34s} app {a:.3f}% | "+" | ".join(f"{c}: {nota(m(), pa.joga(p, m())[0])[0]/a-1:+.1%}" for c, p in C.items()), flush=True)
