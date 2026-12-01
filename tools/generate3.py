"""Módulos 3 e 4 (V5–V9): regras do Order Block, FVG (V7), liquidez de topos/fundos iguais (V6),
oferta e procura (V8) e estratégia de um só timeframe (V9)."""
import json, os, sys, random, pickle, datetime as dt
from collections import Counter
sys.path.insert(0, os.path.dirname(__file__))
from smc import *

ROOT = os.path.join(os.path.dirname(__file__), "..")
OUT = sys.argv[1] if len(sys.argv) > 1 else ROOT
ALL, DATA = pickle.load(open(os.path.join(ROOT, "events.pkl"), "rb"))
random.seed(20261202)
SYMS = ["EURUSD", "GBPUSD", "USDJPY", "USDCHF", "AUDUSD", "USDCAD", "XAUUSD"]
TFL = {"m15": "M15", "m30": "M30", "h1": "H1", "h4": "H4"}
LV = ["iniciante", "intermedio", "avancado"]; LVL = {"iniciante": "Iniciante", "intermedio": "Intermédio", "avancado": "Avançado"}
TF_OF = {"iniciante": "h1", "intermedio": "m30", "avancado": "m15"}
SRC = "ejtraderLabs/historical-data (Apache-2.0)"; TZ = "Hora do servidor da fonte (≈UTC+2 inverno / UTC+3 verão)"
fmt = lambda t: dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime("%d/%m/%Y %H:%M")
fp = lambda s, p: f"{p:.{DIGITS[s]}f}"
STRUCT, ATRS = {}, {}
def S(key):
    if key not in STRUCT: STRUCT[key] = structure(DATA[key], 3)
    return STRUCT[key]
def A(key):
    if key not in ATRS: ATRS[key] = atr(DATA[key])
    return ATRS[key]
def sl_(c, a, b): a = max(0, a); b = min(len(c), b); return a, [list(x) for x in c[a:b]]
def meta(sym, tf, c, a): return dict(sym=sym, name=NAMES[sym], tf=TFL[tf], digits=DIGITS[sym], start=fmt(c[a][0]), source=SRC, tz=TZ)
EX = []
def write(ex):
    EX.append({k: ex[k] for k in ("id", "lesson", "kind", "level", "sym", "tf", "title", "date")})
    json.dump(ex, open(f"{OUT}/content/exercises/{ex['id']}.json", "w"), separators=(",", ":"))
def base(lesson, kind, lvl, n, sym, tf, c, a, cs, cut, title, prompt):
    return dict(id=f"{lesson}-{kind}-{lvl[:3]}-{n:02d}", lesson=lesson, kind=kind, level=lvl, levelLabel=LVL[lvl], sym=NAMES[sym], tf=TFL[tf],
                digits=DIGITS[sym], date=fmt(c[a + cut - 1][0]), meta=meta(sym, tf, c, a), candles=cs, cut=cut, title=title, prompt=prompt)
def spread(pool, n):
    """escolhe n itens alternando instrumentos e espaçando datas"""
    by = {}
    for it in pool: by.setdefault(it["sym"], []).append(it)
    for v in by.values(): random.shuffle(v)
    out = []; keys = list(by)
    while len(out) < n and any(by.values()):
        for k in keys:
            if by[k] and len(out) < n: out.append(by[k].pop())
    return out
def sim_txt(r, rr):
    return {"alvo": f"Entrada activada e alvo atingido ({rr}R).", "stop": "Entrada activada e stop atingido" + (" (stop e alvo na mesma vela: regra conservadora)." if r["ambiguous"] else "."),
            "nao_activada": "O preço não chegou à entrada: não se executa (V9, 16:30).", "em_aberto": "Em aberto no fim do período disponível."}[r["result"]]

# ============================================================ detectores
def ob_candidates(sym, tf):
    """vela contrária antes de um deslocamento (corpo > 1,2×ATR) + avaliação das 3 regras do V5."""
    key = (sym, tf); c = DATA[key]; a = A(key); bos, _, _ = S(key)
    bos_i = {}
    for b in bos: bos_i.setdefault(b.dir, []).append(b.i)
    out = []; i = 50
    while i < len(c) - 200:
        body = c[i][4] - c[i][1]
        if a[i] and abs(body) > 1.2 * a[i]:
            d = 1 if body > 0 else -1
            ob = None
            for j in range(i - 1, i - 4, -1):
                if (d > 0 and c[j][4] < c[j][1]) or (d < 0 and c[j][4] > c[j][1]): ob = j; break
            if ob is not None:
                ineff = any((d > 0 and c[k - 1][2] < c[k + 1][3]) or (d < 0 and c[k - 1][3] > c[k + 1][2]) for k in range(ob + 1, i + 2))
                made_bos = any(i <= x <= i + 20 for x in bos_i.get(d, []))
                top, bot = c[ob][2], c[ob][3]
                touches = [k for k in range(i + 2, min(len(c), i + 160)) if (d > 0 and c[k][3] <= top) or (d < 0 and c[k][2] >= bot)]
                if touches:
                    # agrupa toques: cada regresso após afastamento conta como nova utilização
                    uses = [touches[0]] + [t for p, t in zip(touches, touches[1:]) if t - p > 3]
                    out.append(dict(sym=sym, tf=tf, ob=ob, disp=i, d=d, top=top, bot=bot, ineff=ineff, bos=made_bos, uses=uses[:3], atr=a[i]))
                i += 4; continue
        i += 1
    return out

