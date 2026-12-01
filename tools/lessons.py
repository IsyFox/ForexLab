"""Conteúdo do Módulo 1 (fontes: V1 X3by2iQsFfo, V2 00zgKjNrguM). Gera content/lessons/*.json e content/modules/modules.json."""
import json, sys, itertools
OUT = sys.argv[1]
V1 = "https://www.youtube.com/watch?v=X3by2iQsFfo"; V2 = "https://www.youtube.com/watch?v=00zgKjNrguM"


def wp(seg, k):
    """índice da vela onde o caminho atinge o ponto k (k>=1)"""
    return sum(seg[:k]) - 1


def D(path, seg, ann=(), steps=None, seed=7, over=None, hl=None, h=None):
    d = dict(path=path, seg=seg, seed=seed, ann=list(ann))
    if steps: d["steps"] = steps
    if over: d["over"] = over
    if hl: d["hl"] = hl
    if h: d["h"] = h
    return d


def hl(y, role, label, x1=None, x2=None, tip=None, step=0): return dict(t="hline", y=y, role=role, label=label, x1=x1, x2=x2, tip=tip or label, step=step)
def zone(y1, y2, role, label, x1=None, x2=None, tip=None, step=0): return dict(t="zone", y1=y1, y2=y2, role=role, label=label, x1=x1, x2=x2, tip=tip or label, step=step)
def mark(x, role, label, pos="a", tip=None, step=0): return dict(t="mark", x=x, role=role, label=label, pos=pos, tip=tip or label, step=step)
def arrow(x1, y1, x2, y2, role, label="", tip=None, step=0): return dict(t="arrow", x1=x1, y1=y1, x2=x2, y2=y2, role=role, label=label, tip=tip or label, step=step)
def cross(x, y, label, tip=None, step=0): return dict(t="cross", x=x, y=y, label=label, tip=tip or label, step=step)
def text(x, y, label, role="text", step=0): return dict(t="text", x=x, y=y, label=label, role=role, step=step)


# ------------------------------------------------------------------ diagramas reutilizáveis
UP = [20, 46, 34, 62, 49, 80, 66]; UPS = [5, 3, 5, 3, 5, 3]
u = lambda k: wp(UPS, k)
DN = [80, 54, 66, 38, 51, 22, 34]; DNS = UPS
d_ = lambda k: wp(DNS, k)

LESSONS = []

# ================================================================== L1
L1 = dict(id="L1", n=1, title="Estrutura de mercado: impulsão, correcção e BOS", short="Swings, quebra de estrutura e ponto protegido",
  level="Iniciante", minutes=25, tags=["estrutura", "swing high", "swing low", "BOS", "higher high", "higher low", "lower high", "lower low", "ponto protegido", "tendência"],
  sources=[dict(v="V1", url=V1, t="05:29", note="estrutura principal: impulsão, correcção, quebra"), dict(v="V2", url=V2, t="01:00", note="BOS forma o quadrante")],
  intro="""<p>Antes de falar de liquidez ou de entradas, é preciso saber <b>quem está no controlo</b> do preço. A metodologia estudada lê o mercado como uma sequência de <b>impulsões</b> (movimentos fortes no sentido da tendência) e <b>correcções</b> (recuos). Quando uma nova impulsão <b>quebra a estrutura</b> — ultrapassa com fecho o último topo (ou fundo) relevante — confirma-se a continuação: é o <b>BOS</b> (<i>Break of Structure</i>).</p>
<p>Esta aula é a base de tudo o resto: o BOS é o que define o <b>quadrante operacional</b> (aula 2), onde está a <b>liquidez</b> (aula 3) e qual é o <b>ponto protegido</b> que serve de referência para o stop (aula 7).</p>""",
  detail=[
    ("O que é", "Uma leitura do preço em swings: <b>Swing High</b> (topo local) e <b>Swing Low</b> (fundo local). Em tendência de alta formam-se <b>Higher Highs (HH)</b> e <b>Higher Lows (HL)</b>; em tendência de baixa, <b>Lower Highs (LH)</b> e <b>Lower Lows (LL)</b>."),
    ("Como funciona", "O mercado faz impulsão → correcção → impulsão. Cada impulsão que fecha além do swing anterior confirma a direcção (BOS). A correcção que a antecede deixa um swing no sentido oposto: o ponto que originou a quebra."),
    ("Como se forma", "1) Impulsão cria um topo. 2) Correcção recua e forma um fundo. 3) Nova impulsão fecha acima do topo anterior → BOS. O fundo do passo 2 passa a ser o <b>ponto protegido</b>."),
    ("Como identificar", "No ForexLab, um swing é um extremo com pelo menos 3 velas de cada lado mais baixas (topo) ou mais altas (fundo). O BOS exige <b>fecho</b> além do swing — um pavio que ultrapassa e volta não é BOS (é uma captura, aula 4)."),
    ("Quando se aplica", "Em qualquer timeframe; o autor marca a <b>estrutura principal</b> num timeframe maior (ex.: H1) e a <b>estrutura interna</b> num menor (M5/M1) (V1, 05:49)."),
    ("Quando não se aplica", "Em consolidações sem impulsões claras: os swings sucedem-se sem quebras e qualquer \"BOS\" é ruído. Também não se deve misturar swings de timeframes diferentes na mesma leitura."),
    ("Relação com outros conceitos", "O BOS define o quadrante (aula 2); os extremos do quadrante são a ERL (aula 3); a quebra da estrutura interna em sentido contrário é o MSS/CHoCH (aula 5)."),
    ("Limitações", "A identificação de swings depende do timeframe e do parâmetro escolhido (aqui 3 velas). Duas pessoas podem marcar swings ligeiramente diferentes; por isso os exercícios usam tolerâncias.")],
  illus=[dict(title="Estrutura de alta com BOS e ponto protegido", caption="Clica em cada anotação. HH/HL sucessivos; cada fecho acima do topo anterior é um BOS.",
    d=D(UP, UPS, [mark(u(1), "structure", "HH"), mark(u(2), "protected", "HL", "b"), mark(u(3), "structure", "HH"), mark(u(4), "protected", "HL · protegido", "b", "O último fundo antes da quebra é o ponto protegido: enquanto não for quebrado, a estrutura de alta mantém-se."),
             hl(46, "structure", "BOS ↑", u(1), u(3) - 1, "Fecho acima do topo anterior (46) → quebra de estrutura de alta."), hl(62, "structure", "BOS ↑", u(3), u(5) - 1),
             arrow(u(2), 30, u(3), 60, "bull", "impulsão"), arrow(u(3), 64, u(4), 50, "bear", "correcção")])),
    dict(title="Espelho: estrutura de baixa", caption="LH/LL sucessivos; cada fecho abaixo do fundo anterior é um BOS de baixa.",
    d=D(DN, DNS, [mark(d_(1), "structure", "LL", "b"), mark(d_(2), "protected", "LH"), mark(d_(3), "structure", "LL", "b"), mark(d_(4), "protected", "LH · protegido"),
             hl(54, "structure", "BOS ↓", d_(1), d_(3) - 1), hl(38, "structure", "BOS ↓", d_(3), d_(5) - 1)], seed=3))],
  steps=dict(title="Formação passo a passo de um BOS", d=D(UP[:5] + [70], UPS[:4] + [6], [
      mark(u(1), "structure", "Swing High", step=1), mark(u(2), "protected", "Swing Low", "b", step=2),
      hl(46, "structure", "nível a quebrar", u(1), u(3), step=2), mark(wp(UPS[:4] + [6], 3) - 2, "structure", "BOS (fecho)", step=3),
      mark(u(2), "protected", "ponto protegido", "b", step=4)],
      steps=[dict(upto=u(1), caption="Impulsão de alta: o preço sobe e forma um topo."),
             dict(upto=u(1) + 3, caption="Três velas sem ultrapassar o topo confirmam o <b>Swing High</b>."),
             dict(upto=u(2) + 3, caption="A correcção forma um <b>Swing Low</b>. O topo anterior passa a ser o nível a quebrar."),
             dict(upto=u(3) - 1, caption="Nova impulsão <b>fecha</b> acima do Swing High: <b>BOS de alta</b> confirmado."),
             dict(upto=u(4), caption="O Swing Low que originou a impulsão é agora o <b>ponto protegido</b>. Se for quebrado, a leitura de alta deixa de ser válida.")])),
  compare=[dict(title="BOS por fecho vs. apenas pavio", left=dict(label="Válido — fecho acima", verdict="ok", d=D([30, 60, 48, 70], [4, 4, 5], [hl(60, "structure", "topo", 3, 12), mark(10, "structure", "BOS", "a")], seed=5)),
      right=dict(label="Inválido — só o pavio ultrapassa", verdict="bad", d=D([30, 60, 48, 58, 44], [4, 4, 4, 4], [hl(60, "liquidity", "topo", 3, 15), mark(11, "sweep", "pavio", "a"), cross(11, 66, "não é BOS")], over={11: dict(h=64)}, seed=5)),
      note="Se a vela não fecha além do nível, a estrutura não foi quebrada. Esse comportamento é estudado como captura de liquidez na aula 4."),
    dict(title="Bullish vs. bearish", left=dict(label="Estrutura de alta (HH/HL)", verdict="neu", d=D(UP, UPS, [mark(u(1), "structure", "HH"), mark(u(2), "protected", "HL", "b"), mark(u(3), "structure", "HH"), mark(u(4), "protected", "HL", "b")])),
      right=dict(label="Estrutura de baixa (LH/LL)", verdict="neu", d=D(DN, DNS, [mark(d_(1), "structure", "LL", "b"), mark(d_(2), "protected", "LH"), mark(d_(3), "structure", "LL", "b"), mark(d_(4), "protected", "LH")], seed=3)),
      note="As regras são simétricas: troca máximas por mínimas.")],
  errors=[dict(title="Marcar BOS no pavio", text="Um pavio além do topo seguido de fecho de volta para dentro é captura, não quebra. Tratar como BOS leva a comprar no pior sítio.",
      d=D([30, 60, 48, 58, 40], [4, 4, 4, 5], [hl(60, "liquidity", "topo", 3, 16), mark(11, "sweep", "\"BOS\"?"), cross(11, 67, "erro"), arrow(12, 56, 16, 42, "bear", "preço inverte")], over={11: dict(h=64)})),
    dict(title="Contar swings minúsculos como estrutura", text="Pequenas oscilações dentro de uma correcção não são swings da estrutura principal; no timeframe de análise só contam extremos com velas de confirmação dos dois lados.",
      d=D([30, 60, 56, 58, 54, 57, 48, 72], [4, 4, 1, 1, 1, 1, 3, 4], [mark(wp([4, 4, 1, 1, 1, 1, 3, 4], 3), "invalid", "?"), mark(wp([4, 4, 1, 1, 1, 1, 3, 4], 5), "invalid", "?"), cross(9, 64, "ruído interno"), mark(wp([4, 4, 1, 1, 1, 1, 3, 4], 1), "structure", "Swing High real")], seed=9)),
    dict(title="Ignorar a quebra do ponto protegido", text="Quando o fundo protegido é quebrado com fecho, a estrutura de alta terminou. Continuar a procurar compras é operar contra a nova informação.",
      d=D([30, 60, 45, 66, 38], [4, 4, 4, 6], [mark(wp([4, 4, 4, 6], 2), "protected", "protegido", "b"), hl(45, "invalid", "quebra do protegido", 8, 18), cross(17, 40, "estrutura invalidada")], seed=4))],
  checklist=["Escolhi o timeframe da estrutura principal (ex.: H1) antes de marcar.", "Marquei swings com velas de confirmação dos dois lados.", "A vela de quebra FECHA além do swing (não apenas o pavio).",
             "Identifiquei o swing oposto que originou a impulsão: é o ponto protegido.", "Sei qual o preço que invalida a leitura (fecho além do ponto protegido)."]
)
LESSONS.append(L1)

# ================================================================== L2
QS = [6, 6, 5, 4, 4]; QP = [22, 78, 60, 70, 40, 62]; q = lambda k: wp(QS, k)
L2 = dict(id="L2", n=2, title="Quadrante operacional e Premium/Discount (50%)", short="Localização: onde comprar e onde vender", level="Iniciante", minutes=25,
  tags=["quadrante", "range", "premium", "discount", "equilíbrio", "50%", "fibonacci", "localização"],
  sources=[dict(v="V1", url=V1, t="01:03", note="premium/discount para compras e vendas"), dict(v="V2", url=V2, t="00:58", note="quadrante operacional")],
  intro="""<p>O autor resume a primeira regra para procurar reversões numa palavra: <b>localização</b> (V1, 00:50). Depois de um BOS, a perna que quebrou a estrutura define o <b>quadrante operacional</b> (o <i>range</i>), da mínima à máxima do movimento.</p>
<p>Traçando um Fibonacci de 0% a 100% sobre essa perna, o nível de <b>50% é o equilíbrio</b>. Abaixo dele o preço está <b>barato (discount)</b>; acima, <b>caro (premium)</b>. Compras procuram-se em desconto e vendas em premium. Entrar no lado errado do 50% é, nas palavras do autor, entrar atrasado.</p>""",
  detail=[("O que é", "O quadrante operacional é o intervalo entre a mínima e a máxima da perna que gerou o último BOS. O 50% divide-o em premium e discount."),
    ("Como funciona", "Segundo o autor, um pullback tende a corrigir cerca de 50% da impulsão antes da continuação (V1, 01:47). Por isso o 50% serve de <b>filtro de localização</b> e de <b>alvo</b> mínimo em reversões (V1, 09:52)."),
    ("Como se forma", "BOS → a perna continua até formar um swing no sentido da quebra → só então o extremo fica definido e o quadrante está completo."),
    ("Como identificar", "Mínima do ponto protegido até à máxima da perna (alta), ou máxima do ponto protegido até à mínima da perna (baixa). 50% = (máxima + mínima) / 2."),
    ("Quando se aplica", "Para decidir SE vale a pena procurar uma entrada: compra só em discount, venda só em premium; e para definir o alvo de reversões no 50%."),
    ("Quando não se aplica", "Antes de o extremo da perna estar confirmado (o quadrante ainda está a crescer) e quando não houve BOS claro — sem quadrante não há premium nem discount."),
    ("Relação com outros conceitos", "Os extremos do quadrante são a ERL (aula 3). A captura e o MSS (aulas 4–5) devem acontecer na zona certa do quadrante para serem úteis."),
    ("Limitações", "O 50% é uma referência estatística e não um suporte \"mágico\": muitos pullbacks ficam aquém ou vão muito além. É um filtro de localização, não um sinal de entrada.")],
  illus=[dict(title="Quadrante de alta com premium e discount", caption="O quadrante vai do ponto protegido ao topo da perna. Compras: abaixo do 50%.",
    d=D(QP, QS, [zone(78, 50, "premium", "Premium (caro)", 0, None), zone(50, 22, "discount", "Discount (barato)", 0, None), hl(50, "eq", "50% — equilíbrio"),
                 hl(78, "liquidity", "100% (máxima)", q(1)), hl(22, "liquidity", "0% (mínima)", 0), mark(q(1), "structure", "máxima da perna"), mark(0, "protected", "ponto protegido", "b"),
                 text(q(4), 34, "procurar compras aqui", "bull"), text(q(2), 72, "comprar aqui = atrasado", "bear")]))],
  steps=dict(title="Construir o quadrante e esperar a localização", d=D(QP, QS, [
      mark(0, "protected", "origem", "b", step=1), mark(q(1), "structure", "máxima", step=2), hl(50, "eq", "50%", step=3),
      zone(78, 50, "premium", "Premium", step=3), zone(50, 22, "discount", "Discount", step=3), mark(q(4), "bull", "em desconto", "b", step=4)],
      steps=[dict(upto=q(1) - 2, caption="Impulsão a quebrar estrutura (BOS)."), dict(upto=q(1) + 2, caption="A origem da impulsão é o extremo inferior do quadrante."),
             dict(upto=q(2), caption="Forma-se um swing: a máxima da perna fica definida."), dict(upto=q(3), caption="Traça-se o 50%. O preço ainda está em premium: não há compra."),
             dict(upto=q(4), caption="O preço entra em <b>discount</b>: só agora faz sentido procurar sinais de compra (aulas 4–7).")])),
  compare=[dict(title="Compra em discount vs. compra em premium", left=dict(label="Bem localizada (abaixo de 50%)", verdict="ok", d=D(QP[:5] + [80], QS[:4] + [6], [hl(50, "eq", "50%"), mark(q(4), "entry", "entrada", "b"), hl(50, "tp", "alvo mínimo 50%", q(4), None)])),
      right=dict(label="Atrasada (acima de 50%)", verdict="bad", d=D(QP[:4] + [58, 40], QS[:3] + [3, 5], [hl(50, "eq", "50%"), mark(q(3), "entry", "entrada", "a"), cross(q(3) + 6, 46, "stop")], seed=12)),
      note="A mesma compra feita acima do 50% tem menos espaço até ao alvo e está mais exposta a uma correcção normal (V1, 02:11)."),
    dict(title="Vendas: premium vs. discount", left=dict(label="Venda em premium", verdict="ok", d=D([78, 22, 40, 30, 62, 25], QS, [hl(50, "eq", "50%"), mark(q(4), "entry", "venda")], seed=8)),
      right=dict(label="Venda em discount", verdict="bad", d=D([78, 22, 40, 30, 44, 70], QS, [hl(50, "eq", "50%"), mark(q(4), "entry", "venda", "b"), cross(q(5) - 1, 66, "stop")], seed=8)),
      note="Espelho da regra anterior (V1, 02:41–03:42).")],
  errors=[dict(title="Quadrante traçado a partir de um fundo interno", text="O extremo inferior tem de ser o ponto protegido que originou a impulsão, não um fundo intermédio. Um quadrante mal traçado desloca o 50% e muda a decisão.",
      d=D(QP, QS, [hl(22, "liquidity", "origem correcta", 0), hl(60, "invalid", "origem errada", q(2)), cross(q(2), 60, "erro")])),
    dict(title="Usar o 50% antes de a perna terminar", text="Enquanto o preço continuar a fazer máximas, o 100% muda e o 50% sobe. Espera pela confirmação do swing.",
      d=D([22, 60, 56, 78, 66], [5, 2, 4, 4], [hl(41, "invalid", "50% prematuro", 6), hl(50, "eq", "50% real", 10), arrow(7, 58, 10, 77, "bull", "perna continua")]))],
  checklist=["Há um BOS claro no timeframe de análise.", "O extremo da perna está confirmado por um swing.", "O quadrante vai do ponto protegido ao extremo da perna.",
             "Para compras, o preço está abaixo de 50%; para vendas, acima.", "O alvo mínimo de uma reversão é o 50% do quadrante."]
)
LESSONS.append(L2)

