"""Certificado: todo vizinho do desenho, em dias novos, pareado. Alvo = media do mundo do estudo e do livre.
So troca se ganhar com folga (Bonferroni 95%) e confirmar em outros dias. Uso: python certificar_aberta.py <desenho.json> <semente> <N> [parte 0|1]"""
import json, math, sys, time
import numpy as np
import aberta as ab
from busca_formato import nota, ln
arq, sem, N = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); parte = int(sys.argv[4]) if len(sys.argv) > 4 else None; p = json.load(open(arq)); mins = ab.minutos(p); t = time.time()
def aj(q): tot = 2*len(q["z"])*q["n1"]+4*sum(q["n"]); s = (tot+(mins-ab.minutos(q))*60/ab.TA)/tot; q["n1"] *= s; q["n"] = [max(3, a*s) for a in q["n"]]; return q
V = {}
def ad(nm, f): q = json.loads(json.dumps(p)); f(q); V[nm] = aj(q)
for i in range(3):
    for d in (-.15, .15):
        if ab.ZLO <= p["z"][i]+d <= ab.ZHI: ad(f"sens {i+1} {d:+.2f}", lambda q: q["z"].__setitem__(i, q["z"][i]+d))
for d in (-.15, .15): ad(f"abertura toda {d:+.2f}", lambda q: q.__setitem__("g", [g+d for g in q["g"]]))
R = len(p["g"]); u = np.linspace(-1, 1, R)
for d in (-.15, .15): ad(f"inclina abertura {d:+.2f}", lambda q: q.__setitem__("g", [g+d*x for g, x in zip(q["g"], u)]))
for d in (-.25, .25): ad(f"alvos na 1a {d:+.2f}", lambda q: q.__setitem__("n1", q["n1"]*math.exp(d)))
for d in (-.3, .3): ad(f"inclina alvos {d:+.2f}", lambda q: q.__setitem__("n", [n*math.exp(d*x) for n, x in zip(q["n"], u)]))
for d in (-.2, -.1, .1, .2): ad(f"assimetria {d:+.2f}", lambda q: q.__setitem__("as", d))
ad("uma rodada a menos", lambda q: (q["g"].pop(R//2), q["n"].pop(R//2))); ad("uma rodada a mais", lambda q: (q["g"].insert(R//2, q["g"][R//2]), q["n"].insert(R//2, q["n"][R//2])))
ad("4 sens na 1a", lambda q: (q.__setitem__("z", [q["z"][0], q["z"][1]-.1, .55, q["z"][2]+.1]), q.__setitem__("n1", q["n1"]*.8))); ad("1a rodada 2 sens", lambda q: (q["z"].pop(1), q.__setitem__("n1", q["n1"]*1.4)))
nomes = [n for i, n in enumerate(V) if parte is None or i % 2 == parte]; D = {n: [] for n in nomes}; B = []
for b in range(max(1, N//2500)):
    W = (ab.mundo(2500, sem+20*b), ab.mundo_livre(2500, sem+20*b+7)); r0 = [nota(v, ab.simular(p, v))[4] for v in W]; B.append([x.mean() for x in r0])
    for n in nomes: D[n].append([nota(v, ab.simular(V[n], v))[4]-x for v, x in zip(W, r0)])
z = 3.0; print(f"{arq} perda {np.mean(B, 0).round(4)} | {len(B)*2500} dias | z de corte {z}"); G = 0
for n in nomes:
    e, l = np.concatenate([x[0] for x in D[n]]), np.concatenate([x[1] for x in D[n]]); m = (e.mean()+l.mean())/2; s = math.hypot(e.std(), l.std())/2/len(e)**.5; g = m < -z*s; G += g
    print(f"  {n:24s} {m:+.4f}±{s:.4f}  (estudo {e.mean():+.4f} livre {l.mean():+.4f}) {'<<< GANHA' if g else ''}")
print(f"  vizinhos que ganham: {G} de {len(nomes)} | {time.time()-t:.0f}s", flush=True)
