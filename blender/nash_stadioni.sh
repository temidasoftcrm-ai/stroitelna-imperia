#!/bin/bash
# НАШИТЕ стадиони — целият ред: атлас → Blender (3 стадиона, LOD0+LOD1 + prozhektor_*) → meshopt → webp → assets/nashi/stadioni (+ stadioni.json)
#   ./nash_stadioni.sh            — всичко
#   ./nash_stadioni.sh kolazh     — и колажа „старо/ново“ (blender/out/kolazh_stadioni.jpg)
# Blender — само през kl_tezhko.sh (споделена машина, ≤ 6 GB). Нощната карта е RGBA (alpha = група за гасене) → webp с exact=True.
set -euo pipefail
cd "$(dirname "$0")"
TZ=~/Documents/Games/KletvaOtPepel/tools/kl_tezhko.sh
O=out/stadioni; DST=../assets/nashi/stadioni
mkdir -p $O/raw $DST
python3 nash_atlas_stadioni.py $O/atlas_stadioni.png $O/atlas_stadioni_nosht.png $O/atlas_stadioni.json
timeout 1200 $TZ 3 drugi_imperia_stadioni -- blender -b --factory-startup --python nash_stadioni.py -- --atlas $O/atlas_stadioni.json --out $O/raw --jobs all --json stadioni.json | grep -E '^OK|Error' | cut -c1-160
python3 -c "
from PIL import Image
Image.open('$O/atlas_stadioni.png').convert('RGB').save('$DST/atlas_stadioni.webp', quality=90, method=6)
Image.open('$O/atlas_stadioni_nosht.png').convert('RGBA').save('$DST/atlas_stadioni_nosht.webp', quality=92, method=6, exact=True)
"
cp $O/atlas_stadioni.json $DST/
args=(); for f in $O/raw/*.glb; do args+=("$f" "$DST/$(basename "$f")"); done
node meshopt_glb.mjs "${args[@]}" > /dev/null
python3 - "$O/raw/stadioni.json" "$DST" <<'PY'
import json, os, sys
info = json.load(open(sys.argv[1])); d = sys.argv[2]
for m in info: m['kb'] = round(os.path.getsize(os.path.join(d, m['name'] + '.glb')) / 1024, 1); m['kb_lod1'] = round(os.path.getsize(os.path.join(d, m['name'] + '_lod1.glb')) / 1024, 1)
json.dump(info, open(os.path.join(d, 'stadioni.json'), 'w'), ensure_ascii=False, indent=1); print('stadioni.json:', len(info), 'стадиона')
PY
if [ "${1:-}" = kolazh ]; then
  timeout 1800 $TZ 3 drugi_imperia_stadioni -- blender -b --factory-startup --python nash_stadioni_kolazh.py -- render $O/raw $O/kolazh | grep -E '^KADAR|Error' | tail -3
  python3 nash_stadioni_kolazh.py sastavi $O/kolazh $DST/stadioni.json out/kolazh_stadioni.jpg
fi
