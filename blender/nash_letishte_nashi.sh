#!/bin/bash
# ✈️ nashi_letishte (14.12): НАШИТЕ модели за летището → assets/nashi/ — за letishtenashi.js (LN_ON по подразбиране; ?nashi_pista=1 — пистите)
#   ./nash_letishte_nashi.sh            — всичко (самолетите, техниката, знаците, пистите)
#   ./nash_letishte_nashi.sh sam [име…] — само самолетите (или само изброените, напр. „sam shirok_dvumotoren“)
#   ./nash_letishte_nashi.sh pista      — само пистите/пътеките/перона/светлините (?nashi_pista=1)
# Копира от ~/3D_biblioteka (заключена — оригиналите не се пипат):
#     <име>.glb      ← <име>_web.glb (LOD0, вече meshopt)
#     <име>_lod1.glb ← <име>_lod1.glb, сгъстен тук с meshopt (само за самолетите — те са големи и ги има много)
#   Нов цивилен самолет: добави името му в SAM по-долу и един ред в PLANE_ZA (letishtenashi.js).
set -euo pipefail
cd "$(dirname "$0")"
B=~/3D_biblioteka/nashi; A=../assets/nashi
SAM="tesen_dvumotoren_v2 shirok_dvumotoren_v2 turbovitlov tovaren"   # готовите в prevozni/samoleti_civilni (тесният и широкофюзелажният — v2 с прибиращ се колесник, ТОП 14.12; регионалният турбовитлов и товарният — 14.12)
# ?nashi_pista=1 (14.12): модулите на пистата, пътеките, перона, светлините, радарът, ILS локализаторът, оградата и КПП
PISTA="pista/pista_45_prag_09 pista/pista_45_prag_27 pista/pista_45_tdz pista/pista_45_50 pista/pista_45_krai
       pateki/pateka_23_50 pateki/pateka_23_zavoj_90 pateki/pateka_23_vrazka_90 pateki/pateka_23_barz_izhod_30
       peron/peron_plocha_60 peron/peron_stoyanka_60
       svetlini/svetlina_kray_pista svetlini/svetlina_kray_pista_vgradena svetlini/svetlina_pateka_sinya svetlini/svetlina_pateka_zelena_vgradena
       svetlini/svetlini_podhod_300 svetlini/radar_letishte svetlini/ils_lokalizator svetlini/ograda_letishte_10 svetlini/kpp_portal"
MODE=${1:-all}; [ $# -gt 0 ] && shift
[ "$MODE" = sam ] && [ $# -gt 0 ] && SAM="$*"
mkdir -p $A/samoleti_civilni $A/letishte_tehnika $A/letishte_infra
if [ "$MODE" = all ] || [ "$MODE" = sam ]; then
for k in $SAM; do d=$B/prevozni/samoleti_civilni
  cp -f "$d/${k}_web.glb" "$A/samoleti_civilni/$k.glb"; node meshopt_glb.mjs "$d/${k}_lod1.glb" "$A/samoleti_civilni/${k}_lod1.glb" > /dev/null
  echo "$k: $(du -k "$A/samoleti_civilni/$k.glb" | cut -f1) KB + lod1 $(du -k "$A/samoleti_civilni/${k}_lod1.glb" | cut -f1) KB"; done
fi
if [ "$MODE" = all ]; then
for k in obsluzhvane/pozharna_letishte obsluzhvane/cisterna_gorivo obsluzhvane/ketaring_kamion patnici/avtobus_peron patnici/follow_me \
         bagazh/lentov_tovarach bagazh/vlekach_bagazh bagazh/bagazhna_kolichka bagazh/bagazhna_kolichka_pokrita; do
  cp -f "$B/prevozni/letishte/${k}_web.glb" "$A/letishte_tehnika/${k#*/}.glb"; echo "${k#*/}: $(du -k "$A/letishte_tehnika/${k#*/}.glb" | cut -f1) KB"; done
for k in vetropokazatel papi_4 ils_glisada tabela_pateka_zhalta_a_c; do
  cp -f "$B/pat_i_ulica/letishte/svetlini/${k}_web.glb" "$A/letishte_infra/$k.glb"; echo "$k: $(du -k "$A/letishte_infra/$k.glb" | cut -f1) KB"; done
fi
if [ "$MODE" = all ] || [ "$MODE" = pista ]; then
for k in $PISTA; do n=${k#*/}
  cp -f "$B/pat_i_ulica/letishte/${k}_web.glb" "$A/letishte_infra/$n.glb"; echo "$n: $(du -k "$A/letishte_infra/$n.glb" | cut -f1) KB"; done
fi