# ================================================================== L3
LS = [6, 3, 3, 3, 3, 3, 4]; LP = [20, 80, 55, 66, 50, 64, 52, 72]; l3 = lambda k: wp(LS, k)
L3 = dict(id="L3", n=3, title="Liquidez: ERL e IRL", short="Qual liquidez importa e porquê", level="Intermédio", minutes=30,
  tags=["liquidez", "ERL", "IRL", "external range liquidity", "internal range liquidity", "stops", "liquidity pool", "ímã"],
  sources=[dict(v="V2", url=V2, t="01:50", note="ERL vs IRL"), dict(v="V1", url=V1, t="03:54", note="liquidez = ordens acumuladas")],
  intro="""<p>Liquidez são <b>ordens acumuladas</b>: stops de quem já está posicionado e ordens de quem espera entrar. O erro que o autor aponta é ver liquidez em todo o lado; a pergunta útil é <b>qual liquidez o mercado vai buscar primeiro</b> (V2, 00:40).</p>
<p>Dentro do quadrante há dois tipos: a <b>ERL</b> (<i>External Range Liquidity</i>), nas máximas e mínimas do quadrante, e a <b>IRL</b> (<i>Internal Range Liquidity</i>), nos suportes e resistências internos onde o retalho opera. Ambas funcionam como <b>ímanes</b>: podem atrair ou repelir o preço (V2, 05:54).</p>""",
  detail=[("O que é", "ERL: liquidez acima da máxima e abaixo da mínima do quadrante (swing points principais). IRL: liquidez gerada dentro do quadrante — topos e fundos internos, acumulações, suportes e resistências."),
    ("Como funciona", "Quem comprou no fundo do quadrante tem stops abaixo dele; quem vendeu no topo, acima (V2, 02:20). Dentro do quadrante, quem compra num suporte interno põe o stop abaixo dele: forma-se uma <b>piscina de liquidez</b> (V2, 04:14)."),
    ("Como se forma", "Cada swing deixa ordens além do seu extremo. Impulsões que <b>falham</b> em quebrar a estrutura também deixam um nível a ser buscado (V2, 14:25)."),
    ("Como identificar", "Primeiro o quadrante (aula 2). ERL = os seus dois extremos. IRL = swings internos dentro do quadrante — no ForexLab, fractais de 2 velas afastados pelo menos 10% dos extremos."),
    ("Quando se aplica", "Para definir alvos (o preço tende a procurar a próxima liquidez) e para reconhecer onde podem ocorrer capturas (aula 4). Máximas/mínimas de sessão e de abertura também são liquidez relevante (V1, 04:03)."),
    ("Quando não se aplica", "Liquidez por si só não indica direcção. Uma captura de IRL não significa reversão nem continuação sem confirmação estrutural (V2, 05:11)."),
    ("Relação com outros conceitos", "A ERL depende do quadrante (aula 2). Capturas de IRL/ERL seguidas de MSS (aula 5) formam os quatro cenários da aula 8."),
    ("Limitações", "A liquidez não é observável directamente nos dados OHLC: é uma inferência a partir de onde estariam stops e ordens. Os níveis marcados são hipóteses de trabalho.")],
  illus=[dict(title="ERL nos extremos, IRL no interior do quadrante", caption="As linhas tracejadas âmbar são liquidez; clica nelas.",
    d=D(LP, LS, [hl(80, "liquidity", "ERL — máxima", l3(1), None, "Acima da máxima: stops de quem vendeu no topo."), hl(20, "liquidity", "ERL — mínima", 0, None, "Abaixo da mínima: stops de quem comprou no fundo."),
                 hl(66, "liquidity", "IRL (resistência interna)", l3(3) - 1, None, "Topos internos: quem vende aqui põe stops acima → IRL."), hl(50, "liquidity", "IRL (suporte interno)", l3(4) - 1, None, "Fundos internos: compradores de retalho com stops abaixo → IRL."),
                 zone(80, 20, "eq", "quadrante", 0, None)]))],
  steps=dict(title="Como se acumula uma piscina de liquidez", d=D(LP + [44], LS + [3], [
      hl(80, "liquidity", "ERL", l3(1), step=1), hl(20, "liquidity", "ERL", 0, step=1), mark(l3(4), "bull", "compras", "b", step=2), mark(l3(6), "bull", "compras", "b", step=3),
      hl(50, "liquidity", "stops (IRL)", l3(4) - 1, step=3), mark(wp(LS + [3], 8), "sweep", "captura", "b", step=4)],
      steps=[dict(upto=l3(2), caption="Quadrante definido: ERL nos extremos."), dict(upto=l3(4) + 1, caption="O retalho compra no suporte interno."),
             dict(upto=l3(6) + 1, caption="Segundo toque no suporte: mais compras, stops logo abaixo → piscina de liquidez (IRL)."),
             dict(upto=wp(LS + [3], 8), caption="O preço desce abaixo do suporte e executa esses stops: <b>captura de IRL</b>. Se houver confirmação (aula 5), o alvo passa a ser a ERL.")])),
  compare=[dict(title="ERL vs. IRL", left=dict(label="ERL — externa", verdict="neu", d=D(LP, LS, [hl(80, "liquidity", "ERL"), hl(20, "liquidity", "ERL")])),
      right=dict(label="IRL — interna", verdict="neu", d=D(LP, LS, [hl(66, "liquidity", "IRL", l3(3) - 1), hl(50, "liquidity", "IRL", l3(4) - 1)])),
      note="A ERL serve sobretudo como alvo; a IRL é a principal liquidez de indução (V2, 03:37).")],
  errors=[dict(title="Marcar liquidez em todos os pavios", text="Com linhas em todo o lado deixa de haver decisão. Marca só os extremos do quadrante e os swings internos relevantes.",
      d=D(LP, LS, [hl(y, "invalid", "", i) for i, y in [(2, 50), (4, 61), (8, 57), (10, 63), (13, 58), (16, 60), (19, 55)]] + [cross(12, 70, "excesso de linhas")])),
    dict(title="Confundir a ERL do quadrante anterior", text="Depois de um novo BOS, o quadrante muda. A ERL é sempre do quadrante actual.",
      d=D([20, 60, 45, 82, 64], [5, 4, 5, 4], [hl(60, "invalid", "ERL antiga", 4), hl(82, "liquidity", "ERL actual", 13), hl(45, "liquidity", "ERL actual", 8)]))],
  checklist=["Defini o quadrante actual (BOS + perna).", "Marquei a ERL nos dois extremos do quadrante.", "Marquei só os swings internos relevantes como IRL.",
             "Sei qual liquidez está mais próxima do preço actual.", "Não tirei conclusões de direcção só pela posição da liquidez."]
)
LESSONS.append(L3)

# ================================================================== L4
SS = [5, 4, 3, 3, 2, 5]; SP = [30, 62, 46, 60, 50, 58, 34]; s4 = lambda k: wp(SS, k)
L4 = dict(id="L4", n=4, title="Captura de liquidez e indução", short="Pavio além do nível e fecho de volta", level="Intermédio", minutes=25,
  tags=["captura", "liquidity sweep", "indução", "inducement", "stop hunt", "falso rompimento", "confirmação"],
  sources=[dict(v="V1", url=V1, t="03:54", note="liquidez de reversão"), dict(v="V2", url=V2, t="03:37", note="indução e liquidity pool"), dict(v="V2", url=V2, t="09:34", note="falsa quebra")],
  intro="""<p>Uma <b>captura de liquidez</b> acontece quando o preço ultrapassa um nível onde há ordens acumuladas, executa-as e regressa. O autor descreve-a como o \"institucional\" a limpar ordens antes do movimento real (V1, 04:43); os movimentos que atraem o retalho para essas posições chamam-se <b>indução</b> (V2, 04:14).</p>
<p>A regra mais importante desta aula: <b>captura não é sinal de entrada</b>. Depois de uma captura, o mercado pode inverter ou simplesmente continuar até ao próximo nível. É a quebra da estrutura interna (aula 5) que a confirma.</p>""",
  detail=[("O que é", "Uma vela cujo pavio ultrapassa um nível de liquidez (IRL ou ERL) e que fecha de volta do lado de dentro."),
    ("Como funciona", "Os stops acima de um topo são ordens de compra; ao serem executados dão liquidez a quem quer vender em quantidade. Por isso uma captura relevante aumenta a probabilidade de reversão (V1, 04:11)."),
    ("Como se forma", "Nível com liquidez → aproximação → vela que ultrapassa o nível → fecho de volta dentro. O autor admite capturas com o corpo da vela, desde que haja mudança de estrutura a seguir (V1, 04:58)."),
    ("Como identificar", "No ForexLab: pavio além do nível <b>e</b> fecho de volta. Se a vela fechar além do nível, trata-se como rompimento (BOS), não como captura."),
    ("Quando se aplica", "Em níveis relevantes: extremos do quadrante, swings internos, máximas/mínimas de sessão (ex.: sessão asiática, V1, 05:13)."),
    ("Quando não se aplica", "Quando, depois da captura, não há quebra da estrutura interna: pode ser só continuação para o nível seguinte (V2, 10:15). Também não em níveis irrelevantes no meio do ruído."),
    ("Relação com outros conceitos", "A captura é o primeiro elemento do modelo de entrada; o MSS (aula 5) confirma-a e deixa o POI (aula 6)."),
    ("Limitações", "Com dados OHLC não se vê a ordem dos acontecimentos dentro da vela. A interpretação \"institucional\" é uma explicação do autor, não um facto observável.")],
  illus=[dict(title="Captura de liquidez acima de um topo interno", caption="O pavio ultrapassa o topo e a vela fecha de volta: os stops dos vendedores foram executados.",
    d=D(SP, SS, [hl(62, "liquidity", "liquidez (stops)", s4(1), s4(3) + 1), mark(s4(3), "sweep", "captura"), arrow(s4(3) + 1, 58, s4(5) + 3, 38, "bear", "reacção")],
        over={s4(3): dict(h=65, c=57.5)}, hl=[s4(3)]))],
  steps=dict(title="Da indução à captura", d=D(SP, SS, [hl(62, "liquidity", "topo", s4(1), step=1), mark(s4(2), "bear", "vendas do retalho", step=2), mark(s4(3), "sweep", "captura", step=3), hl(50, "structure", "estrutura interna", s4(4) - 1, step=4)],
      over={s4(3): dict(h=65, c=57.5)},
      steps=[dict(upto=s4(1) + 1, caption="Forma-se um topo: acima dele acumulam-se stops."), dict(upto=s4(2) + 1, caption="Indução: o recuo convence o retalho a vender com stop acima do topo."),
             dict(upto=s4(3), caption="O pavio ultrapassa o topo e executa os stops — <b>captura</b>. A vela fecha de volta."),
             dict(upto=s4(4) + 2, caption="Ainda <b>não</b> há confirmação: é preciso que o preço quebre a estrutura interna em sentido contrário (aula 5).")])),
  compare=[dict(title="Captura vs. rompimento", left=dict(label="Captura — fecho de volta", verdict="ok", d=D([30, 62, 46, 58, 36], [5, 4, 3, 5], [hl(62, "liquidity", "nível", 4), mark(11, "sweep", "captura")], over={11: dict(h=66, c=56)})),
      right=dict(label="Rompimento — fecho além", verdict="bad", d=D([30, 62, 46, 70, 64], [5, 4, 4, 4], [hl(62, "liquidity", "nível", 4), mark(wp([5, 4, 4, 4], 3) - 1, "structure", "BOS")])),
      note="Fecho além do nível = BOS (aula 1). A mesma vela não pode ser as duas coisas."),
    dict(title="Captura confirmada vs. não confirmada", left=dict(label="Com quebra da estrutura interna", verdict="ok", d=D([30, 62, 50, 58, 52, 64, 36], [5, 3, 2, 2, 2, 6], [hl(52, "structure", "interna", 11), mark(wp([5, 3, 2, 2, 2, 6], 5), "sweep", "captura"), mark(wp([5, 3, 2, 2, 2, 6], 5) + 4, "structure", "MSS", "b")], seed=21)),
      right=dict(label="Sem quebra — continua", verdict="bad", d=D([30, 62, 50, 58, 52, 64, 56, 76], [5, 3, 2, 2, 2, 3, 4], [mark(wp([5, 3, 2, 2, 2, 3, 4], 5), "sweep", "captura?"), cross(wp([5, 3, 2, 2, 2, 3, 4], 6) + 2, 72, "venda stopada")], seed=21)),
      note="Captura de liquidez nem sempre é reversão (V2, 05:18).")],
  errors=[dict(title="Vender assim que o pavio aparece", text="Sem confirmação, a \"captura\" pode ser só o início do rompimento.",
      d=D([30, 62, 50, 66, 60, 80], [5, 3, 3, 3, 4], [hl(62, "liquidity", "nível", 4), mark(wp([5, 3, 3, 3, 4], 3), "entry", "venda"), cross(wp([5, 3, 3, 3, 4], 4) + 1, 76, "stop")])),
    dict(title="Ver captura em qualquer nível", text="Só interessa liquidez relevante (extremos, swings, sessões). Pavios aleatórios no meio do quadrante raramente têm significado.",
      d=D(LP, LS, [mark(3, "invalid", "?"), mark(9, "invalid", "?", "b"), cross(9, 44, "irrelevante")]))],
  checklist=["O nível capturado é liquidez relevante (ERL, IRL, sessão).", "O pavio ultrapassa o nível e a vela fecha de volta.", "A captura ocorre na zona certa do quadrante (premium para vendas, discount para compras).",
             "Ainda NÃO entrei: aguardo a quebra da estrutura interna.", "Se o preço fizer novo extremo além da captura antes da confirmação, descarto o cenário."]
)
LESSONS.append(L4)

