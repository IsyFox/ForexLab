/* ForexLab — ilustrações esquemáticas em SVG (claramente identificadas como esquemas, não dados reais).
   Especificação: { path:[y...], seg:n|[n...], seed, over:{i:{o,h,l,c}}, ann:[...], steps:[{upto,caption}] } */
const Diagram = (() => {
  const VAR = { bull: "--bull", bear: "--bear", liquidity: "--liq", sweep: "--liq", ob: "--ob", fvg: "--fvg", structure: "--struct", protected: "--struct",
    eq: "--eq", entry: "--entry", sl: "--sl", tp: "--tp", invalid: "--inv", premium: "--bear", discount: "--bull", student: "--student", text: "--text", muted: "--muted" };
  const C = r => `var(${VAR[r] || "--muted"})`;
  const DASH = { liquidity: "6 4", sweep: "6 4", eq: "8 3 2 3", sl: "4 3", tp: "4 3", protected: "2 3", invalid: "2 3" };
  let uid = 0;

  function rng(seed) { let s = seed || 7; return () => ((s = (s * 16807) % 2147483647) / 2147483647); }

  function candles(spec) {
    const r = rng(spec.seed || 11), out = [], p = spec.path;
    for (let k = 0; k < p.length - 1; k++) {
      const a = p[k], b = p[k + 1], m = Array.isArray(spec.seg) ? spec.seg[k] : (spec.seg || 4);
      for (let j = 0; j < m; j++) {
        const o = out.length ? out[out.length - 1].c : a;
        const t = (j + 1) / m, step = Math.abs(b - a) / m;
        let c = a + (b - a) * t + (j < m - 1 ? (r() - 0.5) * step * 1.3 : 0);
        const wick = () => r() * Math.max(step * 0.35, 0.6) + 0.2;
        let h = Math.max(o, c) + wick(), l = Math.min(o, c) - wick();
        if (j === m - 1) { if (b > a) { h = Math.max(h, b); c = Math.min(c, b - step * 0.15); } else { l = Math.min(l, b); c = Math.max(c, b + step * 0.15); } }
        out.push({ o, h, l, c });
      }
    }
    // extremos exactos nos pontos de viragem
    Object.entries(spec.over || {}).forEach(([i, v]) => Object.assign(out[+i], v));
    out.forEach(x => { x.h = Math.max(x.h, x.o, x.c); x.l = Math.min(x.l, x.o, x.c); });
    return out;
  }

  function render(spec, opt = {}) {
    const W = opt.w || 640, H = opt.h || spec.h || 300, pl = 10, pr = 110, pt = 18, pb = 22;
    const cs = candles(spec), N = cs.length, upto = opt.upto ?? N - 1, step = opt.step ?? 99, showAnn = opt.ann !== false;
    let lo = Math.min(...cs.map(x => x.l)), hi = Math.max(...cs.map(x => x.h));
    (spec.ann || []).forEach(a => ["y", "y1", "y2"].forEach(k => { if (a[k] != null) { lo = Math.min(lo, a[k]); hi = Math.max(hi, a[k]); } }));
    const padv = (hi - lo) * 0.08; lo -= padv; hi += padv;
    const cw = (W - pl - pr) / N, X = i => pl + (i + 0.5) * cw, Y = v => pt + (hi - v) / (hi - lo) * (H - pt - pb);
    const id = "d" + (++uid);
    let s = `<svg class="diagram" viewBox="0 0 ${W} ${H}" role="img" aria-label="${(opt.title || "Ilustração esquemática").replace(/"/g, "")}">
      <defs><pattern id="${id}h" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="6" style="stroke:var(--fvg)" stroke-width="2" stroke-opacity=".3"/></pattern>
      <marker id="${id}a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0L10,5L0,10z" fill="context-stroke"/></marker></defs>
      <text x="${W - 6}" y="${H - 6}" text-anchor="end" font-size="9" style="fill:var(--soft)">ESQUEMA ILUSTRATIVO — não são dados reais</text>`;
    // zonas primeiro
    const anns = showAnn ? (spec.ann || []).filter(a => (a.step ?? 0) <= step) : [];
    const lab = (x, y, t, role, anchor = "start") => `<text x="${x}" y="${y}" font-size="10.5" font-weight="600" text-anchor="${anchor}" style="fill:${C(role)};paint-order:stroke;stroke:var(--panel);stroke-width:3px">${t}</text>`;
    anns.filter(a => a.t === "zone").forEach((a, k) => {
      const x1 = a.x1 != null ? X(a.x1) - cw / 2 : pl, x2 = a.x2 != null ? X(Math.min(a.x2, N - 1)) + cw / 2 : W - pr + 4;
      const y1 = Y(Math.max(a.y1, a.y2)), y2 = Y(Math.min(a.y1, a.y2));
      const fill = a.role === "fvg" ? `url(#${id}h)` : C(a.role);
      s += `<g class="ann" data-tip="${esc(a.tip || a.label || "")}"><rect x="${x1}" y="${y1}" width="${x2 - x1}" height="${y2 - y1}" style="fill:${fill};stroke:${C(a.role)}" fill-opacity="${a.role === "fvg" ? .8 : ["premium", "discount"].includes(a.role) ? .08 : .12}" stroke-opacity=".55" stroke-dasharray="${["premium", "discount"].includes(a.role) ? "0" : "3 2"}" stroke-width="${["premium", "discount"].includes(a.role) ? 0 : 1}"/>
        ${a.label ? lab(x2 + 4, y1 + 11, a.label, a.role) : ""}</g>`;
    });
    // velas
    cs.forEach((x, i) => {
      if (i > upto) return;
      const up = x.c >= x.o, col = up ? "var(--bull)" : "var(--bear)", hl = (spec.hl || []).includes(i) && showAnn;
      const bw = Math.max(cw * 0.62, 2);
      s += `<g${hl ? ' class="ann" data-tip="Vela destacada"' : ""}><line x1="${X(i)}" x2="${X(i)}" y1="${Y(x.h)}" y2="${Y(x.l)}" stroke="${col}" stroke-width="1.2"/>
        <rect x="${X(i) - bw / 2}" y="${Y(Math.max(x.o, x.c))}" width="${bw}" height="${Math.max(Math.abs(Y(x.o) - Y(x.c)), 1.2)}" fill="${up ? "var(--panel)" : col}" stroke="${col}" stroke-width="1.3"/>
        ${hl ? `<rect x="${X(i) - cw / 2}" y="${pt}" width="${cw}" height="${H - pt - pb}" fill="var(--accent)" fill-opacity=".08"/>` : ""}</g>`;
    });
    if (upto < N - 1) s += `<rect x="${X(upto) + cw / 2}" y="${pt}" width="${W - pr - X(upto) - cw / 2}" height="${H - pt - pb}" fill="var(--panel2)" fill-opacity=".55"/>
      <text x="${(X(upto) + W - pr) / 2}" y="${H / 2}" text-anchor="middle" font-size="11" style="fill:var(--soft)">velas futuras ocultas</text>`;
    anns.filter(a => a.t !== "zone").forEach(a => {
      const tip = esc(a.tip || a.label || ""), c = C(a.role), d = DASH[a.role] || "";
      if (a.t === "hline") {
        const x1 = a.x1 != null ? X(a.x1) : pl, x2 = a.x2 != null ? X(Math.min(a.x2, N - 1)) : W - pr + 4;
        s += `<g class="ann" data-tip="${tip}"><line x1="${x1}" x2="${x2}" y1="${Y(a.y)}" y2="${Y(a.y)}" style="stroke:${c}" stroke-width="1.6" stroke-dasharray="${d}"/>
          <line x1="${x1}" x2="${x2}" y1="${Y(a.y)}" y2="${Y(a.y)}" stroke="transparent" stroke-width="10"/>${a.label ? lab(x2 + 4, Y(a.y) + 3.5, a.label, a.role) : ""}</g>`;
      } else if (a.t === "mark") {
        const x = cs[a.x], above = a.pos !== "b", y = above ? Y(x.h) - 7 : Y(x.l) + 7;
        s += `<g class="ann" data-tip="${tip}"><path d="${above ? `M${X(a.x)},${y + 4} l-4,-7 h8z` : `M${X(a.x)},${y - 4} l-4,7 h8z`}" style="fill:${c}"/>
          ${a.label ? lab(X(a.x), above ? y - 6 : y + 15, a.label, a.role, "middle") : ""}</g>`;
      } else if (a.t === "arrow") {
        s += `<g class="ann" data-tip="${tip}"><line x1="${X(a.x1)}" y1="${Y(a.y1)}" x2="${X(a.x2)}" y2="${Y(a.y2)}" style="stroke:${c}" stroke-width="1.8" marker-end="url(#${id}a)" stroke-dasharray="${d}"/>
          ${a.label ? lab((X(a.x1) + X(a.x2)) / 2 + 4, (Y(a.y1) + Y(a.y2)) / 2 - 5, a.label, a.role) : ""}</g>`;
      } else if (a.t === "text") {
        s += `<g class="ann" data-tip="${tip}">${lab(X(a.x), Y(a.y), a.label, a.role || "text", a.anchor || "middle")}</g>`;
      } else if (a.t === "cross") {
        const x = X(a.x), y = Y(a.y);
        s += `<g class="ann" data-tip="${tip}"><path d="M${x - 7},${y - 7}L${x + 7},${y + 7}M${x + 7},${y - 7}L${x - 7},${y + 7}" style="stroke:var(--bad)" stroke-width="2.6"/>${a.label ? lab(x + 10, y + 4, a.label, "invalid") : ""}</g>`;
      }
    });
    return s + "</svg>";
  }
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

  /* figura interactiva: anotações on/off, passos, dicas ao clicar, ampliar */
  function figure(el, spec, o = {}) {
    const steps = spec.steps || null;
    let cur = steps ? 0 : null, ann = true, timer = null;
    el.classList.add("card"); el.innerHTML = `${o.title ? `<h4 style="margin:0 0 .4rem">${o.title}</h4>` : ""}
      <div class="fig-tools"><button class="btn sm on" data-a="ann">Anotações</button>${spec.hl ? `<button class="btn sm on" data-a="hl">Destaques</button>` : ""}
      <span class="sp"></span><button class="btn sm" data-a="zoom">⤢ Ampliar</button></div><div class="svgbox"></div>
      ${steps ? `<div class="steps-nav"><button class="btn sm" data-a="prev">◀</button><div class="dots">${steps.map(() => "<i></i>").join("")}</div><button class="btn sm" data-a="next">▶</button><button class="btn sm" data-a="play">▷ Reproduzir</button></div>` : ""}
      <div class="tipbox">${steps ? "" : (o.caption || "Clica numa anotação para ver a explicação.")}</div>`;
    const box = el.querySelector(".svgbox"), tip = el.querySelector(".tipbox");
    function draw() {
      const s = steps ? steps[cur] : null, narrow = el.clientWidth && el.clientWidth < 560;
      box.innerHTML = render(ann ? spec : Object.assign({}, spec, { hl: [] }), { upto: s ? s.upto : undefined, step: s ? cur : 99, ann, title: o.title, w: narrow ? 440 : 640 });
      if (steps) { el.querySelectorAll(".dots i").forEach((d, k) => d.classList.toggle("on", k <= cur)); tip.innerHTML = `<b>Passo ${cur + 1}/${steps.length}.</b> ${s.caption}`; }
      box.querySelectorAll(".ann").forEach(g => g.addEventListener("click", () => { if (g.dataset.tip) tip.innerHTML = g.dataset.tip; }));
    }
    el.addEventListener("click", e => {
      const a = e.target.closest("[data-a]")?.dataset.a; if (!a) return;
      if (a === "ann") { ann = !ann; e.target.classList.toggle("on", ann); }
      if (a === "hl") { spec._hl = spec._hl || spec.hl; spec.hl = spec.hl.length ? [] : spec._hl; e.target.classList.toggle("on"); }
      if (a === "prev" && cur > 0) cur--;
      if (a === "next" && cur < steps.length - 1) cur++;
      if (a === "play") { clearInterval(timer); cur = 0; timer = setInterval(() => { if (cur >= steps.length - 1) return clearInterval(timer); cur++; draw(); }, 1800); }
      if (a === "zoom") { FL.modal(`<h3 style="margin-top:0">${o.title || "Ilustração"}</h3>${render(spec, { w: 1000, h: 480, upto: steps ? steps[cur].upto : undefined, step: steps ? cur : 99, ann })}<p class="muted small">${steps ? steps[cur].caption : (o.caption || "")}</p>`); return; }
      draw();
    });
    draw();
  }
  return { render, figure, candles };
})();
