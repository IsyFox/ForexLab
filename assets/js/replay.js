/* Market Replay — simulador com dados históricos (base M15; timeframes superiores agregados só com velas já reveladas). */
(async () => {
  FL.chrome("replay.html");
  const app = document.getElementById("app");
  const index = await FL.json("data/scenarios/index.json");
  const id = FL.qs("id");
  if (!id) {
    app.innerHTML = `<h1>Market Replay</h1><p class="muted">Recebes um gráfico real interrompido num momento do passado, sem saber o que aconteceu a seguir. Faz a tua análise inicial, depois avança vela a vela, marca níveis e zonas e simula operações. Tudo com dados históricos — sem ligação a corretoras.</p>
      <div class="toolbar"><button class="btn primary" id="rnd">🎲 Cenário aleatório</button></div>
      <div class="ex-list">${index.map(s => { const n = (FL.P.get().sims || []).filter(x => x.scen === s.id).length;
        return `<a class="card ex-item" href="?id=${s.id}"><b>${s.sym}</b><span class="small muted">Início ${s.start}</span><span class="pill">Base M15 · M30 · H1 · H4</span>${n ? `<span class="state ok">${n} operação(ões) simulada(s)</span>` : `<span class="state soft">Por fazer</span>`}</a>`; }).join("")}</div>`;
    app.querySelector("#rnd").onclick = () => location.href = "?id=" + index[Math.floor(Math.random() * index.length)].id;
    return;
  }
  const S = await FL.json(`data/scenarios/${id}.json`), base = S.candles, d = S.digits, fp = p => (+p).toFixed(d);
  const TF = { M15: 15, M30: 30, H1: 60, H4: 240 };
  let n = S.cut, maxRev = S.cut, tf = "M15", timer = null, speed = 1, analysed = false, drawings = [], order = null, history = [], tool = null;

  app.innerHTML = `<a href="replay.html" class="soft small">← Cenários</a><h1 style="margin-bottom:.2rem">Market Replay · ${S.sym}</h1>
    <div class="ex-meta"><span><b>Instrumento</b>${S.sym}</span><span><b>Interrompido em</b><span id="now">${S.cutDate}</span></span><span><b>Fuso</b>${S.meta.tz}</span><span><b>Fonte</b>${S.meta.source}</span></div>
    <div class="replay"><div>
      <div class="rp-controls"><span class="grp">${Object.keys(TF).map(t => `<button class="btn sm ${t === tf ? "on" : ""}" data-tf="${t}">${t}</button>`).join("")}</span>
        <span class="grp"><button class="btn sm" data-c="back" title="Recuar para rever">◀</button><button class="btn sm" data-c="fwd" title="Avançar uma vela M15">▶</button><button class="btn sm" data-c="play">▷ Reproduzir</button>
        <select id="spd" aria-label="Velocidade">${[1, 2, 4, 8].map(x => `<option value="${x}">${x}×</option>`).join("")}</select></span>
        <span class="grp"><button class="btn sm" data-t="hline">― Linha</button><button class="btn sm" data-t="trend">╱ Tendência</button><button class="btn sm" data-t="zone">▭ Zona</button><button class="btn sm" data-c="clear">Apagar desenhos</button></span>
        <button class="btn sm" data-c="reset">↺ Reiniciar</button></div>
      <div id="fx" class="tall"></div>
      <p class="small soft">Cada passo revela uma vela M15. Em M30/H1/H4 a última vela pode estar em formação: só usa informação já disponível naquele momento.</p></div>
    <aside><div class="card panel" id="ana"><h3>1 · Análise inicial</h3><p class="small muted">Antes de ver qualquer vela futura, regista a tua leitura.</p>
        <div class="opts">${["Viés comprador", "Viés vendedor", "Sem viés / aguardar"].map((o, i) => `<label><input type="radio" name="bias" value="${i}"><span>${o}</span></label>`).join("")}</div>
        <textarea id="notes" rows="3" style="width:100%;margin-top:.5rem" placeholder="Quadrante, liquidez, zonas de interesse…"></textarea>
        <button class="btn primary" id="anaBtn" style="margin-top:.5rem">Submeter análise inicial</button></div>
      <div class="card panel" style="margin-top:.8rem"><h3>2 · Operação simulada</h3>
        <div class="toolbar"><button class="btn sm" data-dir="1">▲ Compra</button><button class="btn sm" data-dir="-1">▼ Venda</button></div>
        <div class="tradebox">${[["entry", "Entrada"], ["sl", "Stop"], ["tp", "Alvo"]].map(([k, l]) => `<span>${l}</span><input type="number" step="${Math.pow(10, -d)}" data-k="${k}"><button class="btn sm" data-pick="${k}">⌖</button>`).join("")}</div>
        <div class="toolbar"><button class="btn sm primary" id="place">Colocar ordem</button><button class="btn sm" id="cancel">Cancelar/fechar</button></div>
        <div id="ostate" class="small muted">Sem ordem.</div>
        <p class="small soft">Sem spreads nem custos. Stop e alvo na mesma vela M15 = stop (regra conservadora).</p></div>
      <div class="card panel" style="margin-top:.8rem"><h3>3 · Revisão</h3><div class="toolbar"><button class="btn sm" id="notesBtn" disabled>Cenário comentado</button><button class="btn sm" id="revealBtn" disabled>Revelar desenvolvimento</button></div>
        <div id="cmt" class="notes"></div><h4 class="small" style="margin:.6rem 0 .2rem">Histórico de simulações</h4><div id="hist" class="hist"></div></div></aside></div>`;

  const ch = FxChart(document.getElementById("fx"), { digits: d, caption: `${S.sym} · M15`, view: 160 });
  const agg = (k, m) => { if (m === 15) return base.slice(0, k); const out = [], sec = m * 60; let cur = null;
    for (let i = 0; i < k; i++) { const [t, o, h, l, c] = base[i], b = Math.floor(t / sec) * sec;
      if (!cur || cur[0] !== b) { cur && out.push(cur); cur = [b, o, h, l, c]; } else { cur[2] = Math.max(cur[2], h); cur[3] = Math.min(cur[3], l); cur[4] = c; } }
    cur && out.push(cur); return out; };
  function render(keep = true) {
    const dat = agg(n, TF[tf]); ch.setCandles(dat, dat.length); if (!keep) ch.fit();
    ch.caption(`${S.sym} · ${tf}`); document.getElementById("now").textContent = fmt(base[n - 1][0]);
    ch.setAnn("draw", drawings);
    ch.setAnn("plan", order ? [["entry", "Entrada"], ["sl", "Stop"], ["tp", "Alvo"]].map(([k, l]) => ({ type: "hline", price: order[k], t1: order.t, role: k, label: `${l} ${fp(order[k])}` })) : []);
    document.querySelector('[data-c="fwd"]').disabled = !analysed || n >= base.length;
    document.querySelector('[data-c="play"]').disabled = !analysed;
    if (document.getElementById("cmt").dataset.on) comments();
  }
  const fmt = t => new Date(t * 1000).toISOString().slice(0, 16).replace("T", " ").replace(/(\d+)-(\d+)-(\d+)/, "$3/$2/$1");
  render(false);

  // conversão índice → tempo para desenhos persistirem entre timeframes
  const tOf = i => { const dat = ch.data, last = dat.length - 1; if (i <= last) return dat[Math.max(0, i)][0]; return dat[last][0] + (i - last) * TF[tf] * 60; };
  function setTool(t) {
    tool = tool === t ? null : t; document.querySelectorAll("[data-t]").forEach(b => b.classList.toggle("on", b.dataset.t === tool));
    if (!tool) return ch.setMode(null);
    ch.setMode(tool, s => {
      if (s.type === "hline") drawings.push({ type: "hline", price: s.price, t1: tOf(Math.max(0, ch.data.length - 60)), role: "structure", label: fp(s.price) });
      if (s.type === "zone") drawings.push({ type: "zone", t1: tOf(s.i1), t2: tOf(s.i2 + 30), top: s.top, bot: s.bot, role: "ob", label: "" });
      if (s.type === "line") drawings.push({ type: "line", t1: tOf(s.i1), t2: tOf(s.i2), p1: s.p1, p2: s.p2, role: "structure", label: "" });
      render();
    });
  }

  function step(k = 1) {
    for (let j = 0; j < k && n < base.length; j++) { n++; if (n > maxRev) { maxRev = n; checkOrder(base[n - 1]); } }
    render();
  }
  function checkOrder(c) {
    if (!order || order.closed) return; const [t, o, h, l] = c, dir = order.dir;
    if (!order.filled) { if (l <= order.entry && order.entry <= h) { order.filled = t; if ((dir > 0 && l <= order.sl) || (dir < 0 && h >= order.sl)) close("stop", t, true); } }
    else { const hs = dir > 0 ? l <= order.sl : h >= order.sl, ht = dir > 0 ? h >= order.tp : l <= order.tp;
      if (hs && ht) close("stop", t, true); else if (hs) close("stop", t); else if (ht) close("alvo", t); }
    ostate();
  }
  function close(res, t, amb) {
    order.closed = res; const r = res === "alvo" ? Math.abs(order.tp - order.entry) / Math.abs(order.entry - order.sl) : res === "stop" ? -1 : 0;
    const h = { scen: S.id, sym: S.sym, dir: order.dir, entry: order.entry, sl: order.sl, tp: order.tp, res, r: +r.toFixed(2), amb: !!amb, at: Date.now(), t };
    history.unshift(h); FL.P.addSim(h); hist(); clearInterval(timer); timer = null; document.querySelector('[data-c="play"]').textContent = "▷ Reproduzir";
  }
  function ostate() {
    const el = document.getElementById("ostate"); if (!order) return el.textContent = "Sem ordem.";
    el.innerHTML = order.closed ? `Fechada: <b>${order.closed === "alvo" ? "alvo atingido" : order.closed === "stop" ? "stop atingido" : "fechada manualmente"}</b>.` :
      order.filled ? `<b>Em curso</b> desde ${fmt(order.filled)}.` : `Ordem pendente (${order.dir > 0 ? "compra" : "venda"} a ${fp(order.entry)}).`;
  }
  function hist() { document.getElementById("hist").innerHTML = history.map(h => `<div>${h.dir > 0 ? "▲" : "▼"} ${fp(h.entry)} → <b style="color:var(${h.res === "alvo" ? "--ok" : h.res === "stop" ? "--bad" : "--muted"})">${h.res}</b> ${h.r ? `(${h.r > 0 ? "+" : ""}${h.r}R)` : ""}${h.amb ? " · regra conservadora" : ""}</div>`).join("") || `<span class="soft">Ainda sem operações.</span>`; }
  hist();
  function comments() {
    const el = document.getElementById("cmt"); el.dataset.on = 1;
    const vis = S.notes.filter(x => x.i < n);
    el.innerHTML = `<p class="soft">Leitura automática segundo os critérios do ForexLab, só até à vela actual:</p>` + (vis.map(x => `<p>${x.text}</p>`).join("") || `<p class="soft">Ainda não há eventos detectados após o ponto de interrupção.</p>`);
  }

  app.addEventListener("click", e => {
    const b = e.target.closest("button"); if (!b) return;
    if (b.dataset.tf) { tf = b.dataset.tf; document.querySelectorAll("[data-tf]").forEach(x => x.classList.toggle("on", x === b)); render(false); }
    if (b.dataset.t) setTool(b.dataset.t);
    const c = b.dataset.c;
    if (c === "fwd") step(n < maxRev ? 1 : 1);
    if (c === "back") { if (n > S.cut - 300 && n > 20) { n--; render(); } }
    if (c === "play") { if (timer) { clearInterval(timer); timer = null; b.textContent = "▷ Reproduzir"; } else { timer = setInterval(() => { if (n >= base.length) { clearInterval(timer); timer = null; } step(1); }, 600 / speed); b.textContent = "❚❚ Pausar"; } }
    if (c === "clear") { drawings = []; render(); }
    if (c === "reset" && confirm("Reiniciar o cenário? Os desenhos e a ordem actual são apagados.")) { n = S.cut; maxRev = S.cut; drawings = []; order = null; ostate(); render(false); }
    if (b.dataset.dir) { document.querySelectorAll("[data-dir]").forEach(x => x.classList.toggle("on", x === b)); }
    if (b.dataset.pick) { const k = b.dataset.pick; b.classList.add("on"); ch.setMode("hline", s => { document.querySelector(`[data-k="${k}"]`).value = (+s.price).toFixed(d); b.classList.remove("on"); ch.setMode(null); }); }
    if (b.id === "place") {
      const dir = +(document.querySelector("[data-dir].on")?.dataset.dir || 0), v = k => +document.querySelector(`[data-k="${k}"]`).value;
      const o = { dir, entry: v("entry"), sl: v("sl"), tp: v("tp") };
      if (!dir || !o.entry || !o.sl || !o.tp) return alert("Escolhe compra ou venda e define entrada, stop e alvo.");
      if ((o.entry - o.sl) * dir <= 0 || (o.tp - o.entry) * dir <= 0) return alert("Stop e alvo têm de estar dos lados correctos da entrada.");
      if (order && !order.closed) return alert("Já existe uma ordem activa.");
      order = Object.assign(o, { t: base[n - 1][0] }); ostate(); render();
    }
    if (b.id === "cancel" && order && !order.closed) { if (order.filled) close("manual", base[n - 1][0]); else order = null; ostate(); render(); }
    if (b.id === "anaBtn") {
      const bias = document.querySelector('[name="bias"]:checked'); if (!bias) return alert("Indica o teu viés antes de submeter.");
      analysed = true; document.getElementById("ana").innerHTML = `<h3>1 · Análise inicial</h3><p class="small">Registada: <b>${["Viés comprador", "Viés vendedor", "Sem viés"][bias.value]}</b>. ${FL.esc(document.getElementById("notes").value || "")}</p>`;
      document.getElementById("notesBtn").disabled = false; document.getElementById("revealBtn").disabled = false; render();
    }
    if (b.id === "notesBtn") comments();
    if (b.id === "revealBtn" && confirm("Revelar todo o desenvolvimento posterior? Uma ordem aberta será avaliada vela a vela até ao fim dos dados.")) { step(base.length - n); }
  });
  document.getElementById("spd").onchange = e => { speed = +e.target.value; if (timer) { clearInterval(timer); timer = setInterval(() => step(1), 600 / speed); } };
})();
