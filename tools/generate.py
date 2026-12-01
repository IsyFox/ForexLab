"""Gera exemplos reais, banco de exercícios e cenários de Market Replay a partir
dos dados OHLC (ejtraderLabs/historical-data, Apache-2.0)."""
import json, os, random, datetime as dt, sys
sys.path.insert(0, os.path.dirname(__file__))
from smc import *

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..")
random.seed(20261130)
SYMS = ["EURUSD", "GBPUSD", "USDJPY", "USDCHF", "AUDUSD", "USDCAD", "XAUUSD"]
TFS = {"h4": 3, "h1": 3, "m30": 3, "m15": 3}
TFLABEL = {"m15": "M15", "m30": "M30", "h1": "H1", "h4": "H4", "d1": "D1"}
DIGS = DIGITS


def fmt_t(t):
    return dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime("%d/%m/%Y %H:%M")


def fp(sym, p):
    return f"{p:.{DIGS[sym]}f}"


def build_events(sym, tf, c):
    k = TFS[tf]
    bos_list, hi, lo = structure(c, k)
    ihi, ilo = pivots(c, 2)
    A = atr(c)
    events = []
    for b in bos_list:
        q = quadrant(c, b, hi, lo)
        if not q or q["confirm"] >= len(c) - 60: continue
        rng = q["H"] - q["L"]
        a = A[b.i] or 0
        if a == 0 or rng < 3 * a: continue  # quadrantes demasiado pequenos são ignorados
        ev = dict(sym=sym, tf=tf, bos=b.__dict__, q=q, atr=a, rng=rng)
        # liquidez: ERL (extremos do quadrante) e IRL (swings internos k=2 dentro do quadrante)
        lo_i, hi_i = min(q["lo_i"], q["hi_i"]), max(q["lo_i"], q["hi_i"])
        irl_hi = [x for x in ihi if lo_i < x < hi_i and c[x][2] < q["H"] - 0.1 * rng]
        irl_lo = [x for x in ilo if lo_i < x < hi_i and c[x][3] > q["L"] + 0.1 * rng]
        ev["irl"] = [(x, c[x][2], 1) for x in irl_hi[-3:]] + [(x, c[x][3], -1) for x in irl_lo[-3:]]
        ev["erl"] = [(q["hi_i"], q["H"], 1), (q["lo_i"], q["L"], -1)]
        start = q["confirm"]; end = min(len(c) - 1, start + 120)
        sw = sweeps(c, ev["erl"] + ev["irl"], start, end)
        sw.sort(key=lambda s: s["i"])
        if sw:
            s = sw[0]
            s["kind"] = "ERL" if any(s["level_i"] == e[0] and s["side"] == e[2] for e in ev["erl"]) else "IRL"
            m = mss_after(c, s["i"], s["side"], ihi, ilo)
            ev["sweep"] = s
            if m:
                d = m["dir"]
                x = extreme_between(c, s["i"], m["i"], 1 if d < 0 else -1)
                f = [g for g in fvgs(c, x, m["i"] + 1, d) if g["i"] <= m["i"]]
                ob = order_block(c, max(0, x - 5), x, d)
                ev["mss"] = m; ev["ext"] = x; ev["fvg"] = f[-1] if f else None; ev["ob"] = ob
                # plano de referência
                buf = 0.1 * a
                if ev["fvg"]:
                    poi = dict(top=ev["fvg"]["top"], bot=ev["fvg"]["bot"], src="FVG")
                elif ob:
                    poi = dict(top=ob["top"], bot=ob["bot"], src="Order Block")
                else:
                    poi = None
                if poi:
                    entry = poi["bot"] if d < 0 else poi["top"]
                    sl = c[x][2] + buf if d < 0 else c[x][3] - buf
                    reversal = (d != q["dir"])
                    tp = q["eq"] if reversal else (q["H"] if d > 0 else q["L"])
                    # o alvo tem de estar do lado certo da entrada
                    if (d > 0 and tp > entry) or (d < 0 and tp < entry):
                        rr = abs(tp - entry) / abs(entry - sl) if entry != sl else 0
                        sim = simulate(c, m["i"] + 1, d, entry, sl, tp)
                        ev["plan"] = dict(dir=d, entry=entry, sl=sl, tp=tp, rr=round(rr, 2), poi=poi,
                                          reversal=reversal, sim=sim)
        events.append(ev)
    return events, (hi, lo, ihi, ilo, bos_list)


# ---------------------------------------------------------------- slices / anotações
def slice_c(c, a, b):
    a = max(0, a); b = min(len(c), b)
    return a, [[x[0], x[1], x[2], x[3], x[4]] for x in c[a:b]]


def rel(i, a):
    return None if i is None else i - a