def fvg_v7(sym, tf):
    """três velas no mesmo sentido com lacuna entre a vela 1 e a vela 3, a favor do último BOS (continuação)."""
    key = (sym, tf); c = DATA[key]; a = A(key); bos, _, _ = S(key)
    last_dir = [0] * len(c); k = 0; cur = 0
    for b in bos:
        while k < b.i and k < len(c): last_dir[k] = cur; k += 1
        cur = b.dir
    while k < len(c): last_dir[k] = cur; k += 1
    out = []; i = 60
    while i < len(c) - 300:
        c1, c2, c3 = c[i - 1], c[i], c[i + 1]
        dirs = [1 if x[4] > x[1] else -1 for x in (c1, c2, c3)]
        if len(set(dirs)) == 1:
            d = dirs[0]
            if (d > 0 and c1[2] < c3[3]) or (d < 0 and c1[3] > c3[2]):
                top, bot = (c3[3], c1[2]) if d > 0 else (c1[3], c3[2])
                if last_dir[i] == d and a[i] and (top - bot) > 0.15 * a[i]:
                    entry = top if d > 0 else bot
                    sl = c2[3] if d > 0 else c2[2]
                    if (entry - sl) * d > 0:
                        tp = entry + 2 * (entry - sl)
                        sim = simulate(c, i + 2, d, entry, sl, tp, max_bars=120)
                        out.append(dict(sym=sym, tf=tf, i=i, d=d, top=top, bot=bot, entry=entry, sl=sl, tp=tp, sim=sim, atr=a[i]))
                        i += 3; continue
        i += 1
    return out

def equal_levels(sym, tf):
    """topos/fundos iguais (V6): dois swings (2 velas) a ≤0,1×ATR, até 40 velas, sem ultrapassagem entre eles."""
    key = (sym, tf); c = DATA[key]; a = A(key); hi, lo = pivots(c, 2); out = []
    for piv, side in ((hi, 1), (lo, -1)):
        for p, q in zip(piv, piv[1:]):
            if not (4 <= q - p <= 40) or not a[q]: continue
            v1, v2 = (c[p][2], c[q][2]) if side > 0 else (c[p][3], c[q][3])
            if abs(v1 - v2) > 0.1 * a[q]: continue
            lvl = max(v1, v2) if side > 0 else min(v1, v2)
            if any((side > 0 and c[k][2] > lvl) or (side < 0 and c[k][3] < lvl) for k in range(p + 1, q)): continue
            sw = None
            for k in range(q + 3, min(len(c) - 60, q + 100)):
                if (side > 0 and c[k][4] > lvl) or (side < 0 and c[k][4] < lvl): sw = dict(i=k, kind="rompimento"); break
                if (side > 0 and c[k][2] > lvl) or (side < 0 and c[k][3] < lvl): sw = dict(i=k, kind="captura"); break
            if sw: out.append(dict(sym=sym, tf=tf, p=p, q=q, side=side, lvl=lvl, sw=sw, atr=a[q]))
    return out

def sd_zones(sym, tf, W=16):
    """oferta/procura (V8): acumulação de W velas com amplitude ≤2×ATR, saída forte (fecho além e deslocamento ≥ amplitude), pullback ≥50% da zona."""
    key = (sym, tf); c = DATA[key]; a = A(key); out = []; i = 100
    while i < len(c) - 300:
        hh = max(x[2] for x in c[i - W:i]); ll = min(x[3] for x in c[i - W:i]); rng = hh - ll
        if a[i] and 0 < rng <= 2.0 * a[i]:
            brk = None
            for k in range(i, i + 8):
                if c[k][4] < ll: brk = (k, -1); break
                if c[k][4] > hh: brk = (k, 1); break
            if brk:
                k, d = brk
                ext_i = max(range(k, k + 12), key=lambda j: -c[j][3]) if d < 0 else max(range(k, k + 12), key=lambda j: c[j][2])
                ext = c[ext_i][3] if d < 0 else c[ext_i][2]
                if abs(ext - (ll if d < 0 else hh)) >= rng:
                    mid = (hh + ll) / 2; pb = None
                    for j in range(ext_i + 1, ext_i + 80):
                        if (d < 0 and c[j][4] > hh) or (d > 0 and c[j][4] < ll): break  # zona anulada
                        if (d < 0 and c[j][2] >= mid) or (d > 0 and c[j][3] <= mid): pb = j; break
                    ob = order_block(c, i - W, k, d)
                    out.append(dict(sym=sym, tf=tf, a0=i - W, a1=i - 1, brk=k, d=d, hh=hh, ll=ll, mid=mid, ext_i=ext_i, ext=ext, pb=pb, ob=ob, atr=a[i]))
                    i += W; continue
        i += 4
    return out