# ================================================================== L5
MS = [6, 2, 2, 2, 2, 3, 3, 3]; MP = [80, 50, 58, 44, 52, 36, 40, 30, 60]; m5 = lambda k: wp(MS, k)
L5 = dict(id="L5", n=5, title="Estrutura interna: CHoCH e MSS", short="O primeiro sinal de mudança", level="Intermédio", minutes=30,
  tags=["CHoCH", "change of character", "MSS", "market structure shift", "estrutura interna", "estrutura externa", "fractalidade", "reversão"],
  sources=[dict(v="V1", url=V1, t="05:20", note="estrutura interna e mudança de carácter"), dict(v="V1", url=V1, t="12:51", note="MSS em região premium"), dict(v="V2", url=V2, t="08:24", note="MSS vs CHoCH")],
  intro="""<p>Por causa da fractalidade do mercado, cada perna do timeframe maior contém várias impulsões e correcções num timeframe menor: a <b>estrutura interna</b> (V1, 05:57). Perto de uma reversão, a estrutura interna muda <b>antes</b> da externa (V1, 06:13). Esperar pela mudança da estrutura externa significa entrar muito tarde.</p>
<p>O autor usa dois nomes para esta mudança, nem sempre da mesma forma. Esta aula explica a diferença e fixa a definição usada no ForexLab.</p>""",
  detail=[("O que é", "A quebra, em sentido contrário, do último swing interno que estava a ser respeitado. No V2 o autor chama-lhe <b>MSS</b> (<i>Market Structure Shift</i>) e reserva <b>CHoCH</b> (<i>Change of Character</i>) para a quebra do ponto protegido do quadrante (V2, 08:24–08:40)."),
    ("Como funciona", "Depois de capturar liquidez, se o preço fechar além do swing interno oposto, os participantes que defendiam a direcção anterior perderam o controlo — \"quem está no controlo?\" (V1, 08:12)."),
    ("Como se forma", "Perna de baixa → em zona de desconto, captura de uma mínima → impulsão de alta que fecha acima do último topo interno (LH) → MSS. Se continuar até quebrar o topo protegido do quadrante → CHoCH externo."),
    ("Como identificar", "No ForexLab: swings internos = fractais de 2 velas; MSS = primeiro fecho além do swing interno oposto mais recente anterior à captura, antes de o preço fazer novo extremo."),
    ("Quando se aplica", "Depois de uma captura de liquidez relevante e na zona certa do quadrante (discount para compras, premium para vendas)."),
    ("Quando não se aplica", "Quebras internas a meio do quadrante, sem captura prévia, são ruído. Se o preço fizer novo extremo antes do MSS, o cenário fica invalidado."),
    ("Relação com outros conceitos", "O MSS confirma a captura (aula 4) e o deslocamento que o produz deixa os POI (aula 6) onde se procura a entrada (aula 7)."),
    ("Limitações", "A terminologia varia entre autores e até entre vídeos do mesmo autor. O que importa é a regra: <b>captura + quebra da estrutura interna oposta</b>.")],
  illus=[dict(title="Estrutura externa vs. interna: o MSS acontece primeiro", caption="A perna de baixa (externa) contém LH/LL internos. A quebra do último LH interno é o MSS.",
    d=D(MP, MS, [hl(52, "structure", "último LH interno", m5(4), m5(7) + 2, "Swing interno que estava a ser respeitado."), mark(m5(7), "sweep", "captura", "b"),
                 mark(m5(7) + 2, "structure", "MSS"), hl(80, "protected", "topo protegido (externo)", 0, None, "A quebra deste topo seria o CHoCH externo — muito mais tarde."),
                 mark(m5(2), "structure", "LH"), mark(m5(4), "structure", "LH"), zone(50, 30, "discount", "desconto")]))],
  steps=dict(title="Da captura ao MSS", d=D(MP, MS, [mark(m5(4), "structure", "LH interno", step=1), mark(m5(7), "sweep", "captura", "b", step=2), hl(52, "structure", "nível do MSS", m5(4), step=3), mark(m5(7) + 2, "structure", "MSS", step=3), hl(30, "invalid", "invalidação", m5(7), step=4)],
      steps=[dict(upto=m5(4) + 1, caption="Perna de baixa: LH internos a ser respeitados."), dict(upto=m5(7), caption="Em zona de desconto o preço captura a mínima."),
             dict(upto=m5(7) + 2, caption="Impulsão fecha acima do último LH interno: <b>MSS</b> de alta."),
             dict(upto=m5(8), caption="Enquanto o preço não perder a mínima da captura, o cenário de compra mantém-se. Fecho abaixo dela = invalidação.")])),
  compare=[dict(title="MSS (interno) vs. CHoCH (externo)", left=dict(label="MSS — quebra interna", verdict="neu", d=D(MP, MS, [hl(52, "structure", "MSS", m5(4), m5(7) + 2), mark(m5(7), "sweep", "captura", "b")])),
      right=dict(label="CHoCH — quebra do protegido", verdict="neu", d=D(MP[:-1] + [62, 54, 86], MS[:-1] + [3, 2, 4], [hl(80, "structure", "CHoCH", 0, None), mark(m5(7), "sweep", "captura", "b")])),
      note="No ForexLab: MSS = quebra da estrutura interna após captura; CHoCH = quebra do ponto protegido do quadrante. No V1 o autor também chama CHoCH à primeira inversão interna (V1, 08:51); mantém-se a regra, muda o nome."),
    dict(title="MSS em boa vs. má localização", left=dict(label="Em desconto, após captura", verdict="ok", d=D(MP, MS, [zone(50, 30, "discount", "desconto"), mark(m5(7) + 2, "structure", "MSS")])),
      right=dict(label="A meio do quadrante, sem captura", verdict="bad", d=D([80, 50, 60, 54, 66, 58, 64], [6, 3, 2, 3, 2, 3], [hl(65, "eq", "50%"), mark(14, "structure", "\"MSS\""), cross(16, 70, "sem contexto")], seed=17)),
      note="O mesmo padrão tem valor diferente consoante o contexto (V1, 07:00).")],
  errors=[dict(title="Aceitar o MSS depois de novo extremo", text="Se o preço fizer uma nova mínima abaixo da captura antes de quebrar a estrutura interna, a captura falhou.",
      d=D([80, 50, 58, 40, 46, 30, 26, 52], [6, 2, 3, 2, 3, 2, 5], [mark(wp([6, 2, 3, 2, 3, 2, 5], 5), "sweep", "captura", "b"), mark(wp([6, 2, 3, 2, 3, 2, 5], 6), "invalid", "novo extremo", "b"), cross(wp([6, 2, 3, 2, 3, 2, 5], 6), 22, "inválido")])),
    dict(title="Esperar o CHoCH externo para entrar", text="A reversão já percorreu metade do caminho quando o topo protegido é quebrado (V1, 06:21).",
      d=D(MP[:-1] + [62, 54, 86], MS[:-1] + [3, 2, 4], [mark(m5(7) + 2, "bull", "entrada (MSS)"), mark(wp(MS[:-1] + [3, 2, 4], 9) - 1, "entry", "entrada tardia"), arrow(m5(7) + 2, 40, wp(MS[:-1] + [3, 2, 4], 9) - 1, 82, "muted", "movimento perdido")]))],
  checklist=["Houve captura de liquidez relevante antes do sinal.", "Identifiquei o último swing interno oposto à captura.", "Uma vela FECHOU além desse swing (MSS).",
             "O preço não fez novo extremo além da captura antes do MSS.", "O MSS está na zona certa do quadrante (discount para compras, premium para vendas)."]
)
LESSONS.append(L5)

# ================================================================== L6
PS = [4, 3, 2, 1, 1, 1, 3, 3]; PP = [70, 52, 58, 46, 52, 60, 66, 58, 74]; p6 = lambda k: wp(PS, k)
L6 = dict(id="L6", n=6, title="Pontos de interesse: Order Block e FVG", short="Onde entrar depois do MSS", level="Intermédio", minutes=25,
  tags=["POI", "ponto de interesse", "order block", "fair value gap", "FVG", "imbalance", "ineficiência", "demand", "supply", "mitigação"],
  sources=[dict(v="V2", url=V2, t="07:09", note="POI: order block ou FVG"), dict(v="V1", url=V1, t="09:19", note="order block não mitigado = demanda"), dict(v="V2", url=V2, t="18:11", note="vela contrária antes da queda")],
  intro="""<p>Depois do MSS, o autor não entra a mercado: procura um <b>ponto de interesse (POI)</b> para onde o preço possa regressar (V2, 07:01). Os dois POI usados nos vídeos são o <b>Order Block</b> e o <b>Fair Value Gap (FVG)</b>, a \"lacuna de valor justo\".</p>
<p>Ambos nascem do <b>deslocamento</b> — o movimento forte que produziu o MSS — e marcam zonas onde o preço se moveu de forma ineficiente.</p>""",
  detail=[("O que é", "<b>FVG</b>: lacuna num movimento de três velas em que a máxima da vela 1 fica abaixo da mínima da vela 3 (alta), ou o inverso (baixa). <b>Order Block</b>: última vela de sentido contrário antes do deslocamento (V2, 18:11)."),
    ("Como funciona", "Na leitura do autor, estas zonas concentram ordens que originaram o movimento; um order block <b>não mitigado</b> (ainda não revisitado) é uma região de procura/oferta (V1, 09:19)."),
    ("Como se forma", "Captura → vela(s) de deslocamento → MSS. A vela contrária imediatamente antes do deslocamento é o OB; a lacuna dentro do deslocamento é o FVG."),
    ("Como identificar", "FVG: compara máxima da vela 1 com mínima da vela 3. OB: percorre para trás a partir do extremo da captura até encontrar a última vela de cor oposta ao deslocamento."),
    ("Quando se aplica", "Apenas depois de captura + MSS, na zona certa do quadrante. O POI dá a entrada; o stop fica além do extremo da captura."),
    ("Quando não se aplica", "Um FVG ou OB isolado, sem captura e MSS, não é sinal. Zonas já mitigadas perdem relevância segundo o autor."),
    ("Relação com outros conceitos", "O POI liga a confirmação (aula 5) à execução (aula 7): entrada no limite mais próximo do POI, stop além do extremo, alvo no 50% ou na ERL."),
    ("Limitações", "Em gráficos muito voláteis surgem muitos FVG pequenos; nem todos são relevantes. O autor deixa a escolha da execução ao \"gatilho\" (V1, 13:08) — há subjectividade.")],
  illus=[dict(title="FVG e Order Block num deslocamento de alta", caption="A lacuna (tracejado ciano) e a última vela de baixa antes do deslocamento (violeta).",
    d=D(PP, PS, [zone(52, 47, "ob", "Order Block", p6(3) - 1, p6(8), "Última vela de baixa antes da impulsão que gerou o MSS."),
                 zone(56.5, 53.5, "fvg", "FVG", p6(4) - 1, p6(8), "Lacuna entre a máxima da vela 1 e a mínima da vela 3."),
                 mark(p6(3), "sweep", "captura", "b"), hl(58, "structure", "MSS", p6(2) - 1, p6(5))],
        over={p6(3) - 1: dict(o=51.5, c=47.5, h=52, l=47), p6(3): dict(o=47.5, h=48, l=45.6, c=47.8), p6(4): dict(o=47.8, l=47.5, h=53, c=52.8), p6(5): dict(o=52.8, l=52.5, h=59.5, c=59.2), p6(5) + 1: dict(o=59.2, l=56.5, h=62, c=61.6)},
        hl=[p6(4), p6(5), p6(5) + 1]))],
  steps=dict(title="Do deslocamento ao regresso ao POI", d=D(PP, PS, [mark(p6(3), "sweep", "captura", "b", step=1), zone(56.5, 53.5, "fvg", "FVG", p6(4) - 1, step=2), zone(52, 47, "ob", "OB", p6(3) - 1, step=3), mark(p6(7), "entry", "regresso ao POI", "b", step=4)],
      over={p6(3) - 1: dict(o=51.5, c=47.5, h=52, l=47), p6(3): dict(o=47.5, h=48, l=45.6, c=47.8), p6(4): dict(o=47.8, l=47.5, h=53, c=52.8), p6(5): dict(o=52.8, l=52.5, h=59.5, c=59.2), p6(5) + 1: dict(o=59.2, l=56.5, h=62, c=61.6)},
      steps=[dict(upto=p6(3), caption="Captura da mínima."), dict(upto=p6(5) + 1, caption="Deslocamento forte: a vela 1 e a vela 3 deixam uma lacuna — <b>FVG</b>."),
             dict(upto=p6(6), caption="A última vela de baixa antes do deslocamento é o <b>Order Block</b>."), dict(upto=p6(8), caption="O preço regressa ao FVG: é aí que o modelo procura a entrada (aula 7).")])),
  compare=[dict(title="FVG real vs. sombras sobrepostas", left=dict(label="FVG — lacuna real", verdict="ok", d=D([40, 42, 50, 58, 60], [2, 1, 1, 2], [zone(52.5, 46, "fvg", "FVG", 2, 7)], over={2: dict(h=46, l=40, o=41, c=45.5), 3: dict(o=45.5, l=45, h=56, c=55.5), 4: dict(o=55.5, l=52.5, h=59, c=58.5)})),
      right=dict(label="Sem lacuna — não é FVG", verdict="bad", d=D([40, 42, 50, 58, 60], [2, 1, 1, 2], [cross(3, 62, "sobreposição")], over={2: dict(h=50, l=40, o=41, c=45.5), 3: dict(o=45.5, l=45, h=56, c=55.5), 4: dict(o=55.5, l=48, h=59, c=58.5)})),
      note="Se a mínima da vela 3 tocar a máxima da vela 1, não há lacuna.")],
  errors=[dict(title="Order Block longe do deslocamento", text="O OB é a ÚLTIMA vela contrária antes do movimento, não uma vela qualquer mais atrás.",
      d=D(PP, PS, [zone(66, 60, "invalid", "OB errado", 0, 12), cross(2, 64, "muito atrás"), zone(52, 47, "ob", "OB correcto", p6(3) - 1, p6(8))],
          over={p6(3) - 1: dict(o=51.5, c=47.5, h=52, l=47), p6(3): dict(o=47.5, h=48, l=45.6, c=47.8)})),
    dict(title="Zona demasiado larga", text="Um rectângulo que cobre toda a perna não é um POI: o stop fica enorme e a relação risco/retorno degrada-se.",
      d=D(PP, PS, [zone(66, 45, "invalid", "zona larga", 2, 18), cross(10, 64, "sem precisão")]))],
  checklist=["Houve captura e MSS antes de procurar o POI.", "Identifiquei o FVG (lacuna entre vela 1 e vela 3) no deslocamento.", "Identifiquei o Order Block (última vela contrária antes do deslocamento).",
             "O POI ainda não foi mitigado.", "O POI está do lado certo do 50% (discount para compras, premium para vendas)."]
)
LESSONS.append(L6)

# ================================================================== L7
ES = [6, 5, 3, 2, 2, 3, 3, 2, 6]; EP = [82, 24, 40, 30, 37, 22, 34, 28, 30, 56]; e7 = lambda k: wp(ES, k)
L7 = dict(id="L7", n=7, title="Modelo de entrada: do H1 ao M15", short="Contexto → localização → captura → MSS → POI → gestão", level="Avançado", minutes=35,
  tags=["modelo de entrada", "multi-timeframe", "H1", "M5", "M15", "stop loss", "take profit", "50%", "risco", "R", "execução"],
  sources=[dict(v="V1", url=V1, t="07:45", note="exemplo de compra H1→M5"), dict(v="V1", url=V1, t="12:01", note="exemplo de venda H1→M5"), dict(v="V2", url=V2, t="13:43", note="exemplos reais")],
  intro="""<p>Esta aula junta tudo num procedimento. No timeframe maior (H1 nos vídeos) define-se o <b>contexto</b>: BOS, quadrante e localização. Quando o preço está na zona certa, desce-se para um timeframe menor (M5 nos vídeos; <b>M15 no ForexLab</b>, por limitação dos dados) para esperar <b>captura + MSS</b>, marcar o <b>POI</b> e planear a operação.</p>
<p>O autor coloca o <b>stop além do extremo do movimento</b> (o ponto protegido) e o <b>alvo mínimo no 50%</b> da perna maior em reversões (V1, 09:44–10:18), ou na <b>ERL</b> em continuações (V2, 07:33).</p>""",
  detail=[("O que é", "Uma sequência de verificações: contexto (H1) → localização (premium/discount) → captura de liquidez (TF menor) → MSS → POI → entrada, stop e alvo."),
    ("Como funciona", "Cada passo filtra o anterior. A ordem importa: sem localização, uma captura com MSS pode ser só um recuo dentro da tendência."),
    ("Como se forma", "1) BOS no H1 define o quadrante. 2) Preço chega a discount/premium. 3) No TF menor: captura. 4) MSS. 5) POI (FVG/OB). 6) Entrada no limite proximal do POI; stop além do extremo da captura; alvo 50% (reversão) ou ERL (continuação)."),
    ("Como identificar", "Usa a checklist abaixo. No ForexLab a referência exige ainda relação risco/retorno ≥ 1,5R até ao alvo."),
    ("Execução directa ou com confirmação", "O autor admite executar directamente no POI ou esperar nova confirmação da estrutura interna no próprio POI (V1, 10:38). A segunda opção perde algumas entradas mas filtra outras."),
    ("Gestão", "Alvo mínimo no 50% \"para sair safe\"; tentar os 100% pode transformar um ganho em break-even (V1, 11:45). Stop nos pontos protegidos é o preferido do autor (V2, 16:28)."),
    ("Quando não se aplica", "Sem quadrante claro no H1; com o preço do lado errado do 50%; sem MSS; ou quando o alvo dá menos de 1,5R."),
    ("Limitações", "<b>Teste mecânico do ForexLab:</b> aplicando estas regras de forma automática a 2 202 cenários (7 instrumentos, M15–H4, 2012–2022), o alvo foi atingido em <b>29,8%</b> dos casos que terminaram (alvo ou stop). Com uma relação mediana de 2,18R, o resultado médio foi de <b>≈ −0,02R por operação</b>, praticamente nulo antes de custos de negociação. Uma versão mecânica não reproduz o discernimento do autor, mas mostra que o modelo <b>não é garantia</b> e que a gestão de risco é indispensável.")],
  illus=[dict(title="O modelo completo (esquema)", caption="Contexto H1 à esquerda; execução no TF menor à direita (mesmo esquema, escala diferente).",
    d=D(EP, ES, [hl(53, "eq", "50% do H1"), zone(53, 22, "discount", "discount (H1)", 0, None), hl(28, "liquidity", "mínima interna", e7(3), e7(5) + 1), mark(e7(5), "sweep", "captura", "b"),
                 hl(37, "structure", "MSS", e7(4), e7(6)), zone(31, 28.5, "fvg", "POI", e7(6) - 2, None), hl(29.5, "entry", "entrada", e7(7)), hl(21, "sl", "stop", e7(7)), hl(53, "tp", "alvo 50%", e7(7)),
                 mark(e7(9), "tp", "alvo atingido")], h=320))],
  steps=dict(title="Executar o modelo passo a passo", d=D(EP, ES, [
      hl(53, "eq", "50% H1", step=1), zone(53, 22, "discount", "discount", step=1), mark(e7(5), "sweep", "captura", "b", step=2), hl(37, "structure", "MSS", e7(4), e7(6), step=3),
      zone(31, 28.5, "fvg", "POI", e7(6) - 2, step=4), hl(29.5, "entry", "entrada", e7(7), step=5), hl(21, "sl", "stop", e7(7), step=5), hl(53, "tp", "alvo", e7(7), step=5)], h=320,
      steps=[dict(upto=e7(1), caption="H1: perna de baixa forte com BOS — quadrante definido."), dict(upto=e7(4), caption="O preço está abaixo de 50%: zona de <b>desconto</b>. Só procuramos compras."),
             dict(upto=e7(5), caption="TF menor: captura da mínima interna."), dict(upto=e7(6), caption="Fecho acima do último topo interno: <b>MSS</b> de alta."),
             dict(upto=e7(6) + 1, caption="O deslocamento deixou um FVG: é o <b>POI</b>."), dict(upto=e7(8), caption="Entrada no limite superior do POI; stop abaixo do extremo da captura; alvo no 50% do H1."),
             dict(upto=e7(9), caption="Resultado esquemático. Nos dados reais, muitas vezes o stop é atingido — vê os exemplos e o teste mecânico.")])),
  compare=[dict(title="Alvo no 50% vs. alvo nos 100%", left=dict(label="Saída no 50%", verdict="ok", d=D([80, 24, 32, 26, 56, 44], [6, 3, 2, 6, 4], [hl(52, "tp", "50%"), mark(wp([6, 3, 2, 6, 4], 4), "tp", "alvo")])),
      right=dict(label="Ganância pelos 100%", verdict="bad", d=D([80, 24, 32, 26, 56, 28], [6, 3, 2, 6, 6], [hl(80, "tp", "100%"), hl(28, "sl", "break-even", 12), cross(wp([6, 3, 2, 6, 6], 5), 30, "devolveu tudo")])),
      note="V1, 11:45: \"melhor 5R na mão\"."),
    dict(title="Cenário favorável vs. desfavorável", left=dict(label="Compra em discount, ≥1,5R", verdict="ok", d=D(EP, ES, [hl(53, "eq", "50%"), mark(e7(7), "entry", "entrada", "b")])),
      right=dict(label="Compra em premium, < 1,5R", verdict="bad", d=D([82, 24, 70, 58, 64, 56, 66, 60, 62, 70], ES, [hl(53, "eq", "50%"), mark(e7(7), "entry", "entrada"), cross(e7(8), 75, "não operar")])),
      note="O mesmo gatilho (captura + MSS) pode ser válido ou não consoante a localização.")],
  errors=[dict(title="Stop dentro da zona", text="Apertar o stop dentro do POI aumenta o R mas é facilmente atingido por ruído normal; o autor prefere os pontos protegidos (V2, 16:28).",
      d=D(EP, ES, [zone(31, 28.5, "fvg", "POI", e7(6) - 2), hl(28.9, "invalid", "stop apertado", e7(7)), hl(21, "sl", "stop correcto", e7(7)), cross(e7(7) + 1, 27, "stopado")])),
    dict(title="Entrar antes do MSS", text="Comprar na captura, sem quebra interna, é antecipar o sinal; muitas capturas não se confirmam.",
      d=D([82, 24, 40, 30, 37, 22, 26, 18, 12], [6, 5, 3, 2, 2, 2, 3, 3], [mark(e7(5), "entry", "compra", "b"), cross(wp([6, 5, 3, 2, 2, 2, 3, 3], 8), 14, "stop")]))],
  checklist=["H1: BOS e quadrante definidos.", "Preço do lado certo do 50% (discount para compras, premium para vendas).", "TF menor: captura de liquidez relevante.",
             "MSS confirmado (fecho além do swing interno oposto).", "POI (FVG ou OB) marcado; entrada no limite proximal.", "Stop além do extremo da captura.",
             "Alvo: 50% (reversão) ou ERL (continuação), com pelo menos 1,5R.", "Sei o que invalida a operação antes de entrar."]
)
LESSONS.append(L7)