def ann_quadrant(ev, a, end):
    q = ev["q"]; s = min(q["lo_i"], q["hi_i"]) - a
    return [
        dict(type="zone", top=q["H"], bot=q["eq"], i1=s, i2=end, role="premium", label="Premium (acima de 50%)"),
        dict(type="zone", top=q["eq"], bot=q["L"], i1=s, i2=end, role="discount", label="Discount (abaixo de 50%)"),
        dict(type="hline", price=q["eq"], i1=s, i2=end, role="eq", label="50% — equilíbrio"),
        dict(type="hline", price=q["H"], i1=q["hi_i"] - a, i2=end, role="liquidity", label="ERL (máxima do quadrante)"),
        dict(type="hline", price=q["L"], i1=q["lo_i"] - a, i2=end, role="liquidity", label="ERL (mínima do quadrante)"),
    ]


def ann_bos(ev, c, a):
    b = ev["bos"]; d = b["dir"]
    out = [dict(type="hline", price=b["level"], i1=b["swing"] - a, i2=b["i"] - a, role="structure",
                label="BOS" + (" ↑" if d > 0 else " ↓")),
           dict(type="marker", i=b["swing"] - a, pos="above" if d > 0 else "below", role="structure",
                label="Swing High quebrado" if d > 0 else "Swing Low quebrado")]
    if b["origin"] is not None:
        out.append(dict(type="marker", i=b["origin"] - a, pos="below" if d > 0 else "above", role="protected",
                        label="Ponto protegido"))
    return out


def ann_chain(ev, c, a, end):
    out = []
    s = ev.get("sweep")
    if s:
        out.append(dict(type="hline", price=s["level"], i1=s["level_i"] - a, i2=s["i"] - a + 2, role="liquidity",
                        label=f"Liquidez {s['kind']}"))
        out.append(dict(type="marker", i=s["i"] - a, pos="above" if s["side"] > 0 else "below", role="sweep",
                        label="Captura"))
    m = ev.get("mss")
    if m:
        out.append(dict(type="hline", price=m["level"], i1=m["ref"] - a, i2=m["i"] - a, role="structure",
                        label="MSS"))
        out.append(dict(type="marker", i=m["i"] - a, pos="below" if m["dir"] < 0 else "above", role="structure",
                        label="MSS"))
    if ev.get("fvg"):
        f = ev["fvg"]; out.append(dict(type="zone", top=f["top"], bot=f["bot"], i1=f["i"] - 1 - a, i2=min(end, f["i"] - a + 25),
                                       role="fvg", label="FVG"))
    if ev.get("ob"):
        o = ev["ob"]; out.append(dict(type="zone", top=o["top"], bot=o["bot"], i1=o["i"] - a, i2=min(end, o["i"] - a + 25),
                                      role="ob", label="Order Block"))
    return out


def ann_plan(ev, a, end):
    p = ev.get("plan")
    if not p: return []
    i0 = ev["mss"]["i"] - a
    return [dict(type="hline", price=p["entry"], i1=i0, i2=end, role="entry", label="Entrada (hipotética)"),
            dict(type="hline", price=p["sl"], i1=i0, i2=end, role="sl", label="Stop Loss"),
            dict(type="hline", price=p["tp"], i1=i0, i2=end, role="tp",
                 label="Take Profit (50%)" if p["reversal"] else "Take Profit (ERL)")]


def outcome_text(ev, sym):
    p = ev.get("plan")
    if not p: return None
    r = p["sim"]["result"]
    if r == "alvo": return f"O preço activou a entrada e atingiu o alvo ({p['rr']}R)."
    if r == "stop":
        return ("O preço activou a entrada e atingiu o stop" +
                (" — stop e alvo na mesma vela; aplicada a regra conservadora (conta como stop)." if p["sim"]["ambiguous"] else "."))
    if r == "nao_activada": return "O preço não regressou à zona de entrada: a operação hipotética nunca foi activada."
    return "A operação ficou em aberto no período disponível."


def meta(ev, c, a):
    return dict(sym=ev["sym"], name=NAMES[ev["sym"]], tf=TFLABEL[ev["tf"]], digits=DIGS[ev["sym"]],
                start=fmt_t(c[a][0]), source="ejtraderLabs/historical-data (Apache-2.0)",
                tz="Hora do servidor da fonte (≈UTC+2 inverno / UTC+3 verão)")


# ---------------------------------------------------------------- recolha
import pickle
CACHE = os.path.join(os.path.dirname(__file__), "..", "events.pkl")
ALL = []
DATA = {}
for sym in (SYMS if not os.path.exists(CACHE) else []):
    for tf in TFS:
        c = load(sym, tf)
        DATA[(sym, tf)] = c
        evs, _ = build_events(sym, tf, c)
        for e in evs: e["_c"] = (sym, tf)
        ALL.extend(evs)
        print(sym, tf, len(c), "eventos", len(evs), "com plano", sum(1 for e in evs if e.get("plan")), file=sys.stderr)

