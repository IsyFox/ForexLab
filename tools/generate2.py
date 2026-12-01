"""Módulo 2 (V3, V4): indução, pontos fortes/fracos e modelo macro→micro (H4 → M15).
Usa a cache de eventos criada por generate.py (events.pkl)."""
import json, os, sys, random, pickle, bisect, datetime as dt
sys.path.insert(0, os.path.dirname(__file__))
from smc import *

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..")
ALL, DATA = pickle.load(open(os.path.join(os.path.dirname(__file__), "..", "events.pkl"), "rb"))
random.seed(20261201)
TFL = {"m15": "M15", "m30": "M30", "h1": "H1", "h4": "H4"}
LV = ["iniciante", "intermedio", "avancado"]; LVL = {"iniciante": "Iniciante", "intermedio": "Intermédio", "avancado": "Avançado"}
SRC = "ejtraderLabs/historical-data (Apache-2.0)"; TZ = "Hora do servidor da fonte (≈UTC+2 inverno / UTC+3 verão)"
fmt = lambda t: dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime("%d/%m/%Y %H:%M")
fp = lambda s, p: f"{p:.{DIGITS[s]}f}"
ATR = {}
def A(key):
    if key not in ATR: ATR[key] = atr(DATA[key])
    return ATR[key]
PIV = {}
def ipiv(key):
    if key not in PIV: PIV[key] = pivots(DATA[key], 2)
    return PIV[key]

# ------------------------------------------------------------ zonas interna vs extrema (H4/H1)
def zones(ev):
    key = (ev["sym"], ev["tf"]); c = DATA[key]; q = ev["q"]; b = ev["bos"]; d = q["dir"]
    if b["origin"] is None: return None
    ext = order_block(c, max(0, b["origin"] - 6), b["origin"] + 2, d)
    if not ext: return None
    if d > 0 and not ext["top"] < q["eq"]: return None
    if d < 0 and not ext["bot"] > q["eq"]: return None
    ph, pl = ipiv(key)
    piv = pl if d > 0 else ph
    start = q["confirm"]; out = dict(ext=ext)
    for p in piv:
        if p < start - 2 or p > start + 60: continue
        lv = c[p][3] if d > 0 else c[p][2]
        if (d > 0 and lv > q["eq"] + 0.1 * ev["rng"]) or (d < 0 and lv < q["eq"] - 0.1 * ev["rng"]):
            z = order_block(c, p - 4, p + 1, d)
            if z and ((d > 0 and z["bot"] > q["eq"]) or (d < 0 and z["top"] < q["eq"])) and z["i"] > q["hi_i" if d > 0 else "lo_i"] - 0:
                out["int"] = z; out["int_form"] = p + 2; break
    return out

def first_touch(c, start, z, d, end):
    for i in range(start, min(end, len(c))):
        if (d > 0 and c[i][3] <= z["top"]) or (d < 0 and c[i][2] >= z["bot"]): return i
    return None

def broke(c, start, lvl, d, n=150):
    for i in range(start, min(len(c), start + n)):
        if (d > 0 and c[i][3] < lvl) or (d < 0 and c[i][2] > lvl): return i
    return None

