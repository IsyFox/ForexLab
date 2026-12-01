/* Aulas */
(async () => {
  FL.chrome("aulas.html");
  const app = document.getElementById("app");
  const { modules } = await FL.json("content/modules/modules.json");
  const all = modules.flatMap(m => m.lessons.map(l => Object.assign({ mod: m }, l)));
  const id = FL.qs("id") || FL.P.get().last || all[0].id;
  const k = all.findIndex(l => l.id === id); if (k < 0) { app.innerHTML = `<div class="empty">Aula não encontrada. <a href="index.html">Voltar ao início</a></div>`; return; }
  const meta = all[k], L = await FL.json(`content/lessons/${id}.json`);
  let examples = []; try { examples = await FL.json(`content/examples/${id}.json`); } catch (e) {}
  FL.P.setLast(id); document.title = `${L.title} · ForexLab`;
  const prev = all[k - 1], next = all[k + 1];
  const SECS = [["intro", "Introdução"], ["detalhe", "Explicação detalhada"], ["ilustracao", "Ilustração conceptual"], ["passos", "Formação passo a passo"],
    ["exemplos", "Exemplos históricos reais"], ["comparacao", "Comparação de cenários"], ["erros", "Erros comuns"], ["checklist", "Checklist de identificação"], ["pratica", "Aplicação prática"]];
  const ROLES = ["bull", "bear", "structure", "protected", "liquidity", "sweep", "eq", "premium", "discount", "ob", "fvg", "entry", "sl", "tp", "invalid"];
  const verdict = v => v === "ok" ? `<span class="verdict ok">✓ Válido</span>` : v === "bad" ? `<span class="verdict bad">✗ Inválido</span>` : `<span class="verdict neu">◆ Comparação</span>`;

  app.innerHTML = `<div class="lesson-layout">
   <aside class="side"><details class="sidebox" open><summary>Índice · Aula ${L.n} de ${all.length}</summary><a href="index.html" class="soft small">← Módulos</a><h4>Módulo ${meta.mod.n} · ${meta.mod.title}</h4>
     ${meta.mod.lessons.map(l => `<a href="aulas.html?id=${l.id}" class="${l.id === id ? "cur" : ""}"><span class="mono soft">${l.n}</span>${l.title}${FL.P.lessonDone(l.id) ? `<span class="ok">✓</span>` : ""}</a>`).join("")}
     <h4>Nesta aula</h4><div class="toc">${SECS.map(([a, t], i) => `<a href="#${a}"><span class="mono soft">6.${i + 1}</span>${t}</a>`).join("")}</div></details></aside>
   <article>
     <div class="soft small mono">AULA ${L.n} · ${L.level.toUpperCase()} · ${L.minutes} MIN</div>
     <h1>${L.title}</h1>
     <div class="ref">Fontes: ${L.sources.map(s => s.t === "0:00" ? `<a href="${s.url}" target="_blank" rel="noopener" title="${s.note}">${s.v} · transcrição (${s.note})</a>` : `<a href="${s.url}&t=${toSec(s.t)}s" target="_blank" rel="noopener" title="${s.note}">${s.v} ${s.t}</a>`).join(" · ")}</div>
     <section class="sec" id="intro"><h2><span class="no">6.1</span>Introdução</h2><div class="lead">${L.intro}</div></section>
     <section class="sec" id="detalhe"><h2><span class="no">6.2</span>Explicação detalhada</h2><div class="detail-grid">${L.detail.map(d => `<div class="card"><h4>${d.h}</h4><p>${d.html}</p></div>`).join("")}</div></section>
     <section class="sec" id="ilustracao"><h2><span class="no">6.3</span>Ilustração conceptual</h2>${FL.legend(ROLES)}${L.illus.map((_, i) => `<figure data-ill="${i}"></figure>`).join("")}</section>
     <section class="sec" id="passos"><h2><span class="no">6.4</span>Formação passo a passo</h2><figure id="stepsFig"></figure></section>
     <section class="sec" id="exemplos"><h2><span class="no">6.5</span>Exemplos históricos reais</h2>
       <p class="muted small">Gráficos com dados OHLC reais. Começam no momento da decisão (<b>Antes</b>); usa <b>Depois</b> para ver o desenvolvimento. Inclui casos bem-sucedidos, malsucedidos e sem confirmação. As anotações seguem os <a href="#" class="crit">critérios documentados</a>.</p>
       <div id="exList">${examples.length ? "" : `<div class="card empty">Sem exemplos disponíveis.</div>`}</div></section>
     <section class="sec" id="comparacao"><h2><span class="no">6.6</span>Comparação de cenários</h2>${L.compare.map((c, i) => `<h3>${c.title}</h3><div class="compare"><div><div>${verdict(c.left.verdict)} <b class="small">${c.left.label}</b></div><figure data-cmp="${i}L"></figure></div>
        <div><div>${verdict(c.right.verdict)} <b class="small">${c.right.label}</b></div><figure data-cmp="${i}R"></figure></div></div><div class="callout">${c.note}</div>`).join("")}</section>
     <section class="sec" id="erros"><h2><span class="no">6.7</span>Erros comuns</h2>${L.errors.map((e, i) => `<div class="compare" style="grid-template-columns:1.3fr 1fr;align-items:center;margin-bottom:1rem"><figure data-err="${i}"></figure><div><span class="verdict bad">✗ Erro</span><h3 style="margin-top:.3rem">${e.title}</h3><p class="small">${e.text}</p></div></div>`).join("")}</section>
     <section class="sec" id="checklist"><h2><span class="no">6.8</span>Checklist de identificação</h2><div class="card" style="padding:.4rem 1rem"><ul class="checklist">${L.checklist.map(c => `<li><input type="checkbox" aria-label="${FL.esc(c)}"><span>${c}</span></li>`).join("")}</ul></div></section>
     <section class="sec" id="pratica"><h2><span class="no">6.9</span>Aplicação prática</h2><div class="card" style="padding:1rem;display:flex;gap:1rem;align-items:center;flex-wrap:wrap">
       <div style="flex:1;min-width:240px">${L.practiceAll ? `Esta aula é uma visão geral: pratica com os <b>${meta.exercises} exercícios</b> de todas as aulas, ou começa pela estratégia de base (aula 17).` : `<b>${meta.exercises} exercícios</b> com gráficos históricos reais sobre esta aula (iniciante, intermédio e avançado).`}</div>
       <a class="btn primary" href="${L.practiceAll ? "exercicios.html?aula=L17" : `exercicios.html?aula=${id}`}">Praticar ${L.practiceAll ? "a estratégia de base" : "este tema"} ▶</a><a class="btn" href="exercicios.html${L.practiceAll ? "?aleatorio=1" : `?aula=${id}&aleatorio=1`}">Exercício aleatório</a></div></section>
     <nav class="lesson-nav" aria-label="Navegação entre aulas">
       ${prev ? `<a class="btn" href="aulas.html?id=${prev.id}">← Aula anterior</a>` : `<span></span>`}
       <span style="display:flex;gap:.5rem;flex-wrap:wrap"><a class="btn" href="index.html">Regressar aos módulos</a><a class="btn" href="${L.practiceAll ? "exercicios.html" : `exercicios.html?aula=${id}`}">Praticar este tema</a>
       <button class="btn ${FL.P.lessonDone(id) ? "on" : "primary"}" id="doneBtn">${FL.P.lessonDone(id) ? "✓ Concluída" : "Marcar como concluída"}</button></span>
       ${next ? `<a class="btn" href="aulas.html?id=${next.id}">Aula seguinte →</a>` : `<span></span>`}</nav>
   </article></div>`;

  const sb = app.querySelector(".sidebox");
  if (matchMedia("(max-width:980px)").matches) sb.removeAttribute("open");
  sb.querySelectorAll(".toc a").forEach(a => a.addEventListener("click", () => { if (matchMedia("(max-width:980px)").matches) sb.removeAttribute("open"); }));
  function toSec(t) { const [m, s] = t.split(":").map(Number); return m * 60 + s; }
  app.querySelectorAll("[data-ill]").forEach(f => { const it = L.illus[+f.dataset.ill]; Diagram.figure(f, it.d, { title: it.title, caption: it.caption }); });
  Diagram.figure(document.getElementById("stepsFig"), L.steps.d, { title: L.steps.title });
  L.compare.forEach((c, i) => { Diagram.figure(app.querySelector(`[data-cmp="${i}L"]`), c.left.d, { caption: c.left.label }); Diagram.figure(app.querySelector(`[data-cmp="${i}R"]`), c.right.d, { caption: c.right.label }); });
  L.errors.forEach((e, i) => Diagram.figure(app.querySelector(`[data-err="${i}"]`), e.d, { caption: e.title }));
  app.querySelector(".crit").onclick = ev => { ev.preventDefault(); document.querySelector("#fSrc").click(); };
  document.getElementById("doneBtn").onclick = e => {
    const v = !FL.P.lessonDone(id); FL.P.setDone(id, v);
    e.target.textContent = v ? "✓ Concluída" : "Marcar como concluída"; e.target.className = "btn " + (v ? "on" : "primary");
  };

  // exemplos reais (carregamento preguiçoso)
  const list = document.getElementById("exList");
  examples.forEach((x, i) => {
    const tag = x.title.split("·").pop().trim();
    const v = tag.startsWith("bem") ? "ok" : tag.startsWith("mal") ? "bad" : "neu";
    const card = document.createElement("div"); card.className = "card example";
    card.innerHTML = `<div class="hdr"><span class="verdict ${v}">${tag}</span><b>${x.meta.name}</b><span class="pill">${x.meta.tf}</span><span class="soft small">Exemplo ${i + 1} de ${examples.length}</span></div>
      <div class="ex-meta"><span><b>Instrumento</b>${x.meta.name}</span><span><b>Data (decisão)</b>${x.date}</span><span><b>Timeframe</b>${x.meta.tf}</span><span><b>Fuso</b>${x.meta.tz}</span><span><b>Fonte</b>${x.meta.source}</span></div>
      <p class="small">${x.context}</p>
      <div class="fig-tools"><button class="btn sm on" data-v="ann">Gráfico anotado</button><button class="btn sm" data-v="raw">Gráfico original</button><span style="width:1rem"></span>
        <button class="btn sm on" data-v="before">Antes</button><button class="btn sm" data-v="after">Depois (desenvolvimento)</button></div>
      <div class="fxbox"></div>
      <div class="result ${v === "ok" ? "ok" : v === "bad" ? "fail" : "partial"}" style="display:none" data-out><h4>Resultado observado</h4>${x.outcome}
        <ul>${x.conditions.map(c => `<li>${c}</li>`).join("")}</ul></div>
      <p class="soft small">${x.explain}</p>`;
    list.append(card);
    let ch = null, annOn = true, after = false;
    const init = () => {
      ch = FxChart(card.querySelector(".fxbox"), { digits: x.meta.digits, caption: `${x.meta.name} · ${x.meta.tf} · ${x.meta.start}`, view: x.candles.length + 4 });
      ch.setCandles(x.candles, x.cut); upd();
    };
    const upd = () => {
      ch.setCut(after ? x.candles.length : x.cut, true);
      ch.setAnn("ref", annOn ? (after ? x.annAfter : (x.annBefore.length ? x.annBefore : x.annAfter.filter(a => (a.i ?? a.i1 ?? 0) < x.cut))) : []);
      card.querySelector("[data-out]").style.display = after ? "" : "none";
    };
    card.addEventListener("click", e => {
      const b = e.target.closest("[data-v]"); if (!b || !ch) return; const t = b.dataset.v;
      if (t === "ann" || t === "raw") { annOn = t === "ann"; card.querySelector('[data-v="ann"]').classList.toggle("on", annOn); card.querySelector('[data-v="raw"]').classList.toggle("on", !annOn); }
      if (t === "before" || t === "after") { after = t === "after"; card.querySelector('[data-v="before"]').classList.toggle("on", !after); card.querySelector('[data-v="after"]').classList.toggle("on", after); }
      upd();
    });
    new IntersectionObserver((en, obs) => { if (en[0].isIntersecting) { init(); obs.disconnect(); } }, { rootMargin: "300px" }).observe(card);
  });
  if (location.hash) setTimeout(() => document.querySelector(location.hash)?.scrollIntoView(), 300);
})();