print("a detectar…", file=sys.stderr)
POOL = {"ob": [], "fvg": [], "eq": [], "sd": []}
for sym in SYMS:
    for tf in ("h1", "m30", "m15"):
        POOL["ob"] += ob_candidates(sym, tf); POOL["fvg"] += fvg_v7(sym, tf)
        POOL["eq"] += equal_levels(sym, tf); POOL["sd"] += sd_zones(sym, tf)
print({k: len(v) for k, v in POOL.items()}, file=sys.stderr)

# ============================================================ L13 — Order Block: quantas regras cumpre?
def rules_at(o, u):  # u = índice da utilização em análise (0 = primeira)
    return dict(ineff=o["ineff"], bos=o["bos"], unmit=(u == 0))
for l in LV:
    tf = TF_OF[l]
    pool = [o for o in POOL["ob"] if o["tf"] == tf]
    # equilíbrio de classes: 3 regras / 2 regras / <2 regras
    def cls(o, u): r = rules_at(o, u); n = sum(r.values()); return 0 if n == 3 else 1 if n == 2 else 2
    picks = []
    for want, cnt in ((0, 4), (1, 3), (2, 3)):
        cand = [(o, u) for o in pool for u in range(len(o["uses"])) if cls(o, u) == want]
        random.shuffle(cand); seen = set()
        for o, u in cand:
            if o["sym"] in seen and len(seen) < 7: continue
            seen.add(o["sym"]); picks.append((o, u, want))
            if sum(1 for p in picks if p[2] == want) >= cnt: break
    random.shuffle(picks)
    for n, (o, u, want) in enumerate(picks, 1):
        sym = o["sym"]; c = DATA[(sym, tf)]; t = o["uses"][u]
        a, cs = sl_(c, o["ob"] - 60, t + 60); cut = t - a + 1; end = len(cs) - 1; r = rules_at(o, u)
        zone = dict(type="zone", top=o["top"], bot=o["bot"], i1=o["ob"] - a, i2=end, role="ob", label="Order Block em análise")
        held = next((k for k in range(t, min(len(c), t + 40)) if (o["d"] > 0 and c[k][4] < o["bot"]) or (o["d"] < 0 and c[k][4] > o["top"])), None)
        ex = base("L13", "decision", l, n, sym, tf, c, a, cs, cut, "Quantas regras cumpre este Order Block?",
                  "O preço está a regressar ao Order Block assinalado. Avalia-o pelas três regras do V5 (ineficiência, quebra de estrutura, uso único).")
        ex.update(context=[zone], ref=dict(options=["Cumpre as 3 regras", "Cumpre 2 regras — utilizável segundo o V5", "Cumpre menos de 2 regras — não usar"], answer=want),
                  refAnn=[zone, dict(type="marker", i=o["disp"] - a, pos="above" if o["d"] > 0 else "below", role="bull" if o["d"] > 0 else "bear", label="deslocamento")] +
                         [dict(type="marker", i=x - a, pos="below" if o["d"] > 0 else "above", role="invalid", label=f"{k + 1}.º toque") for k, x in enumerate(o["uses"][:u])],
                  explain=" · ".join([("✓" if r["ineff"] else "✗") + " ineficiência (FVG no deslocamento)", ("✓" if r["bos"] else "✗") + " quebra de estrutura até 20 velas depois",
                                      ("✓ não mitigado (primeiro regresso)" if r["unmit"] else f"✗ já mitigado ({u} toque(s) anterior(es))")]) +
                          (". Reacção posterior: o preço fechou além do OB nas 40 velas seguintes." if held else ". Reacção posterior: o OB aguentou nas 40 velas seguintes."),
                  criteria=["V5, 01:46: ineficiência (lacuna/momentum) no deslocamento.", "V5, 02:12: o deslocamento quebra estrutura (BOS por fecho, até 20 velas).",
                            "V5, 02:51: uso único — um OB já tocado foi mitigado.", "V5, 05:39: \"pelo menos duas\" das três regras.", "A reacção posterior é mostrada, mas não entra na avaliação."])
        write(ex)

