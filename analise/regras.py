"""Regras e leituras diferentes da busca aberta, com os MESMOS dias sorteados:
 - leitura com calombos locais (a curva real pode ter forma que o polinomio nao tem): delta, largura
 - regra 'kg': em cada rodada escolhe, para cada pessoa, o par de sens que mais reduz a perda esperada
Uso: python regras.py compara [N]"""
import json, math, sys, time
import numpy as np
import aberta as ab, formatos_pop as fp
from formatos_pop import MU, SD, G, SA, SB
from busca_formato import nota, ln
SDIF, ZLO, ZHI, GL0 = ab.SDIF, ab.ZLO, ab.ZHI, ab.GL0
GX = G[::2]; _j = np.arange(12); _r = np.sqrt(-2*np.log(1-(_j+.5)/12)); XI = np.c_[_r*np.cos(2.399963229728653*_j), _r*np.sin(2.399963229728653*_j)]; XI = np.r_[XI, -XI]/np.sqrt((XI**2).mean(0))   # pontos fixos da normal 2D, simetricos e de variancia 1, iguais no app
OFF = (.3, .5, .75, 1.05, 1.35)
class Leitura:
    def __init__(s, delta=0., larg=.45, comps=None, troca=0.):
        s.tr = troca   # custo de trocar de sens (por ln de salto x 2/alvos do bloco) entra como incomodo da leitura
        s.c = np.linspace(-1.4, 1.4, 8) if delta else np.zeros(0); s.l = larg; s.d = delta
        s.comps = comps or ab.mistura(); s.G = s.phi(G); s.GX = s.phi(GX)
    def salto(s, X, ms):
        J = np.zeros_like(X); J[:, 1:] = np.abs(np.diff(X, axis=1))*2/np.maximum(ms[1:], 2); return J
    def phi(s, x):
        x = np.asarray(x); P = [np.ones_like(x)]+[x**(i+1) for i in range(4)]+[np.exp(-.5*((x-c)/s.l)**2) for c in s.c]; 
        if s.tr: P.append(np.zeros_like(x))
        return np.stack(P, -1)
    def __call__(s, X, Y, rod, ms, fr, sig2):
        ms = np.asarray(ms, float); e = np.exp(-4*fr); u = fr-.5; rel = SA**2; nb = len(s.c)
        S = np.diag(rel/ms+SB**2)+(rod[:, None] == rod)*SDIF**2/ms+.15**2*np.outer(e, e)+.08**2*np.outer(u, u); W = np.linalg.inv(S)
        H = s.phi(X)
        if s.tr: H[..., -1] = s.salto(X, ms)
        WH = np.einsum("ij,njk->nik", W, H); a = (rel/sig2)[:, None]; A = np.einsum("nij,nik->njk", H, WH)*a[:, None]; h = np.einsum("nb,nbk->nk", Y, WH)*a; L = []; M = []; VV = []
        for k, sdp, pe in s.comps:
            sd = np.r_[2., sdp, np.full(nb, s.d*k), np.full(1 if s.tr else 0, s.tr)]; mu = np.r_[0., k*ab.MUP, np.zeros(nb), np.full(1 if s.tr else 0, s.tr)]; q = 1/sd**2; V = np.linalg.inv(A+np.diag(q)); g = h+q*mu; m = np.einsum("nij,nj->ni", V, g)
            L.append(.5*(g*m).sum(1)+.5*np.linalg.slogdet(V)[1]-np.log(sd).sum()-.5*(q*mu*mu).sum()+pe); M.append(m); VV.append(V)
        L = np.array(L); P = np.exp(L-L.max(0)); P /= P.sum(0); M = np.array(M); m = np.einsum("en,enk->nk", P, M); D = M-m; V = np.einsum("en,enij->nij", P, np.array(VV))+np.einsum("en,eni,enj->nij", P, D, D)
        return G[(m@s.G.T).argmin(1)], m, V
def kg(L, c, m, V, n, sig2, off=OFF, par=None):
    """par de sens (a<c<b) com maior queda esperada do minimo da curva media"""
    base = m@L.GX.T; best = np.full(len(c), -1.); A = c-1.; B = c+1.
    pares = [(a, b) for a in off for b in off]
    if par: pares = [(par[0], par[0])]+pares
    if 1:
        for ip, (a, b) in enumerate(pares):
            xa, xb = np.clip(c-a, ZLO, ZHI), np.clip(c+b, ZLO, ZHI); fa, fb = L.phi(xa), L.phi(xb); H = np.stack([(fa+fb)/2, fb-fa], 1); VH = np.einsum("nij,nkj->nik", V, H)
            C = np.einsum("nki,nil->nkl", H, VH); vr = sig2/n+SB**2; C[:, 0, 0] += SDIF**2/n+vr/4; C[:, 1, 1] += vr
            l11 = np.sqrt(C[:, 0, 0]); l21 = C[:, 1, 0]/l11; l22 = np.sqrt(np.maximum(C[:, 1, 1]-l21**2, 1e-12)); u1 = VH[:, :, 0]/l11[:, None]; u2 = (VH[:, :, 1]-u1*l21[:, None])/l22[:, None]
            g1, g2 = u1@L.GX.T, u2@L.GX.T; q = 0
            for x in XI: q = q-(base+g1*x[0]+g2*x[1]).min(1)
            q = q/len(XI)+base.min(1)
            if par and ip == 0: q = q*(1+par[1])
            t = q > best+1e-7 if best[0] != -1 else np.ones(len(c), bool); best = np.where(t, q, best); A = np.where(t, xa, A); B = np.where(t, xb, B)
    return A, B
