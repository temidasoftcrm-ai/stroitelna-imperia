#!/bin/bash
# НАШАТА строителна техника (одобрена 8.12) + пожарната → assets/nashi/tehnika/ — за ?tehnika_nashi=1 (tehnikanashi.js)
#   ./nash_tehnika.sh   — копира от ~/3D_biblioteka (оригиналите не се пипат):
#     <име>.glb      ← <име>_web.glb (lod1, вече meshopt) — раздвижената машина на строежа (клиповете)
#     <име>_l2.glb   ← <име>_lod2.glb, сгъстен тук с meshopt — неподвижните копия (магистрали, ЖП, събаряне, трафик);
#     автовозът и пожарната — само _l2 (трафик), бетоновозът — само раздвиженият
set -euo pipefail
cd "$(dirname "$0")"
B=~/3D_biblioteka/nashi/prevozni; DST=../assets/nashi/tehnika
mkdir -p $DST
for k in bager22 avtokran24 valyak23 buldozer23 greider23 samosval24 betonovoz24 tovarach23 bagertovarach23 avtovoz24 sluzhebni/pozharna24; do
  case $k in sluzhebni/*) d=$B/$k; k=${k#*/};; *) d=$B/tehnika/$k;; esac
  case $k in avtovoz24|pozharna24) ;; *) cp "$d/${k}_web.glb" "$DST/$k.glb"; echo "$k: web $(du -k "$DST/$k.glb" | cut -f1) KB";; esac   # в трафика — само lod2
  [ $k = betonovoz24 ] && continue   # бетоновозът е само на строежа (раздвижен)
  node meshopt_glb.mjs "$d/${k}_lod2.glb" "$DST/${k}_l2.glb" > /dev/null
  echo "$k: lod2 $(du -k "$d/${k}_lod2.glb" | cut -f1) → $(du -k "$DST/${k}_l2.glb" | cut -f1) KB"
done