# ------------------------------------------------------------ macro (H4) → micro (M15)
def mtf(ev):
    if ev["tf"] != "h4": return None
    z = zones(ev)
    if not z: return None
    key = (ev["sym"], "h4"); c = DATA[key]; q = ev["q"]; d = q["dir"]; ob = z["ext"]
    t_i = first_touch(c, q["confirm"], ob, d, q["confirm"] + 60)
    if t_i is None: return None
    # preço não pode ter atingido a ERL de destino antes do toque
    m = DATA[(ev["sym"], "m15")]; mt = [x[0] for x in m]
    j0 = bisect.bisect_left(mt, c[t_i][0])
    if j0 >= len(m) - 400 or j0 < 200: return None
    ma = A((ev["sym"], "m15")); ah = A(key)[t_i] or ev["atr"]
    ph, pl = ipiv((ev["sym"], "m15"))
    piv = ph if d > 0 else pl  # topos protegidos (compra) / fundos protegidos (venda)
    ext = j0; res = None
    for i in range(j0, min(len(m), j0 + 192)):
        if (d > 0 and m[i][3] < m[ext][3]) or (d < 0 and m[i][2] > m[ext][2]): ext = i
        if (d > 0 and m[i][4] < ob["bot"] - 0.25 * ah) or (d < 0 and m[i][4] > ob["top"] + 0.25 * ah):
            res = dict(kind="invalid", i=i, ext=ext); break
        k = bisect.bisect_left(piv, ext) - 1
        while k >= 0 and piv[k] + 2 > i: k -= 1
        if k >= 0 and piv[k] >= j0 - 40:
            x = piv[k]; lvl = m[x][2] if d > 0 else m[x][3]
            if (d > 0 and m[i][4] > lvl) or (d < 0 and m[i][4] < lvl):
                res = dict(kind="choch", i=i, ext=ext, ref=x, level=lvl); break
    if not res: return None
    out = dict(ev=ev, zone=z, touch=t_i, j0=j0, res=res, d=d)
    if res["kind"] == "choch":
        i, e = res["i"], res["ext"]
        f = [g for g in fvgs(m, e, i + 1, d) if g["i"] <= i]
        poi = dict(top=f[-1]["top"], bot=f[-1]["bot"], src="FVG") if f else None
        if not poi:
            o = order_block(m, max(0, e - 5), e, d)
            poi = dict(top=o["top"], bot=o["bot"], src="Order Block") if o else None
        if not poi: return None
        entry = poi["top"] if d > 0 else poi["bot"]
        sl = m[e][3] - 0.1 * (ma[e] or 0) if d > 0 else m[e][2] + 0.1 * (ma[e] or 0)
        tp = q["H"] if d > 0 else q["L"]
        if (tp - entry) * d <= 0 or (entry - sl) * d <= 0: return None
        rr = abs(tp - entry) / abs(entry - sl)
        sim = simulate(m, i + 1, d, entry, sl, tp, max_bars=1500)
        out["plan"] = dict(entry=entry, sl=sl, tp=tp, rr=round(rr, 2), poi=poi, sim=sim)
    return out

print("a calcular eventos M2…", file=sys.stderr)
ZEV = []; MTF = []
for ev in ALL:
    if ev["tf"] not in ("h4", "h1"): continue
    z = zones(ev)
    if z and "int" in z: ZEV.append((ev, z))
    if ev["tf"] == "h4":
        r = mtf(ev)
        if r: MTF.append(r)
print("zonas", len(ZEV), "mtf", len(MTF), "choch", sum(1 for r in MTF if r["res"]["kind"] == "choch"),
      "planos", sum(1 for r in MTF if "plan" in r), file=sys.stderr)
from collections import Counter
print(Counter(r["plan"]["sim"]["result"] for r in MTF if "plan" in r), file=sys.stderr)
random.shuffle(ZEV); random.shuffle(MTF)

# ------------------------------------------------------------ utilitários de exercício
EX = []; USED = set()
def sl_(c, a, b): a = max(0, a); b = min(len(c), b); return a, [list(x) for x in c[a:b]]
def meta(sym, tf, c, a): return dict(sym=sym, name=NAMES[sym], tf=TFL[tf], digits=DIGITS[sym], start=fmt(c[a][0]), source=SRC, tz=TZ)
def write(ex):
    EX.append({k: ex[k] for k in ("id", "lesson", "kind", "level", "sym", "tf", "title", "date")})
    json.dump(ex, open(f"{OUT}/content/exercises/{ex['id']}.json", "w"), separators=(",", ":"))
def base(lesson, kind, lvl, n, sym, tf, c, a, cs, cut, title, prompt):
    return dict(id=f"{lesson}-{kind}-{lvl[:3]}-{n:02d}", lesson=lesson, kind=kind, level=lvl, levelLabel=LVL[lvl], sym=NAMES[sym], tf=TFL[tf],
                digits=DIGITS[sym], date=fmt(c[a + cut - 1][0]), meta=meta(sym, tf, c, a), candles=cs, cut=cut, title=title, prompt=prompt)
