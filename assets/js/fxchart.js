/* ForexLab — gráfico de velas (Lightweight Charts 4.2.3) + camada SVG de anotações e ferramentas de marcação. */
function FxChart(el, o = {}) {
  const LW = window.LightweightCharts;
  el.classList.add("fx"); el.innerHTML = "";
  const cs = getComputedStyle(document.documentElement), v = k => cs.getPropertyValue(k).trim();
  const chart = LW.createChart(el, {
    autoSize: true, layout: { background: { color: "transparent" }, textColor: v("--muted"), fontSize: 11, fontFamily: "Inter,system-ui,sans-serif" },
    grid: { vertLines: { color: v("--line") + "55" }, horzLines: { color: v("--line") + "55" } },
    rightPriceScale: { borderColor: v("--line"), scaleMargins: { top: .08, bottom: .08 } },
    timeScale: { borderColor: v("--line"), timeVisible: true, secondsVisible: false, rightOffset: 6 },
    crosshair: { mode: 0 }, handleScroll: { mouseWheel: true, pressedMouseMove: true, horzTouchDrag: true, vertTouchDrag: false }, localization: { locale: "pt-PT", priceFormatter: p => p.toFixed(o.digits ?? 5) }
  });
  const series = chart.addCandlestickSeries({ upColor: v("--bull"), downColor: v("--bear"), wickUpColor: v("--bull"), wickDownColor: v("--bear"),
    borderUpColor: v("--bull"), borderDownColor: v("--bear"), priceFormat: { type: "price", precision: o.digits ?? 5, minMove: Math.pow(10, -(o.digits ?? 5)) } });
  const NS = "http://www.w3.org/2000/svg";
  const svg = document.createElementNS(NS, "svg"); svg.classList.add("ov"); el.append(svg);
  const cap = document.createElement("div"); cap.className = "cap"; el.append(cap);
  let data = [], shown = 0, layers = {}, vis = {}, mode = null, cb = null, temp = null, tfSec = 900;

  function setCandles(c, cut) { data = c; tfSec = c.length > 1 ? c[1][0] - c[0][0] : 900; setCut(cut ?? c.length); }
  function setCut(n, keepView) {
    shown = Math.max(1, Math.min(n, data.length));
    const range = keepView ? chart.timeScale().getVisibleLogicalRange() : null;
    series.setData(data.slice(0, shown).map(x => ({ time: x[0], open: x[1], high: x[2], low: x[3], close: x[4] })));
    if (range) chart.timeScale().setVisibleLogicalRange(range); else fit();
    redraw();
  }
  function push(n) { // acrescenta velas uma a uma (replay)
    for (let i = shown; i < Math.min(n, data.length); i++) { const x = data[i]; series.update({ time: x[0], open: x[1], high: x[2], low: x[3], close: x[4] }); }
    shown = Math.min(n, data.length); redraw();
  }
  function fit() { const n = shown; chart.timeScale().setVisibleLogicalRange({ from: Math.max(-2, n - Math.max(o.view || 160, 40)), to: n + 8 }); }
  const caption = t => { cap.textContent = t || ""; cap.style.display = t ? "" : "none"; };
  caption(o.caption);

  // conversões
  const idxOfT = t => { let lo = 0, hi = shown - 1; if (!shown) return 0; if (t >= data[hi][0]) return hi + (t - data[hi][0]) / tfSec;
    while (lo < hi) { const m = (lo + hi + 1) >> 1; if (data[m][0] <= t) lo = m; else hi = m - 1; } return lo; };
  const X = s => chart.timeScale().logicalToCoordinate(s);
  const xi = (shape, k) => shape[k] != null ? X(shape[k]) : (shape["t" + (k.slice(1) || "")] != null ? X(idxOfT(shape["t" + (k.slice(1) || "")])) : null);
  const Y = p => series.priceToCoordinate(p);
  const col = r => FL.col(r);

  function mk(tag, attrs, parent = svg) { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); parent.append(e); return e; }
  function label(x, y, t, role, anchor = "start") {
    const e = mk("text", { x, y, "font-size": el.clientWidth < 520 ? 9.5 : 11, "font-weight": 600, "text-anchor": anchor, fill: col(role), "paint-order": "stroke", stroke: col("panel"), "stroke-width": 3 });
    e.textContent = t; return e;
  }
  function drawShape(s, layer) {
    const role = layer === "student" ? "student" : s.role, c = col(role), dash = layer === "student" ? "" : (FL.ROLE_STYLE[role] || "");
    const W = el.clientWidth - 60;
    if (s.type === "zone") {
      let x1 = xi(s, "i1") ?? 0, x2 = xi(s, "i2") ?? W; const y1 = Y(Math.max(s.top, s.bot)), y2 = Y(Math.min(s.top, s.bot));
      if (y1 == null || y2 == null) return; x2 = Math.min(x2, W);
      const soft = ["premium", "discount"].includes(role);
      mk("rect", { x: Math.min(x1, x2), y: y1, width: Math.max(Math.abs(x2 - x1), 2), height: Math.max(y2 - y1, 1), fill: c, "fill-opacity": soft ? .07 : role === "student" ? .12 : .10,
        stroke: c, "stroke-opacity": soft ? 0 : .65, "stroke-dasharray": role === "fvg" ? "5 3" : "", "stroke-width": 1 });
      if (role === "fvg") for (let x = Math.min(x1, x2) + 4; x < Math.max(x1, x2); x += 8) mk("line", { x1: x, x2: x + Math.min(8, y2 - y1), y1: y2, y2: Math.max(y1, y2 - 8), stroke: c, "stroke-opacity": .22 });
      if (s.label) label(Math.min(x1, x2) + 4, y1 + 12, s.label, role);
    } else if (s.type === "hline") {
      const x1 = xi(s, "i1") ?? 0, x2 = Math.min(xi(s, "i2") ?? W, W), y = Y(s.price); if (y == null) return;
      mk("line", { x1, x2, y1: y, y2: y, stroke: c, "stroke-width": 1.6, "stroke-dasharray": dash });
      if (s.label) label(Math.max(x1, 0) + 4, y - 4, s.label, role);
    } else if (s.type === "line") {
      const x1 = xi(s, "i1"), x2 = xi(s, "i2"), y1 = Y(s.p1), y2 = Y(s.p2); if ([x1, x2, y1, y2].includes(null)) return;
      mk("line", { x1, x2, y1, y2, stroke: c, "stroke-width": 1.8, "stroke-dasharray": dash });
      if (s.label) label(x2 + 4, y2, s.label, role);
    } else if (s.type === "marker") {
      const i = s.i ?? idxOfT(s.t), x = X(i), k = Math.round(i); if (x == null || k >= shown || k < 0) return;
      const up = s.pos === "above", y = up ? Y(data[k][2]) - 8 : Y(data[k][3]) + 8;
      mk("path", { d: up ? `M${x},${y + 5}l-5,-8h10z` : `M${x},${y - 5}l-5,8h10z`, fill: c });
      if (layer === "student") mk("circle", { cx: x, cy: up ? y - 4 : y + 4, r: 9, fill: "none", stroke: c, "stroke-width": 2 });
      if (s.label) label(x, up ? y - 9 : y + 18, s.label, role, "middle");
    }
  }
  function redraw() {
    while (svg.firstChild) svg.firstChild.remove();
    for (const L of ["ctx", "ref", "plan", "student", "draw"]) if (vis[L] !== false) (layers[L] || []).forEach(s => drawShape(s, L));
    if (temp) drawShape(temp, "student");
  }
  const setAnn = (layer, list) => { layers[layer] = list || []; redraw(); };
  const show = (layer, on) => { vis[layer] = on; redraw(); };
  chart.timeScale().subscribeVisibleLogicalRangeChange(() => requestAnimationFrame(redraw));
  chart.subscribeCrosshairMove(() => requestAnimationFrame(redraw));
  new ResizeObserver(() => requestAnimationFrame(redraw)).observe(el);
  document.addEventListener("fl-theme", () => {
    const c2 = getComputedStyle(document.documentElement), g = k => c2.getPropertyValue(k).trim();
    chart.applyOptions({ layout: { textColor: g("--muted") }, grid: { vertLines: { color: g("--line") + "55" }, horzLines: { color: g("--line") + "55" } } });
    series.applyOptions({ upColor: g("--bull"), downColor: g("--bear"), wickUpColor: g("--bull"), wickDownColor: g("--bear"), borderUpColor: g("--bull"), borderDownColor: g("--bear") });
    redraw();
  });

  // ferramentas de marcação
  function pos(e) { const r = el.getBoundingClientRect(); return { x: e.clientX - r.left, y: e.clientY - r.top }; }
  const idxAt = x => Math.round(chart.timeScale().coordinateToLogical(x));
  let down = null;
  el.addEventListener("pointerdown", e => {
    if (!mode) return; const p = pos(e); if (p.x > el.clientWidth - 60) return;
    e.preventDefault(); e.stopPropagation(); down = p;
    if (mode === "zone" || mode === "trend" || e.pointerType === "touch") el.setPointerCapture(e.pointerId);
  }, true);
  el.addEventListener("pointermove", e => {
    if (!mode || !down) return; const p = pos(e);
    if (mode === "zone") temp = { type: "zone", i1: idxAt(down.x), i2: idxAt(p.x), top: series.coordinateToPrice(down.y), bot: series.coordinateToPrice(p.y) };
    if (mode === "trend") temp = { type: "line", i1: idxAt(down.x), i2: idxAt(p.x), p1: series.coordinateToPrice(down.y), p2: series.coordinateToPrice(p.y) };
    redraw();
  }, true);
  el.addEventListener("pointerup", e => {
    if (!mode || !down) return; const p = pos(e), d0 = down; down = null; temp = null;
    let shape = null;
    if (mode === "click") { const i = idxAt(p.x); if (i >= 0 && i < shown) shape = { type: "marker", i, pos: "above", label: "Tu" }; }
    else if (mode === "hline") shape = { type: "hline", price: series.coordinateToPrice(p.y), i1: o.hlineFrom ?? null, label: "" };
    else if (mode === "zone") { if (Math.abs(p.x - d0.x) + Math.abs(p.y - d0.y) > 8) shape = { type: "zone", i1: idxAt(Math.min(d0.x, p.x)), i2: idxAt(Math.max(d0.x, p.x)), top: series.coordinateToPrice(Math.min(d0.y, p.y)), bot: series.coordinateToPrice(Math.max(d0.y, p.y)) }; }
    else if (mode === "trend") { if (Math.abs(p.x - d0.x) > 6) shape = { type: "line", i1: idxAt(d0.x), i2: idxAt(p.x), p1: series.coordinateToPrice(d0.y), p2: series.coordinateToPrice(p.y) }; }
    if (shape && cb) cb(shape);
    redraw();
  }, true);
  function setMode(m, f) {
    mode = m; cb = f; el.classList.toggle("drawing", !!m);
    chart.applyOptions({ handleScroll: m ? false : { mouseWheel: true, pressedMouseMove: true, horzTouchDrag: true, vertTouchDrag: false }, handleScale: !m });
  }
  const fitAll = () => chart.timeScale().setVisibleLogicalRange({ from: -2, to: shown + 6 });
  return { chart, series, fitAll, setCandles, setCut, push, setAnn, show, setMode, fit, redraw, caption, get shown() { return shown; }, get data() { return data; },
    destroy() { chart.remove(); }, idxOfT };
}
