# assets/_svaleni — свалените модели, заменени с наши (извън зареждането по подразбиране)

Решение на потребителя (1.12.2026): когато наш заместник е одобрен, той става по подразбиране, а сваленият тежък GLB се мести тук
(НЕ се трие — окончателното махане е „накрая“, с потребителя). Играта ги зарежда оттук само с флага за старото.

| файл | заменен с | връщане за проба | одобрено |
|---|---|---|---|
| street/lamps-pack.glb (8 лампи, 6 807 △) | 51 наши лампи — blender/nash_lampi.py | `?nashi_ulica=0` | 1.12.2026 |
| street/lamp-classic.glb (3 986 △) | наши исторически лампи — nash_lampi.py | `?nashi_ulica=0` | 1.12.2026 |
| street/tlight.glb (2 455 △) | 10 наши светофара + 3 пешеходни — nash_svetofari.py | `?nashi_ulica=0` | 1.12.2026 |
| roads/road-straight, road-bend, road-intersection, road-crossroad (Kenney, 44–260 △) | наши пътни парчета — nash_pat.py | `?nashi_pat=0` | 1.12.2026 |
| highway/road-straight-barrier, bridge-pillar-wide, road-bridge (Kenney) | платно с мантинели, колона, мост (надлезите) — nash_pat.py | `?nashi_pat=0` | 1.12.2026 |
| boats/sf-container.glb (11 098 △) | наш контейнер 20' — nash_kontejner.py (пристанище + фургон на строежа) | `?nashi_bryag=0` | 1.12.2026 |
| highway/hw-gantry.glb | наш портал — nash_znaci.py (hw_portal) | `?nashi_ulica=0` | 1.12.2026 |
| gas/gas-big.glb (12 999 △), gas/gas-green.glb (11 916 △), gas/gas-lowpoly.glb (3 498 △) | наши бензиностанции IMPERIA/SOKOL PETROL, варианти 0, 2, 3 — nash_benzinostancia.py (+ атлас nash_atlas_tyrg.py) | `?nashi_sgradi2=0` | 1.12.2026 |
| gas/gas-hw2.glb (60 354 △) | наша магистрална бензиностанция, вариант 4 (навес и паркинг за камиони) — nash_benzinostancia.py | `?nashi_sgradi2=0` | 1.12.2026 |
| shops/shop-petrol.glb (5 537 △) | наша малка бензиностанция, вариант 1 — nash_benzinostancia.py | `?nashi_sgradi2=0` | 1.12.2026 |
| shops/shop-24.glb (≈40 000 △) | наш НОН-СТОП 24/7 (magazin 4) — nash_tyrg_sgradi.py (+ атлас nash_atlas_tyrg2.py) | `?nashi_tyrg=0` | 1.12.2026 |
| shops/shop-corner.glb | наши квартални магазини „ЗОРА“ / „ЛИПА“ / „РОЗА“ (magazin 0–2) — nash_tyrg_sgradi.py | `?nashi_tyrg=0` | 1.12.2026 |
| shops/shop-pharmacy.glb | наша аптека „ЗДРАВЕ“ (magazin 3) — nash_tyrg_sgradi.py | `?nashi_tyrg=0` | 1.12.2026 |
| shops/shop-super.glb | наши супермаркети ЖИТО / НОВА / ПАЗАР 365 (super 0–2; на малък парцел — квартален магазин) — nash_tyrg_sgradi.py | `?nashi_tyrg=0` | 1.12.2026 |
| blocks2/office2.glb, office5.glb, office6.glb (Sketchfab/poly.pizza, 2–6 етажа) | наши офиси 5/6 етажа (ofis 5–12: оси, ленти, стъклена стена, камък/тухла) — nash_tyrg_sgradi.py (+ атлас nash_atlas_ofis.py) | `?nashi_ofis=0` | 2.12.2026 |
| blocks2/pp-office.glb (mid-bld, средните градове) | наши офиси 4 етажа (ofis 0–4, еталонът IMPERIA BUSINESS CENTER) — nash_tyrg_sgradi.py | `?nashi_ofis=0` | 2.12.2026 |
| shops/shop-mall.glb (Meshy, ≈280 KB) | наши търговски центрове МОЛ ИМПЕРИЯ / ОРБИТА / ЛАЗУР (tc 0–2; на тесен парцел — офис) — nash_tyrg_sgradi.py | `?nashi_ofis=0` | 2.12.2026 |

