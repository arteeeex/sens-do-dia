"""O alvo esgotado deve valer 5 s fixos ou variar com a mira (perto da cabeca = quase matou)? Mesmo criterio de valor_esgotado.py:
quanto a nota enxerga a sens e a repeticao, com cada alvo comparado so com ele mesmo na rodada. Uso: python mira_nota.py <a.json> ..."""
import json, sys, math, numpy as np
from collections import defaultdict
sys.stdout.reconfigure(encoding="utf-8"); L = []; ng = 0
for i, arq in enumerate(sys.argv[1:]):
    s = json.load(open(arq, encoding="utf-8"))["sessao"]
    for q in s["rodadas"]:
        G = defaultdict(list)
        for ib in q["blocos"]:
            for d in s["blocos"][ib]["duelos"]:
                if d["slot"] >= 0 and d.get("t") is not None: G[d["slot"]].append((s["blocos"][ib]["x"], d))
        for v in G.values():
            for j, (x, d) in enumerate(v):
                A = np.array([r[:3] for r in d["am"]], float) if len(d.get("am") or []) > 5 else np.zeros((2, 3))+9999.; rn = np.hypot(A[:, 1]/d["ax0"], A[:, 2]/d["ay0"]); dt = np.diff(A[:, 0]); k = np.nonzero(rn <= 2)[0]
                L.append((ng, math.log(j+1), math.log(s["sens0"]*s["dpi"]/1039)+x, d["t"], d["timeout"], (dt*(rn[1:] <= 2)).sum()/1000, (dt*(rn[1:] <= 1)).sum()/1000, -math.log(max(.05, A[k[0], 0]/1000 if len(k) else 2.5)), -np.log(np.maximum(rn, .3)).mean(), j%2))
            ng += 1
L = np.array(L, float); g = L[:, 0].astype(int); vz, z, t, to = L[:, 1], L[:, 2], L[:, 3], L[:, 4] > 0; n = np.bincount(g)
c = lambda X: X-(np.stack([np.bincount(g, X[:, j]) for j in range(X.shape[1])], 1)/n[:, None])[g]
XS, XV = c(np.c_[z, z*z]), c(vz[:, None])
def rss(X, y): b = np.linalg.lstsq(X, y, rcond=None)[0]; return ((y-X@b)**2).sum(), b
print(f"{len(t)} alvos, {to.mean():.0%} esgotados")
F = {"perto (ate 2 cabecas)": 5, "tempo na cabeca": 6, "chegou cedo": 7, "distancia media": 8}
for nm, k in F.items():
    f = L[:, k]; f = (f-f[to].mean())/f[to].std()
    for b in ((0, .15, .3, .5) if nm.startswith("perto") else (.15, .3, .5)):
        y = np.where(to, math.log(5)-b*np.clip(f, -2.5, 2.5), np.log(np.maximum(t, .05))); Y = c(y[:, None])[:, 0]; X = np.c_[XS, XV]; a, co = rss(X, Y); s_ = rss(XV, Y)[0]; w = rss(XS, Y)[0]; gl = len(Y)-len(n)-3
        print(f"  {nm if b else 'como hoje (5 s fixos)':24s} peso {b:.2f} | sens qui2 {(s_-a)/(a/gl):5.2f} repeticao {(w-a)/(a/gl):5.2f} | ruido {math.sqrt(a/gl):.3f} | fundo {1039*math.exp(-co[0]/2/co[1]):.0f} eDPI z2 {co[1]:+.3f}")
