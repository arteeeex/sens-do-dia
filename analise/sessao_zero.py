"""Le testes exportados e refaz a conta rodada por rodada (mesma nota do app). Depois junta os testes
so para medir a FORMA da curva: cada rodada tem o seu nivel, entao o aprendizado se cancela.
Uso: python sessao_zero.py <a.json> [b.json ...]
"""
import json, math, os, sys
import numpy as np
sys.stdout.reconfigure(encoding="utf-8")
BASE = os.path.dirname(os.path.abspath(__file__))
txt = open(os.path.join(BASE, "..", "app", "perfil.js"), encoding="utf-8").read()
P = json.loads(txt[txt.index("{"):txt.rindex("}") + 1])
pesos = {e["id"]: e["peso"] for e in P["estratos"]}
bons = lambda b: [d for d in b["duelos"] if not d.get("adapt") and d["slot"] >= 0 and not d.get("invalido") and d.get("t") is not None]
lt = lambda d: math.log(min(2.5, max(0.05, d["t"])))


def nota(b, deck):
    por = {}
    for d in bons(b):
        por.setdefault(deck[d["slot"]]["e"], []).append(lt(d))
    sw = sum(pesos[e] for e in por)
    return sum(pesos[e] * np.mean(v) for e, v in por.items()) / sw


R = []          # sessao, a, b (ln eDPI), delta, n por bloco
rep = []        # (dif entre blocos repetidos)^2/2 * n
for arq in sys.argv[1:]:
    d = json.load(open(arq, encoding="utf-8")); s = d["sessao"]; e0 = s["sens0"] * s["dpi"]
    print(f"\n{os.path.basename(arq)} | comecou em {e0:.0f} eDPI | resultado {d['resultado']['sensDia']*s['dpi']:.0f} (faixa {d['resultado']['ic'][0]*s['dpi']:.0f} a {d['resultado']['ic'][1]*s['dpi']:.0f})")
    for r in s["rodadas"]:
        bl = [s["blocos"][i] for i in r["blocos"]]
        if not all(b["feito"] for b in bl): continue
        A = [b for b in bl if b["lado"] == "A"]; B = [b for b in bl if b["lado"] == "B"]
        nA, nB = [nota(b, s["deck"]) for b in A], [nota(b, s["deck"]) for b in B]
        n = np.mean([len(bons(b)) for b in bl]); dl = np.mean(nB) - np.mean(nA)
        for v in (nA, nB):
            if len(v) == 2: rep.append((v[0] - v[1]) ** 2 / 2 * n)
        ea, eb = e0 * math.exp(A[0]["x"]), e0 * math.exp(B[0]["x"])
        R.append((os.path.basename(arq), math.log(ea), math.log(eb), dl, n))
        to = lambda L: 100 * np.mean([x["timeout"] for b in L for x in bons(b)])
        print(f"  {r['n']:2d}: {ea:5.0f} x {eb:5.0f} (centro {e0*math.exp(r['centro']):5.0f}) | {math.exp(np.mean(nA)):.2f}s ({math.exp(nA[0]):.2f}/{math.exp(nA[-1]):.2f}) x "
              f"{math.exp(np.mean(nB)):.2f}s ({math.exp(nB[0]):.2f}/{math.exp(nB[-1]):.2f}) | {'baixa' if dl > 0 else 'alta'} ganha por {100*(math.exp(abs(dl))-1):4.1f}% | "
              f"esgotou {to(A):.0f}%/{to(B):.0f}% | media {math.exp((np.mean(nA)+np.mean(nB))/2):.2f}s")
sig2 = np.mean(rep)                       # variancia de 1 alvo
print(f"\nruido por alvo {math.sqrt(sig2):.3f} ({len(rep)} pares de blocos repetidos)")
XS = np.log(np.linspace(300, 2000, 341)); GS = np.linspace(0, 4, 201)


def junta(rows, nome):
    a = np.array([r[1] for r in rows]); b = np.array([r[2] for r in rows]); dl = np.array([r[3] for r in rows]); n = np.array([r[4] for r in rows])
    v = sig2 / n                           # media de 2 blocos de cada lado: var = 2 * sig2/(2n)
    mu = GS[:, None, None] * ((b - XS[None, :, None]) ** 2 - (a - XS[None, :, None]) ** 2)
    ll = -0.5 * ((dl - mu) ** 2 / v).sum(-1)
    p0 = -0.5 * (dl ** 2 / v).sum()
    gi, xi = np.unravel_index(ll.argmax(), ll.shape)
    # curvatura com a chance a priori do otimizar_real (log-normal media 1,98 x 0,28, cv 0,553)
    sl = math.sqrt(math.log(1 + 0.553 ** 2)); g = np.maximum(GS, 1e-9); pg = np.exp(-0.5 * ((np.log(g / (0.28 * 1.98)) + sl * sl / 2) / sl) ** 2) / g
    w = np.exp(ll - ll.max()) * pg[:, None] ; mx = w.sum(0); mx /= mx.sum(); c = np.cumsum(mx)
    q = [math.exp(XS[np.searchsorted(c, t)]) for t in (0.025, 0.1, 0.5, 0.9, 0.975)]
    print(f"{nome:28s} melhor ajuste {math.exp(XS[xi]):5.0f} (curvatura {GS[gi]:.2f}) | ganho sobre 'sens nao faz diferenca': qui2 {2*(ll.max()-p0):.1f} (2 gl) | "
          f"com a curvatura suposta: {q[2]:.0f} eDPI, 80% {q[1]:.0f}-{q[3]:.0f}, 95% {q[0]:.0f}-{q[4]:.0f}")


for k in dict.fromkeys(r[0] for r in R):
    junta([r for r in R if r[0] == k], k[12:22])
junta(R, "todos juntos")
# se a sens NAO fizesse diferenca nenhuma, onde o teste zero terminaria?
Ws = [1.8477789940392857, 1.285351849471912, 1.0879624465473052, 0.9678048018889731, 0.9158066147083481, 0.8858067818153103, 0.8458038878228739, 0.8258056923347994]
import achar_do_zero as az, otimizar_real as orl
from concorrentes_rodada import simular_v
p = json.load(open(os.path.join(BASE, "psa_largo_13.42_cert.json")))["desenho"]
s = az.sorteio_largo(100000, 606); s.escala[:] = math.sqrt(sig2) / (0.38 * orl.ESC_RUIDO)
e = simular_v(p, s, escala_curva=0.0)[2] + s.x0
print("curva reta (sens nao importa): teste zero de 13 min termina em " + " / ".join(f"{774.6*math.exp(q):.0f}" for q in np.percentile(e, [5, 25, 50, 75, 95])) + " eDPI (5/25/50/75/95%)")
# dois dias com a MESMA melhor sens: quanto os resultados diferem?
f = simular_v(p, s)[2]; dif = np.abs(f[::2] - np.random.default_rng(1).permutation(f[1::2]))
print(f"mesma melhor sens nos dois dias: diferenca mediana {100*(math.exp(np.median(dif))-1):.0f}%; de 29% ou mais em {100*np.mean(dif > math.log(970/751)):.0f}% das vezes")
