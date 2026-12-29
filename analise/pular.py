"""Alvo que ja esgotou nas duas sens da rodada: jogar de novo ou pular (contando as repeticoes como esgotadas)?
Alvo a alvo, A B B A, com dificuldade do alvo, ruido e repeticao medidos. Informacao = (sinal/ruido)^2 do contraste B-A.
Uso: python pular.py [teste.json]   (com o teste, confere o modelo e mede o tempo que teria sobrado)"""
import json, sys, math, numpy as np
sys.stdout.reconfigure(encoding="utf-8"); r = np.random.default_rng(5); N = 400000; L25, V, ESP = math.log(2.5), math.log(5), .45
SIT, RU, REP = .55, .745, -.118; mu = L25-.496*math.hypot(SIT, RU)+.09   # +.09: a media ja inclui as repeticoes mais rapidas
M, Z = r.normal(0, SIT, N), r.standard_normal((N, 4))*RU; vz = np.log(1+np.arange(4)); lado = np.array([-1, 1, 1, -1])
def joga(D, Z=Z, regra=None):   # D: quanto a sens de cima e mais lenta (ln), dividido pelos dois lados
    y = mu+M[:, None]+Z+REP*vz+lado*D/2; out = y > L25; s = np.where(out, V, y); t = np.where(out, 2.5, np.exp(np.minimum(y, L25)))+ESP
    if regra:
        p = regra(out); s = np.where(p, V, s); t = np.where(p, 0, t)
    return s@lado/2, t.sum(1), out
ambos = lambda o: np.repeat((o[:, 0] & o[:, 1])[:, None], 4, 1) & np.array([0, 0, 1, 1], bool)
def nota(D, regra, h=.04):
    a, b = joga(D+h, regra=regra)[0], joga(D-h, regra=regra)[0]; c, t, _ = joga(D, regra=regra); sl = (a-b).mean()/(2*h)
    return sl, c.std(), t.mean(), c.mean()
o = joga(0)[2]; print(f"modelo: esgota {o.mean():.0%} | nas 4 vezes {o.all(1).mean():.0%} | nas 2 primeiras {(o[:, 0]&o[:, 1]).mean():.0%}")
for D in (0, .15, .4):
    a, b = nota(D, None), nota(D, ambos)
    print(f"sens de cima {math.exp(D)-1:+.0%} mais lenta: hoje {a[2]:.2f} s por alvo -> pulando {b[2]:.2f} ({b[2]/a[2]-1:+.1%}) | informacao x{(b[0]/b[1])**2/(a[0]/a[1])**2:.3f} | por segundo x{(b[0]/b[1])**2/(a[0]/a[1])**2*a[2]/b[2]:.3f} | sinal {b[0]/a[0]:.3f} | contraste {a[3]:+.3f} -> {b[3]:+.3f}")
for arq in sys.argv[1:]:
    s = json.load(open(arq, encoding="utf-8"))["sessao"]; seg = 0; tot = 0; volta = [0, 0]
    for q in s["rodadas"]:
        bl = [{d["slot"]: d for d in s["blocos"][i]["duelos"]} for i in q["blocos"]]; m = len(bl)//2
        for k in bl[0]:
            v = [b[k] for b in bl]; tot += sum(min(2.5, d["t"])+ESP for d in v)
            if all(d["timeout"] for d in v[:m]): seg += sum(min(2.5, d["t"])+ESP for d in v[m:]); volta[0] += sum(not d["timeout"] for d in v[m:]); volta[1] += m
    print(f"{arq[-15:-5]}: pularia {volta[1]} de {sum(len(b['duelos']) for b in s['blocos'])} alvos, {seg:.0f} s de {tot:.0f} ({seg/tot:.0%}); {volta[0]} deles teriam morrido na repeticao")