def lvl_of(i, ev):  # dificuldade: H4 claros → iniciante; H1 → intermédio; quadrantes pequenos → avançado
    return LV[i % 3]

def q_ann(q, a, end, d):
    s = min(q["lo_i"], q["hi_i"]) - a
    return [dict(type="zone", top=q["H"], bot=q["eq"], i1=s, i2=end, role="premium", label="Premium"),
            dict(type="zone", top=q["eq"], bot=q["L"], i1=s, i2=end, role="discount", label="Discount"),
            dict(type="hline", price=q["eq"], i1=s, i2=end, role="eq", label="50%"),
            dict(type="hline", price=q["H"], i1=q["hi_i"] - a, i2=end, role="liquidity", label="Máxima do quadrante (ERL)"),
            dict(type="hline", price=q["L"], i1=q["lo_i"] - a, i2=end, role="liquidity", label="Mínima do quadrante (ERL)")]
def z_ann(z, a, end, role, label): return dict(type="zone", top=z["top"], bot=z["bot"], i1=z["i"] - a, i2=end, role=role, label=label)

def bucket(items, n=10):
    """reparte por nível garantindo diversidade de instrumentos"""
    out = {l: [] for l in LV}; seen = {l: Counter() for l in LV}
    for k, it in enumerate(items):
        l = LV[k % 3]
        if len(out[l]) >= n: continue
        s = it[0]["sym"] if isinstance(it, tuple) else it["ev"]["sym"]
        if seen[l][s] >= 2: continue
        seen[l][s] += 1; out[l].append(it)
    return out

# ============================================================ L9 — indução: zona interna vs extrema
cand = []
for ev, z in ZEV:
    c = DATA[(ev["sym"], ev["tf"])]; q = ev["q"]; d = q["dir"]
    ti = first_touch(c, z["int_form"] + 1, z["int"], d, z["int_form"] + 80)
    if ti is None: continue
    stop_i = broke(c, ti, z["int"]["bot"] if d > 0 else z["int"]["top"], d)
    reach = first_touch(c, ti, z["ext"], d, ti + 150)
    cand.append((ev, z, ti, stop_i, reach))
