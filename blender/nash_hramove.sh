#!/bin/bash
# НАШИТЕ храмове — целият ред: атлас → Blender (6 храма, LOD0+LOD1) → meshopt → webp → assets/nashi/hramove (+ hramove.json)
#   ./nash_hramove.sh            — всичко
#   ./nash_hramove.sh kolazh     — и колажа „свалени / наши“ (blender/out/kolazh_hramove.jpg)
# Blender — само през kl_tezhko.sh (споделена машина, ≤ 6 GB). SEED=N ./nash_hramove.sh — друг сийд.
set -euo pipefail
cd "$(dirname "$0")"
TZ=~/Documents/Games/KletvaOtPepel/tools/kl_tezhko.sh
O=out/hramove; DST=../assets/nashi/hramove; SEED=${SEED:-0}
mkdir -p $O/raw $DST
python3 nash_atlas_hramove.py $O/atlas_hramove.png $O/atlas_hramove_nosht.png $O/atlas_hramove.json
timeout 900 $TZ 3 drugi_imperia_hramove -- blender -b --factory-startup --python nash_hramove.py -- $O/atlas_hramove.json $O/raw all --seed $SEED | grep -E '^OK|Error' | cut -c1-200
python3 -c "
from PIL import Image
Image.open('$O/atlas_hramove.png').save('$DST/atlas_hramove.webp', quality=90, method=6)
Image.open('$O/atlas_hramove_nosht.png').save('$DST/atlas_hramove_nosht.webp', quality=92, method=6, exact=True)   # RGBA: алфата = групата за гасене
"
args=(); for f in $O/raw/*.glb; do args+=("$f" "$DST/$(basename "$f")"); done
node meshopt_glb.mjs "${args[@]}" > /dev/null
python3 - "$O/raw/hramove.json" "$DST" <<'PY'
import json, os, sys
info = json.load(open(sys.argv[1])); d = sys.argv[2]
for m in info:
    m.pop('min_y', None); m['kb'] = round(os.path.getsize(os.path.join(d, m['name'] + '.glb')) / 1024, 1); m['kb_lod1'] = round(os.path.getsize(os.path.join(d, m['name'] + '_lod1.glb')) / 1024, 1)
json.dump(info, open(os.path.join(d, 'hramove.json'), 'w'), ensure_ascii=False, indent=1); print('hramove.json:', len(info), 'храма')
PY
if [ "${1:-}" = kolazh ]; then
  H=../assets/heavy/churches; mkdir -p $O/svaleni
  node razkompresiraj_glb.mjs $H/boyana.glb $O/svaleni/boyana.glb $H/bojidarkn.glb $O/svaleni/bojidarkn.glb $H/karelian.glb $O/svaleni/karelian.glb > /dev/null
  (cd $O && timeout 900 $TZ 3 drugi_imperia_hramove -- blender -b --factory-startup --python ../../nash_hramove_render.py -- rend_old svaleni/boyana.glb svaleni/bojidarkn.glb svaleni/karelian.glb | grep -E '^REND|Error' | cut -c1-160)
  (cd $O && timeout 900 $TZ 3 drugi_imperia_hramove -- blender -b --factory-startup --python ../../nash_hramove_render.py -- rend --atlas atlas_hramove $(for f in raw/*.glb; do case $f in *_lod1.glb) ;; *) echo $f;; esac; done) | grep -E '^REND|Error' | cut -c1-160)
  python3 nash_hramove_kolazh.py $O/rend_old $O/rend $O/rend_old/info.json $DST/hramove.json $H $DST out/kolazh_hramove.jpg
fi
