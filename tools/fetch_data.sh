#!/usr/bin/env bash
# Descarrega os CSV de ejtraderLabs/historical-data (Apache-2.0) para raw_data/ (fora do site publicado).
set -euo pipefail
cd "$(dirname "$0")/.."
for s in EURUSD GBPUSD USDJPY USDCHF AUDUSD USDCAD XAUUSD; do
  mkdir -p "raw_data/$s"
  for tf in m15 m30 h1 h4 d1; do
    curl -sL -o "raw_data/$s/$s$tf.csv" "https://raw.githubusercontent.com/ejtraderLabs/historical-data/main/$s/$s$tf.csv"
  done
done
echo "Dados em raw_data/ — acrescenta raw_data/ e events.pkl ao .gitignore."
