#!/bin/bash
# НАШИТЕ обществени сгради — целият ред: атлас → Blender (18 сгради, LOD0+LOD1) → meshopt → webp → assets/nashi/obshtestveni (+ obshtestveni.json)
#   ./nash_obshtestveni.sh            — всичко
#   ./nash_obshtestveni.sh kolazh     — и колажа „старо/ново“ (blender/out/kolazh_obshtestveni.jpg)
# Blender — само през kl_tezhko.sh (споделена машина, ≤ 6 GB). Нощната карта е RGBA (alpha = група за гасене) → webp с exact=True.
set -euo pipefail
cd "$(dirname "$0")"
TZ=~/Documents/Games/KletvaOtPepel/tools/kl_tezhko.sh
O=out/obshtestveni; DST=../assets/nashi/obshtestveni
mkdir -p $O/raw $DST
python3 nash_atlas_obshtestveni.py $O/atlas_obshtestveni.png $O/atlas_obshtestveni_nosht.png $O/atlas_obshtestveni.json
timeout 1200 $TZ 3 drugi_imperia_obshtestveni -- blender -b --factory-startup --python nash_obshtestveni.py -- --atlas $O/atlas_obshtestveni.json --out $O/raw --jobs all --json obshtestveni.json | grep -E '^OK|Error' | cut -c1-160
python3 -c "
from PIL import Image
Image.open('$O/atlas_obshtestveni.png').convert('RGB').save('$DST/atlas_obshtestveni.webp', quality=90, method=6)
Image.open('$O/atlas_obshtestveni_nosht.png').convert('RGBA').save('$DST/atlas_obshtestveni_nosht.webp', quality=92, method=6, exact=True)
"
cp $O/atlas_obshtestveni.json $DST/
args=(); for f in $O/raw/*.glb; do args+=("$f" "$DST/$(basename "$f")"); done
node meshopt_glb.mjs "${args[@]}" > /dev/null
python3 - "$O/raw/obshtestveni.json" "$DST" <<'PY'
import json, os, sys
info = json.load(open(sys.argv[1])); d = sys.argv[2]
for m in info: m['kb'] = round(os.path.getsize(os.path.join(d, m['name'] + '.glb')) / 1024, 1); m['kb_lod1'] = round(os.path.getsize(os.path.join(d, m['name'] + '_lod1.glb')) / 1024, 1)
json.dump(info, open(os.path.join(d, 'obshtestveni.json'), 'w'), ensure_ascii=False, indent=1); print('obshtestveni.json:', len(info), 'сгради')
PY
if [ "${1:-}" = kolazh ]; then
  timeout 1800 $TZ 3 drugi_imperia_obshtestveni -- blender -b --factory-startup --python nash_obshtestveni_kolazh.py -- render $O/raw $O/kolazh | grep -E '^KADAR|Error' | tail -3
  python3 nash_obshtestveni_kolazh.py sastavi $O/kolazh $DST/obshtestveni.json out/kolazh_obshtestveni.jpg
fi
