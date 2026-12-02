#!/bin/bash
# НАШИТЕ промишлени сгради и складове — целият ред: атлас → Blender (16 модела, LOD0+LOD1) → meshopt → webp → assets/nashi/promishleni (+ promishleni.json)
#   ./nash_promishleni.sh            — всичко
#   ./nash_promishleni.sh kolazh     — и колажа „старо/ново“ (blender/out/kolazh_promishleni.jpg)
# Blender — само през kl_tezhko.sh (споделена машина, ≤ 6 GB). Нощната карта е RGBA (alpha = група за гасене) → webp с exact=True.
set -euo pipefail
cd "$(dirname "$0")"
TZ=~/Documents/Games/KletvaOtPepel/tools/kl_tezhko.sh
O=out/promishleni; DST=../assets/nashi/promishleni
mkdir -p $O/raw $DST
python3 nash_atlas_promishleni.py $O/atlas_promishleni.png $O/atlas_promishleni_nosht.png $O/atlas_promishleni.json
timeout 1200 $TZ 3 drugi_imperia_promishleni -- blender -b --factory-startup --python nash_promishleni.py -- --atlas $O/atlas_promishleni.json --out $O/raw --jobs all --json promishleni.json | grep -E '^OK|Error' | cut -c1-200
python3 -c "
from PIL import Image
Image.open('$O/atlas_promishleni.png').convert('RGB').save('$DST/atlas_promishleni.webp', quality=90, method=6)
Image.open('$O/atlas_promishleni_nosht.png').convert('RGBA').save('$DST/atlas_promishleni_nosht.webp', quality=92, method=6, exact=True)
"
cp $O/atlas_promishleni.json $DST/
args=(); for f in $O/raw/*.glb; do args+=("$f" "$DST/$(basename "$f")"); done
node meshopt_glb.mjs "${args[@]}" > /dev/null
python3 - "$O/raw/promishleni.json" "$DST" <<'PY'
import json, os, sys
info = json.load(open(sys.argv[1])); d = sys.argv[2]
for m in info: m['kb'] = round(os.path.getsize(os.path.join(d, m['name'] + '.glb')) / 1024, 1); m['kb_lod1'] = round(os.path.getsize(os.path.join(d, m['name'] + '_lod1.glb')) / 1024, 1)
json.dump(info, open(os.path.join(d, 'promishleni.json'), 'w'), ensure_ascii=False, indent=1); print('promishleni.json:', len(info), 'модела')
PY
if [ "${1:-}" = kolazh ]; then
  KOLAZH_STARI=${KOLAZH_STARI:-} timeout 2400 $TZ 3 drugi_imperia_promishleni -- blender -b --factory-startup --python nash_promishleni_kolazh.py -- render $O/raw $O/kolazh | grep -E '^KADAR|Error' | tail -3
  python3 nash_promishleni_kolazh.py sastavi $O/kolazh $DST/promishleni.json out/kolazh_promishleni.jpg
fi
