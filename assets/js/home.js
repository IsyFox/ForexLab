/* Início — biblioteca de estudos */
(async () => {
  FL.chrome("index.html");
  const app = document.getElementById("app");
  const { modules, planned } = await FL.json("content/modules/modules.json");
  const exIdx = await FL.json("content/exercises/index.json");
  const st = FL.P.get();
  const lessonsAll = modules.flatMap(m => m.lessons.map(l => Object.assign({ mod: m }, l)));
  const last = lessonsAll.find(l => l.id === st.last);
  const lvClass = lv => lv.startsWith("Inic") ? "l1" : lv.startsWith("Inter") ? "l2" : "l3";

  app.innerHTML = `
  <section class="hero">
    <div><div class="tag">LEARN · ANALYSE · PRACTICE</div><h1>O teu laboratório de estudo do mercado Forex</h1>
      <p>Aulas visuais construídas a partir dos vídeos de referência, exemplos com <b>dados históricos reais</b>, exercícios exclusivamente práticos e um simulador de mercado. Sem contas, sem dashboards: estudar, observar, marcar no gráfico e corrigir.</p>
      <div class="search"><input type="search" id="q" placeholder="Pesquisar aulas: liquidez, FVG, CHoCH, 50%…" aria-label="Pesquisar aulas"></div></div>
    <div class="card" style="padding:.6rem" id="heroFig"></div>
  </section>
  ${last ? `<a class="card continue" href="aulas.html?id=${last.id}"><span class="pill">Continuar</span><div><b>Aula ${last.n} · ${last.title}</b><div class="small muted">${last.mod.title}</div></div><span style="margin-left:auto" class="btn primary sm">Retomar ▶</span></a>` : ""}
  <div id="mods"></div>
  <div class="card planned"><b>Ordem de estudo sugerida.</b><ol class="small" style="margin:.4rem 0 0">
    <li>Aulas 1 e 2 — estrutura e localização (a base de tudo).</li><li>Módulo 4 — estratégia de base num só timeframe; pratica-a no Market Replay.</li>
    <li>Módulo 3 — as ferramentas em detalhe (Order Blocks, FVG, liquidez, oferta e procura).</li><li>Aulas 3 a 8 — liquidez, confirmação e os quatro cenários.</li>
    <li>Módulo 2 — indução e o modelo macro → micro.</li></ol></div>`;

  document.getElementById("heroFig").innerHTML = Diagram.render({ path: [72, 34, 48, 40, 46, 30, 62, 50, 58], seg: [6, 3, 2, 2, 2, 5, 2, 3], seed: 31,
    ann: [{ t: "zone", y1: 51, y2: 30, role: "discount", label: "Discount" }, { t: "hline", y: 51, role: "eq", label: "50%" }, { t: "hline", y: 40, role: "liquidity", label: "Liquidez", x1: 8, x2: 18 },
      { t: "mark", x: 17, role: "sweep", label: "Captura", pos: "b" }, { t: "hline", y: 46, role: "structure", label: "MSS", x1: 11, x2: 21 }, { t: "zone", y1: 43, y2: 39.5, role: "fvg", label: "FVG", x1: 19, x2: 25 }] }, { h: 260 });

  function draw(q) {
    q = (q || "").toLowerCase().trim();
    const norm = x => x.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "");
    const qn = norm(q || "").trim();
    const html = modules.map(m => {
      const ls = m.lessons.filter(l => !qn || norm(l.title + " " + l.short + " " + l.tags.join(" ")).includes(qn));
      if (!ls.length) return "";
      const ids = new Set(m.lessons.filter(l => !l.all).map(l => l.id)), mEx = exIdx.filter(e => ids.has(e.lesson));
      const done = m.lessons.filter(l => FL.P.lessonDone(l.id)).length, nEx = mEx.length;
      const exDone = mEx.filter(e => st.ex[e.id]?.best === "ok").length;
      return `<section class="card module"><div class="head"><div class="thumb" data-thumb="${m.id}"></div>
        <div><div class="soft small mono">MÓDULO ${m.n}</div><h2 style="margin:.1rem 0 .3rem">${m.title}</h2><p class="muted" style="margin:0">${m.desc}</p>
        <div class="meta"><span class="pill">${m.lessons.length} aulas</span><span class="pill">${m.level}</span>${nEx ? `<span class="pill">${nEx} exercícios</span>` : ""}<span class="pill">Fontes: ${m.sources.join(", ")}</span></div>
        <div style="display:flex;gap:1rem;align-items:center;max-width:520px"><div class="bar" style="flex:1"><i style="width:${100 * done / m.lessons.length}%"></i></div><span class="small muted">${done}/${m.lessons.length} aula(s)${nEx ? ` · ${exDone}/${nEx} exercícios correctos` : ""}</span></div></div></div>
        <div class="lessons">${ls.map(l => `<a class="lesson-row" href="aulas.html?id=${l.id}"><span class="n">${String(l.n).padStart(2, "0")}</span>
          <span><span class="t">${l.title}</span><br><span class="d">${l.short}</span><br><span class="pill ${lvClass(l.level)}" style="margin-top:.3rem">${l.level}</span> <span class="pill">${l.minutes} min</span> <span class="pill">${l.all ? "todos os ex." : l.exercises + " ex."}</span></span>
          ${FL.P.lessonDone(l.id) ? `<span class="chk" title="Concluída">✓</span>` : ""}</a>`).join("")}</div></section>`;
    }).join("");
    document.getElementById("mods").innerHTML = html || `<div class="card empty">Nenhuma aula corresponde a “${FL.esc(q)}”.</div>`;
    modules.forEach(m => { const t = document.querySelector(`[data-thumb="${m.id}"]`); if (t) t.innerHTML = Diagram.render(m.thumb, { h: 200, w: 340 }); });
  }
  draw();
  document.getElementById("q").addEventListener("input", e => draw(e.target.value));
})();