sel = bucket(cand)
for l in LV:
    for n, (ev, z, ti, stop_i, reach) in enumerate(sel[l], 1):
        sym, tf = ev["sym"], ev["tf"]; c = DATA[(sym, tf)]; q = ev["q"]; d = q["dir"]
        a, cs = sl_(c, min(q["lo_i"], q["hi_i"]) - 30, ti + 90)
        end = len(cs) - 1
        ctxq = q_ann(q, a, end, d)
        fate = ("A zona interna foi violada " + (f"em {fmt(c[stop_i][0])}" if stop_i else "") + " (os stops dos compradores induzidos foram capturados)" if stop_i else "A zona interna aguentou desta vez — a indução nem sempre falha, mas a regra filtra a localização.")
        fate2 = (f" O preço chegou depois à zona extrema ({fmt(c[reach][0])})." if reach else " O preço não chegou à zona extrema no período mostrado.")
        if n % 2:
            use_int = n % 4 == 1
            zt = z["int"] if use_int else z["ext"]
            t2 = ti if use_int else (first_touch(c, z["int_form"] + 1, z["ext"], d, z["int_form"] + 150) or ti)
            if not use_int:
                a, cs = sl_(c, min(q["lo_i"], q["hi_i"]) - 30, t2 + 90); end = len(cs) - 1; ctxq = q_ann(q, a, end, d)
            cut = t2 - a + 1
            ex = base("L9", "decision", l, n, sym, tf, c, a, cs, cut, "Zona válida ou indução?",
                      "O preço chegou à zona de " + ("procura" if d > 0 else "oferta") + " assinalada. Segundo a metodologia, é uma zona para procurar entrada ou uma zona de indução?")
            ex.update(context=ctxq + [z_ann(zt, a, end, "ob", "Zona assinalada")],
                      ref=dict(options=["Zona válida: procurar entrada (com confirmação no micro)", "Zona de indução: não entrar — está do lado errado do 50% / a meio do quadrante"], answer=1 if use_int else 0),
                      refAnn=[z_ann(z["int"], a, end, "invalid", "Zona interna (indução)"), z_ann(z["ext"], a, end, "ob", "Zona extrema")],
                      explain=("Esta zona é interna: formou-se a meio do quadrante, " + ("acima" if d > 0 else "abaixo") + " do 50%, sem nova quebra de estrutura. " + fate + "." + fate2) if use_int else
                              ("É a zona extrema: a vela contrária antes da impulsão que quebrou a estrutura, " + ("abaixo" if d > 0 else "acima") + " do 50% (o ponto forte). Ainda assim só se entra com confirmação no timeframe menor (aula 11)."),
                      criteria=["Zonas acima de 50% (compras) ou abaixo de 50% (vendas) são descartadas (V4).", "Zona interna = Order Block formado dentro do quadrante depois do BOS, sem nova quebra de estrutura.",
                                "Zona extrema = última vela contrária antes da impulsão que originou o BOS (ponto forte).", "A decisão avalia a localização, não o resultado posterior."])
        else:
            cut = ti - a + 1
            ex = base("L9", "zone", l, n, sym, tf, c, a, cs, cut, "Marcar a zona extrema",
                      "Há uma zona interna a atrair " + ("compradores" if d > 0 else "vendedores") + ". Desenha antes a zona EXTREMA onde o modelo procura a entrada.")
            ex.update(context=ctxq + [z_ann(z["int"], a, end, "invalid", "Zona interna")], ref=dict(zones=[dict(top=z["ext"]["top"], bot=z["ext"]["bot"])], minOverlap=0.5),
                      refAnn=[z_ann(z["ext"], a, end, "ob", "Zona extrema")],
                      explain=f"Zona extrema: {fp(sym, z['ext']['bot'])} – {fp(sym, z['ext']['top'])}. {fate}.{fate2}",
                      criteria=["Zona extrema = última vela contrária antes da impulsão que quebrou a estrutura (V4).", "Tem de estar do lado certo do 50%.", "Aceite se cobrir ≥50% da referência e não for mais de 2,5× maior."])
        write(ex)

# ============================================================ L10 — pontos fortes e fracos
cand = [(ev, z) for ev, z in ZEV if (ev["sym"], ev["bos"]["i"]) not in USED]
sel = bucket(cand[200:])
for l in LV:
    for n, (ev, z) in enumerate(sel[l], 1):
        sym, tf = ev["sym"], ev["tf"]; c = DATA[(sym, tf)]; q = ev["q"]; d = q["dir"]; b = ev["bos"]
        a, cs = sl_(c, min(q["lo_i"], q["hi_i"]) - 40, q["confirm"] + 60)
        cut = q["confirm"] - a; end = len(cs) - 1
        strong = n % 2 == 1
        tgt = b["origin"] if strong else (q["hi_i"] if d > 0 else q["lo_i"])
        ex = base("L10", "click", l, n, sym, tf, c, a, cs, cut, "Ponto forte" if strong else "Ponto fraco",
                  ("Estrutura " + ("de alta" if d > 0 else "de baixa") + ". Clica no PONTO FORTE: o extremo protegido de onde partiu a impulsão que quebrou a estrutura.") if strong else
                  ("Estrutura " + ("de alta" if d > 0 else "de baixa") + ". Clica no PONTO FRACO: o extremo que o mercado tende a quebrar na continuação."))
        ex.update(ref=dict(targets=[tgt - a], tol=1 if l != "avancado" else 0),
                  refAnn=[dict(type="marker", i=b["origin"] - a, pos="below" if d > 0 else "above", role="protected", label="Ponto forte"),
                          dict(type="marker", i=(q["hi_i"] if d > 0 else q["lo_i"]) - a, pos="above" if d > 0 else "below", role="liquidity", label="Ponto fraco"),
                          dict(type="hline", price=b["level"], i1=b["swing"] - a, i2=b["i"] - a, role="structure", label="BOS")],
                  explain=("Numa estrutura de alta, os fundos que originaram a quebra são fortes (protegidos) e os topos são fracos (vão sendo quebrados)." if d > 0 else
                           "Numa estrutura de baixa, os topos que originaram a quebra são fortes (protegidos) e os fundos são fracos (vão sendo quebrados)."),
                  criteria=["V3: na estrutura de venda os fundos são pontos fracos e os topos pontos fortes/protegidos (e o inverso na compra).",
                            "V4: as zonas que originaram a quebra são as regiões mais fortes.", "Tolerância ±1 vela (exacta no avançado)."])
        write(ex)

