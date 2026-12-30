"""Teste mais curto com a MESMA certeza: rodadas pequenas e parar quando a perda esperada (depois dos dados) fica baixa.
Tempo com as pausas reais (2,8 s por troca de sens; blocos seguidos da mesma sens sem pausa) e alvo morto pulado (pular.py).
Uso: python parar.py <semente> <lotes de 2000> [desenho.json]"""
import json, sys, math, time, numpy as np, aberta as ab, formatos_pop as fp
from busca_formato import nota
G, GB = ab.G, ab.GB; SUB = np.arange(0, len(G), 4); PAU = 2.8; TAL = 2.015
def post(X, Y, rod, ms, frac, sig2, rn, D=40):   # leitura de aberta.py + perda esperada da resposta (sorteando curvas)
    ms = np.asarray(ms, float); rod = np.asarray(rod); e = np.exp(-4*frac); u = frac-.5; rel = ab.SA**2; vz = np.array([math.log(1+(rod[:i] == rod[i]).sum()) for i in range(len(rod))]); Y = Y-ab.REP[0]*vz
    S = np.diag(rel/ms+ab.SB**2)+4*np.ones((len(ms),)*2)+(rod[:, None] == rod)*ab.SDIF**2/ms+.15**2*np.outer(e, e)+.08**2*np.outer(u, u)+ab.REP[1]**2*np.outer(vz, vz)
    W = np.linalg.inv(S); H = np.stack([X**(i+1) for i in range(4)], -1); WH = np.einsum("ij,njk->nik", W, H); a = (rel/sig2)[:, None]; A = np.einsum("nij,nik->njk", H, WH)*a[:, None]; h = np.einsum("nb,nbk->nk", Y, WH)*a; L, M, C = [], [], []
    for k, sdp, pe in ab.LEIT:
        q = 1/sdp**2; V = np.linalg.inv(A+np.diag(q)); g = h+q*k*ab.MUP; m = np.einsum("nij,nj->ni", V, g)
        L.append(.5*(g*m).sum(1)+.5*np.log(np.linalg.det(V))-np.log(sdp).sum()-.5*(q*(k*ab.MUP)**2).sum()+pe); M.append(m); C.append(np.linalg.cholesky(V))
    L = np.array(L); P = np.exp(L-L.max(0)); P /= P.sum(0); M = np.array(M); C = np.array(C); m = np.einsum("en,enk->nk", P, M); ix = (m@GB.T).argmin(1); N = len(X)
    cu = P.cumsum(0); s = (rn.random((N, D))[None] > cu[:, :, None]).sum(0).clip(0, len(P)-1); n = np.arange(N)[:, None]
    b = M[s, n]+np.einsum("ndij,ndj->ndi", C[s, n], rn.standard_normal((N, D, 4))); f = b@GB[SUB].T; aq = np.einsum("ndi,ni->nd", b, GB[ix])
    return G[ix], np.maximum(aq-f.min(2), 0).mean(1)
