#!/bin/bash
# НАШИТЕ съвременни коли за трафика (koli_nashi/savremenni, одобрени 8.12 v3) → assets/nashi/savremenni/np_sv_<име>.glb
#   ./nash_savremenni_tr.sh        — трите коли (+ прегледи в out/savremenni/*_a.png, *_b.png)
# Входът — КОПИЯ на _lod1.glb в out/savremenni/src (оригиналите в ~/3D_biblioteka не се пипат). Blender — само през kl_tezhko.sh.
set -euo pipefail
cd "$(dirname "$0")"
TZ=~/Documents/Games/KletvaOtPepel/tools/kl_tezhko.sh
SV=~/3D_biblioteka/nashi/prevozni/koli/savremenni   # окончателните (8.12: прибрани огледала, поправена решетка)
O=out/savremenni; DST=../assets/nashi/savremenni
mkdir -p $O/src $DST
for k in lira19 orbita22 kremen22; do
  cp "$SV/$k/${k}_lod1.glb" $O/src/
  timeout 600 $TZ blender drugi_imperia_sv_$k -- blender -b --factory-startup --python nash_savremenni_tr.py -- "$O/src/${k}_lod1.glb" "$O/np_sv_$k.glb" "$O/$k.png" 2>&1 | grep -E '^OK|^PNG|Error|Traceback|line [0-9]' | cut -c1-400
  node meshopt_glb.mjs "$O/np_sv_$k.glb" "$DST/np_sv_$k.glb" > /dev/null
  echo "$k: $(du -k "$O/src/${k}_lod1.glb" | cut -f1) KB → $(du -k "$DST/np_sv_$k.glb" | cut -f1) KB"
done
