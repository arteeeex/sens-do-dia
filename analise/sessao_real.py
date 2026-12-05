"""Le um JSON de sessao exportado pelo app e mede, nos dados reais:
ruido por alvo, tendencia (aprendizado/cansaco) e qual NOTA do alvo separa melhor as sens
(tempo ate o kill, tempo ate o 1o dano, erro da mira no 1o tiro, acerto, ...).
Uso: python sessao_real.py <sessao.json>
"""
import json, sys, math
import numpy as np
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
LIM = 2.5

def notas(x):
    xy = x["xy"]; am = x["am"]
    t = min(x["t"], LIM)
    dano = [z for z in xy if z[8] and z[8] > 0]
    t1 = min(dano[0][0] / 1000, LIM) if dano else LIM
    erro1 = math.hypot(xy[0][1], xy[0][2]) if xy else np.nan
    erro_med = np.mean([math.hypot(z[1], z[2]) for z in xy[:3]]) if xy else np.nan
    acerto = np.mean([1.0 if z[7] else 0.0 for z in xy]) if xy else 0.0
    # tempo ate a mira chegar a 1 grau da cabeca (trajetoria quadro a quadro)
    tm = LIM
    for z in am:
        if math.hypot(z[1], z[2]) < 1.0:
            tm = z[0] / 1000; break
    tiro1 = xy[0][0] / 1000 if xy else LIM
    return {"ln_t": math.log(t), "ln_t1dano": math.log(t1), "ln_erro1": math.log(erro1 + 0.05),
            "ln_erro3": math.log(erro_med + 0.05), "acerto": -acerto, "ln_mira1grau": math.log(max(tm, 0.05)),
            "ln_tiro1": math.log(max(tiro1, 0.05)), "timeout": float(x["timeout"])}

def main():
    s = json.load(open(sys.argv[1], encoding="utf-8"))["sessao"]
    linhas = []
    for i, b in enumerate(s["blocos"]):
        if b["tipo"] != "medida": continue
        for j, x in enumerate(b["duelos"]):
            if x.get("adapt"): continue
            r = notas(x); r.update(bloco=i, x=b["x"], rod=b["rodada"], lado=b["lado"], sit=x["sit"], e=x["e"], ordem=j)
            linhas.append(r)
    import pandas as pd
    P = pd.DataFrame(linhas)
    print(f"{len(P)} alvos medidos, {P.bloco.nunique()} blocos, sens (ln, rel. a sens0):",
          sorted(P.groupby('bloco').x.first().round(3).unique()))
    nomes = ["ln_t", "ln_t1dano", "ln_tiro1", "ln_mira1grau", "ln_erro1", "ln_erro3", "acerto", "timeout"]
    # efeito da situacao (o mesmo 'sit' repete entre blocos?) e da sens: regressao por minimos quadrados
    sit_rep = P.groupby("sit").size()
    print(f"situacoes repetidas: {int((sit_rep > 1).sum())} de {len(sit_rep)}")
    E = pd.get_dummies(P["e"], dtype=float).to_numpy()
    xs = P["x"].to_numpy(); bl = P["bloco"].to_numpy(float)
    res = {}
    for n in nomes:
        y = P[n].to_numpy(float); ok = np.isfinite(y)
        X = np.column_stack([E, xs, xs ** 2, bl])[ok]; yy = y[ok]
        b, *_ = np.linalg.lstsq(X, yy, rcond=None)
        r = yy - X @ b; dof = len(yy) - X.shape[1]
        s2 = r @ r / dof
        cov = np.linalg.inv(X.T @ X) * s2
        k = E.shape[1]
        bx, bxx = b[k], b[k + 1]
        # F do efeito da sens (linear + quadratico) e onde fica o minimo
        V = cov[k:k + 2, k:k + 2]; bb = b[k:k + 2]
        F = bb @ np.linalg.solve(V, bb) / 2
        xm = -bx / (2 * bxx) if bxx > 0 else np.nan
        # erro do minimo pelo metodo delta
        g = np.array([-1 / (2 * bxx), bx / (2 * bxx ** 2)]) if bxx > 0 else np.array([np.nan, np.nan])
        se_xm = math.sqrt(g @ V @ g) if bxx > 0 else np.nan
        res[n] = dict(F=F, curv_t=bxx / math.sqrt(V[1, 1]), xm=xm, se=se_xm, ruido=math.sqrt(s2), tend=b[k + 2] / math.sqrt(cov[k + 2, k + 2]))
        sens = 0.4 * math.exp(xm) if np.isfinite(xm) else float('nan')
        print(f"{n:13s} ruido {math.sqrt(s2):.3f} | F(sens) {F:6.2f} | curvatura t {res[n]['curv_t']:+.2f} | "
              f"melhor sens {sens:.4f} (+-{100*se_xm if np.isfinite(se_xm) else float('nan'):.1f}% ) | tendencia por bloco t {res[n]['tend']:+.2f}")
    # por rodada: diferenca B-A em ln t e em ln t1dano
    print("\nrodada: diferenca B - A (positivo = A melhor), em z")
    for rd in sorted(P.rod.unique()):
        Q = P[P.rod == rd]
        lin = []
        for n in ("ln_t", "ln_t1dano", "ln_tiro1", "ln_erro1"):
            a = Q[Q.lado == "A"][n]; bq = Q[Q.lado == "B"][n]
            dd = bq.mean() - a.mean(); se = math.sqrt(a.var() / len(a) + bq.var() / len(bq))
            lin.append(f"{n} {dd:+.3f} (z {dd/se:+.2f})")
        xa = Q[Q.lado == 'A'].x.iloc[0]; xb = Q[Q.lado == 'B'].x.iloc[0]
        print(f"  {rd}: A {0.4*math.exp(xa):.4f} B {0.4*math.exp(xb):.4f} | " + " | ".join(lin))
    # correlacao entre as notas (residuos)
    print("\ncorrelacao ln_t x ln_t1dano:", round(np.corrcoef(P.ln_t, P.ln_t1dano)[0, 1], 3),
          "| ln_t x ln_erro1:", round(np.corrcoef(P.ln_t, P.ln_erro1)[0, 1], 3))
    print("tempo do 1o tiro mediana", round(float(np.exp(P.ln_tiro1.median())), 3), "s | 1o dano mediana",
          round(float(np.exp(P.ln_t1dano.median())), 3), "s | 1o dano antes do limite:", round(float((P.ln_t1dano < math.log(LIM) - 1e-9).mean()), 3))

main()