if os.path.exists(CACHE):
    ALL, DATA = pickle.load(open(CACHE, "rb"))
else:
    pickle.dump((ALL, DATA), open(CACHE, "wb"))
for e in ALL:
    p = e.get("plan")
    if p:
        eq = e["q"]["eq"]
        loc = (p["entry"] <= eq) if p["dir"] > 0 else (p["entry"] >= eq)
        p["loc_ok"] = loc; p["valid"] = loc and p["rr"] >= 1.5
random.shuffle(ALL)


def clarity(ev):
    m = ev.get("mss"); s = ev.get("sweep")
    if m and s:
        c = DATA[ev["_c"]]
        return abs(c[m["i"]][4] - m["level"]) / ev["atr"]
    b = ev["bos"]; c = DATA[ev["_c"]]
    return abs(c[b["i"]][4] - b["level"]) / ev["atr"]


def level_of(ev):
    cl = clarity(ev); tf = ev["tf"]
    if tf in ("h4", "h1") and cl >= 0.8: return "iniciante"
    if tf == "m15" or cl < 0.35: return "avancado"
    return "intermedio"


LV = ["iniciante", "intermedio", "avancado"]
LVLABEL = {"iniciante": "Iniciante", "intermedio": "Intermédio", "avancado": "Avançado"}


def pick(pred, n_per=10, distinct_key=lambda e: (e["sym"], e["tf"])):
    """Escolhe até n_per eventos por nível, diversificando instrumento/timeframe e datas."""
    out = {l: [] for l in LV}; used_dates = set()
    pools = {l: [e for e in ALL if pred(e) and level_of(e) == l] for l in LV}
    for l in LV:
        pool = pools[l]
        # round-robin por instrumento/timeframe para diversidade
        buckets = {}
        for e in pool: buckets.setdefault(distinct_key(e), []).append(e)
        keys = list(buckets); random.shuffle(keys)
        while len(out[l]) < n_per and any(buckets.values()):
            for k in keys:
                if buckets[k] and len(out[l]) < n_per:
                    e = buckets[k].pop()
                    c = DATA[e["_c"]]; day = (e["sym"], dt.datetime.fromtimestamp(c[e["bos"]["i"]][0]).date())
                    if day in used_dates or id(e) in USED: continue
                    used_dates.add(day); USED.add(id(e)); out[l].append(e)
    return out


USED = set()
EX = []  # exercícios


def write_ex(ex):
    EX.append({k: ex[k] for k in ("id", "lesson", "kind", "level", "sym", "tf", "title", "date")})
    with open(f"{OUT}/content/exercises/{ex['id']}.json", "w") as f:
        json.dump(ex, f, separators=(",", ":"))


def base_ex(ev, lesson, kind, level, n, a, cs, cut, title, prompt):
    c = DATA[ev["_c"]]
    return dict(id=f"{lesson}-{kind}-{level[:3]}-{n:02d}", lesson=lesson, kind=kind, level=level,
                levelLabel=LVLABEL[level], sym=NAMES[ev["sym"]], tf=TFLABEL[ev["tf"]], digits=DIGS[ev["sym"]],
                date=fmt_t(c[a + cut][0]), meta=meta(ev, c, a), candles=cs, cut=cut, title=title, prompt=prompt)


def tol_price(ev, frac=0.08):
    return max(ev["rng"] * frac, 0.15 * ev["atr"])


# L1 — estrutura e BOS (identificação visual: clicar a vela do BOS / o swing quebrado / ponto protegido)
sel = pick(lambda e: e["bos"]["origin"] is not None)
for l in LV:
    for n, ev in enumerate(sel[l], 1):
        c = DATA[ev["_c"]]; b = ev["bos"]
        a, cs = slice_c(c, b["swing"] - 70, b["i"] + 60)
        cut = b["i"] - a + 2
        variant = n % 3
        if variant == 0:
            target, tl, pr = b["i"], "Identificar o BOS", "Clica na vela que confirma a quebra de estrutura (BOS) — a primeira vela que FECHA além do último swing."
            why = f"A vela de {fmt_t(c[b['i']][0])} fecha em {fp(ev['sym'], c[b['i']][4])}, além do swing em {fp(ev['sym'], b['level'])}."
        elif variant == 1:
            target, tl, pr = b["swing"], "Identificar o swing quebrado", ("Houve uma quebra de estrutura nas últimas velas. Clica no Swing " +
                ("High" if b["dir"] > 0 else "Low") + " que foi quebrado.")
            why = f"O swing quebrado está em {fp(ev['sym'], b['level'])} ({fmt_t(c[b['swing']][0])})."
        else:
            target, tl, pr = b["origin"], "Identificar o ponto protegido", ("Após o BOS, clica no ponto protegido: o Swing " +
                ("Low" if b["dir"] > 0 else "High") + " que originou a impulsão que quebrou a estrutura.")
            why = f"O ponto protegido é o swing de {fmt_t(c[b['origin']][0])}, origem da impulsão."
        ex = base_ex(ev, "L1", "click", l, n, a, cs, cut, tl, pr)
        ex.update(ref=dict(targets=[target - a], tol=1 if l != "avancado" else 0), refAnn=ann_bos(ev, c, a),
                  explain=why, criteria=["Swing: extremo fractal com 3 velas de cada lado (H1/H4/M30/M15).",
                                         "BOS: fecho (não apenas pavio) além do último swing não quebrado.",
                                         "Tolerância: ±1 vela (iniciante/intermédio), exacta no avançado."])
        write_ex(ex)