def simular(p, v, L, regra="fixo", off=OFF, dados=False, folga=0., ordem=None):
    N = len(v["q"]); K = len(p["z"]); T3 = p.get("tres", 0); q4 = 6 if T3 else 4; ns = [p["n1"]]*(2*K)+[n for n in p["n"] for _ in range(q4)]; ms = np.array(ns, float); rod = np.r_[np.zeros(2*K, int), np.repeat(np.arange(1, len(p["n"])+1), q4)]
    fr = (np.cumsum(ms)-ms/2)/ms.sum(); e = np.exp(-4*fr); u = fr-.5; sig = v["rui"]*SA; X = np.empty((N, len(ms))); Y = np.empty_like(X); ss = np.full(N, GL0*SA**2); gl = GL0; c = np.zeros(N); usou = []
    for r in range(rod[-1]+1):
        i = np.nonzero(rod == r)[0]; s2 = np.maximum(ss/gl, .1)
        if r == 0: X[:, i] = np.array(list(p["z"])+list(p["z"])[::-1])[ordem if ordem is not None else np.arange(2*K)]
        else:
            if regra == "kg": a, b = kg(L, c, m, V, ms[i[0]], s2, off, (p["g"][r-1], folga) if folga else None)
            else: a, b = np.clip(c-p["g"][r-1], ZLO, ZHI), np.clip(c+p["g"][r-1], ZLO, ZHI)
            usou.append(np.median(b-a)/2); co = np.clip(c, ZLO, ZHI); X[:, i] = np.stack(([a, co, b, b, co, a] if r % 2 else [b, co, a, a, co, b]) if T3 else ([a, b, b, a] if r % 2 else [b, a, a, b]), 1)
        if 'tro' in v:
            ant = X[:, i[0]-1:i[0]] if r else X[:, i[:1]]; J = np.abs(np.diff(np.c_[ant, X[:, i]], axis=1))*2/np.maximum(ms[i], 2)*v['tro'][:, None]
        else: J = 0
        Y[:, i] = J+fp.f(v, X[:, i])+v["hab"][:, None]*np.abs(X[:, i]-v["xh"][:, None])+v["ap"][:, None]*e[i]+v["lin"][:, None]*u[i]+v["Zr"][:, r:r+1]*SDIF/math.sqrt(ms[i[0]])+v["Z"][:, i]*np.sqrt((sig**2)[:, None]/ms[i]+SB**2)
        for a_ in range(len(i)//2): ss = ss+(Y[:, i[a_]]-Y[:, i[-1-a_]])**2/2*ms[i[0]]; gl += 1
        t = i[-1]+1; c, m, V = L(X[:, :t], Y[:, :t], rod[:t], ms[:t], fr[:t], np.maximum(ss/gl, .1))
    return (c, usou, X) if dados else c
NOMES = ["mundo do estudo, dias novos", "mundo livre, dias novos", "estudo, melhor em qualquer lugar", "idem, efeito x7,7", "mundo antigo (3 formas)", "antigo, forma reta", "antigo, forma ingreme", "antigo, efeito menor"]
def mundos(N):
    import ataque_aberta as at; at.N = N; return [at.C[n]() for n in NOMES]
if __name__ == "__main__":
    N = int(sys.argv[2]) if len(sys.argv) > 2 else 800; p = json.load(open("final_13.42_R5.json")); W = mundos(N); L0 = Leitura(); t = time.time()
    a = ab.simular(p, W[0]); b = simular(p, W[0], L0); print("confere com aberta.py:", float(np.abs(a-b).max()))
    print("ordem:", [n[:14] for n in NOMES])
    for nm, L, rg in (("atual", L0, "fixo"), ("kg", L0, "kg"), ("calombo .02 fixo", Leitura(.02), "fixo"), ("calombo .02 kg", Leitura(.02), "kg"), ("calombo .05 kg", Leitura(.05), "kg"), ("calombo .10 kg", Leitura(.10), "kg")):
        R = []; U = []
        for w in W: c, us, _ = simular(p, w, L, rg, dados=True); R.append(nota(w, c)[0]); U.append(math.exp(us[-1]))
        print(f"{nm:18s}", " ".join(f"{x:.3f}" for x in R), f"| media dos 2 {(R[0]+R[1])/2:.4f} | ultima abertura x{U[0]:.2f} x{U[1]:.2f} x{U[6]:.2f} | {time.time()-t:.0f}s", flush=True)