def joga(p, v, thr=None, sem=0):
    """p: z, n1, g[], n[]; thr: para depois de uma rodada (>=2) se a perda esperada < thr. Devolve (sens, minutos)."""
    N = len(v["q"]); rn = np.random.default_rng(sem+99); K = len(p["z"]); plano = [(0, z, p["n1"]) for z in list(p["z"])+list(p["z"])[::-1]]+[(r+1, s*p["g"][r], n) for r, n in enumerate(p["n"]) for s in ((-1, 1, 1, -1) if r % 2 == 0 else (1, -1, -1, 1))]
    ms = np.array([a[2] for a in plano], float); rod = np.array([a[0] for a in plano]); T, sin, inf = p.get("pula", (1, 1, 1)); tot = ms.sum(); fr = (np.cumsum(ms)-ms/2)/tot; e = np.exp(-4*fr); u = fr-.5; sig = v["rui"]*ab.SAW*sin/math.sqrt(inf)
    X = np.empty((N, len(ms))); Y = np.empty_like(X); c = np.zeros(N); ss = np.full(N, ab.GL0*ab.SA**2); gl = ab.GL0; R = np.full(N, np.nan); Q = np.zeros(N); seg = 0.
    for r in range(rod[-1]+1):
        i = np.nonzero(rod == r)[0]; d = np.array([plano[j][1] for j in i]); X[:, i] = np.clip(c[:, None]+d if r else d, ab.ZLO, ab.ZHI)
        Y[:, i] = ab.ATEN*sin*(fp.f(v, X[:, i])+v["hab"][:, None]*np.abs(X[:, i]-v["xh"][:, None])+v["rep"][:, None]*np.log(1+np.arange(len(i))))+v["ap"][:, None]*e[i]+v["lin"][:, None]*u[i]+v["Zr"][:, r:r+1]*ab.SDIF/math.sqrt(ms[i[0]])+v["Z"][:, i]*np.sqrt((sig**2)[:, None]/ms[i]+ab.SB**2)
        for a, b in ((j, len(i)-1-j) for j in range(len(i)//2)): ss = ss+(Y[:, i[a]]-Y[:, i[b]])**2/2*ms[i[0]]; gl += 1
        seg += ms[i].sum()*p.get("ta", TAL)*T+(len(i)-p.get("junta", 1))*PAU; t = i[-1]+1; c, pe = post(X[:, :t], Y[:, :t], rod[:t], ms[:t], (np.cumsum(ms[:t])-ms[:t]/2)/tot, np.maximum(ss/gl, .1), rn)
        fim = np.isnan(R) & ((r == rod[-1]) | ((pe < thr) if thr and r >= 1 else False)); R[fim] = c[fim]; Q[fim] = seg
        if not np.isnan(R).any(): break
    return R, Q/60
PULA = (.906, .937, .934); B7 = json.load(open("final_7_R3.json"))
def esc(p, k, **m): return dict(p, n1=p["n1"]*k, n=[a*k for a in p["n"]], **m)
def seq(n1, n, R, **m): return dict(z=B7["z"], n1=n1, g=[1.25]+[1.05]*(R-1), n=[n]*R, pula=PULA, **m)
C = {"hoje (7 min)": (dict(B7, junta=0), None), "junta blocos": (B7, None), "junta + pula morto": (dict(B7, pula=PULA), None), "junta + pula + espera 0,25": (dict(B7, pula=PULA, ta=1.815), None),
     "idem, 0,85 dos alvos": (esc(B7, .85, pula=PULA), None), "idem, 0,7 dos alvos": (esc(B7, .7, pula=PULA), None)}
for thr in (.0045, .006, .0075): C[f"para se < {100*thr:.2f}% (6; 8 x4)"] = (seq(6, 8, 4), thr); C[f"para se < {100*thr:.2f}% (6; 11 x3)"] = (seq(6, 11, 3), thr)
if __name__ == "__main__":
    t0 = time.time(); R = {c: [[], []] for c in C}; Q = {c: [] for c in C}
    for b in range(int(sys.argv[2])):
        for k, w in enumerate((ab.mundo, ab.mundo_livre)):
            v = w(2000, int(sys.argv[1])+20*b+7*k)
            for c, (p, thr) in C.items(): x, q = joga(p, v, thr, b); R[c][k].append(nota(v, x)[4]); Q[c].append(q)
    a = [np.concatenate(x) for x in R["hoje (7 min)"]]
    for c in C: y = [np.concatenate(x) for x in R[c]]; d = [y[k]-a[k] for k in (0, 1)]; q = np.concatenate(Q[c]); print(f"{c:30s} {q.mean():.2f} min (90%: {np.quantile(q, .9):.2f}) | perda {y[0].mean():.3f} / {y[1].mean():.3f} | contra hoje {(d[0].mean()+d[1].mean())/2:+.4f}±{math.hypot(d[0].std(), d[1].std())/2/len(d[0])**.5:.4f}")
    print(f"{len(a[0])} dias, {time.time()-t0:.0f} s")
