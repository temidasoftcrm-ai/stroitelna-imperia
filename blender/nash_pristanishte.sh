#!/bin/bash
# НАШИТЕ пристанищни съоръжения — целият ред: атлас → Blender (6 модела, LOD0+LOD1 + подвижни части) → meshopt → webp → assets/nashi/pristanishte (+ pristanishte.json)
#   ./nash_pristanishte.sh            — всичко
#   ./nash_pristanishte.sh kolazh     — и колажа „старо/ново“ (blender/out/kolazh_pristanishte.jpg)
# Blender — само през kl_tezhko.sh (споделена машина, ≤ 6 GB). Нощната карта е RGBA (alpha = група за гасене) → webp с exact=True.
set -euo pipefail
cd "$(dirname "$0")"
TZ=~/Documents/Games/KletvaOtPepel/tools/kl_tezhko.sh
O=out/pristanishte; DST=../assets/nashi/pristanishte
mkdir -p $O/raw $DST
python3 nash_atlas_pristanishte.py $O/atlas_pristanishte.png $O/atlas_pristanishte_nosht.png $O/atlas_pristanishte.json
timeout 1200 $TZ 3 drugi_imperia_pristanishte -- blender -b --factory-startup --python nash_pristanishte.py -- --atlas $O/atlas_pristanishte.json --out $O/raw --jobs all --json pristanishte.json | grep -E '^OK|Error' | cut -c1-160
python3 -c "
from PIL import Image
Image.open('$O/atlas_pristanishte.png').convert('RGB').save('$DST/atlas_pristanishte.webp', quality=90, method=6)
Image.open('$O/atlas_pristanishte_nosht.png').convert('RGBA').save('$DST/atlas_pristanishte_nosht.webp', quality=92, method=6, exact=True)
"
cp $O/atlas_pristanishte.json $DST/
args=(); for f in $O/raw/*.glb; do args+=("$f" "$DST/$(basename "$f")"); done
node meshopt_glb.mjs "${args[@]}" > /dev/null
python3 - "$O/raw/pristanishte.json" "$DST" <<'PY'
import json, os, sys
info = json.load(open(sys.argv[1])); d = sys.argv[2]
for m in info: m['kb'] = round(os.path.getsize(os.path.join(d, m['name'] + '.glb')) / 1024, 1); m['kb_lod1'] = round(os.path.getsize(os.path.join(d, m['name'] + '_lod1.glb')) / 1024, 1)
json.dump(info, open(os.path.join(d, 'pristanishte.json'), 'w'), ensure_ascii=False, indent=1); print('pristanishte.json:', len(info), 'модела')
PY
if [ "${1:-}" = kolazh ]; then
  timeout 1800 $TZ 3 drugi_imperia_pristanishte -- blender -b --factory-startup --python nash_pristanishte_kolazh.py -- render $O/raw $O/kolazh | grep -E '^KADAR|Error' | tail -3
  python3 nash_pristanishte_kolazh.py sastavi $O/kolazh $DST/pristanishte.json out/kolazh_pristanishte.jpg
fi
