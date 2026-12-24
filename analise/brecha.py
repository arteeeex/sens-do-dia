"""Da para fechar a brecha dos mundos de efeito muito forte sem estragar os outros? Uso: python brecha.py"""
import json
import aberta as ab
from ataque_aberta import C
from busca_formato import nota
p = json.load(open("final_13.42_R5.json"))
nomes = ["mundo do estudo, dias novos", "mundo livre, dias novos", "estudo, melhor em qualquer lugar", "idem, efeito x7,7", "mundo antigo (3 formas)", "antigo, forma reta", "antigo, forma ingreme", "antigo, efeito menor"]
print("ordem:", [n[:22] for n in nomes])
for t, L, h in (("atual", ab.mistura(), None), ("forma .03 peso .1", ab.mistura(forma=((.006, .9), (.03, .1))), None), ("forma .03 peso .25", ab.mistura(forma=((.006, .75), (.03, .25))), None), ("abertura h.15 .4-1.05", ab.mistura(), .15), ("as duas", ab.mistura(forma=((.006, .9), (.03, .1))), .15)):
    ab.LEIT = L; q = dict(p, h=h, gmin=.4, gmax=1.05) if h else p
    print(f"{t:22s}", " ".join(f"{nota(C[n](), ab.simular(q, C[n]()))[0]:.3f}" for n in nomes), flush=True)
