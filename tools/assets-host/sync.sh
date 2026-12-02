#!/usr/bin/env bash
# sync.sh — dist-heavy/ → станцията (imperia-assets, TemidaRun) + готовите .br/.gz до всеки .glb.
#   node _source/compress-heavy.mjs      # първо: assets/heavy → dist-heavy (както за R2)
#   tools/assets-host/sync.sh            # после: качване на станцията (без рестарт — Caddy чете файловете направо)
# Подменен файл със СЪЩОТО име → вдигни версията му в config.js (HV), иначе браузърите и Cloudflare пазят стария (immutable).
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/../.." && pwd); ST=dimiter@192.168.1.120; DST=imperia-assets/heavy
TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
echo "→ моделите"; rsync -a --delete --exclude '*.br' --exclude '*.gz' --exclude _report.json "$ROOT/dist-heavy/" "$ST:$DST/"
echo "→ сгъстяване (brotli 11 / gzip 9, само ако пести ≥ 3 %)"; python3 "$ROOT/tools/assets-host/precomp.py" "$ROOT/dist-heavy" "$TMP"
echo "→ .br/.gz"; rsync -a --delete --include '*/' --include '*.br' --include '*.gz' --exclude '*' "$TMP/" "$ST:$DST/"
ssh $ST "du -sh ~/$DST | cut -f1"
