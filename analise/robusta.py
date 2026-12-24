"""Leitura mais solta e abertura que se ajusta: perda no mundo do estudo e no mundo livre. Uso: python robusta.py <etapa> [N]"""
import json, sys, numpy as np, time
import aberta as ab, formatos_pop as fp
from busca_formato import nota
N = int(sys.argv[2]) if len(sys.argv) > 2 else 2500; p0 = json.load(open("aberta_13.42_K3_R3.json")); q = json.load(open("psa_largo_13.42_cert.json"))["desenho"]; A, B = ab.mundo(N, 301), ab.mundo_livre(N, 302)
def dois(p): return [nota(v, ab.simular(p, v)) for v in (A, B)]
def diz(n, r): print(f"{n:44s} estudo {r[0][0]:.3f}% | livre {r[1][0]:.3f}% (erro {r[1][2]:.0f}%) | media {(r[0][0]+r[1][0])/2:.4f}", flush=True)
if sys.argv[1] == "leitura":
    diz("PSA do app", [nota(v, fp.psa(dict(v, r=np.random.default_rng(1)), q)[0]) for v in (A, B)]); diz("960 fixo", [nota(v, np.full(N, -.08)) for v in (A, B)])
    for n, k in (("so a do estudo (a que quebrou)", dict(loc=((.0282, 1),), forma=((.006, 1),))), ("local solto", dict(forma=((.006, 1),))), ("local e forma soltos", {}), ("local muito solto", dict(loc=((.0282, .3), (.09, .7)))), ("local solto .14", dict(loc=((.0282, .5), (.14, .5)))), ("forma .05", dict(forma=((.006, .6), (.05, .4))))):
        ab.LEIT = ab.mistura(**k); diz(n, dois(p0)); time.sleep(.1)
if sys.argv[1] == "abertura":
    for h in (.06, .1, .15, .22):
        for gm in (.3, .5, .7): diz(f"h {h} gmin {gm} gmax 1.3", dois(dict(p0, h=h, gmin=gm, gmax=1.3))); time.sleep(.05)
