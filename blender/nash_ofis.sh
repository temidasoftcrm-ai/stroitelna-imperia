#!/bin/bash
# НАШИЯТ офис на фирмата по нива 1–10 — целият ред: атлас → Blender (ofis_l1…l10, LOD0+LOD1, avia_*, koruna) → meshopt → webp → assets/nashi/ofis (+ ofis.json)
#   ./nash_ofis.sh            — всичко
#   ./nash_ofis.sh kolazh     — и колажа „свалени/наши“ (blender/out/kolazh_ofis.jpg)
# Blender — само през kl_tezhko.sh (споделена машина, ≤ 6 GB). Нощната карта е RGBA (alpha = група за гасене) → webp с exact=True.
# Заменят assets/heavy/office/office-l1…l10 (game.js OFFICE2, флаг office-levels2) — zamenya в ofis.json е ПО ФАЙЛА (ниво 4 → office-l5, ниво 5 → office-l4).
set -euo pipefail
cd "$(dirname "$0")"
TZ=~/Documents/Games/KletvaOtPepel/tools/kl_tezhko.sh
O=out/ofis; DST=../assets/nashi/ofis
mkdir -p $O/raw $DST
python3 nash_atlas_ofis_firma.py $O/atlas_ofis.png $O/atlas_ofis_nosht.png $O/atlas_ofis.json
timeout 1200 $TZ 3 drugi_imperia_ofis -- blender -b --factory-startup --python nash_ofis.py -- --atlas $O/atlas_ofis.json --out $O/raw --jobs all --json ofis.json | grep -E '^OK|Error' | cut -c1-160
python3 -c "
from PIL import Image
Image.open('$O/atlas_ofis.png').convert('RGB').save('$DST/atlas_ofis.webp', quality=90, method=6)
Image.open('$O/atlas_ofis_nosht.png').convert('RGBA').save('$DST/atlas_ofis_nosht.webp', quality=92, method=6, exact=True)
"
cp $O/atlas_ofis.json $DST/
args=(); for f in $O/raw/*.glb; do args+=("$f" "$DST/$(basename "$f")"); done
node meshopt_glb.mjs "${args[@]}" > /dev/null
python3 - "$O/raw/ofis.json" "$DST" <<'PY'
import json, os, sys
info = json.load(open(sys.argv[1])); d = sys.argv[2]
for m in info: m['kb'] = round(os.path.getsize(os.path.join(d, m['name'] + '.glb')) / 1024, 1); m['kb_lod1'] = round(os.path.getsize(os.path.join(d, m['name'] + '_lod1.glb')) / 1024, 1)
json.dump(info, open(os.path.join(d, 'ofis.json'), 'w'), ensure_ascii=False, indent=1); print('ofis.json:', len(info), 'нива')
PY
if [ "${1:-}" = kolazh ]; then
  timeout 1800 $TZ 3 drugi_imperia_ofis -- blender -b --factory-startup --python nash_ofis_kolazh.py -- render $O/raw $O/kolazh | grep -E '^KADAR|Error' | tail -3
  python3 nash_ofis_kolazh.py sastavi $O/kolazh $DST/ofis.json out/kolazh_ofis.jpg
fi
