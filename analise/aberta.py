"""BUSCA ABERTA, igual ao app: rodada 1 = K sens espalhadas (ida e volta, mesmos alvos em todas); rodadas 2..R =
A B B A (B A A B nas pares) a +-g do melhor ponto da curva lida ate ali. Cada rodada tem alvos proprios (desvio
comum da rodada) e o ruido da pessoa e estimado nos blocos repetidos. Desenho p: z (sens da 1a), n1, g[], n[].
Uso: python aberta.py otimiza <min> <K> <R> [N] | python aberta.py nota <arquivo.json> <semente>"""
import json, math, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.stdout.reconfigure(encoding="utf-8")
import formatos_pop as fp
from formatos_pop import MU, SD, G, SB, TA, PAUSA
# 10a revisao (4 testes reais): alvo que esgota os 2,5 s vale 5 s (valor_esgotado.py); o limite achata a curva para ATEN do
# tamanho real; SA/SAW = ruido por alvo suposto pela leitura / do mundo; REP = queda por ln da vez que o alvo aparece na rodada (nota_nova.py)
SA, SAW, ATEN, REP, REPW = .845, .768, 0.954, (-0.113, .05), (-.118, .05)
from busca_formato import mundo as mundo0, nota, ln
SDIF, ZLO, ZHI, GL0 = .42, ln(270), ln(4300), 8       # SDIF: desvio entre situacoes, por alvo
GR = 4; GB = np.stack([G**(i+1) for i in range(GR)], -1); MUP = np.r_[0., MU[1:], 0.]   # b1 parte de 0 (certificar_leitura.py)
# leitura = mistura: forca da curva x quao incomum e a sens da pessoa (b1) x quao estranha e a forma (b3, b4)
def mistura(loc=((.0282, .5), (.09, .5)), forma=((.003, 1),), nk=5, kmax=9., cen=1.4, larg=.6):
    C = []
    for k in np.exp(np.linspace(math.log(.4), math.log(kmax), nk)):
        for l, pl in loc:
            for fo, pf in forma: C.append((k, np.r_[l, SD[1]*(1 if fo < .01 else 1.6), fo, fo]*k, math.log(pl*pf)-.5*((math.log(k)-math.log(cen))/larg)**2))
    return C
LEIT = mistura()
def mundo_livre(N, sem):   # a melhor sens em qualquer lugar de 300 a 2000, forca e forma sorteadas
    import otimizar_exato as oe
    v = mundo(N, sem); r = np.random.default_rng(sem+31); x0 = r.uniform(ln(300), ln(2000), N); t = r.integers(0, 5, N); k = .0689*np.exp(np.clip(r.normal(math.log(1.8), .8, N), math.log(.5), math.log(9))); cu = r.uniform(-.2, .1, N)
    def fn(x):
        d = x-x0[:, None]; y = np.where(np.abs(d) < 1.5, d*d+cu[:, None]*d**3, d*d+cu[:, None]*np.sign(d)*3.375)
        return k[:, None]*np.where(t[:, None] < 2, y, oe.curva(np.broadcast_to(x, d.shape), x0[:, None], np.array([0, 0, 1, 2, 3])[t][:, None])/.28)
    v["fn"] = fn; return v
def mundo(N, sem):
    v = mundo0(N, sem); r = np.random.default_rng(sem+7); v["rui"] = np.exp(r.normal(0, .22, N)); v["Z"] = r.standard_normal((N, 90)); v["Zr"] = r.standard_normal((N, 24)); v["rep"] = r.normal(*REPW, N); return v
def minutos(p): nb = len(p["z"])*2+4*len(p["n"]); return (nb*PAUSA+(len(p["z"])*2*p["n1"]+4*sum(p["n"]))*TA)/60
def ler(X, Y, rod, ms, frac, sig2, det=False):
    """sig2: variancia por alvo estimada (N). A escala do ruido entra dividindo tudo por ela (erro pequeno no bloco e na rodada)."""
    ms = np.asarray(ms, float); rod = np.asarray(rod); e = np.exp(-4*frac); u = frac-.5; rel = SA**2; vz = np.array([math.log(1+(rod[:i] == rod[i]).sum()) for i in range(len(rod))]); Y = Y-REP[0]*vz
    S = np.diag(rel/ms+SB**2)+4*np.ones((len(ms),)*2)+(rod[:, None] == rod)*SDIF**2/ms+.15**2*np.outer(e, e)+.08**2*np.outer(u, u)+REP[1]**2*np.outer(vz, vz)
    W = np.linalg.inv(S); H = np.stack([X**(i+1) for i in range(GR)], -1); WH = np.einsum("ij,njk->nik", W, H); a = (rel/sig2)[:, None]
    A = np.einsum("nij,nik->njk", H, WH)*a[:, None]; h = np.einsum("nb,nbk->nk", Y, WH)*a; L = []; M = []
    for k, sdp, pe in LEIT:
        q = 1/sdp**2; V = np.linalg.inv(A+np.diag(q)); g = h+q*k*MUP; m = np.einsum("nij,nj->ni", V, g)
        L.append(.5*(g*m).sum(1)+.5*np.log(np.linalg.det(V))-np.log(sdp).sum()-.5*(q*(k*MUP)**2).sum()+pe); M.append(m)
    L = np.array(L); P = np.exp(L-L.max(0)); P /= P.sum(0); m = np.einsum("en,enk->nk", P, np.array(M)); x = G[(m@GB.T).argmin(1)]
    return (x, m, P) if det else x