# ============================================================ L14 — FVG segundo o V7
for l in LV:
    tf = TF_OF[l]; pool = spread([f for f in POOL["fvg"] if f["tf"] == tf and f["sim"]["result"] in ("alvo", "stop")], 10)
    for n, f in enumerate(pool, 1):
        sym = f["sym"]; c = DATA[(sym, tf)]; i = f["i"]; d = f["d"]
        a, cs = sl_(c, i - 70, i + 90); end = len(cs) - 1
        zone = dict(type="zone", top=f["top"], bot=f["bot"], i1=i - 1 - a, i2=end, role="fvg", label="FVG (vela 1 → vela 3)")
        crit = ["V7, 01:01: três velas no mesmo sentido; lacuna entre a vela 1 e a vela 3.", "V7, 06:26: modelo de continuação — só a favor do último BOS.",
                "V7, 04:36: entrada no primeiro toque, stop no extremo da vela 2, alvo ≥ 1:2."]
        if n % 2:
            ex = base("L14", "zone", l, n, sym, tf, c, a, cs, i + 2 - a, "Delimitar o FVG (V7)",
                      "As três últimas velas fecharam no mesmo sentido. Desenha o Fair Value Gap entre a vela 1 e a vela 3.")
            ex.update(ref=dict(zones=[dict(top=f["top"], bot=f["bot"])], minOverlap=0.6), refAnn=[zone], criteria=crit + ["Aceite se cobrir ≥60% da lacuna e não for mais de 2,5× maior."],
                      explain=f"FVG {'de alta' if d > 0 else 'de baixa'}: {fp(sym, f['bot'])} – {fp(sym, f['top'])}. Desenvolvimento do plano do V7: {sim_txt(f['sim'], 2.0)}")
        else:
            ex = base("L14", "trade", l, n, sym, tf, c, a, cs, i + 2 - a, "Executar o FVG como no V7",
                      "Formou-se um FVG a favor do fluxo. Planeia a ordem como o autor no V7: entrada no primeiro toque, stop no extremo da vela 2, alvo mínimo 1:2.")
            tol = max(0.15 * f["atr"], 0.1 * abs(f["entry"] - f["sl"]))
            ex.update(context=[zone], ref=dict(dir=d, entry=f["entry"], sl=f["sl"] - (tol * 0.01) * d, tp=f["tp"], poi=dict(top=f["top"], bot=f["bot"], src="FVG"),
                      ext=f["sl"] + 0.5 * tol * d, eq=None, erl=[], tps=[f["tp"]], tpTol=abs(f["entry"] - f["sl"]) * 0.6, tpMinR=2, slLabel="extremo da vela 2", tpLabel="pelo menos 1:2", tol=tol, reversal=False),
                      refAnn=[zone, dict(type="hline", price=f["entry"], i1=i + 1 - a, i2=end, role="entry", label="Entrada"),
                              dict(type="hline", price=f["sl"], i1=i - a, i2=end, role="sl", label="Stop (vela 2)"), dict(type="hline", price=f["tp"], i1=i + 1 - a, i2=end, role="tp", label="Alvo 1:2")],
                      outcome=sim_txt(f["sim"], 2.0), criteria=crit,
                      explain=f"Referência: {'compra' if d > 0 else 'venda'} a {fp(sym, f['entry'])}, stop {fp(sym, f['sl'])} (vela 2), alvo {fp(sym, f['tp'])} (2R).")
        write(ex)

# ============================================================ L15 — liquidez de topos/fundos iguais
for l in LV:
    tf = TF_OF[l]; pool = spread([e for e in POOL["eq"] if e["tf"] == tf], 10)
    for n, e in enumerate(pool, 1):
        sym = e["sym"]; c = DATA[(sym, tf)]; s = e["side"]; nm = "topos iguais" if s > 0 else "fundos iguais"
        a, cs = sl_(c, e["p"] - 60, e["sw"]["i"] + 50); end = len(cs) - 1
        lv = dict(type="hline", price=e["lvl"], i1=e["p"] - a, i2=end, role="liquidity", label=f"Liquidez — {nm}")
        mk = [dict(type="marker", i=x - a, pos="above" if s > 0 else "below", role="liquidity", label=str(k + 1)) for k, x in enumerate((e["p"], e["q"]))]
        if n % 2:
            ex = base("L15", "level", l, n, sym, tf, c, a, cs, e["q"] + 3 - a, f"Marcar a liquidez dos {nm}",
                      f"Formaram-se {nm} (padrão de {'topo' if s > 0 else 'fundo'} duplo do retalho). Coloca uma linha no nível onde está a liquidez.")
            ex.update(ref=dict(levels=[e["lvl"]], tol=0.3 * e["atr"]), refAnn=[lv] + mk,
                      explain=f"Os stops de quem {'vendeu' if s > 0 else 'comprou'} no padrão estão {'acima' if s > 0 else 'abaixo'} de {fp(sym, e['lvl'])}. Depois houve {e['sw']['kind']} em {fmt(c[e['sw']['i']][0])}.")
        else:
            ex = base("L15", "click", l, n, sym, tf, c, a, cs, e["sw"]["i"] + 3 - a, f"O que aconteceu aos {nm}?",
                      f"A linha assinala a liquidez dos {nm}. Clica na primeira vela que a atingiu.")
            ex.update(context=[lv], ref=dict(targets=[e["sw"]["i"] - a], tol=0 if l == "avancado" else 1), refAnn=[lv] + mk + [dict(type="marker", i=e["sw"]["i"] - a, pos="above" if s > 0 else "below", role="sweep", label=e["sw"]["kind"])],
                      explain=f"Primeira vela a atingir o nível: {fmt(c[e['sw']['i']][0])} — " + ("pavio além e fecho de volta: captura de liquidez." if e["sw"]["kind"] == "captura" else "fechou além do nível: rompimento, não captura."))
        ex.update(criteria=["V6, 03:17: topos/fundos iguais = forte concentração de liquidez.", "Iguais: dois swings (2 velas) a ≤0,1×ATR, até 40 velas, sem ultrapassagem entre eles.",
                            "Captura = pavio além e fecho de volta; fecho além = rompimento.", "Tolerância do nível: 0,3×ATR."])
        write(ex)

