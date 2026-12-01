# ForexLab — Learn. Analyse. Practice.

Plataforma educativa e estática de estudo do mercado Forex. Tem quatro áreas: **Início** (biblioteca), **Aulas**, **Exercícios** e **Market Replay**. Não tem backend, contas nem serviços pagos, e funciona integralmente no GitHub Pages.

> Finalidade exclusivamente educativa. Resultados históricos não garantem resultados futuros.

## Estado actual — currículo completo (V1–V9)

| Componente | Conteúdo |
|---|---|
| Módulo 0 — Comece aqui: SMC | 1 aula de visão geral: a lógica do Smart Money Concepts e a estratégia completa, com ligação às aulas de cada passo |
| Módulo 1 — Estrutura, Liquidez e Reversões | 8 aulas completas (secções 6.1–6.10), baseadas nos vídeos V1 e V2 |
| Ilustrações conceptuais | SVG interactivo: anotações on/off, passo a passo, dicas ao clicar, ampliar |
| Exemplos históricos reais | 6 por aula (bem-sucedidos, malsucedidos, sem confirmação), antes/depois, original/anotado |
| Módulo 2 — Indução e Modelo Macro → Micro | 4 aulas (V3, V4): zona interna vs. extrema, pontos fortes/fracos, H4→M15 com CHoCH, stop no micro e alvo no macro |
| Módulo 3 — Ferramentas em detalhe | 4 aulas (V5–V8): regras do Order Block, FVG do V7, mapa da liquidez, oferta e procura |
| Módulo 4 — Estratégia de base | 1 aula (V9): estrutura, POI e localização num só timeframe |
| Exercícios | 509 com dados reais, incluindo 60 multi-timeframe com gráfico H4 sincronizado (Módulo 1: 239 (≈10 iniciante / 10 intermédio / 10 avançado por aula): identificação visual, níveis, zonas, análise de cenário e simulação de operação, com correcção visual) |
| Market Replay | 14 cenários M15 (7 instrumentos), M30/H1/H4 agregados só com velas já reveladas, desenhos, ordens simuladas |
| Progresso | LocalStorage: aulas, última aula, exercícios, simulações, tema; exportar/importar/reiniciar |

Os nove vídeos de referência estão cobertos. As contradições entre vídeos estão explicadas nas aulas e no registo de fontes.

## Publicar no GitHub Pages

1. Cria um repositório (ex.: `forexlab`) e envia o conteúdo desta pasta para a raiz do ramo `main`.
2. Em **Settings → Pages**, escolhe *Deploy from a branch*, ramo `main`, pasta `/ (root)`.
3. O site fica em `https://<utilizador>.github.io/forexlab/`. Todos os caminhos são relativos e o ficheiro `.nojekyll` desactiva o Jekyll.

Para pré-visualizar localmente: `python3 -m http.server 8000` nesta pasta e abre `http://localhost:8000`. Abrir os ficheiros directamente (`file://`) não funciona, porque os conteúdos são carregados por `fetch`.

## Estrutura

```
index.html · aulas.html · exercicios.html · replay.html
assets/css/style.css
assets/js/core.js        progresso, tema, navegação, fontes
assets/js/diagram.js     ilustrações SVG esquemáticas
assets/js/fxchart.js     gráfico (Lightweight Charts) + camada de anotações e ferramentas
assets/js/{home,lesson,exercises,replay}.js
assets/js/lib/           Lightweight Charts 4.2.3 (Apache-2.0), versão fixada
content/modules/modules.json
content/lessons/L*.json      aulas
content/examples/L*.json     exemplos históricos por aula
content/exercises/*.json     um ficheiro por exercício + index.json
data/scenarios/*.json        cenários de Market Replay + index.json
data/sources/                registo de fontes, critérios e notas das transcrições
tools/                       scripts que geram aulas, exemplos, exercícios e cenários
```

## Actualizar conteúdos

- **Texto e ilustrações de uma aula:** edita `tools/lessons.py` e corre `python3 tools/lessons.py .`. Os diagramas descrevem-se com pontos de passagem (`path`), velas por segmento (`seg`) e anotações (`hl`, `zone`, `mark`, `arrow`, `cross`, `text`), com `step` opcional para o passo a passo.
- **Nova aula:** acrescenta o dicionário em `tools/lessons.py`. A página de aulas e o catálogo actualizam-se a partir de `modules.json`.
- **Exercícios, exemplos e replay:** `tools/fetch_data.sh` (descarrega os CSV para `raw_data/`, fora do site), depois `python3 tools/generate.py` (Módulo 1) `python3 tools/generate2.py` (Módulo 2) e `python3 tools/generate3.py` (Módulos 3–4). A geração é determinística (semente fixa) e regista os critérios em cada ficheiro.

## Fontes e critérios

Ver `data/sources/sources.json` (também acessível no rodapé do site, em *Fontes e critérios*) e as notas das transcrições em `data/sources/v1_*.md` e `v2_*.md`.

- Vídeos: canal *Toni | HackTrading* (V1 `X3by2iQsFfo`, V2 `00zgKjNrguM`, V3 `Ts91YDaJCdg`, V4 `BSVGSgPZYUM`, V5 `y_NVJpcRpF8`, V6 `RkrPbCWUIsc`, V7 `hDAJW8nMdtw`, V8 `g3kcQi9G9Ak`, V9 `XbXBG-Lmd9M`).
- Dados: [ejtraderLabs/historical-data](https://github.com/ejtraderLabs/historical-data), Apache-2.0. Abrangem Nov/2012–Mar/2022 em M15–D1. Não incluem NZD/USD, M1 nem M5. A hora é a do servidor da corretora de origem (≈UTC+2/+3).
- As marcações de referência vêm de regras determinísticas documentadas. Os exercícios aceitam pequenas diferenças dentro de tolerâncias e não avaliam pelo resultado posterior do preço.
- Teste mecânico (sem custos): Módulo 1, alvo em 29,8%, ≈ −0,02R/operação; Módulo 2 (H4→M15), alvo em 16,0%, relação mediana 5,3R, ≈ −0,14R/operação; FVG do V7, alvo em ≈32%; estratégia do V9, alvo em 26–28%, ≈ −0,03 a −0,06R/operação. Isto é apresentado nas aulas como limitação.
