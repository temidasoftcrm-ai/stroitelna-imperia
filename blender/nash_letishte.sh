#!/bin/bash
# НАШИТЕ летищни сгради — целият ред: атлас → Blender (6 модела, LOD0+LOD1 + ръкавите rakav_*) → meshopt → webp → assets/nashi/letishte (+ letishte.json)
#   ./nash_letishte.sh            — всичко
#   ./nash_letishte.sh kolazh     — и колажа „старо/ново“ (blender/out/kolazh_letishte.jpg)
# Blender — само през kl_tezhko.sh (споделена машина, ≤ 6 GB). Нощната карта е RGBA (alpha = група за гасене) → webp с exact=True.
set -euo pipefail
cd "$(dirname "$0")"
TZ=~/Documents/Games/KletvaOtPepel/tools/kl_tezhko.sh
O=out/letishte; DST=../assets/nashi/letishte
mkdir -p $O/raw $DST
python3 nash_atlas_letishte.py $O/atlas_letishte.png $O/atlas_letishte_nosht.png $O/atlas_letishte.json
timeout 1200 $TZ 3 drugi_imperia_letishte -- blender -b --factory-startup --python nash_letishte.py -- --atlas $O/atlas_letishte.json --out $O/raw --jobs all --json letishte.json | grep -E '^OK|Error' | cut -c1-160
python3 -c "
from PIL import Image
Image.open('$O/atlas_letishte.png').convert('RGB').save('$DST/atlas_letishte.webp', quality=90, method=6)
Image.open('$O/atlas_letishte_nosht.png').convert('RGBA').save('$DST/atlas_letishte_nosht.webp', quality=92, method=6, exact=True)
"
cp $O/atlas_letishte.json $DST/
args=(); for f in $O/raw/*.glb; do args+=("$f" "$DST/$(basename "$f")"); done
node meshopt_glb.mjs "${args[@]}" > /dev/null
python3 - "$O/raw/letishte.json" "$DST" <<'PY'
import json, os, sys
info = json.load(open(sys.argv[1])); d = sys.argv[2]
for m in info: m['kb'] = round(os.path.getsize(os.path.join(d, m['name'] + '.glb')) / 1024, 1); m['kb_lod1'] = round(os.path.getsize(os.path.join(d, m['name'] + '_lod1.glb')) / 1024, 1)
json.dump(info, open(os.path.join(d, 'letishte.json'), 'w'), ensure_ascii=False, indent=1); print('letishte.json:', len(info), 'модела')
PY
if [ "${1:-}" = kolazh ]; then
  timeout 1800 $TZ 3 drugi_imperia_letishte -- blender -b --factory-startup --python nash_letishte_kolazh.py -- render $O/raw $O/kolazh | grep -E '^KADAR|Error' | tail -3
  python3 nash_letishte_kolazh.py sastavi $O/kolazh $DST/letishte.json out/kolazh_letishte.jpg
fi