# ================================================================== L8
def scen(path, seg, ann, seed=5): return D(path, seg, ann, seed=seed)
S1 = scen([30, 70, 50, 56, 44, 60, 52, 74], [5, 3, 2, 2, 3, 2, 4], [hl(70, "liquidity", "ERL", 4), hl(48, "liquidity", "IRL", 8), mark(wp([5, 3, 2, 2, 3, 2, 4], 4), "sweep", "captura IRL", "b"), mark(wp([5, 3, 2, 2, 3, 2, 4], 5), "structure", "BOS/MSS"), arrow(15, 55, 22, 72, "bull", "→ ERL")])
S2 = scen([30, 70, 52, 64, 56, 66, 40], [5, 3, 2, 2, 2, 6], [hl(64, "liquidity", "IRL", 10), mark(wp([5, 3, 2, 2, 2, 6], 5), "sweep", "captura IRL"), hl(56, "structure", "MSS", 12, 18), arrow(16, 58, 19, 34, "bear", "→ ERL baixa")], seed=9)
S3 = scen([30, 66, 50, 70, 52], [5, 3, 4, 6], [hl(66, "liquidity", "ERL", 4), mark(wp([5, 3, 4, 6], 3), "sweep", "captura ERL"), arrow(13, 64, 18, 52, "bear", "→ IRL")], seed=13)
S4 = scen([70, 40, 56, 46, 52, 36, 66], [5, 3, 2, 2, 3, 6], [hl(40, "liquidity", "ERL", 4), mark(wp([5, 3, 2, 2, 3, 6], 5), "sweep", "captura ERL", "b"), arrow(16, 44, 21, 64, "bull", "→ IRL / ERL")], seed=15)
L8 = dict(id="L8", n=8, title="Os quatro cenários de captura: IRL ↔ ERL", short="Qual liquidez o mercado vai buscar a seguir", level="Avançado", minutes=30,
  tags=["cenários", "IRL", "ERL", "continuação", "reversão", "correcção", "captura", "MSS", "alvo"],
  sources=[dict(v="V2", url=V2, t="05:39", note="cenários práticos de captura"), dict(v="V2", url=V2, t="13:41", note="exemplos reais")],
  intro="""<p>Com o quadrante, a liquidez e a estrutura interna, o autor organiza as situações em <b>quatro cenários</b> (V2, 05:39–13:38). Todos seguem a mesma lógica: <b>a liquidez capturada indica a intenção, a quebra da estrutura interna confirma-a, e o alvo é a liquidez seguinte do lado oposto</b>.</p>""",
  detail=[("Cenário 1 — IRL → ERL (continuação)", "Num quadrante de alta, o preço captura a IRL abaixo (fundos internos) e quebra a estrutura para cima. Procura-se compra no POI com alvo na ERL superior (V2, 06:18)."),
    ("Cenário 2 — IRL → ERL (reversão)", "O preço captura a IRL acima (topos internos) e faz MSS para baixo: \"se captura a liquidez de quem está vendido é porque quer vender\". Venda no POI com alvo nas mínimas (V2, 07:45)."),
    ("Cenário 3 — ERL → IRL (correcção)", "O preço captura a ERL (pode ser uma falsa quebra) e faz MSS: venda em direcção à IRL que ficou pendente. Sem quebra interna, é só continuação (V2, 09:34–11:35)."),
    ("Cenário 4 — continuação após captura de ERL", "O preço perde o extremo inferior do quadrante, captura essa ERL e inverte com MSS: compra em direcção à IRL e depois à ERL superior (V2, 12:00)."),
    ("Regra comum", "Nenhum cenário se opera só com a captura. É sempre preciso MSS, e no ForexLab também localização correcta e ≥1,5R."),
    ("Quando não operar", "Captura sem MSS; MSS do lado errado do 50%; alvo demasiado próximo; ou preço a fazer novo extremo depois da captura."),
    ("Relação com outros conceitos", "É a síntese das aulas 2–7: quadrante, liquidez, captura, MSS, POI e gestão."),
    ("Limitações", "Classificar o cenário exige escolher o quadrante certo; com quadrantes diferentes, a mesma captura pode ser IRL para uns e ERL para outros.")],
  illus=[dict(title="Cenário 1 — IRL → ERL (continuação)", caption="Captura de fundos internos e quebra para cima: alvo na ERL superior.", d=S1),
    dict(title="Cenário 2 — IRL → ERL (reversão)", caption="Captura de topos internos e MSS para baixo: alvo nas mínimas.", d=S2),
    dict(title="Cenário 3 — ERL → IRL (correcção)", caption="Captura da ERL e MSS: alvo na IRL pendente.", d=S3),
    dict(title="Cenário 4 — captura da ERL inferior e continuação", caption="Perde o fundo do quadrante, captura e inverte.", d=S4)],
  steps=dict(title="Cenário 3 em detalhe", d=D([30, 66, 50, 58, 52, 70, 60, 64, 46], [5, 3, 2, 2, 3, 3, 2, 5], [
      hl(66, "liquidity", "ERL", 4, step=1), hl(52, "liquidity", "IRL pendente", 12, step=1), mark(wp([5, 3, 2, 2, 3, 3, 2, 5], 5), "sweep", "captura ERL", step=2),
      hl(60, "structure", "MSS", wp([5, 3, 2, 2, 3, 3, 2, 5], 6), step=3), mark(wp([5, 3, 2, 2, 3, 3, 2, 5], 8), "tp", "IRL atingida", "b", step=4)], seed=19,
      steps=[dict(upto=12, caption="Quadrante com ERL no topo e IRL interna pendente abaixo."), dict(upto=wp([5, 3, 2, 2, 3, 3, 2, 5], 5), caption="O preço ultrapassa a ERL: captura (ou falsa quebra)."),
             dict(upto=wp([5, 3, 2, 2, 3, 3, 2, 5], 6) + 1, caption="Fecho abaixo da estrutura interna: MSS. Agora sim, procura-se venda."),
             dict(upto=wp([5, 3, 2, 2, 3, 3, 2, 5], 8), caption="O preço vai buscar a IRL pendente.")])),
  compare=[dict(title="Captura de ERL com MSS vs. sem MSS", left=dict(label="Com MSS — correcção", verdict="ok", d=S3),
      right=dict(label="Sem MSS — continuação", verdict="bad", d=D([30, 66, 50, 70, 64, 84], [5, 3, 4, 2, 5], [hl(66, "liquidity", "ERL", 4), mark(wp([5, 3, 4, 2, 5], 3), "sweep", "\"captura\""), cross(wp([5, 3, 4, 2, 5], 5) - 1, 80, "venda stopada")], seed=13)),
      note="V2, 10:15: sem quebra da estrutura interna não se considera captura, apenas o mercado a seguir para o próximo nível.")],
  errors=[dict(title="Tratar cada captura como reversão", text="Capturas acontecem constantemente. Sem MSS, a probabilidade de continuação é alta.", d=D([30, 50, 42, 60, 52, 72, 64, 84], [3, 2, 3, 2, 3, 2, 3], [mark(wp([3, 2, 3, 2, 3, 2, 3], 3), "entry", "venda"), mark(wp([3, 2, 3, 2, 3, 2, 3], 5), "entry", "venda"), cross(18, 80, "tendência continua")])),
    dict(title="Alvo do lado errado", text="O alvo é a liquidez seguinte NO sentido do MSS, não a do lado da captura.", d=D(S2["path"], S2["seg"], [hl(70, "invalid", "alvo errado"), hl(30, "tp", "alvo correcto")], seed=9))],
  checklist=["Identifiquei o quadrante e as suas ERL/IRL.", "Sei qual liquidez foi capturada (IRL ou ERL, acima ou abaixo).", "Houve MSS no sentido oposto à captura.",
             "O alvo é a próxima liquidez no sentido do MSS.", "Classifiquei o cenário (1–4) — ou concluí que não há operação."]
)
LESSONS.append(L8)


# ================================================================== MÓDULO 2 (V3, V4)
V3 = "https://www.youtube.com/watch?v=Ts91YDaJCdg"; V4 = "https://www.youtube.com/watch?v=BSVGSgPZYUM"
IS = [5, 7, 4, 3, 3, 6, 9]; IP = [45, 22, 80, 62, 71, 60, 27, 92]; i9 = lambda k: wp(IS, k)
IND_ANN = [hl(45, "structure", "BOS ↑", 0, 8, step=1), hl(51, "eq", "50%", step=1), hl(80, "liquidity", "máxima (fraco)", i9(2), step=1),
           zone(65.5, 61, "invalid", "zona interna", i9(3) - 1, None, "Order Block formado a meio do quadrante, acima de 50%, sem nova quebra de estrutura.", step=2),
           zone(28, 21.5, "ob", "zona extrema", i9(1) - 1, None, "Vela contrária antes da impulsão que quebrou a estrutura: o ponto forte, abaixo de 50%.", step=1),
           mark(i9(5), "bull", "compras induzidas", "b", step=3), arrow(i9(5) + 1, 58, i9(6), 30, "bear", "stops capturados", step=4), mark(i9(6), "entry", "entrada", "b", step=4)]
L9 = dict(id="L9", n=9, title="Indução: zona interna vs. zona extrema", short="Porque é que a zona \"bonita\" a meio do movimento dá stop", level="Intermédio", minutes=25,
  tags=["indução", "inducement", "zona extrema", "zona interna", "armadilha", "50%", "demand", "order block", "stop hunt"],
  sources=[dict(v="V4", url=V4, t="0:00", note="transcrição sem minutos: introdução e exemplo XAU/USD")],
  intro="""<p>No V4 o autor explica porque é que tantos traders são stopados num cenário que parece perfeito: depois de um BOS, a correcção deixa uma pequena zona de procura a meio do caminho, o trader compra na retesta e o mercado vai buscar o stop antes de subir. Esse trader foi <b>induzido</b>: tornou-se a liquidez de que o mercado precisava.</p>
<p>A regra que resolve isto já a conheces da aula 2: <b>compras só abaixo de 50%</b>. O V4 acrescenta onde procurar: na <b>zona extrema</b>, o ponto forte de onde partiram as compras que quebraram a estrutura.</p>""",
  detail=[("O que é", "Indução é o movimento que leva o retalho a abrir posições numa zona sem valor estrutural. Os stops dessas posições formam a liquidez que o mercado captura a seguir."),
    ("Como funciona", "Quem compra na zona interna põe o stop logo abaixo dela. Esses stops são ordens de venda: a contraparte de que a instituição precisa para comprar mais abaixo, na zona extrema (V4)."),
    ("Como se forma", "BOS de alta → correcção que pára acima de 50% e deixa um pequeno Order Block → retesta (entram os induzidos) → quebra dessa zona → o preço chega à zona extrema → movimento real."),
    ("Como identificar", "Zona interna: formada dentro do quadrante depois do BOS, do lado caro do 50%, sem nova quebra de estrutura. Zona extrema: última vela contrária antes da impulsão que originou o BOS, do lado barato do 50%."),
    ("Quando se aplica", "Sempre que um quadrante está definido e surgem zonas de interesse dentro dele: o filtro decide qual merece atenção."),
    ("Quando não se aplica", "Se a zona interna gerar ela própria uma nova quebra de estrutura, o quadrante é actualizado e a leitura muda (V4)."),
    ("Relação com outros conceitos", "Usa o quadrante e o 50% (aula 2), a liquidez interna (aula 3) e o Order Block (aula 6). É a peça de localização do modelo macro→micro (aula 11)."),
    ("Limitações", "Nem todas as zonas internas falham: às vezes o preço sobe a partir delas. A regra troca algumas oportunidades perdidas por menos stops; não elimina perdas.")],
  illus=[dict(title="A armadilha: zona interna acima de 50%", caption="Clica nas zonas. A zona interna atrai compradores; os stops deles levam o preço à zona extrema.", d=D(IP, IS, IND_ANN, seed=33, h=320))],
  steps=dict(title="Da indução ao movimento real", d=D(IP, IS, IND_ANN, seed=33, h=320,
      steps=[dict(upto=i9(1), caption="Fundo que vai originar a impulsão."), dict(upto=i9(2), caption="Impulsão quebra a estrutura (BOS). Quadrante: do fundo à máxima; 50% traçado. A vela contrária antes da impulsão é a <b>zona extrema</b>."),
             dict(upto=i9(4), caption="A correcção pára acima de 50% e deixa um pequeno Order Block: a <b>zona interna</b>."),
             dict(upto=i9(5), caption="O preço volta à zona interna: o retalho compra com stop logo abaixo (<b>indução</b>)."),
             dict(upto=i9(6), caption="O preço quebra a zona interna, executa os stops e chega à zona extrema: é aqui que o modelo procura a compra (com confirmação no micro)."),
             dict(upto=i9(7), caption="O movimento real começa a partir da zona extrema.")])),
  compare=[dict(title="Comprar na zona interna vs. na zona extrema", left=dict(label="Zona extrema, abaixo de 50%", verdict="ok", d=D(IP, IS, [hl(51, "eq", "50%"), zone(28, 21.5, "ob", "extrema", i9(1) - 1), mark(i9(6), "entry", "compra", "b")], seed=33)),
      right=dict(label="Zona interna, acima de 50%", verdict="bad", d=D(IP, IS, [hl(51, "eq", "50%"), zone(65.5, 61, "invalid", "interna", i9(3) - 1), mark(i9(5), "entry", "compra", "b"), cross(i9(5) + 3, 55, "stop")], seed=33)),
      note="No exemplo do V4 (XAU/USD), a compra na zona interna foi stopada e a da zona extrema rendeu mais de 20R. Um caso não prova a regra: vê os exemplos reais abaixo, onde há também zonas internas que aguentaram.")],
  errors=[dict(title="Comprar a primeira zona que aparece", text="Depois de um BOS, a primeira correcção quase sempre deixa uma zona interna. Comprar nela sem verificar o 50% é exactamente o comportamento que a indução explora.",
      d=D(IP, IS, [zone(65.5, 61, "invalid", "1.ª zona", i9(3) - 1), mark(i9(5), "entry", "compra", "b"), cross(i9(6) - 3, 40, "stopado")], seed=33)),
    dict(title="Esquecer de actualizar o quadrante", text="Se a zona interna gerar uma nova quebra de estrutura, deixa de ser interna: o quadrante passa a ser o novo, com novo 50%.",
      d=D([45, 22, 80, 62, 92, 76], [5, 7, 4, 6, 4], [hl(80, "structure", "novo BOS", i9(2), 24), hl(51, "invalid", "50% antigo"), hl(77, "eq", "50% novo", 20)], seed=8))],
  checklist=["Quadrante actual definido (último BOS).", "50% marcado.", "A zona que estou a considerar está do lado barato (compras) / caro (vendas) do 50%.",
             "A zona é a origem da impulsão que quebrou a estrutura (zona extrema).", "Zonas internas a meio do quadrante: tratadas como liquidez, não como entrada."])

