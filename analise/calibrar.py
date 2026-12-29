"""As faixas de 80% e 95% que o app mostra pegam a melhor sens 80% e 95% das vezes? Usa o leitura.js. Uso: python calibrar.py [dias] [desenhos...]"""
import json, os, subprocess, sys, tempfile
import numpy as np
import aberta as ab, formatos_pop as fp
from formatos_pop import G
N = int(sys.argv[1]) if len(sys.argv) > 1 else 250; aq = os.path.dirname(os.path.abspath(__file__))
js = """const fs=require('fs');global.window=global;(0,eval)("var Stats={};"+fs.readFileSync(process.argv[1],'utf8'));const C=JSON.parse(fs.readFileSync(process.argv[2]));
function rng(s){return()=>{s=(s+0x6D2B79F5)>>>0;let t=s;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296}}
let a=0,b=0,w=[],f={firme:[0,0],razoavel:[0,0],aberta:[0,0]};C.forEach((c,i)=>{const aj=Leitura.ajustar(c.obs,c.T),u=Leitura.incerteza(aj,800,rng(i+1)),e=.013;const o8=c.o>=u.z80[0]-e&&c.o<=u.z80[1]+e;a+=o8;b+=c.o>=u.z95[0]-e&&c.o<=u.z95[1]+e;const l=Math.exp(u.z80[1]-u.z80[0]);w.push(l);const k=l<=1.4?'firme':l<=1.9?'razoavel':'aberta';f[k][0]++;f[k][1]+=Math.abs(aj.z-c.o)});
w.sort((x,y)=>x-y);console.log('80%: pega '+(100*a/C.length).toFixed(0)+'% | 95%: pega '+(100*b/C.length).toFixed(0)+'% | largura mediana da de 80% x'+w[w.length>>1].toFixed(2)+' | '+Object.entries(f).map(([k,v])=>k+' '+(100*v[0]/C.length).toFixed(0)+'% dos dias, erro medio '+(v[0]?(100*(Math.exp(v[1]/v[0])-1)).toFixed(0):'-')+'%').join(', '))"""
for arq in sys.argv[2:] or ("final_7_R3", "final_13.42_R5", "final_20.4_R6", "final_27.38_R7"):
    p = json.load(open(arq+".json"))
    for nome, v in (("estudo", ab.mundo(N, 9100)), ("livre", ab.mundo_livre(N, 9200))):
        c, X, Y, rod, ms = ab.simular(p, v, True); o = G[fp.f(v, G[None]).argmin(1)]
        f = os.path.join(tempfile.gettempdir(), f"calib_{arq}.json"); json.dump([dict(o=float(o[i]), T=float(ms.sum()), obs=[dict(z=float(X[i, j]), x=round(float(X[i, j]), 9), y=float(Y[i, j]), n=float(ms[j]), rod=int(rod[j])) for j in range(len(ms))]) for i in range(N)], open(f, "w"))
        r = subprocess.run(["node", "-e", js, os.path.join(aq, "..", "app", "js", "leitura.js"), f], capture_output=True, text=True, encoding="utf-8"); print(arq, nome, r.stdout.strip() or r.stderr[-400:], flush=True)
