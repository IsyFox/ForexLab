"""ForexLab — detecção determinística dos conceitos do Módulo 1.

Todas as regras estão documentadas em data/sources/CRITERIOS.md e são as
mesmas usadas para gerar as marcações de referência dos exercícios.
"""
import csv, datetime as dt
from dataclasses import dataclass, field

import os
RAW = os.environ.get("FOREXLAB_RAW", os.path.join(os.path.dirname(__file__), "..", "raw_data"))
DIV = {"EURUSD": 1e5, "GBPUSD": 1e5, "AUDUSD": 1e5, "USDCAD": 1e5, "USDCHF": 1e5,
       "USDJPY": 1e3, "XAUUSD": 1e2}
DIGITS = {"EURUSD": 5, "GBPUSD": 5, "AUDUSD": 5, "USDCAD": 5, "USDCHF": 5, "USDJPY": 3, "XAUUSD": 2}
NAMES = {"EURUSD": "EUR/USD", "GBPUSD": "GBP/USD", "AUDUSD": "AUD/USD", "USDCAD": "USD/CAD",
         "USDCHF": "USD/CHF", "USDJPY": "USD/JPY", "XAUUSD": "XAU/USD (ouro em dólares)"}
TFMIN = {"m15": 15, "m30": 30, "h1": 60, "h4": 240, "d1": 1440}


def load(sym, tf):
    rows = []
    with open(f"{RAW}/{sym}/{sym}{tf}.csv") as f:
        r = csv.reader(f); next(r)
        d = DIV[sym]; nd = DIGITS[sym]
        for x in r:
            ts = x[0] if len(x[0]) > 10 else x[0] + " 00:00:00"
            t = int(dt.datetime.fromisoformat(ts).replace(tzinfo=dt.timezone.utc).timestamp())
            o, h, l, c = (round(float(v) / d, nd) for v in x[1:5])
            if h < max(o, c) or l > min(o, c):  # integridade
                continue
            rows.append((t, o, h, l, c))
    return rows


def atr(c, n=14):
    out = [None] * len(c); s = 0; trs = []
    for i in range(len(c)):
        h, l = c[i][2], c[i][3]
        pc = c[i - 1][4] if i else c[i][4]
        tr = max(h - l, abs(h - pc), abs(l - pc)); trs.append(tr)
        if i >= n: out[i] = sum(trs[i - n + 1:i + 1]) / n
    return out


def pivots(c, k):
    """Swing high/low fractal: extremo estrito face às k velas anteriores e >= às k seguintes."""
    hi, lo = [], []
    for i in range(k, len(c) - k):
        h = c[i][2]; l = c[i][3]
        if all(h > c[j][2] for j in range(i - k, i)) and all(h >= c[j][2] for j in range(i + 1, i + k + 1)):
            hi.append(i)
        if all(l < c[j][3] for j in range(i - k, i)) and all(l <= c[j][3] for j in range(i + 1, i + k + 1)):
            lo.append(i)
    return hi, lo


@dataclass
class BOS:
    i: int          # vela que fecha além do swing
    dir: int        # +1 alta, -1 baixa
    level: float    # preço do swing quebrado
    swing: int      # índice do swing quebrado
    origin: int     # swing oposto que originou a impulsão (ponto protegido)


def structure(c, k=3):
    """BOS por FECHO além do último swing não quebrado (confirmado k velas depois)."""
    hi, lo = pivots(c, k)
    his = set(hi); los = set(lo)
    out = []
    last_hi = last_lo = None  # (idx) do último swing confirmado ainda não quebrado
    for i in range(len(c)):
        # confirma pivots com atraso k (sem olhar para o futuro)
        j = i - k
        if j in his: last_hi = j
        if j in los: last_lo = j
        cl = c[i][4]
        if last_hi is not None and cl > c[last_hi][2]:
            org = _last_before(lo, i, last_hi)
            out.append(BOS(i, 1, c[last_hi][2], last_hi, org)); last_hi = None
        if last_lo is not None and cl < c[last_lo][3]:
            org = _last_before(hi, i, last_lo)
            out.append(BOS(i, -1, c[last_lo][3], last_lo, org)); last_lo = None
    return out, hi, lo


def _last_before(piv, i, after):
    """Swing oposto mais recente antes de i (preferindo depois do swing quebrado)."""
    cand = [x for x in piv if x < i]
    if not cand: return None
    after_cand = [x for x in cand if x > after]
    return after_cand[-1] if after_cand else cand[-1]


def extreme_between(c, a, b, side):
    """Índice da máxima (side=+1) ou mínima (-1) entre a..b inclusivo."""
    rng = range(max(a, 0), min(b, len(c) - 1) + 1)
    return max(rng, key=lambda j: c[j][2]) if side > 0 else min(rng, key=lambda j: c[j][3])