def simular(p, v, dados=False):
    N = len(v["q"]); K = len(p["z"]); plano = [(0, z, p["n1"]) for z in list(p["z"])+list(p["z"])[::-1]]+[(r+1, s*p["g"][r]*math.exp(s*p.get("as", 0)), n) for r, n in enumerate(p["n"]) for s in ((-1, 1, 1, -1) if r % 2 == 0 else (1, -1, -1, 1))]
    ms = np.array([a[2] for a in plano], float); rod = np.array([a[0] for a in plano]); fr = (np.cumsum(ms)-ms/2)/ms.sum(); e = np.exp(-4*fr); u = fr-.5; sig = v["rui"]*SAW
    ab_ = np.full(N, 1.2)
    X = np.empty((N, len(ms))); Y = np.empty_like(X); c = np.zeros(N); ss = np.full(N, GL0*SA**2); gl = GL0
    for r in range(rod[-1]+1):
        i = np.nonzero(rod == r)[0]; d = np.array([plano[j][1] for j in i]); X[:, i] = np.clip((c[:, None]+np.sign(d)*(ab_[:, None] if "h" in p else np.abs(d)) if r else d), ZLO, ZHI)
        Y[:, i] = ATEN*(fp.f(v, X[:, i])+v["hab"][:, None]*np.abs(X[:, i]-v["xh"][:, None])+v["rep"][:, None]*np.log(1+np.arange(len(i))))+v["ap"][:, None]*e[i]+v["lin"][:, None]*u[i]+v["Zr"][:, r:r+1]*SDIF/math.sqrt(ms[i[0]])+v["Z"][:, i]*np.sqrt((sig**2)[:, None]/ms[i]+SB**2)
        # pares repetidos da mesma sens na rodada: 1a: i e K*2-1-i; demais: (0,3) e (1,2)
        for a, b in ((j, len(i)-1-j) for j in range(len(i)//2)): ss = ss+(Y[:, i[a]]-Y[:, i[b]])**2/2*ms[i[0]]; gl += 1
        t = i[-1]+1; c, m_, _ = ler(X[:, :t], Y[:, :t], rod[:t], ms[:t], (np.cumsum(ms[:t])-ms[:t]/2)/ms.sum(), np.maximum(ss/gl, .1), True)
        if "h" in p: cu = m_[:, 1]+3*m_[:, 2]*c+6*m_[:, 3]*c*c; ab_ = np.clip(np.sqrt(p["h"]/np.maximum(cu, 1e-3)), p["gmin"], p["gmax"])
    return (c, X, Y, rod, ms) if dados else c
perda = lambda p, N, sem: nota(mundo(N, sem), simular(p, mundo(N, sem)))
def otimiza(p, mins, N, sem, voltas=4, passo=1., diz=False):
    V = mundo(N, sem); f = lambda q: nota(V, simular(q, V))[0]; b = f(p)
    def ajusta(q):   # mantem o tempo: joga a sobra na n1 e nos n
        k = (mins-minutos(q))*60/TA; tot = 2*len(q["z"])*q["n1"]+4*sum(q["n"]); s = (tot+k)/tot; q["n1"] *= s; q["n"] = [a*s for a in q["n"]]; return q
    for vo in range(voltas):
        mex = False
        for ch in [("z", i) for i in range(len(p["z"]))]+[("g", i) for i in range(len(p["g"]))]+[("n1", 0)]+[("n", i) for i in range(len(p["n"]))]:
            for sg in (1, -1):
                q = json.loads(json.dumps(p))
                if ch[0] == "z": q["z"][ch[1]] = float(np.clip(q["z"][ch[1]]+sg*.2*passo, ZLO, ZHI))
                elif ch[0] == "g": q["g"][ch[1]] = max(.2, q["g"][ch[1]]+sg*.2*passo)
                elif ch[0] == "n1": q["n1"] *= math.exp(sg*.3*passo)
                else: q["n"][ch[1]] *= math.exp(sg*.35*passo)
                q = ajusta(q); n = f(q)
                if n < b-1e-5: p, b, mex = q, n, True; break
            time.sleep(.02)
        if not mex: passo /= 2
    return p, b
txt = lambda p: f"1a: {' '.join(f'{1039*math.exp(a):.0f}' for a in p['z'])} ({p['n1']:.1f}) | g {' '.join(f'x{math.exp(a):.2f}' for a in p['g'])} | n {' '.join(f'{a:.1f}' for a in p['n'])}"
if __name__ == "__main__":
    if sys.argv[1] == "otimiza":
        mins, K, R = float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); N = int(sys.argv[5]) if len(sys.argv) > 5 else 2500
        nb = 2*K+4*(R-1); m = (mins*60-nb*PAUSA)/TA/nb; p = dict(z=list(np.linspace(ln(290), ln(4000), K)), n1=m, g=[1.2]*(R-1), n=[m]*(R-1)); t = time.time()
        p, b = otimiza(p, mins, N, 21); a = perda(p, 10000, 7001); print(f"{mins} min K{K} R{R}: perda {a[0]:.4f}% (95% {a[1]:.2f}) erro {a[2]:.1f}% ate10 {a[3]:.0f}% | {txt(p)} | {time.time()-t:.0f} s", flush=True)
        json.dump(p, open(f"aberta_{mins:g}_K{K}_R{R}.json", "w"))
