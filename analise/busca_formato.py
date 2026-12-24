"""Busca do melhor formato do zero num MUNDO misturado: escala da curva incerta (0,5 a 8x a do estudo), forma
que a leitura nao conhece (4a potencia), parede do mousepad e habito (custo de se afastar da sens usual, que
NAO conta como sens pior). Compara leitura, sens, divisao dos alvos e 2a fase. Uso: busca_formato.py <etapa> [min] [semente] [N]"""
import math, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.stdout.reconfigure(encoding="utf-8")
import formatos_pop as fp
from formatos_pop import MU, SD, G, SA, SB, TA, PAUSA, cov, ruido, psa
MU4 = np.r_[MU, 0.0]
def mundo(N, sem):
    r = np.random.default_rng(sem); k = np.exp(np.clip(r.normal(math.log(1.4), .65, N), math.log(.5), math.log(8)))
    b = MU+SD*r.standard_normal((N, 3)); b[:, 1] = np.maximum(b[:, 1], .02); t = r.integers(0, 3, N)
    return dict(b=b*k[:, None], q=np.where(t == 1, k*r.normal(0, .006, N), 0), par=np.where(t == 2, r.uniform(0, .06, N), 0), ap=np.abs(r.normal(.1, .1, N)), lin=r.normal(0, .06, N),
                hab=r.uniform(0, .04, N), xh=np.clip(r.normal(-.2, .4, N), -1.2, .8), r=np.random.default_rng(sem+1))
def joga(v, X, ms, ini=0, tot=None):
    t = np.cumsum(ms)-np.asarray(ms)/2.; t = (ini+t)/(tot or sum(ms)); e = np.exp(-4*t); u = t-.5
    return fp.f(v, X)+v["hab"][:, None]*np.abs(X-v["xh"][:, None])+v["ap"][:, None]*e+v["lin"][:, None]*u+v["r"].standard_normal(X.shape)*np.sqrt(ruido(ms))
class Leitor:
    def __init__(s, grau=4, sd4=.006, sd3=.006, cen=1.4, larg=.8, hab=0.0):
        s.g = grau; s.sd = np.r_[SD[:2], sd3, sd4][:grau]; s.mu = MU4[:grau]; s.esc = np.exp(np.linspace(math.log(.4), math.log(9), 7)); s.pe = -.5*((np.log(s.esc)-math.log(cen))/larg)**2; s.GB = np.stack([G**(i+1) for i in range(grau)], -1); s.hab = hab
    def __call__(s, X, Y, ms, det=False):
        B = len(ms); t = (np.cumsum(ms)-np.asarray(ms)/2.)/sum(ms); e = np.exp(-4*t); u = t-.5
        W = np.linalg.inv(np.diag(ruido(ms))+4*np.ones((B, B))+.15**2*np.outer(e, e)+.08**2*np.outer(u, u))
        fx = np.ptp(X, axis=0).max() < 1e-12; H = np.stack([(X[:1] if fx else X)**(i+1) for i in range(s.g)], -1); WH = np.einsum("ij,njk->nik", W, H); A = np.einsum("nij,nik->njk", H, WH)
        h = Y@WH[0] if fx else np.einsum("nb,nbk->nk", Y, WH); L = []; M = []; Vv = []
        for k, pe in zip(s.esc, s.pe):
            Q = np.diag(1/(k*s.sd)**2); V = np.linalg.inv(A+Q); g = h+Q@(k*s.mu); m = g@V[0] if fx else np.einsum("nij,nj->ni", V, g)
            L.append(.5*(g*m).sum(1)+.5*np.linalg.slogdet(V)[1]-np.log(k*s.sd).sum()-.5*(k*s.mu)@Q@(k*s.mu)+pe); M.append(m); Vv.append(V)
        L = np.array(L); p = np.exp(L-L.max(0)); p /= p.sum(0); m = np.einsum("en,enk->nk", p, np.array(M)); x = G[(m@s.GB.T).argmin(1)]
        return (x, m, p) if det else x
def nota(v, x):
    F = fp.f(v, G[None]); o = F.argmin(1); L = 100*np.expm1(fp.f(v, x[:, None])[:, 0]-F.min(1)); e = x-G[o]
    return L.mean(), np.percentile(L, 95), 100*np.expm1(np.sqrt((e*e).mean())), 100*(np.abs(e) < math.log(1.1)).mean(), L
def plano(z, pas, mins, frac=None):
    K = len(z); s = [k for q in range(pas) for k in (range(K) if q % 2 == 0 else range(K-1, -1, -1))]; tot = (mins*60-len(s)*PAUSA)/TA; fr = np.ones(K)/K if frac is None else np.array(frac)/sum(frac)
    return np.array(z)[s], np.maximum(fr[s]*tot/pas, 2)