def quadrant(c, bos, hi, lo, max_wait=80):
    """Quadrante operacional após um BOS: do ponto protegido (origem) ao extremo da
    perna, confirmado quando se forma um swing no sentido do BOS depois da quebra."""
    if bos.origin is None: return None
    if bos.dir > 0:
        nxt = [x for x in hi if bos.i <= x <= bos.i + max_wait]
        if not nxt: return None
        top = extreme_between(c, bos.i, nxt[0], 1)
        bot = extreme_between(c, bos.origin, bos.i, -1)
        H, L = c[top][2], c[bot][3]
        return dict(dir=1, hi_i=top, lo_i=bot, H=H, L=L, eq=(H + L) / 2, confirm=nxt[0] + 3)
    else:
        nxt = [x for x in lo if bos.i <= x <= bos.i + max_wait]
        if not nxt: return None
        bot = extreme_between(c, bos.i, nxt[0], -1)
        top = extreme_between(c, bos.origin, bos.i, 1)
        H, L = c[top][2], c[bot][3]
        return dict(dir=-1, hi_i=top, lo_i=bot, H=H, L=L, eq=(H + L) / 2, confirm=nxt[0] + 3)


def fvgs(c, a, b, direction=0, min_size=0.0):
    out = []
    for i in range(max(a, 1), min(b, len(c) - 1)):
        if direction >= 0 and c[i - 1][2] < c[i + 1][3] and c[i + 1][3] - c[i - 1][2] > min_size:
            out.append(dict(i=i, dir=1, top=c[i + 1][3], bot=c[i - 1][2]))
        if direction <= 0 and c[i - 1][3] > c[i + 1][2] and c[i - 1][3] - c[i + 1][2] > min_size:
            out.append(dict(i=i, dir=-1, top=c[i - 1][3], bot=c[i + 1][2]))
    return out


def order_block(c, start, end, direction):
    """Última vela contrária antes do deslocamento: para movimento de baixa (-1) é a
    última vela de alta (fecho > abertura) entre start..end; para alta, a última de baixa."""
    for j in range(end, start - 1, -1):
        o, cl = c[j][1], c[j][4]
        if direction < 0 and cl > o: return dict(i=j, top=c[j][2], bot=c[j][3])
        if direction > 0 and cl < o: return dict(i=j, top=c[j][2], bot=c[j][3])
    return None


def sweeps(c, levels, a, b):
    """Captura de liquidez: pavio ultrapassa o nível e a vela FECHA de volta dentro."""
    out = []
    for lv in levels:  # lv = (idx, price, side) side=+1 máxima, -1 mínima
        idx, p, side = lv
        for i in range(max(a, idx + 1), b):
            if side > 0:
                if c[i][4] > p: break  # quebra por fecho: não é captura
                if c[i][2] > p: out.append(dict(i=i, level=p, level_i=idx, side=1)); break
            else:
                if c[i][4] < p: break
                if c[i][3] < p: out.append(dict(i=i, level=p, level_i=idx, side=-1)); break
    return out


def mss_after(c, sweep_i, side, internal_hi, internal_lo, window=40):
    """MSS: após captura de máxima (side=+1), fecho abaixo do swing interno de baixa
    mais recente anterior à captura (e vice-versa). Devolve dict ou None."""
    if side > 0:
        ref = [x for x in internal_lo if x < sweep_i]
        if not ref: return None
        r = ref[-1]; lvl = c[r][3]
        for i in range(sweep_i + 1, min(len(c), sweep_i + window)):
            if c[i][2] > c[sweep_i][2]: return None  # nova máxima invalida antes do MSS
            if c[i][4] < lvl: return dict(i=i, level=lvl, ref=r, dir=-1)
    else:
        ref = [x for x in internal_hi if x < sweep_i]
        if not ref: return None
        r = ref[-1]; lvl = c[r][2]
        for i in range(sweep_i + 1, min(len(c), sweep_i + window)):
            if c[i][3] < c[sweep_i][3]: return None
            if c[i][4] > lvl: return dict(i=i, level=lvl, ref=r, dir=1)
    return None


def simulate(c, start, direction, entry, sl, tp, max_bars=400):
    """Simula ordem limite: activa quando o preço toca a entrada. Regra conservadora:
    se SL e TP forem tocados na mesma vela, conta-se o SL (sem dados intrabarra)."""
    filled = None
    for i in range(start, min(len(c), start + max_bars)):
        o, h, l, cl = c[i][1:5]
        if filled is None:
            if l <= entry <= h:
                filled = i
                # na própria vela de activação verifica só o stop (conservador)
                if (direction > 0 and l <= sl) or (direction < 0 and h >= sl):
                    return dict(result="stop", fill=i, exit=i, ambiguous=True)
            continue
        hit_sl = (l <= sl) if direction > 0 else (h >= sl)
        hit_tp = (h >= tp) if direction > 0 else (l <= tp)
        if hit_sl and hit_tp: return dict(result="stop", fill=filled, exit=i, ambiguous=True)
        if hit_sl: return dict(result="stop", fill=filled, exit=i, ambiguous=False)
        if hit_tp: return dict(result="alvo", fill=filled, exit=i, ambiguous=False)
    if filled is None: return dict(result="nao_activada", fill=None, exit=None, ambiguous=False)
    return dict(result="em_aberto", fill=filled, exit=None, ambiguous=False)
