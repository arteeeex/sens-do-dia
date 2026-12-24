"""Quanto custam os primeiros alvos depois de TROCAR de sens? Testes reais exportados (fora do repositorio).
y = ln(tempo) - media da mesma situacao na rodada; compara posicao no bloco em blocos com e sem troca. Uso: python troca_sens.py <jsons>"""
import json, math, sys
import numpy as np
R = []
for iq, f in enumerate(sys.argv[1:]):
    s = json.load(open(f, encoding="utf-8")); s = s.get("sessao", s); ant = None
    for r in s["rodadas"]:
        for ib in r["blocos"]:
            b = s["blocos"][ib]; salto = 0. if ant is None else b["x"]-ant; ant = b["x"]; k = 0
            for d in b["duelos"]:
                if d.get("slot", -1) < 0 or d.get("invalido") or d.get("t") is None or d.get("adapt"): continue
                R.append((iq, r["n"], d["slot"], ib, k, salto, math.log(max(d["t"], 1)), b["x"])); k += 1
R = np.array(R); y = R[:, 6].copy(); cel = {}
for i, a in enumerate(R): cel.setdefault((a[0], a[1], a[2]), []).append(i)
g = np.array([len(cel[(a[0], a[1], a[2])]) for a in R])
for v in cel.values(): y[v] -= y[v].mean()
# tira a media do bloco? nao: interessa o nivel dos primeiros alvos contra os ultimos do MESMO bloco
pos, sal = R[:, 4], np.abs(R[:, 5]); bl = R[:, 0]*1000+R[:, 3]
print(len(y), "alvos |", len(set(bl)), "blocos | saltos |ln|:", np.round(np.percentile(sal[pos == 0], [10, 50, 90]), 2))
for nm, q in (("com troca", sal > .2), ("sem troca", sal <= .2)):
    print(nm, "| ln t relativo por posicao:", " ".join(f"{a}-{b-1}: {y[q&(pos>=a)&(pos<b)].mean():+.3f}±{y[q&(pos>=a)&(pos<b)].std()/max(1,(q&(pos>=a)&(pos<b)).sum())**.5:.3f}" for a, b in ((0, 1), (1, 2), (2, 4), (4, 7), (7, 40))))
# regressao com efeito de bloco: troca x exp(-pos/tau)
ub = np.unique(bl); D = (bl[:, None] == ub).astype(float); z = y*np.sqrt(g/(g-1.).clip(.5))
for tau in (1, 2, 4):
    e = np.exp(-pos/tau); X = np.c_[D, e, e*sal]; bt, *_ = np.linalg.lstsq(X, z, rcond=None); s2 = ((z-X@bt)**2).sum()/(len(z)-X.shape[1]); C = np.linalg.pinv(X.T@X)*s2
    print(f"tau {tau}: inicio de bloco {bt[-2]:+.3f}±{C[-2,-2]**.5:.3f} | por ln de salto {bt[-1]:+.3f}±{C[-1,-1]**.5:.3f}")