# ============================================================ L16 — oferta e procura (V8)
for l in LV:
    tf = TF_OF[l]; pool = spread([z for z in POOL["sd"] if z["tf"] == tf and z["pb"]], 10)
    for n, z in enumerate(pool, 1):
        sym = z["sym"]; c = DATA[(sym, tf)]; d = z["d"]; nm = "oferta" if d < 0 else "procura"
        a, cs = sl_(c, z["a0"] - 50, z["pb"] + 70); end = len(cs) - 1
        zn = dict(type="zone", top=z["hh"], bot=z["ll"], i1=z["a0"] - a, i2=end, role="ob", label=f"Zona de {nm} (acumulação)")
        md = dict(type="hline", price=z["mid"], i1=z["a0"] - a, i2=end, role="eq", label="50% da zona")
        cut = z["ext_i"] + 2 - a
        if n % 2:
            ex = base("L16", "zone", l, n, sym, tf, c, a, cs, cut, f"Delimitar a zona de {nm}",
                      f"O preço acumulou e depois saiu com força para {'baixo' if d < 0 else 'cima'}. Desenha a zona de {nm}: o quadrante da acumulação (máxima e mínima, com pavios).")
            ex.update(ref=dict(zones=[dict(top=z["hh"], bot=z["ll"])], minOverlap=0.6), refAnn=[zn, md])
        else:
            ex = base("L16", "level", l, n, sym, tf, c, a, cs, cut, f"Nível de 50% da zona de {nm}",
                      f"A zona de {nm} está assinalada. Marca o nível de 50% que o pullback deve atingir antes de procurares {'vendas' if d < 0 else 'compras'}.")
            ex.update(context=[zn], ref=dict(levels=[z["mid"]], tol=0.12 * (z["hh"] - z["ll"]) + 0.05 * z["atr"]), refAnn=[zn, md])
        ex.update(explain=f"Zona {fp(sym, z['ll'])} – {fp(sym, z['hh'])}; 50% = {fp(sym, z['mid'])}. O pullback atingiu o 50% em {fmt(c[z['pb']][0])}.",
                  criteria=["V8, 02:11: marcar o quadrante da acumulação (máxima e mínima).", "Acumulação: 16 velas com amplitude ≤ 2×ATR; saída por fecho com deslocamento ≥ amplitude.",
                            "V8, 02:19: esperar pullback de pelo menos 50% da zona e procurar confirmação.", "Não se opera o rompimento (V8, 01:15)."])
        write(ex)

# ============================================================ L17 — estratégia de um só timeframe (V9)
def v9_trades(tf):
    out = []
    for ev in ALL:
        if ev["tf"] != tf or ev["bos"]["origin"] is None: continue
        c = DATA[(ev["sym"], tf)]; q = ev["q"]; d = q["dir"]; b = ev["bos"]
        ob = order_block(c, max(0, b["origin"] - 6), b["origin"] + 2, d)
        if not ob: continue
        entry = ob["top"] if d > 0 else ob["bot"]
        if (d > 0 and entry > q["eq"]) or (d < 0 and entry < q["eq"]): continue  # localização
        a = A((ev["sym"], tf))[b["i"]] or ev["atr"]
        sl = (q["L"] - 0.1 * a) if d > 0 else (q["H"] + 0.1 * a)
        tp = q["H"] if d > 0 else q["L"]
        if (entry - sl) * d <= 0: continue
        rr = abs(tp - entry) / abs(entry - sl)
        sim = simulate(c, q["confirm"], d, entry, sl, tp, max_bars=300)
        out.append(dict(ev=ev, sym=ev["sym"], tf=tf, ob=ob, entry=entry, sl=sl, tp=tp, rr=round(rr, 2), sim=sim, d=d))
    return out
