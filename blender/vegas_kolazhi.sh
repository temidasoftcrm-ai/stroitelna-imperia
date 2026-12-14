#!/bin/bash
# Колажите на Вегас, част 2 (13.12.2026): по един на сграда (out/<име>/<име>_kolazh.jpg) + out/vegas_A.jpg и out/vegas_B.jpg.
cd "$(dirname "$0")"
k() { n=$1; ime=$2; po=$3; det=$4; dl=$5; ch=${6:-otgore_den:отгоре}; python3 uni_kolazh.py $n "cyala_den:„$ime“ (по $po) — ден" "cyala_nosht:нощ" "$det:$dl" "$ch" --shir; }
k luxor "Obsidian Pyramid" Luxor sfinks_den "сфинксът и входът" "luch_nosht:лъчът (отделен възел)"
k venetian "The Gondolier" "The Venetian" kanal_den "каналът и дворецът"
k paris "Belle Époque" "Paris Las Vegas" arka_den "арката и фасадата" "kula_nosht:кулата нощем"
k stratosphere "Skyneedle" "The STRAT" kapsula_den "капсулата и атракциите"
k nyny "Liberty Heights" "New York-New York" statuya_den "статуята и пристанището"
k excalibur "Camelot Castle" Excalibur zamak_den "замъкът"
k mandalay_bay "Golden Lotus" "Mandalay Bay" vhod_den "входът"
k flamingo "Pink Heron" Flamingo rotonda_den "ротондата с перата"
k mirage "Volcano Palms" "The Mirage" vulkan_den "вулканът" "vulkan_nosht:вулканът нощем"
k treasure_island "Corsair Cove" "Treasure Island" laguna_den "лагуната с корабите"
k circus_circus "Big Top" "Circus Circus" shatra_den "шатрата"
k cosmopolitan "Metropolitan" "The Cosmopolitan" blizo_den "кулите и LED колоната"
k aria "Crescendo" ARIA blizo_den "извитите кули"
k linq "Promenade & Sky Wheel" "The LINQ + High Roller" kolelo_den "колелото" "aleya_den:алеята"
k sphere "The Orb" Sphere blizo_den "LED сферата" "zad_nosht:нощем отзад"
python3 uni_kolazh.py welcome_znak "lice_den:„WELCOME TO FABULOUS STRIP CITY“ — ден" "lice_nosht:нощ" "zad_den:гърбът" "otgore_den:отгоре" --shir
python3 vegas_kolazh.py vegas_A.jpg "luxor/cyala_den:Obsidian Pyramid" "luxor/luch_nosht:нощ" "venetian/cyala_den:The Gondolier" "venetian/cyala_nosht:нощ" \
  "paris/cyala_den:Belle Époque" "paris/cyala_nosht:нощ" "stratosphere/cyala_den:Skyneedle" "stratosphere/cyala_nosht:нощ" "nyny/cyala_den:Liberty Heights" "nyny/cyala_nosht:нощ" \
  "luxor/sfinks_den:сфинксът" "paris/kula_nosht:кулата нощем"
python3 vegas_kolazh.py vegas_B.jpg "excalibur/cyala_den:Camelot Castle" "excalibur/cyala_nosht:нощ" "mandalay_bay/cyala_den:Golden Lotus" "mandalay_bay/cyala_nosht:нощ" \
  "flamingo/cyala_den:Pink Heron" "flamingo/cyala_nosht:нощ" "mirage/cyala_den:Volcano Palms" "mirage/vulkan_nosht:нощ" "treasure_island/cyala_den:Corsair Cove" "treasure_island/cyala_nosht:нощ" \
  "circus_circus/cyala_den:Big Top" "circus_circus/cyala_nosht:нощ" "cosmopolitan/cyala_den:Metropolitan" "cosmopolitan/cyala_nosht:нощ" "aria/cyala_den:Crescendo" "aria/cyala_nosht:нощ" \
  "linq/cyala_den:Promenade & Sky Wheel" "linq/kolelo_nosht:нощ" "sphere/cyala_den:The Orb" "sphere/cyala_nosht:нощ" "welcome_znak/lice_den:Welcome to Fabulous Strip City" "welcome_znak/lice_nosht:нощ"
