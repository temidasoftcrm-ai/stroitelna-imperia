#!/bin/bash
# НАШИТЕ ЖП гари + прелезът — целият ред: атлас → Blender (5 гари + прелез, LOD0+LOD1 + bariera_*/svetlina_*) → meshopt → webp → assets/nashi/gari (+ gari.json)
#   ./nash_gari.sh            — всичко
#   ./nash_gari.sh kolazh     — и колажа „старо/ново“ (blender/out/kolazh_gari.jpg)
# Временните файлове — в $GARI_TMP (по подразбиране out/gari). Blender — само през kl_tezhko.sh (споделена машина, ≤ 6 GB).
# Нощната карта е RGBA (alpha = група за гасене) → webp с exact=True.
set -euo pipefail
cd "$(dirname "$0")"
TZ=~/Documents/Games/KletvaOtPepel/tools/kl_tezhko.sh
O=${GARI_TMP:-out/gari}; DST=../assets/nashi/gari
mkdir -p $O/raw $DST
python3 nash_atlas_gari.py $O/atlas_gari.png $O/atlas_gari_nosht.png $O/atlas_gari.json
timeout 1200 $TZ 3 drugi_imperia_gari -- blender -b --factory-startup --python nash_gari.py -- --atlas $O/atlas_gari.json --out $O/raw --jobs all --json gari.json | grep -E '^OK|Error' | cut -c1-160
python3 -c "
from PIL import Image
Image.open('$O/atlas_gari.png').convert('RGB').save('$DST/atlas_gari.webp', quality=90, method=6)
Image.open('$O/atlas_gari_nosht.png').convert('RGBA').save('$DST/atlas_gari_nosht.webp', quality=92, method=6, exact=True)
"
cp $O/atlas_gari.json $DST/
args=(); for f in $O/raw/*.glb; do args+=("$f" "$DST/$(basename "$f")"); done
node meshopt_glb.mjs "${args[@]}" > /dev/null
python3 - "$O/raw/gari.json" "$DST" <<'PY'
import json, os, sys
info = json.load(open(sys.argv[1])); d = sys.argv[2]
for m in info: m['kb'] = round(os.path.getsize(os.path.join(d, m['name'] + '.glb')) / 1024, 1); m['kb_lod1'] = round(os.path.getsize(os.path.join(d, m['name'] + '_lod1.glb')) / 1024, 1)
json.dump(info, open(os.path.join(d, 'gari.json'), 'w'), ensure_ascii=False, indent=1); print('gari.json:', len(info), 'модела')
PY
if [ "${1:-}" = kolazh ]; then
  GARI_ATL=$(realpath $O)/atlas_gari timeout 1800 $TZ 3 drugi_imperia_gari -- blender -b --factory-startup --python nash_gari_kolazh.py -- render $O/raw $O/kolazh | grep -E '^KADAR|Error' | tail -3
  python3 nash_gari_kolazh.py sastavi $O/kolazh $DST/gari.json out/kolazh_gari.jpg
fi
