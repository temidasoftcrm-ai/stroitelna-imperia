#!/bin/bash
# НАШИТЕ градски сгради, група gradski2 — целият ред: атлас → Blender (3 сгради, LOD0+LOD1) → meshopt → webp → assets/nashi/gradski2 (+ gradski2.json)
#   ./nash_gradski2.sh            — всичко
#   ./nash_gradski2.sh kolazh     — и колажа ден/нощ с човек за мащаб (docs/nashi_1312/gradski2_kolazh.jpg и _nosht.jpg)
# Сградите: kafene_aglovo_eu (вместо shops/cafe-corner, cafe-corner2), kafene_nisko (вместо shops/cafe-prosa), stalinska_kula (вместо blocks/stalin).
# Blender — само през kl_tezhko.sh (споделена машина, ≤ 6 GB). Нощната карта е RGBA (alpha = група за гасене) → webp с exact=True.
set -euo pipefail
cd "$(dirname "$0")"
TZ=~/Documents/Games/KletvaOtPepel/tools/kl_tezhko.sh
O=out/gradski2; DST=../assets/nashi/gradski2
mkdir -p $O/raw $DST
python3 nash_atlas_gradski2.py $O/atlas_gradski2.png $O/atlas_gradski2_nosht.png $O/atlas_gradski2.json
timeout 1200 $TZ 3 drugi_imperia_gradski2 -- blender -b --factory-startup --python nash_gradski2.py -- --atlas $O/atlas_gradski2.json --out $O/raw --jobs all --json gradski2.json | grep -E '^OK|Error' | cut -c1-200
python3 -c "
from PIL import Image
Image.open('$O/atlas_gradski2.png').convert('RGB').save('$DST/atlas_gradski2.webp', quality=90, method=6)
Image.open('$O/atlas_gradski2_nosht.png').convert('RGBA').save('$DST/atlas_gradski2_nosht.webp', quality=92, method=6, exact=True)
"
cp $O/atlas_gradski2.json $DST/
args=(); for f in $O/raw/*.glb; do args+=("$f" "$DST/$(basename "$f")"); done
node meshopt_glb.mjs "${args[@]}" > /dev/null
python3 - "$O/raw/gradski2.json" "$DST" <<'PY'
import json, os, sys
info = json.load(open(sys.argv[1])); d = sys.argv[2]
for m in info: m['kb'] = round(os.path.getsize(os.path.join(d, m['name'] + '.glb')) / 1024, 1); m['kb_lod1'] = round(os.path.getsize(os.path.join(d, m['name'] + '_lod1.glb')) / 1024, 1)
json.dump(info, open(os.path.join(d, 'gradski2.json'), 'w'), ensure_ascii=False, indent=1); print('gradski2.json:', len(info), 'сгради')
PY
if [ "${1:-}" = kolazh ]; then
  mkdir -p ../docs/nashi_1312
  timeout 1800 $TZ 3 drugi_imperia_gradski2 -- blender -b --factory-startup --python nash_gradski2_kolazh.py -- render $O/raw $O/kolazh | grep -E '^KADAR|Error' | tail -3
  python3 nash_gradski2_kolazh.py sastavi $O/kolazh $DST/gradski2.json ../docs/nashi_1312/gradski2_kolazh.jpg ../docs/nashi_1312/gradski2_kolazh_nosht.jpg
fi