WS = UPS
L10 = dict(id="L10", n=10, title="Pontos fortes e pontos fracos da estrutura", short="O que protege a tendência e o que vai ser quebrado", level="Iniciante", minutes=20,
  tags=["ponto forte", "ponto fraco", "ponto protegido", "strong high", "weak low", "estrutura", "stop"],
  sources=[dict(v="V3", url=V3, t="0:00", note="topos fortes / fundos fracos numa estrutura de venda"), dict(v="V4", url=V4, t="0:00", note="pontos fracos e fortes após o BOS")],
  intro="""<p>Cada BOS deixa dois tipos de pontos. Os <b>pontos fracos</b> são os extremos no sentido da tendência: numa alta, os topos, que vão sendo quebrados um após outro. Os <b>pontos fortes</b> são os extremos de onde partiram as impulsões que quebraram a estrutura: numa alta, os fundos protegidos (V3, V4).</p>
<p>Esta distinção decide três coisas: <b>onde procurar a entrada</b> (perto do ponto forte), <b>onde pôr o stop</b> (além do ponto forte) e <b>o que confirma uma mudança</b> (a quebra de um ponto forte é o CHoCH).</p>""",
  detail=[("O que é", "Ponto forte = extremo protegido que originou a quebra de estrutura. Ponto fraco = extremo que o mercado tende a ultrapassar na continuação."),
    ("Como funciona", "Na estrutura de venda, o mercado quebra os fundos porque são pontos fracos, enquanto os topos são pontos fortes (V3). Na estrutura de compra é o inverso."),
    ("Como se forma", "Cada novo BOS cria um novo ponto forte (a origem da impulsão) e transforma o extremo recém-feito no próximo ponto fraco."),
    ("Como identificar", "Após um BOS de alta: ponto forte = fundo que originou a impulsão; ponto fraco = máxima do quadrante. Após um BOS de baixa: o inverso."),
    ("Quando se aplica", "Para posicionar o stop (além do ponto forte, V3), para escolher a zona de entrada (zona extrema junto ao ponto forte, V4) e para reconhecer o CHoCH."),
    ("Quando não se aplica", "Sem um BOS claro não há pontos fortes definidos; em consolidação, todos os extremos se comportam como liquidez."),
    ("Relação com outros conceitos", "Ponto forte = ponto protegido (aula 1). Ponto fraco = ERL a ser buscada (aula 3). Quebra do ponto forte = CHoCH (aulas 5 e 11)."),
    ("Limitações", "Pontos fortes também podem ser capturados por um pavio antes de o movimento seguir; por isso o stop fica com uma pequena margem além do extremo.")],
  illus=[dict(title="Estrutura de alta: topos fracos, fundos fortes", caption="Clica nas anotações.", d=D(UP, UPS, [mark(u(1), "liquidity", "fraco"), mark(u(3), "liquidity", "fraco"), mark(u(5), "liquidity", "fraco (próximo alvo)"),
      mark(u(2), "protected", "forte", "b"), mark(u(4), "protected", "forte (stop além)", "b", "O último fundo que originou um BOS: o stop de uma compra fica abaixo dele."),
      hl(46, "structure", "BOS", u(1), u(3) - 1), hl(62, "structure", "BOS", u(3), u(5) - 1)])),
    dict(title="Estrutura de baixa: fundos fracos, topos fortes", caption="Espelho: numa venda, o stop fica acima do topo forte.", d=D(DN, DNS, [mark(d_(1), "liquidity", "fraco", "b"), mark(d_(3), "liquidity", "fraco", "b"),
      mark(d_(2), "protected", "forte"), mark(d_(4), "protected", "forte (stop além)"), hl(54, "structure", "BOS", d_(1), d_(3) - 1)], seed=3))],
  steps=dict(title="Como os pontos mudam de papel", d=D(UP, UPS, [mark(u(1), "liquidity", "fraco", step=1), mark(u(2), "protected", "forte", "b", step=2), hl(46, "structure", "BOS", u(1), u(3) - 1, step=3),
      mark(u(3), "liquidity", "novo fraco", step=3), mark(u(4), "protected", "novo forte", "b", step=4)],
      steps=[dict(upto=u(1), caption="Primeiro topo: ainda não sabemos o seu papel."), dict(upto=u(2) + 2, caption="O recuo forma um fundo."),
             dict(upto=u(3), caption="A impulsão quebra o topo (era <b>fraco</b>). O fundo que a originou passa a <b>forte</b>; o novo topo é o próximo ponto fraco."),
             dict(upto=u(4) + 2, caption="Novo recuo e novo fundo: quando o próximo BOS acontecer, este será o ponto forte a proteger.")])),
  compare=[dict(title="Stop além do ponto forte vs. num ponto interno", left=dict(label="Além do ponto forte", verdict="ok", d=D(UP, UPS, [mark(u(4), "protected", "forte", "b"), hl(47, "sl", "stop", u(4) - 2)])),
      right=dict(label="Num fundo interno qualquer", verdict="bad", d=D([20, 46, 34, 62, 52, 56, 47, 80], [5, 3, 5, 2, 2, 2, 6], [hl(51, "invalid", "stop apertado", 11), cross(wp([5, 3, 5, 2, 2, 2, 6], 6), 47, "stopado")])),
      note="V3: \"o stop tem de estar abaixo do fundo protegido\"; apertá-lo para melhorar o R leva muitas vezes a ser stopado antes do movimento.")],
  errors=[dict(title="Confundir ponto fraco com suporte", text="O topo de uma alta é um ponto fraco: vender lá contra a tendência é apostar contra a estrutura.",
      d=D(UP, UPS, [mark(u(3), "entry", "venda"), cross(u(5) - 1, 78, "estrutura continua")])),
    dict(title="Não actualizar o ponto forte", text="A cada novo BOS o ponto forte sobe (alta) ou desce (baixa). Usar o antigo deixa o stop demasiado longe.",
      d=D(UP, UPS, [mark(u(2), "invalid", "forte antigo", "b"), mark(u(4), "protected", "forte actual", "b")]))],
  checklist=["Identifiquei o último BOS.", "Marquei o ponto forte (origem da impulsão) e o ponto fraco (extremo actual).", "O meu stop fica além do ponto forte, não num extremo interno.",
             "O meu alvo é o ponto fraco / ERL no sentido da estrutura.", "Sei que a quebra do ponto forte com fecho é o CHoCH."])

MS2 = [4, 2, 3, 2, 3, 2, 3, 2, 2, 2, 5]; MP2 = [72, 54, 61, 47, 54, 40, 46, 34, 41, 50, 45, 68]; mm = lambda k: wp(MS2, k)
MICRO = [zone(42, 30, "ob", "POI do H4", 0, None), mark(mm(6), "protected", "topo protegido"), mark(mm(7), "liquidity", "fundo fraco", "b"),
         hl(46, "structure", "CHoCH", mm(6), mm(9), "Fecho acima do topo protegido do pullback: a estrutura do micro passa a compradora."),
         zone(44, 41.5, "fvg", "FVG (micro)", mm(8) - 1, None), hl(43.5, "entry", "entrada", mm(9)), hl(32.5, "sl", "stop (micro)", mm(9)),
         arrow(mm(10), 46, mm(11), 67, "tp", "→ alvo no macro")]
L11 = dict(id="L11", n=11, title="Do macro ao micro: H4 → M15 com CHoCH", short="Contexto no timeframe maior, gatilho no menor", level="Avançado", minutes=35,
  tags=["multi-timeframe", "macro", "micro", "H4", "M15", "H1", "M1", "CHoCH", "alinhamento de fluxo", "gatilho", "POI"],
  sources=[dict(v="V3", url=V3, t="0:00", note="estratégia completa macro→micro (transcrição sem minutos)")],
  intro="""<p>No V3 o autor apresenta a estratégia que escolheria se só pudesse usar uma. Tudo o que é <b>decisão</b> faz-se no timeframe maior (H1 no vídeo): contexto, quadrante, liquidez acumulada e um POI por baixo dessa liquidez. O timeframe menor (M1 no vídeo) serve só para o <b>gatilho</b>.</p>
<p>Quando o preço toca o POI do macro, a estrutura do micro está quase sempre <b>contra</b>: é o próprio pullback. Não se compra enquanto o micro estiver em baixa. Espera-se que quebre o <b>topo protegido</b> do pullback: o <b>CHoCH</b>. Só então o fluxo do micro está alinhado com o do macro.</p>
<div class="callout warn"><b>Adaptação do ForexLab:</b> a fonte de dados não tem M1 nem M5. Mantém-se a lógica com <b>H4 como macro e M15 como micro</b>. Nos exercícios, o gráfico H4 mostra só as velas já fechadas no momento da decisão.</div>""",
  detail=[("O que é", "Um modelo em dois timeframes: o macro define direcção, quadrante, liquidez e POI; o micro confirma com CHoCH e dá o ponto de execução."),
    ("Como funciona", "O fluxo geral diz \"comprar\", mas a estrutura interna (o pullback) diz \"vender\". O CHoCH no micro mostra que o pullback terminou e que os dois fluxos estão alinhados (V3)."),
    ("Como se forma", "1) Macro: BOS e quadrante. 2) Liquidez acumulada dentro do quadrante. 3) POI (Order Block ou FVG) por baixo dessa acumulação, idealmente não mitigado. 4) O preço captura a liquidez e toca o POI. 5) Micro: pullback em baixa → quebra do topo protegido = CHoCH. 6) Entrada no FVG/OB da perna do CHoCH."),
    ("Como identificar o CHoCH no micro", "Na estrutura de baixa do pullback, os fundos são fracos e os topos são fortes. O topo protegido é o último topo antes do último fundo. O CHoCH é o primeiro fecho acima dele."),
    ("Quando se aplica", "Com o preço no POI da zona extrema do macro (aula 9), depois de capturada a liquidez interna."),
    ("Quando não se aplica", "Se o micro fechar claramente além do POI do macro antes do CHoCH, a zona falhou: não se opera (no ForexLab, fecho além do POI com margem de 0,25×ATR do H4)."),
    ("Relação com outros conceitos", "Junta indução e zona extrema (aula 9), pontos fortes/fracos (aula 10) e CHoCH/MSS (aula 5). A gestão é a da aula 12."),
    ("Limitações", "O CHoCH no micro aparece muitas vezes e nem sempre leva longe. A escolha do timeframe micro muda o número de sinais; o M15 dá menos sinais do que o M1 do vídeo.")],
  illus=[dict(title="Macro: contexto, liquidez e POI", caption="No H4: quadrante de alta, acumulação interna (liquidez) e POI por baixo dela.",
      d=D([30, 22, 80, 64, 70, 62, 68, 30, 88], [3, 7, 3, 2, 2, 2, 7, 8], [hl(51, "eq", "50%"), zone(28, 21.5, "ob", "POI (OB não mitigado)", wp([3, 7, 3, 2, 2, 2, 7, 8], 1) - 1),
        hl(62, "liquidity", "liquidez acumulada", wp([3, 7, 3, 2, 2, 2, 7, 8], 3), wp([3, 7, 3, 2, 2, 2, 7, 8], 6) + 2), mark(wp([3, 7, 3, 2, 2, 2, 7, 8], 7), "sweep", "captura + toque no POI", "b"),
        hl(80, "tp", "alvo macro", wp([3, 7, 3, 2, 2, 2, 7, 8], 2))], seed=41)),
    dict(title="Micro: do pullback de baixa ao CHoCH", caption="No M15 o pullback faz LH/LL dentro do POI; o fecho acima do topo protegido é o CHoCH.", d=D(MP2, MS2, MICRO, seed=43))],
  steps=dict(title="Alinhar o fluxo no micro", d=D(MP2, MS2, [MICRO[0]] + [dict(a, step=1) for a in MICRO[1:3]] + [dict(MICRO[3], step=2), dict(MICRO[4], step=3), dict(MICRO[5], step=4), dict(MICRO[6], step=4), dict(MICRO[7], step=5)], seed=43,
      steps=[dict(upto=mm(5), caption="O preço entra no POI do H4. No M15, a estrutura é de <b>baixa</b>: não se compra."),
             dict(upto=mm(7), caption="Topos fortes, fundos fracos: o último topo antes do último fundo é o <b>topo protegido</b>."),
             dict(upto=mm(9), caption="Fecho acima do topo protegido: <b>CHoCH</b>. Os fluxos do macro e do micro estão alinhados."),
             dict(upto=mm(9) + 1, caption="A perna do CHoCH deixou um <b>FVG</b>: é o ponto de execução no micro."),
             dict(upto=mm(10), caption="Entrada no FVG; stop abaixo do fundo protegido do micro (não dentro do FVG)."),
             dict(upto=mm(11), caption="O alvo está no macro: a máxima do quadrante H4 (aula 12).")])),
  compare=[dict(title="Comprar antes do CHoCH vs. depois", left=dict(label="Depois do CHoCH", verdict="ok", d=D(MP2, MS2, MICRO[:4] + [mark(mm(10), "entry", "compra", "b")], seed=43)),
      right=dict(label="No toque do POI, com o micro em baixa", verdict="bad", d=D(MP2, MS2, [MICRO[0], mark(mm(3), "entry", "compra cedo", "b"), arrow(mm(3), 46, mm(7), 35, "bear", "pullback continua")], seed=43)),
      note="V3: \"enquanto a estrutura for de baixa, não posso colocar ordens de compra\"."),
    dict(title="POI que aguenta vs. POI que falha", left=dict(label="Micro faz CHoCH dentro do POI", verdict="ok", d=D(MP2, MS2, MICRO[:4], seed=43)),
      right=dict(label="Micro fecha abaixo do POI", verdict="bad", d=D([72, 54, 61, 47, 54, 40, 46, 24, 30, 14], [4, 2, 3, 2, 3, 2, 4, 2, 4], [zone(42, 30, "ob", "POI do H4", 0, None), cross(wp([4, 2, 3, 2, 3, 2, 4, 2, 4], 7), 24, "POI invalidado")], seed=43)),
      note="Sem CHoCH e com fecho além do POI, o cenário é descartado — nos exercícios a resposta é \"não operar\".")],
  errors=[dict(title="Olhar só para o micro", text="Um CHoCH no M15 sem contexto do H4 é apenas mais uma oscilação. O micro só dá o gatilho; a decisão vem do macro.",
      d=D([50, 58, 52, 60, 53, 62, 55, 61], [2, 2, 2, 2, 2, 2, 2], [mark(9, "structure", "\"CHoCH\""), cross(12, 66, "sem contexto")], seed=5)),
    dict(title="Confundir topo fraco com topo protegido", text="No pullback de baixa, quebrar um topo interno qualquer não chega: tem de ser o topo que antecedeu o último fundo.",
      d=D(MP2, MS2, [MICRO[0], mark(mm(2), "invalid", "topo antigo"), mark(mm(6), "protected", "topo protegido certo")], seed=43))],
  checklist=["Macro: BOS e quadrante definidos.", "Liquidez acumulada dentro do quadrante identificada.", "POI na zona extrema, por baixo (compras) / por cima (vendas) dessa liquidez.",
             "O preço tocou o POI do macro.", "Micro: identifiquei o topo/fundo protegido do pullback.", "CHoCH confirmado por fecho — só então procuro a entrada.", "Se o micro fechar além do POI do macro antes do CHoCH, descarto o cenário."])

