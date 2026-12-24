"""Formatos do zero com a POPULACAO real (populacao.py: media cubica, inclinacao e curvatura variando por pessoa).
z = ln(eDPI/1039). Decisao = menor ponto da curva media a posteriori (minimiza a perda esperada).
Uso: python formatos_pop.py <minutos> <fator da curva> [N]"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.stdout.reconfigure(encoding="utf-8")
MU = np.array([.0086, .0689, -.0106]); SD = np.array([.0282, .0206, .006]); C0 = math.log(774.6/1039)
SA, SB, TA, PAUSA = .535, .052, 2.015, 6.0
G = np.linspace(math.log(250/1039), math.log(4200/1039), 241); GB = np.column_stack([G, G**2, G**3])
ESC = np.exp(np.linspace(math.log(.4), math.log(10), 9)); PE = -.5*((np.log(ESC)-math.log(1.6))/.9)**2
bas = lambda x: np.stack([x, x**2, x**3], -1)

def verdade(N, fator, sem, extra=None):
    r = np.random.default_rng(sem); b = MU+SD*r.standard_normal((N, 3)); b[:, 1] = np.maximum(b[:, 1], .02); b = b*fator
    v = dict(b=b, par=np.zeros(N), q=np.zeros(N), ap=np.abs(r.normal(.10, .10, N)), lin=r.normal(0, .06, N), r=r)
    if extra == "parede": v["par"] = r.uniform(0, .06, N)       # virada nao cabe no mousepad em sens muito baixa
    if extra == "quarta": v["q"] = fator*r.normal(0, .008, N)   # achata ou empina nas pontas
    return v
def f(v, x):   # x: N x B
    if "fn" in v: return v["fn"](x)
    b = v["b"][:, :, None]; y = x*(b[:, 0]+x*(b[:, 1]+x*(b[:, 2]+x*v["q"][:, None])))
    return y+v["par"][:, None]/(1+np.exp((x+1.0)/.12)) if v["par"].any() else y
def ruido(ms, esc=1): return esc**2*(SA**2/np.asarray(ms, float)+SB**2)
def cov(ms):
    B = len(ms); t = (np.arange(B)+.5)/B; e = np.exp(-4*t); u = t-.5
    return np.diag(ruido(ms))+4*np.ones((B, B))+.15**2*np.outer(e, e)+.08**2*np.outer(u, u), e, u
def joga(v, X, ms):
    _, e, u = cov(ms); return f(v, X)+v["ap"][:, None]*e+v["lin"][:, None]*u+v["r"].standard_normal(X.shape)*np.sqrt(ruido(ms))
def leitura(X, Y, ms, det=False):
    S, *_ = cov(ms); W = np.linalg.inv(S); fixo = X.ndim == 1 or np.ptp(X, axis=0).max() == 0
    H = bas(X[:1] if fixo else X); WH = np.einsum("ij,njk->nik", W, H); A = np.einsum("nij,nik->njk", H, WH); h = np.einsum("nb,nbk->nk", Y, WH) if not fixo else Y@WH[0]
    M = []; L = []
    for s, pe in zip(ESC, PE):
        P = np.diag(1/(s*SD)**2); V = np.linalg.inv(A+P); g = h+(P@(s*MU)); m = np.einsum("nij,nj->ni", V, g) if not fixo else g@V[0]
        L.append(.5*(g*m).sum(1)+.5*np.linalg.slogdet(V)[1]-np.log(s*SD).sum()-.5*(s*MU)@P@(s*MU)+pe); M.append(m)
    L = np.array(L); p = np.exp(L-L.max(0)); p /= p.sum(0); m = np.einsum("en,enk->nk", p, np.array(M))
    x = G[(m@GB.T).argmin(1)]
    return (x, m, p) if det else x
def nota(v, x):
    F = f(v, G[None]); o = F.argmin(1); L = 100*np.expm1(f(v, x[:, None])[:, 0]-F.min(1)); e = x-G[o]
    return L.mean(), L.std()/math.sqrt(len(L)), 100*np.expm1(np.sqrt((e*e).mean())), 100*(np.abs(e) < math.log(1.1)).mean(), np.percentile(L, 95)
def alvos(mins, B): return int((mins*60/B-PAUSA)//TA)
def seq(xs, pas): return np.concatenate([xs if q % 2 == 0 else xs[::-1] for q in range(pas)])
def fixo(v, xs, pas, mins):
    s = seq(np.asarray(xs, float), pas); m = alvos(mins, len(s))
    if m < 3: return None
    X = np.broadcast_to(s, (len(v["q"]), len(s))); return leitura(X, joga(v, X, [m]*len(s)), [m]*len(s))
def psa(v, p):
    from otimizar_exato import t975
    n = p["n"]; N = len(v["q"]); ms = [k for k in n for _ in range(4)]; B = len(ms); _, e, u = cov(ms); sd = np.sqrt(ruido(ms))
    X = np.zeros((N, B)); Y = np.zeros((N, B)); c = np.full(N, C0); s2 = np.zeros(N); gm = 0; b = 0
    for r, nd in enumerate(n):
        Wd = p["Ws"][r]; ys = {"A": [], "B": []}
        for l in ("ABBA" if r % 2 == 0 else "BAAB"):
            X[:, b] = c+(Wd/2 if l == "B" else -Wd/2)
            Y[:, b] = f(v, X[:, b:b+1])[:, 0]+(v["hab"]*np.abs(X[:, b]-v["xh"]) if "hab" in v else 0)+v["ap"]*e[b]+v["lin"]*u[b]+v["r"].standard_normal(N)*sd[b]*v.get("rui", 1); ys[l].append(Y[:, b]); b += 1
        k = math.sqrt(nd/24)
        for l in "AB": q = np.array(ys[l])*k; s2 += ((q-q.mean(0))**2).sum(0); gm += 1
        gl = gm+p["gl0"]; se = np.sqrt((s2+p["gl0"]*.088**2)/gl)/k; d = np.mean(ys["B"], 0)-np.mean(ys["A"], 0)
        c = c-np.clip(d/(p["gam"]*t975(gl)*se), -1, 1)*p["ks"][r]*Wd
    return c, leitura(X, Y, ms)
if __name__ == "__main__":
    import json
    mins, fat = float(sys.argv[1]), float(sys.argv[2]); N = int(sys.argv[3]) if len(sys.argv) > 3 else 20000
    p = json.load(open({13.42: "psa_largo_13.42_cert.json", 27.38: "psa_largo_27.38_cert.json"}[mins]))["desenho"]; ln = lambda e: math.log(e/1039); S = ""
    for ex in ([None if sys.argv[4] == "estudo" else sys.argv[4]] if len(sys.argv) > 4 else [None, "quarta", "parede"]):
        V = lambda: verdade(N, fat, 5, ex)
        def show(n, x):
            global S; a = nota(V(), x); S += f"  {n:38s} perda {a[0]:.3f}% +-{a[1]:.3f} (95%: {a[4]:.2f}%) erro {a[2]:5.1f}% ate 10% {a[3]:3.0f}%\n"
        S += f"\n== {mins} min, curva x{fat}, forma {ex or 'do estudo'}\n"; show("sem testar (~960 eDPI)", np.full(N, G[(MU@GB.T).argmin()]))
        a, b = psa(V(), p); show("PSA do app", a); show("PSA, leitura nova", b); R = []
        for lo, hi in ((300, 2000), (300, 3200), (300, 4200), (260, 5000), (260, 8300)):
            for K in (2, 3, 4, 5):
                for pas in (4, 8):
                    x = fixo(V(), np.linspace(ln(lo), ln(hi), K), pas, mins)
                    if x is not None: R.append((nota(V(), x)[0], lo, hi, f"{K} sens {lo}-{hi} x{pas}", x))
        for faixa in ((300, 2000), (300, 3200), (300, 4200), (260, 5000), (260, 8300)):
            q = sorted([o for o in R if o[1:3] == faixa], key=lambda o: o[0]); show(q[0][3], q[0][4])
    print(S)
