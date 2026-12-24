"""A leitura do app (leitura.js) da o mesmo que a do simulador (aberta.py)? Uso: python conferir_js.py"""
import json, math, os, subprocess, tempfile
import numpy as np
import aberta as ab, formatos_pop as fp
r = np.random.default_rng(3); casos = []
for c in range(60):
    R = int(r.integers(1, 5)); rod = [0]*6; n0 = int(r.integers(8, 25)); ms = [n0]*6; z = list(np.array([-1.3, r.uniform(-.3, .5), 1.3])[[0, 1, 2, 2, 1, 0]])
    for k in range(1, R):
        a, b = sorted(r.uniform(-1.3, 1.4, 2)); n = int(r.integers(8, 30)); rod += [k]*4; ms += [n]*4; z += [a, b, b, a] if k % 2 else [b, a, a, b]
    z = np.array(z); ms = np.array(ms, float); y = r.uniform(.03, .5)*(z-r.uniform(-1, .7))**2+r.normal(0, .15, len(z)); T = ms.sum()+r.integers(0, 100); fr = (np.cumsum(ms)-ms/2)/T
    ss, gl = ab.GL0*ab.SA**2, ab.GL0
    for i in range(len(z)):
        for j in range(i+1, len(z)):
            if rod[i] == rod[j] and z[i] == z[j]: ss += (y[i]-y[j])**2/2*ms[i]; gl += 1
    x, m, P = ab.ler(z[None], y[None], rod, ms, fr, np.array([max(ss/gl, .1)]), True); casos.append(dict(obs=[dict(z=float(a), x=float(a), y=float(b), n=float(n), rod=int(q)) for a, b, n, q in zip(z, y, ms, rod)], T=float(T), x=float(x[0]), m=m[0].tolist()))
f = os.path.join(tempfile.gettempdir(), "casos_leitura.json"); json.dump(casos, open(f, "w"))
js = """const fs=require('fs');global.window=global;const src=fs.readFileSync(process.argv[1],'utf8');(0,eval)(src);const C=JSON.parse(fs.readFileSync(process.argv[2]));let a=0,b=0;
for(const c of C){const r=Leitura.ajustar(c.obs,c.T);a=Math.max(a,Math.abs(r.z-c.x));c.m.forEach((v,i)=>{b=Math.max(b,Math.abs(v-r.media[i]))})}console.log(C.length+' dias: maior diferenca na sens '+a.toExponential(1)+', nos coeficientes '+b.toExponential(1));"""
print(subprocess.run(["node", "-e", js, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "app", "js", "leitura.js"), f], capture_output=True, text=True))