L12 = dict(id="L12", n=12, title="Gestão macro→micro: stop no micro, alvo no macro", short="Entrada precisa, stop protegido e alvo estrutural", level="Avançado", minutes=25,
  tags=["stop loss", "take profit", "risco retorno", "R", "macro", "micro", "ponto protegido", "gestão"],
  sources=[dict(v="V3", url=V3, t="0:00", note="stop abaixo do fundo protegido; alvo na máxima do quadrante"), dict(v="V1", url=V1, t="11:45", note="alvo 50% vs 100%")],
  intro="""<p>A vantagem do modelo macro→micro é a geometria da operação: a <b>entrada e o stop</b> definem-se no micro, por isso o risco é pequeno; o <b>alvo</b> define-se no macro (a máxima do quadrante H4), por isso o retorno potencial é grande. No exemplo do V3 isto dá cerca de 1:4.</p>
<p>Duas regras do autor: o stop vai <b>além do ponto protegido do micro</b>, nunca dentro do FVG para \"melhorar o R\" (no vídeo, esse stop apertado teria sido atingido); e o alvo é o <b>ponto fraco do macro</b>.</p>""",
  detail=[("Entrada", "No limite proximal do FVG (ou OB) deixado pela perna do CHoCH no micro."),
    ("Stop", "Abaixo do fundo protegido do micro (compras) / acima do topo protegido (vendas): o extremo de onde partiu o CHoCH. No ForexLab, com margem de 0,1×ATR do M15."),
    ("Alvo", "A ERL do quadrante macro no sentido da operação: a máxima do quadrante H4 numa compra."),
    ("Relação risco/retorno", "Como o risco vem do micro e o retorno do macro, as relações são grandes. No teste do ForexLab, a mediana foi de 5,3R."),
    ("Diferença face ao V1", "No V1 o autor recomenda alvo no 50% em <b>reversões</b> (\"melhor 5R na mão\"). No V3 a operação é de <b>continuação</b> e o alvo é a ERL do macro. As duas regras não se contradizem: aplicam-se a contextos diferentes."),
    ("Quando não se aplica", "Se o alvo ficar a menos de 1,5R, ou se houver liquidez relevante pelo caminho que torne o alvo improvável, a operação perde interesse."),
    ("Relação com outros conceitos", "Junta o ponto protegido (aula 10), o CHoCH no micro (aula 11) e a ERL (aula 3)."),
    ("Limitações — teste mecânico", "<b>Teste do ForexLab:</b> aplicando o modelo H4→M15 de forma automática a 1 831 operações terminadas (7 instrumentos, 2012–2022), o alvo macro foi atingido em <b>16,0%</b> dos casos. A relação mediana foi de 5,3R e o resultado médio de <b>≈ −0,14R por operação</b>, antes de custos. Alvos distantes raramente são atingidos: na versão mecânica, a geometria atractiva não chegou para compensar a baixa taxa de acerto. Isto não avalia o discernimento do autor, mas mostra que a gestão e a selecção dos cenários são decisivas.")],
  illus=[dict(title="Geometria da operação", caption="Risco medido no micro, retorno medido no macro.",
      d=D(MP2 + [80, 74, 96], MS2 + [4, 2, 5], MICRO[:7] + [hl(96, "tp", "alvo (H4)", mm(9)), arrow(mm(9) + 1, 44, mm(9) + 1, 94, "tp", "retorno (macro)"), arrow(mm(9) + 3, 43, mm(9) + 3, 33, "sl", "risco (micro)")], seed=43, h=340))],
  steps=dict(title="Planear e gerir", d=D(MP2 + [80, 74, 96], MS2 + [4, 2, 5], [MICRO[0], dict(MICRO[3], step=0), dict(MICRO[4], step=1), dict(MICRO[5], step=1), dict(MICRO[6], step=2), dict(hl(96, "tp", "alvo macro", mm(9)), step=3), mark(mm(10), "entry", "activada", "b", step=4)], seed=43, h=340,
      steps=[dict(upto=mm(9), caption="CHoCH confirmado no micro."), dict(upto=mm(9) + 1, caption="Entrada no limite superior do FVG."),
             dict(upto=mm(9) + 1, caption="Stop abaixo do fundo protegido do micro — não dentro do FVG."), dict(upto=mm(9) + 1, caption="Alvo na máxima do quadrante H4. Calcula o R antes de entrar."),
             dict(upto=len(MS2) and sum(MS2) + 10, caption="A operação desenvolve-se. Nos dados reais, a maioria destas operações atinge o stop antes do alvo (ver limitações).")])),
  compare=[dict(title="Stop no ponto protegido vs. dentro do FVG", left=dict(label="Stop abaixo do fundo protegido", verdict="ok", d=D(MP2 + [44, 66], MS2 + [3, 4], [MICRO[0], MICRO[4], hl(32.5, "sl", "stop", mm(9)), mark(mm(11), "entry", "toca e segue", "b")], seed=43)),
      right=dict(label="Stop apertado dentro do FVG", verdict="bad", d=D(MP2 + [39, 66], MS2 + [3, 4], [MICRO[0], MICRO[4], hl(41, "invalid", "stop apertado", mm(9)), cross(mm(11), 39, "stopado antes da subida")], seed=43)),
      note="V3: com o stop apertado, para tentar 1:15, o trader teria sido stopado antes de o movimento acontecer."),
    dict(title="Alvo 50% (V1, reversão) vs. ERL do macro (V3, continuação)", left=dict(label="Reversão: alvo no 50%", verdict="neu", d=D([80, 24, 32, 26, 56, 44], [6, 3, 2, 6, 4], [hl(52, "tp", "50%")])),
      right=dict(label="Continuação: alvo na ERL macro", verdict="neu", d=D([24, 80, 60, 66, 46, 84], [6, 3, 2, 6, 6], [hl(80, "tp", "ERL macro")])),
      note="Cada regra pertence ao seu contexto. Na reversão o preço só \"deve\" corrigir até cerca de 50%; na continuação a estrutura aponta para o ponto fraco do macro.")],
  errors=[dict(title="Alvo no micro", text="Usar a máxima do pullback do M15 como alvo desperdiça a razão de ser do modelo: o retorno vem do macro.",
      d=D(MP2, MS2, MICRO[:4] + [hl(54, "invalid", "alvo no micro", mm(9)), cross(mm(10) + 2, 56, "R reduzido")], seed=43)),
    dict(title="Não calcular o R antes de entrar", text="Se a máxima do quadrante estiver perto da entrada, o R pode ficar abaixo de 1,5: nesse caso não se opera.",
      d=D(MP2, MS2, MICRO[:6] + [hl(48, "invalid", "alvo demasiado perto", mm(9))], seed=43))],
  checklist=["Entrada no limite proximal do FVG/OB do micro.", "Stop além do ponto protegido do micro, com margem.", "Alvo na ERL do quadrante macro, no sentido da operação.",
             "R calculado antes de entrar (mínimo 1,5R).", "Sei o que invalida a operação e aceito que a maioria das operações não chega ao alvo."])
LESSONS += [L9, L10, L11, L12]

# ================================================================== MÓDULOS 3 e 4 (V5–V9)
V5 = "https://www.youtube.com/watch?v=y_NVJpcRpF8"; V6 = "https://www.youtube.com/watch?v=RkrPbCWUIsc"; V7 = "https://www.youtube.com/watch?v=hDAJW8nMdtw"
V8 = "https://www.youtube.com/watch?v=g3kcQi9G9Ak"; V9 = "https://www.youtube.com/watch?v=XbXBG-Lmd9M"
OS = [4, 3, 2, 4, 3, 5]; OP = [60, 44, 50, 46, 72, 62, 80]; o_ = lambda k: wp(OS, k)
OBZ = zone(51, 45.5, "ob", "Order Block", o_(2) + 1, None, "Vela contrária antes do deslocamento: marca-se da máxima à mínima.")
OVER = {o_(3): dict(o=50.5, c=46.5, h=51, l=45.5), o_(3) + 1: dict(o=46.5, l=46, h=56, c=55.5), o_(3) + 2: dict(o=55.5, l=53, h=64, c=63.5)}
L13 = dict(id="L13", n=13, title="Order Blocks: as três regras de validação", short="Ineficiência, quebra de estrutura e uso único", level="Iniciante", minutes=25,
  tags=["order block", "OB", "mitigação", "uso único", "ineficiência", "deslocamento", "BOS", "execução directa"],
  sources=[dict(v="V5", url=V5, t="00:44", note="como identificar"), dict(v="V5", url=V5, t="01:46", note="as três regras"), dict(v="V5", url=V5, t="04:52", note="do macro ao micro")],
  intro="""<p>O Order Block é a <b>pegada institucional</b> no gráfico: a última vela contrária antes de um movimento brusco (V5, 00:21). Identifica-se em dois passos: primeiro o <b>deslocamento</b> (o movimento forte), depois a <b>vela contrária</b> imediatamente antes dele, marcada da máxima à mínima.</p>
<p>Nem todos os OB servem. O autor dá <b>três regras</b> e aceita que se use um OB que cumpra <b>pelo menos duas</b> (V5, 05:39).</p>""",
  detail=[("Regra 1 — ineficiência", "O deslocamento deve deixar uma lacuna (FVG): sinal de agressividade, de \"momentum\" (V5, 01:46)."),
    ("Regra 2 — quebra de estrutura", "O movimento que sai do OB deve quebrar estrutura: prova que as ordens ali eram suficientes para isso (V5, 02:12)."),
    ("Regra 3 — uso único", "O OB deve estar <b>não mitigado</b>. Se o preço já lá voltou (nem que seja com o pavio), a zona já foi usada (V5, 02:51)."),
    ("Execução directa", "No regresso ao OB: entrada na zona, stop além do OB, alvo no extremo do movimento (exemplo do autor: mais de 1:3, V5, 04:14)."),
    ("Execução refinada", "OB no timeframe maior; no regresso, desce-se ao menor e espera-se uma quebra de estrutura no sentido da operação; o OB do micro é o ponto de execução (V5, 04:52)."),
    ("Diferenças entre vídeos", "No V5 o stop fica <b>além do OB</b>; no V3 e no V9 fica <b>além do ponto protegido</b> do movimento. O segundo é mais largo e mais resistente a capturas; o primeiro dá mais R. Os exercícios aceitam ambos quando o OB está junto do ponto protegido."),
    ("Teste mecânico do ForexLab", "Nos OB do M15 detectados automaticamente, a percentagem que aguentou o primeiro regresso (sem fecho além da zona nas 40 velas seguintes) foi de <b>29%</b> com as três regras, <b>24%</b> com duas e <b>9%</b> só com o uso único. As regras melhoram a selecção, mas a maioria das zonas acaba por ser atravessada."),
    ("Limitações", "\"Movimento forte\" é subjectivo; no ForexLab usa-se corpo > 1,2×ATR. Com outro critério, o conjunto de OB muda.")],
  illus=[dict(title="Identificar e validar um Order Block", caption="Deslocamento com lacuna (regra 1), quebra do topo anterior (regra 2) e zona ainda não revisitada (regra 3).",
      d=D(OP, OS, [OBZ, zone(53, 51, "fvg", "ineficiência", o_(3), o_(5)), hl(60, "structure", "BOS", 0, o_(3) + 3), mark(o_(3) + 1, "bull", "deslocamento"), mark(o_(5), "entry", "1.º regresso (uso único)", "b")], over=OVER, seed=51))],
  steps=dict(title="Do deslocamento ao uso único", d=D(OP, OS, [dict(OBZ, step=2), dict(zone(53, 51, "fvg", "ineficiência", o_(3), o_(5)), step=1), dict(hl(60, "structure", "BOS", 0, o_(3) + 3), step=3), mark(o_(5), "entry", "regresso", "b", step=4)], over=OVER, seed=51,
      steps=[dict(upto=o_(3), caption="O preço corrige. Ainda nada a marcar."), dict(upto=o_(3) + 2, caption="<b>Deslocamento</b>: velas fortes que deixam uma lacuna (regra 1)."),
             dict(upto=o_(3) + 2, caption="A vela contrária imediatamente antes é o <b>Order Block</b>: marca a máxima e a mínima."),
             dict(upto=o_(4), caption="O movimento quebra o topo anterior (regra 2)."), dict(upto=o_(5), caption="Primeiro regresso à zona: ainda não mitigada (regra 3) — ponto de execução.")])),
  compare=[dict(title="OB não mitigado vs. mitigado", left=dict(label="Não mitigado — primeiro toque", verdict="ok", d=D(OP, OS, [OBZ, mark(o_(5), "entry", "1.º toque", "b")], over=OVER, seed=51)),
      right=dict(label="Mitigado — já foi tocado", verdict="bad", d=D([60, 44, 50, 46, 66, 50, 70, 48, 58], [4, 3, 2, 4, 3, 3, 3, 4], [zone(51, 45.5, "ob", "OB", o_(2) + 1), mark(wp([4, 3, 2, 4, 3, 3, 3, 4], 5), "invalid", "1.º uso", "b"), mark(wp([4, 3, 2, 4, 3, 3, 3, 4], 7), "invalid", "2.º toque?", "b")], over=OVER, seed=51)),
      note="V5, 03:17: \"o pavio tocou a zona e o preço seguiu: esta região já foi mitigada\"."),
    dict(title="Com deslocamento vs. sem deslocamento", left=dict(label="Com lacuna e BOS", verdict="ok", d=D(OP, OS, [OBZ, hl(60, "structure", "BOS", 0, o_(3) + 3)], over=OVER, seed=51)),
      right=dict(label="Movimento lento, sem quebra", verdict="bad", d=D([60, 44, 50, 46, 56, 52, 58], [4, 3, 2, 6, 3, 4], [zone(51, 45.5, "invalid", "\"OB\"", o_(2) + 1), cross(o_(4), 62, "sem BOS nem lacuna")], seed=51)),
      note="Sem momentum nem quebra, a vela contrária é apenas mais uma vela.")],
  errors=[dict(title="Marcar o OB numa vela qualquer", text="O OB é a vela contrária IMEDIATAMENTE antes do deslocamento, não um corpo grande algures atrás.",
      d=D(OP, OS, [zone(60, 55, "invalid", "OB errado", 0, 12), cross(2, 58, "longe do deslocamento"), OBZ], over=OVER, seed=51)),
    dict(title="Contar o terceiro toque como válido", text="Cada regresso consome ordens da zona. Ao terceiro toque, o \"uso único\" já foi gasto duas vezes.",
      d=D([60, 44, 50, 46, 66, 50, 64, 48, 58, 40], [4, 3, 2, 4, 3, 3, 3, 3, 4], [zone(51, 45.5, "ob", "OB", o_(2) + 1), cross(wp([4, 3, 2, 4, 3, 3, 3, 3, 4], 9), 42, "zona atravessada")], over=OVER, seed=51))],
  checklist=["Há um deslocamento claro (movimento brusco).", "Marquei a última vela contrária antes dele (máxima → mínima).", "Regra 1: o deslocamento deixou uma lacuna.",
             "Regra 2: o movimento quebrou estrutura.", "Regra 3: a zona ainda não foi tocada.", "Cumpre pelo menos duas regras; caso contrário, não uso."])

FS = [4, 1, 1, 1, 5, 4]; FP = [40, 44, 50, 57, 60, 52.5, 70]; f_ = lambda k: wp(FS, k)
FOV = {4: dict(o=44, c=49.6, h=50, l=43.6), 5: dict(o=49.6, c=56.4, h=57, l=49.3), 6: dict(o=56.4, c=59.6, h=60, l=52.5)}
FZ = zone(52.5, 50, "fvg", "", 4, None, "FVG: entre a máxima da vela 1 e a mínima da vela 3.")
L14 = dict(id="L14", n=14, title="Fair Value Gap: o modelo de continuação", short="Três velas, a lacuna e a execução no primeiro toque", level="Iniciante", minutes=20,
  tags=["FVG", "fair value gap", "imbalance", "ineficiência", "três velas", "continuação", "vela 2"],
  sources=[dict(v="V7", url=V7, t="01:01", note="padrão de três velas"), dict(v="V7", url=V7, t="04:36", note="execução e stop"), dict(v="V7", url=V7, t="06:26", note="modelo de continuação")],
  intro="""<p>O FVG é um <b>desequilíbrio</b>: um intervalo de preço por onde o mercado passou só com uma vela, sem que as outras o tocassem. O autor parte do princípio de que o mercado \"não gosta de ineficiência\" e tende a voltar a ela (V7, 00:35).</p>
<p>No V7 o padrão é estrito: <b>três velas no mesmo sentido</b>, com lacuna entre a máxima da vela 1 e a mínima da vela 3 (numa alta). A execução é <b>no primeiro toque</b>, com <b>stop no extremo da vela 2</b> e alvo mínimo de 1:2. É um modelo de <b>continuação</b>: opera-se a favor do fluxo principal.</p>""",
  detail=[("O que é", "Alta: lacuna entre a máxima da vela 1 e a mínima da vela 3. Baixa: entre a mínima da vela 1 e a máxima da vela 3 (V7, 01:42–03:28)."),
    ("Como se forma", "Uma vela 2 forte desloca o preço; os pavios das velas 1 e 3 não se tocam."),
    ("Como identificar", "Três velas da mesma cor seguidas. Com quatro velas, a lacuna conta-se entre a 1 e a 3; pavios que já a preenchem reduzem-na (V7, 05:38)."),
    ("Execução", "Ordem no limite da lacuna mais próximo do preço (primeiro toque); stop no extremo da vela 2 (ou da vela 1, mais largo); alvo ≥ 1:2 (V7, 04:36)."),
    ("Quando se aplica", "A favor do fluxo principal: FVG de alta numa estrutura de alta (V7, 06:26)."),
    ("Diferença face ao V3", "No V3 o autor avisa para <b>não</b> apertar o stop dentro do FVG e põe-no além do ponto protegido. No V7 o stop vai na vela 2. São dois modelos: o V7 é uma execução rápida de continuação com alvo curto (1:2); o V3 é uma execução estrutural com alvo no macro."),
    ("Teste mecânico do ForexLab", "Aplicando as regras do V7 a favor do último BOS (M15–H1, 2012–2022), o alvo de 1:2 foi atingido em <b>≈32%</b> das operações, com resultado médio de <b>−0,03 a −0,05R</b>, antes de custos. Precisaria de mais de 33,3% de acerto para empatar."),
    ("Limitações", "O ForexLab exige uma lacuna mínima de 0,15×ATR; o vídeo não fixa um tamanho. Nas aulas 6 e 11, o FVG é usado como POI dentro de um modelo maior, sem a exigência das três velas da mesma cor.")],
  illus=[dict(title="FVG de alta e plano do V7", caption="Entrada no primeiro toque, stop na mínima da vela 2, alvo 1:2.",
      d=D(FP, FS, [FZ, mark(4, "muted", "1"), mark(5, "muted", "2"), mark(6, "muted", "3"), hl(52.5, "entry", "entrada (1.º toque)", 7), hl(49.3, "sl", "stop: vela 2", 7), hl(58.9, "tp", "alvo 1:2", 7)], over=FOV, seed=61))],
  steps=dict(title="Do padrão à execução", d=D(FP, FS, [dict(FZ, step=1), dict(hl(52.5, "entry", "entrada", 7), step=2), dict(hl(49.3, "sl", "stop", 7), step=2), dict(hl(58.9, "tp", "alvo", 7), step=2), mark(f_(5), "entry", "1.º toque", "b", step=3)], over=FOV, seed=61,
      steps=[dict(upto=6, caption="Três velas de alta seguidas."), dict(upto=6, caption="A máxima da vela 1 e a mínima da vela 3 não se tocam: <b>FVG</b>."),
             dict(upto=7, caption="Ordem no limite superior da lacuna; stop na mínima da vela 2; alvo a 2R."), dict(upto=f_(5), caption="O preço volta à lacuna: ordem executada."), dict(upto=f_(6), caption="Continuação a favor do fluxo.")])),
  compare=[dict(title="FVG válido (V7) vs. não válido", left=dict(label="Três velas da mesma cor, com lacuna", verdict="ok", d=D(FP, FS, [FZ], over=FOV, seed=61)),
      right=dict(label="Vela 3 contrária / pavios sobrepostos", verdict="bad", d=D(FP, FS, [cross(6, 62, "sem padrão")], over={4: dict(o=44, c=49.6, h=50, l=43.6), 5: dict(o=49.6, c=56.4, h=57, l=49.3), 6: dict(o=56.4, c=53, h=58, l=49)}, seed=61)),
      note="Sem as três velas no mesmo sentido e sem lacuna, não há FVG segundo o V7."),
    dict(title="Stop na vela 2 (V7) vs. no ponto protegido (V3)", left=dict(label="V7: stop curto, alvo 1:2", verdict="neu", d=D(FP, FS, [FZ, hl(49.3, "sl", "stop vela 2", 7)], over=FOV, seed=61)),
      right=dict(label="V3: stop no ponto protegido", verdict="neu", d=D(FP, FS, [FZ, hl(39.5, "sl", "stop protegido", 7)], over=FOV, seed=61)),
      note="Os dois modelos aparecem nos vídeos. Escolhe um e mantém a coerência entre stop e alvo.")],
  errors=[dict(title="FVG contra a tendência", text="O V7 apresenta o FVG como modelo de continuação. Um FVG de baixa numa estrutura de alta é, no máximo, um recuo.",
      d=D([30, 50, 44, 60, 52, 70], [4, 3, 4, 3, 4], [zone(52, 49, "invalid", "FVG de baixa", 8), mark(11, "entry", "venda?"), cross(16, 68, "tendência continua")], seed=7)),
    dict(title="Esperar o preenchimento total", text="Não é preciso que o preço preencha toda a lacuna; a ordem fica no primeiro limite (V7, 04:20).",
      d=D(FP, FS, [FZ, hl(50, "invalid", "ordem no fundo da lacuna", 7), cross(f_(5), 53, "não executada")], over=FOV, seed=61))],
  checklist=["Três velas no mesmo sentido.", "Lacuna entre a vela 1 e a vela 3.", "FVG a favor do fluxo (último BOS).", "Entrada no primeiro toque (limite proximal).", "Stop no extremo da vela 2.", "Alvo mínimo 1:2."])

