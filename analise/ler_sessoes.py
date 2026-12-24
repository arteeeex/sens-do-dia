"""Testes exportados lidos pela leitura nova (populacao real como priori, escala da curva livre) e quanto
do ruido por alvo da para tirar com covariaveis conhecidas ANTES do duelo. Uso: python ler_sessoes.py <json...>"""
import json, math, sys, collections
import numpy as np
sys.stdout.reconfigure(encoding="utf-8")
from formatos_pop import MU, SD, ESC, PE, G, GB, bas
L = []; rep = collections.Counter()
for i, a in enumerate(sys.argv[1:]):
    s = json.load(open(a, encoding="utf-8"))["sessao"]; bl = [b for b in s["blocos"] if b.get("feito")]
    for ib, b in enumerate(bl):
        z = math.log(s["sens0"]*s["dpi"]/1039)+b["x"]
        for j, d in enumerate(b["duelos"]):
            if d["slot"] < 0 or d.get("invalido") or d.get("t") is None: continue
            k = s["deck"][d["slot"]]; rep[(i, d["slot"])] += 1
            L.append(dict(i=i, b=(i, ib), u=ib/len(bl), z=z, sit=k["sit"], e=str(k.get("e")), y=math.log(min(2.5, max(.05, d["t"]))), th=d["theta0"], ax=d["ax0"], v=d.get("v") or 0, j=j, ident=(i, d["slot"])))
print("alvos", len(L), "| repeticoes do mesmo alvo num teste:", collections.Counter(rep.values()))
y = np.array([o["y"] for o in L]); z = np.array([o["z"] for o in L]); col = lambda k: np.array([o[k] for o in L], float)
def dum(k):
    c = [o[k] for o in L]; u = {q: j for j, q in enumerate(dict.fromkeys(c))}; D = np.zeros((len(L), len(u))); D[range(len(L)), [u[q] for q in c]] = 1; return D
def resid(cols):
    A = np.hstack(cols); q, _, _ = np.linalg.svd(A, full_matrices=False); r = np.linalg.matrix_rank(A); q = q[:, :r]; e = y-q@(q.T@y); return math.sqrt(e@e/(len(y)-r)), r
bloco = dum("b"); th, ax, v = col("th"), col("ax"), col("v"); lt = np.log(np.maximum(th, .3)); id_ = np.log2(1+th/ax); dif = np.column_stack([id_, id_**2, np.log(ax), np.log1p(v), np.log1p(v)**2, lt])
for n, c in (("so bloco", [bloco]), ("+ grupo (e)", [bloco, dum("e")]), ("+ dificuldade (angulo, tamanho, velocidade)", [bloco, dif]), ("+ grupo + dificuldade", [bloco, dum("e"), dif]), ("+ situacao exata", [bloco, dum("sit")]), ("+ ordem no bloco", [bloco, dum("e"), dif, np.exp(-col("j")/4)[:, None]])):
    s_, r = resid(c); print(f"  ruido por alvo {n:46s} {s_:.3f}  ({r} parametros)")
def ler(m, nome):
    idx = np.nonzero(m)[0]; A = np.hstack([dum("e"), dif, dum("i")])[idx]; A = A[:, A.std(0)+np.abs(A.mean(0)) > 0]; dA = (A-A.mean(0)); dA = dA/np.maximum(dA.std(0), 1e-9)
    n = len(idx); Bl = bloco[idx]; u = col("u")[idx]; te = dum("i")[idx]; S = .52**2*np.eye(n)+.052**2*Bl@Bl.T+9*np.ones((n, n))+1*dA@dA.T/1+9*te@te.T
    for w, sd in ((np.exp(-4*u), .3), (u-.5, .15)): T = te*w[:, None]; S += sd**2*T@T.T
    W = np.linalg.inv(S); H = bas(z[idx]); A2 = H.T@W@H; h = H.T@W@y[idx]; P = []; M = []; Vs = []
    for s, pe in zip(ESC, PE):
        Q = np.diag(1/(s*SD)**2); V = np.linalg.inv(A2+Q); g = h+Q@(s*MU); m_ = V@g; P.append(.5*g@m_+.5*np.linalg.slogdet(V)[1]-np.log(s*SD).sum()-.5*(s*MU)@Q@(s*MU)+pe); M.append(m_); Vs.append(V)
    P = np.array(P); P = np.exp(P-P.max()); P /= P.sum(); r = np.random.default_rng(1); D = np.array([r.multivariate_normal(M[k], Vs[k]) for k in r.choice(len(P), 6000, p=P)])
    F = D@GB.T; o = 1039*np.exp(G[F.argmin(1)]); med = (P[:, None]*np.array(M)).sum(0)@GB.T; x = 1039*np.exp(G[med.argmin()]); per = 100*np.expm1((F-F.min(1)[:, None]).mean(0)); ok = 1039*np.exp(G[per <= per.min()+.5])
    print(f"  {nome:10s} melhor {x:5.0f} eDPI | 80%: {np.percentile(o,10):.0f}-{np.percentile(o,90):.0f} | perda <= +0,5%: {ok.min():.0f}-{ok.max():.0f} | escala da curva", dict(zip(ESC.round(1).tolist(), P.round(2).tolist())))
print("leitura nova:"); i = col("i")
for q in range(len(sys.argv)-1): ler(i == q, sys.argv[q+1][-15:-5])
ler(i >= 0, "os tres")