V9 = {tf: v9_trades(tf) for tf in ("m15", "m30", "h1")}
for l in LV:
    tf = TF_OF[l]; pool = spread([t for t in V9[tf] if t["sim"]["result"] in ("alvo", "stop", "nao_activada") and t["rr"] >= 1], 10)
    for n, t in enumerate(pool, 1):
        ev = t["ev"]; sym = t["sym"]; c = DATA[(sym, tf)]; q = ev["q"]; d = t["d"]; b = ev["bos"]
        a, cs = sl_(c, min(q["lo_i"], q["hi_i"]) - 40, q["confirm"] + 160); end = len(cs) - 1; cut = q["confirm"] - a
        mm = A((sym, tf))[b["i"]] or ev["atr"]
        ex = base("L17", "trade", l, n, sym, tf, c, a, cs, cut, "Estratégia do zero: estrutura, POI, localização",
                  "Um só timeframe. Responde às três perguntas do V9 (estrutura? POI? localização?) e coloca a ordem directa no Order Block: stop no ponto protegido com folga, alvo no extremo do movimento.")
        ex.update(context=[dict(type="hline", price=b["level"], i1=b["swing"] - a, i2=b["i"] - a, role="structure", label="BOS")],
                  ref=dict(dir=d, entry=t["entry"], sl=t["sl"], tp=t["tp"], poi=dict(top=t["ob"]["top"], bot=t["ob"]["bot"], src="Order Block"), ext=q["L"] if d > 0 else q["H"],
                           eq=q["eq"], erl=[q["H"], q["L"]], tps=[t["tp"]], tpTol=max(0.06 * ev["rng"], mm), slLabel="ponto protegido do movimento", tpLabel="extremo do movimento (" + fp(sym, t["tp"]) + ")", tol=max(0.2 * mm, 0.05 * ev["rng"]), reversal=False),
                  refAnn=[dict(type="zone", top=q["H"], bot=q["eq"], i1=min(q["lo_i"], q["hi_i"]) - a, i2=end, role="premium", label="Premium"),
                          dict(type="zone", top=q["eq"], bot=q["L"], i1=min(q["lo_i"], q["hi_i"]) - a, i2=end, role="discount", label="Discount"),
                          dict(type="zone", top=t["ob"]["top"], bot=t["ob"]["bot"], i1=t["ob"]["i"] - a, i2=end, role="ob", label="OB que gerou o BOS"),
                          dict(type="hline", price=t["entry"], i1=cut, i2=end, role="entry", label="Entrada"), dict(type="hline", price=t["sl"], i1=cut, i2=end, role="sl", label="Stop (ponto protegido)"),
                          dict(type="hline", price=t["tp"], i1=cut, i2=end, role="tp", label=f"Alvo ({t['rr']}R)")],
                  outcome=sim_txt(t["sim"], t["rr"]),
                  explain=f"Estrutura {'de alta' if d > 0 else 'de baixa'}; POI = OB que gerou o BOS ({fp(sym, t['ob']['bot'])}–{fp(sym, t['ob']['top'])}), {'abaixo' if d > 0 else 'acima'} de 50%; entrada {fp(sym, t['entry'])}, stop {fp(sym, t['sl'])}, alvo {fp(sym, t['tp'])} (≈{t['rr']}R).",
                  criteria=["V9: um só timeframe (M5 no vídeo; aqui o indicado).", "POI: vela contrária antes do movimento forte que quebrou a estrutura.",
                            "Localização: compras abaixo de 50%, vendas acima.", "Execução directa no POI; stop no ponto protegido com folga; alvo no extremo do movimento.",
                            "Se o preço não chegar ao POI, não se executa."])
        write(ex)

# ------------------------------------------------------------ índice
idx_p = f"{OUT}/content/exercises/index.json"
old = [e for e in json.load(open(idx_p)) if e["lesson"] not in ("L13", "L14", "L15", "L16", "L17")]
json.dump(old + EX, open(idx_p, "w"), ensure_ascii=False, separators=(",", ":"))
print("exercícios:", Counter(e["lesson"] for e in EX), file=sys.stderr)

# ------------------------------------------------------------ exemplos (6 por aula)
def pack(sym, tf, c, a, cs, cut, title, ann_b, ann_a, ctx, out, cond):
    return dict(title=title, meta=meta(sym, tf, c, a), date=fmt(c[a + cut - 1][0]), candles=cs, cut=cut, annBefore=ann_b, annAfter=ann_a, context=ctx,
                explain="Anotações geradas pelas regras documentadas (ver Critérios).", outcome=out, conditions=cond)