# ============================================================ L11 / L12 — macro H4 → micro M15
def htf_pack(r, cut_time):
    ev = r["ev"]; c = DATA[(ev["sym"], "h4")]; q = ev["q"]; z = r["zone"]
    a, cs = sl_(c, min(q["lo_i"], q["hi_i"]) - 40, r["touch"] + 40)
    hcut = sum(1 for x in cs if x[0] + 4 * 3600 <= cut_time)  # só velas H4 já fechadas
    end = len(cs) - 1
    return dict(tf="H4", candles=cs, cut=max(hcut, 1), ann=q_ann(q, a, end, q["dir"]) + [z_ann(z["ext"], a, end, "ob", "POI H4 (zona extrema)")])

def m_slice(r, after=300):
    ev = r["ev"]; m = DATA[(ev["sym"], "m15")]
    return m, *sl_(m, r["j0"] - 100, r["res"]["i"] + after)

def m_ann(r, a, end, with_plan):
    ev = r["ev"]; q = ev["q"]; d = r["d"]; res = r["res"]; out = [
        dict(type="zone", top=r["zone"]["ext"]["top"], bot=r["zone"]["ext"]["bot"], i1=0, i2=end, role="ob", label="POI H4"),
        dict(type="hline", price=q["H"] if d > 0 else q["L"], i1=0, i2=end, role="tp", label="Alvo macro: ERL do quadrante H4")]
    if res["kind"] == "choch":
        out += [dict(type="hline", price=res["level"], i1=res["ref"] - a, i2=res["i"] - a, role="structure", label="CHoCH (M15)"),
                dict(type="marker", i=res["ext"] - a, pos="below" if d > 0 else "above", role="protected", label="Fundo protegido" if d > 0 else "Topo protegido")]
        if with_plan and "plan" in r:
            p = r["plan"]; i0 = res["i"] - a
            out += [dict(type="zone", top=p["poi"]["top"], bot=p["poi"]["bot"], i1=i0 - 3, i2=min(end, i0 + 40), role="fvg" if p["poi"]["src"] == "FVG" else "ob", label=p["poi"]["src"] + " (micro)"),
                    dict(type="hline", price=p["entry"], i1=i0, i2=end, role="entry", label="Entrada"), dict(type="hline", price=p["sl"], i1=i0, i2=end, role="sl", label="Stop (micro)")]
    return out

def sim_txt(p):
    r = p["sim"]["result"]
    return {"alvo": f"Entrada activada e alvo macro atingido ({p['rr']}R).", "stop": "Entrada activada e stop atingido" + (" (stop e alvo na mesma vela: regra conservadora)." if p["sim"]["ambiguous"] else "."),
            "nao_activada": "O preço não regressou ao POI do micro: operação não activada.", "em_aberto": "Operação ainda em aberto ao fim do período disponível."}[r]

ch_ok = [r for r in MTF if "plan" in r and r["plan"]["rr"] >= 1.5]
inval = [r for r in MTF if r["res"]["kind"] == "invalid"]
print("L11/L12 pool:", len(ch_ok), "inválidos", len(inval), file=sys.stderr)