QS2 = [3, 3, 3, 3, 3, 4]; QP2 = [40, 62, 48, 62, 46, 64.5, 36]; e_ = lambda k: wp(QS2, k)
L15 = dict(id="L15", n=15, title="Onde estão os stops: mapa completo da liquidez", short="Topos e fundos, iguais, linhas de tendência e suportes/resistências", level="Iniciante", minutes=25,
  tags=["liquidez", "topos iguais", "fundos iguais", "topo duplo", "fundo duplo", "linha de tendência", "suporte", "resistência", "stops", "fluxo principal"],
  sources=[dict(v="V6", url=V6, t="00:49", note="topos e fundos"), dict(v="V6", url=V6, t="03:03", note="padrões do retalho"), dict(v="V6", url=V6, t="05:45", note="exemplo na prata")],
  intro="""<p>\"Se não consegues identificar a liquidez, provavelmente és a liquidez\" (V6, 00:00). A pergunta de base é sempre a mesma: <b>onde está o stop de quem entrou aqui?</b></p>
<p>O V6 lista onde procurar: <b>topos e fundos</b>; <b>pontos fortes</b> que geraram BOS; e os <b>padrões do retalho</b> lidos ao contrário: topos e fundos iguais, linhas de tendência, suportes e resistências com vários toques.</p>""",
  detail=[("Topos e fundos", "Se o preço caiu de um topo, alguém vendeu lá e tem o stop acima: há liquidez acima do topo. O inverso vale para os fundos (V6, 00:49–02:00)."),
    ("Pontos fortes", "O swing que gerou um BOS também acumula stops e pode ser capturado antes do movimento real (V6, 02:14)."),
    ("Topos/fundos iguais", "O retalho vende no topo duplo com stop logo acima: é uma concentração forte de liquidez (V6, 03:17)."),
    ("Linhas de tendência", "Ao terceiro toque o retalho compra; os stops ficam abaixo da linha, que passa a ser uma linha de liquidez (V6, 04:18)."),
    ("Suportes e resistências", "Muitos toques = muitas ordens e muitos stops do outro lado (V6, 04:58)."),
    ("Fluxo principal", "Num mercado de baixa, a captura dos comprados pode dar uma reacção de alta, mas a captura <b>a favor</b> do fluxo principal é a que interessa — e costuma ser mais agressiva (V6, 07:13–09:33)."),
    ("Teste mecânico do ForexLab", "Dos topos/fundos iguais detectados (M15–H1), <b>49%</b> foram capturados (pavio e regresso) e <b>51%</b> foram rompidos por fecho. A liquidez indica <b>onde</b> o preço pode ir, não o que fará lá."),
    ("Limitações", "Liquidez é uma inferência sobre onde estarão stops, não algo observável em dados OHLC. Linhas de tendência e suportes dependem do traçado de cada pessoa.")],
  illus=[dict(title="Topos iguais: a liquidez do topo duplo", caption="O retalho vende no segundo topo com stop logo acima; o mercado captura e só depois cai.",
      d=D(QP2, QS2, [hl(62, "liquidity", "topos iguais (stops)", e_(1)), mark(e_(1), "liquidity", "1"), mark(e_(3), "liquidity", "2"), mark(e_(3), "bear", "vendas do retalho", "b"), mark(e_(5), "sweep", "captura"), arrow(e_(5) + 1, 60, e_(6), 38, "bear", "movimento real")], over={e_(5): dict(h=64.5, c=60)}, seed=71))],
  steps=dict(title="Ler a liquidez ao contrário do retalho", d=D(QP2, QS2, [mark(e_(1), "liquidity", "topo 1", step=1), mark(e_(3), "liquidity", "topo 2", step=2), hl(62, "liquidity", "stops acima", e_(1), step=2), mark(e_(5), "sweep", "captura", step=3)], over={e_(5): dict(h=64.5, c=60)}, seed=71,
      steps=[dict(upto=e_(2), caption="Primeiro topo e recuo."), dict(upto=e_(4), caption="Segundo topo ao mesmo nível: para o retalho, \"topo duplo, vender\". Para nós, uma linha de stops."),
             dict(upto=e_(5), caption="O preço ultrapassa os topos e executa os stops: <b>captura</b>."), dict(upto=e_(6), caption="Só depois o movimento de baixa — a favor do fluxo principal.")])),
  compare=[dict(title="Captura vs. rompimento dos topos iguais", left=dict(label="Captura: pavio e regresso", verdict="ok", d=D(QP2, QS2, [hl(62, "liquidity", "topos iguais", e_(1)), mark(e_(5), "sweep", "captura")], over={e_(5): dict(h=64.5, c=60)}, seed=71)),
      right=dict(label="Rompimento: fecho acima", verdict="bad", d=D(QP2[:5] + [70, 66], QS2, [hl(62, "liquidity", "topos iguais", e_(1)), mark(e_(5) - 1, "structure", "fecho acima")], seed=71)),
      note="Nos dados reais, os dois desfechos ocorreram quase com a mesma frequência."),
    dict(title="Captura a favor vs. contra o fluxo principal", left=dict(label="A favor: reacção agressiva", verdict="ok", d=D([80, 50, 62, 44, 56, 47, 64.5, 30], [4, 3, 3, 3, 3, 3, 6], [hl(62, "liquidity", "stops dos vendidos", 6), mark(wp([4, 3, 3, 3, 3, 3, 6], 6), "sweep", "captura")], seed=72)),
      right=dict(label="Contra: reacção curta", verdict="neu", d=D([80, 50, 62, 44, 56, 40, 54, 30], [4, 3, 3, 3, 3, 3, 6], [hl(44, "liquidity", "stops dos comprados", 9), mark(wp([4, 3, 3, 3, 3, 3, 6], 5), "sweep", "captura", "b")], seed=72)),
      note="V6, 09:20: o movimento a favor da tendência principal é mais agressivo do que a reacção contrária.")],
  errors=[dict(title="Vender no topo duplo", text="É exactamente o que o retalho faz — e é a liquidez que o mercado procura.", d=D(QP2, QS2, [mark(e_(3), "entry", "venda"), hl(63, "sl", "stop", e_(3)), cross(e_(5), 66, "stop capturado")], over={e_(5): dict(h=64.5, c=60)}, seed=71)),
    dict(title="Esquecer o fluxo principal", text="Numa tendência de baixa, uma captura de fundos pode dar compra — mas o lado com mais força é o da tendência.", d=D([80, 50, 62, 44, 56, 40, 54, 30], [4, 3, 3, 3, 3, 3, 6], [mark(wp([4, 3, 3, 3, 3, 3, 6], 5), "entry", "compra", "b"), cross(wp([4, 3, 3, 3, 3, 3, 6], 7), 32, "tendência retoma")], seed=72))],
  checklist=["Para cada nível, perguntei: onde está o stop de quem entrou aqui?", "Marquei topos/fundos iguais, linhas de tendência e suportes/resistências com vários toques.",
             "Sei qual é o fluxo principal (último BOS).", "Espero a captura — não o rompimento — e uma confirmação antes de entrar."])

SDS = [5, 2, 2, 2, 2, 2, 2, 6, 6, 8]; SDP = [80, 56, 61, 55, 60.5, 55.5, 60, 56, 30, 52, 24]; s_ = lambda k: wp(SDS, k)
L16 = dict(id="L16", n=16, title="Zonas de oferta e procura", short="Acumulação, saída forte e pullback a 50% da zona", level="Intermédio", minutes=25,
  tags=["oferta", "procura", "supply", "demand", "acumulação", "zona", "pullback", "50%", "Gann box"],
  sources=[dict(v="V8", url=V8, t="00:23", note="o que é uma zona"), dict(v="V8", url=V8, t="02:11", note="marcar e esperar 50%"), dict(v="V8", url=V8, t="05:04", note="duas formas de execução")],
  intro="""<p>Uma zona de oferta é um <b>quadrante de acumulação</b> de onde o preço saiu com força para baixo; uma zona de procura, o inverso. Ali houve uma luta entre compradores e vendedores e um dos lados ganhou (V8, 04:25).</p>
<p>O autor não opera o rompimento — isso é \"retalho\". Marca a zona, espera a saída e depois um <b>pullback de pelo menos 50% da zona</b>, e só então procura a entrada (V8, 02:11).</p>""",
  detail=[("O que é", "O intervalo (máxima e mínima, com pavios) de uma acumulação que deu origem a um movimento forte."),
    ("Diferença para o OB", "O OB é uma vela; a zona de oferta/procura é um quadrante muito maior, onde se acumularam ordens durante várias velas (V8, 04:10)."),
    ("Como se forma", "Acumulação → saída por fecho com deslocamento → pullback em direcção à zona."),
    ("Como identificar", "Marca a acumulação com Fibonacci ou Gann box e traça o 50% da zona. No ForexLab: 16 velas com amplitude ≤ 2×ATR e saída com deslocamento ≥ amplitude."),
    ("Execução directa", "Um POI acima de 50% da zona (para vendas), como o OB que quebrou estrutura; stop acima da máxima do movimento; alvo ≥ 1:3 (V8, 05:04)."),
    ("Execução com confirmação", "Na zona, desce-se ao timeframe menor e espera-se uma quebra de estrutura a favor; usa-se o OB do micro; o alvo pode ir até aos fundos anteriores (V8, 05:39–07:21)."),
    ("Relação com outros conceitos", "É o mesmo raciocínio do premium/discount (aula 2), aplicado à zona de acumulação; a execução com confirmação é o modelo macro→micro (aula 11)."),
    ("Limitações", "Acumulações bem definidas são relativamente raras: o detector do ForexLab encontrou poucas centenas em dez anos e vários instrumentos.")],
  illus=[dict(title="Zona de oferta e pullback a 50%", caption="Acumulação, saída forte para baixo e regresso à metade superior da zona.",
      d=D(SDP, SDS, [zone(61.5, 54.5, "ob", "", s_(1) - 2, None, "Zona de oferta: quadrante da acumulação."), hl(58, "eq", "50% da zona de oferta", s_(1) - 2), mark(s_(8), "bear", "saída forte", "b"), mark(s_(9), "entry", "pullback ≥ 50%"), arrow(s_(9) + 1, 52, s_(10), 26, "bear", "continuação")], seed=81))],
  steps=dict(title="Da acumulação à entrada", d=D(SDP, SDS, [dict(zone(61.5, 54.5, "ob", "acumulação", s_(1) - 2), step=1), dict(hl(58, "eq", "50%", s_(1) - 2), step=2), mark(s_(9), "entry", "entrada", step=3)], seed=81,
      steps=[dict(upto=s_(7), caption="O preço acumula: topos e fundos dentro de uma faixa estreita."), dict(upto=s_(7), caption="Marca a máxima e a mínima da acumulação: é a zona."),
             dict(upto=s_(8), caption="Saída forte para baixo. Não se vende aqui: seria vender barato (V8, 01:30)."), dict(upto=s_(9), caption="Pullback até ≥ 50% da zona: agora procura-se a venda (directa ou com confirmação)."),
             dict(upto=s_(10), caption="Continuação a favor da oferta.")])),
  compare=[dict(title="Vender no rompimento vs. no pullback", left=dict(label="No pullback ≥ 50%", verdict="ok", d=D(SDP, SDS, [zone(61.5, 54.5, "ob", "zona", s_(1) - 2), mark(s_(9), "entry", "venda")], seed=81)),
      right=dict(label="No rompimento", verdict="bad", d=D(SDP, SDS, [zone(61.5, 54.5, "ob", "zona", s_(1) - 2), mark(s_(8) - 4, "entry", "venda no rompimento", "b"), cross(s_(9), 54, "R fraco / stop")], seed=81)),
      note="V8, 01:43: \"queremos vender mais alto, não barato\".")],
  errors=[dict(title="Zona demasiado pequena", text="Marcar só uma vela da acumulação confunde a zona com um OB e desloca o 50%.", d=D(SDP, SDS, [zone(60, 58.5, "invalid", "só uma vela", 8), zone(61.5, 54.5, "ob", "zona correcta", s_(1) - 2)], seed=81)),
    dict(title="Entrar sem o pullback chegar a 50%", text="Se o pullback fica na metade inferior da zona de oferta, a localização é pior e o stop fica longe.", d=D(SDP[:-2] + [48, 24], SDS[:-2] + [5, 8], [zone(61.5, 54.5, "ob", "zona", s_(1) - 2), hl(58, "eq", "50%", s_(1) - 2), cross(s_(8) + 5, 48, "pullback curto")], seed=81))],
  checklist=["Identifiquei uma acumulação clara.", "Marquei a zona (máxima e mínima, com pavios).", "O preço saiu com força: sei se é oferta ou procura.", "Não operei o rompimento.",
             "O pullback chegou a ≥ 50% da zona.", "Escolhi entre execução directa (POI acima/abaixo de 50%) e execução com confirmação no micro."])