Да се върне за постоянно: `git mv assets/_svaleni/<път> assets/heavy/<път>` и пътят в streetreal.js / game.js / highways.js / lab/gantry.html.
Остават (още се ползват): assets/heavy/signs/signs.glb (бариерите и парапетите на магистралата), assets/heavy/signs/tlight.glb (real-tlights в мрежовите градове),
sf-blk-soviet/panel12/oldbld и Building_* (офиси/магазини извън българските градове, Империал Сити);
blocks2/office3.glb (online3d.js), office1/office4 (кулите 30+ м); building-a…h (ползват се и от заводите, офиса на играча и др. — в града се рисуват нашите офиси/магазини).

Текстурите на Kenney (roads/Textures, highway/Textures) са КОПИРАНИ тук — останалите плочки в assets/roads и assets/highway още ги ползват.

## Чака одобрение (зад изключен флаг — по подразбиране НЕ е в играта)
| какво | флаг | състояние (1.12.2026) |
|---|---|---|
| нашите коли v17 (blender/nash_koli17.py, assets/nashi/koli17, атлас atlas_koli17): колоните в купето, огледала на вратата, мигачите наравно; леките — стил 80-те / модерен, смес 3 от 10 (одобрено 2.12); бус/камион/автобус — свои огледала и стени | `?nashi_koli=1` (`?koli_v=7` — старите v7) | одобрени като вид 2.12; по подразбиране — още не (следва: истински модерно купе, номера, автобусът, калниците). Свалените коли остават в assets/heavy |
| cars/cv-logan.glb, cv-octavia.glb, cv-lada2107.glb, cv-moskvich.glb (свалени седани, 0,3–0,8 MB) | 5 наши седана „Велес Аура“, „Орбис Стрела“, „Сокол Класик“, „Кария Т4“, „Нова Е“ — blender/nash_prerisuvka.py sedanmod v1–v5 | `?sedani=staro` | 2.12.2026 |
| koli/koli17, koli18, koli19 — нашите стари седани v17–v19 (np_kola1x_sedan_*) | същите 5 седана | — (не се зареждат) | 2.12.2026 |
| houses2/ (8 къщи h2-*, 4,2 MB), houses3/ (къщите houses-meshy/houses-sf: mh-*, sf-*, 8,4 MB) | 30 наши къщи (3 стила по региона) — blender/nashi_kashti.py, nashikashti.js | `?nashi_kashti=0` | 2.12.2026 |
| blocks2/ (22 градски сгради, 11 MB), sky/ (21 небостъргача и арт деко, 18 MB), ny/tenement-1…6 (3,9 MB) | 20 градски сгради, 12 небостъргача, 8 арт деко — blender/nash_gradski.py, nash_neboster.py, nash_artdeko.py; nashigrad.js (подмяна при зареждането) | `?nashi_grad=0` | 2.12.2026 |
| civic/ (11, без bridge.glb), civic2/ (15 служби), hospital/, churches/ (boyana, bojidarkn, karelian) — ~39 MB | 18 обществени + 6 храма — blender/nash_obshtestveni.py, nash_hramove.py; nashigrad.js | `?nashi_t3=0` (или `?nashi_grad=0`) | 2.12.2026 |
| industry/ (7), ind/factory, ind-heritage, ind-decay, wh2/ (10 нива), port/ (6) — ~44 MB; кранове crane-swan/crane-yellow и мотокарът остават | 16 промишлени/складове + 6 пристанищни — blender/nash_promishleni.py, nash_pristanishte.py; nashigrad.js, industry.js | `?nashi_t4=0` | 2.12.2026 |
| hotels5/ (marriott, paris, ostriv, rosa), resort/ (aframe, sf-cabin2/3, sf-chalet), stadium/stadium, stadium2/sf-alwakrah, air/ (term-s/m/l, hangar2, tower, atc5) — ~53 MB; забележителностите (burj, mbs, dubrovnik, grebeni, campnou, olympia, bernabeu, stadefrance, maracana, bombonera, azteca) и самолетите остават в heavy | 8 хотела/курорта, 3 стадиона, 6 летищни — blender/nash_hoteli.py, nash_stadioni.py, nash_letishte.py; nashigrad.js, airport.js, tender3d.js | `?nashi_t5=0` | 2.12.2026 |
| office/office-l1…l10 (7,2 MB), station/ (small, big, lv1–lv4; 4,7 MB) | офисът на фирмата 10 нива (blender/nash_ofis.py) и 5 гари (nash_gari.py); прелезът — railx.js | `?nashi_firma=0`, `?nashi_gari=0`, `?nashi_prelez=0` | 2.12.2026 |
