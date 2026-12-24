"""Curva sens x tempo de 13 jogadores (NVIDIA, arXiv 2203.12050, Fig. 6), lida dos vetores do PDF.
Uso: python curvas_nvidia.py <MeanCompTime.pdf>  -> nvidia_curvas.json"""
import json, math, sys
import numpy as np, pymupdf
sys.stdout.reconfigure(encoding="utf-8")
p = pymupdf.open(sys.argv[1])[0]
rot = {w[4]: ((w[0]+w[2])/2, (w[1]+w[3])/2) for w in p.get_text("words")}
yv = [.4,.5,.6,.7,.8,.9]; cy = np.polyfit([rot[f"{v:.1f}"][1] for v in yv], yv, 1)
J = []
for g in p.get_drawings():
    it = g["items"]
    if g["type"] == "s" and len(it) in (5, 6) and it[0][0] == "l":
        pts = [(i[1].x, i[1].y) for i in it] + [(it[-1][2].x, it[-1][2].y)]
        J.append(dict(media=len(it) == 5, edpi=[.225*2**((a-87.5)/((538.3-87.5)/5))*25.4/.022 for a, b in pts][::-1],
                      t=[float(np.polyval(cy, b)) for a, b in pts][::-1]))
json.dump(J, open("nvidia_curvas.json", "w"), indent=1)
R = []
for j in J:
    e, t = np.array(j["edpi"]), np.array(j["t"]); x, y = np.log(e/1039), np.log(t); o = []
    for hi in (9000, 4300):
        m = e <= hi; c = np.polyfit(x[m], y[m], 2)
        o.append((c[0], 1039*math.exp(-c[1]/(2*c[0])) if c[0] > 0 else np.nan, (y[m]-np.polyval(c, x[m])).std()))
    print("MEDIA" if j["media"] else "jog  ", [round(float(v), 3) for v in t], "| tudo curva %.3f fundo %5.0f res %.3f" % o[0], "| ate 4156 curva %.3f fundo %5.0f" % o[1][:2])
    if not j["media"]: R.append(o)
R = np.array(R)
for k, n in ((0, "tudo"), (1, "ate 4156")):
    b = R[:, k, 1]; print(n, "curva media %.3f mediana %.3f dp %.3f | fundo mediano %.0f 10-90%% %s dp(ln) %.2f" % (R[:, k, 0].mean(), np.median(R[:, k, 0]), R[:, k, 0].std(), np.nanmedian(b), np.nanpercentile(b, [10, 90]).round(), np.nanstd(np.log(b))))
