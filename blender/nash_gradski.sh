#!/bin/bash
# НАШИТЕ градски сгради — целият ред: атлас → Blender (20 сгради, LOD0+LOD1) → meshopt → webp → assets/nashi/gradski (+ gradski.json)
#   ./nash_gradski.sh            — всичко
#   ./nash_gradski.sh kolazh     — и колажа „старо/ново“ (blender/out/kolazh_gradski.jpg)
# Blender — само през kl_tezhko.sh (споделена машина, ≤ 6 GB).
set -euo pipefail
cd "$(dirname "$0")"
TZ=~/Documents/Games/KletvaOtPepel/tools/kl_tezhko.sh
O=out/gradski; DST=../assets/nashi/gradski
mkdir -p $O/raw $DST
python3 nash_atlas_gradski.py $O/atlas_gradski.png $O/atlas_gradski_nosht.png $O/atlas_gradski.json
timeout 1200 $TZ 3 drugi_imperia_gradski -- blender -b --factory-startup --python nash_gradski.py -- --atlas $O/atlas_gradski.json --out $O/raw --jobs all --json gradski.json | grep -E '^OK|Error' | cut -c1-160
python3 -c "
from PIL import Image
for a in ('atlas_gradski', 'atlas_gradski_nosht'): Image.open('$O/' + a + '.png').save('$DST/' + a + '.webp', quality=90, method=6)
"
cp $O/atlas_gradski.json $DST/
args=(); for f in $O/raw/*.glb; do args+=("$f" "$DST/$(basename "$f")"); done
node meshopt_glb.mjs "${args[@]}" > /dev/null
python3 - "$O/raw/gradski.json" "$DST" <<'EOF'
import json, os, sys
info = json.load(open(sys.argv[1])); d = sys.argv[2]
for m in info: m['kb'] = round(os.path.getsize(os.path.join(d, m['name'] + '.glb')) / 1024, 1); m['kb_lod1'] = round(os.path.getsize(os.path.join(d, m['name'] + '_lod1.glb')) / 1024, 1)
json.dump(info, open(os.path.join(d, 'gradski.json'), 'w'), ensure_ascii=False, indent=1); print('gradski.json:', len(info), 'сгради')
EOF
if [ "${1:-}" = kolazh ]; then
  timeout 1800 $TZ 3 drugi_imperia_gradski -- blender -b --factory-startup --python nash_gradski_kolazh.py -- render $O/raw $O/kolazh | grep -E '^KADAR|Error' | tail -3
  python3 nash_gradski_kolazh.py sastavi $O/kolazh $DST/gradski.json out/kolazh_gradski.jpg
fi