# L2 — quadrante e 50% (marcar nível do equilíbrio / zona de desconto ou premium)
sel = pick(lambda e: True)
for l in LV:
    for n, ev in enumerate(sel[l], 1):
        c = DATA[ev["_c"]]; q = ev["q"]
        a, cs = slice_c(c, min(q["lo_i"], q["hi_i"]) - 50, q["confirm"] + 60)
        cut = q["confirm"] - a
        if n % 2:
            ex = base_ex(ev, "L2", "level", l, n, a, cs, cut, "Marcar o 50% do quadrante",
                         "O BOS já confirmou o quadrante operacional. Coloca uma linha horizontal no nível de 50% (equilíbrio) da perna.")
            ex.update(ref=dict(levels=[q["eq"]], tol=tol_price(ev, 0.06 if l == "avancado" else 0.1)))
        else:
            want = "discount" if q["dir"] > 0 else "premium"
            lab = "desconto (onde procurar compras)" if want == "discount" else "premium (onde procurar vendas)"
            ex = base_ex(ev, "L2", "zone", l, n, a, cs, cut, f"Delimitar a zona de {lab.split(' ')[0]}",
                         f"Desenha um rectângulo sobre a zona de {lab} do quadrante actual.")
            top, bot = (q["eq"], q["L"]) if want == "discount" else (q["H"], q["eq"])
            ex.update(ref=dict(zones=[dict(top=top, bot=bot)], minOverlap=0.6))
        ex.update(refAnn=ann_bos(ev, c, a) + ann_quadrant(ev, a, len(cs) - 1),
                  explain=f"Quadrante: mínima {fp(ev['sym'], q['L'])} → máxima {fp(ev['sym'], q['H'])}; 50% = {fp(ev['sym'], q['eq'])}.",
                  criteria=["Quadrante: do ponto protegido ao extremo da perna após o BOS (V2, 1:00).",
                            "50% = média entre máxima e mínima da perna (V1, 1:15).",
                            "Tolerância do nível: 10% do quadrante (6% no avançado)."])
        write_ex(ex)

# L3 — ERL e IRL
sel = pick(lambda e: len(e["irl"]) > 0)
for l in LV:
    for n, ev in enumerate(sel[l], 1):
        c = DATA[ev["_c"]]; q = ev["q"]
        a, cs = slice_c(c, min(q["lo_i"], q["hi_i"]) - 40, q["confirm"] + 60)
        cut = q["confirm"] - a
        base_ann = ann_bos(ev, c, a)
        if n % 2:
            ex = base_ex(ev, "L3", "level", l, n, a, cs, cut, "Marcar as duas ERL",
                         "Coloca duas linhas horizontais: a liquidez externa (ERL) na máxima e na mínima do quadrante.")
            ex.update(ref=dict(levels=[q["H"], q["L"]], tol=tol_price(ev, 0.05)))
        else:
            ex = base_ex(ev, "L3", "click", l, n, a, cs, cut, "Identificar liquidez interna (IRL)",
                         "Clica num swing interno DENTRO do quadrante onde se acumula liquidez interna (IRL). Qualquer IRL válida é aceite.")
            ex.update(ref=dict(targets=[x[0] - a for x in ev["irl"]], tol=1, any=True))
        irl_ann = [dict(type="marker", i=x[0] - a, pos="above" if x[2] > 0 else "below", role="liquidity", label="IRL") for x in ev["irl"]]
        ex.update(refAnn=base_ann + ann_quadrant(ev, a, len(cs) - 1)[3:] + irl_ann,
                  explain=f"ERL: {fp(ev['sym'], q['H'])} e {fp(ev['sym'], q['L'])}. IRL: {len(ev['irl'])} swing(s) internos dentro do quadrante.",
                  criteria=["ERL = máximas/mínimas do quadrante (V2, 1:59).",
                            "IRL = swings internos (fractal de 2 velas) dentro do quadrante, afastados ≥10% dos extremos (V2, 3:05).",
                            "Tolerância: 5% do quadrante para níveis; ±1 vela para cliques."])
        write_ex(ex)