def fixo(v, z, pas, mins, ler, frac=None):
    s, ms = plano(z, pas, mins, frac); X = np.broadcast_to(s, (len(v["q"]), len(s))); return ler(X, joga(v, X, ms), ms)
ln = lambda e: math.log(e/1039); ed = lambda z: " ".join(f"{1039*math.exp(a):.0f}" for a in z)
if __name__ == "__main__":
    et = sys.argv[1]; mins = float(sys.argv[2]) if len(sys.argv) > 2 else 13.42; sem = int(sys.argv[3]) if len(sys.argv) > 3 else 11; N = int(sys.argv[4]) if len(sys.argv) > 4 else 6000
    V = lambda: mundo(N, sem); f4 = lambda a: f"perda {a[0]:.4f}% (95% {a[1]:.2f}) erro {a[2]:.1f}% ate10 {a[3]:.0f}%"
    ler = Leitor()
    if et == "leitura":
        import json
        p = json.load(open("psa_largo_13.42_cert.json"))["desenho"]
        a, _ = psa(V(), p); print("PSA do app       ", f4(nota(V(), a))); print("sem testar       ", f4(nota(V(), np.full(N, -.08))))
        for z in ([ln(300), ln(1120), ln(4200)], list(np.linspace(ln(300), ln(4200), 5))):
            for nm, l in (("cubica", Leitor(3)), ("4a sd .003", Leitor(4, .003)), ("4a sd .006", Leitor(4, .006)), ("4a sd .012", Leitor(4, .012)), ("4a, cubica solta", Leitor(4, .006, .012)), ("escala larga", Leitor(4, .006, .006, 1.4, 1.5)), ("escala do estudo", Leitor(4, .006, .006, 1, .4))):
                print(len(z), "sens", f"{nm:18s}", f4(nota(V(), fixo(V(), z, 8, mins, l)))); time.sleep(.1)
    if et == "niveis":
        for K, pas in ((2, 8), (3, 4), (3, 6), (3, 8), (4, 4), (4, 6), (5, 4)):
            z = list(np.linspace(ln(300), ln(4200), K)); fr = [1.]*K; b = nota(V(), fixo(V(), z, pas, mins, ler, fr))[0]; pz, pf = .3, .4
            for it in range(5):
                mex = False
                for i in range(2*K):
                    for sg in (1, -1):
                        z2, f2 = list(z), list(fr)
                        if i < K: z2[i] = min(ln(6000), max(ln(260), z2[i]+sg*pz))
                        else: f2[i-K] *= math.exp(sg*pf)
                        n = nota(V(), fixo(V(), z2, pas, mins, ler, f2))[0]
                        if n < b-1e-5: z, fr, b, mex = z2, f2, n, True; break
                    time.sleep(.03)
                if not mex: pz /= 2; pf /= 2
            print(f"{K} sens x{pas}: {ed(z)} | alvos {np.round(plano(z,pas,mins,fr)[1][:K],1)} |", f4(nota(mundo(N, sem+500), fixo(mundo(N, sem+500), z, pas, mins, ler, fr))), flush=True)

    if et == "fases":
        # 1a fase larga (3 sens), depois a 2a fase centrada no melhor ate ali, com meia largura w (o "afinando")
        def duas(z, fr1, n1, w, K2, n2):
            v = V(); tot = (mins*60-(n1+n2)*PAUSA)/TA; ms1 = [tot*fr1/n1]*n1; ms2 = [tot*(1-fr1)/n2]*n2; ms = ms1+ms2
            s1, _ = plano(z, n1//len(z), 99); X1 = np.broadcast_to(s1, (N, n1)); Y1 = joga(v, X1, ms1, 0, sum(ms)); c = ler(X1, Y1, ms1)
            d = np.linspace(-w, w, K2); s2 = np.concatenate([d if q % 2 == 0 else d[::-1] for q in range(n2//K2)]); X2 = np.clip(c[:, None]+s2, ln(200), ln(8300)); Y2 = joga(v, X2, ms2, sum(ms1), sum(ms))
            return nota(V(), ler(np.hstack([X1, X2]), np.hstack([Y1, Y2]), ms))
        z = [ln(280), ln(1150), ln(4600)]; b = nota(V(), fixo(V(), z, 6, mins, ler)); print("uma fase so, 3 sens      ", f4(b), flush=True); R = []
        for f1 in (.33, .5, .67):
            for w in (.35, .6, .9, 1.2, 1.5):
                for K2 in (2, 3):
                    a = duas(z, f1, 9, w, K2, 6 if K2 == 3 else 8); R.append((a[0], f"1a fase {f1:.0%}, depois {K2} sens a x{math.exp(w):.1f} do melhor", a)); time.sleep(.1)
        R.sort(key=lambda o: o[0])
        for o in R[:4]+R[-3:]: print(o[1], f4(o[2]))
