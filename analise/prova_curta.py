"""Teste curto contra o de 7 min de antes, mesmos dias novos. Partes: dias | ataques. 'torto': a espera de 0,25 s deixa a sens alta
3% mais lenta por ln (pior que o medido em espera.py). Uso: python prova_curta.py dias <semente> <lotes> | ataques <semente>"""
import sys, math, numpy as np, parar as pa, aberta as ab
from busca_formato import nota
pa.post = lambda *a, **k: (ab.ler(*a[:6]), None); B = pa.B7; novo = lambda n1, n, **k: dict(B, n1=n1, n=n, pula=pa.PULA, ta=1.815, **k)
C = {"7; 16 16": novo(7, [16, 16]), "7; 17 17": novo(7, [17, 17]), "8; 17 17": novo(8, [17, 17]), "7; 18 18": novo(7, [18, 18])}; s = int(sys.argv[2]); hoje = dict(B, junta=0)
def torto(v): w = dict(v); f = v.get("fn"); w["fn"] = lambda x: (f(x) if f else pa.fp.f(v, x))+.03*x; return w
if sys.argv[1] == "dias":
    D = {c: [[], [], []] for c in C}; A = []; M = {}
    for b in range(int(sys.argv[3])):
        for k, m in enumerate((ab.mundo, ab.mundo_livre)):
            v = m(2500, s+20*b+7*k); a = nota(v, pa.joga(hoje, v)[0])[4]; A.append(a.mean())
            for c, p in C.items(): x, q = pa.joga(p, v); M[c] = q.mean(); D[c][k].append(nota(v, x)[4]-a); D[c][2].append(nota(v, pa.joga(p, torto(v))[0])[4]-a)
    print(f"hoje: {pa.joga(hoje, v)[1].mean():.2f} min, perda {np.mean(A):.4f}")
    for c, d in D.items(): e, l, t = map(np.concatenate, d); print(f"  {c:10s} {M[c]:.2f} min | {(e.mean()+l.mean())/2:+.4f}±{math.hypot(e.std(), l.std())/2/len(e)**.5:.4f} (estudo {e.mean():+.4f} livre {l.mean():+.4f}) | torto {t.mean():+.4f} | {len(e)} dias")
else:
    sys.argv = ["x", "", "", "2500"]; import ataque_aberta as aa; g = 0; p = C["8; 17 17"]
    for n, m in aa.C.items(): a, b = nota(m(), pa.joga(hoje, m())[0])[0], nota(m(), pa.joga(p, m())[0])[0]; g += b <= a*1.02; print(f"{n:34s} hoje {a:.3f}%  curto {b:.3f}%  {b/a-1:+.0%}")
    print(f"igual ou melhor (ate 2%) em {g} de {len(aa.C)}")
