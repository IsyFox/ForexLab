/* ForexLab — núcleo partilhado: progresso (LocalStorage), tema, navegação, utilitários. */
const FL = (() => {
  const KEY = "forexlab.v1";
  const blank = () => ({ done: {}, last: null, ex: {}, sims: [], prefs: { theme: null } });
  let st;
  try { st = Object.assign(blank(), JSON.parse(localStorage.getItem(KEY) || "{}")); } catch (e) { st = blank(); }
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(st)); } catch (e) {} };

  const LOGO = `<svg viewBox="0 0 32 32" aria-hidden="true"><rect x="1" y="1" width="30" height="30" rx="8" fill="var(--accent)"/>
    <path d="M9 9v14M9 13h0" stroke="#fff" stroke-width="2" stroke-linecap="round"/><rect x="7" y="12" width="4" height="7" rx="1" fill="#fff"/>
    <path d="M16 7v12" stroke="#fff" stroke-width="2" stroke-linecap="round" opacity=".75"/><rect x="14" y="9" width="4" height="6" rx="1" fill="#fff" opacity=".75"/>
    <path d="M23 12v14" stroke="#fff" stroke-width="2" stroke-linecap="round"/><rect x="21" y="15" width="4" height="8" rx="1" fill="none" stroke="#fff" stroke-width="1.6"/>
    <path d="M6 25.5h20" stroke="#fff" stroke-width="1.2" stroke-dasharray="2 2" opacity=".8"/></svg>`;

  function theme(t) {
    const pref = t || st.prefs.theme || (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
    document.documentElement.dataset.theme = pref;
    if (t) { st.prefs.theme = t; save(); }
    document.dispatchEvent(new CustomEvent("fl-theme", { detail: pref }));
  }
  theme();

  function chrome(cur) {
    const head = document.createElement("header"); head.className = "top";
    head.innerHTML = `<div class="in"><a class="brand" href="index.html">${LOGO}ForexLab<small>Learn · Analyse · Practice</small></a>
      <button class="btn ghost sm" id="themeBtn" title="Alternar modo claro/escuro" aria-label="Alternar tema" style="order:2">◐ Tema</button>
      <nav class="nav">${[["index.html", "Início"], ["aulas.html", "Aulas"], ["exercicios.html", "Exercícios"], ["replay.html", "Market Replay"]]
        .map(([h, t]) => `<a href="${h}" class="${cur === h ? "cur" : ""}">${t}</a>`).join("")}</nav></div>`;
    document.body.prepend(head);
    head.querySelector("#themeBtn").onclick = () => theme(document.documentElement.dataset.theme === "dark" ? "light" : "dark");
    const foot = document.createElement("footer");
    foot.innerHTML = `<div class="in"><span>ForexLab — plataforma exclusivamente educativa. Resultados históricos não garantem resultados futuros. Nada aqui é recomendação de investimento.</span>
      <span><button id="fSrc">Fontes e critérios</button> · <button id="fExp">Exportar progresso</button> · <button id="fImp">Importar</button> · <button id="fRst">Reiniciar progresso</button></span></div>`;
    document.body.append(foot);
    foot.querySelector("#fExp").onclick = exportProgress;
    foot.querySelector("#fImp").onclick = importProgress;
    foot.querySelector("#fRst").onclick = () => {
      if (confirm("Reiniciar todo o progresso guardado neste navegador? Esta acção não pode ser desfeita.")) { localStorage.removeItem(KEY); location.reload(); }
    };
    foot.querySelector("#fSrc").onclick = showSources;
  }

  function exportProgress() {
    const blob = new Blob([JSON.stringify(st, null, 1)], { type: "application/json" });
    const a = document.createElement("a"); a.href = URL.createObjectURL(blob);
    a.download = `forexlab-progresso-${new Date().toISOString().slice(0, 10)}.json`; a.click();
  }
  function importProgress() {
    const i = document.createElement("input"); i.type = "file"; i.accept = "application/json";
    i.onchange = () => {
      const r = new FileReader();
      r.onload = () => {
        try { const d = JSON.parse(r.result); if (!d || typeof d !== "object" || !("done" in d)) throw 0;
          st = Object.assign(blank(), d); save(); alert("Progresso importado."); location.reload();
        } catch (e) { alert("Ficheiro inválido."); }
      };
      r.readAsText(i.files[0]);
    };
    i.click();
  }

  const VER = document.querySelector('meta[name="fl-version"]')?.content || "1";
  const bust = p => p + (p.includes("?") ? "&" : "?") + "v=" + VER;
  async function json(p) { const r = await fetch(bust(p)); if (!r.ok) throw new Error(p + " " + r.status); return r.json(); }
  async function text(p) { const r = await fetch(bust(p)); return r.ok ? r.text() : ""; }

  function modal(html) {
    let m = document.getElementById("flModal");
    if (!m) { m = document.createElement("div"); m.id = "flModal"; m.className = "modal"; m.innerHTML = `<div class="box"></div>`; document.body.append(m);
      m.addEventListener("click", e => { if (e.target === m) m.classList.remove("on"); });
      document.addEventListener("keydown", e => { if (e.key === "Escape") m.classList.remove("on"); }); }
    const b = m.querySelector(".box"); b.innerHTML = `<button class="btn sm x" aria-label="Fechar">✕</button>`;
    if (typeof html === "string") b.insertAdjacentHTML("beforeend", html); else b.append(html);
    b.querySelector(".x").onclick = () => m.classList.remove("on");
    m.classList.add("on"); return b;
  }

  async function showSources() {
    const src = await json("data/sources/sources.json");
    modal(`<h2 style="margin-top:0">Fontes e critérios</h2>
      <h3>Vídeos analisados</h3><ul>${src.videos.map(v => `<li><b>${v.title}</b> — ${v.channel} · <a href="${v.url}" target="_blank" rel="noopener">${v.url}</a> · <span class="soft">${v.status}</span></li>`).join("")}</ul>
      <h3>Dados históricos</h3><p>${src.data.text}</p>
      <h3>Critérios de detecção usados nas referências</h3><ul>${src.criteria.map(c => `<li>${c}</li>`).join("")}</ul>
      <h3>Limitações</h3><ul>${src.limits.map(c => `<li>${c}</li>`).join("")}</ul>
      <h3>Dependências</h3><ul>${src.deps.map(c => `<li>${c}</li>`).join("")}</ul>`);
  }

  // cores dos papéis (lidas do CSS para respeitar o tema)
  function col(role) {
    const v = { bull: "--bull", bear: "--bear", liquidity: "--liq", sweep: "--liq", ob: "--ob", fvg: "--fvg", structure: "--struct",
      protected: "--struct", eq: "--eq", entry: "--entry", sl: "--sl", tp: "--tp", invalid: "--inv", student: "--student",
      premium: "--bear", discount: "--bull", poi: "--ob", text: "--text", muted: "--muted", line: "--line", panel: "--panel", soft: "--soft" }[role] || "--muted";
    return getComputedStyle(document.documentElement).getPropertyValue(v).trim();
  }
  const ROLE_STYLE = { // padrão de traço (não depender só da cor)
    liquidity: "6 4", sweep: "6 4", eq: "8 3 2 3", sl: "4 3", tp: "4 3", protected: "2 3", invalid: "1 3", student: "", structure: "", entry: ""
  };
  const ROLE_NAME = { bull: "Bullish", bear: "Bearish", liquidity: "Liquidez", sweep: "Captura de liquidez", ob: "Order Block", fvg: "Fair Value Gap",
    structure: "Nível estrutural", protected: "Ponto protegido", eq: "Equilíbrio 50%", entry: "Entrada hipotética", sl: "Stop Loss", tp: "Take Profit",
    invalid: "Invalidação", premium: "Premium", discount: "Discount", student: "A tua marcação" };
  function legend(roles) {
    return `<div class="legend">${roles.map(r => `<span><i style="background:${["premium", "discount"].includes(r) ? `color-mix(in srgb,${col(r)} 25%,transparent)` : col(r)};${ROLE_STYLE[r] ? "background-image:repeating-linear-gradient(90deg,transparent 0 3px,var(--panel) 3px 5px)" : ""}"></i>${ROLE_NAME[r]}</span>`).join("")}</div>`;
  }

  const P = {
    get: () => st,
    lessonDone: id => !!st.done[id],
    setDone(id, v = true) { if (v) st.done[id] = Date.now(); else delete st.done[id]; save(); },
    setLast(id) { st.last = id; save(); },
    exState: id => st.ex[id],
    recordEx(id, grade) {
      const e = st.ex[id] || { attempts: 0, best: null };
      e.attempts++; e.last = grade; e.at = Date.now();
      const rank = { ok: 3, partial: 2, fail: 1 }; if (!e.best || rank[grade] > rank[e.best]) e.best = grade;
      e.repeat = grade !== "ok"; st.ex[id] = e; save();
    },
    addSim(s) { st.sims.unshift(s); st.sims = st.sims.slice(0, 200); save(); },
    pref(k, v) { if (v === undefined) return st.prefs[k]; st.prefs[k] = v; save(); }
  };
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const qs = k => new URLSearchParams(location.search).get(k);
  return { chrome, json, text, modal, col, legend, ROLE_STYLE, ROLE_NAME, P, esc, qs, LOGO, theme };
})();
