"""Ataques na busca aberta: mundos onde ela deveria quebrar (inclusive o antigo, onde o PSA foi otimizado).
Uso: python ataque_aberta.py <desenho.json> <psa_cert.json> [N]"""
import json, math, sys
import numpy as np
import aberta as ab, formatos_pop as fp, otimizar_exato as oe
from busca_formato import nota, ln
N = int(sys.argv[3]) if len(sys.argv) > 3 else 2500
L = ln(300), ln(2000)
def base(sem=7100): return ab.mundo(N, sem)
def antigo(tipos, esc, faixa=L):      # curvas supostas antes, melhor sens uniforme na faixa
    def m():
        v = base(); r = np.random.default_rng(5); x0 = r.uniform(*faixa, N); t = np.array(tipos)[np.arange(N) % len(tipos)]; k = esc*np.exp(r.normal(-.13, .5, N))
        v["fn"] = lambda x: k[:, None]*oe.curva(np.broadcast_to(x, (N, x.shape[1])), x0[:, None], t[:, None]); return v
    return m
def pop(forca, faixa=L):              # curva do estudo, mas a melhor sens em QUALQUER lugar de 300-2000
    def m():
        v = base(); r = np.random.default_rng(6); x0 = r.uniform(*faixa, N); k = .0689*forca*np.exp(r.normal(-.04, .3, N))
        v["fn"] = lambda x: k[:, None]*((x-x0[:, None])**2-.12*(x-x0[:, None])**3*(np.abs(x-x0[:, None]) < 2.5)); return v
    return m
def com(**kw):
    def m():
        v = base(); r = np.random.default_rng(8)
        for a, b in kw.items(): v[a] = b(r) if callable(b) else b
        return v
    return m
def p_psa(v):   # o PSA joga com a nota de sempre: limite de 2,5 s achata a curva x0,69 e o ruido por alvo e ,566
    w = dict(v, hab=.69*v["hab"], rui=v["rui"]*.566/fp.SA); w["fn"] = lambda x: .69*fp.f(v, x); return w
C = {"mundo do estudo, dias novos": base, "mundo livre, dias novos": lambda: ab.mundo_livre(N, 7300), "ruido x1,5": com(rui=np.full(N, 1.5)), "ruido x0,7": com(rui=np.full(N, .7)), "aprendizado forte (38%)": com(ap=np.full(N, .38)), "cansaco (+15% no fim)": com(lin=np.full(N, .15)),
     "habito forte (10% por ln)": com(hab=np.full(N, .10)), "habito forte em sens alta": com(hab=np.full(N, .10), xh=np.full(N, .7)), "estudo, melhor em qualquer lugar": pop(1), "idem, efeito x2,5": pop(2.5), "idem, efeito x7,7": pop(7.7),
     "mundo antigo (3 formas)": antigo([0, 1, 2], 1.98), "antigo, forma reta": antigo([3], 1.98), "antigo, forma ingreme": antigo([4], 1.98), "antigo, efeito menor": antigo([0, 1, 2], .5), "melhor acima de 2000": pop(2.5, (ln(2000), ln(3000)))}
if __name__ == "__main__":
    p = json.load(open(sys.argv[1])); q = json.load(open(sys.argv[2]))["desenho"]
    g = 0; print(f"{'cenario':34s} {'aberta':>8s} {'PSA':>8s} {'960 fixo':>8s}   erro aberta x PSA")
    for n, m in C.items():
        a = nota(m(), ab.simular(p, m())); b = nota(m(), fp.psa(p_psa(m()), q)[0]); c = nota(m(), np.full(N, -.08)); g += a[0] < b[0]
        print(f"{n:34s} {a[0]:7.3f}% {b[0]:7.3f}% {c[0]:7.3f}%   {a[2]:.0f}% x {b[2]:.0f}% {'' if a[0] < b[0] else '  << PSA ganha'}", flush=True)
    print(f"aberta ganha em {g} de {len(C)}")