EXS = {k: [] for k in ("L13", "L14", "L15", "L16", "L17")}
for tag, pred in (("bem-sucedido", lambda o: o["ineff"] and o["bos"]), ("malsucedido", lambda o: not o["ineff"] and not o["bos"]), ("ambíguo / sem confirmação", lambda o: o["ineff"] != o["bos"])):
    for o in spread([o for o in POOL["ob"] if o["tf"] == "m15" and pred(o)], 2):
        c = DATA[(o["sym"], "m15")]; t = o["uses"][0]; a, cs = sl_(c, o["ob"] - 50, t + 60); end = len(cs) - 1
        z = dict(type="zone", top=o["top"], bot=o["bot"], i1=o["ob"] - a, i2=end, role="ob", label="Order Block")
        held = next((k for k in range(t, min(len(c), t + 40)) if (o["d"] > 0 and c[k][4] < o["bot"]) or (o["d"] < 0 and c[k][4] > o["top"])), None)
        nrules = o["ineff"] + o["bos"] + 1
        EXS["L13"].append(pack(o["sym"], "m15", c, a, cs, t - a + 1, f"{NAMES[o['sym']]} · M15 · {tag}", [z], [z],
            f"OB {'de procura' if o['d'] > 0 else 'de oferta'} em {fmt(c[o['ob']][0])}: ineficiência {'sim' if o['ineff'] else 'não'}, quebra de estrutura {'sim' if o['bos'] else 'não'}, primeiro regresso em {fmt(c[t][0])} ({nrules} regra(s)).",
            "O OB não aguentou: fecho além da zona nas 40 velas seguintes." if held else "O OB aguentou nas 40 velas seguintes.", ["V5: pelo menos duas das três regras."]))
fv = [f for f in POOL["fvg"] if f["tf"] == "m15"]
for tag, res in (("bem-sucedido", "alvo"), ("malsucedido", "stop"), ("ambíguo / sem confirmação", "nao_activada")):
    for f in spread([x for x in fv if x["sim"]["result"] == res], 2):
        c = DATA[(f["sym"], "m15")]; i = f["i"]; a, cs = sl_(c, i - 50, i + 80); end = len(cs) - 1
        z = dict(type="zone", top=f["top"], bot=f["bot"], i1=i - 1 - a, i2=end, role="fvg", label="FVG")
        pl = [dict(type="hline", price=f["entry"], i1=i + 1 - a, i2=end, role="entry", label="Entrada"), dict(type="hline", price=f["sl"], i1=i - a, i2=end, role="sl", label="Stop vela 2"),
              dict(type="hline", price=f["tp"], i1=i + 1 - a, i2=end, role="tp", label="Alvo 2R")]
        EXS["L14"].append(pack(f["sym"], "m15", c, a, cs, i + 2 - a, f"{NAMES[f['sym']]} · M15 · {tag}", [z], [z] + pl,
            f"Três velas {'de alta' if f['d'] > 0 else 'de baixa'} em {fmt(c[i][0])} deixaram um FVG a favor do último BOS.", sim_txt(f["sim"], 2.0), ["V7: entrada no primeiro toque, stop na vela 2, alvo 1:2."]))
for tag, kind in (("captura", "captura"), ("rompimento", "rompimento")):
    for e in spread([x for x in POOL["eq"] if x["tf"] == "m15" and x["sw"]["kind"] == kind], 3):
        c = DATA[(e["sym"], "m15")]; a, cs = sl_(c, e["p"] - 40, e["sw"]["i"] + 60); end = len(cs) - 1
        lv = dict(type="hline", price=e["lvl"], i1=e["p"] - a, i2=end, role="liquidity", label="topos iguais" if e["side"] > 0 else "fundos iguais")
        EXS["L15"].append(pack(e["sym"], "m15", c, a, cs, e["q"] + 3 - a, f"{NAMES[e['sym']]} · M15 · {'bem-sucedido' if kind == 'captura' else 'ambíguo / sem confirmação'}", [lv],
            [lv, dict(type="marker", i=e["sw"]["i"] - a, pos="above" if e["side"] > 0 else "below", role="sweep", label=kind)],
            f"{'Topos' if e['side'] > 0 else 'Fundos'} iguais em {fmt(c[e['p']][0])} e {fmt(c[e['q']][0])} ({fp(e['sym'], e['lvl'])}).",
            f"Em {fmt(c[e['sw']['i']][0])}: {kind}." + (" A liquidez foi capturada e o preço voltou para dentro." if kind == "captura" else " O preço fechou além do nível: nem toda a liquidez dá reversão."), ["V6: a liquidez é capturada antes do movimento real — quando há confirmação."]))
