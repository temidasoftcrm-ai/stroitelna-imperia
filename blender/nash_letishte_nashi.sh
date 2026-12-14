#!/bin/bash
# ✈️ nashi_letishte (14.12): НАШИТЕ модели за летището → assets/nashi/ — за ?nashi_letishte=1 (letishtenashi.js)
#   ./nash_letishte_nashi.sh — копира от ~/3D_biblioteka (заключена — оригиналите не се пипат):
#     <име>.glb      ← <име>_web.glb (LOD0, вече meshopt)
#     <име>_lod1.glb ← <име>_lod1.glb, сгъстен тук с meshopt (само за самолетите — те са големи и ги има много)
#   Нов цивилен самолет: добави името му в SAM по-долу и един ред в PLANE_ZA (letishtenashi.js).
set -euo pipefail
cd "$(dirname "$0")"
B=~/3D_biblioteka/nashi; A=../assets/nashi
SAM="tesen_dvumotoren"   # готовите в prevozni/samoleti_civilni (14.12: само тесният двумоторен)
mkdir -p $A/samoleti_civilni $A/letishte_tehnika $A/letishte_infra
for k in $SAM; do d=$B/prevozni/samoleti_civilni
  cp "$d/${k}_web.glb" "$A/samoleti_civilni/$k.glb"; node meshopt_glb.mjs "$d/${k}_lod1.glb" "$A/samoleti_civilni/${k}_lod1.glb" > /dev/null
  echo "$k: $(du -k "$A/samoleti_civilni/$k.glb" | cut -f1) KB + lod1 $(du -k "$A/samoleti_civilni/${k}_lod1.glb" | cut -f1) KB"; done
for k in obsluzhvane/pozharna_letishte obsluzhvane/cisterna_gorivo obsluzhvane/ketaring_kamion patnici/avtobus_peron patnici/follow_me \
         bagazh/lentov_tovarach bagazh/vlekach_bagazh bagazh/bagazhna_kolichka bagazh/bagazhna_kolichka_pokrita; do
  cp "$B/prevozni/letishte/${k}_web.glb" "$A/letishte_tehnika/${k#*/}.glb"; echo "${k#*/}: $(du -k "$A/letishte_tehnika/${k#*/}.glb" | cut -f1) KB"; done
for k in vetropokazatel papi_4 ils_glisada tabela_pateka_zhalta_a_c; do
  cp "$B/pat_i_ulica/letishte/svetlini/${k}_web.glb" "$A/letishte_infra/$k.glb"; echo "$k: $(du -k "$A/letishte_infra/$k.glb" | cut -f1) KB"; done
