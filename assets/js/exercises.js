/* Centro de Exercícios Práticos */
(async () => {
  FL.chrome("exercicios.html");
  const app = document.getElementById("app");
  const idx = await FL.json("content/exercises/index.json");
  const { modules } = await FL.json("content/modules/modules.json");
  const lessons = modules.flatMap(m => m.lessons.map(l => Object.assign({ mod: m.id }, l)));
  const LN = Object.fromEntries(lessons.map(l => [l.id, l]));
  const LVL = { iniciante: "Iniciante", intermedio: "Intermédio", avancado: "Avançado" };
  const KIND = { click: "Identificação visual", level: "Marcação de níveis", zone: "Marcação de zonas", decision: "Análise de cenário", trade: "Simulação de operação" };
  const st = () => FL.P.get();
  const F = { mod: "", aula: FL.qs("aula") || "", lvl: "", sym: "", tf: "", est: "" };
  const uniq = k => [...new Set(idx.map(e => e[k]))].sort();
  const stateOf = id => { const s = st().ex[id]; return !s ? "todo" : s.best === "ok" ? (s.repeat ? "repeat" : "ok") : "repeat"; };
  const filtered = () => idx.filter(e => (!F.aula || e.lesson === F.aula) && (!F.mod || LN[e.lesson].mod === F.mod) && (!F.lvl || e.level === F.lvl) &&
    (!F.sym || e.sym === F.sym) && (!F.tf || e.tf === F.tf) && (!F.est || stateOf(e.id) === F.est));

  function list() {
    history.replaceState(null, "", "exercicios.html" + (F.aula ? `?aula=${F.aula}` : ""));
    const opts = (arr, cur, lab = x => x) => arr.map(v => `<option value="${v}" ${v === cur ? "selected" : ""}>${lab(v)}</option>`).join("");
    const L = filtered();
    app.innerHTML = `<h1>Centro de Exercícios</h1><p class="muted">Todos os exercícios usam gráficos históricos reais. Observa, marca directamente no gráfico, submete e compara com a referência. Não há perguntas teóricas.</p>
    <div class="ex-layout"><aside class="filters card" style="padding:1rem">
      <div><label>Módulo</label><select data-f="mod"><option value="">Todos</option>${opts(modules.map(m => m.id), F.mod, id => modules.find(m => m.id === id).title)}</select></div>
      <div><label>Tema (aula)</label><select data-f="aula"><option value="">Todos — combinar temas</option>${opts(lessons.map(l => l.id), F.aula, id => `${LN[id].n}. ${LN[id].title}`)}</select></div>
      <div><label>Dificuldade</label><select data-f="lvl"><option value="">Todas</option>${opts(Object.keys(LVL), F.lvl, k => LVL[k])}</select></div>
      <div><label>Instrumento</label><select data-f="sym"><option value="">Todos</option>${opts(uniq("sym"), F.sym)}</select></div>
      <div><label>Timeframe</label><select data-f="tf"><option value="">Todos</option>${opts(uniq("tf"), F.tf)}</select></div>
      <div><label>Estado</label><select data-f="est"><option value="">Todos</option>${opts(["todo", "ok", "repeat"], F.est, k => ({ todo: "Por fazer", ok: "Concluídos correctamente", repeat: "A repetir" })[k])}</select></div>
      <button class="btn primary" id="rnd">🎲 Exercício aleatório</button><div class="small muted">${L.length} exercícios no filtro</div></aside>
      <div><div class="ex-list">${L.map(e => { const s = st().ex[e.id];
        return `<a class="card ex-item" href="?id=${e.id}${F.aula ? `&aula=${F.aula}` : ""}"><div class="r"><span class="pill">${LN[e.lesson].n}. ${KIND[e.kind]}</span><span class="pill ${e.level === "iniciante" ? "l1" : e.level === "intermedio" ? "l2" : "l3"}">${LVL[e.level]}</span></div>
          <b>${e.title}</b><span class="small muted">${e.sym} · ${e.tf} · ${e.date}</span>
          ${s ? `<span class="state ${s.best === "ok" && !s.repeat ? "ok" : s.best === "partial" ? "partial" : "fail"}">${s.best === "ok" && !s.repeat ? "✓ Correcto" : "↻ A repetir"} · ${s.attempts} tentativa(s)</span>` : `<span class="state soft">Por fazer</span>`}</a>`; }).join("") || `<div class="card empty">Nenhum exercício com estes filtros.</div>`}</div></div></div>`;
    app.querySelectorAll("[data-f]").forEach(s => s.onchange = () => { F[s.dataset.f] = s.value; list(); });
    app.querySelector("#rnd").onclick = () => { const p = pickRandom(); if (p) location.href = `?id=${p}${F.aula ? `&aula=${F.aula}` : ""}`; };
  }
  function pickRandom(exclude) {
    const L = filtered().filter(e => e.id !== exclude); if (!L.length) return null;
    const fresh = L.filter(e => stateOf(e.id) !== "ok"); const pool = fresh.length ? fresh : L; // evita repetir o que já está correcto
    return pool[Math.floor(Math.random() * pool.length)].id;
  }

  // ------------------------------------------------------------------ jogador
  async function play(id) {
    const E = await FL.json(`content/exercises/${id}.json`), d = E.digits, fp = p => (+p).toFixed(d);
    const lesson = LN[E.lesson]; document.title = `${E.title} · ForexLab`;
    let marks = [], answer = null, trade = { dir: 0, entry: null, sl: null, tp: null }, submitted = false;
    app.innerHTML = `<a href="exercicios.html${F.aula ? `?aula=${F.aula}` : ""}" class="soft small">← Lista de exercícios</a>
      <div style="display:flex;flex-wrap:wrap;gap:.4rem;align-items:center;margin:.4rem 0"><span class="pill">Aula ${lesson.n} · ${lesson.title}</span><span class="pill">${KIND[E.kind]}</span><span class="pill ${E.level === "iniciante" ? "l1" : E.level === "intermedio" ? "l2" : "l3"}">${E.levelLabel}</span></div>
      <h1 style="margin-bottom:.2rem">${E.title}</h1>
      <div class="ex-meta"><span><b>Instrumento</b>${E.meta.name}</span><span><b>Timeframe</b>${E.tf}</span><span><b>Última vela visível</b>${E.date}</span><span><b>Fuso</b>${E.meta.tz}</span><span><b>Fonte</b>${E.meta.source}</span></div>
      <div class="player"><div><div class="callout">${E.prompt}</div>${E.htf ? `<div class="soft small mono" style="margin:.2rem 0">MACRO · ${E.htf.tf} — só velas já fechadas</div><div id="fxh"></div><div class="soft small mono" style="margin:.6rem 0 .2rem">MICRO · ${E.tf} — execução</div>` : ""}<div id="fx" class="tall"></div><div id="corr"></div></div>
        <aside class="card panel" id="side"></aside></div>`;
    const ch = FxChart(document.getElementById("fx"), { digits: d, caption: `${E.meta.name} · ${E.tf}`, view: E.cut + 4 });
    ch.setCandles(E.candles, E.cut); ch.setAnn("ctx", E.context || []);
    let chH = null;
    if (E.htf) { const el = document.getElementById("fxh"); el.style.height = matchMedia("(max-width:720px)").matches ? "230px" : "300px";
      chH = FxChart(el, { digits: d, caption: `${E.meta.name} · ${E.htf.tf} (contexto)`, view: E.htf.cut + 4 }); chH.setCandles(E.htf.candles, E.htf.cut); chH.setAnn("ctx", E.htf.ann || []); }
    const side = document.getElementById("side");
    const drawMarks = () => ch.setAnn("student", marks.concat(tradeShapes()));
    function tradeShapes() {
      if (E.kind !== "trade") return [];
      return [["entry", "Entrada"], ["sl", "Stop"], ["tp", "Alvo"]].filter(([k]) => trade[k] != null).map(([k, l]) => ({ type: "hline", price: trade[k], i1: E.cut - 8, label: `Tu: ${l}` }));
    }
    const tools = {
      click: () => `<h3>Marcar no gráfico</h3><p class="small muted">Clica numa vela. Podes alterar a marcação clicando noutra.</p><button class="btn on" data-m="click">✛ Clicar vela</button>`,
      level: () => `<h3>Linhas horizontais</h3><p class="small muted">Clica no gráfico à altura do preço. Necessárias: <b>${E.ref.levels.length}</b>.</p><button class="btn on" data-m="hline">― Linha horizontal</button><div id="lv" class="small" style="margin-top:.5rem"></div>`,
      zone: () => `<h3>Desenhar zona</h3><p class="small muted">Arrasta no gráfico para desenhar o rectângulo (preço superior e inferior). Um novo desenho substitui o anterior.</p><button class="btn on" data-m="zone">▭ Rectângulo</button>`,
      decision: () => `<h3>Decisão</h3><div class="opts">${E.ref.options.map((o, i) => `<label><input type="radio" name="dec" value="${i}"><span>${o}</span></label>`).join("")}</div>`,
      trade: () => `<h3>Operação hipotética</h3><div class="toolbar"><button class="btn" data-dir="1">▲ Compra</button><button class="btn" data-dir="-1">▼ Venda</button></div>
        <div class="tradebox">${[["entry", "Entrada"], ["sl", "Stop Loss"], ["tp", "Take Profit"]].map(([k, l]) => `<span>${l}</span><input type="number" step="${Math.pow(10, -d)}" data-k="${k}"><button class="btn sm" data-pick="${k}" title="Definir clicando no gráfico">⌖</button>`).join("")}</div>
        <div id="rr" class="small muted" style="margin-top:.4rem"></div><p class="small soft">⌖ = clica no botão e depois no gráfico ao nível desejado.</p>`
    };
    side.innerHTML = tools[E.kind]() + `<div class="toolbar" style="margin-top:1rem"><button class="btn" id="clr">Limpar</button><button class="btn primary" id="sub">Submeter análise</button></div>
      <p class="small soft">O desenvolvimento posterior do preço só é revelado depois de submeteres.</p>`;
    const startMode = () => {
      if (E.kind === "click") ch.setMode("click", s => { marks = [s]; drawMarks(); });
      if (E.kind === "level") ch.setMode("hline", s => { marks.push(Object.assign(s, { label: "Tu" })); if (marks.length > E.ref.levels.length + 2) marks.shift(); lvList(); drawMarks(); });
      if (E.kind === "zone") ch.setMode("zone", s => { marks = [Object.assign(s, { label: "Tu" })]; drawMarks(); });
    };
    const lvList = () => { const el = document.getElementById("lv"); if (el) el.innerHTML = marks.map((m, i) => `<div>Linha ${i + 1}: <span class="mono">${fp(m.price)}</span> <button class="btn sm ghost" data-rm="${i}">✕</button></div>`).join(""); };
    startMode();
    side.addEventListener("change", e => { if (e.target.name === "dec") answer = +e.target.value;
      if (e.target.dataset.k) { trade[e.target.dataset.k] = e.target.value === "" ? null : +e.target.value; rr(); drawMarks(); } });
    side.addEventListener("click", e => {
      const t = e.target.closest("button"); if (!t || submitted) return;
      if (t.dataset.rm) { marks.splice(+t.dataset.rm, 1); lvList(); drawMarks(); }
      if (t.dataset.dir) { trade.dir = +t.dataset.dir; side.querySelectorAll("[data-dir]").forEach(b => b.classList.toggle("on", b === t)); rr(); }
      if (t.dataset.pick) { const k = t.dataset.pick; t.classList.add("on");
        ch.setMode("hline", s => { trade[k] = +s.price.toFixed(d); side.querySelector(`[data-k="${k}"]`).value = trade[k]; t.classList.remove("on"); ch.setMode(null); rr(); drawMarks(); }); }
      if (t.id === "clr") { marks = []; trade = { dir: 0, entry: null, sl: null, tp: null }; side.querySelectorAll("input").forEach(i => { if (i.type === "radio") i.checked = false; else i.value = ""; });
        side.querySelectorAll("[data-dir]").forEach(b => b.classList.remove("on")); answer = null; lvList(); rr(); drawMarks(); }
      if (t.id === "sub") submit();
    });
    function rr() { const el = document.getElementById("rr"); if (!el) return; const { entry, sl, tp, dir } = trade;
      if ([entry, sl, tp].some(v => v == null) || !dir) return el.textContent = "Define direcção, entrada, stop e alvo.";
      const risk = (entry - sl) * dir, rew = (tp - entry) * dir;
      el.innerHTML = risk <= 0 ? `<span style="color:var(--bad)">O stop está do lado errado da entrada.</span>` : rew <= 0 ? `<span style="color:var(--bad)">O alvo está do lado errado da entrada.</span>` : `Relação risco/retorno: <b>${(rew / risk).toFixed(2)}R</b>`; }

    function submit() {
      const ready = { click: () => marks.length > 0, level: () => marks.length >= E.ref.levels.length, zone: () => marks.length > 0, decision: () => answer != null,
        trade: () => trade.dir && [trade.entry, trade.sl, trade.tp].every(v => v != null) }[E.kind]();
      if (!ready) return alert("Completa a tua análise antes de submeter.");
      submitted = true; ch.setMode(null);
      const g = grade(); FL.P.recordEx(E.id, g.grade);
      ch.setCut(E.candles.length); ch.fitAll(); ch.setAnn("ref", E.refAnn || []);
      if (chH) { chH.setCut(E.htf.candles.length); chH.fitAll(); }
      let sim = null;
      if (E.kind === "trade") { sim = simulate(E.candles, E.cut, trade.dir, trade.entry, trade.sl, trade.tp); }
      const corr = document.getElementById("corr");
      const head = { ok: "✓ Correcto", partial: "◐ Parcialmente correcto", fail: "✗ A rever" }[g.grade];
      corr.innerHTML = `<div class="fig-tools" style="margin-top:.6rem"><button class="btn sm on" data-l="student">A minha análise</button><button class="btn sm on" data-l="ref">Referência</button><button class="btn sm on" data-l="fut">Desenvolvimento posterior</button><span class="sp"></span>${FL.legend(["student", ...new Set((E.refAnn || []).map(a => a.role))])}</div>
        <div class="result ${g.grade}"><h4>${head}</h4><ul>${g.items.map(x => `<li>${x}</li>`).join("")}</ul></div>
        <div class="card panel"><h3>Explicação</h3><p>${E.explain}</p>
          ${E.outcome ? `<p><b>Desenvolvimento posterior (referência):</b> ${E.outcome}</p>` : ""}
          ${sim ? `<p><b>A tua operação hipotética:</b> ${simText(sim)} <span class="soft small">(não entra na avaliação — avalia-se a aplicação das regras, não o resultado)</span></p>` : ""}
          <h3>Critérios utilizados</h3><ul class="small">${E.criteria.map(c => `<li>${c}</li>`).join("")}</ul>
          <h3>Outras interpretações aceitáveis</h3><p class="small">${E.kind === "trade" && E.htf ? "No V3 a execução pode ser no FVG ou no Order Block deixado pela perna do CHoCH; ambos são aceites. Stops um pouco mais largos além do ponto protegido também são válidos." : ALT[E.kind]}</p></div>
        <div class="toolbar"><button class="btn" id="again">↻ Repetir exercício</button><button class="btn" id="hide">Ocultar solução</button><button class="btn primary" id="nextEx">Próximo cenário ▶</button></div>`;
      if (sim) FL.P.addSim({ at: Date.now(), ex: E.id, sym: E.meta.name, dir: trade.dir, res: sim.result });
      corr.addEventListener("click", e => {
        const b = e.target.closest("button"); if (!b) return;
        if (b.dataset.l) { const on = !b.classList.contains("on"); b.classList.toggle("on", on);
          if (b.dataset.l === "fut") { ch.setCut(on ? E.candles.length : E.cut); ch.fitAll(); } else ch.show(b.dataset.l, on); }
        if (b.id === "again") play(E.id);
        if (b.id === "hide") { ch.show("ref", false); ch.setCut(E.cut, true); corr.querySelectorAll(".result,.panel").forEach(x => x.style.display = "none"); corr.querySelectorAll("[data-l]").forEach(x => x.classList.toggle("on", x.dataset.l === "student")); }
        if (b.id === "nextEx") { const n = pickRandom(E.id); location.href = n ? `?id=${n}${F.aula ? `&aula=${F.aula}` : ""}` : "exercicios.html"; }
      });
      side.querySelectorAll("button,input").forEach(x => { if (x.id !== "clr") x.disabled = true; });
      side.querySelector("#clr").disabled = true;
    }

    function grade() {
      const r = E.ref, items = []; let g = "fail";
      if (E.kind === "click") {
        const m = marks[0].i, dist = Math.min(...r.targets.map(t => Math.abs(t - m)));
        if (dist <= r.tol) { g = "ok"; items.push(`Marcaste a vela certa${dist ? ` (a ${dist} vela(s), dentro da tolerância de ±${r.tol})` : ""}.`); }
        else if (dist <= r.tol + 2) { g = "partial"; items.push(`A tua marcação está a ${dist} velas da referência (tolerância ±${r.tol}). Confere a regra: ${r.any ? "qualquer swing interno do quadrante" : "a vela exacta definida no enunciado"}.`); }
        else items.push(`A tua marcação está a ${dist} velas da referência mais próxima. Observa a marcação de referência no gráfico.`);
        items.push(`Tolerância aplicada: ±${r.tol} vela(s) (${E.levelLabel.toLowerCase()}).`);
      }
      if (E.kind === "level") {
        let ok = 0, part = 0; const used = new Set();
        r.levels.forEach((L, k) => {
          let best = null, bd = 1e9; marks.forEach((m, j) => { if (!used.has(j) && Math.abs(m.price - L) < bd) { bd = Math.abs(m.price - L); best = j; } });
          if (best != null) used.add(best);
          const tag = r.levels.length > 1 ? `Nível ${k + 1} (${fp(L)})` : `Nível de referência ${fp(L)}`;
          if (bd <= r.tol) { ok++; items.push(`✓ ${tag}: a tua linha está a ${fp(bd)} — dentro da tolerância (${fp(r.tol)}).`); }
          else if (bd <= 2 * r.tol) { part++; items.push(`◐ ${tag}: diferença de ${fp(bd)}, acima da tolerância (${fp(r.tol)}).`); }
          else items.push(`✗ ${tag}: nenhuma linha tua próxima (diferença ${fp(bd)}).`);
        });
        if (marks.length > r.levels.length) items.push(`Marcaste ${marks.length} linhas; eram pedidas ${r.levels.length}. As linhas a mais foram ignoradas.`);
        g = ok === r.levels.length ? "ok" : ok + part > 0 ? "partial" : "fail";
      }
      if (E.kind === "zone") {
        const z = r.zones[0], m = marks[0], top = Math.max(m.top, m.bot), bot = Math.min(m.top, m.bot);
        const inter = Math.max(0, Math.min(top, z.top) - Math.max(bot, z.bot)), cov = inter / (z.top - z.bot), ratio = (top - bot) / (z.top - z.bot);
        items.push(`A tua zona cobre ${(cov * 100).toFixed(0)}% da zona de referência (${fp(z.bot)} – ${fp(z.top)}).`);
        items.push(`A tua zona tem ${ratio.toFixed(1)}× a altura da referência${ratio > 2.5 ? " — demasiado larga: perde precisão para a entrada e o stop" : ""}.`);
        g = cov >= r.minOverlap && ratio <= 2.5 ? "ok" : cov >= 0.25 ? "partial" : "fail";
      }
      if (E.kind === "decision") {
        g = answer === r.answer ? "ok" : "fail";
        items.push(g === "ok" ? `Decisão correcta: “${r.options[r.answer]}”.` : `Escolheste “${r.options[answer]}”. A decisão segundo a metodologia é “${r.options[r.answer]}”.`);
      }
      if (E.kind === "trade") {
        const t = trade, tol = r.tol; let pts = 0; const slL = r.slLabel || (r.tps ? "ponto protegido do micro" : "extremo da captura");
        const chk = (c, okTxt, badTxt) => { if (c) pts++; items.push((c ? "✓ " : "✗ ") + (c ? okTxt : badTxt)); return c; };
        const dirOk = chk(t.dir === r.dir, `Direcção correcta (${r.dir > 0 ? "compra" : "venda"}, no sentido do MSS).`, `Direcção: a referência é ${r.dir > 0 ? "compra" : "venda"}, no sentido do MSS.`);
        chk(t.entry >= r.poi.bot - tol && t.entry <= r.poi.top + tol, `Entrada dentro/junto do POI (${r.poi.src}: ${fp(r.poi.bot)} – ${fp(r.poi.top)}).`, `Entrada fora do POI (${r.poi.src}: ${fp(r.poi.bot)} – ${fp(r.poi.top)}).`);
        chk(t.dir > 0 ? (t.sl < r.ext && t.sl > r.ext - 4 * tol) : (t.sl > r.ext && t.sl < r.ext + 4 * tol), `Stop no ${slL} (${fp(r.ext)}).`, `Stop: deve ficar no ${slL} (${fp(r.ext)}), nem dentro da zona nem demasiado longe.`);
        const tps = r.tps || [r.eq, ...r.erl], tpTol = r.tpTol || tol * 1.5;
        const rrS = (t.tp - t.entry) / (t.entry - t.sl); const tpOk = (r.tpMinR ? rrS >= r.tpMinR - 0.2 : tps.some(x => Math.abs(t.tp - x) <= tpTol)) && (t.tp - t.entry) * t.dir > 0;
        chk(tpOk, r.tpLabel ? `Alvo: ${r.tpLabel} ✓` : r.tps ? `Alvo no macro: ERL do quadrante H4 (${fp(tps[0])}).` : `Alvo num nível da metodologia (50% ${fp(r.eq)} ou ERL).`,
          r.tpLabel ? `Alvo: ${r.tpLabel}.` : r.tps ? `Alvo: no modelo macro→micro usa a ERL do quadrante H4 (${fp(tps[0])}), não um nível do micro.` : `Alvo: usa o 50% do quadrante (${fp(r.eq)}) em reversões ou a ERL em continuações.`);
        const loc = r.eq == null ? true : t.dir > 0 ? t.entry <= r.eq : t.entry >= r.eq;
        if (r.eq == null) { pts++; items.push("✓ Localização: o modelo FVG do V7 não usa o filtro dos 50% — só exige que seja a favor do fluxo."); } else chk(loc, `Entrada do lado certo do 50% (${t.dir > 0 ? "discount" : "premium"}).`, `Localização: ${t.dir > 0 ? "compras abaixo" : "vendas acima"} do 50% (${fp(r.eq)}).`);
        g = dirOk && pts === 5 ? "ok" : dirOk && pts >= 3 ? "partial" : "fail";
        items.push(`Tolerância de preço aplicada: ${fp(tol)}.`);
      }
      return { grade: g, items };
    }
  }
  const ALT = {
    click: "Com outro parâmetro de swing (2 ou 5 velas) a marcação pode deslocar-se 1–2 velas; por isso há tolerância. Em casos com dois extremos quase iguais, ambos são aceitáveis se respeitarem a regra.",
    level: "Traçar o quadrante pelos fechos em vez dos pavios desloca ligeiramente os níveis; diferenças dentro da tolerância são equivalentes.",
    zone: "Há quem marque o Order Block só pelo corpo da vela ou o FVG até ao fecho; zonas que cubram a referência sem a exceder em mais de 2,5× são aceites.",
    decision: "Se escolheste outra opção, verifica se a tua leitura usou o mesmo quadrante: com um quadrante de outro timeframe a classificação pode mudar. A referência usa o timeframe indicado.",
    trade: "O autor admite execução directa no POI ou à espera de nova confirmação (V1, 10:38), e alvo no 50% ou na ERL; ambos são aceites. Stops ligeiramente mais largos para além do extremo também são válidos."
  };
  function simulate(c, start, dir, entry, sl, tp) {
    let filled = null;
    for (let i = start; i < c.length; i++) { const [, o, h, l] = c[i];
      if (filled == null) { if (l <= entry && entry <= h) { filled = i; if ((dir > 0 && l <= sl) || (dir < 0 && h >= sl)) return { result: "stop", amb: true }; } continue; }
      const hs = dir > 0 ? l <= sl : h >= sl, ht = dir > 0 ? h >= tp : l <= tp;
      if (hs && ht) return { result: "stop", amb: true }; if (hs) return { result: "stop" }; if (ht) return { result: "alvo" }; }
    return { result: filled == null ? "nao_activada" : "em_aberto" };
  }
  const simText = s => ({ alvo: "atingiu o alvo.", stop: "atingiu o stop" + (s.amb ? " (stop e alvo na mesma vela: regra conservadora)." : "."), nao_activada: "a entrada nunca foi activada.", em_aberto: "ficou em aberto no período disponível." })[s.result];

  const id = FL.qs("id");
  if (id) { if (FL.qs("aula")) F.aula = FL.qs("aula"); play(id).catch(() => app.innerHTML = `<div class="empty">Exercício não encontrado. <a href="exercicios.html">Ver lista</a></div>`); }
  else if (FL.qs("aleatorio")) { const p = pickRandom(); if (p) location.replace(`?id=${p}${F.aula ? `&aula=${F.aula}` : ""}`); else list(); }
  else list();
})();