# L11 — decisão no micro (CHoCH confirmado / aguardar / zona invalidada) e clicar CHoCH
mix = []
for k in range(27): mix += [("ok", ch_ok[k]), ("wait", ch_ok[100 + k]) if k % 3 else ("inv", inval[k])]
sel = bucket([(x[1]["ev"] | {"_k": x[0]}, x[1]) for x in mix])
for l in LV:
    for n, (evk, r) in enumerate(sel[l], 1):
        ev = r["ev"]; sym = ev["sym"]; kind = evk["_k"]; m, a, cs = m_slice(r); res = r["res"]; end = len(cs) - 1; d = r["d"]
        if n % 3 == 0 and kind == "ok":
            cut = res["i"] - a + 3
            ex = base("L11", "click", l, n, sym, "m15", m, a, cs, cut, "Identificar o CHoCH no micro",
                      "O preço tocou o POI do H4 (gráfico de cima). No M15, clica na vela que confirma o CHoCH (fecho além do topo/fundo protegido do pullback).")
            ex.update(ref=dict(targets=[res["i"] - a], tol=1 if l != "avancado" else 0))
        else:
            if kind == "ok": cut = res["i"] - a + 1; ans = 0
            elif kind == "wait": cut = (res["ext"] + res["i"]) // 2 - a + 1; cut = max(cut, res["ext"] - a + 2); ans = 1
            else: cut = res["i"] - a + 1; ans = 2
            ex = base("L11", "decision", l, n, sym, "m15", m, a, cs, cut, "Decisão no micro",
                      "O preço chegou ao POI do H4 (gráfico de cima). Olhando para a estrutura do M15 até à última vela visível, qual é a decisão?")
            ex.update(ref=dict(options=["CHoCH confirmado: procurar entrada no FVG/OB do micro", "Estrutura do micro ainda contra: aguardar", "POI do H4 invalidado: não operar"], answer=ans))
        cut_time = cs[min(cut, len(cs)) - 1][0] + 900
        ex.update(htf=htf_pack(r, cut_time), context=[dict(type="zone", top=r["zone"]["ext"]["top"], bot=r["zone"]["ext"]["bot"], i1=0, i2=end, role="ob", label="POI H4")],
                  refAnn=m_ann(r, a, end, False),
                  explain=("Fecho além do ponto protegido do pullback no M15 (" + fp(sym, res["level"]) + "): a estrutura do micro alinhou com o macro." if res["kind"] == "choch" else
                           "O M15 fechou além do POI do H4 antes de qualquer CHoCH: a zona falhou e o cenário é descartado.") +
                          (" Na última vela visível o CHoCH ainda não tinha acontecido: comprar/vender aqui seria antecipar o sinal." if kind == "wait" else "") +
                          (" Resultado do plano de referência: " + sim_txt(r["plan"]) if "plan" in r else ""),
                  outcome=sim_txt(r["plan"]) if "plan" in r else None,
                  criteria=["Macro: H4 com BOS, quadrante e POI na zona extrema (no lugar do H1 dos vídeos).", "Micro: M15 (no lugar do M1 — a fonte não tem M1/M5).",
                            "CHoCH no micro: fecho além do último topo protegido (compra) / fundo protegido (venda) do pullback (V3).",
                            "Invalidação: fecho do M15 além do POI do H4 (margem de 0,25×ATR do H4) antes do CHoCH.",
                            "O gráfico H4 mostra só velas já fechadas no momento da decisão."])
        write(ex)