# L4 — captura de liquidez: clicar a vela de captura; decidir confirmada / não confirmada
sel = pick(lambda e: "sweep" in e)
for l in LV:
    for n, ev in enumerate(sel[l], 1):
        c = DATA[ev["_c"]]; s = ev["sweep"]; q = ev["q"]
        a, cs = slice_c(c, min(q["lo_i"], q["hi_i"]) - 30, s["i"] + 70)
        ctx = ann_quadrant(ev, a, len(cs) - 1)[3:] + [dict(type="marker", i=x[0] - a, pos="above" if x[2] > 0 else "below", role="liquidity", label="IRL") for x in ev["irl"]]
        if n % 2:
            cut = s["i"] - a + 4
            ex = base_ex(ev, "L4", "click", l, n, a, cs, cut, "Identificar a captura de liquidez",
                         "As linhas mostram a liquidez do quadrante. Clica na vela que CAPTURA liquidez (pavio além do nível e fecho de volta para dentro).")
            ex.update(ref=dict(targets=[s["i"] - a], tol=0 if l == "avancado" else 1), context=ctx)
        else:
            cut = (ev["mss"]["i"] if "mss" in ev else s["i"] + 40) - a + 1
            cut = min(cut, len(cs) - 5)
            ok = "mss" in ev
            ex = base_ex(ev, "L4", "decision", l, n, a, cs, cut, "Captura confirmada ou não?",
                         "Observa o que aconteceu depois da captura de liquidez assinalada. Há confirmação para operar a inversão?")
            ex.update(ref=dict(options=["Sim — houve MSS (quebra da estrutura interna) após a captura",
                                        "Não — sem quebra da estrutura interna: não operar"], answer=0 if ok else 1),
                      context=ctx + [dict(type="marker", i=s["i"] - a, pos="above" if s["side"] > 0 else "below", role="sweep", label="Captura")])
        ex.update(refAnn=ann_chain(ev, c, a, len(cs) - 1)[:4],
                  explain=(f"Captura de {s['kind']} em {fmt_t(c[s['i']][0])}: pavio além de {fp(ev['sym'], s['level'])} com fecho de volta. " +
                           ("Seguiu-se MSS em " + fmt_t(c[ev['mss']['i']][0]) + "." if "mss" in ev else "Não houve MSS dentro da janela de 40 velas — a captura não foi confirmada.")),
                  criteria=["Captura: pavio ultrapassa o nível e a vela fecha de volta (fecho além = rompimento, não captura).",
                            "Confirmação: MSS antes de o preço fazer novo extremo, até 40 velas (V2, 6:47).",
                            "Não se avalia pelo preço ter subido ou descido depois."])
        write_ex(ex)

# L5 — MSS / CHoCH
sel = pick(lambda e: "mss" in e)
for l in LV:
    for n, ev in enumerate(sel[l], 1):
        c = DATA[ev["_c"]]; s = ev["sweep"]; m = ev["mss"]
        a, cs = slice_c(c, s["i"] - 60, m["i"] + 60)
        cut = m["i"] - a + 2
        ex = base_ex(ev, "L5", "click", l, n, a, cs, cut, "Identificar o MSS",
                     "Depois da captura assinalada, clica na vela que confirma o MSS (primeiro fecho além do último swing interno oposto).")
        ex.update(ref=dict(targets=[m["i"] - a], tol=1 if l != "avancado" else 0),
                  context=[dict(type="marker", i=s["i"] - a, pos="above" if s["side"] > 0 else "below", role="sweep", label="Captura")],
                  refAnn=ann_chain(ev, c, a, len(cs) - 1)[:4],
                  explain=f"Swing interno de referência em {fp(ev['sym'], m['level'])}; o MSS confirma-se com o fecho de {fmt_t(c[m['i']][0])}.",
                  criteria=["Estrutura interna: swings fractais de 2 velas.",
                            "MSS: fecho além do swing interno oposto mais recente anterior à captura (V1, 12:51; V2, 8:24).",
                            "Se o preço fizer novo extremo antes do MSS, a captura deixa de ser válida."])
        write_ex(ex)