for tag, cond in (("bem-sucedido", lambda z: z["pb"]), ("ambíguo / sem confirmação", lambda z: not z["pb"])):
    for z in spread([x for x in POOL["sd"] if x["tf"] == "m15" and cond(x)], 3):
        c = DATA[(z["sym"], "m15")]; e = (z["pb"] or z["ext_i"] + 40); a, cs = sl_(c, z["a0"] - 40, e + 60); end = len(cs) - 1
        zn = dict(type="zone", top=z["hh"], bot=z["ll"], i1=z["a0"] - a, i2=end, role="ob", label="zona de " + ("oferta" if z["d"] < 0 else "procura"))
        md = dict(type="hline", price=z["mid"], i1=z["a0"] - a, i2=end, role="eq", label="50%")
        EXS["L16"].append(pack(z["sym"], "m15", c, a, cs, z["ext_i"] + 2 - a, f"{NAMES[z['sym']]} · M15 · {tag}", [zn, md], [zn, md],
            f"Acumulação até {fmt(c[z['a1']][0])}; saída {'para baixo' if z['d'] < 0 else 'para cima'} em {fmt(c[z['brk']][0])}.",
            (f"O pullback atingiu 50% da zona em {fmt(c[z['pb']][0])}: condição do V8 para procurar confirmação." if z["pb"] else "O pullback não chegou a 50% da zona: sem condição de entrada segundo o V8."), ["V8: esperar pullback ≥50% e confirmação."]))
for tag, res in (("bem-sucedido", "alvo"), ("malsucedido", "stop"), ("ambíguo / sem confirmação", "nao_activada")):
    for t in spread([x for x in V9["m15"] if x["sim"]["result"] == res and x["rr"] >= 1], 2):
        ev = t["ev"]; q = ev["q"]; c = DATA[(t["sym"], "m15")]; a, cs = sl_(c, min(q["lo_i"], q["hi_i"]) - 30, q["confirm"] + 140); end = len(cs) - 1; cut = q["confirm"] - a
        anns = [dict(type="hline", price=q["eq"], i1=min(q["lo_i"], q["hi_i"]) - a, i2=end, role="eq", label="50%"), dict(type="zone", top=t["ob"]["top"], bot=t["ob"]["bot"], i1=t["ob"]["i"] - a, i2=end, role="ob", label="OB")]
        pl = [dict(type="hline", price=t["entry"], i1=cut, i2=end, role="entry", label="Entrada"), dict(type="hline", price=t["sl"], i1=cut, i2=end, role="sl", label="Stop"), dict(type="hline", price=t["tp"], i1=cut, i2=end, role="tp", label="Alvo")]
        EXS["L17"].append(pack(t["sym"], "m15", c, a, cs, cut, f"{NAMES[t['sym']]} · M15 · {tag}", anns, anns + pl,
            f"BOS {'de alta' if t['d'] > 0 else 'de baixa'} em {fmt(c[ev['bos']['i']][0])}; quadrante {fp(t['sym'], q['L'])}–{fp(t['sym'], q['H'])}; OB do BOS do lado certo do 50%.", sim_txt(t["sim"], t["rr"]),
            ["V9: execução directa; se o preço não chegar ao POI, não se executa."]))
for k, v in EXS.items(): json.dump(v, open(f"{OUT}/content/examples/{k}.json", "w"), ensure_ascii=False, separators=(",", ":"))
print("exemplos:", {k: len(v) for k, v in EXS.items()}, file=sys.stderr)

# ------------------------------------------------------------ estatísticas para as limitações
def stats(lst, rrk):
    t = [x for x in lst if x["sim"]["result"] in ("alvo", "stop")]
    w = sum(1 for x in t if x["sim"]["result"] == "alvo")
    e = sum((rrk(x) if x["sim"]["result"] == "alvo" else -1) for x in t) / max(1, len(t))
    import statistics
    return dict(n=len(t), rate=round(100 * w / max(1, len(t)), 1), exp=round(e, 3), med=round(statistics.median(rrk(x) for x in t), 2) if t else 0)
ST = dict(fvg={tf: stats([f for f in POOL["fvg"] if f["tf"] == tf], lambda x: 2.0) for tf in ("h1", "m30", "m15")},
          v9={tf: stats(V9[tf], lambda x: x["rr"]) for tf in V9},
          ob_hold={k: round(100 * sum(1 for o in POOL["ob"] if o["tf"] == "m15" and (o["ineff"] + o["bos"]) == k and not next((j for j in range(o["uses"][0], min(len(DATA[(o["sym"], "m15")]), o["uses"][0] + 40)) if (o["d"] > 0 and DATA[(o["sym"], "m15")][j][4] < o["bot"]) or (o["d"] < 0 and DATA[(o["sym"], "m15")][j][4] > o["top"])), None)) / max(1, sum(1 for o in POOL["ob"] if o["tf"] == "m15" and (o["ineff"] + o["bos"]) == k)), 1) for k in (0, 1, 2)},
          eq={k: sum(1 for e in POOL["eq"] if e["sw"]["kind"] == k) for k in ("captura", "rompimento")})
json.dump(ST, open(os.path.join(ROOT, "m34stats.json"), "w"), indent=1); print(json.dumps(ST), file=sys.stderr)