# L12 — stop no micro, alvo no macro (simulação)
sel = bucket(ch_ok[30:120])
for l in LV:
    for n, r in enumerate(sel[l], 1):
        ev = r["ev"]; sym = ev["sym"]; q = ev["q"]; d = r["d"]; p = r["plan"]; res = r["res"]
        m, a, cs = m_slice(r, 600); end = len(cs) - 1
        cut = res["i"] - a + 1; cut_time = cs[cut - 1][0] + 900
        mm = A((sym, "m15"))[res["i"]] or 0
        ex = base("L12", "trade", l, n, sym, "m15", m, a, cs, cut, "Stop no micro, alvo no macro",
                  "O CHoCH do M15 acabou de confirmar após o toque no POI do H4. Define direcção, entrada no POI do micro, stop abaixo/acima do ponto protegido do micro e alvo no macro.")
        ex.update(htf=htf_pack(r, cut_time), context=m_ann(r, a, end, False)[:1] + m_ann(r, a, end, False)[2:],
                  ref=dict(dir=d, entry=p["entry"], sl=p["sl"], tp=p["tp"], poi=p["poi"], ext=m[res["ext"]][3] if d > 0 else m[res["ext"]][2], eq=q["eq"], erl=[q["H"], q["L"]],
                           tps=[q["H"] if d > 0 else q["L"]], tpTol=max(0.06 * ev["rng"], 2 * mm), tol=max(1.5 * mm, 0.15 * abs(p["entry"] - p["sl"])), reversal=False),
                  refAnn=m_ann(r, a, end, True) + [dict(type="hline", price=p["tp"], i1=res["i"] - a, i2=end, role="tp", label=f"Alvo ({p['rr']}R)")],
                  outcome=sim_txt(p),
                  explain=f"Referência: {'compra' if d > 0 else 'venda'} no {p['poi']['src']} do M15 ({fp(sym, p['entry'])}), stop além do ponto protegido do micro ({fp(sym, p['sl'])}), alvo na {'máxima' if d > 0 else 'mínima'} do quadrante H4 ({fp(sym, p['tp'])}) ≈ {p['rr']}R.",
                  criteria=["Direcção = sentido do quadrante H4 (continuação).", "Entrada no limite proximal do FVG/OB deixado pela perna do CHoCH.",
                            "Stop além do ponto protegido do micro — não dentro do FVG (V3).", "Alvo na ERL do quadrante macro (V3: \"stop no micro, alvo no macro\").",
                            "Avalia-se a aplicação das regras, não o resultado; mesma vela com SL e TP = stop."])
        write(ex)

# ------------------------------------------------------------ índice e exemplos
idx_p = f"{OUT}/content/exercises/index.json"
old = [e for e in json.load(open(idx_p)) if e["lesson"] not in ("L9", "L10", "L11", "L12")]
json.dump(old + EX, open(idx_p, "w"), ensure_ascii=False, separators=(",", ":"))
print("exercícios M2:", Counter((e["lesson"]) for e in EX), file=sys.stderr)

def example_mtf(r, tag):
    ev = r["ev"]; sym = ev["sym"]; m, a, cs = m_slice(r, 400); end = len(cs) - 1; res = r["res"]
    cut = res["i"] - a + 1
    ctx = (f"{NAMES[sym]}: no H4, BOS {'de alta' if r['d'] > 0 else 'de baixa'} e quadrante {fp(sym, ev['q']['L'])}–{fp(sym, ev['q']['H'])} (50% = {fp(sym, ev['q']['eq'])}); "
           f"POI extremo {fp(sym, r['zone']['ext']['bot'])}–{fp(sym, r['zone']['ext']['top'])} tocado em {fmt(DATA[(sym, 'h4')][r['touch']][0])}. "
           + (f"No M15, CHoCH em {fmt(m[res['i']][0])}." if res["kind"] == "choch" else f"No M15 o preço fechou além do POI em {fmt(m[res['i']][0])}: zona invalidada."))
    return dict(title=f"{NAMES[sym]} · H4→M15 · {tag}", meta=meta(sym, "m15", m, a), date=fmt(m[a + cut - 1][0]), candles=cs, cut=cut,
                annBefore=m_ann(r, a, end, False), annAfter=m_ann(r, a, end, True) + ([dict(type="hline", price=r["plan"]["tp"], i1=res["i"] - a, i2=end, role="tp", label="Alvo macro")] if "plan" in r else []),
                context=ctx, explain="Gráfico M15 com os níveis do H4 sobrepostos, gerados pelas mesmas regras dos exercícios.",
                outcome=sim_txt(r["plan"]) if "plan" in r else "Sem operação: o POI do H4 falhou antes de haver confirmação no micro.",
                conditions=["Confirmação: CHoCH no M15 após o toque no POI do H4.", "Invalidação: fecho do M15 além do POI do H4, ou fecho além do stop após a entrada."])