# L6 — POI: FVG / Order Block
sel = pick(lambda e: "mss" in e and (e.get("fvg") or e.get("ob")))
for l in LV:
    for n, ev in enumerate(sel[l], 1):
        c = DATA[ev["_c"]]; s = ev["sweep"]; m = ev["mss"]
        a, cs = slice_c(c, s["i"] - 50, m["i"] + 60)
        cut = m["i"] - a + 2
        use_fvg = ev.get("fvg") and (n % 2 or not ev.get("ob"))
        z = ev["fvg"] if use_fvg else ev["ob"]
        nm = "Fair Value Gap" if use_fvg else "Order Block"
        ex = base_ex(ev, "L6", "zone", l, n, a, cs, cut, f"Delimitar o {nm}",
                     f"Houve captura e MSS. Desenha a zona do {nm} deixado pelo deslocamento" + (" (lacuna entre a vela 1 e a vela 3)." if use_fvg else " (última vela contrária antes do deslocamento)."))
        ex.update(ref=dict(zones=[dict(top=z["top"], bot=z["bot"])], minOverlap=0.5),
                  context=ann_chain(ev, c, a, len(cs) - 1)[:4],
                  refAnn=[x for x in ann_chain(ev, c, a, len(cs) - 1) if x["role"] in ("fvg", "ob")],
                  explain=f"{nm}: {fp(ev['sym'], z['bot'])} – {fp(ev['sym'], z['top'])}.",
                  criteria=["FVG: lacuna entre a máxima da vela 1 e a mínima da vela 3 (alta), ou o inverso (baixa).",
                            "Order Block: última vela de sentido contrário antes do deslocamento que gerou o MSS.",
                            "Aceite se o teu rectângulo cobrir ≥50% da zona e não for mais de 2,5× maior."])
        write_ex(ex)

# L7 — modelo de entrada: simulação de operação
sel = pick(lambda e: "plan" in e and e["plan"]["valid"] and e["plan"]["sim"]["result"] in ("alvo", "stop", "nao_activada"))
for l in LV:
    for n, ev in enumerate(sel[l], 1):
        c = DATA[ev["_c"]]; s = ev["sweep"]; m = ev["mss"]; p = ev["plan"]
        a, cs = slice_c(c, min(ev["q"]["lo_i"], ev["q"]["hi_i"]) - 20, m["i"] + 150)
        cut = m["i"] - a + 1
        ex = base_ex(ev, "L7", "trade", l, n, a, cs, cut, "Planear a operação hipotética",
                     "Com o contexto assinalado, escolhe a direcção e define entrada, Stop Loss e Take Profit segundo o modelo. Depois revela o desenvolvimento.")
        ex.update(ref=dict(dir=p["dir"], entry=p["entry"], sl=p["sl"], tp=p["tp"], poi=p["poi"], ext=c[ev["ext"]][2] if p["dir"] < 0 else c[ev["ext"]][3],
                           eq=ev["q"]["eq"], erl=[ev["q"]["H"], ev["q"]["L"]], tol=tol_price(ev, 0.06), reversal=p["reversal"]),
                  context=ann_quadrant(ev, a, len(cs) - 1) + ann_chain(ev, c, a, len(cs) - 1)[:4],
                  refAnn=ann_chain(ev, c, a, len(cs) - 1)[4:] + ann_plan(ev, a, len(cs) - 1),
                  outcome=outcome_text(ev, ev["sym"]),
                  explain=(f"Referência: {'venda' if p['dir'] < 0 else 'compra'} no {p['poi']['src']} ({fp(ev['sym'], p['entry'])}), "
                           f"stop além do extremo da captura ({fp(ev['sym'], p['sl'])}), alvo em {fp(ev['sym'], p['tp'])} "
                           f"({'50% do quadrante' if p['reversal'] else 'ERL'}); relação ≈ {p['rr']}R."),
                  criteria=["Direcção = sentido do MSS.", "Entrada no limite proximal do POI (FVG ou Order Block).",
                            "Stop além do extremo da captura (ponto protegido).",
                            "Alvo: 50% do quadrante em reversões (V1, 9:52) ou ERL em continuações (V2, 7:33).",
                            "A correcção avalia as regras, não o resultado. Mesma vela com SL e TP = stop (regra conservadora)."])
        write_ex(ex)

# L8 — cenários (decisão: que operar?) incluindo cenários sem operação
def scen_label(ev):
    if not (ev.get("plan") and ev["plan"]["valid"]): return 2
    return 0 if ev["plan"]["dir"] > 0 else 1

def why_not(ev):
    if "mss" not in ev: return "sem MSS: não há confirmação para operar."
    p = ev.get("plan")
    if not p: return "houve MSS, mas não ficou um POI (FVG/Order Block) utilizável nem alvo coerente."
    if not p["loc_ok"]: return ("houve MSS, mas a entrada ficaria " + ("acima de 50% (zona premium) para uma compra" if p["dir"] > 0 else "abaixo de 50% (zona de desconto) para uma venda") + " — localização desfavorável (V1, 0:50–3:42).")
    return f"houve MSS, mas a relação risco/retorno até ao alvo seria apenas {p['rr']}R (< 1,5R)."