L17 = dict(id="L17", n=17, title="Estratégia de base: um só timeframe", short="Estrutura, POI e localização — e nada mais", level="Iniciante", minutes=30,
  tags=["estratégia", "começar do zero", "M5", "um timeframe", "estrutura", "POI", "localização", "execução directa", "backtest"],
  sources=[dict(v="V9", url=V9, t="00:55", note="as três perguntas"), dict(v="V9", url=V9, t="07:14", note="POI: OB que quebrou estrutura"), dict(v="V9", url=V9, t="10:32", note="localização")],
  intro="""<p>No V9 o autor diz o que faria se tivesse de recomeçar do zero: <b>um só timeframe</b> (M5) e uma sequência repetida até à exaustão. Quanto mais conceitos se põem no gráfico, mais fácil é justificar qualquer operação; por isso reduz as decisões a <b>três perguntas</b>:</p>
<ol><li><b>Estrutura</b> — o BOS diz se é para comprar ou vender e define o quadrante.</li><li><b>POI</b> — o Order Block que gerou a quebra de estrutura.</li><li><b>Localização</b> — o POI está do lado barato (compras) ou caro (vendas) do 50%?</li></ol>
<p>A execução é <b>directa</b> no POI, com stop no ponto protegido (\"com alguma folga\") e alvo no extremo do movimento. <b>Se o preço não chegar ao POI, não se executa.</b></p>
<div class="callout warn"><b>Adaptação do ForexLab:</b> sem dados M5, os exercícios usam M15 (avançado), M30 (intermédio) e H1 (iniciante). As regras não mudam.</div>""",
  detail=[("Estrutura", "Impulsão, correcção, impulsão a quebrar estrutura. Os fundos são protegidos, os topos fracos (numa alta). A quebra do ponto protegido é CHoCH e inverte o fluxo. Cada BOS actualiza o quadrante (V9, 01:15–07:14)."),
    ("POI", "Só Order Blocks: vela contrária antes de um movimento forte que quebrou estrutura. Ineficiência e liquidez são validações extra, mas aqui o essencial é o BOS (V9, 07:14–09:11)."),
    ("Localização", "Fibonacci ou Gann box no quadrante; abaixo de 50% = barato, acima = caro. Com duas zonas, escolhe-se a mais extrema: o R melhora muito (V9, 10:32–13:34)."),
    ("Execução", "Ordem directa no POI, sem confirmação; stop no ponto protegido com folga; alvo no extremo do movimento."),
    ("Disciplina", "Sem toque no POI não há operação. Stops fazem parte; importa ganhar mais quando se ganha do que se perde (V9, 16:30 e 18:28)."),
    ("Relação com o resto do curso", "É a versão mínima das aulas 1, 2, 10 e 13. As aulas de liquidez, confirmação no micro e indução são refinamentos que podes acrescentar depois."),
    ("Teste mecânico do ForexLab", "Aplicando estas regras a dezenas de milhares de cenários (M15–H1, 2012–2022; os cenários sobrepõem-se), o alvo foi atingido em <b>26–28%</b> dos casos. A relação mediana foi de 2,6R e o resultado médio de <b>−0,03 a −0,06R</b>, antes de custos. É simples, mas não tem vantagem demonstrada sem selecção adicional. O próprio autor recomenda fazer backtest antes de usar dinheiro real."),
    ("Limitações", "A execução directa não tem filtro de confirmação, por isso apanha também os casos em que a zona é atravessada.")],
  illus=[dict(title="As três perguntas num só gráfico", caption="Estrutura (BOS), POI (OB que gerou o BOS) e localização (abaixo de 50%).",
      d=D(IP, IS, [hl(45, "structure", "1 · BOS", 0, 8), zone(28, 21.5, "ob", "2 · POI: OB do BOS", i9(1) - 1), hl(51, "eq", "3 · 50%"), zone(51, 21.5, "discount", "barato", 0),
                   hl(27, "entry", "entrada", i9(5)), hl(19, "sl", "stop (folga)", i9(5)), hl(80, "tp", "alvo: máxima", i9(2))], seed=33, h=320))],
  steps=dict(title="A sequência, sempre igual", d=D(IP, IS, [dict(hl(45, "structure", "BOS", 0, 8), step=0), dict(zone(28, 21.5, "ob", "OB", i9(1) - 1), step=1), dict(hl(51, "eq", "50%"), step=2), dict(zone(65.5, 61, "invalid", "zona cara", i9(3) - 1), step=2), mark(i9(6), "entry", "execução", "b", step=3)], seed=33, h=320,
      steps=[dict(upto=i9(2), caption="<b>1 · Estrutura:</b> BOS de alta → só compras. Quadrante do fundo à máxima."), dict(upto=i9(2), caption="<b>2 · POI:</b> a vela de baixa antes da impulsão que quebrou a estrutura."),
             dict(upto=i9(4), caption="<b>3 · Localização:</b> o OB está abaixo de 50%. Uma zona nova acima de 50% é ignorada."), dict(upto=i9(6), caption="O preço chega ao POI: ordem directa, stop abaixo do ponto protegido, alvo na máxima."),
             dict(upto=i9(7), caption="Nem sempre corre assim — vê os exemplos reais e o teste mecânico.")])),
  compare=[dict(title="Duas zonas: barata vs. cara", left=dict(label="Zona abaixo de 50%", verdict="ok", d=D(IP, IS, [hl(51, "eq", "50%"), zone(28, 21.5, "ob", "barata", i9(1) - 1)], seed=33)),
      right=dict(label="Zona acima de 50%", verdict="bad", d=D(IP, IS, [hl(51, "eq", "50%"), zone(65.5, 61, "invalid", "cara", i9(3) - 1), cross(i9(6) - 2, 45, "R negativo / stop")], seed=33)),
      note="V9, 13:24: comprando na zona cara com stop no ponto protegido e alvo na máxima, a relação risco/retorno fica fraca ou negativa.")],
  errors=[dict(title="Encher o gráfico de conceitos", text="Com liquidez, BOS, CHoCH, FVG, OB, indução e vários timeframes ao mesmo tempo, qualquer operação parece justificada (V9, 00:33).",
      d=D(IP, IS, [hl(y, "invalid", "", 0) for y in (30, 38, 47, 55, 63, 71)] + [cross(i9(4), 70, "variáveis a mais")], seed=33)),
    dict(title="Perseguir o preço que não chegou ao POI", text="Se o preço vira antes de tocar o OB, a operação simplesmente não existe (V9, 16:30).",
      d=D([45, 22, 80, 62, 71, 40, 92], [5, 7, 4, 3, 5, 8], [zone(28, 21.5, "ob", "POI", i9(1) - 1), mark(wp([5, 7, 4, 3, 5, 8], 5), "invalid", "não tocou", "b"), cross(wp([5, 7, 4, 3, 5, 8], 6) - 2, 86, "não perseguir")], seed=33))],
  checklist=["1 · Estrutura: último BOS identificado (compra ou venda?).", "Quadrante actualizado.", "2 · POI: OB que gerou o BOS, marcado da máxima à mínima.",
             "3 · Localização: POI do lado certo do 50%.", "Ordem directa no POI; stop no ponto protegido com folga; alvo no extremo.", "Se o preço não tocar o POI, não executo."])
LESSONS += [L13, L14, L15, L16, L17]

# ================================================================== MÓDULO 0 — visão geral SMC
GS = [5, 6, 3, 2, 2, 2, 2, 2, 3, 6]; GP = [72, 40, 82, 66, 72, 61, 68, 50, 46, 58, 92]; g_ = lambda k: wp(GS, k)
GANN = [hl(72, "structure", "1 · BOS", 0, g_(2) - 1, "O BOS define a direcção e o quadrante (aulas 1 e 17)."),
        hl(61, "eq", "2 · 50%", 0, None, "Localização: compras só abaixo de 50% (aulas 2 e 9)."),
        hl(66, "liquidity", "3 · liquidez interna", g_(3), g_(7), "Stops do retalho dentro do quadrante (aulas 3 e 15)."),
        zone(47, 40.5, "ob", "4 · POI", g_(1) - 1, None, "Order Block / FVG na zona extrema (aulas 6, 13 e 14)."),
        mark(g_(8), "sweep", "5 · captura", "b", "O preço captura a liquidez e chega ao POI (aula 4)."),
        hl(55, "structure", "6 · CHoCH/MSS", g_(8), g_(9) + 1, "Confirmação no timeframe menor (aulas 5 e 11)."),
        hl(44.5, "sl", "7 · stop", g_(9)), hl(82, "tp", "7 · alvo", g_(2), None, "Stop no ponto protegido, alvo na liquidez oposta (aulas 7 e 12).")]
L0 = dict(id="L0", n=0, title="Smart Money Concepts (SMC): a estratégia em visão geral", short="A lógica do SMC e o mapa completo do curso", level="Iniciante", minutes=20,
  tags=["smc", "smart money", "smart money concepts", "estratégia", "visão geral", "institucional", "mapa", "resumo"],
  practiceAll=True,
  sources=[dict(v="V3", url="https://www.youtube.com/watch?v=Ts91YDaJCdg", t="0:00", note="estratégia do contexto ao alvo"), dict(v="V9", url="https://www.youtube.com/watch?v=XbXBG-Lmd9M", t="00:55", note="as três perguntas"),
           dict(v="V6", url="https://www.youtube.com/watch?v=RkrPbCWUIsc", t="00:12", note="liquidez e manipulação")],
  intro="""<p><b>Smart Money Concepts (SMC)</b> é a metodologia ensinada em todos os vídeos de referência. Parte de uma ideia simples: os grandes participantes (\"smart money\", bancos e instituições) movimentam volumes tão grandes que precisam de <b>contraparte</b> — e essa contraparte está nos <b>stops e ordens do retalho</b>. Por isso, antes do movimento real, o preço costuma ir buscar essa <b>liquidez</b>, e deixa no gráfico <b>pegadas</b> (Order Blocks, FVG, quebras de estrutura) que se podem ler (V3, V5, V6).</p>
<p>Esta aula junta as peças numa só estratégia e indica em que aula cada passo é aprofundado. Se estás a começar, lê-a primeiro e volta a ela sempre que precisares do mapa.</p>""",
  detail=[("A ideia central", "Liquidez é a contraparte. Quem compra num suporte põe o stop abaixo dele; esses stops são ordens de venda de que a instituição precisa para comprar. Ler o gráfico é perguntar sempre: <i>onde estão os stops?</i> (aulas 3, 4 e 15)."),
    ("Passo 1 — Estrutura", "Impulsão, correcção e <b>BOS</b> dizem quem controla o preço: com BOS de alta, só compras. O BOS define o <b>quadrante operacional</b>, os <b>pontos fortes</b> (protegidos) e os <b>pontos fracos</b> (alvos) (aulas 1, 10 e 17)."),
    ("Passo 2 — Localização", "Fibonacci ou Gann box no quadrante: compras abaixo de 50% (discount), vendas acima (premium). Zonas a meio do quadrante, do lado errado do 50%, são <b>indução</b>: armadilhas para o retalho (aulas 2 e 9)."),
    ("Passo 3 — Liquidez", "Dentro do quadrante acumula-se liquidez (IRL); nos extremos está a ERL. Topos e fundos iguais, linhas de tendência e suportes/resistências são concentrações de stops (aulas 3, 8 e 15)."),
    ("Passo 4 — Ponto de interesse (POI)", "Onde entrar: <b>Order Block</b> (vela contrária antes do deslocamento que quebrou estrutura) ou <b>FVG</b> (lacuna de três velas). O melhor POI está na <b>zona extrema</b>, por baixo da liquidez (aulas 6, 13, 14 e 16)."),
    ("Passo 5 — Captura e confirmação", "O preço captura a liquidez e chega ao POI. Duas formas de executar: <b>directa</b> no POI (V5, V8, V9) ou <b>com confirmação</b> — descer ao timeframe menor e esperar CHoCH/MSS (V1, V3, V8) (aulas 4, 5 e 11)."),
    ("Passo 6 — Gestão", "Stop além do <b>ponto protegido</b>; alvo na <b>liquidez oposta</b>: 50% do quadrante em reversões, extremo/ERL em continuações. Mínimo de 1,5R (aulas 7 e 12)."),
    ("Duas versões da estratégia", "<b>Base (um só timeframe):</b> estrutura → POI → localização → ordem directa (aula 17). <b>Completa (macro → micro):</b> contexto e POI no H4/H1, gatilho com CHoCH no M15/M1, stop no micro, alvo no macro (aulas 11 e 12)."),
    ("O que o SMC não é", "Não é uma teoria comprovada sobre o comportamento das instituições: a narrativa da \"manipulação\" é uma interpretação, não algo observável nos dados de preço. É um <b>conjunto de regras de leitura</b> do gráfico. Nos testes mecânicos do ForexLab, nenhuma versão mostrou vantagem antes de custos (alvos atingidos entre 16% e 32%, resultado médio ligeiramente negativo). Trata-o como método de estudo e treina-o com backtest antes de arriscar dinheiro.")],
  illus=[dict(title="A estratégia SMC num só gráfico", caption="Clica em cada número: a anotação indica a aula onde o passo é aprofundado.", d=D(GP, GS, GANN, seed=91, h=330))],
  steps=dict(title="A sequência completa, passo a passo", d=D(GP, GS, [dict(a, step=k) for k, a in enumerate([GANN[0], GANN[1], GANN[2], GANN[3], GANN[4], GANN[5], GANN[6]])] + [dict(GANN[7], step=6)], seed=91, h=330,
      steps=[dict(upto=g_(2), caption="<b>1 · Estrutura:</b> BOS de alta → só compras; quadrante do fundo à máxima."),
             dict(upto=g_(3), caption="<b>2 · Localização:</b> 50% traçado — compras só na metade de baixo."),
             dict(upto=g_(7), caption="<b>3 · Liquidez:</b> a correcção deixa topos e fundos internos — stops do retalho (indução)."),
             dict(upto=g_(7), caption="<b>4 · POI:</b> o Order Block extremo, abaixo de 50% e por baixo da liquidez."),
             dict(upto=g_(8), caption="<b>5 · Captura:</b> o preço limpa a liquidez interna e toca o POI."),
             dict(upto=g_(9), caption="<b>6 · Confirmação:</b> CHoCH/MSS no timeframe menor (ou execução directa, na versão de base)."),
             dict(upto=g_(10), caption="<b>7 · Gestão:</b> stop abaixo do ponto protegido, alvo na máxima do quadrante.")])),
  compare=[dict(title="Versão de base vs. versão completa", left=dict(label="Base: um timeframe, ordem directa", verdict="neu", d=D(IP, IS, [hl(45, "structure", "BOS", 0, 8), hl(51, "eq", "50%"), zone(28, 21.5, "ob", "POI", i9(1) - 1), mark(i9(6), "entry", "ordem directa", "b")], seed=33)),
      right=dict(label="Completa: macro → micro com CHoCH", verdict="neu", d=D(MP2, MS2, MICRO[:5], seed=43)),
      note="A versão de base é a recomendada pelo autor para começar (V9); a completa acrescenta filtro e melhora a relação risco/retorno (V3).")],
  errors=[dict(title="Usar todos os conceitos ao mesmo tempo", text="Com liquidez, BOS, CHoCH, FVG, OB, indução e vários timeframes no gráfico, qualquer operação parece justificada. Começa pelas três perguntas: estrutura, POI e localização (V9).",
      d=D(IP, IS, [hl(y, "invalid", "", 0) for y in (30, 38, 47, 55, 63, 71)] + [cross(i9(4), 70, "variáveis a mais")], seed=33)),
    dict(title="Acreditar que o SMC \"adivinha\" o mercado", text="As regras organizam a leitura, mas a maioria das operações não chega ao alvo. Sem gestão de risco e backtest, nenhum padrão protege a conta.",
      d=D([30, 50, 44, 62, 48, 40, 54, 36], [4, 3, 4, 4, 3, 4, 4], [mark(wp([4, 3, 4, 4, 3, 4, 4], 4), "entry", "setup \"perfeito\"", "b"), cross(wp([4, 3, 4, 4, 3, 4, 4], 5), 40, "stop")], seed=12))],
  checklist=["Estrutura: qual foi o último BOS? Compra ou venda?", "Localização: o preço está do lado certo do 50%?", "Liquidez: onde estão os stops que o mercado pode ir buscar?",
             "POI: há um Order Block/FVG extremo, por baixo (ou por cima) da liquidez?", "Confirmação: execução directa ou espero CHoCH/MSS no micro?", "Gestão: stop no ponto protegido, alvo na liquidez oposta, ≥ 1,5R?"])
LESSONS.insert(0, L0)

# ------------------------------------------------------------------ escrever
for L in LESSONS:
    L["module"] = "M0" if L["n"] == 0 else "M1" if L["n"] <= 8 else "M2" if L["n"] <= 12 else "M3" if L["n"] <= 16 else "M4"
    L["detail"] = [dict(h=h, html=t) for h, t in L["detail"]]
    for t in ("smc", "smart money"):
        if t not in L["tags"]: L["tags"].append(t)
    json.dump(L, open(f"{OUT}/content/lessons/{L['id']}.json", "w"), ensure_ascii=False, separators=(",", ":"))

ex_index = json.load(open(f"{OUT}/content/exercises/index.json"))
cnt = {}
for e in ex_index: cnt[e["lesson"]] = cnt.get(e["lesson"], 0) + 1
def mod_lessons(m): return [dict(id=L["id"], n=L["n"], title=L["title"], short=L["short"], level=L["level"], minutes=L["minutes"], tags=L["tags"], exercises=cnt.get(L["id"], 0) if not L.get("practiceAll") else len(ex_index), all=bool(L.get("practiceAll"))) for L in LESSONS if L["module"] == m]
MOD = [dict(id="M0", n=0, title="Comece aqui: Smart Money Concepts (SMC)", level="Iniciante",
            desc="O que é o SMC, a lógica da liquidez e a estratégia completa num só mapa, com a indicação da aula onde cada passo é aprofundado.",
            sources=["V3", "V6", "V9"], thumb=dict(path=GP, seg=GS, seed=91, ann=[hl(61, "eq", ""), zone(47, 40.5, "ob", "", g_(1) - 1), mark(g_(8), "sweep", "", "b")]), lessons=mod_lessons("M0")),
       dict(id="M1", n=1, title="Estrutura, Liquidez e Reversões", level="Iniciante → Avançado",
            desc="Ler a estrutura, localizar o preço no quadrante, identificar a liquidez que importa e esperar a confirmação certa antes de entrar.",
            sources=["V1", "V2"], thumb=dict(path=[70, 30, 44, 36, 42, 26, 52], seg=[5, 3, 2, 2, 2, 5], seed=4,
                ann=[hl(48, "eq", ""), mark(wp([5, 3, 2, 2, 2, 5], 5), "sweep", "", "b"), hl(40, "structure", "", 8, 18)]), lessons=mod_lessons("M1")),
       dict(id="M2", n=2, title="Indução e Modelo Macro → Micro", level="Intermédio → Avançado",
            desc="Evitar as zonas de indução, distinguir pontos fortes e fracos, e executar no timeframe menor com CHoCH, stop no micro e alvo no macro.",
            sources=["V3", "V4"], thumb=dict(path=IP, seg=IS, seed=33, ann=[hl(51, "eq", ""), zone(65.5, 61, "invalid", "", i9(3) - 1), zone(28, 21.5, "ob", "", i9(1) - 1)]), lessons=mod_lessons("M2")),
       dict(id="M3", n=3, title="Ferramentas em detalhe: OB, FVG, Liquidez e Zonas", level="Iniciante → Intermédio",
            desc="As regras de cada ferramenta tal como o autor as ensina nos vídeos de base: validar Order Blocks, executar FVG, mapear stops e usar zonas de oferta e procura. Bom complemento às aulas 3, 4 e 6.",
            sources=["V5", "V6", "V7", "V8"], thumb=dict(path=OP, seg=OS, seed=51, over=OVER, ann=[OBZ, zone(53, 51, "fvg", "", o_(3), o_(5))]), lessons=mod_lessons("M3")),
       dict(id="M4", n=4, title="Estratégia de Base: um só timeframe", level="Iniciante",
            desc="A versão mínima do método: estrutura, POI e localização num único gráfico, com execução directa. Ponto de partida recomendado pelo autor para ganhar consistência com backtest.",
            sources=["V9"], thumb=dict(path=IP, seg=IS, seed=33, ann=[hl(45, "structure", "", 0, 8), zone(28, 21.5, "ob", "", i9(1) - 1), hl(51, "eq", "")]), lessons=mod_lessons("M4"))]
PLANNED = []
json.dump(dict(modules=MOD, planned=PLANNED), open(f"{OUT}/content/modules/modules.json", "w"), ensure_ascii=False, indent=1)
print("ok", len(LESSONS))
