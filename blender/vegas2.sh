#!/bin/bash
# ./vegas2.sh <име> ... — Вегас, част 2 (13.12.2026): атлас + модел + снимки + _web.glb + проверка.
#   Чака свободен слот (най-много 2 blender процеса на машината). Повтаря до 6 пъти (90 s пауза) при изход 137 (паметен страж)
#   или срив при снимките (напр. Vulkan без свободна видеопамет) — успех е, когато има снимката lod1_*_den.png.
cd "$(dirname "$0")"
for n in "$@"; do
  mkdir -p out/$n; python3 nash_atlas_$n.py || { echo "АТЛАС $n ГРЕШКА"; continue; }
  for t in 1 2 3 4 5 6; do
    while [ "$(ps -C blender --no-headers | wc -l)" -ge 2 ]; do sleep 15; done
    rm -f out/$n/lod1_*_den.png
    timeout 900 blender -b --factory-startup --python nash_$n.py -- --render > out/$n/log.txt 2>&1; k=$?
    ls out/$n/lod1_*_den.png >/dev/null 2>&1 && python3 vegas_prazni.py $n && break
    grep -q Traceback out/$n/log.txt && break
    echo "$n: изход $k без снимки, опит $t"; sleep 90
  done
  grep -E "^OK|Traceback|rror:" -A3 out/$n/log.txt | grep -v Vulkan | head -20
  for l in "" _lod1; do node nash_uni_pack.mjs out/$n/$n$l.glb out/$n/atlas_$n.webp out/$n/atlas_${n}_nosht.webp out/$n/$n${l}_web.glb $(grep -q "alfa=True" nash_$n.py && echo --alfa) >/dev/null; done
  node proveri_web.mjs $n
done