VAL = lambda e: e.get("plan") and e["plan"]["valid"]
_b = pick(lambda e: VAL(e) and e["plan"]["dir"] > 0, 4)
_s = pick(lambda e: VAL(e) and e["plan"]["dir"] < 0, 3)
_n = pick(lambda e: "sweep" in e and not VAL(e), 3)
sel = {l: _b[l] + _s[l] + _n[l] for l in LV}
for l in sel: random.shuffle(sel[l])
for l in LV:
    for n, ev in enumerate(sel[l], 1):
        c = DATA[ev["_c"]]; s = ev["sweep"]; q = ev["q"]
        endi = ev["mss"]["i"] + 1 if "mss" in ev else s["i"] + 40
        a, cs = slice_c(c, min(q["lo_i"], q["hi_i"]) - 20, endi + 120)
        cut = min(endi - a, len(cs) - 5)
        ans = scen_label(ev)
        ex = base_ex(ev, "L8", "decision", l, n, a, cs, cut, "Análise de cenário",
                     "Analisa o quadrante, a liquidez capturada e a estrutura interna até à última vela visível. Qual é a decisão segundo a metodologia?")
        ex.update(ref=dict(options=["Procurar COMPRA no próximo POI", "Procurar VENDA no próximo POI", "Não operar — falta confirmação"], answer=ans),
                  context=ann_quadrant(ev, a, len(cs) - 1)[2:] + [dict(type="marker", i=s["i"] - a, pos="above" if s["side"] > 0 else "below", role="sweep", label="Captura")],
                  refAnn=ann_chain(ev, c, a, len(cs) - 1) + (ann_plan(ev, a, len(cs) - 1) if ans < 2 else []),
                  outcome=outcome_text(ev, ev["sym"]),
                  explain=(f"Captura de {s['kind']} {'nas máximas' if s['side'] > 0 else 'nas mínimas'}; " +
                           (f"MSS {'de alta' if ev['mss']['dir'] > 0 else 'de baixa'} com POI em zona {'de desconto' if ev['plan']['dir'] > 0 else 'premium'} e ≈{ev['plan']['rr']}R até ao alvo." if ans < 2 else why_not(ev))),
                  criteria=["Liquidez capturada + quebra da estrutura interna = confirmação (V2, cenários 1–4).",
                            "Localização: compras só com entrada abaixo de 50%, vendas acima de 50% (V1); relação ≥ 1,5R.",
                            "Sem MSS, a captura pode ser só continuação para o nível seguinte (V2, 10:15).",
                            "A decisão avalia-se pelas regras, não pelo resultado posterior."])
        write_ex(ex)

json.dump(EX, open(f"{OUT}/content/exercises/index.json", "w"), ensure_ascii=False, separators=(",", ":"))
print("exercícios:", len(EX), file=sys.stderr)
from collections import Counter
print(Counter((e["lesson"], e["level"]) for e in EX), file=sys.stderr)

# ---------------------------------------------------------------- exemplos reais por aula (5 por aula: sucesso, falha, ambíguo)
EXAMPLES = {}
def ex_pack(ev, lesson, a, cs, cut, ann_before, ann_after, title, context, explain, outcome, cond):
    c = DATA[ev["_c"]]
    return dict(title=title, meta=meta(ev, c, a), date=fmt_t(c[a + cut][0]), candles=cs, cut=cut,
                annBefore=ann_before, annAfter=ann_after, context=context, explain=explain, outcome=outcome, conditions=cond)

def choose(pred, n):
    pool = [e for e in ALL if pred(e) and id(e) not in USED]
    pool.sort(key=lambda e: -clarity(e))
    out = []; seen = set()
    for e in pool:
        if e["sym"] in seen and len(seen) < 7: continue
        seen.add(e["sym"]); out.append(e); USED.add(id(e))
        if len(out) >= n: break
    return out

def kind_mix(lesson_pred, n=6):
    good = choose(lambda e: lesson_pred(e) and e.get("plan") and e["plan"]["valid"] and e["plan"]["sim"]["result"] == "alvo", 2)
    bad = choose(lambda e: lesson_pred(e) and e.get("plan") and e["plan"]["valid"] and e["plan"]["sim"]["result"] == "stop", 2)
    amb = choose(lambda e: lesson_pred(e) and (("sweep" in e and "mss" not in e) or (e.get("plan") and e["plan"]["valid"] and e["plan"]["sim"]["result"] == "nao_activada")), 2)
    return [("bem-sucedido", e) for e in good] + [("malsucedido", e) for e in bad] + [("ambíguo / sem confirmação", e) for e in amb]