def example_zone(ev, z, ti, stop_i, reach, tag):
    sym, tf = ev["sym"], ev["tf"]; c = DATA[(sym, tf)]; q = ev["q"]; d = q["dir"]
    a, cs = sl_(c, min(q["lo_i"], q["hi_i"]) - 30, ti + 110); end = len(cs) - 1
    ctx = (f"{NAMES[sym]} em {TFL[tf]}: quadrante {fp(sym, q['L'])}–{fp(sym, q['H'])} (50% = {fp(sym, q['eq'])}). Formou-se uma zona interna "
           f"{fp(sym, z['int']['bot'])}–{fp(sym, z['int']['top'])} {'acima' if d > 0 else 'abaixo'} do 50%, testada em {fmt(c[ti][0])}.")
    out = ("A zona interna foi violada" + (f" em {fmt(c[stop_i][0])}" if stop_i else "") + "." if stop_i else "A zona interna aguentou: a indução é um risco, não uma certeza.") + \
          (f" O preço chegou à zona extrema em {fmt(c[reach][0])}." if reach else " A zona extrema não foi testada no período mostrado.")
    ann = q_ann(q, a, end, d) + [z_ann(z["int"], a, end, "invalid", "Zona interna (indução)"), z_ann(z["ext"], a, end, "ob", "Zona extrema")]
    return dict(title=f"{NAMES[sym]} · {TFL[tf]} · {tag}", meta=meta(sym, tf, c, a), date=fmt(c[a + ti - a][0]), candles=cs, cut=ti - a + 1,
                annBefore=ann, annAfter=ann, context=ctx, explain="Anotações geradas pelas regras documentadas (ver Critérios).", outcome=out,
                conditions=["Zona válida: extrema, do lado certo do 50%, origem do BOS.", "Zona de indução: interna, a meio do quadrante, sem nova quebra de estrutura."])

used_ids = set()
zc = cand_all = [x for x in [(ev, z, first_touch(DATA[(ev['sym'], ev['tf'])], z['int_form'] + 1, z['int'], ev['q']['dir'], z['int_form'] + 80)) for ev, z in ZEV[-300:]] if x[2]]
zfull = []
for ev, z, ti in zc:
    c = DATA[(ev["sym"], ev["tf"])]; d = ev["q"]["dir"]
    zfull.append((ev, z, ti, broke(c, ti, z["int"]["bot"] if d > 0 else z["int"]["top"], d), first_touch(c, ti, z["ext"], d, ti + 150)))
viol = [x for x in zfull if x[3] and x[4]][:4]; held = [x for x in zfull if not x[3]][:2]
zex = [example_zone(*x, "indução: zona interna violada") for x in viol] + [example_zone(*x, "zona interna aguentou") for x in held]
mt_good = [r for r in ch_ok[150:] if r["plan"]["sim"]["result"] == "alvo"][:2]
mt_bad = [r for r in ch_ok[150:] if r["plan"]["sim"]["result"] == "stop"][:2]
mt_inv = inval[40:42]
mex = [example_mtf(r, "bem-sucedido") for r in mt_good] + [example_mtf(r, "malsucedido") for r in mt_bad] + [example_mtf(r, "sem confirmação") for r in mt_inv]
for L, items in {"L9": zex, "L10": zex[1:] + zex[:1], "L11": mex, "L12": mex[1:] + mex[:1]}.items():
    json.dump(items, open(f"{OUT}/content/examples/{L}.json", "w"), ensure_ascii=False, separators=(",", ":"))

# estatística para a aula 12
st = Counter(r["plan"]["sim"]["result"] for r in ch_ok)
json.dump(dict(n=len(ch_ok), alvo=st["alvo"], stop=st["stop"], rate=round(100 * st["alvo"] / max(1, st["alvo"] + st["stop"]), 1)),
          open(os.path.join(os.path.dirname(__file__), "..", "m2stats.json"), "w"))
print("stats", st, file=sys.stderr)
rs = [r["plan"] for r in ch_ok if r["plan"]["sim"]["result"] in ("alvo", "stop")]
exp = sum((p["rr"] if p["sim"]["result"] == "alvo" else -1) for p in rs) / len(rs)
import statistics
print("RR mediano", statistics.median(p["rr"] for p in rs), "expectativa R/op", round(exp, 3), "n", len(rs), file=sys.stderr)
by = Counter(); 
for p in rs: by[(p["rr"] >= 4, p["sim"]["result"])] += 1
print(by, file=sys.stderr)
