"""Roda o otimizar_livre.py com a simulacao CALIBRADA pela sessao real exportada (sessao_real.py).
Tempo por alvo e ruido medidos; a curvatura entra com a INCERTEZA da medida: cada dia simulado sorteia
a escala da curva de uma log-normal com media 1,98 e desvio relativo 55% (0,555 +- 0,307 contra o
0,28 suposto), em vez de apostar num valor so. Com REAL_CURVA_FIXA=x usa um valor so.
Uso: python otimizar_real.py <duracao> [N] --de arquivo.json --orcamento <minutos reais> --saida arquivo.json
Os outros argumentos vao direto para o otimizar_livre.py.
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import concorrentes_rodada as cr
T_DUELO = float(os.environ.get("REAL_T_DUELO", "2.015"))     # 1,565 s ate o kill (com o limite) + 0,45 s de espera
ESC_RUIDO = float(os.environ.get("REAL_ESC_RUIDO", "1.308"))  # 0,497 / 0,38
MEDIA_C, CV_C = 1.98, 0.553                                  # 0,555 / 0,28 e 0,307 / 0,555
FIXA = os.environ.get("REAL_CURVA_FIXA")
_cache = {}


def escala_curva(N):
    if FIXA:
        return float(FIXA)
    if N not in _cache:
        sl = math.sqrt(math.log(1 + CV_C ** 2))
        _cache[N] = MEDIA_C * np.exp(np.random.default_rng(31337 + N).normal(-sl * sl / 2, sl, N))
    return _cache[N]


_orig = cr.simular_v


def simular_real(p, s, cansaco=True, t_duelo=T_DUELO, t_pausa=6.0, escala_ruido=ESC_RUIDO, escala_curva=None, adapta=None):
    ec = escala_curva_de(s) if escala_curva is None else escala_curva
    return _orig(p, s, cansaco=cansaco, t_duelo=t_duelo, t_pausa=t_pausa, escala_ruido=escala_ruido, escala_curva=ec, adapta=adapta)


def escala_curva_de(s):
    return escala_curva(len(s.x0))


cr.simular_v = simular_real
if __name__ == "__main__":
    import otimizar_livre  # noqa: E402  (importa o simular_v ja trocado)
    otimizar_livre.main()
