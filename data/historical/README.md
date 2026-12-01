# Dados históricos

Os excertos OHLC usados pelo site estão embutidos em cada ficheiro de exercício (`content/exercises/*.json`), de exemplo (`content/examples/*.json`) e de cenário de replay (`data/scenarios/*.json`), sempre com instrumento, timeframe, fuso e fonte.

Formato de cada vela: `[tempo_unix, abertura, máxima, mínima, fecho]` — tempo na hora do servidor da fonte (≈UTC+2/UTC+3), tratado como UTC pelo gráfico.

Fonte: https://github.com/ejtraderLabs/historical-data (Apache License 2.0). Para regenerar: `tools/fetch_data.sh` e depois `python3 tools/generate.py`.
