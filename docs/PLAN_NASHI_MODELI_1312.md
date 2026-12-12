# План за неделя 13.12.2026 (след възстановяване на лимита)

## Част 1 — Строителна империя: всички модели → нашите от Темида библиотеката
Източник: ~/3D_biblioteka/nashi. Всяка смяна зад флаг (?xxx_nashi=1) → сравнение на Дъската → по подразбиране след ТОП (както tehnika_nashi, c665a0e).

1. Влакове: assets/heavy/trains (32 свалени: gp38, ave, hsw, oe-loco, вагони; trainmodels.js) → prevozni/vlakove (22).
2. ЖП инфраструктура: релси, стрелки, перони, семафори, контактна мрежа, прелези, мостове, тунели, депа → pat_i_ulica/zheleznica (90) — railx.js, station*.js, passtrains.js.
3. Автобуси: citybus.js / schoolbus.js (сега от код) → prevozni/avtobusi (14 одобрени + съвременни).
4. Дървета: assets/heavy/trees (Meshy дървета/палми, forest.glb) → priroda/darveta (114, с LOD).
5. Инциденти/пожари/наводнения: останки → prevozni/povredeni (32, вкл. _tezhka).
6. Сгради от assets/_svaleni (blocks2, sky, civic, civic2, houses2/3, hospital, hotels5, stadium, gas, office, shops, ind, port, station…) → sgradi/*, sgradi_ofis, sgradi_gari; липсващите — да се направят.
7. Уличен декор → dekor/grad (43); селски райони → zhivotni (крави, овце, коне); Route 66 → pat_i_ulica/route66 (пакет 02).
8. Останалото: heavy/cars, heavy/statues, heavy/gear, heavy/lm, _svaleni/cars, koli — провери кое още е свалено/Meshy и смени.

## Част 2 — Империя: Война (~/Documents/Games/Imperia war)
1. Нови наши модели: танкове и военна техника (БТР/БМП, артилерия, ПВО, камиони, хеликоптери/самолети по нуждите на играта) — в Blender по общия стандарт (лист-задание, LOD0/LOD1, мащаб), одобрение на Дъската, заключване, библиотеката (prevozni/voenni или bronya).
2. Смяна на сегашните модели в играта с новите (флаг → Дъска → по подразбиране).

Ограничения: най-много 2 Blender процеса, винаги --background; комитове на малки стъпки; „Проекти“ обновени.