for lesson in ["L1", "L2", "L3", "L4", "L5", "L6", "L7", "L8"]:
    items = []
    for tag, ev in kind_mix(lambda e: "sweep" in e):
        c = DATA[ev["_c"]]; q = ev["q"]; s = ev["sweep"]
        a, cs = slice_c(c, min(q["lo_i"], q["hi_i"]) - 25, (ev["mss"]["i"] if "mss" in ev else s["i"]) + 110)
        cut = (ev["mss"]["i"] + 1 if "mss" in ev else s["i"] + 20) - a
        end = len(cs) - 1
        bos_a = ann_bos(ev, c, a); qa = ann_quadrant(ev, a, end); ch = ann_chain(ev, c, a, end); pl = ann_plan(ev, a, end) if ev.get("plan") and ev["plan"]["valid"] else []
        focus = {"L1": bos_a, "L2": bos_a + qa, "L3": qa[3:] + [dict(type="marker", i=x[0] - a, pos="above" if x[2] > 0 else "below", role="liquidity", label="IRL") for x in ev["irl"]],
                 "L4": qa[3:] + ch[:2], "L5": ch[:4], "L6": ch[:4] + ch[4:], "L7": qa + ch + pl, "L8": qa[2:] + ch + pl}[lesson]
        ctx = (f"{NAMES[ev['sym']]} em {TFLABEL[ev['tf']]}: BOS {'de alta' if ev['bos']['dir'] > 0 else 'de baixa'} em {fmt_t(c[ev['bos']['i']][0])} "
               f"definiu um quadrante entre {fp(ev['sym'], q['L'])} e {fp(ev['sym'], q['H'])} (50% = {fp(ev['sym'], q['eq'])}). "
               f"Em {fmt_t(c[s['i']][0])} o preço capturou liquidez {s['kind']} {'nas máximas' if s['side'] > 0 else 'nas mínimas'} ({fp(ev['sym'], s['level'])}).")
        if "mss" in ev:
            ctx += f" Seguiu-se um MSS {'de alta' if ev['mss']['dir'] > 0 else 'de baixa'} em {fmt_t(c[ev['mss']['i']][0])}."
        else:
            ctx += " Não houve MSS na janela de 40 velas."
        cond = ["Confirmação: MSS após a captura, antes de novo extremo.",
                "Invalidação: novo extremo além da vela de captura antes do MSS, ou fecho além do stop após a entrada."]
        items.append(ex_pack(ev, lesson, a, cs, cut, [x for x in focus if x["role"] in ("liquidity", "structure", "protected", "premium", "discount", "eq")][:6] if lesson in ("L4", "L5", "L6", "L7", "L8") else [], focus,
                             f"{NAMES[ev['sym']]} · {TFLABEL[ev['tf']]} · {tag}", ctx,
                             "Gráfico anotado gerado pelas mesmas regras usadas nos exercícios (ver Critérios).",
                             (outcome_text(ev, ev["sym"]) if pl else "Sem operação de referência: " + why_not(ev)), cond))
    EXAMPLES[lesson] = items
    json.dump(items, open(f"{OUT}/content/examples/{lesson}.json", "w"), ensure_ascii=False, separators=(",", ":"))
print("exemplos:", {k: len(v) for k, v in EXAMPLES.items()}, file=sys.stderr)

# ---------------------------------------------------------------- Market Replay (base M15; TFs superiores agregados no navegador)
REPLAY = []
for k, sym in enumerate(SYMS * 2):
    c = DATA[(sym, "m15")]
    for _ in range(50):
        st = random.randint(500, len(c) - 3000)
        seg = c[st:st + 2400]
        gaps = sum(1 for x, y in zip(seg, seg[1:]) if y[0] - x[0] > 4 * 86400)
        if gaps == 0: break
    a, cs = slice_c(c, st, st + 2400)
    cut = 1400
    rid = f"R{k + 1:02d}-{sym}"
    evs, _ = build_events(sym, "m15", [tuple(x) for x in cs])
    notes = []
    for e in evs:
        if e["bos"]["i"] < cut: continue
        cc = cs
        line = f"{fmt_t(cc[e['bos']['i']][0])} — BOS {'de alta' if e['bos']['dir'] > 0 else 'de baixa'} (quadrante {fp(sym, e['q']['L'])}–{fp(sym, e['q']['H'])})."
        if "sweep" in e: line += f" Captura de {e['sweep']['kind']} em {fmt_t(cc[e['sweep']['i']][0])}."
        if "mss" in e: line += f" MSS em {fmt_t(cc[e['mss']['i']][0])}."
        notes.append(dict(i=e["bos"]["i"], text=line))
    item = dict(id=rid, sym=NAMES[sym], digits=DIGS[sym], tf="M15", start=fmt_t(cs[0][0]), cutDate=fmt_t(cs[cut][0]),
                candles=cs, cut=cut, notes=notes[:40], meta=dict(source="ejtraderLabs/historical-data (Apache-2.0)",
                tz="Hora do servidor da fonte (≈UTC+2/UTC+3)"))
    json.dump(item, open(f"{OUT}/data/scenarios/{rid}.json", "w"), separators=(",", ":"))
    REPLAY.append(dict(id=rid, sym=NAMES[sym], start=fmt_t(cs[0][0]), cutDate=fmt_t(cs[cut][0])))
json.dump(REPLAY, open(f"{OUT}/data/scenarios/index.json", "w"), ensure_ascii=False)
print("replay:", len(REPLAY), file=sys.stderr)
