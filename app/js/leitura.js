// Leitura da curva inteira (modo achar do zero, nona revisao, 24/12/2026; decima, 29/12/2026).
// ln(tempo) = curva(z) + rodada + aquecimento/cansaco + bloco + alvo, com z = ln(eDPI / 1039).
// curva(z) = b1 z + b2 z^2 + b3 z^3 + b4 z^4. O ponto de partida dos b vem de 13 jogadores medidos em 7 sens
// cada (Boudaoud, Spjut e Kim, "Mouse Sensitivity in First-person Targeting Tasks", arXiv 2203.12050; ajuste em
// analise/populacao.py). A forca da curva na pessoa e livre (de 0,4 a 9 vezes a do estudo) e o lugar da melhor sens
// tem duas hipoteses de peso igual: parecida com a deles ou em qualquer lugar da faixa (senao quem tem sens incomum
// seria puxado para o meio: ataque_aberta.py).
// Sens do dia = ponto mais baixo da curva media depois dos dados: e o que minimiza a perda esperada.
// Mesma conta de analise/aberta.py (ler). Nada vem de dias anteriores.
(function (global) {
  'use strict';
  const REF = 1039;                                   // eDPI de 40 cm/360 (0,9 grau por mm no estudo)
  const MU = [0, 0.0689, -0.0106, 0];                 // inclinacao parte de 0 (analise/certificar_leitura.py)
  const SD = [0.0282, 0.0206, 0.003, 0.003], LOCAL = [0.0282, 0.09];
  const SA = 0.845, SB = 0.052, SDIF = 0.42, GL0 = 8; // ruido por alvo e por bloco (testes reais), diferenca entre situacoes
  // alvo que esgota os 2,5 s demoraria mais do que isso: valer 5 s da a nota que melhor enxerga a sens (analise/valor_esgotado.py, nota_nova.py)
  const ESGOTADO = 5;
  // o mesmo alvo volta em todos os blocos da rodada e fica mais rapido a cada vez: -0,113 +-0,05 por ln da vez
  // (4 testes reais, analise/esgotou.py). Sem descontar, a sens que abre a rodada parece pior do que e.
  const REP = [-0.113, 0.05];
  const HIP = [];                                     // hipoteses: forca x lugar
  for (let i = 0; i < 5; i++) {
    const l = Math.log(0.4) + (Math.log(9) - Math.log(0.4)) * i / 4, k = Math.exp(l);
    for (const loc of LOCAL) HIP.push({ k, sd: [loc * k, SD[1] * k, SD[2] * k, SD[3] * k], pe: -0.5 * Math.pow((l - Math.log(1.4)) / 0.6, 2) });
  }
  const Z0 = Math.log(250 / REF), Z1 = Math.log(4200 / REF), NG = 241;
  const GRADE = Array.from({ length: NG }, (_, i) => Z0 + (Z1 - Z0) * i / (NG - 1));
  const bas = (z) => [z, z * z, z * z * z, z * z * z * z];
  const GB = GRADE.map(bas);
  const dot = (a, b) => a.reduce((s, v, i) => s + v * b[i], 0);

  function inversa(A) {                               // Gauss-Jordan com pivo; devolve tambem ln|det|
    const n = A.length, M = A.map((r, i) => r.concat(r.map((_, j) => (i === j ? 1 : 0))));
    let ld = 0;
    for (let c = 0; c < n; c++) {
      let p = c;
      for (let i = c + 1; i < n; i++) if (Math.abs(M[i][c]) > Math.abs(M[p][c])) p = i;
      const t = M[c]; M[c] = M[p]; M[p] = t;
      const d = M[c][c]; ld += Math.log(Math.abs(d));
      for (let j = 0; j < 2 * n; j++) M[c][j] /= d;
      for (let i = 0; i < n; i++) {
        if (i === c || !M[i][c]) continue;
        const f = M[i][c];
        for (let j = 0; j < 2 * n; j++) M[i][j] -= f * M[c][j];
      }
    }
    return { inv: M.map((r) => r.slice(n)), ld };
  }
  function cholesky(A) {
    const n = A.length, L = A.map((r) => r.map(() => 0));
    for (let i = 0; i < n; i++) for (let j = 0; j <= i; j++) {
      let s = A[i][j];
      for (let k = 0; k < j; k++) s -= L[i][k] * L[j][k];
      L[i][j] = i === j ? Math.sqrt(Math.max(s, 1e-18)) : s / L[j][j];
    }
    return L;
  }

  // obs: [{ z, y, n, rod, x }] na ordem jogada; total: alvos previstos no teste inteiro
  function ajustar(obs, total) {
    const B = obs.length, feitos = obs.reduce((s, o) => s + o.n, 0), T = Math.max(total || 0, feitos);
    // ruido por alvo do dia: a mesma sens repetida na mesma rodada, com os mesmos alvos
    let ss = GL0 * SA * SA, gl = GL0;
    for (let i = 0; i < B; i++) for (let j = i + 1; j < B; j++) {
      if (obs[i].rod === obs[j].rod && Math.abs(obs[i].x - obs[j].x) < 1e-9) { ss += Math.pow(obs[i].y - obs[j].y, 2) / 2 * (obs[i].n + obs[j].n) / 2; gl++; }
    }
    const s2 = Math.max(ss / gl, 0.1), a = SA * SA / s2;
    let ac = 0;
    const e = [], u = [];
    for (const o of obs) { const f = (ac + o.n / 2) / T; ac += o.n; e.push(Math.exp(-4 * f)); u.push(f - 0.5); }
    const vez = obs.map((p, i) => Math.log(1 + obs.slice(0, i).filter((q) => q.rod === p.rod).length));
    const S = obs.map((p, i) => obs.map((q, j) => 4 + (p.rod === q.rod ? SDIF * SDIF / Math.sqrt(p.n * q.n) : 0)
      + 0.0225 * e[i] * e[j] + 0.0064 * u[i] * u[j] + REP[1] * REP[1] * vez[i] * vez[j] + (i === j ? SA * SA / p.n + SB * SB : 0)));
    const W = inversa(S).inv, H = obs.map((o) => bas(o.z)), y = obs.map((o, i) => o.y - REP[0] * vez[i]);
    const WH = [0, 1, 2, 3].map((k) => W.map((l) => a * l.reduce((s, v, j) => s + v * H[j][k], 0)));
    const A = [0, 1, 2, 3].map((i) => [0, 1, 2, 3].map((k) => H.reduce((s, h, j) => s + h[i] * WH[k][j], 0)));
    const h = [0, 1, 2, 3].map((k) => dot(WH[k], y));
    const comps = HIP.map(({ k, sd, pe }) => {
      const q = sd.map((v) => 1 / (v * v)), mu = MU.map((v) => v * k);
      const { inv: V, ld } = inversa(A.map((l, r) => l.map((v, c) => v + (r === c ? q[r] : 0))));
      const g = h.map((v, r) => v + q[r] * mu[r]), m = V.map((l) => dot(l, g));
      const lp = 0.5 * dot(g, m) - 0.5 * ld - sd.reduce((s, v) => s + Math.log(v), 0) - 0.5 * q.reduce((s, v, r) => s + v * mu[r] * mu[r], 0) + pe;
      return { k, m, V, lp };
    });
    const mx = Math.max(...comps.map((c) => c.lp));
    const tot = comps.reduce((s, c) => s + Math.exp(c.lp - mx), 0);
    comps.forEach((c) => { c.p = Math.exp(c.lp - mx) / tot; });
    const media = [0, 1, 2, 3].map((r) => comps.reduce((s, c) => s + c.p * c.m[r], 0));
    let melhor = 0, vm = Infinity;
    GB.forEach((b, i) => { const v = dot(b, media); if (v < vm) { vm = v; melhor = i; } });
    return { z: GRADE[melhor], media, comps, sigma: Math.sqrt(s2), gl, pares: gl - GL0 };
  }

  // incerteza: sorteia curvas possiveis depois dos dados
  function incerteza(aj, N, r) {
    const gauss = () => Math.sqrt(-2 * Math.log(1 - r())) * Math.cos(2 * Math.PI * r());
    const Ls = aj.comps.map((c) => cholesky(c.V)), otimos = [], soma = new Float64Array(NG);
    const curvas = [];
    for (let n = 0; n < N; n++) {
      let u = r(), k = 0;
      while (k < aj.comps.length - 1 && u >= aj.comps[k].p) { u -= aj.comps[k].p; k++; }
      const g = [gauss(), gauss(), gauss(), gauss()], b = aj.comps[k].m.map((m, i) => m + dot(Ls[k][i], g));
      const f = GB.map((h) => dot(h, b)), mn = Math.min(...f);
      otimos.push(GRADE[f.indexOf(mn)]);
      for (let i = 0; i < NG; i++) soma[i] += Math.exp(f[i] - mn) - 1;
      curvas.push(f);
    }
    otimos.sort((a, b) => a - b);
    const q = (p) => otimos[Math.min(N - 1, Math.floor(p * N))];
    const perda = Array.from(soma, (v) => v / N);
    const im = GRADE.indexOf(aj.z);
    // banda: quanto cada sens fica mais lenta que a sens do dia (media, 10% e 90%)
    const dif = GRADE.map((_, i) => { const d = curvas.map((f) => Math.exp(f[i] - f[im]) - 1).sort((a, b) => a - b); return { m: d.reduce((s, v) => s + v, 0) / N, lo: d[Math.floor(0.1 * N)], hi: d[Math.floor(0.9 * N)] }; });
    return { z95: [q(0.025), q(0.975)], z80: [q(0.1), q(0.9)], perda, perdaAqui: perda[im], dif };
  }

  function observar(s, pesos) {
    const obs = [];
    for (const r of s.rodadas || []) {
      const bls = r.blocos.map((i) => s.blocos[i]);
      if (!bls.every((b) => b.feito)) break;
      for (const b of bls) {
        const y = Stats.notaBloco(b, s.deck, pesos, ESGOTADO), n = b.duelos.filter((d) => !d.adapt && d.slot >= 0 && !d.invalido && d.t != null).length;
        if (isFinite(y) && n) obs.push({ z: Math.log(s.sens0 * s.dpi / REF) + b.x, x: b.x, y, n, rod: r.n });
      }
    }
    return obs;
  }
  function totalAlvos(s) {
    const p = s.psa.aberta, n = s.protocolo.duelosPorRodada;
    let t = 0;
    for (let i = 0; i < Math.max(s.rodadasAlvo, s.rodadas.length); i++) t += (i === 0 ? 2 * p.z.length : 4) * (n[i] || s.protocolo.duelosExtra);
    return t;
  }
  const paraX = (s, z) => z - Math.log(s.sens0 * s.dpi / REF);
  // centro (em x) depois das rodadas fechadas
  function centro(s, pesos) { return paraX(s, ajustar(observar(s, pesos), totalAlvos(s)).z); }
  function completa(s, pesos, N) {
    const obs = observar(s, pesos), aj = ajustar(obs, totalAlvos(s)), inc = incerteza(aj, N || 3000, Stats.rng(20261224));
    const fz = (iv) => iv.map((z) => paraX(s, z));
    // faixa que rende igual: perda esperada ate meio ponto acima da menor
    const mn = Math.min(...inc.perda), ok = GRADE.filter((_, i) => inc.perda[i] <= mn + 0.005);
    return { obs, aj, inc, x: paraX(s, aj.z), ic95: fz(inc.z95), ic80: fz(inc.z80), igual: fz([ok[0], ok[ok.length - 1]]), grade: GRADE };
  }
  global.Leitura = { ajustar, incerteza, observar, centro, completa, GRADE, REF, bas, edpi: (z) => REF * Math.exp(z) };
})(window);
