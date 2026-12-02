#!/bin/bash
# НАШИТЕ хотели и курорти — целият ред: атлас → Blender (8 сгради, LOD0+LOD1) → meshopt → webp → assets/nashi/hoteli (+ hoteli.json)
#   ./nash_hoteli.sh            — всичко
#   ./nash_hoteli.sh kolazh     — и колажа „старо/ново“ (blender/out/kolazh_hoteli.jpg)
# Временните файлове — в $HOT (по подразбиране out/hoteli). Blender — само през kl_tezhko.sh (споделена машина, ≤ 6 GB).
# Нощната карта е RGBA (alpha = група за гасене) → webp с exact=True.
set -euo pipefail
cd "$(dirname "$0")"
TZ=~/Documents/Games/KletvaOtPepel/tools/kl_tezhko.sh
O=${HOT:-out/hoteli}; DST=../assets/nashi/hoteli
mkdir -p $O/raw $DST
python3 nash_atlas_hoteli.py $O/atlas_hoteli.png $O/atlas_hoteli_nosht.png $O/atlas_hoteli.json
timeout 1200 $TZ 3 drugi_imperia_hoteli -- blender -b --factory-startup --python nash_hoteli.py -- --atlas $O/atlas_hoteli.json --out $O/raw --jobs all --json hoteli.json | grep -E '^OK|Error' | cut -c1-160
python3 -c "
from PIL import Image
Image.open('$O/atlas_hoteli.png').convert('RGB').save('$DST/atlas_hoteli.webp', quality=90, method=6)
Image.open('$O/atlas_hoteli_nosht.png').convert('RGBA').save('$DST/atlas_hoteli_nosht.webp', quality=92, method=6, exact=True)
"
cp $O/atlas_hoteli.json $DST/
args=(); for f in $O/raw/*.glb; do args+=("$f" "$DST/$(basename "$f")"); done
node meshopt_glb.mjs "${args[@]}" > /dev/null
python3 - "$O/raw/hoteli.json" "$DST" <<'PY'
import json, os, sys
info = json.load(open(sys.argv[1])); d = sys.argv[2]
for m in info: m['kb'] = round(os.path.getsize(os.path.join(d, m['name'] + '.glb')) / 1024, 1); m['kb_lod1'] = round(os.path.getsize(os.path.join(d, m['name'] + '_lod1.glb')) / 1024, 1)
json.dump(info, open(os.path.join(d, 'hoteli.json'), 'w'), ensure_ascii=False, indent=1); print('hoteli.json:', len(info), 'сгради')
PY
if [ "${1:-}" = kolazh ]; then
  rm -f $O/kolazh/n_*.png
  timeout 1800 $TZ 3 drugi_imperia_hoteli -- blender -b --factory-startup --python nash_hoteli_kolazh.py -- render $O/raw $O/kolazh $O/atlas_hoteli | grep -E '^KADAR|Error' | tail -3
  python3 nash_hoteli_kolazh.py sastavi $O/kolazh $DST/hoteli.json out/kolazh_hoteli.jpg
fi
