"""Formatos de achador do zero com a curva REAL de 13 jogadores (nvidia_curvas.json), mesmo tempo de jogo.
x = ln(eDPI/774,6). ln(tempo) = c (x-x0)^2 + aprendizado + bloco + alvo.
Leitura bayesiana: grade em (x0, c), aprendizado e bloco integrados (GLS). Minimiza a perda esperada.
Uso: python formatos_novos.py <minutos> [N]"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.stdout.reconfigure(encoding="utf-8")
MU, SD0 = math.log(1130/774.6), .35          # melhor sens entre jogadores (ajuste do estudo)
SA, SB, TA, PAUSA = .535, .052, 2.015, 6.0   # ruido por alvo e por bloco, s por alvo, s entre blocos
GX = np.linspace(-1.3, 1.9, 65); GC = np.exp(np.linspace(math.log(.02), math.log(1.2), 13))
PX = -.5*((GX-MU)/.45)**2; PC = -.5*((np.log(GC)-math.log(.09))/.8)**2   # priori de leitura, mais larga que a verdade

def verdade(N, fator, sem):
    r = np.random.default_rng(sem); cv = .3; s = math.sqrt(math.log(1+cv*cv))
    return dict(x0=r.normal(MU, SD0, N), c=.072*fator*np.exp(r.normal(-s*s/2, s, N)), ap=np.abs(r.normal(.10, .10, N)), lin=r.normal(0, .06, N), r=r)

def tempo(B, m): return (B*m*TA + B*PAUSA)/60
def cov(ms):
    B = len(ms); t = (np.arange(B)+.5)/B; e = np.exp(-4*t); u = t-.5
    return np.diag(SA**2/np.asarray(ms, float)+SB**2) + 4*np.ones((B, B)) + .15**2*np.outer(e, e) + .08**2*np.outer(u, u), e, u

def joga(v, X, ms):
    """X: N x B sens de cada bloco"""
    S, e, u = cov(ms); N, B = X.shape
    return v["c"][:, None]*(X-v["x0"][:, None])**2 + v["ap"][:, None]*e + v["lin"][:, None]*u + v["r"].standard_normal((N, B))*np.sqrt(SA**2/np.asarray(ms, float)+SB**2)

def leitura(X, Y, ms, post=False):
    S, *_ = cov(ms); W = np.linalg.inv(S); N, B = X.shape
    f = [X*0+1, X, X*X]; WX = [a@W for a in f]                 # mu = c x^2 - 2 c x0 x + c x0^2
    G = [[(WX[i]*f[j]).sum(1) for j in range(3)] for i in range(3)]; yW = Y@W; h = [(yW*a).sum(1) for a in f]
    lp = np.empty((N, len(GX), len(GC)))
    for j, c in enumerate(GC):
        b = [c*GX**2, -2*c*GX, np.full_like(GX, c)]
        q = sum(np.multiply.outer(G[i][k], b[i]*b[k]) for i in range(3) for k in range(3)); l = sum(np.multiply.outer(h[i], b[i]) for i in range(3))
        lp[:, :, j] = l - .5*q + PX + PC[j]
    lp -= lp.max((1, 2), keepdims=True); p = np.exp(lp); p /= p.sum((1, 2), keepdims=True)
    pc = (p*GC).sum(2); x = (pc*GX).sum(1)/pc.sum(1)
    return (x, p) if post else x

def nota(v, x):
    e = x-v["x0"]; L = 100*np.expm1(v["c"]*e*e)
    return L.mean(), L.std()/math.sqrt(len(e)), 100*np.expm1(np.sqrt((e*e).mean())), 100*(np.abs(e) < math.log(1.1)).mean()

def niveis(v, xs, pas, mins):
    K = len(xs); B = K*pas; m = int((mins*60/B-PAUSA)//TA)
    if m < 3: return None
    seq = np.concatenate([xs if q % 2 == 0 else xs[::-1] for q in range(pas)]); X = np.broadcast_to(seq, (len(v["x0"]), B)).copy(); ms = [m]*B
    return leitura(X, joga(v, X, ms), ms)

def psa(v, p):
    """PSA do app, com a regra dele e, depois, a mesma partida lida pela leitura bayesiana"""
    from otimizar_exato import t975
    n = p["n"]; N = len(v["x0"]); ms = [k for k in n for _ in range(4)]; B = len(ms); _, e, u = cov(ms)
    X = np.zeros((N, B)); Y = np.zeros((N, B)); c = np.zeros(N); s2 = np.zeros(N); gm = 0; b = 0
    for r, nd in enumerate(n):
        W = p["Ws"][r]; ys = {"A": [], "B": []}
        for l in ("ABBA" if r % 2 == 0 else "BAAB"):
            X[:, b] = c+(W/2 if l == "B" else -W/2)
            Y[:, b] = v["c"]*(X[:, b]-v["x0"])**2+v["ap"]*e[b]+v["lin"]*u[b]+v["r"].standard_normal(N)*math.sqrt(SA**2/nd+SB**2)
            ys[l].append(Y[:, b]); b += 1
        k = math.sqrt(nd/24)
        for l in "AB":
            q = np.array(ys[l])*k; s2 += ((q-q.mean(0))**2).sum(0); gm += 1
        gl = gm+p["gl0"]; se = np.sqrt((s2+p["gl0"]*.088**2)/gl)/k
        d = np.mean(ys["B"], 0)-np.mean(ys["A"], 0); c = c-np.clip(d/(p["gam"]*t975(gl)*se), -1, 1)*p["ks"][r]*W
    return c, leitura(X, Y, ms)

if __name__ == "__main__":
    import json
    mins = float(sys.argv[1]); N = int(sys.argv[2]) if len(sys.argv) > 2 else 6000
    p = json.load(open({13.42: "psa_largo_13.42_cert.json", 27.38: "psa_largo_27.38_cert.json"}[mins]))["desenho"]
    for fator, nome in ((1, "curva do estudo (0,07)"), (2.5, "a medida nele (0,18)"), (7.7, "a suposta antes (0,55)")):
        print(f"\n== {mins} min, {nome}")
        def show(n, x, v): a = nota(v, x); print(f"  {n:44s} perda {a[0]:.3f}% +-{a[1]:.3f}  erro {a[2]:5.1f}%  dentro de 10% {a[3]:3.0f}%", flush=True)
        v = verdade(N, fator, 5); show("sem testar: 1130 eDPI para todos", np.full(N, MU), v); show("sem testar: 775 eDPI", np.zeros(N), v)
        a, b = psa(v, p); show("PSA do app", a, v); show("PSA do app, leitura nova", b, v)
        R = []
        for lo, hi in ((300, 2000), (300, 4200), (250, 5000), (200, 6400), (150, 8500)):
            for K in (2, 3, 5, 7):
                for pas in (2, 4, 8, 12):
                    v = verdade(N, fator, 5); x = niveis(v, np.linspace(math.log(lo/774.6), math.log(hi/774.6), K), pas, mins)
                    if x is not None: R.append((nota(v, x)[0], f"{K} sens {lo}-{hi} x{pas}", x, v))
        R.sort(key=lambda o: o[0])
        for o in R[:4]: show(o[1], o[2], o[3])
        show("melhor em 300-2000: "+[o for o in R if "300-2000" in o[1]][0][1], *[o for o in R if "300-2000" in o[1]][0][2:])
